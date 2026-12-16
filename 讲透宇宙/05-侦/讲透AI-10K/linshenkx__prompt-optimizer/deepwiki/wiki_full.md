# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/user/README.md](docs/user/README.md)
- [docs/user/context-mode.md](docs/user/context-mode.md)
- [docs/user/context-mode_en.md](docs/user/context-mode_en.md)
- [docs/user/deployment/cloudflare-pages.md](docs/user/deployment/cloudflare-pages.md)
- [docs/user/deployment/cloudflare-pages_en.md](docs/user/deployment/cloudflare-pages_en.md)
- [docs/user/deployment/vercel.md](docs/user/deployment/vercel.md)
- [docs/user/deployment/vercel_en.md](docs/user/deployment/vercel_en.md)
- [mkdocs/docs/en/deployment/web.md](mkdocs/docs/en/deployment/web.md)
- [mkdocs/docs/zh/deployment/web.md](mkdocs/docs/zh/deployment/web.md)
- [package.json](package.json)
- [packages/desktop/package.json](packages/desktop/package.json)
- [packages/extension/public/html-preview.html](packages/extension/public/html-preview.html)
- [packages/extension/public/manifest.json](packages/extension/public/manifest.json)
- [packages/extension/src/main.ts](packages/extension/src/main.ts)
- [packages/ui/src/stores/session/sessionPersistence.ts](packages/ui/src/stores/session/sessionPersistence.ts)
- [packages/ui/tests/unit/components/HtmlPreview.spec.ts](packages/ui/tests/unit/components/HtmlPreview.spec.ts)
- [playwright.extension.config.ts](playwright.extension.config.ts)
- [releases/v2.10.1.en.md](releases/v2.10.1.en.md)
- [releases/v2.10.1.zh-CN.md](releases/v2.10.1.zh-CN.md)
- [releases/v2.11.10.en.md](releases/v2.11.10.en.md)
- [releases/v2.11.10.zh-CN.md](releases/v2.11.10.zh-CN.md)
- [releases/v2.12.0.en.md](releases/v2.12.0.en.md)
- [releases/v2.12.0.zh-CN.md](releases/v2.12.0.zh-CN.md)
- [releases/v2.13.0.en.md](releases/v2.13.0.en.md)
- [releases/v2.13.0.zh-CN.md](releases/v2.13.0.zh-CN.md)
- [scripts/package-scripts.test.mjs](scripts/package-scripts.test.mjs)
- [vercel.json](vercel.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



This document introduces the Prompt Optimizer repository, explaining its purpose as an AI prompt optimization tool, its architecture philosophy centered on pure client-side processing, and its high-level system organization as a `pnpm` monorepo supporting multiple deployment platforms [README.md:23-56]().

For detailed information about specific subsystems, see:
- [Monorepo Structure and Packages](#1.1) — Document the `pnpm` monorepo organization, explain each package's role, and detail dependency relationships.
- [Multi-Platform Architecture](#1.2) — Explain how a single codebase supports web, desktop (Electron), Chrome extension, and MCP server deployments.
- [Application Modes and Workspaces](#1.3) — Introduce the three function modes (Basic, Pro/Context, Image) and their respective sub-modes.
- [Development Workflow and Build System](#1.4) — Cover development commands, build pipeline architecture, and documentation infrastructure.

## System Purpose and Capabilities

Prompt Optimizer is a powerful AI prompt optimization tool designed to help users write better AI prompts and improve the quality of AI outputs [README.md:23-25](). The system supports optimization of both system prompts (for defining AI behavior) and user prompts (for specific queries), with advanced features including multi-turn conversation testing, variable management, and image generation [README.md:45-58]().

The system operates on a **pure client-side architecture**: all data processing occurs in the user's browser or desktop application, with API requests sent directly to AI service providers (OpenAI, Gemini, DeepSeek, Grok, Zhipu AI, SiliconFlow, MiniMax, etc.) without intermediate servers [README.md:50-55](). User data is stored locally using IndexedDB (web/extension) or the file system (desktop), ensuring privacy and security.

Sources: [README.md:23-55]()

## Architecture Philosophy

### Pure Client-Side Processing

The core architectural principle is **no backend server for business logic**. The application executes entirely in the client environment, connecting natural language inputs directly to code-level orchestration services and external provider endpoints.

Title: Client Processing Architecture (`PromptOptimizerApp`, `PromptService`, `DexieStorageProvider`)
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserInput["UserInputPrompt"]
        AIResponse["OptimizedAIOutput"]
    end
    subgraph "CodeEntitySpace"
        App["PromptOptimizerApp"]
        Service["PromptService"]
        Storage["DexieStorageProvider"]
    end
    UserInput --> App
    App --> Service
    Service --> Storage
    Service -. "HTTPS" .-> AIResponse
```
Sources: [README.md:50-55]()

**Security and Performance Characteristics:**
- **No data transmission to intermediate servers**: User prompts and API keys never touch application infrastructure [README.md:55-55]().
- **Direct provider communication**: API requests flow directly from client to AI providers [README.md:55-55]().
- **Desktop advantage**: Electron applications bypass browser security restrictions (CORS) entirely, allowing direct connection to local or restricted APIs [README.zh-CN.md:128-130]().

Sources: [README.md:55-55](), [README.zh-CN.md:128-130]()

### Multi-Platform Architecture

A single codebase supports four distinct deployment targets through a shared-library strategy, bridging user-facing deployment surfaces to the underlying workspace packages and main execution entry points. For details, see [Multi-Platform Architecture](#1.2).

Title: Multi-Platform Deployment Targets (`main.js`, `manifest.json`, `index.ts`)
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        WebUser["WebUser"]
        ExtUser["ExtensionUser"]
        DesktopUser["DesktopUser"]
        McpUser["McpClient"]
    end
    subgraph "CodeEntitySpace"
        CoreLib["@prompt-optimizer/core"]
        UIComp["@prompt-optimizer/ui"]
        DesktopMain["packages/desktop/main.js"]
        ExtManifest["packages/extension/public/manifest.json"]
        McpServer["packages/mcp-server/src/index.ts"]
    end
    WebUser --> UIComp
    ExtUser --> ExtManifest
    DesktopUser --> DesktopMain
    McpUser --> McpServer
    DesktopMain --> CoreLib
    McpServer --> CoreLib
    UIComp --> CoreLib
```
Sources: [README.md:25-26](), [packages/extension/public/manifest.json:1-40]()

| Platform | Entry Point | Storage Backend | CORS Status | Auto-Update |
|----------|-------------|-----------------|-------------|-------------|
| Web | `packages/web` [package.json:16-16]() | `DexieStorageProvider` | Restricted | N/A |
| Extension | `packages/extension` [package.json:17-17]() | `DexieStorageProvider` | Partially bypassed | N/A |
| Desktop | `packages/desktop` [packages/desktop/package.json:5-5]() | `FileStorageProvider` | No restrictions | GitHub Releases |
| MCP Server | `packages/mcp-server` [package.json:67-70]() | `MemoryStorageProvider` | N/A (server-side) | N/A |

Sources: [package.json:16-70](), [packages/desktop/package.json:5-5]()

## Monorepo Structure and Packages

The repository uses `pnpm` workspaces to manage a monorepo structure where packages have clearly delineated responsibilities and strict build order hierarchies [package.json:11-24](). For details, see [Monorepo Structure and Packages](#1.1).

Title: Code Entity Dependency Map (`@prompt-optimizer/core`, `@prompt-optimizer/ui`, `@prompt-optimizer/web`)
```mermaid
graph TB
    subgraph "BaseLibraries"
        Core["@prompt-optimizer/core"]
        UI["@prompt-optimizer/ui"]
    end
    
    subgraph "PlatformImplementations"
        Web["@prompt-optimizer/web"]
        Extension["@prompt-optimizer/extension"]
        Desktop["@prompt-optimizer/desktop"]
        McpServer["@prompt-optimizer/mcp-server"]
    end
    
    UI --> Core
    Web --> UI
    Extension --> UI
    Desktop --> Core
    McpServer --> Core
```
Sources: [package.json:11-24](), [packages/desktop/package.json:28-28]()

- **`@prompt-optimizer/core`**: Implements domain services, prompt optimization algorithms, model managers, adapters, and persistence engines [package.json:13-13]().
- **`@prompt-optimizer/ui`**: Provides Vue 3 components, composables, workspaces, and application shell logic [package.json:14-14]().
- **`@prompt-optimizer/web` & `@prompt-optimizer/extension`**: Render the web application and browser extension shells [package.json:16-17]().
- **`@prompt-optimizer/desktop`**: Bundles the Electron desktop application with native storage adapters and update mechanisms [packages/desktop/package.json:1-34]().
- **`@prompt-optimizer/mcp-server`**: Implements the Model Context Protocol server exposing optimization tools over HTTP/Express [package.json:67-70]().

Sources: [package.json:11-70](), [packages/desktop/package.json:1-34]()

## Application Modes and Workspaces

The system organizes prompt engineering tasks into three major function modes, each containing specialized workspaces [README.md:45-58](). For details, see [Application Modes and Workspaces](#1.3).

1. **Basic Mode**: Simple prompt refinement [README.md:48-48]()
   - `BasicSystemWorkspace`: Optimizes system-level prompts.
   - `BasicUserWorkspace`: Optimizes user-level queries.
2. **Pro/Context Mode**: Advanced multi-variable and multi-turn testing [README.md:54-54]()
   - `ContextSystemWorkspace`: Manages conversation chains and multi-turn evaluation.
   - `ContextUserWorkspace`: Handles matrix-based variable testing and replacements.
3. **Image Mode**: Visual prompt engineering [README.md:51-51]()
   - `Text-to-Image (T2I)`: Generates and optimizes image prompts.
   - `Image-to-Image (I2I)`: Modifies and transforms reference images.
   - `Multi-Image`: Combines multiple inputs to constrain generation.

Sources: [README.md:45-65]()

## Development Workflow and Build System

Development and compilation are managed through root `pnpm` scripts [package.json:11-82](). The build pipeline relies on `tsup` for core libraries and `vite` for front-end packages, ensuring correct build sequencing [package.json:12-24](). For details, see [Development Workflow and Build System](#1.4).

Sources: [package.json:11-82]()

---

# Page: Monorepo Structure and Packages

# Monorepo Structure and Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [package.json](package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/desktop/package.json](packages/desktop/package.json)
- [packages/extension/package.json](packages/extension/package.json)
- [packages/extension/public/html-preview.html](packages/extension/public/html-preview.html)
- [packages/extension/public/manifest.json](packages/extension/public/manifest.json)
- [packages/extension/src/main.ts](packages/extension/src/main.ts)
- [packages/mcp-server/package.json](packages/mcp-server/package.json)
- [packages/mcp-server/src/index.ts](packages/mcp-server/src/index.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/src/stores/session/sessionPersistence.ts](packages/ui/src/stores/session/sessionPersistence.ts)
- [packages/ui/tests/unit/components/HtmlPreview.spec.ts](packages/ui/tests/unit/components/HtmlPreview.spec.ts)
- [packages/web/package.json](packages/web/package.json)
- [playwright.extension.config.ts](playwright.extension.config.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [releases/v2.10.1.en.md](releases/v2.10.1.en.md)
- [releases/v2.10.1.zh-CN.md](releases/v2.10.1.zh-CN.md)
- [releases/v2.11.10.en.md](releases/v2.11.10.en.md)
- [releases/v2.11.10.zh-CN.md](releases/v2.11.10.zh-CN.md)
- [releases/v2.12.0.en.md](releases/v2.12.0.en.md)
- [releases/v2.12.0.zh-CN.md](releases/v2.12.0.zh-CN.md)
- [releases/v2.13.0.en.md](releases/v2.13.0.en.md)
- [releases/v2.13.0.zh-CN.md](releases/v2.13.0.zh-CN.md)
- [scripts/package-scripts.test.mjs](scripts/package-scripts.test.mjs)
- [site/package.json](site/package.json)
- [site/pnpm-lock.yaml](site/pnpm-lock.yaml)

</details>



This page documents the pnpm monorepo organization for the Prompt Optimizer codebase (targeting version `2.13.0`), explaining the role of each package within the `@prompt-optimizer` namespace, their dependency relationships, build order orchestration, and the mapping between high-level architectural concepts and underlying code entities.

---

## Purpose and Scope

The repository uses a pnpm workspace configuration to separate foundational business logic (`@prompt-optimizer/core`), component architecture (`@prompt-optimizer/ui`), platform-specific application wrappers (`web`, `extension`, `desktop`), and protocol integrations (`mcp-server`). This structure guarantees that state management, prompt evaluation, and LLM provider abstractions remain decoupled from target rendering environments while allowing unified test gates and version synchronization.

Sources: [package.json:1-10](), [packages/core/package.json:1-47](), [packages/ui/package.json:1-79]()

---

## Workspace Organization

The repository enforces strict package manager controls via root configuration files. The root `package.json` specifies `pnpm@10.6.1` under `packageManager` and blocks npm and yarn usage through the `engines` directive [package.json:5-10]().

All component packages reside under the `packages/` directory and link via workspace protocol (`workspace:*`) specifications, enabling seamless local integration testing and incremental builds.

### Package Overview Table

| Package Name | Workspace Path | Package Type | Primary Purpose | Build Tool | Output Formats |
|---|---|---|---|---|---|
| `@prompt-optimizer/core` | `packages/core` | Library | Business logic, LLM adapters, storage, templates | tsup | ESM, CJS, DTS [packages/core/package.json:17]() |
| `@prompt-optimizer/ui` | `packages/ui` | Library | Vue 3 UI components, Pinia stores, composables | Vite + vue-tsc | ESM, CJS, DTS, CSS [packages/ui/package.json:7-10,26-28]() |
| `@prompt-optimizer/web` | `packages/web` | Application | Vite SPA entry point for web deployment | Vite | Static HTML/JS/CSS assets [packages/web/package.json:6-8]() |
| `@prompt-optimizer/extension`| `packages/extension` | Application | Chrome Extension (Manifest v3) wrapper | Vite | Extension bundle [packages/extension/public/manifest.json:1-23]() |
| `@prompt-optimizer/desktop` | `packages/desktop` | Application | Electron desktop shell and IPC management | electron-builder | Native platform binaries [packages/desktop/package.json:14-15]() |
| `@prompt-optimizer/mcp-server` | `packages/mcp-server` | Server | Model Context Protocol HTTP/stdio server | tsup | Node.js executable bundle [packages/mcp-server/package.json:6,12]() |

Sources: [package.json:1-76](), [packages/core/package.json:1-47](), [packages/ui/package.json:1-79](), [packages/web/package.json:1-26](), [packages/extension/package.json:1-27](), [packages/desktop/package.json:1-105](), [packages/mcp-server/package.json:1-56]()

---

## Package Dependency Graph

The dependency hierarchy ensures that core libraries have zero browser or UI framework dependencies, while UI and platform packages consume them cleanly.

Title: Monorepo Architecture Flow
```mermaid
graph TB
    subgraph Core_Layer ["Core Layer"]
    CORE["@prompt-optimizer/core"]
    end
    
    subgraph UI_Middleware ["UI Middleware"]
    UI["@prompt-optimizer/ui"]
    end
    
    subgraph Application_Targets ["Application Targets"]
    WEB["@prompt-optimizer/web"]
    EXT["@prompt-optimizer/extension"]
    DESKTOP["@prompt-optimizer/desktop"]
    MCP["@prompt-optimizer/mcp-server"]
    end
    
    CORE --> UI
    UI --> WEB
    UI --> EXT
    CORE --> DESKTOP
    CORE --> MCP
    
    DESKTOP -. "builds_and_copies" .-> WEB
```

**Dependency Relationships:**
1. **Foundation (`@prompt-optimizer/core`)**: Contains zero runtime UI dependencies; relies on raw AI client libraries (`openai`, `@anthropic-ai/sdk`, `@google/genai`) and storage abstractions (`dexie`) [packages/core/package.json:36-46]().
2. **UI Orchestrator (`@prompt-optimizer/ui`)**: Depends directly on `@prompt-optimizer/core` [packages/ui/package.json:41]() and bundles Vue 3 components, Naive UI definitions, and Pinia session stores.
3. **Consumer Applications**: 
   - `@prompt-optimizer/web` and `@prompt-optimizer/extension` import `@prompt-optimizer/ui` to mount the application shell.
   - `@prompt-optimizer/desktop` and `@prompt-optimizer/mcp-server` bypass the browser UI package, consuming `@prompt-optimizer/core` directly for headless and Node.js-native operations [packages/desktop/package.json:28](), [packages/mcp-server/package.json:30]().
   - `@prompt-optimizer/desktop` triggers a pre-build step compiling `@prompt-optimizer/web` into `web-dist/` for packaging via `electron-builder` [packages/desktop/package.json:13]().

Sources: [pnpm-lock.yaml:27-195](), [packages/ui/package.json:35-55](), [packages/desktop/package.json:26-34](), [packages/mcp-server/package.json:28-34]()

---

## Natural Language to Code Entity Mappings

To bridge natural language descriptions of system domains to exact codebase implementations, the following architecture mappings associate functional concepts with concrete classes and modules.

Title: Domain-to-CodeEntity Association
```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL_LLM["LLM Service Abstraction"]
        NL_STORAGE["Client Persistence Layer"]
        NL_TEMPLATES["Prompt Template Engine"]
        NL_WORKSPACE["Workspace State Orchestrator"]
    end
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        CE_LLM["LLMService (packages/core/src/services/llm.ts)"]
        CE_STORAGE["DexieStorageProvider / IStorageProvider (packages/core/src/storage/)"]
        CE_TMPL["TemplateManager (packages/core/src/services/template.ts)"]
        CE_SESSION["PromptSessionRegistry / Pinia Stores (packages/ui/src/stores/)"]
    end
    
    NL_LLM --> CE_LLM
    NL_STORAGE --> CE_STORAGE
    NL_TEMPLATES --> CE_TMPL
    NL_WORKSPACE --> CE_SESSION
```

Sources: [CHANGELOG.md:1-20](), [packages/core/package.json:1-47](), [packages/ui/package.json:35-55]()

Title: Platform-to-CodeEntity Association
```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL_DESKTOP["Desktop Window and IPC"]
        NL_EXTENSION["Chrome Extension Worker"]
        NL_MCP["Model Context Protocol Server"]
        NL_WEB["Browser Single Page App"]
    end
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        CE_DESKTOP["main.js / preload.js (packages/desktop/)"]
        CE_EXTENSION["manifest.json / background.js (packages/extension/)"]
        CE_MCP["server.js / express (packages/mcp-server/)"]
        CE_WEB["App.vue / main.ts (packages/web/)"]
    end
    
    NL_DESKTOP --> CE_DESKTOP
    NL_EXTENSION --> CE_EXTENSION
    NL_MCP --> CE_MCP
    NL_WEB --> CE_WEB
```

Sources: [packages/desktop/package.json:1-105](), [packages/extension/public/manifest.json:1-34](), [packages/mcp-server/package.json:1-56](), [packages/web/package.json:1-26]()

---

## Core Package (`@prompt-optimizer/core`)

The core package acts as the engine room of the monorepo, providing platform-agnostic business logic.

### Implementation and Build Mechanics
* **Build System**: Compiled using `tsup` targeting both CommonJS and ES Modules alongside TypeScript declaration generation [packages/core/package.json:17]().
* **Primary Dependencies**: Manages raw LLM provider SDKs (`openai`, `@anthropic-ai/sdk`, `@google/genai`), IndexedDB interactions via `dexie`, templating via `mustache`, schema validation via `zod`, and text differencing via `diff` [packages/core/package.json:36-46]().

Sources: [packages/core/package.json:1-47](), [pnpm-lock.yaml:27-55]()

---

## UI Package (`@prompt-optimizer/ui`)

The UI package provides reusable Vue 3 components, composables, and state stores.

### Implementation and Build Mechanics
* **Build System**: Built using Vite in library mode combined with `vue-tsc` for strict type emission [packages/ui/package.json:26-28]().
* **Inter-Component Communication**: Employs a **provide/inject pattern** for deep workspace actions (such as variable and tool managers) to prevent fragile prop-drilling across `RouterView` branches.
* **Styling**: Bundles global styles into a discrete export `./dist/style.css` [packages/ui/package.json:10]().

Sources: [packages/ui/package.json:1-79]()

---

## Application Packages

### Web Package (`@prompt-optimizer/web`)
A Vite-powered single-page application wrapper that imports `@prompt-optimizer/ui` to deliver the browser-based client experience [packages/web/package.json:1-26](). It supports environment-based configuration loading and SPA routing.

### Extension Package (`@prompt-optimizer/extension`)
Compiles a Chrome Extension (Manifest v3) bundle [packages/extension/public/manifest.json:1-34]() with localized extension metadata (`__MSG_extName__`, `__MSG_extDesc__`) [packages/extension/public/manifest.json:4-6](). It isolates build environments from root web variables.

### Desktop Package (`@prompt-optimizer/desktop`)
Integrates Electron to package cross-platform desktop binaries (`nsis`, `dmg`, `AppImage`) via `electron-builder` [packages/desktop/package.json:14-92](). It relies on `main.js` for process initialization and `preload.js` for IPC bridge security [packages/desktop/package.json:43-44]().

### MCP Server Package (`@prompt-optimizer/mcp-server`)
Implements the Model Context Protocol over an Express-backed HTTP/stdio server [packages/mcp-server/package.json:4,13-14](). It exposes optimization tools (`optimize-user-prompt`, `optimize-system-prompt`, `iterate-prompt`) directly invoking `@prompt-optimizer/core` routines.

Sources: [packages/web/package.json:1-26](), [packages/extension/public/manifest.json:1-34](), [packages/desktop/package.json:1-105](), [packages/mcp-server/package.json:1-56]()

---

## Build Order and Orchestration

Because downstream applications and middleware rely on upstream compilation outputs, package compilation must follow a strict topological order.

Title: Build Pipeline Workflow
```mermaid
graph LR
    subgraph Foundation_Build ["1. Foundation Build"]
        C["pnpm build:core"] -->|tsup| CD["packages/core/dist"]
    end
    
    subgraph UI_Build ["2. UI Build"]
        CD --> U["pnpm build:ui"]
        U -->|vite+vue-tsc| UD["packages/ui/dist"]
    end
    
    subgraph Target_Parallels ["3. Target Parallels"]
        UD --> W["pnpm build:web"]
        UD --> E["pnpm build:ext"]
        CD --> D["pnpm build:desktop"]
        CD --> M["pnpm mcp:build"]
    end
```

**Build Sequencing Rules:**
1. **Core First**: `@prompt-optimizer/core` must compile first so that type definitions and ESM/CJS outputs exist for all dependent packages [package.json:13]().
2. **UI Second**: `@prompt-optimizer/ui` compiles next, consuming core types and bundling Vue components and styles [package.json:14]().
3. **Targets Concurrently**: Web, extension, desktop, and MCP server packages build in parallel or via dedicated orchestration scripts once their respective upstream libraries are available [package.json:15-20]().

Sources: [package.json:11-28](), [packages/desktop/package.json:11-13]()

---

## Version Synchronization

The monorepo uses a centralized versioning model anchored by the root `package.json` [package.json:3]() (currently `2.13.0`). 

A synchronization script (`scripts/sync-versions.js`) executes during version tagging [package.json:56-59]() to propagate version updates to:
* `@prompt-optimizer/desktop` package configuration [packages/desktop/package.json:3]()
* Chrome Extension manifest (`manifest.json`) [packages/extension/public/manifest.json:5]()

Sources: [package.json:3,56-59](), [packages/desktop/package.json:3](), [packages/extension/public/manifest.json:5]()

---

# Page: Multi-Platform Architecture

# Multi-Platform Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop/main.js](packages/desktop/main.js)
- [packages/desktop/preload.js](packages/desktop/preload.js)
- [packages/extension/src/App.vue](packages/extension/src/App.vue)
- [packages/ui/src/components/OptimizationModeSelector.vue](packages/ui/src/components/OptimizationModeSelector.vue)
- [packages/ui/src/components/PromptPanel.vue](packages/ui/src/components/PromptPanel.vue)
- [packages/ui/src/composables/mode/useProSubMode.ts](packages/ui/src/composables/mode/useProSubMode.ts)
- [packages/ui/src/index.ts](packages/ui/src/index.ts)
- [packages/ui/src/types/electron.d.ts](packages/ui/src/types/electron.d.ts)
- [packages/web/src/App.vue](packages/web/src/App.vue)

</details>



## Purpose and Scope

This document details how Prompt Optimizer supports four distinct deployment targets—web, desktop (Electron), Chrome extension, and MCP server—from a single unified TypeScript codebase. It explains monorepo package dependencies, platform-specific entry points, build pipelines, runtime environment configurations, and IPC bridging mechanisms that enable cross-platform functionality.

For detailed information about monorepo organization, see **1.1 Monorepo Structure and Packages**. For deployment configurations and environment setup, see **5 Deployment and Configuration**.

---

## Package Dependency Model

The multi-platform architecture relies on a layered package dependency model where platform-specific applications consume shared business logic (`@prompt-optimizer/core`) and UI components (`@prompt-optimizer/ui`) [packages/ui/src/index.ts:25-117](), [packages/web/src/App.vue:1-17]().

Title: "System Package Dependency Graph"
```mermaid
graph TB
    subgraph "Shared Packages"
        Core["packages/core (@prompt-optimizer/core)"]
        UI["packages/ui (@prompt-optimizer/ui)"]
    end
    
    subgraph "Platform Applications"
        Web["packages/web/src/App.vue"]
        Extension["packages/extension/src/App.vue"]
        Desktop["packages/desktop/main.js"]
        MCPServer["packages/mcp-server/src/index.ts"]
    end
    
    Core -->|"exports services"| UI
    UI -->|"re-exports core and PromptOptimizerApp"| Web
    UI -->|"re-exports core and PromptOptimizerApp"| Extension
    Core -->|"direct service import FileStorageProvider"| Desktop
    Core -->|"direct service import PromptService"| MCPServer
    
    Web -.->|"embedded in renderer"| Desktop
```
Sources: [packages/ui/src/index.ts:25-117](), [packages/web/src/App.vue:1-17](), [packages/extension/src/App.vue:1-25](), [packages/desktop/main.js:82-104]()

### Dependency Resolution Strategy

| Package | Key Dependencies | Primary Exports | Runtime Role |
|---------|------------------|-----------------|--------------|
| `@prompt-optimizer/core` | `openai`, `dexie`, `zod` | Services, types, model configs | Platform-agnostic business logic, storage providers, and LLM adapters. |
| `@prompt-optimizer/ui` | `core`, `vue`, `naive-ui`, `pinia` | `PromptOptimizerApp`, components, composables | Vue 3 UI layer, state management, and service injection container [packages/ui/src/index.ts:25-117]() |
| `@prompt-optimizer/web` | `ui` | SPA bundle | Lightweight shell application hosting `PromptOptimizerApp` in standard browsers [packages/web/src/App.vue:1-17]() |
| `@prompt-optimizer/extension` | `ui` | Extension bundle | Chrome extension wrapper hosting `PromptOptimizerApp` inside extension views [packages/extension/src/App.vue:1-25]() |
| `@prompt-optimizer/desktop` | `core`, Electron | Native executable | Embeds web bundle inside Electron renderer, hosts persistent storage in Node main process [packages/desktop/main.js:82-104]() |
| `@prompt-optimizer/mcp-server` | `core`, Express, MCP SDK | HTTP server | Headless server exposing core prompt optimization functions via Model Context Protocol |

Sources: [packages/ui/src/index.ts:25-117](), [packages/web/src/App.vue:1-17](), [packages/extension/src/App.vue:1-25](), [packages/desktop/main.js:82-104]()

---

## Web and Browser Extension Applications

Both the web application (`@prompt-optimizer/web`) and the browser extension (`@prompt-optimizer/extension`) share a nearly identical architecture: they act as ultra-lightweight entry points that import and render `PromptOptimizerApp` from `@prompt-optimizer/ui` [packages/web/src/App.vue:1-17](), [packages/extension/src/App.vue:1-25]().

- **Web Entry (`packages/web/src/App.vue`)**: Renders `PromptOptimizerApp` inside a `.web-workspace` wrapper container that handles PWA update locks and update preparation hooks [packages/web/src/App.vue:1-36]().
- **Extension Entry (`packages/extension/src/App.vue`)**: Directly mounts `PromptOptimizerApp` inside the extension's popup or side panel context [packages/extension/src/App.vue:1-25]().
- **Document Title & Language Sync**: Both environments synchronize `document.title` and the HTML `lang` attribute dynamically using Vue watchers on localization hooks.

Sources: [packages/web/src/App.vue:1-36](), [packages/extension/src/App.vue:1-25]()

---

## Desktop Application (Electron) Architecture

The desktop application uses Electron to bypass standard browser security sandbox restrictions, eliminate CORS limitations for local LLMs, and provide native file system persistence through `FileStorageProvider` [packages/desktop/main.js:82-104]().

Title: "Electron IPC and Service Bridge Architecture"
```mermaid
graph TB
    subgraph "Main Process"
        Main["packages/desktop/main.js"]
        CoreSvcs["Core Services (@prompt-optimizer/core)"]
        IPC["ipcMain.handle()"]
    end
    
    subgraph "Preload Script"
        Preload["packages/desktop/preload.js"]
        Bridge["contextBridge.exposeInMainWorld('electronAPI')"]
    end
    
    subgraph "Renderer Process"
        Renderer["packages/desktop/renderer (web-dist)"]
        App["PromptOptimizerApp (@prompt-optimizer/ui)"]
        Proxy["ElectronProxies (ElectronLLMProxy / ElectronModelManagerProxy)"]
    end
    
    Main -->|"instantiates"| CoreSvcs
    Main -->|"registers handlers"| IPC
    Preload -->|"exposes API"| Bridge
    Renderer -->|"runs bundle"| App
    App -->|"calls proxies"| Proxy
    Proxy -->|"invokes window.electronAPI"| Bridge
    Bridge -->|"ipcRenderer.invoke"| IPC
```
Sources: [packages/desktop/main.js:82-104](), [packages/desktop/preload.js:91-110](), [packages/ui/src/index.ts:115-117]()

### Desktop-Specific Considerations

| Feature | Implementation Mechanism | Technical Benefit |
|---------|--------------------------|-------------------|
| **CORS Bypass** | Node.js native networking layer | Connects to local endpoints (e.g., Ollama, custom proxies) without browser pre-flight or CORS failures. |
| **File System Storage** | `FileStorageProvider` (Electron main process) | Bypasses IndexedDB quotas, storing prompt records and settings directly on the user's local disk [packages/desktop/main.js:82-104](). |
| **Auto-Updates** | `electron-updater` integration | Manages dual-channel binary updates and background downloads [packages/desktop/main.js:32-44](). |
| **IPC Serialization** | `safeSerialize` helper | Strips Vue reactivity proxies from objects before passing them across the IPC boundary [packages/desktop/main.js:113-132](). |
| **Context Bridge Exposing** | `contextBridge.exposeInMainWorld('electronAPI')` | Exposes strongly typed methods (`llm`, `localServices`, `context`, `image`) to the renderer process [packages/desktop/preload.js:91-140](), [packages/ui/src/types/electron.d.ts:132-159](). |

Sources: [packages/desktop/main.js:32-132](), [packages/desktop/preload.js:91-140](), [packages/ui/src/types/electron.d.ts:132-159]()

---

## Headless Model Context Protocol (MCP) Server Integration

Headless Model Context Protocol (MCP) server integration exposes core prompt optimization workflows directly to AI coding assistants like Claude Desktop via HTTP and Express transports.

- **Direct Core Consumption**: Bypasses `@prompt-optimizer/ui` entirely, importing optimization and template services directly from `@prompt-optimizer/core`.
- **Build & Distribution**: Compiled via `tsup` into optimized CommonJS/ESM modules.
- **Endpoints**: Exposes standard tools (`optimize-user-prompt`, `optimize-system-prompt`, `iterate-prompt`) alongside a `/healthz` monitoring probe.

Sources: [packages/desktop/main.js:82-104]()

---

## Platform Abstraction & Runtime Configuration

Prompt Optimizer abstracts platform differences using global window extensions and interface adapters.

- **Runtime Configuration**: Web and extension hosts can inject API credentials and endpoints via `window.runtime_config`.
- **Electron API Bridge**: The `window.electronAPI` interface exposes strongly-typed RPC methods covering LLM execution, model management, template resolution, history persistence, and file storage [packages/desktop/preload.js:91-110]().
- **Service Proxy Pattern**: The UI remains completely agnostic of the execution environment, interacting with LLM providers through abstract interfaces implemented by either direct REST adapters or Electron proxies [packages/ui/src/types/electron.d.ts:132-139]().

Sources: [packages/desktop/preload.js:91-110](), [packages/ui/src/types/electron.d.ts:132-139]()

---

# Page: Application Modes and Workspaces

# Application Modes and Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/extension/src/App.vue](packages/extension/src/App.vue)
- [packages/ui/src/components/InputPanel.vue](packages/ui/src/components/InputPanel.vue)
- [packages/ui/src/components/OptimizationModeSelector.vue](packages/ui/src/components/OptimizationModeSelector.vue)
- [packages/ui/src/components/PromptPanel.vue](packages/ui/src/components/PromptPanel.vue)
- [packages/ui/src/components/app-layout/PromptOptimizerApp.vue](packages/ui/src/components/app-layout/PromptOptimizerApp.vue)
- [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue](packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue)
- [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue](packages/ui/src/components/basic-mode/BasicUserWorkspace.vue)
- [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue](packages/ui/src/components/context-mode/ContextSystemWorkspace.vue)
- [packages/ui/src/components/context-mode/ContextUserWorkspace.vue](packages/ui/src/components/context-mode/ContextUserWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageImage2ImageWorkspace.vue](packages/ui/src/components/image-mode/ImageImage2ImageWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageMultiImageWorkspace.vue](packages/ui/src/components/image-mode/ImageMultiImageWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue](packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue)
- [packages/ui/src/composables/mode/useProSubMode.ts](packages/ui/src/composables/mode/useProSubMode.ts)
- [packages/ui/src/index.ts](packages/ui/src/index.ts)
- [packages/ui/tests/unit/components/TestWorkspaceControls.spec.ts](packages/ui/tests/unit/components/TestWorkspaceControls.spec.ts)
- [packages/web/src/App.vue](packages/web/src/App.vue)

</details>



## Purpose and Scope

This document details the architecture, routing, component hierarchy, and mode-specific implementations of the three **function modes** (Basic, Pro/Context, Image) and their corresponding workspaces in the Prompt Optimizer. It explains how `PromptOptimizerApp.vue` serves as the central orchestration shell [packages/ui/src/components/app-layout/PromptOptimizerApp.vue:1-78](), coordinating router-driven state management [packages/ui/src/components/app-layout/PromptOptimizerApp.vue:70-76](), session persistence via Pinia stores, and multimodal features like single-image and multi-image attachments [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:8-13](), [packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue:1-10]().

Sources: [packages/ui/src/components/app-layout/PromptOptimizerApp.vue:1-78](), [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:8-13](), [packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue:1-10]()

---

## Function Modes and Workspace Architecture

The application organizes prompt optimization into three core function modes, split into seven distinct workspaces. The architecture maps abstract user workflows directly to concrete Vue Single File Components (SFCs), routes, and composable functions.

### Natural Language to Code Entity Mapping: Function Modes & Workspaces

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL_BASIC["Basic Mode<br/>(Single Prompt Testing)"]
        NL_PRO["Pro / Context Mode<br/>(Multi-Turn Conversation & Variables)"]
        NL_IMAGE["Image Mode<br/>(Text-to-Image & Image-to-Image)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        subgraph BasicWorkspaces ["Basic Workspaces"]
            W_BASIC_SYS["BasicSystemWorkspace.vue<br/>Route: /basic/system<br/>SubMode: basic-system"]
            W_BASIC_USER["BasicUserWorkspace.vue<br/>Route: /basic/user<br/>SubMode: basic-user"]
        end

        subgraph ProWorkspaces ["Pro Workspaces"]
            W_CTX_SYS["ContextSystemWorkspace.vue<br/>Route: /pro/multi<br/>SubMode: pro-multi"]
            W_CTX_USER["ContextUserWorkspace.vue<br/>Route: /pro/variable<br/>SubMode: pro-variable"]
        end

        subgraph ImageWorkspaces ["Image Workspaces"]
            W_IMG_T2I["ImageText2ImageWorkspace.vue<br/>Route: /image/text2image<br/>SubMode: image-text2image"]
            W_IMG_I2I["ImageImage2ImageWorkspace.vue<br/>Route: /image/image2image<br/>SubMode: image-image2image"]
            W_IMG_MULTI["ImageMultiImageWorkspace.vue<br/>Route: /image/multiimage<br/>SubMode: image-multiimage"]
        end
    end

    NL_BASIC --> W_BASIC_SYS
    NL_BASIC --> W_BASIC_USER
    NL_PRO --> W_CTX_SYS
    NL_PRO --> W_CTX_USER
    NL_IMAGE --> W_IMG_T2I
    NL_IMAGE --> W_IMG_I2I
    NL_IMAGE --> W_IMG_MULTI
```

Sources: [packages/ui/src/components/app-layout/PromptOptimizerApp.vue:63-77](), [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:2-7](), [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue:2-10](), [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:14-22](), [packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue:2-10](), [packages/ui/src/components/image-mode/ImageImage2ImageWorkspace.vue:2-10](), [packages/ui/src/components/image-mode/ImageMultiImageWorkspace.vue:2-10]()

---

## Router-Based Workspace Loading and Guards

The application uses `vue-router` inside `PromptOptimizerApp.vue` to dynamically render workspace components via a `<RouterView>` wrapper [packages/ui/src/components/app-layout/PromptOptimizerApp.vue:70-76](). Navigation guards validate sub-modes, support legacy route aliases, and enforce fallback routing.

### Route-to-Component Execution Flow

```mermaid
graph TB
    subgraph RoutingLayer ["Vue Router and Shell Layer"]
        ROUTE_IN["User Route Navigation<br/>e.g., /basic/system"]
        APP_ROOT["PromptOptimizerApp.vue<br/>Root Component Shell"]
        ROUTER_VIEW["RouterView<br/>packages/ui/src/components/app-layout/PromptOptimizerApp.vue:70"]
    end

    subgraph ComponentExecution ["Workspace Component Instantiation"]
        SET_REF["setWorkspaceRef()<br/>packages/ui/src/components/app-layout/PromptOptimizerApp.vue:74"]
        COMPONENT_MOUNT["Workspace Component Mount<br/>BasicSystemWorkspace.vue / ContextSystemWorkspace.vue etc."]
    end

    ROUTE_IN --> APP_ROOT
    APP_ROOT --> ROUTER_VIEW
    ROUTER_VIEW --> SET_REF
    SET_REF --> COMPONENT_MOUNT
```

**Implementation Details:**
- The router mounts distinct workspace components dynamically using the scoped route parameters and dynamic slot bindings [packages/ui/src/components/app-layout/PromptOptimizerApp.vue:79-85]().
- Invalid sub-modes are intercepted and redirected to their respective mode defaults via navigation guards.

Sources: [packages/ui/src/components/app-layout/PromptOptimizerApp.vue:63-86]()

---

## Basic Mode Workspaces

Basic mode provides streamlined single-prompt optimization and testing workflows, dividing into `BasicSystemWorkspace` (optimized for system prompts with single-image attachment support) [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:2-7]() and `BasicUserWorkspace` (for general user prompt optimization) [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue:2-7](). Both workspaces rely on `useBasicWorkspaceLogic` to coordinate stream execution, state synchronization, and version tracking [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:1-23]().

### Basic Mode Architecture & Data Flow

```mermaid
graph LR
    subgraph UI ["Workspace UI"]
        INPUT["BasicSystemWorkspace.vue<br/>InputPanelUI"]
        PANEL["PromptPanel.vue<br/>Output and Versions"]
    end

    subgraph Logic ["Workspace Logic"]
        LOGIC["useBasicWorkspaceLogic.ts<br/>packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts"]
    end

    subgraph Core ["Core Services Layer"]
        PROMPT_SVC["PromptService<br/>optimizePromptStream()"]
        HISTORY_SVC["HistoryManager<br/>Version Chain Control"]
    end

    INPUT -- "Submit Prompt or Image" --> LOGIC
    LOGIC -- "Invoke Stream" --> PROMPT_SVC
    PROMPT_SVC -- "Stream Chunks" --> PANEL
    PROMPT_SVC -- "Persist State" --> HISTORY_SVC
```

**Key Features:**
- **Single-Image Attachment:** `BasicSystemWorkspace` supports multimodal input testing alongside system prompt definitions [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:8-16]().
- **Composable Orchestration:** `useBasicWorkspaceLogic` manages `isOptimizing`, `isIterating`, model keys, and template selections across session stores [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:68-156]().

Sources: [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:2-16](), [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue:2-16](), [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:1-156]()

---

## Pro/Context Mode Workspaces

Pro/context mode handles multi-turn conversations and variable-driven parameterization across two distinct workspaces.

### ContextSystemWorkspace (Multi-Message Conversation)
- **ConversationManager:** Manages conversational turns containing `system`, `user`, `assistant`, and `tool` roles [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue:28-56]().
- **Message Selection:** Users can select individual messages within the conversation stack to trigger targeted optimizations via `conversationOptimization.selectMessage` [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue:34-52]().

### ContextUserWorkspace (Variable Mode)
- **Variable Extraction:** Utilizes `InputPanelUI` with `enable-variable-extraction` configured to parse parameters [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:76-104]().
- **Composable Isolation:** Powered by `useContextUserOptimization` to handle single user prompt optimizations symmetrically to system conversation turns [packages/ui/src/composables/prompt/useContextUserOptimization.ts:66-100]().

Sources: [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue:28-56](), [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:14-104](), [packages/ui/src/composables/prompt/useContextUserOptimization.ts:66-100]()

---

## Image Mode Workspaces

Image mode supports image generation and manipulation pipelines across three dedicated workspaces:
1. **ImageText2ImageWorkspace:** Text-to-image prompt engineering with prompt extraction tools from reference images [packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue:2-10]().
2. **ImageImage2ImageWorkspace:** Image-to-image workflows combining original image input and text modification templates [packages/ui/src/components/image-mode/ImageImage2ImageWorkspace.vue:2-10]().
3. **ImageMultiImageWorkspace:** Multi-image attachments with strict input validation guards for multi-image edit endpoints, card-style tiles, and drag-and-drop reordering [packages/ui/src/components/image-mode/ImageMultiImageWorkspace.vue:2-10]().

Sources: [packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue:2-10](), [packages/ui/src/components/image-mode/ImageImage2ImageWorkspace.vue:2-10](), [packages/ui/src/components/image-mode/ImageMultiImageWorkspace.vue:2-10]()

---

## Shared Workspace Infrastructure

All workspaces share a common UI infrastructure and utility components to maintain design consistency:

- **WorkspaceUtilityMenu:** Renders utility actions such as clearing content and resolving source asset references (`resolveSourceAssetRef`) for favorites and history integration [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:8-16](), [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue:4-9]().
- **Split-Pane Architecture:** Workspaces implement a responsive split-pane layout using `splitRootRef` and percentage-based grid column sizing (`mainSplitLeftPct`) [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:23-27]().

Sources: [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:8-16](), [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue:4-9](), [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:23-27]()

---

# Page: Development Workflow and Build System

# Development Workflow and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/developer/technical-development-guide.md](docs/developer/technical-development-guide.md)
- [package.json](package.json)
- [packages/core/src/utils/default-env.ts](packages/core/src/utils/default-env.ts)
- [packages/desktop/package.json](packages/desktop/package.json)
- [packages/extension/public/html-preview.html](packages/extension/public/html-preview.html)
- [packages/extension/public/manifest.json](packages/extension/public/manifest.json)
- [packages/extension/src/main.ts](packages/extension/src/main.ts)
- [packages/extension/tsconfig.node.json](packages/extension/tsconfig.node.json)
- [packages/extension/vite.config.ts](packages/extension/vite.config.ts)
- [packages/ui/postcss.config.js](packages/ui/postcss.config.js)
- [packages/ui/src/composables/app/useAppPromptGardenImport.ts](packages/ui/src/composables/app/useAppPromptGardenImport.ts)
- [packages/ui/src/integrations/prompt-garden.integration.ts](packages/ui/src/integrations/prompt-garden.integration.ts)
- [packages/ui/src/integrations/registerOptionalIntegrations.ts](packages/ui/src/integrations/registerOptionalIntegrations.ts)
- [packages/ui/src/integrations/types.ts](packages/ui/src/integrations/types.ts)
- [packages/ui/src/stores/session/sessionPersistence.ts](packages/ui/src/stores/session/sessionPersistence.ts)
- [packages/ui/src/styles/index.css](packages/ui/src/styles/index.css)
- [packages/ui/tailwind.config.js](packages/ui/tailwind.config.js)
- [packages/ui/tests/unit/components/HtmlPreview.spec.ts](packages/ui/tests/unit/components/HtmlPreview.spec.ts)
- [packages/ui/tests/unit/composables/useAppPromptGardenImport.spec.ts](packages/ui/tests/unit/composables/useAppPromptGardenImport.spec.ts)
- [packages/ui/vite.config.ts](packages/ui/vite.config.ts)
- [packages/web/vite.config.ts](packages/web/vite.config.ts)
- [playwright.extension.config.ts](playwright.extension.config.ts)
- [releases/v2.10.1.en.md](releases/v2.10.1.en.md)
- [releases/v2.10.1.zh-CN.md](releases/v2.10.1.zh-CN.md)
- [releases/v2.11.10.en.md](releases/v2.11.10.en.md)
- [releases/v2.11.10.zh-CN.md](releases/v2.11.10.zh-CN.md)
- [releases/v2.12.0.en.md](releases/v2.12.0.en.md)
- [releases/v2.12.0.zh-CN.md](releases/v2.12.0.zh-CN.md)
- [releases/v2.13.0.en.md](releases/v2.13.0.en.md)
- [releases/v2.13.0.zh-CN.md](releases/v2.13.0.zh-CN.md)
- [scripts/check-extension-release-secrets.mjs](scripts/check-extension-release-secrets.mjs)
- [scripts/package-scripts.test.mjs](scripts/package-scripts.test.mjs)

</details>



## Purpose and Scope

The Prompt Optimizer codebase uses a `pnpm` monorepo structure separating core business logic, UI components, platform-specific wrappers (web, browser extension, Electron desktop), and the Model Context Protocol (MCP) server. This section provides a complete reference for the developer workflow, compilation pipelines, environment configurations, and build-time orchestration.

Sources: [package.json:1-12]()

---

## Package Manager and Workspace Configuration

The project relies strictly on **pnpm** workspaces (`pnpm@10.6.1`) to govern dependency resolution, hoisting boundaries, and inter-package linking across packages. Node.js `^24.22.1` is strictly enforced through engine constraints [package.json:5-10](). Internal workspace dependencies use the `workspace:*` specifier, enabling real-time local linking during development and builds as configured in workspace manifests like `packages/desktop/package.json` [packages/desktop/package.json:26-34]().

### Workspace Architecture & Code Mapping

Title: "Workspace Dependency and Build Pipeline Mapping"
```mermaid
graph TB
    Root["package.json"] --> RunMany["scripts/run-many.js"]
    RunMany --> Core["@prompt-optimizer/core\npackages/core/package.json"]
    RunMany --> UI["@prompt-optimizer/ui\npackages/ui/vite.config.ts"]
    RunMany --> Web["@prompt-optimizer/web\npackages/web/vite.config.ts"]
    RunMany --> Ext["@prompt-optimizer/extension\npackages/extension/vite.config.ts"]
    RunMany --> Desktop["@prompt-optimizer/desktop\npackages/desktop/package.json"]
    RunMany --> MCP["@prompt-optimizer/mcp-server\npackages/mcp-server/package.json"]

    Core --> CoreDist["packages/core/dist/"]
    UI --> UIDist["packages/ui/dist/"]
    Web --> WebDist["packages/web/dist/"]
    Ext --> ExtDist["packages/extension/dist/"]
    Desktop --> DeskDist["packages/desktop/dist/"]
    MCP --> MCPDist["packages/mcp-server/dist/"]

    UI -.->|"workspace:*"| Core
    Web -.->|"workspace:*"| UI
    Ext -.->|"workspace:*"| UI
    Desktop -.->|"workspace:*"| Core
    MCP -.->|"workspace:*"| Core
```

Sources: [package.json:1-10](), [packages/desktop/package.json:26-34]()

---

## Build Pipeline Architecture

The build pipeline leverages distinct compilation strategies optimized for each target environment: **tsup** for Node.js backend modules and **Vite** for frontend packages and applications.

### Build Tool Mapping to Code Entities

Title: "Build Tool Mapping to Code Entities"
```mermaid
graph LR
    subgraph "Node Context"
        CorePkg["@prompt-optimizer/core"]
        MCPPkg["@prompt-optimizer/mcp-server"]
    end

    subgraph "Frontend Context"
        UIPkg["@prompt-optimizer/ui\npackages/ui/vite.config.ts"]
        WebPkg["@prompt-optimizer/web\npackages/web/vite.config.ts"]
        ExtPkg["@prompt-optimizer/extension\npackages/extension/vite.config.ts"]
    end

    subgraph "Desktop Context"
        DeskPkg["@prompt-optimizer/desktop\npackages/desktop/package.json"]
    end

    TsupEngine["tsup\n(Node Bundler)"]
    ViteLibEngine["Vite Library Mode\npackages/ui/vite.config.ts"]
    ViteAppEngine["Vite App Mode\npackages/web/vite.config.ts"]
    ElectronBuilder["electron-builder\npackages/desktop/package.json"]

    CorePkg --> TsupEngine
    MCPPkg --> TsupEngine
    UIPkg --> ViteLibEngine
    WebPkg --> ViteAppEngine
    ExtPkg --> ViteAppEngine
    DeskPkg --> ViteAppEngine
    DeskPkg --> ElectronBuilder
```

**Build Tool Implementations**:
- **tsup**: Compiles `@prompt-optimizer/core` and `@prompt-optimizer/mcp-server` into CommonJS/ESM modules with type declarations.
- **Vite Library Mode**: `@prompt-optimizer/ui` compiles to `es` and `cjs` formats via `packages/ui/vite.config.ts` [packages/ui/vite.config.ts:16-22](), externalizing peer dependencies like `vue`, `vue-router`, and `@prompt-optimizer/core` [packages/ui/vite.config.ts:29-31](). It also supports watch mode with a specified build delay [packages/ui/vite.config.ts:23-27]().
- **Vite App Mode**: `@prompt-optimizer/web` and `@prompt-optimizer/extension` bundle single-page applications. The web configuration loads monorepo root environment files (`envDir`) and establishes module resolution aliases in `packages/web/vite.config.ts` [packages/web/vite.config.ts:9-18, 41-50](). The extension configuration targets popup entry points with basic SSL and relative base paths (`packages/extension/src/main.ts`) [packages/extension/src/main.ts:1-14]().
- **Electron Builder**: Packs the `@prompt-optimizer/desktop` distribution into native packages using configurations in `packages/desktop/package.json` [packages/desktop/package.json:14, 35-98]().

Sources: [packages/ui/vite.config.ts:1-46](), [packages/web/vite.config.ts:1-61](), [packages/desktop/package.json:1-106](), [packages/extension/src/main.ts:1-32]()

---

## Development Workflow and HMR

Development scripts coordinate multi-package watch modes and Hot Module Replacement (HMR).

### Development HMR and Rebuild Flow

Title: "Development HMR and Rebuild Flow"
```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant UI as "@prompt-optimizer/ui\npackages/ui/vite.config.ts"
    participant Web as "@prompt-optimizer/web\npackages/web/vite.config.ts"
    participant Browser as "Browser Client\nlocalhost:18181"

    Dev->>UI: "pnpm dev (Watch Mode)"
    UI->>UI: "vite build --watch"
    Dev->>Web: "pnpm dev (Dev Server)"
    Web->>Browser: "Serves index.html on port 18181"

    Note over Dev,Browser: "Developer edits UI component"
    Dev->>UI: "Modify packages/ui/src/**/*.vue"
    UI->>UI: "Rebuild package output"
    Web->>Web: "Detects workspace dependency change"
    Web->>Browser: "HMR Hot Module Replacement Update"
```

**Primary Development Commands**:
- `pnpm dev`: Cleans distributions, builds core/ui dependencies, and starts the development web server with workspace watching on port `18181` using concurrent tasks [package.json:22-24](), [packages/web/vite.config.ts:20-31]().
- `pnpm dev:desktop`: Initiates the Electron desktop application alongside the web development server [package.json:26-28](), [packages/desktop/package.json:16]().
- `pnpm dev:ext`: Starts the Chrome extension Vite build watch loop [package.json:25]().

Sources: [package.json:21-28](), [packages/web/vite.config.ts:19-32]()

---

## Testing Infrastructure and Gating Scripts

Quality enforcement relies on script validation suites defined at the root `package.json` and tested via `scripts/package-scripts.test.mjs`.

- `pnpm test:gate`: Executes core gate, UI tests, and web unit testing as part of daily continuous integration gates [package.json:46-50](), [scripts/package-scripts.test.mjs:56-67]().
- `pnpm test:repo`: Verifies workspace script consistency, locale parity, and runtime safety checks [package.json:31](), [scripts/package-scripts.test.mjs:35-40]().

Sources: [package.json:29-52](), [scripts/package-scripts.test.mjs:1-67]()

---

## Documentation Infrastructure (`mkdocs/`)

The documentation site is structured for bilingual support (`en` and `zh`) using MkDocs with the Material theme.

- **Configuration Files**: Managed through `mkdocs/mkdocs.yml` (production multi-language build) and `mkdocs/mkdocs-dev.yml` (streamlined development config).
- **Plugins**: Utilizes `search`, `i18n` (folder structure), and `mermaid2` for client-side diagram rendering.

Sources: [package.json:31]()

---

## Standalone Marketing Site (`site/`)

Located at the repository root, the `site/` directory contains a standalone Vite-powered marketing landing page managed independently with its own package configuration and styling setups.

- **Internationalization**: Implements localization maps supporting `zh-CN` and `en` for feature summaries, workflow guides, and entry points.
- **Analytics**: Integrates `@vercel/analytics` directly on initialization.

Sources: [package.json:1-12]()

---

## Utility Scripts and Release Checks (`scripts/`)

The `scripts/` directory houses maintenance utilities, check routines, and release helpers. A notable validation script is `scripts/check-extension-release-secrets.mjs`, which inspects built extension distributions to prevent accidental credential leaks [package.json:34]().

### Release Security Scan Architecture

Title: "Release Security Scan Flow"
```mermaid
graph TB
    CLI["node scripts/check-extension-release-secrets.mjs"] --> LoadTarget["Resolve packages/extension/dist/"]
    LoadTarget --> ParseEnv["Parse root .env and .env.local"]
    ParseEnv --> ListFiles["Recursive scan text files (.js, .html, .css, .json)"]
    ListFiles --> CheckPatterns["Regex Match API Keys\n(sk-, sk-or-v1-, xai-, UUIDs)"]
    CheckPatterns --> CheckBlocked["Check Blocked Literals\n(http://localhost:18300)"]
    CheckBlocked --> CheckEnv["Check Sensitive VITE_* Values"]
    CheckEnv --> Evaluator{{"Findings > 0?"}}
    Evaluator -->|Yes| Fail["Log errors and exit 1"]
    Evaluator -->|No| Pass["Pass validation"]
```

**Script Mechanics**:
- **File Targeting**: Scans all text-based assets (`.js`, `.html`, `.css`, `.json`, `.map`, `.mjs`, `.txt`) within the built distribution path.
- **Pattern Matching**: Evaluates regular expressions for OpenAI-compatible (`sk-`), OpenRouter (`sk-or-v1-`), xAI (`xai-`), and strict UUID secrets while exempting test placeholders.
- **Blocked Literals**: Rejects explicit development endpoints like `http://localhost:18300` in release packages.

Sources: [package.json:34](), [scripts/package-scripts.test.mjs:1-55]()

---

# Page: Core Services Layer

# Core Services Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/src/services/adapters/index.ts](packages/core/src/services/adapters/index.ts)
- [packages/core/src/services/compare/errors.ts](packages/core/src/services/compare/errors.ts)
- [packages/core/src/services/compare/index.ts](packages/core/src/services/compare/index.ts)
- [packages/core/src/services/compare/types.ts](packages/core/src/services/compare/types.ts)
- [packages/core/src/services/evaluation/errors.ts](packages/core/src/services/evaluation/errors.ts)
- [packages/core/src/services/history/errors.ts](packages/core/src/services/history/errors.ts)
- [packages/core/src/services/llm/errors.ts](packages/core/src/services/llm/errors.ts)
- [packages/core/src/services/model/errors.ts](packages/core/src/services/model/errors.ts)
- [packages/core/src/services/model/manager.ts](packages/core/src/services/model/manager.ts)
- [packages/core/src/services/model/types.ts](packages/core/src/services/model/types.ts)
- [packages/core/src/services/prompt/factory.ts](packages/core/src/services/prompt/factory.ts)
- [packages/core/src/services/shared/index.ts](packages/core/src/services/shared/index.ts)
- [packages/core/tests/unit/model/manager.test.ts](packages/core/tests/unit/model/manager.test.ts)
- [packages/ui/src/components/HistoryDrawer.vue](packages/ui/src/components/HistoryDrawer.vue)
- [packages/ui/src/components/Modal.vue](packages/ui/src/components/Modal.vue)
- [packages/ui/src/components/ModelManager.vue](packages/ui/src/components/ModelManager.vue)
- [packages/ui/src/components/TemplateManager.vue](packages/ui/src/components/TemplateManager.vue)
- [packages/ui/src/components/TemplateSelect.vue](packages/ui/src/components/TemplateSelect.vue)

</details>



The `@prompt-optimizer/core` package (located at `packages/core/`) implements all business logic for the Prompt Optimizer application. It provides platform-independent services for LLM interactions, prompt optimization, template management, history tracking, and data persistence. This package employs a service-oriented design with dependency injection, maintaining a strict separation of storage, configuration, and business logic. It is designed to be consumed by various frontends (Web, Electron, Chrome Extension) and servers (MCP Server).

## Package Structure

```
packages/core/
├── src/
│   ├── services/          # Core business logic services
│   │   ├── llm/          # LLM service and provider adapters [packages/core/src/services/llm/]()
│   │   ├── model/        # Model configuration management [packages/core/src/services/model/]()
│   │   ├── template/     # Template system [packages/core/src/services/template/]()
│   │   ├── prompt/       # Prompt optimization orchestration [packages/core/src/services/prompt/]()
│   │   ├── history/      # Version control and history [packages/core/src/services/history/]()
│   │   ├── storage/      # Storage abstraction layer [packages/core/src/services/storage/]()
│   │   ├── evaluation/   # Evaluation system [packages/core/src/services/evaluation/]()
│   │   ├── image/        # Image generation services [packages/core/src/services/image/]()
│   │   ├── image-model/  # Image model configuration [packages/core/src/services/image-model/]()
│   │   ├── prompt-model/ # Standardized prompt domain models [packages/core/src/services/prompt-model/]()
│   │   └── data/         # Data import/export orchestration [packages/core/src/services/data/]()
│   ├── utils/            # Shared utilities (environment, IPC) [packages/core/src/utils/]()
│   ├── constants/        # Error codes, storage keys [packages/core/src/constants/storage-keys.ts]()
│   └── index.ts          # Package exports [packages/core/src/index.ts]()
└── tests/                # Unit and integration tests [packages/core/tests/]()
```

Sources: [packages/core/src/index.ts:1-175](), [packages/core/src/services/model/manager.ts:30-44]()

## Service Architecture

### Service Dependency Graph

The core services follow a layered architecture where higher-level orchestrators depend on specialized business logic services. This design allows the MCP server and UI layer to reuse the same backend logic by instantiating core services through dependency injection.

Diagram Title: "Core Services Dependency Injection Architecture"
```mermaid
graph TB
    subgraph "OrchestrationLayer"
        PromptService["PromptService"]
        DataManager["DataManager"]
        EvaluationService["EvaluationService"]
    end
    
    subgraph "BusinessLogicLayer"
        LLMService["LLMService"]
        TemplateManager["TemplateManager"]
        HistoryManager["HistoryManager"]
        ModelManager["ModelManager"]
        ImageModelManager["ImageModelManager"]
    end
    
    subgraph "AdapterAndRegistryLayer"
        TextAdapterRegistry["TextAdapterRegistry"]
        StorageAdapter["StorageAdapter"]
    end
    
    subgraph "StorageLayer"
        IStorageProvider["IStorageProvider"]
    end
    
    PromptService --> LLMService
    PromptService --> TemplateManager
    PromptService --> HistoryManager
    PromptService --> ModelManager
    
    LLMService --> TextAdapterRegistry
    LLMService --> ModelManager
    
    DataManager --> ModelManager
    DataManager --> TemplateManager
    DataManager --> HistoryManager
    
    ModelManager --> StorageAdapter
    TemplateManager --> IStorageProvider
    HistoryManager --> StorageAdapter
    StorageAdapter --> IStorageProvider
```
Sources: [packages/core/src/services/model/manager.ts:30-44](), [packages/core/src/index.ts:20-53]()

### Natural Language Space to Code Entity Space Mappings

To bridge conceptual prompt engineering operations with concrete codebase implementations, the core services map natural language workflows directly to service classes and adapter structures.

Diagram Title: "Natural Language to Code Entity Mapping: Prompt & Model Operations"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Opt[""Prompt Optimization""]
        NL_Model[""Model Configuration""]
        NL_History[""Version Control Chain""]
    end

    subgraph "CodeEntitySpace"
        CE_Prompt["PromptService<br/>packages/core/src/services/prompt/service.ts"]
        CE_Model["ModelManager<br/>packages/core/src/services/model/manager.ts"]
        CE_History["HistoryManager<br/>packages/core/src/services/history/manager.ts"]
    end

    NL_Opt --> CE_Prompt
    NL_Model --> CE_Model
    NL_History --> CE_History
```
Sources: [packages/core/src/services/model/manager.ts:30-44](), [packages/core/src/index.ts:33-151]()

Diagram Title: "Natural Language to Code Entity Mapping: Templates & Storage"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Template[""Template Management""]
        NL_Storage[""Data Persistence & Storage""]
        NL_Eval[""Prompt Evaluation""]
    end

    subgraph "CodeEntitySpace"
        CE_Template["TemplateManager<br/>packages/core/src/services/template/manager.ts"]
        CE_Storage["StorageAdapter<br/>packages/core/src/services/storage/adapter.ts"]
        CE_Eval["EvaluationService<br/>packages/core/src/services/evaluation/"]
    end

    NL_Template --> CE_Template
    NL_Storage --> CE_Storage
    NL_Eval --> CE_Eval
```
Sources: [packages/core/src/index.ts:20-31](), [packages/core/src/services/model/manager.ts:36-39]()

## Core Sub-Services and Child Pages

### 2.1 Model Configuration Management
`ModelManager` and `ImageModelManager` handle CRUD operations, text/image model config structures (`TextModelConfig`, `ImageModelConfig`), legacy format migration, auto-enablement, and metadata refresh. For details, see [Model Configuration Management](#2.1).
Sources: [packages/core/src/services/model/types.ts:43-75](), [packages/core/src/services/model/manager.ts:30-44]()

### 2.2 LLM Service and Provider Adapters
`LLMService` abstracts underlying provider interactions using an adapter registry pattern (`TextAdapterRegistry`) supporting streaming, tool calls, and reasoning tokens. For details, see [LLM Service and Provider Adapters](#2.2).
Sources: [packages/core/src/index.ts:38-53]()

### 2.3 Template System
`TemplateManager` manages optimization, iteration, and evaluation templates in simple or advanced message-based formats, processed via `TemplateProcessor`. For details, see [Template System](#2.3).
Sources: [packages/core/src/index.ts:20-31]()

### 2.4 Prompt Optimization Service
`PromptService` acts as the primary high-level orchestrator coordinating `LLMService`, `TemplateManager`, and `HistoryManager` for `optimizePrompt`, `iteratePrompt`, and test workflows. For details, see [Prompt Optimization Service](#2.4).
Sources: [packages/core/src/index.ts:146-152]()

### 2.5 History and Version Control
`HistoryManager` manages `PromptRecordChain` version tracking (`v0`, `v1`, `v2...`), chain ID generation, and persistence. For details, see [History and Version Control](#2.5).
Sources: [packages/core/src/index.ts:32-37]()

### 2.6 Variable Management System
Handles the three-tier variable system (global, temporary, predefined), variable extraction, and smart value generation. For details, see [Variable Management System](#2.6).
Sources: [packages/core/src/index.ts:20-31]()

### 2.7 Data Persistence and Storage
Provides abstraction via `IStorageProvider`, `StorageAdapter`, `DexieStorageProvider`, `LocalStorageProvider`, `MemoryStorageProvider`, and `FileStorageProvider` (Electron). For details, see [Data Persistence and Storage](#2.7).
Sources: [packages/core/src/index.ts:128-144]()

### 2.8 Evaluation System
`EvaluationService` supports prompt scoring, improvement suggestions, and comparison sub-systems. For details, see [Evaluation System](#2.8).
Sources: [packages/core/src/index.ts:156-160]()

### 2.9 Favorites and External Prompt Integration
`FavoriteManager` handles category management, reproducibility, and Prompt Garden import integration. For details, see [Favorites and External Prompt Integration](#2.9).
Sources: [packages/core/src/index.ts:1-25]()

### 2.10 Prompt Model Standardization Layer
Normalizes prompt data across workspaces via `PromptContract`, `PromptContent`, and session registries. For details, see [Prompt Model Standardization Layer](#2.10).
Sources: [packages/core/src/index.ts:153-155]()

### 2.11 Image Generation and Understanding Services
`ImageService` coordinates image generation adapters along with input normalization, image understanding, and specific prompt composition templates. For details, see [Image Generation and Understanding Services](#2.11).
Sources: [packages/core/src/index.ts:85-127]()

---

# Page: Model Configuration Management

# Model Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [env.local.example](env.local.example)
- [mkdocs/docs/en/deployment/docker-advanced.md](mkdocs/docs/en/deployment/docker-advanced.md)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/src/services/image-model/defaults.ts](packages/core/src/services/image-model/defaults.ts)
- [packages/core/src/services/image/adapters/registry.ts](packages/core/src/services/image/adapters/registry.ts)
- [packages/core/src/services/llm/adapters/registry.ts](packages/core/src/services/llm/adapters/registry.ts)
- [packages/core/src/services/model/converter.ts](packages/core/src/services/model/converter.ts)
- [packages/core/src/services/model/defaults.ts](packages/core/src/services/model/defaults.ts)
- [packages/core/src/services/model/manager.ts](packages/core/src/services/model/manager.ts)
- [packages/core/src/services/model/metadata-resolver.ts](packages/core/src/services/model/metadata-resolver.ts)
- [packages/core/src/services/model/model-utils.ts](packages/core/src/services/model/model-utils.ts)
- [packages/core/src/services/model/types.ts](packages/core/src/services/model/types.ts)
- [packages/core/src/utils/environment.ts](packages/core/src/utils/environment.ts)
- [packages/core/tests/unit/image/image-adapter-registry.test.ts](packages/core/tests/unit/image/image-adapter-registry.test.ts)
- [packages/core/tests/unit/image/image-default-models.test.ts](packages/core/tests/unit/image/image-default-models.test.ts)
- [packages/core/tests/unit/llm/registry.test.ts](packages/core/tests/unit/llm/registry.test.ts)
- [packages/core/tests/unit/model/defaults.test.ts](packages/core/tests/unit/model/defaults.test.ts)
- [packages/core/tests/unit/model/manager.parameter-compatibility.test.ts](packages/core/tests/unit/model/manager.parameter-compatibility.test.ts)
- [packages/core/tests/unit/model/manager.test.ts](packages/core/tests/unit/model/manager.test.ts)
- [packages/core/tests/unit/model/model-utils.test.ts](packages/core/tests/unit/model/model-utils.test.ts)
- [packages/core/tests/unit/model/parameter-definition-compatibility.test.ts](packages/core/tests/unit/model/parameter-definition-compatibility.test.ts)
- [packages/core/tests/unit/utils/environment.test.ts](packages/core/tests/unit/utils/environment.test.ts)
- [packages/ui/src/components/HistoryDrawer.vue](packages/ui/src/components/HistoryDrawer.vue)
- [packages/ui/src/components/Modal.vue](packages/ui/src/components/Modal.vue)
- [packages/ui/src/components/ModelManager.vue](packages/ui/src/components/ModelManager.vue)
- [packages/ui/src/components/TemplateManager.vue](packages/ui/src/components/TemplateManager.vue)
- [packages/ui/src/components/TemplateSelect.vue](packages/ui/src/components/TemplateSelect.vue)
- [packages/ui/src/composables/model/useModelAdvancedParameters.ts](packages/ui/src/composables/model/useModelAdvancedParameters.ts)
- [packages/ui/tests/unit/composables/useTextModelManager.parameter-compatibility.spec.ts](packages/ui/tests/unit/composables/useTextModelManager.parameter-compatibility.spec.ts)

</details>



## Purpose and Scope

This document details the Model Configuration Management subsystem, which handles both text and image model configurations across the Prompt Optimizer application. Two primary manager services drive this subsystem:
- `ModelManager` (for text models): Manages `TextModelConfig` structures, provider adapters, connection profiles, and lifecycle operations [packages/core/src/services/model/manager.ts:28-42]().
- `ImageModelManager` (for image models): Manages `ImageModelConfig` structures for image generation capabilities [packages/core/src/index.ts:86-86]().

**Key Responsibilities:**
- Managing `TextModelConfig` and `ImageModelConfig` schemas under a unified three-layer architecture [packages/core/src/services/model/types.ts:43-75]().
- Initializing built-in provider defaults from environment variables (`VITE_*`), including providers such as Grok, Chrome Built-in AI (`chrome-built-in`), Xiaomi MiMo Token Plan, and MiniMax [packages/core/src/services/model/defaults.ts:13-28]().
- Migrating legacy data formats into modern configuration structures during initialization [packages/core/src/services/model/manager.ts:113-130]().
- Hardening against malformed configurations and performing automatic identity normalization [packages/core/src/services/model/manager.ts:132-161]().
- Auto-enabling built-in models when corresponding API keys or required credentials are detected in the environment [packages/core/src/services/model/manager.ts:168-188]().
- Providing full CRUD operations, clone utilities, and connection testing for custom and built-in models [packages/core/tests/unit/model/manager.test.ts:57-95]().
- Supporting custom request headers, JSON parameter toggle values, and provider pill selectors [packages/core/src/services/model/defaults.ts:131-155]().

**Three-Layer Architecture Pattern:**
The configuration model strictly follows a Provider → Model → Configuration hierarchy:
1. **Provider Layer**: Represents service provider metadata (e.g., OpenAI, Gemini, Grok, Anthropic) [packages/core/src/services/model/types.ts:14-16]().
2. **Model Layer**: Represents specific model capabilities, token limits, and parameter definitions [packages/core/src/services/model/types.ts:21-33]().
3. **Configuration Layer**: User-specific configuration instances combining connection endpoints, credentials, enabled states, and parameter overrides [packages/core/src/services/model/types.ts:43-75]().

Sources: [packages/core/src/services/model/manager.ts:28-42](), [packages/core/src/services/model/defaults.ts:13-28](), [packages/core/src/services/model/types.ts:14-75]().

---

## Architecture Overview

### System Entity Mapping
The following diagram bridges the natural language space to the codebase entity space, mapping runtime model management components across UI layers, core services (`ModelManager`, `ImageModelManager`), registry classes, and storage adapters.

Title: "Model Management System Architecture"
```mermaid
graph TB
    subgraph "UI_Layer [packages/ui/src/components]"
        TextModelManagerUI["TextModelManager.vue"]
        ImageModelManagerUI["ImageModelManager.vue"]
        TextModelEditModal["TextModelEditModal.vue"]
    end
    
    subgraph "Core_Services [packages/core/src/services]"
        ModelManager["ModelManager_class"]
        ImageModelManager["ImageModelManager_class"]
        TextAdapterRegistry["TextAdapterRegistry_class"]
        StorageAdapter["StorageAdapter_class"]
    end
    
    subgraph "Storage_Backends [packages/core/src/services/storage]"
        Dexie["DexieStorageProvider"]
        FileStorage["FileStorageProvider"]
        MemoryStorage["MemoryStorageProvider"]
    end
    
    subgraph "Configuration_Logic [packages/core/src/services/model]"
        DefaultModels["getDefaultTextModels_func"]
        Converter["converter_module"]
        MetadataResolver["metadata_resolver_module"]
    end
    
    TextModelManagerUI --> TextModelEditModal
    TextModelManagerUI --> ModelManager
    ImageModelManagerUI --> ImageModelManager
    
    ModelManager --> TextAdapterRegistry
    ImageModelManager --> TextAdapterRegistry
    ModelManager --> StorageAdapter
    ModelManager --> DefaultModels
    ModelManager --> MetadataResolver
    
    StorageAdapter --> Dexie
    StorageAdapter --> FileStorage
    StorageAdapter --> MemoryStorage
```
Sources: [packages/core/src/services/model/manager.ts:28-42](), [packages/core/src/services/model/defaults.ts:81-83](), [packages/core/src/services/llm/adapters/registry.ts:31-39]().

---

## Configuration Data Structures

### TextModelConfig Structure
The `TextModelConfig` interface defines the authoritative configuration schema for text generation models.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique configuration key in storage (e.g., "openai", "custom") [packages/core/src/services/model/types.ts:44]() |
| `name` | `string` | User-visible display name [packages/core/src/services/model/types.ts:45]() |
| `enabled` | `boolean` | Indicates whether the model configuration is active for prompt execution [packages/core/src/services/model/types.ts:46]() |
| `activationState` | `object` | Tracks `userConfigured` and `autoEnabledBy` flags [packages/core/src/services/model/types.ts:47-50]() |
| `providerId` | `string` | Authoritative provider identifier [packages/core/src/services/model/types.ts:55]() |
| `modelId` | `string` | Authoritative model identifier [packages/core/src/services/model/types.ts:60]() |
| `providerMeta` | `TextProvider` | Embedded metadata of the underlying provider [packages/core/src/services/model/types.ts:61]() |
| `modelMeta` | `TextModel` | Embedded metadata and capabilities of the model [packages/core/src/services/model/types.ts:62]() |
| `connectionConfig` | `object` | Connection parameters including `apiKey`, `baseURL`, and custom fields [packages/core/src/services/model/types.ts:63-67]() |
| `paramOverrides` | `Record<string, unknown>` | Unified overrides for model parameters [packages/core/src/services/model/types.ts:68]() |

Sources: [packages/core/src/services/model/types.ts:43-75]().

### ImageModelConfig Structure and Entity Relationships
The following class diagram illustrates the code-level relationship between `ImageModelConfig`, its provider metadata, and image models.

Title: "Image Configuration Entity Relationships"
```mermaid
classDiagram
    class ImageModelConfig {
        +string id
        +string name
        +string providerId
        +string modelId
        +boolean enabled
        +ImageProvider providerMeta
        +ImageModel modelMeta
        +ConnectionConfig connectionConfig
    }
    
    class ImageProvider {
        +string id
        +string name
        +boolean requiresApiKey
        +string defaultBaseURL
    }
    
    class ImageModel {
        +string id
        +string name
        +ImageCapabilities capabilities
        +ParameterDefinition[] parameterDefinitions
    }
    
    ImageModelConfig --> ImageProvider : "providerMeta"
    ImageModelConfig --> ImageModel : "modelMeta"
```
Sources: [packages/core/src/index.ts:86-118]()

---

## Initialization and Default Generation

### Default Model Creation Flow
When `ModelManager` initializes, it ensures all built-in provider definitions are present in storage without overwriting user customizations.

1. **Environment Synchronization**: In Electron renderer contexts, `ModelManager` invokes `ElectronConfigManager.getInstance().syncFromMainProcess()` to pull API keys and endpoint settings [packages/core/src/services/model/manager.ts:86-91]().
2. **Default Text Models Generation**: `getDefaultTextModels()` maps environment keys defined in `PROVIDER_ENV_KEYS` (including OpenAI, Anthropic, DeepSeek, Grok, and Xiaomi MiMo Token Plan) to adapter defaults [packages/core/src/services/model/defaults.ts:13-28]().
3. **Chrome Built-in AI Setup**: Registers the local Gemini Nano provider (`chrome-built-in`) with specialized activation states and safe fallback handling [packages/core/src/services/model/defaults.ts:180-186]().
4. **Custom OpenAI Compatible Provider**: Configures custom endpoints via `VITE_CUSTOM_API_*` variables and optional parsed `VITE_CUSTOM_API_HEADERS` [packages/core/src/services/model/defaults.ts:126-155]().

### Auto-Enable Logic and Backfilling
The manager evaluates required connection fields (e.g., `apiKey` or `accountId` for Cloudflare) to determine if a built-in model should be auto-enabled upon environment detection [packages/core/src/services/model/defaults.ts:56-62](). Missing connection attributes in existing stored configs are automatically backfilled [packages/core/src/services/model/manager.ts:175-185]().

Sources: [packages/core/src/services/model/manager.ts:81-185](), [packages/core/src/services/model/defaults.ts:13-123]().

---

## Configuration Operations and UI Integration

### CRUD Operations
`ModelManager` and `ImageModelManager` expose standard asynchronous CRUD interfaces backed by `StorageAdapter`:
- `addModel(key, config)`: Validates configuration integrity, checks for key collisions or metadata mismatches, and persists the entry [packages/core/tests/unit/model/manager.test.ts:58-80]().
- `updateModel(key, updates)`: Merges partial configuration updates while preserving identity constraints.
- `deleteModel(key)`: Removes the configuration entry from underlying storage.

### User Interface Subsystems
- **ModelManager Component**: Implements tabbed navigation across text, image, and function model configurations with desktop network settings access [packages/ui/src/components/ModelManager.vue:43-88]().
- **Custom Request Headers**: Managed via dedicated configuration sections with validation against forbidden headers [packages/core/src/services/model/defaults.ts:131-155]().
- **JSON Parameter Values**: Advanced parameters support string or JSON object parsing with validation indicators.

Sources: [packages/core/tests/unit/model/manager.test.ts:57-95](), [packages/ui/src/components/ModelManager.vue:1-115]().

---

## Migration and Hardening

### Malformed Configuration Hardening
During initialization, the manager checks stored records against current defaults and applies structural patches:
- **DeepSeek & Provider Metadata Patching**: Resolves missing `providerMeta` or `modelMeta` blocks using `TextAdapterRegistry` [packages/core/src/services/model/manager.ts:132-161]().
- **Identity Normalization**: Reconciles explicit vs. inferred model identities (`providerId` and `modelId`) [packages/core/src/services/model/manager.ts:11-23]().
- **Built-in Model Upgrades**: Automatically upgrades legacy built-in model identifiers to modern defaults without overwriting user connection settings [packages/core/src/services/model/manager.ts:119-130]().
- **Legacy Format Conversion**: Detects pre-v2.0 legacy configurations and transforms them into standard `TextModelConfig` objects [packages/core/src/services/model/manager.ts:11-16]().

Sources: [packages/core/src/services/model/manager.ts:11-16](), [packages/core/src/services/model/manager.ts:113-161]().

---

# Page: LLM Service and Provider Adapters

# LLM Service and Provider Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/services/llm/adapters/anthropic-adapter.ts](packages/core/src/services/llm/adapters/anthropic-adapter.ts)
- [packages/core/src/services/llm/adapters/gemini-adapter.ts](packages/core/src/services/llm/adapters/gemini-adapter.ts)
- [packages/core/src/services/llm/adapters/minimax-adapter.ts](packages/core/src/services/llm/adapters/minimax-adapter.ts)
- [packages/core/src/services/llm/adapters/modelscope-adapter.ts](packages/core/src/services/llm/adapters/modelscope-adapter.ts)
- [packages/core/src/services/llm/adapters/openai-adapter.ts](packages/core/src/services/llm/adapters/openai-adapter.ts)
- [packages/core/src/services/llm/service.ts](packages/core/src/services/llm/service.ts)
- [packages/core/src/services/llm/types.ts](packages/core/src/services/llm/types.ts)
- [packages/core/src/services/model/advancedParameterDefinitions.ts](packages/core/src/services/model/advancedParameterDefinitions.ts)
- [packages/core/src/services/model/validation.ts](packages/core/src/services/model/validation.ts)
- [packages/core/src/services/shared/types.ts](packages/core/src/services/shared/types.ts)
- [packages/core/tests/integration/llm/adapters.integration.test.ts](packages/core/tests/integration/llm/adapters.integration.test.ts)
- [packages/core/tests/integration/llm/common.test.js](packages/core/tests/integration/llm/common.test.js)
- [packages/core/tests/integration/llm/custom.test.js](packages/core/tests/integration/llm/custom.test.js)
- [packages/core/tests/integration/llm/deepseek.test.js](packages/core/tests/integration/llm/deepseek.test.js)
- [packages/core/tests/integration/llm/gemini-new-sdk.test.ts](packages/core/tests/integration/llm/gemini-new-sdk.test.ts)
- [packages/core/tests/integration/llm/gemini.test.js](packages/core/tests/integration/llm/gemini.test.js)
- [packages/core/tests/integration/model/migration.integration.test.ts](packages/core/tests/integration/model/migration.integration.test.ts)
- [packages/core/tests/integration/regression.test.ts](packages/core/tests/integration/regression.test.ts)
- [packages/core/tests/setup.js](packages/core/tests/setup.js)
- [packages/core/tests/unit/llm/anthropic-adapter.test.ts](packages/core/tests/unit/llm/anthropic-adapter.test.ts)
- [packages/core/tests/unit/llm/gemini-adapter.test.ts](packages/core/tests/unit/llm/gemini-adapter.test.ts)
- [packages/core/tests/unit/llm/minimax-adapter.test.ts](packages/core/tests/unit/llm/minimax-adapter.test.ts)
- [packages/core/tests/unit/llm/modelscope-adapter.test.ts](packages/core/tests/unit/llm/modelscope-adapter.test.ts)
- [packages/core/tests/unit/llm/openai-adapter.test.ts](packages/core/tests/unit/llm/openai-adapter.test.ts)
- [packages/core/tests/unit/llm/service.test.ts](packages/core/tests/unit/llm/service.test.ts)
- [packages/core/vitest.config.js](packages/core/vitest.config.js)
- [packages/ui/tests/setup.ts](packages/ui/tests/setup.ts)
- [packages/ui/tests/unit/components.test.js](packages/ui/tests/unit/components.test.js)
- [packages/ui/tests/unit/variable-extraction/codemirror-extensions.spec.ts](packages/ui/tests/unit/variable-extraction/codemirror-extensions.spec.ts)

</details>



## Purpose and Scope

This page documents the LLM Service architecture and the provider adapter system that enables Prompt Optimizer to communicate with multiple AI providers through a unified interface. The service layer handles message sending, streaming responses, tool calls, reasoning tokens, and connection validation.

Supported providers include OpenAI, Gemini, Anthropic, Ollama, DeepSeek, SiliconFlow, Zhipu, DashScope, OpenRouter, ModelScope, Cloudflare, Grok, Chrome built-in AI, and MiniMax (with M3 default).

Sources: [packages/core/src/services/llm/types.ts:26-51](), [packages/core/src/services/llm/types.ts:195-250]()

---

## Architecture Overview

The LLM Service implements a three-tier adapter architecture that separates concerns:

1.  **Provider Layer** (`TextProvider`): Static metadata about AI services (API endpoints, capabilities, CORS restrictions) [packages/core/src/services/llm/types.ts:26-51]().
2.  **Model Layer** (`TextModel`): Model-specific capabilities (tools, reasoning) and parameter schemas [packages/core/src/services/llm/types.ts:59-81]().
3.  **Configuration Layer** (`TextModelConfig`): User-specific connection settings (API keys, base URLs) and parameter overrides [packages/core/src/services/llm/types.ts:88-88]().

### System Entity Mapping

The following diagram bridges the natural language concepts to the specific code entities used in the repository.

Title: LLM Service Entity Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        UserRequest["User Request"]
        AIProvider["AI Provider (e.g. OpenAI)"]
        AIModel["AI Model (e.g. Claude Sonnet 5)"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (@prompt-optimizer/core)"]
        LLMSVC["ILLMService (types.ts)"]
        ADAPTER["ITextProviderAdapter (types.ts)"]
        T_PROV["TextProvider (types.ts)"]
        T_MOD["TextModel (types.ts)"]
        T_CONF["TextModelConfig (types.ts)"]
        REGISTRY["TextAdapterRegistry (registry.ts)"]
    end

    UserRequest --> LLMSVC
    LLMSVC --> REGISTRY
    REGISTRY --> ADAPTER
    ADAPTER --> T_PROV
    ADAPTER --> T_MOD
    LLMSVC --> T_CONF
```
Sources: [packages/core/src/services/llm/types.ts:26-88](), [packages/core/src/services/llm/types.ts:195-250]()

---

## Core Service: ILLMService and Execution

The service orchestration layer handles validation, adapter routing, and request execution across platforms.

### Key Responsibilities

| Responsibility | Implementation |
| :--- | :--- |
| **Message Validation** | Validates message roles (`system`, `user`, `assistant`, `tool`) and content structures [packages/core/src/services/llm/types.ts:113-126](). |
| **Config Validation** | Validates provider metadata and ensures model activation states [packages/core/src/services/llm/types.ts:88-88](). |
| **Adapter Routing** | Resolves adapters via `TextAdapterRegistry` using `providerMeta.id` [packages/core/src/services/llm/types.ts:263-285](). |
| **Connection Testing** | `testConnection()` validates remote endpoints independently of model state [packages/core/src/services/llm/types.ts:238-240](). |

Sources: [packages/core/src/services/llm/types.ts:195-250]()

### Public Interface & Request Flow

The service exposes methods for structured responses, streaming, and tool calls.

Title: Request Execution and Streaming Flow
```mermaid
graph TB
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        UserPromptInput["User Prompt Input"]
        StreamingOutput["Streaming Output Display"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (@prompt-optimizer/core)"]
        S_METHOD["ILLMService.sendMessageStream() (types.ts)"]
        VAL_MSG["Message Validation (types.ts)"]
        REG_GET["TextAdapterRegistry (registry.ts)"]
        ADP_EXEC["ITextProviderAdapter.sendMessageStream() (types.ts)"]
        HANDLERS["StreamHandlers (types.ts)"]
    end

    UserPromptInput --> S_METHOD
    S_METHOD --> VAL_MSG
    VAL_MSG --> REG_GET
    REG_GET --> ADP_EXEC
    ADP_EXEC --> HANDLERS
    HANDLERS --> StreamingOutput
```
Sources: [packages/core/src/services/llm/types.ts:159-234]()

---

## Adapter Pattern Implementation

### ITextProviderAdapter Interface
Each AI provider implements `ITextProviderAdapter` to abstract SDK and network details [packages/core/src/services/llm/types.ts:263-285]().

-   **`getProvider()`**: Returns `TextProvider` metadata including `corsRestricted` status and `connectionSchema` [packages/core/src/services/llm/types.ts:263-268]().
-   **`getModels()`**: Returns a static list of supported models [packages/core/src/services/llm/types.ts:270-274]().
-   **`getModelsAsync()`**: Optional asynchronous method to fetch models dynamically from remote provider APIs [packages/core/src/services/llm/types.ts:276-281]().

Sources: [packages/core/src/services/llm/types.ts:263-285]()

### Registry System
The adapter registry indexes providers to instantiate matching adapters on demand.

| Provider ID | Adapter Class | Characteristics |
| :--- | :--- | :--- |
| `openai` | `OpenAIAdapter` | Standard OpenAI & compatible API wrapper [packages/core/src/services/llm/adapters/openai-adapter.ts:83-83]() |
| `anthropic` | `AnthropicAdapter` | Official Anthropic SDK wrapper [packages/core/src/services/llm/adapters/anthropic-adapter.ts:34-34]() |
| `minimax` | `MinimaxAdapter` | MiniMax models with M3 default [packages/core/src/services/llm/adapters/minimax-adapter.ts:60-60]() |
| `gemini` | `GeminiAdapter` | Google GenAI SDK wrapper [packages/core/src/services/llm/adapters/gemini-adapter.ts:81-81]() |
| `modelscope` | `ModelScopeAdapter` | ModelScope API-Inference service wrapper [packages/core/src/services/llm/adapters/modelscope-adapter.ts:41-41]() |

Sources: [packages/core/src/services/llm/adapters/openai-adapter.ts:83-83](), [packages/core/src/services/llm/adapters/minimax-adapter.ts:60-60](), [packages/core/src/services/llm/adapters/anthropic-adapter.ts:34-34](), [packages/core/src/services/llm/adapters/gemini-adapter.ts:81-81](), [packages/core/src/services/llm/adapters/modelscope-adapter.ts:41-41]()

---

## Provider Specifics

### OpenAI Adapter
The `OpenAIAdapter` [packages/core/src/services/llm/adapters/openai-adapter.ts:83-83]() supports official OpenAI APIs and compatible endpoints.
-   **Dynamic Models**: Uses `openai.models.list()` to populate model lists [packages/core/src/services/llm/adapters/openai-adapter.ts:140-148]().
-   **CORS Handling**: Detects cross-origin connection failures and outputs targeted error logs [packages/core/src/services/llm/adapters/openai-adapter.ts:169-179]().
-   **Models**: Supports models such as `gpt-5.6-terra`, `gpt-6-astra`, and `gpt-5.6-luna` with configurable `reasoning_effort` [packages/core/src/services/llm/adapters/openai-adapter.ts:28-68]().

Sources: [packages/core/src/services/llm/adapters/openai-adapter.ts:28-179]()

### Anthropic Adapter
The `AnthropicAdapter` [packages/core/src/services/llm/adapters/anthropic-adapter.ts:34-34]() uses `@anthropic-ai/sdk`.
-   **Token Limits**: Enforces a default `max_tokens` of 8192 for non-streaming requests [packages/core/src/services/llm/adapters/anthropic-adapter.ts:19-20]().
-   **Adaptive Thinking**: Supports reasoning parameter mapping for newer Claude models like `claude-sonnet-5` and `claude-opus-5` [packages/core/src/services/llm/adapters/anthropic-adapter.ts:67-92]().

Sources: [packages/core/src/services/llm/adapters/anthropic-adapter.ts:19-92]()

### MiniMax Adapter
The `MinimaxAdapter` [packages/core/src/services/llm/adapters/minimax-adapter.ts:60-60]() extends `OpenAIAdapter`.
-   **Default Model**: `MiniMax-M3` acts as the flagship default model with reasoning capabilities [packages/core/src/services/llm/adapters/minimax-adapter.ts:29-37]().
-   **Regional Endpoints**: Supports `global_en` (`https://api.minimax.io/v1`) and `cn_zh` (`https://api.minimaxi.com/v1`) [packages/core/src/services/llm/adapters/minimax-adapter.ts:12-25]().

Sources: [packages/core/src/services/llm/adapters/minimax-adapter.ts:12-60]()

### Gemini and ModelScope Adapters
-   **GeminiAdapter**: Integrates with `@google/genai` to support `models.list()`, structured content inputs, and thinking configs [packages/core/src/services/llm/adapters/gemini-adapter.ts:81-155]().
-   **ModelScopeAdapter**: Extends `OpenAIAdapter` to support ModelScope API-Inference services with community-hosted open models [packages/core/src/services/llm/adapters/modelscope-adapter.ts:41-83]().

Sources: [packages/core/src/services/llm/adapters/gemini-adapter.ts:81-155](), [packages/core/src/services/llm/adapters/modelscope-adapter.ts:41-83]()

---

## Streaming, Tool Calls, and Reasoning

### StreamHandlers
The `StreamHandlers` interface defines callbacks for real-time UI ingestion [packages/core/src/services/llm/types.ts:159-178]():
-   **`onToken`**: Receives incremental content deltas [packages/core/src/services/llm/types.ts:165-165]().
-   **`onReasoningToken`**: Receives reasoning or "thinking" tokens [packages/core/src/services/llm/types.ts:168-168]().
-   **`onToolCall`**: Handles structured function/tool call chunks [packages/core/src/services/llm/types.ts:171-171]().

Sources: [packages/core/src/services/llm/types.ts:159-178]()

---

## Provider Error Detail Formatting

Adapters implement granular error checking to distinguish between network failures, CORS restrictions, and API-level rejection codes:
-   `APIError` wraps raw provider error payloads or HTTP status errors (e.g., Anthropic status codes or OpenAI error JSON blocks) [packages/core/src/services/llm/adapters/openai-adapter.ts:182-187](), [packages/core/src/services/llm/adapters/anthropic-adapter.ts:150-154]().
-   Connection checks explicitly evaluate fetch failures to surface clear messages for user debugging [packages/core/src/services/llm/adapters/openai-adapter.ts:169-179]().

Sources: [packages/core/src/services/llm/adapters/openai-adapter.ts:169-187](), [packages/core/src/services/llm/adapters/anthropic-adapter.ts:150-154]()

---

# Page: Template System

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/archives/119-csp-safe-template-processing/README.md](docs/archives/119-csp-safe-template-processing/README.md)
- [docs/archives/119-csp-safe-template-processing/experience.md](docs/archives/119-csp-safe-template-processing/experience.md)
- [docs/archives/119-csp-safe-template-processing/implementation.md](docs/archives/119-csp-safe-template-processing/implementation.md)
- [docs/archives/119-csp-safe-template-processing/technical-details.md](docs/archives/119-csp-safe-template-processing/technical-details.md)
- [packages/core/src/services/favorite/storage-guards.ts](packages/core/src/services/favorite/storage-guards.ts)
- [packages/core/src/services/storage/startup-safety-check.ts](packages/core/src/services/storage/startup-safety-check.ts)
- [packages/core/src/services/template/default-templates/evaluation/image/builders.ts](packages/core/src/services/template/default-templates/evaluation/image/builders.ts)
- [packages/core/src/services/template/default-templates/evaluation/image/text2image/evaluation-prompt-iterate.ts](packages/core/src/services/template/default-templates/evaluation/image/text2image/evaluation-prompt-iterate.ts)
- [packages/core/src/services/template/default-templates/evaluation/image/text2image/evaluation-prompt-iterate_en.ts](packages/core/src/services/template/default-templates/evaluation/image/text2image/evaluation-prompt-iterate_en.ts)
- [packages/core/src/services/template/default-templates/evaluation/image/text2image/index.ts](packages/core/src/services/template/default-templates/evaluation/image/text2image/index.ts)
- [packages/core/src/services/template/default-templates/evaluation/index.ts](packages/core/src/services/template/default-templates/evaluation/index.ts)
- [packages/core/src/services/template/default-templates/index.ts](packages/core/src/services/template/default-templates/index.ts)
- [packages/core/src/services/template/default-templates/user-optimize/user-prompt-basic.ts](packages/core/src/services/template/default-templates/user-optimize/user-prompt-basic.ts)
- [packages/core/src/services/template/default-templates/user-optimize/user-prompt-basic_en.ts](packages/core/src/services/template/default-templates/user-optimize/user-prompt-basic_en.ts)
- [packages/core/src/services/template/default-templates/user-optimize/user-prompt-planning.ts](packages/core/src/services/template/default-templates/user-optimize/user-prompt-planning.ts)
- [packages/core/src/services/template/default-templates/user-optimize/user-prompt-planning_en.ts](packages/core/src/services/template/default-templates/user-optimize/user-prompt-planning_en.ts)
- [packages/core/src/services/template/default-templates/user-optimize/user-prompt-professional.ts](packages/core/src/services/template/default-templates/user-optimize/user-prompt-professional.ts)
- [packages/core/src/services/template/default-templates/user-optimize/user-prompt-professional_en.ts](packages/core/src/services/template/default-templates/user-optimize/user-prompt-professional_en.ts)
- [packages/core/src/services/template/minimal.ts](packages/core/src/services/template/minimal.ts)
- [packages/core/src/services/template/processor.ts](packages/core/src/services/template/processor.ts)
- [packages/core/src/services/template/static-loader.ts](packages/core/src/services/template/static-loader.ts)
- [packages/core/tests/unit/evaluation/prompt-iterate-templates.test.ts](packages/core/tests/unit/evaluation/prompt-iterate-templates.test.ts)
- [packages/core/tests/unit/favorite/storage-guards.test.ts](packages/core/tests/unit/favorite/storage-guards.test.ts)
- [packages/core/tests/unit/preference/service.test.ts](packages/core/tests/unit/preference/service.test.ts)
- [packages/core/tests/unit/storage/startup-safety-check.test.ts](packages/core/tests/unit/storage/startup-safety-check.test.ts)
- [packages/core/tests/unit/template/extension-environment.test.ts](packages/core/tests/unit/template/extension-environment.test.ts)
- [packages/core/tests/unit/template/image-evaluation-templates.test.ts](packages/core/tests/unit/template/image-evaluation-templates.test.ts)
- [packages/core/tests/unit/template/minimal.test.ts](packages/core/tests/unit/template/minimal.test.ts)
- [packages/ui/src/docs/syntax-guide.ts](packages/ui/src/docs/syntax-guide.ts)
- [packages/ui/tests/unit/composables/useEvaluationHandler.spec.ts](packages/ui/tests/unit/composables/useEvaluationHandler.spec.ts)
- [packages/ui/tests/unit/image/image-text2image-evaluation-closure-guard.spec.ts](packages/ui/tests/unit/image/image-text2image-evaluation-closure-guard.spec.ts)

</details>



## Purpose and Scope
The Template System provides a flexible framework for defining, storing, localizing, and processing prompt templates used across optimization, iteration, context handling, evaluation, and image generation workflows in `@prompt-optimizer/core`. It supports multiple template formats (simple string-based and advanced message-based arrays), manages builtin and custom templates across all function modes, and handles variable substitution with context-aware processing via dedicated services (`TemplateManager`, `StaticLoader`, `TemplateProcessor`, and `TemplateLanguageService`).

Sources: [packages/core/src/services/template/types.ts:1-165](), [packages/core/src/services/template/processor.ts:1-58]()

---

## Template Types and Categories
The system organizes templates into categories based on function mode and operation type. Each category is identified by `templateType` and paired with a language code (`zh` or `en`) within template metadata.

| Category | Template Type | Function Mode | Purpose |
|----------|---------------|---------------|---------|
| `optimize` | `optimize` | Basic | System prompt optimization in Basic mode |
| `user-optimize` | `user-optimize` | Basic | User prompt optimization in Basic mode |
| `iterate` | `iterate` | Basic | System/User prompt iteration in Basic mode |
| `conversation-message-optimize` | `conversation-message-optimize` | Pro/Context | Message optimization in multi-turn conversation mode |
| `context-user-optimize` | `context-user-optimize` | Pro/Context | User prompt optimization with variable testing |
| `context-iterate` | `context-iterate` | Pro/Context | Iteration in Pro/Context mode |
| `text2imageOptimize` | `text2imageOptimize` | Image | Text-to-image prompt optimization |
| `image2imageOptimize` | `image2imageOptimize` | Image | Image-to-image prompt optimization |
| `multiimageOptimize` | `multiimageOptimize` | Image | Multi-image prompt optimization |
| `imageIterate` | `imageIterate` | Image | Image prompt iteration |
| `evaluation` | `evaluation` | All | Prompt evaluation and scoring |
| `image-prompt-composition` | `image-prompt-composition` | Image | Composing image prompts from multiple inputs |
| `image-prompt-migration` | `image-prompt-migration` | Image | Migrating image prompts between formats |

Sources: [packages/core/src/services/template/types.ts:9-33](), [packages/core/src/services/template/static-loader.ts:13-26]()

---

## Template Formats: Simple vs Advanced Message Formats
Templates can be represented in two structural formats:

### Simple Templates (String-Based)
- **Structure**: The `content` field is a plain string.
- **Processing Logic**: When `TemplateProcessor.processTemplate()` processes a simple template, it wraps the string into a `system` message. If `context.originalPrompt` is present, it is appended as a `user` message [packages/core/src/services/template/processor.ts:86-96]().

### Advanced Templates (Message-Based)
- **Structure**: The `content` field is an array of `MessageTemplate` objects containing `role`, `content`, and optional fields [packages/core/src/services/template/types.ts:38-44]().
- **Processing Logic**: Each message in the array is rendered independently using a CSP-safe Mustache engine (`Mustache.render`) against the active template context [packages/core/src/services/template/processor.ts:100-119](), [packages/core/src/services/template/minimal.ts:1-12]().

Sources: [packages/core/src/services/template/types.ts:36-55](), [packages/core/src/services/template/processor.ts:81-125](), [packages/core/src/services/template/minimal.ts:1-12]()

---

## Core Template Services
The core architecture delegates template resolution, loading, and execution across several specialized classes.

Title: "Template System Architecture Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PromptOpt["Prompt Optimization Workflow"]
        LangPref["Language Preference Switcher"]
        StorageBackend["Persistent Storage Provider"]
    end

    subgraph "CodeEntitySpace"
        PromptService["PromptService"]
        TemplateManager["TemplateManager"]
        StaticLoader["StaticLoader"]
        LanguageService["TemplateLanguageService"]
        Storage["IStorageProvider"]
    end

    PromptOpt --> PromptService
    PromptService -- "resolveOptimizationMessages()" --> TemplateManager
    TemplateManager -- "loadBuiltinTemplates()" --> StaticLoader
    LangPref --> LanguageService
    TemplateManager -- "languageService" --> LanguageService
    StorageBackend --> Storage
    TemplateManager -- "storage" --> Storage
```

Sources: [packages/core/src/services/template/manager.ts:16-115](), [packages/core/src/services/template/static-loader.ts:35-151](), [packages/core/src/services/template/languageService.ts:1-20]()

### TemplateProcessor Execution Flow
Title: "Template Processing Data Flow Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserContext["User Prompt & Custom Variables"]
        TemplateContent["Template Definitions (String or Array)"]
    end

    subgraph "CodeEntitySpace"
        ContextObj["TemplateContext"]
        Processor["TemplateProcessor.processTemplate()"]
        Validator["TemplateProcessor.validateTemplate()"]
        SimpleBuilder["TemplateProcessor.buildMessages() Simple"]
        AdvancedBuilder["TemplateProcessor.buildMessages() Advanced"]
        MustacheEngine["Mustache.render()"]
        LLM["LLMService"]
    end

    UserContext --> ContextObj
    TemplateContent --> Processor
    Processor --> Validator
    Validator --> CheckType{"isSimpleTemplate()"}
    CheckType -- "Yes" --> SimpleBuilder
    CheckType -- "No" --> AdvancedBuilder
    AdvancedBuilder --> MustacheEngine
    SimpleBuilder --> LLM
    MustacheEngine --> LLM
```

**Key Processing Functions:**
- `TemplateProcessor.processTemplate()`: Validates template content and builds array of LLM messages [packages/core/src/services/template/processor.ts:49-58]().
- `TemplateProcessor.createExtendedContext()`: Merges base context with custom variables, giving precedence to pre-defined system variables [packages/core/src/services/template/processor.ts:138-161]().
- `TemplateProcessor.formatConversationAsText()`: Converts multi-turn messages into serial text for template injection [packages/core/src/services/template/processor.ts:183-191]().
- `TemplateProcessor.formatToolsAsText()`: Serializes tool definitions for LLM comprehension [packages/core/src/services/template/processor.ts:222-243]().

Sources: [packages/core/src/services/template/processor.ts:45-244]()

---

## Default Template Catalog
The repository includes a robust built-in catalog covering general optimization, user prompt planning (e.g., `user_prompt_planning` / `user_prompt_planning_en`) [packages/core/src/services/template/default-templates/user-optimize/user-prompt-planning.ts:3-107](), image optimization workflows across text2image, image2image, and multiimage categories [packages/core/src/services/template/default-templates/index.ts:8-72](), and evaluation result/compare builders [packages/core/src/services/template/default-templates/evaluation/image/builders.ts:44-63](). These templates are indexed statically via `StaticLoader` [packages/core/src/services/template/static-loader.ts:35-151]().

Sources: [packages/core/src/services/template/default-templates/index.ts:1-92](), [packages/core/src/services/template/static-loader.ts:35-151](), [packages/core/src/services/template/default-templates/user-optimize/user-prompt-planning.ts:3-107]()

---

## Language Service and Preflight Import Validation
- **Language Service**: `TemplateLanguageService` tracks user language preferences (`zh-CN`, `en-US`, etc.) and determines which localized version of a built-in template to load [packages/core/src/services/template/languageService.ts:1-50](), [packages/core/src/services/template/manager.ts:209-234]().
- **Preflight Import Validation**: During bulk data imports managed by `DataManager`, template structures and metadata are validated prior to storage writes to prevent partial state corruptions [packages/core/src/services/data/manager.ts:127-160]().

Sources: [packages/core/src/services/template/languageService.ts:1-50](), [packages/core/src/services/data/manager.ts:127-160](), [packages/core/src/services/template/manager.ts:188-205]()

---

## UI Integration and Security
- **TemplateManagerUI**: Provides an NModal-based interface for browsing, editing, and categorizing templates with syntax guides and language selection [packages/ui/src/components/TemplateManager.vue:1-180](), [packages/ui/src/docs/syntax-guide.ts:1-100]().
- **CSP Compliance**: The custom Mustache implementation (`minimal.ts`) avoids dynamic `eval()` or `Function` constructors, guaranteeing compatibility with restrictive Content Security Policies in Chrome Extensions and Electron environments [packages/core/src/services/template/minimal.ts:1-12](). Helpers like `toJson` are safely injected into render contexts [packages/core/src/services/template/processor.ts:163-177]().

Sources: [packages/ui/src/components/TemplateManager.vue:1-180](), [packages/ui/src/docs/syntax-guide.ts:1-100](), [packages/core/src/services/template/minimal.ts:1-12](), [packages/core/src/services/template/processor.ts:163-177]()

---

# Page: Prompt Optimization Service

# Prompt Optimization Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/services/data/types.ts](packages/core/src/services/data/types.ts)
- [packages/core/src/services/history/manager.ts](packages/core/src/services/history/manager.ts)
- [packages/core/src/services/history/types.ts](packages/core/src/services/history/types.ts)
- [packages/core/src/services/prompt/service.ts](packages/core/src/services/prompt/service.ts)
- [packages/core/src/services/prompt/types.ts](packages/core/src/services/prompt/types.ts)
- [packages/core/src/services/template/languageService.ts](packages/core/src/services/template/languageService.ts)
- [packages/core/src/services/template/manager.ts](packages/core/src/services/template/manager.ts)
- [packages/core/src/services/template/types.ts](packages/core/src/services/template/types.ts)
- [packages/core/tests/integration/llm/openai.test.js](packages/core/tests/integration/llm/openai.test.js)
- [packages/core/tests/integration/prompt/service.integration.test.ts](packages/core/tests/integration/prompt/service.integration.test.ts)
- [packages/core/tests/integration/real-api.test.ts](packages/core/tests/integration/real-api.test.ts)
- [packages/core/tests/integration/storage-implementations.test.ts](packages/core/tests/integration/storage-implementations.test.ts)
- [packages/core/tests/unit/history/import-export.test.ts](packages/core/tests/unit/history/import-export.test.ts)
- [packages/core/tests/unit/llm/llmParams.test.ts](packages/core/tests/unit/llm/llmParams.test.ts)
- [packages/core/tests/unit/llm/think-tag-processing.test.ts](packages/core/tests/unit/llm/think-tag-processing.test.ts)
- [packages/core/tests/unit/model/import-export.test.ts](packages/core/tests/unit/model/import-export.test.ts)
- [packages/core/tests/unit/prompt-service-enhanced.test.ts](packages/core/tests/unit/prompt-service-enhanced.test.ts)
- [packages/core/tests/unit/prompt/service.test.ts](packages/core/tests/unit/prompt/service.test.ts)
- [packages/core/tests/unit/template/manager.test.ts](packages/core/tests/unit/template/manager.test.ts)

</details>



## Purpose and Scope

The Prompt Optimization Service (`PromptService`) is the primary high-level orchestrator located within the `@prompt-optimizer/core` package [packages/core/src/services/prompt/service.ts:36-43](). It coordinates complex optimization workflows by tightly integrating [Model Configuration Management](2.1), [LLM Service and Provider Adapters](2.2), [Template System](2.3), and [History and Version Control](2.5).

The service is responsible for:
- Orchestrating multi-step prompt optimization workflows (`optimizePrompt`, `optimizePromptStream`) [packages/core/src/services/prompt/service.ts:133-173]().
- Managing prompt refinement iterations (`iteratePrompt`, `iteratePromptStream`) [packages/core/src/services/prompt/service.ts:181-194]().
- Providing testing capabilities with conversation context and tool-call support (`testPromptStream`, `testCustomConversationStream`) [packages/core/src/services/prompt/service.ts:197-210]().
- Handling multi-modal inputs via `ImageUnderstandingService` when input images are attached [packages/core/src/services/prompt/service.ts:144-156]().
- Performing specialized single-message optimization for conversation contexts in Pro mode (`optimizeMessage`) [packages/core/src/services/prompt/service.ts:178-278]().

Sources: [packages/core/src/services/prompt/service.ts:36-45](), [packages/core/src/services/prompt/types.ts:132-210]()

---

## Architecture and Coordination

`PromptService` acts as a facade layer, hiding the underlying complexity of template variable interpolation, multi-modal ingestion, and provider adapter communication from the UI layer. Upon instantiation, `checkDependencies()` validates that all required core services (`ModelManager`, `LLMService`, `TemplateManager`, and `HistoryManager`) are correctly bound [packages/core/src/services/prompt/service.ts:50-69]().

### Service Coordination Diagram

Title: "Prompt Optimization Service Coordination Architecture"

```mermaid
graph TB
    subgraph "Natural Language Space"
        WS["UserWorkspaceUI"]
        OptReq["OptimizationRequest"]
        IterReq["IterationRequest"]
        TestReq["TestRequest"]
    end

    subgraph "Code Entity Space"
        PS["PromptService<br/>packages/core/src/services/prompt/service.ts"]
        TM["TemplateManager<br/>packages/core/src/services/template/manager.ts"]
        MM["ModelManager<br/>packages/core/src/services/model/manager.ts"]
        LS["LLMService<br/>packages/core/src/services/llm/service.ts"]
        HM["HistoryManager<br/>packages/core/src/services/history/manager.ts"]
        TP["TemplateProcessor<br/>packages/core/src/services/template/processor.ts"]
    end

    WS -->|"optimizePromptStream()"| PS
    WS -->|"iteratePromptStream()"| PS
    WS -->|"testPromptStream()"| PS
    
    PS -->|"getTemplate()"| TM
    PS -->|"getModel()"| MM
    PS -->|"processTemplate()"| TP
    PS -->|"sendMessage() / sendMessageStream()"| LS
    PS -->|"createNewChain() / addIteration()"| HM

    OptReq -.->|"maps to"| PS
    IterReq -.->|"maps to"| PS
    TestReq -.->|"maps to"| PS
```

Sources: [packages/core/src/services/prompt/service.ts:36-45](), [packages/core/src/services/prompt/service.ts:133-156](), [packages/core/src/services/llm/service.ts:23-31]()

---

## Core Workflows

### 1. Prompt Optimization (`optimizePromptStream`)

The optimization workflow takes a raw user prompt and transforms it into a refined, production-ready prompt using pre-defined system or user templates [packages/core/src/services/template/types.ts:14-30]().

| Step | Action | Code Reference |
|:---|:---|:---|
| **1. Validation** | Validates that `targetPrompt` and `modelKey` are non-empty. | [packages/core/src/services/prompt/service.ts:74-82]() |
| **2. Config Fetch** | Retrieves the model configuration via `ModelManager.getModel`. | [packages/core/src/services/prompt/service.ts:137-140]() |
| **3. Multi-modal Check** | Inspects `inputImages`; if present, routes execution to `ImageUnderstandingService`. | [packages/core/src/services/prompt/service.ts:144-156]() |
| **4. Template Assembly** | `resolveOptimizationMessages` fetches the requested template and processes placeholders using `TemplateProcessor`. | [packages/core/src/services/prompt/service.ts:142]() |
| **5. Stream Execution** | Pipes the resolved message payload through `LLMService.sendMessageStream`. | [packages/core/src/services/llm/service.ts:126-154]() |

Note: `PromptService` methods intentionally avoid committing history directly; history persistence is managed by the UI layer calling `HistoryManager.createNewChain` upon successful completion [packages/core/src/services/prompt/service.ts:161-162]().

Sources: [packages/core/src/services/prompt/service.ts:133-173](), [packages/core/src/services/llm/service.ts:126-154]()

### 2. Message Optimization (`optimizeMessage`)

Tailored specifically for Pro/Context mode, `optimizeMessage` optimizes a single target message within a multi-turn conversation array using the `context-message-optimize` template [packages/core/src/services/prompt/service.ts:178-202]().

- **Context Mapping**: Locates `selectedMessageId` within `request.messages` and decorates each entry with contextual metadata (`roleLabel`, `index`, `isSelected`) for iterative template loops [packages/core/src/services/prompt/service.ts:212-217]().
- **Content Truncation**: Generates safe summaries if message contents exceed safety thresholds [packages/core/src/services/prompt/service.ts:220-229]().

Sources: [packages/core/src/services/prompt/service.ts:178-278](), [packages/core/src/services/prompt/types.ts:100-115]()

### 3. Prompt Iteration (`iteratePromptStream`)

Iteration enables users to supply feedback instructions to refine an already optimized prompt version.

Title: "Prompt Iteration Sequence Workflow"

```mermaid
sequenceDiagram
    participant UI as "WorkspaceComponent<br/>(Natural Language UI)"
    participant PS as "PromptService<br/>packages/core/src/services/prompt/service.ts"
    participant TM as "TemplateManager<br/>packages/core/src/services/template/manager.ts"
    participant TP as "TemplateProcessor<br/>packages/core/src/services/template/processor.ts"
    participant LLM as "LLMService<br/>packages/core/src/services/llm/service.ts"

    UI->>PS: "iteratePromptStream(request, handlers)"
    PS->>TM: "getTemplate('iterate')"
    TM-->>PS: "Template Object"
    PS->>TP: "processTemplate(template, context)"
    TP-->>PS: "Message[]"
    PS->>LLM: "sendMessageStream(messages, modelKey, handlers)"
    LLM-->>UI: "Streaming Tokens"
```

Sources: [packages/core/src/services/prompt/service.ts:181-194](), [packages/core/src/services/template/manager.ts:57-75]()

### 4. Testing Workflow (`testPromptStream`)

The testing workflow runs test harness requests against configured LLM endpoints.

- **Standard Testing**: Builds a concise two-message payload (`system` and `user`) and invokes `llmService.sendMessageStream` [packages/core/src/services/prompt/service.ts:197-203]().
- **Custom Conversation**: `testCustomConversationStream` handles rich `ConversationMessage` arrays, including tool execution definitions and custom variable injection [packages/core/src/services/prompt/service.ts:206-210]().

Sources: [packages/core/src/services/prompt/service.ts:197-210](), [packages/core/src/services/prompt/types.ts:118-128]()

---

## Data Flow and Types

### Entity Relationship Mapping

Title: "Prompt Optimization Service Type Hierarchy"

```mermaid
classDiagram
    class OptimizationRequest {
        +string targetPrompt
        +string modelKey
        +string templateId
        +OptimizationMode optimizationMode
        +AdvancedContext advancedContext
        +ImageInputRef[] inputImages
    }
    class MessageOptimizationRequest {
        +string selectedMessageId
        +ConversationMessage[] messages
        +string modelKey
    }
    class PromptService {
        +optimizePromptStream(OptimizationRequest, handlers)
        +optimizeMessage(MessageOptimizationRequest)
        +iteratePromptStream(...)
        +testPromptStream(...)
    }
    class ConversationMessage {
        +string id
        +string role
        +string content
        +ToolCall[] tool_calls
    }

    PromptService ..> OptimizationRequest : consumes
    PromptService ..> MessageOptimizationRequest : consumes
    MessageOptimizationRequest "1" *-- "many" ConversationMessage : contains
```

Sources: [packages/core/src/services/prompt/types.ts:80-115](), [packages/core/src/services/prompt/service.ts:36-45]()

### Key Interfaces

- **`OptimizationRequest`**: The payload defining parameters for initial optimization, holding `targetPrompt`, `modelKey`, and optional `advancedContext` [packages/core/src/services/prompt/types.ts:80-94]().
- **`ConversationMessage`**: Standardized structure incorporating unique `id`, `role`, and `content` fields [packages/core/src/services/prompt/types.ts:31-56]().
- **`PromptRecord`**: Persistence model containing `chainId`, `version`, and `previousId` pointers [packages/core/src/services/history/types.ts:24-68]().

Sources: [packages/core/src/services/prompt/types.ts:31-94](), [packages/core/src/services/history/types.ts:24-68]()

---

## Error Handling

`PromptService` enforces strict input validation and dependency guards before dispatching requests to network adapters.

| Error Class | Trigger Condition | Code Reference |
|:---|:---|:---|
| `ServiceDependencyError` | Required internal services (LLM, Template, Model, History) are missing during construction | [packages/core/src/services/prompt/service.ts:50-69]() |
| `OptimizationError` | Empty target prompt, missing model key, or empty LLM output | [packages/core/src/services/prompt/service.ts:74-91]() |
| `IterationError` | Invalid iteration parameters or adapter failure during refinement | [packages/core/src/services/prompt/errors.ts:18]() |

Sources: [packages/core/src/services/prompt/service.ts:17-21](), [packages/core/src/services/prompt/service.ts:50-69]()

---

## Integration with History

`PromptService` cooperates directly with `HistoryManager` to track versions across user sessions.

1. **Chain Creation**: Following an optimization workflow, the UI layer invokes `HistoryManager.createNewChain` to commit the root record [packages/core/src/services/history/manager.ts:210-227]().
2. **Iteration Tracking**: `HistoryManager.addIteration` appends subsequent refinements to the active `chainId`, auto-incrementing version numbers [packages/core/src/services/history/manager.ts:233-255]().
3. **Model Resolution**: `HistoryManager` queries `ModelManager` to resolve `modelKey` identifiers into human-readable labels for UI rendering [packages/core/src/services/history/manager.ts:30-40]().

Sources: [packages/core/src/services/history/manager.ts:14-23](), [packages/core/src/services/history/types.ts:85-116]()

---

# Page: History and Version Control

# History and Version Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/services/data/types.ts](packages/core/src/services/data/types.ts)
- [packages/core/src/services/history/manager.ts](packages/core/src/services/history/manager.ts)
- [packages/core/src/services/history/types.ts](packages/core/src/services/history/types.ts)
- [packages/core/src/services/prompt/service.ts](packages/core/src/services/prompt/service.ts)
- [packages/core/src/services/prompt/types.ts](packages/core/src/services/prompt/types.ts)
- [packages/core/src/services/template/manager.ts](packages/core/src/services/template/manager.ts)
- [packages/core/src/services/template/types.ts](packages/core/src/services/template/types.ts)
- [packages/core/tests/unit/history/import-export.test.ts](packages/core/tests/unit/history/import-export.test.ts)
- [packages/core/tests/unit/model/import-export.test.ts](packages/core/tests/unit/model/import-export.test.ts)
- [packages/ui/src/composables/app/useAppFavorite.ts](packages/ui/src/composables/app/useAppFavorite.ts)
- [packages/ui/src/composables/app/useAppHistoryRestore.ts](packages/ui/src/composables/app/useAppHistoryRestore.ts)
- [packages/ui/tests/unit/composables/useAppFavorite.spec.ts](packages/ui/tests/unit/composables/useAppFavorite.spec.ts)
- [packages/ui/tests/unit/composables/useAppHistoryRestore.spec.ts](packages/ui/tests/unit/composables/useAppHistoryRestore.spec.ts)

</details>



## Purpose and Scope

This document details the history and version control subsystem responsible for tracking prompt optimization and iteration workflows across all application modes. The persistence and tracking engine guarantees a complete, verifiable audit trail of prompt modifications, enabling users to inspect, compare, rollback, and reuse prior prompt variants. For details regarding how optimization runs feed into history generation, see [Prompt Optimization Service (2.4)](). For backend persistence mechanisms, see [Data Persistence and Storage (2.7)]().

The history subsystem relies on two primary abstractions defined in `packages/core/src/services/history/types.ts`: **`PromptRecord`** (individual time-stamped version snapshots) and **`PromptRecordChain`** (linked sequences tracking versions `v1`, `v2`, `v3`...).

Sources:
- [packages/core/src/services/history/types.ts:1-116]()
- [packages/core/src/services/history/manager.ts:1-23]()

---

## Core Data Structures

### PromptRecord Interface

The `PromptRecord` interface represents an immutable audit node capturing a single execution step (optimization, iteration, or test).

Title: PromptRecord Natural Language to Code Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AuditNode["Immutable Audit Snapshot"]
        ChainLink["Version Chain Member"]
    end

    subgraph "CodeEntitySpace [packages/core/src/services/history/types.ts]"
        Record["PromptRecord interface"]
        Record --> ID["id: string"]
        Record --> ChainID["chainId: string"]
        Record --> Version["version: number"]
        Record --> PrevID["previousId?: string"]
        Record --> Original["originalPrompt: string"]
        Record --> Optimized["optimizedPrompt: string"]
        Record --> Type["type: PromptRecordType"]
        Record --> ModelKey["modelKey: string"]
        Record --> ModelName["modelName?: string"]
        Record --> TemplateID["templateId: string"]
        Record --> Timestamp["timestamp: number"]
        Record --> IterNote["iterationNote?: string"]
        Record --> Meta["metadata?: Record<string, any>"]
    end

    AuditNode -.-> Record
    ChainLink -.-> Record
```

Sources:
- [packages/core/src/services/history/types.ts:24-68]()

The `PromptRecordType` enum categorizes execution modes:
- Basic mode optimization: `'optimize'`, `'userOptimize'` [packages/core/src/services/history/types.ts:6-8]()
- Iteration & testing: `'iterate'`, `'test'` [packages/core/src/services/history/types.ts:9-10]()
- Pro/Context mode: `'contextUserOptimize'`, `'contextIterate'`, `'conversationMessageOptimize'` [packages/core/src/services/history/types.ts:11-12,19]()
- Image mode operations: `'imageOptimize'`, `'contextImageOptimize'`, `'imageIterate'`, `'text2imageOptimize'`, `'image2imageOptimize'`, `'multiimageOptimize'` [packages/core/src/services/history/types.ts:13-18]()

Sources:
- [packages/core/src/services/history/types.ts:6-19]()

### PromptRecordChain Structure

A `PromptRecordChain` aggregates related `PromptRecord` nodes into an ordered chronological lineage, exposing pointers to the root record (`version === 1`), the active/current record, and the complete version array.

Title: PromptRecordChain Lineage Flow
```mermaid
graph LR
    subgraph "CodeEntitySpace [packages/core/src/services/history/types.ts]"
        Chain["PromptRecordChain interface"]
        Chain --> CID["chainId: string"]
        Chain --> Root["rootRecord: PromptRecord"]
        Chain --> Current["currentRecord: PromptRecord"]
        Chain --> Vers["versions: PromptRecord[]"]
    end

    subgraph "LinkedListSpace"
        V1["PromptRecord v1<br/>(previousId: undefined)"]
        V2["PromptRecord v2<br/>(previousId: v1.id)"]
        V3["PromptRecord v3<br/>(previousId: v2.id)"]
        V1 -->|previousId| V2
        V2 -->|previousId| V3
    end

    Root -.->|v1 reference| V1
    Current -.->|latest reference| V3
    Vers -.->|contains chronological list| V1
```

Sources:
- [packages/core/src/services/history/types.ts:70-78]()

---

## HistoryManager Service Architecture

The `HistoryManager` class implements `IHistoryManager` and encapsulates storage interactions via `StorageAdapter`.

Title: HistoryManager Dependency and API Architecture
```mermaid
graph TB
    subgraph "CodeEntitySpace [packages/core/src/services/history/manager.ts]"
        HM["HistoryManager class"]
        StorageAdapter["StorageAdapter class"]
        StorageProvider["IStorageProvider interface"]
        ModelManager["IModelManager interface"]

        HM -->|delegates atomic updates| StorageAdapter
        StorageAdapter -->|reads/writes raw items| StorageProvider
        HM -->|resolves model names| ModelManager
    end

    subgraph "Public API Methods [packages/core/src/services/history/types.ts]"
        API1["addRecord(record)"]
        API2["getRecords()"]
        API3["createNewChain(params)"]
        API4["addIteration(params)"]
        API5["getChain(chainId)"]
        API6["getAllChains()"]
        API7["deleteChain(chainId)"]
    end

    HM -.-> API1
    HM -.-> API2
    HM -.-> API3
    HM -.-> API4
    HM -.-> API5
    HM -.-> API6
    HM -.-> API7
```

Sources:
- [packages/core/src/services/history/manager.ts:14-23]()
- [packages/core/src/services/history/types.ts:85-116]()

### Constructor and Dependencies

`HistoryManager` accepts an `IStorageProvider` and an `IModelManager`:
- `storageProvider`: Decouples persistence across Web (`LocalStorageProvider`), Desktop (`FileStorageProvider`), and IndexedDB (`DexieStorageProvider`).
- `modelManager`: Used by `getModelNameByKey()` to map raw `modelKey` identifiers to human-readable `modelName` strings upon record insertion [packages/core/src/services/history/manager.ts:30-40]().

Sources:
- [packages/core/src/services/history/manager.ts:20-23]()
- [packages/core/src/services/history/manager.ts:30-40]()

### Atomic Record Addition and Concurrency Control

To prevent race conditions during rapid optimization and iteration cycles, `HistoryManager.addRecord()` leverages `StorageAdapter.updateData()`, performing atomic read-modify-write transactions on the underlying storage layer [packages/core/src/services/history/manager.ts:46-87]().

Title: Atomic Record Addition Sequence
```mermaid
sequenceDiagram
    participant Caller
    participant HistoryManager as HistoryManager [packages/core/src/services/history/manager.ts]
    participant StorageAdapter as StorageAdapter [packages/core/src/services/storage/adapter.ts]
    participant StorageProvider as IStorageProvider [packages/core/src/services/storage/types.ts]

    Caller->>HistoryManager: addRecord(record)
    HistoryManager->>HistoryManager: validateRecord(record)
    HistoryManager->>HistoryManager: getModelNameByKey(record.modelKey)
    HistoryManager->>StorageAdapter: updateData(storageKey, updateFn)
    StorageAdapter->>StorageProvider: getItem(storageKey)
    StorageProvider-->>StorageAdapter: rawJsonString
    StorageAdapter->>StorageAdapter: updateFn(existingRecords)
    Note over StorageAdapter: Prepend record, enforce maxRecords = 50,<br/>verify ID uniqueness
    StorageAdapter->>StorageProvider: setItem(storageKey, serializedJson)
    StorageProvider-->>StorageAdapter: success
    StorageAdapter-->>HistoryManager: success
    HistoryManager-->>Caller: void
```

Sources:
- [packages/core/src/services/history/manager.ts:46-87]()

---

## Version Tracking and Chain Lifecycle

### Chain ID Generation and Version Sequencing

1. **Chain Initialization (`createNewChain`)**: Generates a unique `chainId` via `uuidv4()` and initializes `version: 1` with no `previousId` [packages/core/src/services/history/manager.ts:210-228]().
2. **Iteration Extension (`addIteration`)**: Resolves the target chain, computes the new version (`currentRecord.version + 1`), assigns `previousId = currentRecord.id`, and appends the record [packages/core/src/services/history/manager.ts:235-271]().

Sources:
- [packages/core/src/services/history/manager.ts:210-271]()

---

## Storage Persistence Strategy

History records are serialized and persisted under the storage key defined by `CORE_SERVICE_KEYS.PROMPT_HISTORY` (`'prompt-history'`).

### Capacity Enforcement

To maintain browser and desktop storage performance, `HistoryManager` enforces a hard upper bound of `maxRecords = 50`. Excess records are truncated at the tail of the array during atomic writes [packages/core/src/services/history/manager.ts:16,71-74]().

Sources:
- [packages/core/src/services/history/manager.ts:15-16,71-74]()

---

## UI Components and Visualization

The history system integrates with the UI layer through `HistoryDrawer.vue`, allowing users to search, review, and restore past versions into active workspace sessions [packages/ui/src/components/HistoryDrawer.vue:1-210]().

The `useAppHistoryRestore` composable [packages/ui/src/composables/app/useAppHistoryRestore.ts:98-112]() handles the logic for restoring a `PromptRecord` into the active workspace. This involves:
1. **Mode Switching**: Automatically navigating to the correct function mode (basic, pro, image) and sub-mode based on the `PromptRecordType` [packages/ui/src/composables/app/useAppHistoryRestore.ts:135-162]().
2. **Data Restoration**: Calling `handleSelectHistory` to populate the workspace with the record's content, metadata, and associated asset bindings [packages/ui/src/composables/app/useAppHistoryRestore.ts:173-175]().
3. **Session Persistence**: Ensuring the restored session state is saved for the target workspace [packages/ui/src/composables/app/useAppHistoryRestore.ts:116-127]().

Sources:
- [packages/ui/src/components/HistoryDrawer.vue:1-210]()
- [packages/ui/src/composables/app/useAppHistoryRestore.ts:98-112]()
- [packages/ui/src/composables/app/useAppHistoryRestore.ts:135-162]()
- [packages/ui/src/composables/app/useAppHistoryRestore.ts:173-175]()
- [packages/ui/src/composables/app/useAppHistoryRestore.ts:116-127]()

---

## Import/Export Integration & Error Handling

- **Import/Export**: `HistoryManager` implements `IImportExportable`, enabling full backup integration via `DataManager` [packages/core/src/services/data/manager.ts:72,131](). The `exportData` method retrieves all records, while `importData` replaces the existing history with the provided records, preserving IDs and relationships [packages/core/tests/unit/history/import-export.test.ts:24-72](), [packages/core/tests/unit/history/import-export.test.ts:89-145]().
- **Error Taxonomy**: Custom exceptions include `RecordNotFoundError`, `RecordValidationError`, and `HistoryStorageError` [packages/core/src/services/history/errors.ts:1-50]().

Sources:
- [packages/core/src/services/history/manager.ts:4-9]()
- [packages/core/src/services/history/errors.ts:1-50]()
- [packages/core/tests/unit/history/import-export.test.ts:24-72]()
- [packages/core/tests/unit/history/import-export.test.ts:89-145]()

---

# Page: Variable Management System

# Variable Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/services/preference/global-settings.ts](packages/core/src/services/preference/global-settings.ts)
- [packages/core/src/services/template/default-templates/variable-value-generation/generation.ts](packages/core/src/services/template/default-templates/variable-value-generation/generation.ts)
- [packages/core/src/services/template/default-templates/variable-value-generation/generation_en.ts](packages/core/src/services/template/default-templates/variable-value-generation/generation_en.ts)
- [packages/core/src/services/variable-value-generation/service.ts](packages/core/src/services/variable-value-generation/service.ts)
- [packages/core/src/services/variable-value-generation/types.ts](packages/core/src/services/variable-value-generation/types.ts)
- [packages/core/tests/unit/variable-value-generation/service-runtime.test.ts](packages/core/tests/unit/variable-value-generation/service-runtime.test.ts)
- [packages/ui/src/components/variable-extraction/VariableExtractionDialog.vue](packages/ui/src/components/variable-extraction/VariableExtractionDialog.vue)
- [packages/ui/src/components/variable-extraction/VariableExtractionResultDialog.vue](packages/ui/src/components/variable-extraction/VariableExtractionResultDialog.vue)
- [packages/ui/src/components/variable-extraction/useVariableDetection.ts](packages/ui/src/components/variable-extraction/useVariableDetection.ts)
- [packages/ui/src/composables/prompt/useVariableExtraction.ts](packages/ui/src/composables/prompt/useVariableExtraction.ts)
- [packages/ui/src/composables/variable/useSmartVariableValueGeneration.ts](packages/ui/src/composables/variable/useSmartVariableValueGeneration.ts)
- [packages/ui/src/composables/variable/useVariableValueGeneration.ts](packages/ui/src/composables/variable/useVariableValueGeneration.ts)
- [packages/ui/src/services/EnhancedTemplateProcessor.ts](packages/ui/src/services/EnhancedTemplateProcessor.ts)
- [packages/ui/src/services/VariableManager.ts](packages/ui/src/services/VariableManager.ts)
- [packages/ui/src/types/variable.ts](packages/ui/src/types/variable.ts)
- [packages/ui/src/utils/prompt-variables.ts](packages/ui/src/utils/prompt-variables.ts)
- [packages/ui/src/utils/workspace-external-apply.ts](packages/ui/src/utils/workspace-external-apply.ts)
- [packages/ui/tests/composables/variable/useSmartVariableValueGeneration.test.ts](packages/ui/tests/composables/variable/useSmartVariableValueGeneration.test.ts)
- [packages/ui/tests/unit/composables/useSmartVariableValueGeneration.spec.ts](packages/ui/tests/unit/composables/useSmartVariableValueGeneration.spec.ts)
- [packages/ui/tests/unit/composables/useVariableDetection.spec.ts](packages/ui/tests/unit/composables/useVariableDetection.spec.ts)
- [packages/ui/tests/unit/utils/prompt-variables.spec.ts](packages/ui/tests/unit/utils/prompt-variables.spec.ts)
- [packages/ui/tests/unit/utils/workspace-external-apply.spec.ts](packages/ui/tests/unit/utils/workspace-external-apply.spec.ts)

</details>



The Variable Management System powers dynamic prompt templating, multi-variant testing, and context-aware execution across all application modes. It parameterizes prompt payloads using `{{variableName}}` syntax while abstracting storage, lifecycle management, and resolution precedence.

Sources: `[packages/ui/src/types/variable.ts:1-87]`, `[packages/ui/src/services/VariableManager.ts:1-4]`

---

## 1. Three-Tier Variable Architecture

Prompt resolution uses a strict three-tier precedence model. When a template is processed, the runtime merges values from bottom to top, where higher tiers override lower tiers:

| Tier | Type | Scope | Persistence | Precedence | Primary Code Entity & Use Case |
|------|------|-------|-------------|------------|---------------------------------|
| 1 | **Global** | Cross-session | Persisted via `preferenceService` | Lowest | `VariableManager.ts` (Reused values like API keys, personas, domain defaults) |
| 2 | **Temporary** | Current session / sub-mode | In-memory / Pinia store | Medium | `useTemporaryVariables.ts` (Test-specific overrides, temporary testing values) |
| 3 | **Predefined** | System-computed | Runtime-generated | Highest | `useContextManagement.ts` (`originalPrompt`, `lastOptimizedPrompt`) |

Sources: `[packages/ui/src/types/variable.ts:51-52]`, `[packages/ui/src/types/variable.ts:102-108]`, `[packages/ui/src/components/variable-extraction/useVariableDetection.ts:63-76]`, `[packages/ui/src/services/VariableManager.ts:165-188]`, `[packages/ui/src/composables/variable/useTemporaryVariables.ts:76-126]`

### Variable Resolution and Precedence Flow

Title: Variable Resolution Precedence and Code Entity Mapping
```mermaid
graph TB
    VarRequest["Variable Request: {{varName}}"] --> CheckPredefined["Check Predefined Variables<br/>(useContextManagement.ts)"]
    CheckPredefined -->|"Found"| UsePredefined["Use Predefined Value<br/>(source: predefined)"]
    CheckPredefined -->|"Not Found"| CheckGlobal["Check Global Variables<br/>(VariableManager.ts)"]
    CheckGlobal -->|"Found"| UseGlobal["Use Global Value<br/>(source: global)"]
    CheckGlobal -->|"Not Found"| CheckTemporary["Check Temporary Variables<br/>(useTemporaryVariables.ts)"]
    CheckTemporary -->|"Found"| UseTemporary["Use Temporary Value<br/>(source: temporary)"]
    CheckTemporary -->|"Not Found"| ReturnEmpty["Return Empty String / missing<br/>(useVariableDetection.ts)"]
    
    UsePredefined --> RenderPrompt["Render into Prompt / UI Highlight"]
    UseGlobal --> RenderPrompt
    UseTemporary --> RenderPrompt
    ReturnEmpty --> RenderPrompt
```
Sources: `[packages/ui/src/components/variable-extraction/useVariableDetection.ts:60-81]`, `[packages/ui/src/services/VariableManager.ts:165-188]`, `[packages/ui/src/composables/context/useContextManagement.ts:58-71]`, `[packages/ui/src/composables/variable/useTemporaryVariables.ts:123-126]`

---

## 2. Predefined System Variables

Predefined variables are computed dynamically from the active optimization lifecycle and session state. They are immutable and take ultimate precedence over user-defined values.

### Core Predefined Variables
- `originalPrompt`: Sourced directly from `optimizer.prompt` `[packages/ui/src/composables/context/useContextManagement.ts:68]`.
- `lastOptimizedPrompt`: Sourced from `optimizer.optimizedPrompt` `[packages/ui/src/composables/context/useContextManagement.ts:69]`.

Sources: `[packages/ui/src/types/variable.ts:102-108]`, `[packages/ui/src/composables/context/useContextManagement.ts:58-71]`

---

## 3. Variable Extraction and Detection

The system scans prompt content for variable placeholders using strict regular expression patterns and classifies them based on availability across the tier hierarchy.

### Detection Mechanics
- **Scanning Pattern:** `VARIABLE_SCAN_PATTERN` is defined as `/\{\{\s*([^\d{}\s][^{}\s]*)\s*\}\}/g`, ensuring variable names do not start with digits and stripping surrounding whitespace `[packages/ui/src/types/variable.ts:125]`.
- **Unicode Support:** Utilizing Unicode property escapes and the `/u` flag, variable names support non-ASCII characters (e.g., Chinese characters) while maintaining strict rejection of forbidden symbols, braces, and numeric starting characters `[packages/ui/src/types/variable.ts:112-125]`, `[packages/ui/src/components/variable-extraction/useVariableDetection.ts:46]`.
- **Classification:** `useVariableDetection()` parses content and evaluates matches against predefined, global, and temporary registries to return an array of `DetectedVariable` structures `[packages/ui/src/components/variable-extraction/useVariableDetection.ts:45-82]`.

Sources: `[packages/ui/src/types/variable.ts:110-126]`, `[packages/ui/src/components/variable-extraction/useVariableDetection.ts:45-82]`

---

## 4. Variable Manager Implementation

Custom global variables are managed through the `VariableManager` service, which handles CRUD persistence and validation.

### Key Classes and Factory Functions
- `VariableManager`: Implements `IVariableManager`, maintaining `customVariables` records and advanced mode flags `[packages/ui/src/services/VariableManager.ts:59-62]`.
- `createVariableManager(preferenceService)`: Asynchronous factory function that instantiates `VariableManager` and awaits initial storage hydration via `waitForInitialization()` `[packages/ui/src/services/VariableManager.ts:45-51]`.
- **Persistence Layer:** Automatically persists mutations via `preferenceService` on `setVariable` and `deleteVariable` calls `[packages/ui/src/services/VariableManager.ts:139]`, `[packages/ui/src/services/VariableManager.ts:157]`.

Sources: `[packages/ui/src/services/VariableManager.ts:45-188]`

---

## 5. Temporary Variables and Session Scope

Temporary variables handle test-specific overrides and experimental values. Their persistence model adapts depending on the active application workspace:

- **Pro and Image Modes:** Temporary variables are persisted per sub-mode session store (`useProVariableSession`, `useProMultiMessageSession`, `useImageText2ImageSession`, etc.) via `useTemporaryVariables()`, ensuring state survives page reloads and remains isolated between sub-modes `[packages/ui/src/composables/variable/useTemporaryVariables.ts:11-19]`, `[packages/ui/src/composables/variable/useTemporaryVariables.ts:106-126]`.
- **Basic Mode:** Temporary variables are kept strictly in memory (`useTemporaryVariablesStore`) and reset on page reload `[packages/ui/src/composables/variable/useTemporaryVariables.ts:88]`, `[packages/ui/src/composables/variable/useTemporaryVariables.ts:118]`.

Sources: `[packages/ui/src/composables/variable/useTemporaryVariables.ts:1-126]`

---

## 6. Smart Variable Value Generation

To accelerate testing, the system provides AI-powered variable value inference using large language models.

### Service Architecture and Planning
- `VariableValueGenerationService`: Orchestrates prompt template resolution and LLM calls to infer realistic example values for empty or missing variables `[packages/core/src/services/variable-value-generation/service.ts:31-70]`.
- `buildVariableValueGenerationPlan()`: Prepares the execution payload by partitioning variables into `variablesToGenerate` (missing/empty values) and `contextVariables` (already filled values used as scenario constraints) `[packages/ui/src/composables/variable/useSmartVariableValueGeneration.ts:53-94]`.
- **Alignment & Error Handling:** The core service verifies that LLM outputs align with requested keys, handling duplicate entries and falling back safely using `jsonrepair` `[packages/core/src/services/variable-value-generation/service.ts:174-176]`, `[packages/core/tests/unit/variable-value-generation/service-runtime.test.ts:65-126]`.
- **Templates:** The generation process uses dedicated templates (`variable-value-generation`) to instruct the LLM on how to infer values, including principles, output format, and important rules `[packages/core/src/services/template/default-templates/variable-value-generation/generation_en.ts:1-108]`, `[packages/core/src/services/template/default-templates/variable-value-generation/generation.ts:1-108]`. These templates define the system and user messages for the LLM, specifying the prompt content, variables requiring values, and optionally, filled context variables.

### Smart Generation Execution Flow

Title: Smart Variable Value Generation Bridge (Natural Language to Code Entity Space)
```mermaid
graph TB
    subgraph "Natural Language UI Space"
        UserAction["User clicks 'Generate Values'"]
        PreviewModal["VariableValueGenerationPreviewDialog.vue"]
    end

    subgraph "Composable Layer"
        SmartCompos["useSmartVariableValueGeneration.ts"]
        PlanBuilder["buildVariableValueGenerationPlan()"]
        FuncModel["useFunctionModelManager.ts"]
        UseVarGen["useVariableValueGeneration.ts"]
    end

    subgraph "Core Service Space"
        GenService["VariableValueGenerationService.ts"]
        TemplateProc["TemplateProcessor.ts"]
        LLMAdapter["LLMService.sendMessage()"]
        GenTemplate["variable-value-generation template"]
    end

    UserAction --> SmartCompos
    SmartCompos --> PlanBuilder
    PlanBuilder -->|"Variables & Context"| UseVarGen
    SmartCompos --> FuncModel
    FuncModel -->|"Model Key"| UseVarGen
    UseVarGen -->|"Request"| GenService
    GenService -->|"Get Template"| GenTemplate
    GenService -->|"Process Template"| TemplateProc
    TemplateProc -->|"Messages"| LLMAdapter
    LLMAdapter -->|"JSON Response"| GenService
    GenService -->|"Generated Values"| UseVarGen
    UseVarGen -->|"Result"| SmartCompos
    SmartCompos --> PreviewModal
```
Sources: `[packages/ui/src/composables/variable/useSmartVariableValueGeneration.ts:53-164]`, `[packages/core/src/services/variable-value-generation/service.ts:31-70]`, `[packages/core/src/services/template/processor.ts:1-55]`, `[packages/ui/src/composables/variable/useVariableValueGeneration.ts:61-85]`, `[packages/core/src/services/template/default-templates/variable-value-generation/generation_en.ts:1-108]`, `[packages/core/src/services/template/default-templates/variable-value-generation/generation.ts:1-108]`

---

## 7. Variable Validation and Security Constraints

Strict validation rules safeguard prompt templates against malformed keys and prototype pollution vulnerabilities.

### Validation Rules Summary
- **Name Pattern:** `/^[^\s{}]+$/` ensures names contain no whitespace or curly braces `[packages/ui/src/types/variable.ts:112]`.
- **Leading Digits:** `/^\d/u` prevents variable names from starting with numeric digits `[packages/ui/src/types/variable.ts:114]`.
- **Forbidden Prefixes:** `/^[#/^!>&]/u` blocks Mustache control character prefixes `[packages/ui/src/types/variable.ts:116]`.
- **Reserved Names:** Explicitly forbids `__proto__`, `prototype`, and `constructor` to prevent prototype pollution `[packages/ui/src/types/variable.ts:118]`.
- **Length Bounds:** Maximum name length is 50 characters; maximum value length is 10,000 characters `[packages/ui/src/types/variable.ts:119-120]`.

Sources: `[packages/ui/src/types/variable.ts:110-154]`, `[packages/ui/src/services/VariableManager.ts:91-118]`

---

# Page: Data Persistence and Storage

# Data Persistence and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/archives/114-desktop-file-storage/README.md](docs/archives/114-desktop-file-storage/README.md)
- [docs/archives/INDEX.md](docs/archives/INDEX.md)
- [packages/core/src/services/context/constants.ts](packages/core/src/services/context/constants.ts)
- [packages/core/src/services/context/electron-proxy.ts](packages/core/src/services/context/electron-proxy.ts)
- [packages/core/src/services/context/types.ts](packages/core/src/services/context/types.ts)
- [packages/core/src/services/data/manager.ts](packages/core/src/services/data/manager.ts)
- [packages/core/src/services/image/storage.ts](packages/core/src/services/image/storage.ts)
- [packages/core/src/services/preference/service.ts](packages/core/src/services/preference/service.ts)
- [packages/core/src/services/storage/factory.ts](packages/core/src/services/storage/factory.ts)
- [packages/core/src/services/storage/fileStorageProvider.ts](packages/core/src/services/storage/fileStorageProvider.ts)
- [packages/core/src/utils/error.ts](packages/core/src/utils/error.ts)
- [packages/core/tests/integration/fileStorageProvider-real.test.ts](packages/core/tests/integration/fileStorageProvider-real.test.ts)
- [packages/core/tests/integration/real-components.test.ts](packages/core/tests/integration/real-components.test.ts)
- [packages/core/tests/unit/data/import-export-integration.test.ts](packages/core/tests/unit/data/import-export-integration.test.ts)
- [packages/core/tests/unit/data/manager.test.ts](packages/core/tests/unit/data/manager.test.ts)
- [packages/core/tests/unit/preference/global-settings-import.test.ts](packages/core/tests/unit/preference/global-settings-import.test.ts)
- [packages/core/tests/unit/preference/import-export.test.ts](packages/core/tests/unit/preference/import-export.test.ts)
- [packages/core/tests/unit/storage/fileStorageProvider-recovery.test.ts](packages/core/tests/unit/storage/fileStorageProvider-recovery.test.ts)
- [packages/core/tests/unit/storage/fileStorageProvider.test.ts](packages/core/tests/unit/storage/fileStorageProvider.test.ts)
- [packages/core/tests/unit/template/import-export.test.ts](packages/core/tests/unit/template/import-export.test.ts)
- [packages/core/tests/unit/template/languageService.test.ts](packages/core/tests/unit/template/languageService.test.ts)
- [packages/ui/src/components/BuiltinTemplateLanguageSwitch.vue](packages/ui/src/components/BuiltinTemplateLanguageSwitch.vue)
- [packages/ui/src/components/LanguageSwitchDropdown.vue](packages/ui/src/components/LanguageSwitchDropdown.vue)
- [packages/ui/src/components/OptimizationControls.vue](packages/ui/src/components/OptimizationControls.vue)
- [packages/ui/src/components/TestWorkspaceToolbar.vue](packages/ui/src/components/TestWorkspaceToolbar.vue)
- [packages/ui/src/components/UpdaterIcon.vue](packages/ui/src/components/UpdaterIcon.vue)
- [packages/ui/src/styles/compact/input.css](packages/ui/src/styles/compact/input.css)
- [packages/ui/src/utils/favorite-asset-maintenance.ts](packages/ui/src/utils/favorite-asset-maintenance.ts)
- [packages/ui/src/utils/image-asset-storage.ts](packages/ui/src/utils/image-asset-storage.ts)
- [packages/ui/tests/integration/context-editor-persist.spec.ts](packages/ui/tests/integration/context-editor-persist.spec.ts)
- [packages/ui/tests/unit/components/BuiltinTemplateLanguageSwitch.spec.ts](packages/ui/tests/unit/components/BuiltinTemplateLanguageSwitch.spec.ts)
- [packages/ui/tests/unit/components/LanguageSwitchDropdown.test.js](packages/ui/tests/unit/components/LanguageSwitchDropdown.test.js)
- [packages/ui/tests/unit/stores/session/session-manager.spec.ts](packages/ui/tests/unit/stores/session/session-manager.spec.ts)
- [packages/ui/tests/unit/stores/settings/global-settings-backup.spec.ts](packages/ui/tests/unit/stores/settings/global-settings-backup.spec.ts)
- [packages/ui/tests/unit/utils/favorite-asset-maintenance.spec.ts](packages/ui/tests/unit/utils/favorite-asset-maintenance.spec.ts)
- [packages/ui/tests/unit/utils/image-asset-storage.spec.ts](packages/ui/tests/unit/utils/image-asset-storage.spec.ts)
- [scripts/e2e-groups.js](scripts/e2e-groups.js)
- [tests/e2e/regression/settings-and-variable-extraction.spec.ts](tests/e2e/regression/settings-and-variable-extraction.spec.ts)

</details>



## Purpose and Scope

This document specifies the data persistence and storage architecture of the Prompt Optimizer repository. It details the `IStorageProvider` interface, the StorageAdapter pattern, platform-specific storage engines (`DexieStorageProvider`, `LocalStorageProvider`, `MemoryStorageProvider`, and Electron's `FileStorageProvider`), initialization and migration routines, the specialized `ImageStorageService`, and lossless standard JSON import/export workflows.

Sources: [packages/core/src/services/storage/types.ts:1-16](), [packages/core/src/services/data/manager.ts:43-160]()

---

## Storage Architecture Overview

The persistence layer relies on a provider abstraction pattern that decouples high-level core services from underlying storage backends, enabling execution across web browsers, browser extensions, Electron desktop runtimes, and headless environments.

### System Entity Mapping

The following diagram bridges natural language functional concepts to the specific code entities implementing the storage layer.

**Storage Architecture Entity Map**

```mermaid
graph TB
    subgraph "Core Service Consumers"
        MM["ModelManager<br/>packages/core/src/services/model/manager.ts"]
        IMM["ImageModelManager<br/>packages/core/src/services/image/types.ts"]
        TM["TemplateManager<br/>packages/core/src/services/template/manager.ts"]
        HM["HistoryManager<br/>packages/core/src/services/history/types.ts"]
        PS["PreferenceService<br/>packages/core/src/services/preference/service.ts"]
        CR["ContextRepo<br/>packages/core/src/services/context/types.ts"]
    end

    subgraph "Abstraction Layer"
        ISP["IStorageProvider<br/>packages/core/src/services/storage/types.ts"]
        SA["StorageAdapter<br/>packages/core/src/services/storage/adapter.ts"]
    end

    subgraph "Implementation Providers"
        DSP["DexieStorageProvider<br/>packages/core/src/services/storage/dexieStorageProvider.ts"]
        LSP["LocalStorageProvider<br/>packages/core/src/services/storage/localStorageProvider.ts"]
        FSP["FileStorageProvider<br/>packages/core/src/services/storage/fileStorageProvider.ts"]
        MSP["MemoryStorageProvider<br/>packages/core/src/services/storage/memoryStorageProvider.ts"]
    end

    subgraph "Specialized Image Storage"
        ISS["ImageStorageService<br/>packages/core/src/services/image/storage.ts"]
        IDB["ImageDB<br/>packages/core/src/services/image/storage.ts"]
        ISM["imageStorageMaintenance.ts<br/>packages/ui/src/stores/session/imageStorageMaintenance.ts"]
    end

    subgraph "Factory and Management"
        SF["StorageFactory<br/>packages/core/src/services/storage/factory.ts"]
        DM["DataManager<br/>packages/core/src/services/data/manager.ts"]
    end

    MM & IMM & TM & HM & PS & CR --> SA
    SA --> ISP
    ISP -.implements.-> DSP & LSP & FSP & MSP
    SF -- "creates" --> ISP
    DM -- "orchestrates" --> MM & IMM & TM & HM & PS & CR
    ISS --> IDB
    ISM -- "maintains" --> ISS
```
Sources: [packages/core/src/services/storage/factory.ts:1-30](), [packages/core/src/services/image/storage.ts:1-130](), [packages/core/src/services/data/manager.ts:43-160]()

---

## Storage Provider Interface

The `IStorageProvider` interface defines the asynchronous contract implemented by all storage engines.

### Key Interface Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `getItem` | `getItem(key: string): Promise<string \| null>` | Retrieves a raw string payload by key. |
| `setItem` | `setItem(key: string, value: string): Promise<void>` | Persists or updates a string payload by key. |
| `removeItem` | `removeItem(key: string): Promise<void>` | Deletes the record associated with the key. |
| `updateData` | `updateData<T>(key: string, modifier: (current: T \| null) => T): Promise<void>` | Executes an atomic read-modify-write cycle. |
| `clearAll` | `clearAll(): Promise<void>` | Purges all records from the current storage namespace. |
| `compareAndSetItem` | `compareAndSetItem(key: string, expected: string \| null, value: string \| null): Promise<boolean>` | Atomically sets `value` if the current item matches `expected`. |

Sources: [packages/core/src/services/storage/types.ts:1-16]()

---

## Storage Implementations

### DexieStorageProvider (IndexedDB)
Used primarily in web browsers and browser extensions. It wraps `Dexie` (IndexedDB) to provide high-capacity storage quotas without blocking the main execution thread.
*   **Database Name**: `PromptOptimizerDB` [packages/core/src/services/storage/dexieStorageProvider.ts:31-32]()
*   **Concurrency Control**: Implements `compareAndSetItem` using Dexie transactions for atomic read-compare-write operations, ensuring cross-tab/PWA window consistency [packages/core/src/services/storage/dexieStorageProvider.ts:105-115]().
*   **Atomic Update with Retry**: `atomicUpdate` includes a retry mechanism with exponential backoff for `PrematureCommitError` and falls back to a simple update if retries fail [packages/core/src/services/storage/dexieStorageProvider.ts:212-247]().

### LocalStorageProvider
A synchronous adapter targeting the browser `localStorage` API. Retained as a fallback mechanism, constrained by the standard 5MB storage ceiling.

### FileStorageProvider (Electron)
Designed for desktop deployments, persisting records directly to local JSON files via Node.js file system modules [docs/archives/114-desktop-file-storage/README.md]().
*   **Atomic Writes**: Implements `atomicWrite` using a temporary file followed by an atomic rename operation to prevent file corruption [packages/core/src/services/storage/fileStorageProvider.ts:206-230]().
*   **Backup & Recovery**: Automatically maintains a `.backup` snapshot file. If parsing the primary storage file fails, `loadFromFileWithRecovery` restores state from the backup [packages/core/src/services/storage/fileStorageProvider.ts:84-141]().
*   **Shutdown Safety**: Enforces maximum flush attempts (`MAX_FLUSH_ATTEMPTS = 3`) and timeouts (`MAX_FLUSH_TIME = 3000ms`) during application teardown [packages/core/src/services/storage/fileStorageProvider.ts:33-35]().

### MemoryStorageProvider
An in-memory implementation using a JavaScript `Map`. Used exclusively in unit tests and ephemeral runtime contexts.

### Image Storage Service (Specialized)
Binary image payloads (such as multi-image attachments and generation outputs) bypass the main text store and utilize an independent IndexedDB instance (`PromptOptimizerImageDB`) [packages/core/src/services/image/storage.ts:111-118]().
*   **Split Table Architecture**: Separates metadata queries (`imageMetadata`) from heavy base64 payload storage (`imageData`) [packages/core/src/services/image/storage.ts:31-36]().
*   **Schema Migration**: Version upgrades (`ImageDB` v2) trigger chunked migration of legacy records (batch size 25) [packages/core/src/services/image/storage.ts:37-71]().
*   **Quota & LRU Management**: Enforces cache ceilings and evicts items using Least Recently Used (LRU) indexing based on `accessedAt` timestamps [packages/core/src/services/image/storage.ts:109-118](), [packages/core/src/services/image/storage.ts:256-270]().

Sources: [packages/core/src/services/storage/fileStorageProvider.ts:18-230](), [packages/core/src/services/image/storage.ts:31-118](), [packages/core/src/services/storage/dexieStorageProvider.ts:105-115](), [packages/core/src/services/storage/dexieStorageProvider.ts:212-247]()

---

## Data Flow and Atomic Updates

To maintain consistency during high-frequency writes (such as rapid prompt history updates concurrent with user preference saves), storage providers serialize updates through synchronization locks. The `IStorageProvider` interface includes `compareAndSetItem` for atomic operations, which `DexieStorageProvider` implements using IndexedDB transactions [packages/core/src/services/storage/dexieStorageProvider.ts:105-115]().

### Atomic Update Execution Flow

**Atomic Update Sequence Diagram**

```mermaid
sequenceDiagram
    participant S as "ServiceConsumer<br/>packages/core/src/services/model/manager.ts"
    participant PS as "PreferenceService<br/>packages/core/src/services/preference/service.ts"
    participant SA as "StorageAdapter<br/>packages/core/src/services/storage/adapter.ts"
    participant ISP as "IStorageProvider<br/>packages/core/src/services/storage/types.ts"
    participant DSP as "DexieStorageProvider<br/>packages/core/src/services/storage/dexieStorageProvider.ts"
    participant IDB as "IndexedDB"

    S->>PS: "set(key, value)"
    PS->>PS: "assertValidPreferenceKey"
    PS->>PS: "assertSessionSnapshotSize"
    alt compareAndSet supported
        PS->>SA: "compareAndSet(key, expected, serializedValue)"
        SA->>DSP: "compareAndSetItem(key, expected, serializedValue)"
        DSP->>IDB: "transaction('rw', storage, () => ...)"
        IDB-->>DSP: "record"
        DSP->>IDB: "put/delete"
        IDB-->>DSP: "true/false"
        DSP-->>SA: "matched"
        SA-->>PS: "matched"
    else fallback to set
        PS->>SA: "setItem(key, serializedValue)"
        SA->>DSP: "setItem(key, serializedValue)"
        DSP->>IDB: "put({key, value, timestamp})"
        IDB-->>DSP: "void"
        DSP-->>SA: "void"
        SA-->>PS: "void"
    end
    PS-->>S: "void"
```
Sources: [packages/core/src/services/storage/fileStorageProvider.ts:282-320](), [packages/core/src/services/data/manager.ts:67-94](), [packages/core/src/services/preference/service.ts:163-180](), [packages/core/src/services/storage/dexieStorageProvider.ts:105-115]()

---

## Migration, Initialization, and Import/Export

### DataManager Coordination
The `DataManager` class orchestrates bulk import and export cycles across all registered core services (`HistoryManager`, `ModelManager`, `ImageModelManager`, `TemplateManager`, `PreferenceService`, and `ContextRepo`) [packages/core/src/services/data/manager.ts:43-65]().
*   **Export Payload**: Packages service outputs into a structured JSON envelope containing a format `version: 1` marker and namespaced data maps [packages/core/src/services/data/manager.ts:67-94]().
*   **Import Processing**: Parses incoming JSON strings, validates formats, supports backward compatibility with legacy export layouts, and aggregates partial import errors via `DataImportPartialFailedError` [packages/core/src/services/data/manager.ts:96-160]().

### Preference Service
The `PreferenceService` handles user settings and UI configurations [packages/core/src/services/preference/service.ts:177-185](). It includes mechanisms for:
*   **Key Normalization**: Converts legacy preference keys to their current standardized format (e.g., `"theme-id"` to `"app:settings:ui:theme-id"`) [packages/core/src/services/preference/service.ts:125-147]().
*   **Whitelist Validation**: Ensures that only predefined, safe UI setting keys and values are imported or exported, preventing injection of malicious data [packages/core/src/services/preference/service.ts:58-74](), [packages/core/src/services/preference/service.ts:150-172]().
*   **Session Snapshot Safety**: `PreferenceService` enforces a maximum size for session snapshots (`MAX_SESSION_SNAPSHOT_BYTES = 1MB`) to prevent storage errors and includes snapshot reading and atomic operations [packages/core/src/services/preference/service.ts:10-42](), [packages/core/src/services/preference/service.ts:163-188]().

### Favorite Asset Garbage Collection
To prevent storage leakage from unreferenced prompt assets, the UI layer implements automated Garbage Collection (GC):
*   **`runFavoriteAssetGc`**: Scans all active favorite prompt records, compiles referenced asset IDs, and purges orphaned entries from `ImageStorageService` [packages/ui/src/utils/favorite-asset-maintenance.ts:39-69]().
*   **`attachFavoriteAssetGc`**: Intercepts `deleteFavorite`, `deleteFavorites`, `updateFavorite`, and `importFavorites` calls via a JavaScript `Proxy` to trigger background GC automatically [packages/ui/src/utils/favorite-asset-maintenance.ts:71-123]().

### Session Restoration Safeguards
The session persistence layer implements recovery mechanisms for corrupted or oversized workspace states:
*   **Oversized Snapshots**: Intercepts `session_snapshot_too_large` exceptions and flushes invalid local snapshots [packages/ui/src/stores/session/useSessionManager.ts:45-74]().
*   **Missing Image References**: Detects `session_referenced_image_missing` errors during session hydration and nullifies broken image links to guarantee application startup [packages/ui/tests/unit/stores/session/session-manager.spec.ts:76-108]().
*   **Cross-Window Concurrency**: The system uses Web Locks for safe cross-window persistence, ensuring that imports and automatic image GC acquire exclusive locks, while regular session saves use shared locks [docs/architecture/workspace-persistence-safety.md:18-31]().

Sources: [packages/core/src/services/data/manager.ts:43-160](), [packages/core/src/services/preference/service.ts:10-188](), [packages/ui/src/utils/favorite-asset-maintenance.ts:39-123](), [packages/ui/src/stores/session/useSessionManager.ts:45-74]()

---

## Summary of Storage Types

| Provider Class | Target Environment | Backend Engine | Persistence | Capacity Limit |
| :--- | :--- | :--- | :--- | :--- |
| `DexieStorageProvider` | Web / Browser Extension | IndexedDB | Persistent | Gigabytes |
| `LocalStorageProvider` | Web (Legacy Fallback) | LocalStorage | Persistent | ~5MB |
| `FileStorageProvider` | Desktop (Electron) | Local Disk (JSON) | Persistent | Disk Space |
| `MemoryStorageProvider` | Unit Testing / Ephemeral | In-Memory Map | Volatile | System RAM |
| `ImageStorageService` | Multi-Platform (Images) | IndexedDB (Split Table) | Persistent | Configurable (50MB+) |

Sources: [packages/core/src/services/storage/fileStorageProvider.ts:18-44](), [packages/core/src/services/image/storage.ts:109-118](), [packages/core/src/services/storage/factory.ts:1-30]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/services/evaluation/service.ts](packages/core/src/services/evaluation/service.ts)
- [packages/core/src/services/evaluation/types.ts](packages/core/src/services/evaluation/types.ts)
- [packages/core/src/services/template/default-templates/evaluation/image/image2image/evaluation-prompt-only.ts](packages/core/src/services/template/default-templates/evaluation/image/image2image/evaluation-prompt-only.ts)
- [packages/core/src/services/template/default-templates/evaluation/image/image2image/evaluation-prompt-only_en.ts](packages/core/src/services/template/default-templates/evaluation/image/image2image/evaluation-prompt-only_en.ts)
- [packages/core/src/services/template/default-templates/evaluation/image/text2image/evaluation-compare.ts](packages/core/src/services/template/default-templates/evaluation/image/text2image/evaluation-compare.ts)
- [packages/core/src/services/template/default-templates/evaluation/image/text2image/evaluation-compare_en.ts](packages/core/src/services/template/default-templates/evaluation/image/text2image/evaluation-compare_en.ts)
- [packages/core/src/services/template/default-templates/evaluation/image/text2image/evaluation-prompt-only.ts](packages/core/src/services/template/default-templates/evaluation/image/text2image/evaluation-prompt-only.ts)
- [packages/core/src/services/template/default-templates/evaluation/image/text2image/evaluation-prompt-only_en.ts](packages/core/src/services/template/default-templates/evaluation/image/text2image/evaluation-prompt-only_en.ts)
- [packages/core/tests/unit/evaluation/image-compare-template-guardrails.test.ts](packages/core/tests/unit/evaluation/image-compare-template-guardrails.test.ts)
- [packages/core/tests/unit/evaluation/image-multimodal-evaluation.test.ts](packages/core/tests/unit/evaluation/image-multimodal-evaluation.test.ts)
- [packages/core/tests/unit/evaluation/service.test.ts](packages/core/tests/unit/evaluation/service.test.ts)
- [packages/core/tests/unit/template/image-evaluation-prompt-only-json-injection.test.ts](packages/core/tests/unit/template/image-evaluation-prompt-only-json-injection.test.ts)
- [packages/ui/src/utils/error.ts](packages/ui/src/utils/error.ts)
- [packages/ui/tests/unit/utils/error-i18n.spec.ts](packages/ui/tests/unit/utils/error-i18n.spec.ts)

</details>



The Evaluation System provides AI-powered quality assessment and improvement suggestions for prompts across all optimization workspaces. It evaluates prompt quality, test execution results, iteration requirements, and comparative benchmarks using dedicated LLM evaluation models.

The primary implementation resides in `EvaluationService` within `packages/core/src/services/evaluation/service.ts` [packages/core/src/services/evaluation/service.ts:189-201](), while UI integration is managed via composables such as `useEvaluation` and `useEvaluationHandler` in `packages/ui/src/composables/prompt/useEvaluation.ts` [packages/ui/src/composables/prompt/useEvaluation.ts:1-20]().

Sources:
- [packages/core/src/services/evaluation/service.ts:189-201]()
- [packages/ui/src/composables/prompt/useEvaluation.ts:1-20]()

---

## Evaluation Architecture and Code Entity Mapping

The evaluation system relies on a clean separation of concerns where UI composables dispatch requests to `EvaluationService` [packages/core/src/services/evaluation/service.ts:189-201](), which coordinates template retrieval via `TemplateManager` [packages/core/src/services/template/manager.ts](), model lookup via `IModelManager`, LLM execution via `ILLMService` [packages/core/src/services/llm/types.ts](), and optional multimodal processing via `IImageStorageService` and `IImageUnderstandingService` [packages/core/src/services/evaluation/service.ts:168-171]().

```mermaid
graph TB
    subgraph "UI Layer (Natural Language & User Action Space)"
        UI["useEvaluationHandler.ts"] --> Comp["useEvaluation.ts"]
        Comp --> Mgr["FunctionModelManager.vue"]
    end
    
    subgraph "Core Service Layer (Code Entity Space)"
        UI -- "calls evaluate()" --> Svc["EvaluationService"]
        Svc -- "getTemplate()" --> TM["TemplateManager"]
        Svc -- "sendMessageStream()" --> LLM["ILLMService"]
        Svc -- "getModel()" --> MM["IModelManager"]
        Svc -- "resolves media" --> ISS["IImageStorageService"]
        Svc -- "understands images" --> IUS["IImageUnderstandingService"]
    end
    
    subgraph "Data Structures & Contracts"
        Svc -- "returns" --> Resp["EvaluationResponse"]
        Resp --> Score["EvaluationScore"]
        Resp --> Patch["PatchOperation[]"]
        Resp --> Insights["CompareInsights"]
    end

    style Svc stroke-width:2px
    style TM stroke-width:2px
    style LLM stroke-width:2px
```

Sources:
- [packages/core/src/services/evaluation/service.ts:189-201]()
- [packages/core/src/services/evaluation/types.ts:29-50]()
- [packages/ui/src/composables/prompt/useEvaluation.ts:177-186]()

---

## Evaluation Types and Execution Flow

The system supports four distinct evaluation types specified by `EvaluationType` [packages/core/src/services/evaluation/types.ts:14-18]():

| Type | Purpose | Mandatory Request Fields |
|------|---------|-------------------------|
| `prompt-only` | Analyze static prompt quality without test output. | `target.workspacePrompt`, `evaluationModelKey` |
| `prompt-iterate` | Evaluate how well a prompt meets explicit iteration constraints. | `target.workspacePrompt`, `iterateRequirement`, `evaluationModelKey` |
| `result` | Evaluate a single test execution pair (input and output). | `target.workspacePrompt`, `testCase`, `snapshot`, `evaluationModelKey` |
| `compare` | Benchmark multiple prompt variants and execution snapshots. | `target.workspacePrompt`, `testCases`, `snapshots` (at least 2), `evaluationModelKey` |

### Execution Workflow
1. **Validation**: `EvaluationService.evaluate()` invokes validation logic checking for required fields, non-empty workspace prompts, and minimum snapshot constraints (e.g., rejecting compare requests with fewer than two snapshots) [packages/core/tests/unit/evaluation/service.test.ts:176-234]().
2. **Template Loading**: `TemplateManager` fetches the appropriate built-in template based on the mode and sub-mode configuration [packages/core/src/services/evaluation/service.ts:196-196]().
3. **Context Construction**: Input variables, user focus descriptions (`focusBrief`), reference prompts, and execution media blocks are injected into the template context.
4. **LLM Invocation**: Calls `ILLMService.sendMessage` or `ILLMService.sendMessageStream` using the selected `evaluationModelKey` [packages/core/tests/unit/evaluation/service.test.ts:143-144]().
5. **Parsing and Repair**: Utilizes `jsonrepair` to parse potentially malformed JSON output from the LLM into a structured `EvaluationResponse` [packages/core/src/services/evaluation/service.ts:58-58]().

```mermaid
sequenceDiagram
    participant UI as "useEvaluationHandler.ts"
    participant Svc as "EvaluationService"
    participant TM as "TemplateManager"
    participant LLM as "ILLMService"
    
    UI->>Svc: "evaluate(request)"
    Svc->>Svc: "validateRequest(request)"
    Svc->>TM: "getTemplate(templateId)"
    TM-->>Svc: "Template object"
    Svc->>LLM: "sendMessageStream(messages, options)"
    LLM-->>Svc: "Stream chunks / final text"
    Svc->>Svc: "jsonrepair() & parse EvaluationResponse"
    Svc-->>UI: "EvaluationResponse"
```

Sources:
- [packages/core/src/services/evaluation/service.ts:58-201]()
- [packages/core/src/services/evaluation/types.ts:14-18]()
- [packages/core/tests/unit/evaluation/service.test.ts:143-234]()

---

## Scoring and Structured Comparison System

Evaluations return a normalized 0-100 integer score across overall performance and specific dimensions defined by the active template.

### Scoring Scale & Semantic Levels
Scores are mapped in the UI layer (`useEvaluation.ts`) to semantic levels:
- **90–100**: `excellent`
- **80–89**: `good`
- **60–79**: `acceptable`
- **40–59**: `poor`
- **<40**: `very-poor`

### Structured Compare Sub-System
When executing `compare` requests with `compareMode: 'structured'`, `EvaluationService` constructs a rigorous multi-snapshot comparison plan:
1. **Normalization**: Raw test cases and snapshots are normalized into `NormalizedEvaluationTestCase` and `NormalizedEvaluationSnapshot` [packages/core/src/services/evaluation/service.ts:62-111]().
2. **Role Binding**: Snapshots are assigned roles such as `target`, `baseline`, `reference`, `referenceBaseline`, `replica`, or `auxiliary` [packages/core/src/services/evaluation/types.ts:227-233]().
3. **Judge Planning**: A pairwise `StructuredCompareJudgePlanItem[]` is generated to compare variants systematically (e.g., target vs. baseline) [packages/core/src/services/evaluation/service.ts:120-130]().
4. **Insights Synthesis**: Pairwise judgments (`CompareJudgement`), conflict signals (`CompareConflictSignal`), and stop recommendations (`CompareStopSignals`) are aggregated into `CompareInsights` [packages/core/src/services/evaluation/types.ts:238-290]().

Sources:
- [packages/core/src/services/evaluation/service.ts:62-130]()
- [packages/core/src/services/evaluation/types.ts:227-290]()
- [packages/core/src/services/template/default-templates/evaluation/image/text2image/evaluation-compare.ts:66-71]()

---

## Improvement Suggestions and Rewrite Mechanisms

The evaluation system provides actionable guidance through three primary mechanisms:

1. **Patch Plans (`patchPlan`)**: Returns a list of structured `PatchOperation` objects containing `op` (`replace`), `oldText`, `newText`, and an explanation `instruction` to edit the workspace prompt [packages/core/src/services/evaluation/types.ts:37-38](), [packages/core/src/services/template/default-templates/evaluation/image/text2image/evaluation-compare.ts:74-81]().
2. **Focus Briefs (`focusBrief`)**: Allows users or systems to specify highest-priority questions or aspects that the evaluator must prioritize [packages/core/src/services/evaluation/types.ts:40-47]().
3. **Evaluation Rewrite Integration**: `useEvaluationHandler` exposes handlers like `createRewriteFromEvaluationHandler` that feed evaluation insights and patch plans back into prompt generation workflows [packages/ui/src/composables/prompt/useEvaluationHandler.ts:22-96]().

Sources:
- [packages/core/src/services/evaluation/types.ts:37-47]()
- [packages/core/src/services/template/default-templates/evaluation/image/text2image/evaluation-compare.ts:74-81]()
- [packages/ui/src/composables/prompt/useEvaluationHandler.ts:22-96]()

---

## Multimodal Evaluation Support

The evaluation system supports multimodal evaluation for image generation and understanding workspaces.

### Key Implementation Details
- **Media Resolution**: `EvaluationService` resolves base64 or stored image assets using `imageStorageService` and `imageUnderstandingService` [packages/core/src/services/evaluation/service.ts:173-201]().
- **Template Guardrails**: Built-in image evaluation templates (e.g., `evaluation-image-text2image-compare`) incorporate strict guardrails against home-field bias, broad-intent overclaiming, and unauthorized injection of external toolchain syntax (such as ControlNet, LoRA, negative prompts, or random seeds) [packages/core/tests/unit/evaluation/image-compare-template-guardrails.test.ts:57-95]().
- **JSON Evidence Wrapping**: All prompt texts, reference prompts, and design contexts are securely JSON-wrapped during template processing to prevent prompt injection [packages/core/tests/unit/template/image-evaluation-prompt-only-json-injection.test.ts:30-39]().

Sources:
- [packages/core/src/services/evaluation/service.ts:173-201]()
- [packages/core/tests/unit/evaluation/image-multimodal-evaluation.test.ts:1-20]()
- [packages/core/tests/unit/evaluation/image-compare-template-guardrails.test.ts:57-95]()
- [packages/core/tests/unit/template/image-evaluation-prompt-only-json-injection.test.ts:30-39]()

---

## Provider and Evaluation Error Formatting

Robust error handling is implemented across both `EvaluationService` and UI utilities to present clean messages to users.

- **`formatExecutionErrorMessage`**: Implemented inside `EvaluationService` to unwrap nested errors, `Error` causes, and plain objects [packages/core/src/services/evaluation/service.ts:203-222]().
- **`getErrorMessage` & `getI18nErrorMessage`**: Located in `packages/ui/src/utils/error.ts`, these utilities translate error codes via i18n, normalize interpolation parameters, and prevent raw `[object Object]` displays [packages/ui/src/utils/error.ts:58-178]().
- **`formatErrorSummary`**: Combines a high-level summary with meaningful underlying error details [packages/ui/src/utils/error.ts:180-204]().

Sources:
- [packages/core/src/services/evaluation/service.ts:203-222]()
- [packages/ui/src/utils/error.ts:58-204]()
- [packages/ui/tests/unit/utils/error-i18n.spec.ts:77-107]()

---

# Page: Favorites and External Prompt Integration

# Favorites and External Prompt Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/services/favorite/electron-proxy.ts](packages/core/src/services/favorite/electron-proxy.ts)
- [packages/core/src/services/favorite/manager.ts](packages/core/src/services/favorite/manager.ts)
- [packages/core/src/services/favorite/type-converter.ts](packages/core/src/services/favorite/type-converter.ts)
- [packages/core/src/services/favorite/types.ts](packages/core/src/services/favorite/types.ts)
- [packages/core/src/utils/default-env.ts](packages/core/src/utils/default-env.ts)
- [packages/core/tests/services/favorite/tag-manager.test.ts](packages/core/tests/services/favorite/tag-manager.test.ts)
- [packages/core/tests/services/favorite/type-converter.test.ts](packages/core/tests/services/favorite/type-converter.test.ts)
- [packages/core/tests/unit/favorite/electron-proxy.test.ts](packages/core/tests/unit/favorite/electron-proxy.test.ts)
- [packages/extension/vite.config.ts](packages/extension/vite.config.ts)
- [packages/ui/postcss.config.js](packages/ui/postcss.config.js)
- [packages/ui/src/components/FavoriteManager.vue](packages/ui/src/components/FavoriteManager.vue)
- [packages/ui/src/components/FavoriteMediaPreviewPanel.vue](packages/ui/src/components/FavoriteMediaPreviewPanel.vue)
- [packages/ui/src/components/SaveFavoriteDialog.vue](packages/ui/src/components/SaveFavoriteDialog.vue)
- [packages/ui/src/components/common/PromptGardenImportDialog.vue](packages/ui/src/components/common/PromptGardenImportDialog.vue)
- [packages/ui/src/components/common/WorkspaceUtilityMenu.vue](packages/ui/src/components/common/WorkspaceUtilityMenu.vue)
- [packages/ui/src/components/media/AppPreviewImage.vue](packages/ui/src/components/media/AppPreviewImage.vue)
- [packages/ui/src/components/media/AppPreviewImageGroup.vue](packages/ui/src/components/media/AppPreviewImageGroup.vue)
- [packages/ui/src/composables/app/useAppPromptGardenImport.ts](packages/ui/src/composables/app/useAppPromptGardenImport.ts)
- [packages/ui/src/integrations/prompt-garden.integration.ts](packages/ui/src/integrations/prompt-garden.integration.ts)
- [packages/ui/src/integrations/registerOptionalIntegrations.ts](packages/ui/src/integrations/registerOptionalIntegrations.ts)
- [packages/ui/src/integrations/types.ts](packages/ui/src/integrations/types.ts)
- [packages/ui/src/styles/index.css](packages/ui/src/styles/index.css)
- [packages/ui/src/utils/prompt-garden-import.ts](packages/ui/src/utils/prompt-garden-import.ts)
- [packages/ui/tailwind.config.js](packages/ui/tailwind.config.js)
- [packages/ui/tests/unit/components/WorkspaceUtilityMenu.spec.ts](packages/ui/tests/unit/components/WorkspaceUtilityMenu.spec.ts)
- [packages/ui/tests/unit/composables/useAppPromptGardenImport.spec.ts](packages/ui/tests/unit/composables/useAppPromptGardenImport.spec.ts)
- [packages/ui/vite.config.ts](packages/ui/vite.config.ts)
- [packages/web/vite.config.ts](packages/web/vite.config.ts)
- [scripts/check-extension-release-secrets.mjs](scripts/check-extension-release-secrets.mjs)

</details>



## Purpose and Scope

This page documents the favorites management system and external prompt integration capabilities in the Prompt Optimizer (`@prompt-optimizer/core` and `@prompt-optimizer/ui`). It details:
- **FavoriteManager Service**: CRUD operations, category management, data migrations, and persistence via `IStorageProvider` [packages/core/src/services/favorite/manager.ts:35-56]().
- **Reproducibility System**: Variable definitions, parameters, and example input states stored with favorites [packages/ui/src/composables/app/useAppPromptGardenImport.ts:144-148]().
- **Prompt Garden Import Integration**: The external import contract, URL query handling, schema validation (`prompt-garden.prompt.v1`), and automatic workspace or favorite mapping [packages/ui/src/composables/app/useAppPromptGardenImport.ts:1-11]().
- **Resource-Aware Prompt Assets**: Full version history tracking (`PromptAsset` integration) within favorites [packages/core/src/services/favorite/manager.ts:72-87]().
- **Favorite Sharing and Export**: Self-contained HTML and portable export mechanisms [packages/ui/src/components/SaveFavoriteDialog.vue:1-65]().

Sources: `[packages/core/src/services/favorite/manager.ts:35-56]()`, `[packages/ui/src/composables/app/useAppPromptGardenImport.ts:1-11]()`, `[packages/ui/src/composables/app/useAppPromptGardenImport.ts:144-148]()`, `[packages/ui/src/components/SaveFavoriteDialog.vue:1-65]()`

---

## FavoriteManager Service

The `FavoriteManager` service provides persistent storage and lifecycle management for user-created and imported prompts. It coordinates with the `prompt-model` layer to keep favorites synchronized with application versioning rules [packages/core/src/services/favorite/manager.ts:35-56]().

### Data Structure and Persistence

The `FavoritePrompt` interface defines saved prompt records. The manager executes a `migrateLegacyData` step during initialization to upgrade older records lacking `functionMode` or modern metadata fields [packages/core/src/services/favorite/manager.ts:165-214]().

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique identifier for the favorite. |
| `title` | `string` | User-visible name of the favorite. |
| `content` | `string` | The primary prompt text or serialized structure. |
| `functionMode` | `'basic' \| 'context' \| 'image'` | Target function mode. |
| `metadata` | `Record<string, any>` | Extended properties including Prompt Garden snapshots and `promptAsset` versions. |

Sources: `[packages/core/src/services/favorite/manager.ts:35-56]()`, `[packages/core/src/services/favorite/manager.ts:165-214]()`

### Prompt Asset Integration

Favorites are resource-aware. When a favorite is added or updated, `FavoriteManager` leverages `refreshPromptAssetFromFavorite` to construct a `PromptAsset` structure inside its metadata. This permits favorites to store a full version chain instead of a static string [packages/core/src/services/favorite/manager.ts:72-87]().

### Category Management

`FavoriteManager` manages categories for organizing prompts. The `ensureDefaultCategories` method is called by the UI to populate initial localized categories if the store is empty [packages/core/src/services/favorite/manager.ts:217-250]().

Sources: `[packages/core/src/services/favorite/manager.ts:72-87]()`, `[packages/core/src/services/favorite/manager.ts:217-250]()`

---

## Reproducibility System

The reproducibility system encapsulates a favorite's runtime environment—including variable definitions and test example sets.

### Key Entities and Functions

- **FavoriteReproducibilityExample**: A data structure containing `parameters` (variable key-value maps) and `inputImages` (asset IDs) [packages/ui/src/composables/app/useAppPromptGardenImport.ts:144-148]().
- **parseFavoriteReproducibility**: Extracts variables and examples from metadata.
- **applyFavoriteExample**: Injects example inputs into the active session's variable manager and image slots.
- **TypeMapper**: Handles conversions between data representations for reproducibility records [packages/core/src/services/favorite/manager.ts:19-19]().

Sources: `[packages/core/src/services/favorite/manager.ts:19-19]`, `[packages/ui/src/composables/app/useAppPromptGardenImport.ts:144-148]()`

---

## External Prompt Integration (Prompt Garden)

External prompt importing is managed via the **Prompt Garden** integration. It is orchestrated by `useAppPromptGardenImport` [packages/ui/src/composables/app/useAppPromptGardenImport.ts:1-11]() and registered via `integration` in `packages/ui/src/integrations/prompt-garden.integration.ts` [packages/ui/src/integrations/prompt-garden.integration.ts:5-33]().

### Architecture Overview

After the initial session state has been restored, the watcher checks for `importCode` query parameters in the router [packages/ui/src/composables/app/useAppPromptGardenImport.ts:13-21]().

Title: "Prompt Garden Import Flow"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        URL["LocationQuery \"importCode=NB-001&saveToFavorites=confirm\""]
    end
    
    subgraph "CodeEntitySpace"
        WATCH["useAppPromptGardenImport.ts: watch(hasRestoredInitialState)"]
        FETCH["globalThis.fetch(gardenBaseUrl + importCode)"]
        VALIDATE["SchemaValidation: prompt-garden.prompt.v1"]
        RESOLVE["resolveTargetKey()"]
        STORE_SELECT["PiniaStoreSelect: useBasicSystemSession, useProMultiMessageSession, etc."]
        WRITE["clearWorkspaceContentForExternalApply()"]
        SAVE_MODE{"saveToFavorites check"}
        AUTO["FavoriteManager.addFavorite()"]
        DIALOG["SaveFavoriteDialog.vue"]
    end
    
    URL --> WATCH
    WATCH --> FETCH
    FETCH --> VALIDATE
    VALIDATE --> RESOLVE
    RESOLVE --> STORE_SELECT
    STORE_SELECT --> WRITE
    WRITE --> SAVE_MODE
    SAVE_MODE -- "auto" --> AUTO
    SAVE_MODE -- "confirm" --> DIALOG
```

Sources: `[packages/ui/src/composables/app/useAppPromptGardenImport.ts:13-21]()`, `[packages/ui/src/integrations/prompt-garden.integration.ts:5-33]()`

### Import Contract (v1 Schema)

The endpoint expects JSON matching the `prompt-garden.prompt.v1` schema [packages/ui/src/composables/app/useAppPromptGardenImport.ts:180-182]().

| Parameter | Type | Description |
|-----------|------|-------------|
| `importCode` | `string` | Unique identifier (e.g., `NB-001`) [packages/ui/src/composables/app/useAppPromptGardenImport.ts:183-183](). |
| `optimizerTarget` | `object` | Specifies `subModeKey` to route the prompt to the correct workspace [packages/ui/src/composables/app/useAppPromptGardenImport.ts:186-188](). |
| `prompt` | `object` | Supports `format: 'text'` or `'messages'` [packages/ui/src/composables/app/useAppPromptGardenImport.ts:189-193](). |
| `variables` | `array` | Definitions for `GardenSnapshotVariable` [packages/ui/src/composables/app/useAppPromptGardenImport.ts:194-194](). |

Sources: `[packages/ui/src/composables/app/useAppPromptGardenImport.ts:180-206]()`

### Target Workspace Resolution

`resolveTargetKey` determines the destination workspace (`basic-system`, `pro-multi`, `image-text2image`, etc.). It evaluates an explicit `subModeKey` query parameter, falls back to `optimizerTarget.subModeKey` from the response, checks the current route, and defaults to `basic-system` [packages/ui/src/composables/app/useAppPromptGardenImport.ts:124-135]().

### Automatic Favorite Saving

The `saveToFavorites` parameter dictates whether an import flows into the favorite library:
- `auto`: Automatically persists the prompt as a new favorite.
- `confirm`: Opens `SaveFavoriteDialog.vue` with prefilled data for manual confirmation.
- Omitted/other values: Applies the prompt directly to the workspace without saving to favorites [packages/ui/src/composables/app/useAppPromptGardenImport.ts:208-214]().

Sources: `[packages/ui/src/composables/app/useAppPromptGardenImport.ts:124-135]()`, `[packages/ui/src/composables/app/useAppPromptGardenImport.ts:208-214]`, `[packages/ui/src/components/SaveFavoriteDialog.vue:1-65]()`

---

## Favorite Sharing and Export

Sharing utilities (`FavoriteShareExportDialog` and sharing utils) let users export prompts portably.

### Export Formats

1. **HTML Export**: Generates a self-contained HTML file containing an embedded payload with prompt definitions and assets.
2. **PNG Export**: Injects metadata into PNG text chunks so that the image file carries its own prompt instructions.

### Privacy and Filtering

Export filters fields according to export preferences (e.g., omitting variable defaults, example inputs, history versions, or Garden metadata).

Sources: `[packages/ui/src/components/SaveFavoriteDialog.vue:1-65]()`

---

## Workspace Utility Integration

Workspace utility components provide the UI entry point for Prompt Garden actions inside active workspaces.

### Key Actions
- **Discover**: Opens the Prompt Garden web portal in a new browser tab.
- **Import Code**: Opens dialogs to input an import code manually.
- **Import Favorite**: Triggers the import flow with `saveToFavorites=confirm` to save an external prompt directly to the favorite library.

Sources: `[packages/ui/src/integrations/prompt-garden.integration.ts:5-33]()`

---

## Media Asset Management

Remote image assets (covers and showcases) are managed via `IImageStorageService` during import and export cycles.

### Persistence Logic
When importing from Prompt Garden, `persistImageSourceAsAssetId` downloads external image URLs, saves them to local IndexedDB, and binds a stable `assetId` to the favorite metadata [packages/ui/src/composables/app/useAppPromptGardenImport.ts:33-35]().

### Components
- **FavoriteMediaPreviewPanel**: Renders associated media assets.
- **GardenSnapshotPreview**: Displays full Prompt Garden metadata snapshots.

Sources: `[packages/ui/src/composables/app/useAppPromptGardenImport.ts:33-35]()`

---

## Implementation Details

### Favorite Saving Logic
`SaveFavoriteDialog.vue` manages favorite creation and editing, using `findFavoriteBySourceAssetRef` to detect existing records when editing from an active source [packages/ui/src/components/SaveFavoriteDialog.vue:170-177]().

Title: "Favorite Update Flow"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        USER_ACTION["UserClicksSaveOrUpdate"]
    end

    subgraph "CodeEntitySpace"
        INIT["SaveFavoriteDialog.vue: watch(props.show)"]
        FIND["findFavoriteBySourceAssetRef()"]
        TARGET["Set targetMode create or update"]
        FORM["FavoriteEditorForm.vue"]
        SAVE["handleSaved()"]
        UPDATE["FavoriteManager.updateFavorite()"]
        ADD["FavoriteManager.addFavorite()"]
    end

    USER_ACTION --> INIT
    INIT --> FIND
    FIND --> TARGET
    TARGET --> FORM
    FORM --> SAVE
    SAVE -- "update" --> UPDATE
    SAVE -- "create" --> ADD
```

Sources: `[packages/ui/src/components/SaveFavoriteDialog.vue:170-177]`, `[packages/core/src/services/favorite/manager.ts:35-56]()`

### Favorite Library UI
`FavoriteLibraryWorkspace.vue` implements the core library layout, wrapped in a modal by `FavoriteManager.vue` for cross-workspace access [packages/ui/src/components/FavoriteManager.vue:13-18]().

Sources: `[packages/ui/src/components/FavoriteManager.vue:13-18]()`

---

# Page: Prompt Model Standardization Layer

# Prompt Model Standardization Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/workspace-persistence-safety.md](docs/architecture/workspace-persistence-safety.md)
- [packages/core/src/services/preference/types.ts](packages/core/src/services/preference/types.ts)
- [packages/core/tests/unit/preference/compare-and-set.test.ts](packages/core/tests/unit/preference/compare-and-set.test.ts)
- [packages/core/tests/unit/preference/indexeddb-compare-and-set.test.ts](packages/core/tests/unit/preference/indexeddb-compare-and-set.test.ts)
- [packages/core/tests/unit/preference/read-snapshot.test.ts](packages/core/tests/unit/preference/read-snapshot.test.ts)
- [packages/ui/src/components/context-mode/ImportExportDialog.vue](packages/ui/src/components/context-mode/ImportExportDialog.vue)
- [packages/ui/src/composables/context/useContextEditor.ts](packages/ui/src/composables/context/useContextEditor.ts)
- [packages/ui/src/composables/session/useCompactSessionAutosave.ts](packages/ui/src/composables/session/useCompactSessionAutosave.ts)
- [packages/ui/src/services/DataImportExportManager.ts](packages/ui/src/services/DataImportExportManager.ts)
- [packages/ui/src/services/PromptDataConverter.ts](packages/ui/src/services/PromptDataConverter.ts)
- [packages/ui/src/stores/session/useSessionManager.ts](packages/ui/src/stores/session/useSessionManager.ts)
- [packages/ui/src/types/data-converter.ts](packages/ui/src/types/data-converter.ts)
- [packages/ui/tests/unit/components/ImportExportDialog.spec.ts](packages/ui/tests/unit/components/ImportExportDialog.spec.ts)
- [packages/ui/tests/unit/composables/useCompactSessionAutosave.spec.ts](packages/ui/tests/unit/composables/useCompactSessionAutosave.spec.ts)
- [packages/ui/tests/unit/composables/useContextEditor.i18n.spec.ts](packages/ui/tests/unit/composables/useContextEditor.i18n.spec.ts)
- [packages/ui/tests/unit/services/DataImportExportManager.spec.ts](packages/ui/tests/unit/services/DataImportExportManager.spec.ts)

</details>



The Prompt Model Standardization Layer provides a unified data abstraction for prompts across all workspace types (Basic, Pro/Context, and Image). It decouples high-level application features—such as favorites, history, and backups—from the specific internal states of individual workspaces, ensuring that prompt data is "resource-aware" and consistently handled regardless of its origin [packages/core/src/services/prompt-model/session.ts:1-19](). It also coordinates multi-format transformations via data converters and persistence managers [packages/ui/src/services/PromptDataConverter.ts:15-35](), [packages/core/src/services/data/manager.ts:48-72]().

Sources: [packages/core/src/services/prompt-model/session.ts:1-19](), [packages/ui/src/services/PromptDataConverter.ts:15-35](), [packages/core/src/services/data/manager.ts:48-72]()

---

## Core Abstractions

This layer introduces several key interfaces and types to represent prompt data in a platform-agnostic way, facilitating a transition from legacy session snapshots to a structured model.

### PromptModeKey and PromptContract
The system uses `PromptModeKey` to identify the specific workspace sub-mode (e.g., `basic-system`, `pro-variable`, `image-text2image`). The `PromptContract` acts as the primary envelope for a standardized prompt, containing the content, its versioning info, and metadata [packages/core/src/services/prompt-model/session.ts:119-140]().

### PromptContent and Versioning
Prompt data is structured into `PromptContent` objects, which are tracked via `PromptContentVersion`. This allows the system to maintain a history of changes even for complex prompts that include variables or multi-image inputs [packages/core/src/services/prompt-model/session.ts:202-212](). Additionally, standard prompt structures like `StandardPromptData` and `PromptDataConverter` handle multi-format normalization between LangFuse, OpenAI, and internal representations [packages/ui/src/services/PromptDataConverter.ts:15-40](), [packages/ui/src/types/data-converter.ts:14-50]().

| Entity | Role |
| :--- | :--- |
| `PromptContent` | The raw data of a prompt (text, messages, or image parameters) [packages/core/src/services/prompt-model/session.ts:202-212](). |
| `PromptContentVersion` | A specific snapshot of `PromptContent` with a unique ID and timestamp [packages/core/src/services/prompt-model/session.ts:202-212](). |
| `PromptSessionRegistry` | A registry that maps session IDs to their respective mode and content history [packages/core/src/services/prompt-model/session.ts:102-108](). |
| `PromptDataConverter` | Converts external schemas (OpenAI requests, LangFuse traces) into standardized internal contracts [packages/ui/src/services/PromptDataConverter.ts:15-50](). |

Sources: [packages/core/src/services/prompt-model/session.ts:102-212](), [packages/ui/src/services/PromptDataConverter.ts:15-50](), [packages/ui/src/types/data-converter.ts:14-50]()

---

## Session Projection and Asset Binding

To bridge the gap between workspace states and the standardized model, the layer provides projection utilities and specialized state management like `useSessionManager` [packages/ui/src/stores/session/useSessionManager.ts:1-18]() and `DataImportExportManager` [packages/ui/src/services/DataImportExportManager.ts:11-20]().

### Prompt Session Projection
The session projection utilities convert volatile workspace states into a stable `PromptSession`. Functions like `hydratePromptSessionWithOptimizationChain` map specific history chain records and snapshots into the standard format [packages/core/src/services/prompt-model/history.ts:185-200]().

### Session Asset Binding and Source Asset References
`SourceAssetRef` and asset bindings link prompts to external resources or origins. 

*   **`PromptSourceRef`**: Tracks the origin of a prompt (e.g., `workspace`, `favorite`, `garden`, `history`, `external`, or `unknown`) [packages/core/src/services/prompt-model/favorite.ts:143-165]().
*   **`PromptExample`**: Represents test run or reproduction examples converted via `promptExampleFromTestRun` [packages/core/src/services/prompt-model/example.ts:97-149]().

### Natural Language to Code Entity Mapping (Session Flow)

Title: "Session Flow Natural Language to Code Entity Mapping"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserOpt["User optimizes a prompt in Workspace Mode"] --> UserTrig["User triggers test run or saves favorite"]
    end

    subgraph CodeEntitySpaceCore["Code Entity Space (@prompt-optimizer/core)"]
        UserTrig --> FnExample["promptExampleFromTestRun()"]
        FnExample --> TypeRun["PromptTestRun"]
        TypeRun --> TypeChain["PromptOptimizationChain"]
        TypeChain --> FnHydrate["hydratePromptSessionWithOptimizationChain()"]
        FnHydrate --> FavMgr["FavoriteManager / promptAssetFromFavorite()"]
    end

    subgraph PersistenceLayer
        FavMgr --> Storage["IStorageProvider / DexieStorageProvider"]
    end
```
Sources: [packages/core/src/services/prompt-model/example.ts:97-149](), [packages/core/src/services/prompt-model/history.ts:185-200](), [packages/core/src/services/prompt-model/favorite.ts:1-16]()

---

## Resource-Aware Favorites

Favorites are treated as **Resource-Aware Prompt Assets**. They carry version history and reproducibility examples [packages/core/src/services/prompt-model/favorite.ts:1-16]().

### Projecting Favorites into Assets
The `promptAssetFromFavorite` function projects a plain `FavoritePrompt` into a standardized `PromptAsset` structure without changing its core persistence shape [packages/core/tests/unit/prompt-model/favorite.test.ts:27-51](). It normalizes metadata variables, conversation messages, parameters, and input/output image references [packages/core/tests/unit/prompt-model/favorite.test.ts:53-135]().

### Natural Language to Code Entity Mapping (Favorite Asset Flow)

Title: "Favorite Asset Flow Natural Language to Code Entity Mapping"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserBrowse["User browses Favorites Library"] --> UserSelect["User selects favorite prompt with variables and test examples"]
    end

    subgraph CodeEntitySpaceCore["Code Entity Space (@prompt-optimizer/core)"]
        UserSelect --> FnAsset["promptAssetFromFavorite()"]
        FnAsset --> TypeFav["FavoritePrompt"]
        TypeFav --> TypeContract["PromptContract"]
        TypeContract --> TypeAsset["PromptAsset"]
    end

    subgraph StorageLayer
        TypeAsset --> StorageAdd["FavoriteManager.addFavorite()"]
    end
```
Sources: [packages/core/tests/unit/prompt-model/favorite.test.ts:27-135](), [packages/core/src/services/prompt-model/favorite.ts:1-16]()

---

## Key Normalization Functions

*   **`legacySessionSubModeKeyToPromptModeKey`**: Maps older session sub-mode keys (e.g., `pro-multi`) to standard `PromptModeKey` values [packages/core/src/services/prompt-model/session.ts:119-140]().
*   **`promptModeKeyToLegacySessionSubModeKey`**: Inverse mapping utility for backward compatibility [packages/core/src/services/prompt-model/session.ts:142-147]().
*   **`promptExampleFromTestRun`**: Converts a `PromptTestRun` into a standardized `PromptExample` containing input/output parameters and revision metadata [packages/core/src/services/prompt-model/example.ts:97-149]().
*   **`PromptDataConverter.fromOpenAI` / `fromLangFuse`**: Normalizes incoming foreign schemas into `StandardPromptData` for workspace consumption [packages/ui/src/services/PromptDataConverter.ts:23-210]().

| Legacy Key | Standard Mode Key |
| :--- | :--- |
| `pro-multi` | `pro-conversation` [packages/core/src/services/prompt-model/session.ts:128]() |
| `pro-variable` | `pro-variable` [packages/core/src/services/prompt-model/session.ts:125]() |
| `image-multiimage` | `image-multiimage` [packages/core/src/services/prompt-model/session.ts:135]() |

Sources: [packages/core/src/services/prompt-model/session.ts:119-147](), [packages/core/src/services/prompt-model/example.ts:97-149](), [packages/ui/src/services/PromptDataConverter.ts:23-210]()

---

# Page: Image Generation and Understanding Services

# Image Generation and Understanding Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/image-mode.md](docs/image-mode.md)
- [packages/core/src/constants/error-codes.ts](packages/core/src/constants/error-codes.ts)
- [packages/core/src/services/data/electron-proxy.ts](packages/core/src/services/data/electron-proxy.ts)
- [packages/core/src/services/image-model/manager.ts](packages/core/src/services/image-model/manager.ts)
- [packages/core/src/services/image-understanding/service.ts](packages/core/src/services/image-understanding/service.ts)
- [packages/core/src/services/image-understanding/types.ts](packages/core/src/services/image-understanding/types.ts)
- [packages/core/src/services/image/adapters/dashscope.ts](packages/core/src/services/image/adapters/dashscope.ts)
- [packages/core/src/services/image/adapters/gemini.ts](packages/core/src/services/image/adapters/gemini.ts)
- [packages/core/src/services/image/adapters/modelscope.ts](packages/core/src/services/image/adapters/modelscope.ts)
- [packages/core/src/services/image/adapters/openai.ts](packages/core/src/services/image/adapters/openai.ts)
- [packages/core/src/services/image/adapters/openrouter.ts](packages/core/src/services/image/adapters/openrouter.ts)
- [packages/core/src/services/image/adapters/seedream.ts](packages/core/src/services/image/adapters/seedream.ts)
- [packages/core/src/services/image/adapters/siliconflow.ts](packages/core/src/services/image/adapters/siliconflow.ts)
- [packages/core/src/services/image/electron-proxy.ts](packages/core/src/services/image/electron-proxy.ts)
- [packages/core/src/services/image/index.ts](packages/core/src/services/image/index.ts)
- [packages/core/src/services/image/input-normalizer.ts](packages/core/src/services/image/input-normalizer.ts)
- [packages/core/src/services/image/service.ts](packages/core/src/services/image/service.ts)
- [packages/core/src/services/image/types.ts](packages/core/src/services/image/types.ts)
- [packages/core/src/services/llm/adapters/abstract-adapter.ts](packages/core/src/services/llm/adapters/abstract-adapter.ts)
- [packages/core/src/services/llm/adapters/openrouter-adapter.ts](packages/core/src/services/llm/adapters/openrouter-adapter.ts)
- [packages/core/src/services/template/default-templates/image-optimize/image2image/image2image-optimize.ts](packages/core/src/services/template/default-templates/image-optimize/image2image/image2image-optimize.ts)
- [packages/core/src/services/template/default-templates/image-optimize/image2image/image2image-optimize_en.ts](packages/core/src/services/template/default-templates/image-optimize/image2image/image2image-optimize_en.ts)
- [packages/core/src/services/template/default-templates/image-optimize/image2image/json-structured-optimize.ts](packages/core/src/services/template/default-templates/image-optimize/image2image/json-structured-optimize.ts)
- [packages/core/src/services/template/default-templates/image-optimize/image2image/json-structured-optimize_en.ts](packages/core/src/services/template/default-templates/image-optimize/image2image/json-structured-optimize_en.ts)
- [packages/core/src/services/template/default-templates/image-optimize/iterate/image-iterate-general.ts](packages/core/src/services/template/default-templates/image-optimize/iterate/image-iterate-general.ts)
- [packages/core/src/services/template/default-templates/image-optimize/iterate/image-iterate-general_en.ts](packages/core/src/services/template/default-templates/image-optimize/iterate/image-iterate-general_en.ts)
- [packages/core/src/services/template/default-templates/image-optimize/multiimage/multiimage-optimize.ts](packages/core/src/services/template/default-templates/image-optimize/multiimage/multiimage-optimize.ts)
- [packages/core/src/services/template/default-templates/image-optimize/multiimage/multiimage-optimize_en.ts](packages/core/src/services/template/default-templates/image-optimize/multiimage/multiimage-optimize_en.ts)
- [packages/core/src/services/template/default-templates/image-optimize/text2image/chinese-model-optimize.ts](packages/core/src/services/template/default-templates/image-optimize/text2image/chinese-model-optimize.ts)
- [packages/core/src/services/template/default-templates/image-optimize/text2image/chinese-model-optimize_en.ts](packages/core/src/services/template/default-templates/image-optimize/text2image/chinese-model-optimize_en.ts)
- [packages/core/src/services/template/default-templates/image-optimize/text2image/creative-text2image.ts](packages/core/src/services/template/default-templates/image-optimize/text2image/creative-text2image.ts)
- [packages/core/src/services/template/default-templates/image-optimize/text2image/creative-text2image_en.ts](packages/core/src/services/template/default-templates/image-optimize/text2image/creative-text2image_en.ts)
- [packages/core/src/services/template/default-templates/image-optimize/text2image/general-image-optimize.ts](packages/core/src/services/template/default-templates/image-optimize/text2image/general-image-optimize.ts)
- [packages/core/src/services/template/default-templates/image-optimize/text2image/general-image-optimize_en.ts](packages/core/src/services/template/default-templates/image-optimize/text2image/general-image-optimize_en.ts)
- [packages/core/src/services/template/default-templates/image-optimize/text2image/json-structured-optimize.ts](packages/core/src/services/template/default-templates/image-optimize/text2image/json-structured-optimize.ts)
- [packages/core/src/services/template/default-templates/image-optimize/text2image/json-structured-optimize_en.ts](packages/core/src/services/template/default-templates/image-optimize/text2image/json-structured-optimize_en.ts)
- [packages/core/src/services/template/default-templates/image-optimize/text2image/photography-optimize.ts](packages/core/src/services/template/default-templates/image-optimize/text2image/photography-optimize.ts)
- [packages/core/src/services/template/default-templates/image-optimize/text2image/photography-optimize_en.ts](packages/core/src/services/template/default-templates/image-optimize/text2image/photography-optimize_en.ts)
- [packages/core/tests/integration/image-adapters.test.ts](packages/core/tests/integration/image-adapters.test.ts)
- [packages/core/tests/integration/image-e2e-acceptance.test.ts](packages/core/tests/integration/image-e2e-acceptance.test.ts)
- [packages/core/tests/unit/image-understanding/service.test.ts](packages/core/tests/unit/image-understanding/service.test.ts)
- [packages/core/tests/unit/image/dashscope-adapter.test.ts](packages/core/tests/unit/image/dashscope-adapter.test.ts)
- [packages/core/tests/unit/image/gemini-adapter.test.ts](packages/core/tests/unit/image/gemini-adapter.test.ts)
- [packages/core/tests/unit/image/image-model-manager.test.ts](packages/core/tests/unit/image/image-model-manager.test.ts)
- [packages/core/tests/unit/image/image-service.test.ts](packages/core/tests/unit/image/image-service.test.ts)
- [packages/core/tests/unit/image/modelscope-adapter.test.ts](packages/core/tests/unit/image/modelscope-adapter.test.ts)
- [packages/core/tests/unit/image/openai-adapter.test.ts](packages/core/tests/unit/image/openai-adapter.test.ts)
- [packages/core/tests/unit/image/openrouter-adapter.test.ts](packages/core/tests/unit/image/openrouter-adapter.test.ts)
- [packages/core/tests/unit/image/openrouter-integration.test.ts](packages/core/tests/unit/image/openrouter-integration.test.ts)
- [packages/core/tests/unit/image/seedream-adapter.test.ts](packages/core/tests/unit/image/seedream-adapter.test.ts)
- [packages/core/tests/unit/services/electron-proxy-ipc-serialization.test.ts](packages/core/tests/unit/services/electron-proxy-ipc-serialization.test.ts)
- [packages/core/tests/unit/template/image-json-structure-preservation-guardrails.test.ts](packages/core/tests/unit/template/image-json-structure-preservation-guardrails.test.ts)
- [packages/ui/src/stores/session/useImageMultiImageSession.ts](packages/ui/src/stores/session/useImageMultiImageSession.ts)
- [packages/ui/tests/unit/composables/useImageModelManager-connection-test-fix.spec.ts](packages/ui/tests/unit/composables/useImageModelManager-connection-test-fix.spec.ts)
- [packages/ui/tests/unit/stores/session/image-multiimage-session-persistence.spec.ts](packages/ui/tests/unit/stores/session/image-multiimage-session-persistence.spec.ts)
- [tests/e2e/session-persistence/cross-window-conflict.spec.ts](tests/e2e/session-persistence/cross-window-conflict.spec.ts)

</details>



This page documents the architecture, implementation, and workflow of the image generation and multimodal understanding services within the `@prompt-optimizer/core` package. It covers `ImageService`, the provider adapter hierarchy (OpenAI, Gemini, Seedream, DashScope, ModelScope, OpenRouter, SiliconFlow), input normalization rules, the image-understanding service, and specialized image optimization templates.

---

## 1. Core Architecture and `ImageService`

The image subsystem relies on a three-tier design separating providers, models, and user configurations (`Provider` $\rightarrow$ `Model` $\rightarrow$ `Configuration`) [packages/core/src/services/image/types.ts:16-69](). 

`ImageService` acts as the primary orchestrator implementing `IImageService` [packages/core/src/services/image/service.ts:34-47](). It handles request validation across three modes—`Text2ImageRequest`, `Image2ImageRequest`, and `MultiImageRequest` [packages/core/src/services/image/types.ts:105-118]()—before dispatching requests to the appropriate adapter via `IImageAdapterRegistry` [packages/core/src/services/image/types.ts:183-207](). Configuration is managed independently through `ImageModelManager`, which handles CRUD operations and automatic backfilling of default model specifications [packages/core/src/services/image-model/manager.ts:25-137]().

In Electron environments, `ElectronImageServiceProxy` intercepts calls on the renderer process and forwards them securely across the IPC bridge [packages/core/src/services/image/electron-proxy.ts:47-106]().

### Diagram: Natural Language Space to Code Entity Space — Image Generation Data Flow

```mermaid
graph TD
  subgraph Natural_Language_Space ["Natural Language Space"]
    NL_Prompt["User Prompt & Optional Images"]
  end

  subgraph Code_Entity_Space ["Code Entity Space"]
    IS["ImageService.generate() <br/> packages/core/src/services/image/service.ts"]
    Val["ImageService.validateRequest() <br/> packages/core/src/services/image/service.ts"]
    Reg["createImageAdapterRegistry() <br/> packages/core/src/services/image/adapters/registry.ts"]
    Adapter["AbstractImageProviderAdapter.generate() <br/> packages/core/src/services/image/adapters/abstract-adapter.ts"]
    API["Provider API REST/SDK Call"]
  end

  NL_Prompt -->|Request Payload| IS
  IS --> Val
  Val -->|Config & Capabilities| Reg
  Reg --> Adapter
  Adapter -->|HTTP Fetch / SDK| API

  style Natural_Language_Space fill:none,stroke:#000,stroke-width:1px
  style Code_Entity_Space fill:none,stroke:#000,stroke-width:1px
```

Sources: [packages/core/src/services/image/service.ts:34-80](), [packages/core/src/services/image/electron-proxy.ts:47-60](), [packages/core/src/services/image-model/manager.ts:25-50]()

---

## 2. Image Provider Adapters

All image provider adapters extend `AbstractImageProviderAdapter` and implement `IImageProviderAdapter` [packages/core/src/services/image/types.ts:166-179](). They manage static fallback models, dynamic model fetching via REST or SDKs, parameter definitions, and test request generation.

### Supported Adapters Table

| Provider ID | Adapter Class | Default Base URL | Dynamic Models | Key Capabilities |
| :--- | :--- | :--- | :--- | :--- |
| `openai` | `OpenAIImageAdapter` [packages/core/src/services/image/adapters/openai.ts:26-51]() | `https://api.openai.com/v1` | Supported (`/models`) [packages/core/src/services/image/adapters/openai.ts:100-136]() | Text2Image, Image2Image, MultiImage |
| `gemini` | `GeminiImageAdapter` [packages/core/src/services/image/adapters/gemini.ts:13-34]() | `https://generativelanguage.googleapis.com` | Supported (`GoogleGenAI`) [packages/core/src/services/image/adapters/gemini.ts:106-143]() | Text2Image, Image2Image, MultiImage |
| `seedream` | `SeedreamImageAdapter` [packages/core/src/services/image/adapters/seedream.ts:172-196]() | `https://ark.cn-beijing.volces.com/api/v3` | Static (Doubao Seedream) [packages/core/src/services/image/adapters/seedream.ts:179-196]() | Text2Image, Image2Image, MultiImage |
| `dashscope` | `DashScopeImageAdapter` [packages/core/src/services/image/adapters/dashscope.ts:22-53]() | `https://dashscope.aliyuncs.com` | Static (Qwen Image) [packages/core/src/services/image/adapters/dashscope.ts:34-53]() | Text2Image, Image2Image, MultiImage |
| `modelscope` | `ModelScopeImageAdapter` [packages/core/src/services/image/adapters/modelscope.ts:1-80]() | `https://api-inference.modelscope.cn/v1` | Supported | Text2Image, Image2Image |
| `openrouter` | `OpenRouterImageAdapter` [packages/core/src/services/image/adapters/openrouter.ts:13-38]() | `https://openrouter.ai/api/v1` | Supported (`output_modalities`) [packages/core/src/services/image/adapters/openrouter.ts:76-126]() | Text2Image, Image2Image, MultiImage |
| `siliconflow` | `SiliconFlowImageAdapter` [packages/core/src/services/image/adapters/siliconflow.ts:1-50]() | `https://api.siliconflow.cn/v1` | Supported | Text2Image, Image2Image |

Sources: [packages/core/src/services/image/adapters/openai.ts:26-51](), [packages/core/src/services/image/adapters/gemini.ts:13-34](), [packages/core/src/services/image/adapters/seedream.ts:172-196](), [packages/core/src/services/image/adapters/dashscope.ts:22-53](), [packages/core/src/services/image/adapters/openrouter.ts:13-38]()

---

## 3. Input Normalization Policy

The `input-normalizer.ts` module ensures that incoming base64 images, MIME types, and constraints adhere to target LLM and image provider standards before transmission [packages/core/src/services/image/input-normalizer.ts:1-60]().

Key utilities:
* `estimateBase64Bytes(b64)`: Computes approximate byte size from base64 string lengths.
* `isStandardLlmInputMimeType(mime)`: Validates accepted MIME headers (`image/png`, `image/jpeg`, `image/webp`, etc.).
* `normalizeImageInputForLlm(input)`: Strips invalid headers or converts non-conforming formats [packages/core/src/services/image/input-normalizer.ts:20-30]().

Sources: [packages/core/src/services/image/input-normalizer.ts:1-50]()

---

## 4. Image Understanding Service

The `ImageUnderstandingService` handles multimodal inference tasks such as analyzing reference images, extracting styles, or assisting prompt optimization workflows [packages/core/src/services/image-understanding/service.ts:1-65]().

### Diagram: Natural Language Space to Code Entity Space — Image Understanding Flow

```mermaid
graph TD
  subgraph Natural_Language_Space ["Natural Language Space"]
    ImageInput["Uploaded Image & Query Prompt"]
  end

  subgraph Code_Entity_Space ["Code Entity Space"]
    IUS["ImageUnderstandingService.analyze() <br/> packages/core/src/services/image-understanding/service.ts"]
    Types["ImageUnderstandingRequest / Result <br/> packages/core/src/services/image-understanding/types.ts"]
    LLM_Svc["LLMService.chat() <br/> packages/core/src/services/llm/service.ts"]
  end

  ImageInput --> IUS
  IUS --> Types
  Types --> LLM_Svc

  style Natural_Language_Space fill:none,stroke:#000,stroke-width:1px
  style Code_Entity_Space fill:none,stroke:#000,stroke-width:1px
```

Sources: [packages/core/src/services/image-understanding/service.ts:1-50](), [packages/core/src/services/image-understanding/types.ts:1-16]()

---

## 5. Image Optimization Templates

Specialized prompt templates under `packages/core/src/services/template/default-templates/image-optimize/` guide LLMs to transform crude user prompts into refined instructions tailored for image generation models [packages/core/src/services/template/default-templates/image-optimize/text2image/chinese-model-optimize.ts:1-40]().

Categories include:
* `text2image/`: General, photography, Chinese aesthetics [packages/core/src/services/template/default-templates/image-optimize/text2image/chinese-model-optimize.ts:4-15](), and JSON-structured templates [packages/core/src/services/template/default-templates/image-optimize/text2image/json-structured-optimize_en.ts:1-30]().
* `image2image/`: Design text edit [packages/core/src/services/template/default-templates/image-optimize/image2image/image2image-optimize.ts:1-40]() and style transfer optimizations.
* `multiimage/`: Multi-image reference composition guidance.
* `iterate/`: Iterative prompt refiners based on previous generation outputs.

Sources: [packages/core/src/services/template/default-templates/image-optimize/text2image/chinese-model-optimize.ts:1-96](), [packages/core/src/services/template/default-templates/image-optimize/image2image/image2image-optimize.ts:1-40](), [packages/core/src/services/template/default-templates/image-optimize/text2image/json-structured-optimize_en.ts:1-30]()

---

# Page: User Interface Layer

# User Interface Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/extension/src/App.vue](packages/extension/src/App.vue)
- [packages/ui/src/components/OptimizationModeSelector.vue](packages/ui/src/components/OptimizationModeSelector.vue)
- [packages/ui/src/components/PromptPanel.vue](packages/ui/src/components/PromptPanel.vue)
- [packages/ui/src/composables/index.ts](packages/ui/src/composables/index.ts)
- [packages/ui/src/composables/mode/useProSubMode.ts](packages/ui/src/composables/mode/useProSubMode.ts)
- [packages/ui/src/index.ts](packages/ui/src/index.ts)
- [packages/web/src/App.vue](packages/web/src/App.vue)

</details>



## Purpose and Scope

The User Interface Layer (`@prompt-optimizer/ui`) implements the complete presentation tier for Prompt Optimizer. This layer provides Vue 3 components, composables, and styling that render the application across all deployment targets, including web (`packages/web/src/App.vue`), browser extensions (`packages/extension/src/App.vue`), and desktop shells. It consumes services from the Core Services Layer and implements mode-specific workflows, internationalization, session management, and responsive layouts.

For platform-specific adaptations, see [Platform Implementations](#4). For core business logic, see [Core Services Layer](#2).

Sources: [packages/ui/src/index.ts:1-157](), [packages/web/src/App.vue:1-36](), [packages/extension/src/App.vue:1-25]()

---

## UI Package Architecture

The `@prompt-optimizer/ui` package acts as the central hub for all user interface components, composables, and styling. It is designed to be platform-agnostic, allowing identical UI code to run across web, Electron desktop, and browser extensions by embedding `PromptOptimizerApp` as its root orchestrator [packages/web/src/App.vue:14](), [packages/extension/src/App.vue:13](). Public entry points and component exports are defined in `packages/ui/src/index.ts` [packages/ui/src/index.ts:25-118](), exposing utility composables, router configurations, and Naive UI bindings [packages/ui/src/index.ts:120-156]().

### Code-to-System Mapping: UI Component Hierarchy

The following diagram bridges user-facing UI component concepts to their exact code entities within `@prompt-optimizer/ui`.

Title: "UI Component Hierarchy Code Bridge"
```mermaid
graph TD
    Root["PromptOptimizerApp<br/>packages/ui/src/components/app-layout/index.ts"] --> Layout["MainLayoutUI<br/>packages/ui/src/components/MainLayout.vue"]
    Layout --> Router["router<br/>packages/ui/src/router/index.ts"]
    
    subgraph "Workspaces"
        Router --> ProMulti["ContextSystemWorkspace<br/>packages/ui/src/components/context-mode/ContextSystemWorkspace.vue"]
        Router --> ProVar["ContextUserWorkspace<br/>packages/ui/src/components/context-mode/ContextUserWorkspace.vue"]
    end
    
    subgraph "Core UI Entities"
        ProVar --> Input["InputPanelUI<br/>packages/ui/src/components/InputPanel.vue"]
        ProVar --> Output["PromptPanelUI<br/>packages/ui/src/components/PromptPanel.vue"]
        ProVar --> Test["TestAreaPanel<br/>packages/ui/src/components/TestAreaPanel.vue"]
        ProMulti --> Conv["ConversationManager<br/>packages/ui/src/components/context-mode/ConversationManager.vue"]
    end
```

Sources: [packages/ui/src/index.ts:54-119](), [packages/ui/src/components/MainLayout.vue:1-71]()

### Code-to-System Mapping: Core Services and UI Integration

The following diagram maps UI composables and selectors directly to their underlying persistence and mode services in the architecture.

Title: "Service and UI Integration Bridge"
```mermaid
graph TD
    Selector["OptimizationModeSelectorUI<br/>packages/ui/src/components/OptimizationModeSelector.vue"] --> ProSubMode["useProSubMode<br/>packages/ui/src/composables/mode/useProSubMode.ts"]
    ProSubMode --> PrefService["PreferenceService<br/>packages/core/src/services/preference.ts"]
    
    subgraph "Composables Tier"
        ProSubMode --> SessionStore["Pinia Session Stores<br/>packages/ui/src/stores/"]
    end
    
    subgraph "Service Tier"
        PrefService --> Storage["IStorageProvider<br/>packages/core/src/storage/"]
    end
```

Sources: [packages/ui/src/components/OptimizationModeSelector.vue:1-122](), [packages/ui/src/composables/mode/useProSubMode.ts:1-98]()

---

## Sub-Topics and Child Pages

### 3.1. Application Shell and Internationalization
The `PromptOptimizerApp` component acts as the root orchestrator, driven by router state and service injection. `MainLayoutUI` structures the viewport, branding, and navigation headers, while the i18n system handles locale switching and Electron synchronization.
For details, see [Application Shell and Internationalization](#3.1).

Sources: [packages/web/src/App.vue:1-36](), [packages/ui/src/components/MainLayout.vue:1-71]()

### 3.2. Workspace Components
Workspace architecture provides split-pane layouts, version management, test variants, and utility menus via provide/inject patterns. Modes are partitioned into Basic, Pro/Context, and Image workspaces.
For details, see [Workspace Components](#3.2).

Sources: [packages/ui/src/index.ts:102-114](), [packages/ui/src/components/OptimizationModeSelector.vue:1-50]()

### 3.3. Model Management UI
Provides CRUD workflows, connection testing, dynamic model parameter config, provider pill selectors, and CORS warnings for text, image, and function models via `ModelManagerUI` and related modals.
For details, see [Model Management UI](#3.3).

Sources: [packages/ui/src/index.ts:56](), [packages/ui/src/index.ts:106-107]()

### 3.4. Template Management UI
Covers category switching, CRUD operations, simple-to-advanced message migration, fullscreen template editing, and session store integration via `TemplateManagerUI`.
For details, see [Template Management UI](#3.4).

Sources: [packages/ui/src/index.ts:60]()

### 3.5. Input Panels and Optimization UI
Explains `InputPanelUI` for variable extraction and editing, and `PromptPanelUI` for prompt iteration, version tracking, and evaluation badge integration using emit-based events.
For details, see [Input Panels and Optimization UI](#3.5).

Sources: [packages/ui/src/index.ts:57](), [packages/ui/src/index.ts:64](), [packages/ui/src/components/PromptPanel.vue:1-133]()

### 3.6. Variable Extraction and Smart Generation
Covers variable bridging (`useVariableAwareInputBridge`), temporary variable panels, variable manager modals, and smart value generation hooks.
For details, see [Variable Extraction and Smart Generation](#3.6).

Sources: [packages/ui/src/index.ts:72-75]()

### 3.7. Content Display and Rendering
Documents `OutputDisplay` (diff views, editing, fullscreen), the document model output pipeline, Markdown and XML renderers, HTML preview sandboxes, and tool call displays.
For details, see [Content Display and Rendering](#3.7).

Sources: [packages/ui/src/index.ts:58](), [packages/ui/src/index.ts:88-97]()

### 3.8. Test Panels and Multi-Column Testing
Covers `TestAreaPanel`, `TestControlBar`, multi-variant testing columns (A/B/C/D), fingerprint staleness checks, and evaluation badges.
For details, see [Test Panels and Multi-Column Testing](#3.8).

Sources: [packages/ui/src/index.ts:79-82]()

### 3.9. Composables and Reusable Logic
Explains key composables like `useModelManager`, `usePromptHistory`, `useEvaluationHandler`, and dependency injection patterns across workspaces, including `useProSubMode` [packages/ui/src/composables/mode/useProSubMode.ts:37-98]().
For details, see [Composables and Reusable Logic](#3.9).

Sources: [packages/ui/src/composables/mode/useProSubMode.ts:37-98]()

### 3.10. Session Management with Pinia
Documents Pinia session stores per mode, CAS conflict detection, asset binding, projection utilities, and image persistence.
For details, see [Session Management with Pinia](#3.10).

Sources: [packages/ui/src/index.ts:33]()

### 3.11. Data Manager and Import/Export UI
Covers `DataManagerUI` for bulk imports/exports, resource-complete backup packages, remote S3/WebDAV/R2 backups, and lossless JSON round-trips.
For details, see [Data Manager and Import/Export UI](#3.11).

Sources: [packages/ui/src/index.ts:85]()

### 3.12. Favorites Library UI
Documents the Favorites Library workspace components, CRUD lifecycle, category/tag management, sharing dialogs, and preview extension hosts for prompt garden snapshots.
For details, see [Favorites Library UI](#3.12).

Sources: [packages/ui/src/index.ts:97-100]()

### 3.13. Mobile and Compact Layout Architecture
Explains responsive compact workspace detection (`isCompact`), adaptive modals, mobile rows/lists, compact navigation, and PWA mobile design considerations.
For details, see [Mobile and Compact Layout Architecture](#3.13).

Sources: [packages/ui/src/components/MainLayout.vue:4-11](), [packages/ui/src/components/OptimizationModeSelector.vue:124-135]()

---

## Child Pages

- [Application Shell and Internationalization](#3.1)
- [Workspace Components](#3.2)
- [Model Management UI](#3.3)
- [Template Management UI](#3.4)
- [Input Panels and Optimization UI](#3.5)
- [Variable Extraction and Smart Generation](#3.6)
- [Content Display and Rendering](#3.7)
- [Test Panels and Multi-Column Testing](#3.8)
- [Composables and Reusable Logic](#3.9)
- [Session Management with Pinia](#3.10)
- [Data Manager and Import/Export UI](#3.11)
- [Favorites Library UI](#3.12)
- [Mobile and Compact Layout Architecture](#3.13)

---

# Page: Application Shell and Internationalization

# Application Shell and Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/mobile-pwa-acceptance.md](docs/architecture/mobile-pwa-acceptance.md)
- [packages/desktop/config/constants.js](packages/desktop/config/constants.js)
- [packages/desktop/config/update-config.js](packages/desktop/config/update-config.js)
- [packages/desktop/config/update-config.test.js](packages/desktop/config/update-config.test.js)
- [packages/desktop/config/update-delivery-policy.js](packages/desktop/config/update-delivery-policy.js)
- [packages/desktop/config/update-delivery-policy.test.js](packages/desktop/config/update-delivery-policy.test.js)
- [packages/ui/src/components/ActionButton.vue](packages/ui/src/components/ActionButton.vue)
- [packages/ui/src/components/ContentCard.vue](packages/ui/src/components/ContentCard.vue)
- [packages/ui/src/components/MainLayout.vue](packages/ui/src/components/MainLayout.vue)
- [packages/ui/src/components/Panel.vue](packages/ui/src/components/Panel.vue)
- [packages/ui/src/components/ThemeToggleUI.vue](packages/ui/src/components/ThemeToggleUI.vue)
- [packages/ui/src/components/UpdaterModal.vue](packages/ui/src/components/UpdaterModal.vue)
- [packages/ui/src/components/app-layout/AppHeaderActions.vue](packages/ui/src/components/app-layout/AppHeaderActions.vue)
- [packages/ui/src/composables/system/useAppInitializer.ts](packages/ui/src/composables/system/useAppInitializer.ts)
- [packages/ui/src/composables/system/useUpdater.ts](packages/ui/src/composables/system/useUpdater.ts)
- [packages/ui/src/config/naive-theme.ts](packages/ui/src/config/naive-theme.ts)
- [packages/ui/src/i18n/README.md](packages/ui/src/i18n/README.md)
- [packages/ui/src/plugins/i18n.ts](packages/ui/src/plugins/i18n.ts)
- [packages/ui/src/utils/workspace-preview-models.ts](packages/ui/src/utils/workspace-preview-models.ts)
- [packages/ui/tests/unit/components/AppHeaderActions.spec.ts](packages/ui/tests/unit/components/AppHeaderActions.spec.ts)
- [packages/ui/tests/unit/utils/workspace-preview-models.spec.ts](packages/ui/tests/unit/utils/workspace-preview-models.spec.ts)
- [packages/web/public/pwa/apple-touch-icon.png](packages/web/public/pwa/apple-touch-icon.png)
- [packages/web/public/pwa/icon-192.png](packages/web/public/pwa/icon-192.png)
- [packages/web/public/pwa/icon-512.png](packages/web/public/pwa/icon-512.png)
- [packages/web/vite.workspace-preview.config.ts](packages/web/vite.workspace-preview.config.ts)

</details>



## Purpose and Scope

This document describes the top-level application shell that wraps all UI functionality, the routing system that maps URLs to workspace components, and the internationalization (`i18n`) infrastructure supporting multiple locales (`en-US`, `zh-CN`, `zh-TW`). It also covers theme management for visual customization, Electron main process synchronization for desktop deployments, and themed UI components such as tooltips, action buttons, and language switchers.

For information about individual workspace components, see [3.2](). For details on core service initialization and dependency injection, see [2]().

---

## Application Shell Architecture & Root Orchestration

The application shell acts as the root orchestrator for all platform targets (web, desktop, browser extension). It manages the initialization lifecycle, service injection, and global router views.

### Component Hierarchy and Data Flow

```mermaid
graph TB
    subgraph "PlatformEntryPoints"
        WebApp["web/src/App.vue"]
        ExtApp["extension/src/App.vue"]
        DesktopMain["desktop/main.js"]
    end
    
    subgraph "CoreApplicationShell"
        PromptApp["PromptOptimizerApp.vue"]
        NConfigProvider["NConfigProvider"]
        MainLayout["packages/ui/src/components/MainLayout.vue"]
        RouterView["RouterView"]
    end
    
    subgraph "InternationalizationAndTheme"
        I18nPlugin["packages/ui/src/plugins/i18n.ts"]
        ThemeHook["useNaiveTheme()"]
    end

    WebApp --> PromptApp
    ExtApp --> PromptApp
    DesktopMain -- "Loads Renderer" --> PromptApp
    
    PromptApp --> NConfigProvider
    NConfigProvider --> MainLayout
    MainLayout --> RouterView
    
    PromptApp -. "initializes" .-> I18nPlugin
    PromptApp -. "applies" .-> ThemeHook
```
Sources: [packages/ui/src/components/MainLayout.vue:1-69](), [packages/ui/src/plugins/i18n.ts:1-187]()

### Lifecycle and Service Injection

The shell monitors application bootstrapping through a multi-stage status mechanism:
1. **Loading state**: Displays a progress indicator while services initialize.
2. **Service Verification**: Assures `AppServices` injection via Vue's provide/inject mechanism (`provide('services', services)`).
3. **Mounted State**: Renders the `MainLayout` component [packages/ui/src/components/MainLayout.vue:4-67]() containing the top-level navigation, core navigation slot, and `RouterView`.

The `useAppInitializer` composable [packages/ui/src/composables/system/useAppInitializer.ts:96-101]() is responsible for creating and initializing all core services based on the detected environment (Web or Electron). It handles Electron API readiness via `waitForElectronApi()` [packages/ui/src/composables/system/useAppInitializer.ts:134](), proxies services for Electron [packages/ui/src/composables/system/useAppInitializer.ts:145-150](), and performs startup safety checks for storage. It also manages the `startupRepairReport` [packages/ui/src/composables/system/useAppInitializer.ts:100]() which can be consumed to report issues during startup.

```mermaid
graph TD
    A["PromptOptimizerApp"] --> B{"useAppInitializer()"}
    B --> C{"isRunningInElectron()"}
    C -- "Yes" --> D["waitForElectronApi()"]
    D -- "Ready" --> E["InstantiateElectronProxyServices"]
    C -- "No" --> F["InstantiateWebServices"]
    E --> G["ServicesReady_AppServices"]
    F --> G
    G --> H["provide_services"]
    H --> I["MainLayout_vue"]
    I --> J["RouterView"]
```
Sources: [packages/ui/src/components/MainLayout.vue:1-69](), [packages/ui/src/plugins/i18n.ts:90-96](), [packages/ui/src/composables/system/useAppInitializer.ts:96-101](), [packages/ui/src/composables/system/useAppInitializer.ts:130-181]()

---

## Layout Structure (`MainLayoutUI`)

The layout is structured around `MainLayout.vue`, which provides a fixed-position application frame using Naive UI layout components (`NLayout`, `NLayoutHeader`, `NLayoutContent`, `NFlex`) [packages/ui/src/components/MainLayout.vue:4-61](). It also includes responsive logic for compact viewports, adjusting height and content styles based on `isCompact` [packages/ui/src/components/MainLayout.vue:4-9]().

### Slot-Based Composition

`MainLayout.vue` exposes several slots to decouple shell layout from workspace features:

| Slot Name | Target Element / Purpose | Code Reference |
|-----------|--------------------------|----------------|
| `mobile-nav` | Mobile-specific navigation header | [packages/ui/src/components/MainLayout.vue:11]() |
| `title` | Header brand title and logo | [packages/ui/src/components/MainLayout.vue:37]() |
| `core-nav` | Core navigation elements (workspace mode tabs) | [packages/ui/src/components/MainLayout.vue:44]() |
| `actions` | Action buttons (theme switcher, language switcher, settings) | [packages/ui/src/components/MainLayout.vue:50]() |
| `main` | Primary content area hosting `RouterView` | [packages/ui/src/components/MainLayout.vue:61]() |
| `modals` | Global dialog and drawer containers | [packages/ui/src/components/MainLayout.vue:67]() |

The entire layout is wrapped in `ToastUI` [packages/ui/src/components/MainLayout.vue:3](), which provides the `NMessageProvider` context for application-wide notifications. The logo (`AppPreviewImage`) is dynamically sized based on window width [packages/ui/src/components/MainLayout.vue:137-144]() and includes a fallback SVG [packages/ui/src/components/MainLayout.vue:105-113]().

Sources: [packages/ui/src/components/MainLayout.vue:1-69]()

---

## Internationalization (`i18n`) System

The internationalization layer is built on `vue-i18n` [packages/ui/src/plugins/i18n.ts:99-112]() and supports three locales: `zh-CN`, `zh-TW`, and `en-US` [packages/ui/src/plugins/i18n.ts:14-17]().

### Locale Resolution and Initialization Flow

```mermaid
graph TD
    subgraph "InitializationFlow_packages_ui_src_plugins_i18n_ts"
        Start["initializeLanguage()"]
        GetBrowser["getBrowserPreferredLocale()"]
        CheckServices{"servicesRef.value available?"}
        GetPref["getPreference_UI_SETTINGS_KEYS_PREFERRED_LANGUAGE"]
        Sanitize["sanitizeSupportedLocale()"]
        SetLocale["i18n.global.locale.value = resolved"]
    end
    
    subgraph "ElectronMainProcessSync"
        WatchLocale["watch_i18n_global_locale"]
        SyncElectron["syncLocaleToElectronMain(locale)"]
        API["window.electronAPI.app.setLocale()"]
    end

    Start --> GetBrowser
    Start --> CheckServices
    CheckServices -- "Yes" --> GetPref
    GetPref --> Sanitize
    Sanitize --> SetLocale
    SetLocale --> WatchLocale
    WatchLocale --> SyncElectron
    SyncElectron --> API
```
Sources: [packages/ui/src/plugins/i18n.ts:53-136]()

### Key Functions and Modules

- **`normalizeLocaleCandidate`**: Validates and maps raw locale strings (such as `en`, `zh-Hant`, `zh-TW`) to `SupportedLocale` [packages/ui/src/plugins/i18n.ts:19-51]().
- **`getBrowserPreferredLocale`**: Determines the user's preferred locale from the browser's `navigator.languages` [packages/ui/src/plugins/i18n.ts:53-64]().
- **`sanitizeSupportedLocale`**: Ensures that a given locale string is one of the `SUPPORTED_LOCALES`, falling back to a default if invalid [packages/ui/src/plugins/i18n.ts:66-71]().
- **`initializeLanguage`**: Reads the user's preferred language from persistent storage via `getPreference` using `UI_SETTINGS_KEYS.PREFERRED_LANGUAGE` [packages/ui/src/plugins/i18n.ts:138-168](). If no preference is saved, it defaults to the browser's preferred locale.
- **`syncLocaleToElectronMain`**: Automatically synchronizes locale changes in desktop builds to the Electron main process via `window.electronAPI.app.setLocale` so native menus and context menus adapt immediately [packages/ui/src/plugins/i18n.ts:114-123](). This ensures a consistent language experience across the application and its native components.

Sources: [packages/ui/src/plugins/i18n.ts:1-187]()

---

## Theme Management and Themed UI Components

The application supports multiple color themes (`light`, `dark`, `blue`, `classic`, `green`, `purple`) managed via `useNaiveTheme` and `ThemeToggleUI.vue` [packages/ui/src/components/ThemeToggleUI.vue:34-38](). The `ThemeToggleUI` component dynamically renders SVG icons for each theme [packages/ui/src/components/ThemeToggleUI.vue:49-53]() and displays the current theme label using internationalization [packages/ui/src/components/ThemeToggleUI.vue:59-61](). Global Naive UI overrides are defined in `packages/ui/src/config/naive-theme.ts` [packages/ui/src/config/naive-theme.ts:1-156]().

### Themed UI Primitives

- **`ThemedTooltip.vue`**: Wraps Naive UI's `NTooltip` and integrates with tooltip composition logic to resolve tooltip density, padding, and popover colors based on active theme variables.
- **`ActionButton.vue`**: Provides a standardized button wrapper supporting loading states, icons, and responsive label truncation [packages/ui/src/components/ActionButton.vue:1-22](). It uses `NButton` and computes its type and size based on props [packages/ui/src/components/ActionButton.vue:60-61]().
- **`LanguageSwitchDropdown.vue`**: Renders a dropdown menu for locale selection (`zh-CN`, `zh-TW`, `en-US`), persisting user choice via preference storage.
- **`AppHeaderActions.vue`**: This component groups various action buttons in the application header, including navigation to page-level features like Favorites and modal-based management interfaces (Templates, History, Model Manager, Data Manager, Variable Manager) [packages/ui/src/components/app-layout/AppHeaderActions.vue:15-84](). It also includes auxiliary actions like theme switching, GitHub link, and an "About" popover displaying the app version and links to the website and documentation [packages/ui/src/components/app-layout/AppHeaderActions.vue:86-145]().

Sources: [packages/ui/src/components/ThemeToggleUI.vue:1-76](), [packages/ui/src/components/ActionButton.vue:1-73](), [packages/ui/src/components/app-layout/AppHeaderActions.vue:1-146](), [packages/ui/src/config/naive-theme.ts:1-156]()

---

## Router-Driven State Management and Navigation Guards

Routing is managed by `vue-router`, mapping URLs to specific workspace views with guards validating sub-modes and routing criteria.

Sources: [packages/ui/src/router/guards.ts:1-50]()

---

# Page: Workspace Components

# Workspace Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/components/InputPanel.vue](packages/ui/src/components/InputPanel.vue)
- [packages/ui/src/components/app-layout/PromptOptimizerApp.vue](packages/ui/src/components/app-layout/PromptOptimizerApp.vue)
- [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue](packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue)
- [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue](packages/ui/src/components/basic-mode/BasicUserWorkspace.vue)
- [packages/ui/src/components/common/OptimizeWorkspaceLayout.vue](packages/ui/src/components/common/OptimizeWorkspaceLayout.vue)
- [packages/ui/src/components/common/TestWorkspaceLayout.vue](packages/ui/src/components/common/TestWorkspaceLayout.vue)
- [packages/ui/src/components/common/VariantTestWorkspaceLayout.vue](packages/ui/src/components/common/VariantTestWorkspaceLayout.vue)
- [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue](packages/ui/src/components/context-mode/ContextSystemWorkspace.vue)
- [packages/ui/src/components/context-mode/ContextUserWorkspace.vue](packages/ui/src/components/context-mode/ContextUserWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageImage2ImageWorkspace.vue](packages/ui/src/components/image-mode/ImageImage2ImageWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageMultiImageWorkspace.vue](packages/ui/src/components/image-mode/ImageMultiImageWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue](packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue)
- [packages/ui/tests/unit/components/TestWorkspaceControls.spec.ts](packages/ui/tests/unit/components/TestWorkspaceControls.spec.ts)
- [packages/ui/tests/unit/components/TestWorkspaceLayout.spec.ts](packages/ui/tests/unit/components/TestWorkspaceLayout.spec.ts)

</details>



This page documents the workspace architecture that forms the foundation of the Prompt Optimizer UI. Workspaces are specialized Vue components that provide mode-specific optimization interfaces, each tailored to a particular prompt engineering workflow (basic text optimization, multi-turn conversation, image generation, etc.). This page covers the shared architecture, common features, and integration patterns used across all workspace types.

For detailed documentation of specific workspace implementations, see:
- [Basic Mode Workspaces](#3.2.1) — Document `BasicSystemWorkspace` and `BasicUserWorkspace`, explaining single-prompt optimization workflows, system vs user prompt differences, basic mode testing capabilities, and single-image attachment for multimodal testing.
- [Pro/Context Mode Workspaces](#3.2.2) — Explain `ContextSystemWorkspace` (multi-turn conversation with `ConversationManager`) and `ContextUserWorkspace` (variable-based testing without conversation), including message selection, tool call support, and the prompt display adapter pattern.
- [Image Mode Workspaces](#3.2.3) — Document `ImageText2ImageWorkspace`, `ImageImage2ImageWorkspace`, and `ImageMultiImageWorkspace`, covering image generation workflows, image upload handling, variable management integration, multi-image input guards, and provider input normalizer quirks.

Sources: [packages/ui/src/components/app-layout/PromptOptimizerApp.vue:62-77](), [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:2-6](), [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue:2-9](), [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:14-22]()

## Route-Driven Workspace Architecture

Workspaces are rendered through Vue Router's `<RouterView>` component in `PromptOptimizerApp.vue` [packages/ui/src/components/app-layout/PromptOptimizerApp.vue:70-77](). The application uses a two-level routing structure: `/{functionMode}/{subMode}`, where `functionMode` determines the primary workflow category and `subMode` selects the specific workspace variant.

Title: "RouteToWorkspaceComponentResolution"
```mermaid
graph TB
    subgraph "RouterInfrastructure"
        ROUTER["router"]
        ROUTE_VIEW["RouterView"]
        CURRENT_ROUTE["currentRoute.value.path"]
    end
    
    subgraph "RoutePatterns"
        BASIC_SYSTEM["/basic/system"]
        BASIC_USER["/basic/user"]
        PRO_MULTI["/pro/multi"]
        PRO_VARIABLE["/pro/variable"]
        IMAGE_T2I["/image/text2image"]
        IMAGE_I2I["/image/image2image"]
        IMAGE_MULTI["/image/multiimage"]
    end
    
    subgraph "WorkspaceComponents"
        BSW["BasicSystemWorkspace.vue"]
        BUW["BasicUserWorkspace.vue"]
        CSW["ContextSystemWorkspace.vue"]
        CUW["ContextUserWorkspace.vue"]
        T2IW["ImageText2ImageWorkspace.vue"]
        I2IW["ImageImage2ImageWorkspace.vue"]
        MIW["ImageMultiImageWorkspace.vue"]
    end
    
    ROUTER --> ROUTE_VIEW
    CURRENT_ROUTE --> ROUTER
    
    ROUTE_VIEW -. "route match" .-> BASIC_SYSTEM
    ROUTE_VIEW -. "route match" .-> BASIC_USER
    ROUTE_VIEW -. "route match" .-> PRO_MULTI
    ROUTE_VIEW -. "route match" .-> PRO_VARIABLE
    ROUTE_VIEW -. "route match" .-> IMAGE_T2I
    ROUTE_VIEW -. "route match" .-> IMAGE_I2I
    ROUTE_VIEW -. "route match" .-> IMAGE_MULTI
    
    BASIC_SYSTEM --> BSW
    BASIC_USER --> BUW
    PRO_MULTI --> CSW
    PRO_VARIABLE --> CUW
    IMAGE_T2I --> T2IW
    IMAGE_I2I --> I2IW
    IMAGE_MULTI --> MIW
```

Sources: [packages/ui/src/components/app-layout/PromptOptimizerApp.vue:62-77](), [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:2-6](), [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue:2-6](), [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue:2-9](), [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:14-22](), [packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue:2-9]()

### SubModeKey Pattern

Internally, the application uses a composite identifier called `SubModeKey` (reflected in `data-mode` attributes) to uniquely identify each workspace across session management, history restoration, and data import systems.

| SubModeKey | Route | Workspace Component | Session Store |
|------------|-------|---------------------|---------------|
| `basic-system` | `/basic/system` | `BasicSystemWorkspace` | `useBasicSystemSession` |
| `basic-user` | `/basic/user` | `BasicUserWorkspace` | `useBasicUserSession` |
| `pro-multi` | `/pro/multi` | `ContextSystemWorkspace` | `useProMultiMessageSession` |
| `pro-variable` | `/pro/variable` | `ContextUserWorkspace` | `useProVariableSession` |
| `image-text2image` | `/image/text2image` | `ImageText2ImageWorkspace` | `useImageText2ImageSession` |
| `image-image2image` | `/image/image2image` | `ImageImage2ImageWorkspace` | `useImageImage2ImageSession` |
| `image-multiimage` | `/image/multiimage` | `ImageMultiImageWorkspace` | `useImageMultiImageSession` |

Sources: [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:2-6](), [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue:2-9](), [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:14-22](), [packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue:2-9]()

## Workspace Component Composition and Natural Language Mapping

All workspaces share a common architectural pattern built from reusable UI components, utilizing a split-pane layout with version management, input parsing, and testing areas. The underlying composables (`useWorkspaceSplit`, `useTestVariantBindings`) coordinate execution flow with core service adapters.

Title: "NaturalLanguageSpaceToCodeEntityMapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_BASIC["Basic Optimization Workflow"]
        NL_PRO_VAR["Variable-based Testing Workflow"]
        NL_IMAGE["Image Generation Pipeline"]
    end
    
    subgraph "WorkspaceComponentLayer"
        BSW["BasicSystemWorkspace.vue<br/>BasicUserWorkspace.vue"]
        CUW["ContextUserWorkspace.vue"]
        T2IW["ImageText2ImageWorkspace.vue<br/>ImageMultiImageWorkspace.vue"]
    end
    
    subgraph "ComposableAndLogicLayer"
        UWS["useWorkspaceSplit.ts"]
        UTVB["useTestVariantBindings.ts"]
        UBWM["useWorkspaceModelSelection.ts"]
        UWTM["useWorkspaceTextModelSelection.ts"]
    end
    
    subgraph "CoreServiceLayer"
        MS["ModelManager<br/>getEnabledModels"]
        HM["HistoryManager<br/>chainId generation"]
    end
    
    NL_BASIC --> BSW
    NL_PRO_VAR --> CUW
    NL_IMAGE --> T2IW
    
    BSW --> UWS
    BSW --> UTVB
    BSW --> UBWM
    CUW --> UWS
    CUW --> UTVB
    CUW --> UBWM
    T2IW --> UWS
    T2IW --> UTVB
    T2IW --> UWTM
    
    UBWM --> MS
    UWTM --> MS
    UBWM --> HM
    UWTM --> HM
```

Sources: [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:8-13](), [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:14-22](), [packages/ui/src/composables/workspaces/useWorkspaceSplit.ts:1-88](), [packages/ui/src/composables/workspaces/useTestVariantBindings.ts:1-50](), [packages/ui/src/composables/workspaces/useWorkspaceModelSelection.ts:28-145](), [packages/ui/src/composables/workspaces/useWorkspaceTextModelSelection.ts:25-94]()

## Provide/Inject Pattern for Pro Actions

The workspace architecture utilizes the Vue provide/inject pattern to handle complex modal actions, centralizing management inside `PromptOptimizerApp.vue`.

- **`openToolManager`**: Allows Pro workspaces to open the tool configuration modal [packages/ui/src/components/app-layout/PromptOptimizerApp.vue:158-164]().
- **`openVariableManager`**: Triggers the global variable management interface [packages/ui/src/components/app-layout/PromptOptimizerApp.vue:53-53]().
- **`handleSaveFavorite`**: Standardized workflow for saving optimized prompts as favorites [packages/ui/src/components/app-layout/PromptOptimizerApp.vue:129-139]().

Sources: [packages/ui/src/components/app-layout/PromptOptimizerApp.vue:53-172]()

## Shared Workspace Features

### Split-Pane Layout
All workspaces implement a split-pane layout, typically dividing the screen into an "optimize" (input/output) region and a "test" region. This layout is managed by the `useWorkspaceSplit` composable, which handles resizing, persistence of the split percentage, and responsiveness for compact (mobile) views. The `OptimizeWorkspaceLayout` and `TestWorkspaceLayout` components provide the structural containers for these regions.

Sources: [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:23-27](), [packages/ui/src/components/common/OptimizeWorkspaceLayout.vue:1-30](), [packages/ui/src/components/common/TestWorkspaceLayout.vue:1-30]()

### WorkspaceUtilityMenu
A unified toolbar found in every workspace [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:16-21]().
- **Clear Content**: Resets prompts, versions, and test results via the `@clear` event handler [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:8-13]().
- **Source Binding**: Displays the origin of the current session using `resolveSourceAssetRef` [packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue:4-9]().

Sources: [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:14-22](), [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:8-13](), [packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue:4-9]()

### Version Management and History
Workspaces support version tracking (`v0`, `v1`, `v2`...) via composables such as `useWorkspaceModelSelection` [packages/ui/src/composables/workspaces/useWorkspaceModelSelection.ts:28-145]() and `useWorkspaceTextModelSelection` [packages/ui/src/composables/workspaces/useWorkspaceTextModelSelection.ts:25-94](). Logic handlers manage version switching and creating new record chains.

Sources: [packages/ui/src/composables/workspaces/useWorkspaceModelSelection.ts:28-145](), [packages/ui/src/composables/workspaces/useWorkspaceTextModelSelection.ts:25-94]()

### Test Variants
Workspaces include testing areas supporting multi-variant testing (A/B/C/D) side-by-side. The `isAnyVariantRunning` property disables optimization actions during active test runs to ensure data consistency [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:17-17](). The `useTestVariantBindings` composable provides reactive proxies for managing these variants.

Sources: [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:17-17](), [packages/ui/src/composables/workspaces/useTestVariantBindings.ts:1-50]()

### Variable Management and Extraction
- **Variable Extraction**: AI-powered extraction from prompt text is invoked via `handleExtractVariables` [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:104-106]().
- **Variable-Aware Inputs**: `VariableAwareInput` highlights variables and integrates with session stores [packages/ui/src/components/image-mode/ImageMultiImageWorkspace.vue:104-117]().

Sources: [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:104-106](), [packages/ui/src/components/image-mode/ImageMultiImageWorkspace.vue:104-117]()

### Prompt Garden Integration
Workspaces feature integration with **Prompt Garden** for inspiration and importing prompts.
- **Inspiration Popover**: `PromptGardenInspirationPopover` allows users to discover and apply prompts directly to the workspace [packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue:49-56]().
- **Global Import Logic**: Orchestrates fetching prompt content from external assets and writing it into the appropriate session store based on `subModeKey`.

Sources: [packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue:49-56]()

---

# Page: Basic Mode Workspaces

# Basic Mode Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/components/InputPanel.vue](packages/ui/src/components/InputPanel.vue)
- [packages/ui/src/components/app-layout/PromptOptimizerApp.vue](packages/ui/src/components/app-layout/PromptOptimizerApp.vue)
- [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue](packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue)
- [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue](packages/ui/src/components/basic-mode/BasicUserWorkspace.vue)
- [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue](packages/ui/src/components/context-mode/ContextSystemWorkspace.vue)
- [packages/ui/src/components/context-mode/ContextUserWorkspace.vue](packages/ui/src/components/context-mode/ContextUserWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageImage2ImageWorkspace.vue](packages/ui/src/components/image-mode/ImageImage2ImageWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageMultiImageWorkspace.vue](packages/ui/src/components/image-mode/ImageMultiImageWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue](packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue)
- [packages/ui/src/composables/prompt/useContextUserOptimization.ts](packages/ui/src/composables/prompt/useContextUserOptimization.ts)
- [packages/ui/src/composables/prompt/useContextUserTester.ts](packages/ui/src/composables/prompt/useContextUserTester.ts)
- [packages/ui/src/composables/prompt/useConversationOptimization.ts](packages/ui/src/composables/prompt/useConversationOptimization.ts)
- [packages/ui/src/composables/prompt/useConversationTester.ts](packages/ui/src/composables/prompt/useConversationTester.ts)
- [packages/ui/src/composables/prompt/usePromptOptimizer.ts](packages/ui/src/composables/prompt/usePromptOptimizer.ts)
- [packages/ui/src/composables/prompt/usePromptTester.ts](packages/ui/src/composables/prompt/usePromptTester.ts)
- [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts](packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts)
- [packages/ui/tests/integration/basic-workspace-logic.spec.ts](packages/ui/tests/integration/basic-workspace-logic.spec.ts)
- [packages/ui/tests/integration/context-user-optimization.spec.ts](packages/ui/tests/integration/context-user-optimization.spec.ts)
- [packages/ui/tests/integration/conversation-optimization.spec.ts](packages/ui/tests/integration/conversation-optimization.spec.ts)
- [packages/ui/tests/unit/components/TestWorkspaceControls.spec.ts](packages/ui/tests/unit/components/TestWorkspaceControls.spec.ts)

</details>



## Purpose and Scope

Basic Mode provides a simplified interface for prompt optimization focused on single-prompt workflows. This page documents the two primary workspace components (`BasicSystemWorkspace` and `BasicUserWorkspace`) that implement the Basic Mode user interface, their split-panel architecture, session state management via `useBasicWorkspaceLogic`, and basic testing capabilities [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:1-143](), [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue:1-140](), [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:1-78]().

A key feature in Basic Mode test variants is the single-image attachment capability, allowing users to test how text-based prompts (System or User) perform when processing multimodal inputs without switching to full Image Mode.

Sources: [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:1-6](), [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue:1-6](), [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:1-78]()

---

## Component Architecture & Implementation Mapping

The architecture bridges user intent in the Natural Language Space directly to Vue components, composables, and core services in the Code Entity Space.

**Diagram: Natural Language to Code Entity Space Mapping**

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NL1[""Optimize system prompt with template and model""]
        NL2[""Optimize user prompt with custom variable""]
        NL3[""Test single prompt with multimodal image attachment""]
    end

    subgraph "Code_Entity_Space"
        subgraph "Workspaces"
            BS["BasicSystemWorkspace.vue"]
            BU["BasicUserWorkspace.vue"]
        end
        subgraph "Composables"
            UBL["useBasicWorkspaceLogic.ts"]
        end
        subgraph "Core Services"
            PS["PromptService.optimizePromptStream"]
            HM["HistoryManager.createNewChain"]
        end
    end

    NL1 --> BS
    NL2 --> BU
    NL3 --> BS
    BS --> UBL
    BU --> UBL
    UBL --> PS
    UBL --> HM
```

Sources: [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:1-143](), [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue:1-140](), [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:1-209]()

---

## System vs. User Workspaces

While `BasicSystemWorkspace` and `BasicUserWorkspace` share the identical layout structure and underlying optimization orchestration via `useBasicWorkspaceLogic`, they target different optimization modes and template categories [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:68-82]().

| Aspect | BasicSystemWorkspace | BasicUserWorkspace |
|--------|---------------------|-------------------|
| **File Path** | `packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue` | `packages/ui/src/components/basic-mode/BasicUserWorkspace.vue` |
| **Optimization Mode** | `system` [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:71]() | `user` [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:71]() |
| **Template Category** | `optimize` [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:120-135]() | `userOptimize` [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue:120-135]() |
| **Data Attribute** | `data-mode="basic-system"` [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:5]() | `data-mode="basic-user"` [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue:5]() |

Sources: [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:1-143](), [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue:1-140](), [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:68-82]()

---

## Split-Panel Layout & Data Flow Architecture

The workspaces utilize a CSS Grid split-pane layout. Actions triggered from the input panels flow through `useBasicWorkspaceLogic` to invoke core streaming optimization services and persist state snapshots.

**Diagram: Data Flow and Execution Architecture**

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserAction[""Trigger prompt optimization or test execution with image attachment""]
    end

    subgraph "Code_Entity_Space"
        subgraph "UI Layer"
            Input["InputPanel.vue"]
        end
        subgraph "Logic Layer"
            Logic["useBasicWorkspaceLogic.ts"]
        end
        subgraph "Service Layer"
            PromptSvc["PromptService.optimizePromptStream"]
        end
        subgraph "Storage Layer"
            SessionStore["BasicSessionStore"]
        end
    end

    UserAction --> Input
    Input --> Logic
    Logic --> PromptSvc
    PromptSvc --> SessionStore
```

Sources: [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:163-209](), [packages/ui/src/components/InputPanel.vue:1-155]()

### Layout Implementation Details
- **Grid Template**: Columns are defined dynamically via `gridTemplateColumns: "${mainSplitLeftPct}% 12px 1fr"` [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:18](), [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue:18]().
- **State Synchronization**: Session persistence manages active split percentages, selected optimize/test models, template identifiers, and current chain states via `BasicSessionStore` [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:37-66]().

Sources: [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue:15-26](), [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue:15-26](), [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:37-66]()

---

## Session State and Persistence

Basic mode workspaces rely on Pinia session stores parameterized by `useBasicWorkspaceLogic`. 

### Key Persistence Features
- **Lightweight State References**: Stores maintain string keys (`selectedOptimizeModelKey`, `selectedTestModelKey`) and IDs (`selectedTemplateId`) rather than instantiated service objects [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:138-156]().
- **Version Tracking**: `chainId` and `versionId` link active editing sessions directly to persistent history chains handled by `HistoryManager` [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:41-42](), [packages/ui/tests/integration/basic-workspace-logic.spec.ts:90-96]().

Sources: [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:37-156](), [packages/ui/tests/integration/basic-workspace-logic.spec.ts:35-77]()

---

## Basic Testing & Single-Image Attachment

Testing capabilities within Basic Mode are powered by test panels and orchestrated through `useBasicWorkspaceLogic`:
- **Multi-Variant Testing**: Side-by-side comparison of multiple prompt variants or test models.
- **Single-Image Attachment**: Allows attaching one image per test payload to evaluate multimodal prompts without switching modes.

Sources: [packages/ui/src/composables/workspaces/useBasicWorkspaceLogic.ts:1-209]()

---

# Page: Pro/Context Mode Workspaces

# Pro/Context Mode Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/components/TestAreaPanel.vue](packages/ui/src/components/TestAreaPanel.vue)
- [packages/ui/src/components/TestControlBar.vue](packages/ui/src/components/TestControlBar.vue)
- [packages/ui/src/components/context-mode/ContextEditor.vue](packages/ui/src/components/context-mode/ContextEditor.vue)
- [packages/ui/src/components/context-mode/ContextUserTestPanel.vue](packages/ui/src/components/context-mode/ContextUserTestPanel.vue)
- [packages/ui/src/components/context-mode/ConversationManager.vue](packages/ui/src/components/context-mode/ConversationManager.vue)
- [packages/ui/src/components/context-mode/ConversationTestPanel.vue](packages/ui/src/components/context-mode/ConversationTestPanel.vue)
- [packages/ui/src/components/tool/ToolManagerModal.vue](packages/ui/src/components/tool/ToolManagerModal.vue)
- [packages/ui/src/composables/variable/index.ts](packages/ui/src/composables/variable/index.ts)
- [packages/ui/src/composables/variable/useTestVariableManager.ts](packages/ui/src/composables/variable/useTestVariableManager.ts)
- [packages/ui/src/composables/variable/useVariableAwareInputBridge.ts](packages/ui/src/composables/variable/useVariableAwareInputBridge.ts)
- [packages/ui/src/types/components.ts](packages/ui/src/types/components.ts)
- [packages/ui/tests/unit/composables/useTestVariableManager.renameVariable.spec.ts](packages/ui/tests/unit/composables/useTestVariableManager.renameVariable.spec.ts)

</details>



This page details the implementation and architecture of the two advanced Pro/Context Mode workspaces in the prompt optimization system: `ContextSystemWorkspace` and `ContextUserWorkspace`. These workspaces provide multi-turn conversation context management via `ConversationManager` and variable-based testing via `ContextUserTestPanel`.

---

## 1. Workspace Architecture Overview

Both `ContextSystemWorkspace` and `ContextUserWorkspace` utilize a split-pane layout with dedicated Pinia session stores (`useProMultiMessageSession` and `useProVariableSession`) to maintain application state across re-renders and workspace switches.

### Common Layout Pattern

The layout divides the interface into a primary left optimization pane and a right testing/evaluation pane.

**Diagram: Workspace UI Structure (Code Entity Mapping)**
```mermaid
graph TB
    subgraph "ProContextModeWorkspaceUI ["packages/ui/src/components/context-mode/"]"
        subgraph "LeftPane ["mainSplitLeftPct"]"
            CONV_MGR["ConversationManager.vue"]
            USER_INPUT["InputPanelUI.vue"]
        end
        
        subgraph "RightPane ["1fr"]"
            TEMP_VARS["TemporaryVariablesPanel.vue"]
            TEST_CTRL["TestControlBar.vue"]
            TEST_PANEL["ContextUserTestPanel.vue"]
        end
        
        CONV_MGR --> TEMP_VARS
        USER_INPUT --> TEST_CTRL
        TEST_CTRL --> TEST_PANEL
    end
```

Sources:
- [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:14-14]()
- [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue:2-2]()
- [packages/ui/src/components/TestControlBar.vue:2-53]()

### Session Store Architecture

Each workspace binds to a specific sub-mode configuration:

| Workspace | Session Store | Sub-Mode Key | Stored State |
| :--- | :--- | :--- | :--- |
| **ContextSystemWorkspace** | `useProMultiMessageSession` | `pro-multi` | `conversationMessages`, `selectedMessageId`, tools, models, test variants [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue:2-2]() |
| **ContextUserWorkspace** | `useProVariableSession` | `pro-variable` | `prompt`, `optimizedPrompt`, `reasoning`, versions, test variants [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:14-14]() |

Sources:
- [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:14-14]()
- [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue:2-2]()

---

## 2. ContextSystemWorkspace (Pro-Multi Mode)

`ContextSystemWorkspace` handles multi-turn conversation contexts using `ConversationManager` (`[packages/ui/src/components/context-mode/ConversationManager.vue:2-100]()`) to manage sequences of system, user, assistant, and tool messages.

### Component Structure and Data Flow

**Diagram: System Mode Data Flow (Code Entity Mapping)**
```mermaid
graph TB
    subgraph "ContextSystemModule ["packages/ui/src/components/context-mode/"]"
        SESSION["useProMultiMessageSession"]
        CONV_MGR["ConversationManager.vue"]
        CONV_TEST["ConversationTestPanel.vue"]
        TOOL_MODAL["ToolManagerModal.vue"]
    end
    
    SESSION -- "messages" --> CONV_MGR
    CONV_MGR -- "open-tool-manager" --> TOOL_MODAL
    CONV_MGR -- "messageSelect" --> CONV_TEST
```

Sources:
- [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue:31-60]()
- [packages/ui/src/components/context-mode/ConversationManager.vue:1-141]()
- [packages/ui/src/components/tool/ToolManagerModal.vue:1-125]()

### ConversationManager Integration and Tool Calls

- **Role Management**: Supports role assignment (`system`, `user`, `assistant`, `tool`) via `ConversationManager.vue` (`[packages/ui/src/components/context-mode/ConversationManager.vue:118-132]()`).
- **Tool Definitions**: Allows users to manage function call definitions via `ToolManagerModal` (`[packages/ui/src/components/tool/ToolManagerModal.vue:1-175]()`). Tool execution results and calls are rendered through `ToolCallDisplay` (`[packages/ui/src/components/context-mode/ConversationTestPanel.vue:71-78]()`).

Sources:
- [packages/ui/src/components/context-mode/ConversationManager.vue:118-132]()
- [packages/ui/src/components/context-mode/ConversationTestPanel.vue:71-120]()
- [packages/ui/src/components/tool/ToolManagerModal.vue:1-175]()

---

## 3. ContextUserWorkspace (Pro-Variable Mode)

`ContextUserWorkspace` optimizes a single user prompt while supporting variable-based testing via `ContextUserTestPanel` (`[packages/ui/src/components/context-mode/ContextUserTestPanel.vue:1-91]()`).

### Variable Management and Extraction

Variables are managed via `useTestVariableManager` (`[packages/ui/src/composables/variable/useTestVariableManager.ts:37-203]()`), which enforces a three-tier precedence model:

1. **Global Variables**: Persisted across sessions (`options.globalVariables`).
2. **Temporary Variables**: Scoped to the current test run (`testVariables`).
3. **Predefined Variables**: Built-in context parameters (`options.predefinedVariables`).

The `useVariableAwareInputBridge` (`[packages/ui/src/composables/variable/useVariableAwareInputBridge.ts:62-161]()`) synchronizes variable maps with input components, computes runtime placeholders, and manages persistence callbacks (`saveGlobalVariable`, `saveTemporaryVariable`).

Sources:
- [packages/ui/src/composables/variable/useTestVariableManager.ts:37-203]()
- [packages/ui/src/composables/variable/useVariableAwareInputBridge.ts:62-161]()
- [packages/ui/src/components/context-mode/ContextUserTestPanel.vue:1-90]()

---

## 4. Shared Components and Logic

### Prompt Display Adapter Pattern

Workspaces map optimization states to `PromptPanelUI` using adapter hooks:
- `displayedOriginalPrompt`: Binds to the source string or active message content.
- `displayedOptimizedPrompt`: Binds to the optimization result.
- `displayedIsOptimizing`: Tracks asynchronous processing states.

Sources:
- [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue:108-130]()

### ContextEditor Modal

`ContextEditor` (`[packages/ui/src/components/context-mode/ContextEditor.vue:1-155]()`) provides a full-screen editing container for managing conversation states, variables, and tool schemas concurrently, referencing standard interfaces defined in `[packages/ui/src/types/components.ts:148-203]()`.

Sources:
- [packages/ui/src/components/context-mode/ContextEditor.vue:1-155]()
- [packages/ui/src/types/components.ts:148-203]()

---

## 5. Testing Implementation and Tool Calls

Test execution relies on distinct composables depending on the mode:
- Single-user variable testing coordinated through `ContextUserTestPanel.vue` (`[packages/ui/src/components/context-mode/ContextUserTestPanel.vue:13-36]()`).
- Multi-turn conversation and tool calls rendered via `ConversationTestPanel.vue` (`[packages/ui/src/components/context-mode/ConversationTestPanel.vue:71-120]()`) and controlled via `TestControlBar.vue` (`[packages/ui/src/components/TestControlBar.vue:2-53]()`).

Sources:
- [packages/ui/src/components/context-mode/ContextUserTestPanel.vue:1-90]()
- [packages/ui/src/components/context-mode/ConversationTestPanel.vue:71-120]()
- [packages/ui/src/components/TestControlBar.vue:2-53]()

---

## 6. Key Functional Differences

| Feature | ContextSystemWorkspace | ContextUserWorkspace |
| :--- | :--- | :--- |
| **Input Type** | Multi-turn `ConversationMessage[]` | Single `string` prompt [packages/ui/src/types/components.ts:81-83]() |
| **Tool Support** | Full tool call definition and display | Not supported [packages/ui/src/components/context-mode/ConversationTestPanel.vue:71-78]() |
| **Variable Extraction** | Within individual messages | Global prompt level [packages/ui/src/composables/variable/useTestVariableManager.ts:37-87]() |
| **Workspace Mode** | `pro-multi` | `pro-variable` [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:14-14]() |

Sources:
- [packages/ui/src/types/components.ts:81-83]()
- [packages/ui/src/components/context-mode/ConversationTestPanel.vue:71-78]()
- [packages/ui/src/composables/variable/useTestVariableManager.ts:37-87]()
- [packages/ui/src/components/context-mode/ContextUserWorkspace.vue:14-14]()

---

# Page: Image Mode Workspaces

# Image Mode Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/workspace/image-reference-prompt-optimization/README.md](docs/workspace/image-reference-prompt-optimization/README.md)
- [docs/workspace/image-reference-prompt-optimization/fusion-style-migration-design.md](docs/workspace/image-reference-prompt-optimization/fusion-style-migration-design.md)
- [packages/core/src/services/template/default-templates/image-prompt-migration/migration.ts](packages/core/src/services/template/default-templates/image-prompt-migration/migration.ts)
- [packages/core/src/services/template/default-templates/image-prompt-migration/migration_en.ts](packages/core/src/services/template/default-templates/image-prompt-migration/migration_en.ts)
- [packages/core/tests/unit/template/image-reference-prompt-contracts.test.ts](packages/core/tests/unit/template/image-reference-prompt-contracts.test.ts)
- [packages/ui/src/components/TestInputSection.vue](packages/ui/src/components/TestInputSection.vue)
- [packages/ui/src/components/image-mode/ImageModeSelector.vue](packages/ui/src/components/image-mode/ImageModeSelector.vue)
- [packages/ui/src/components/image-mode/ImageTokenUsage.vue](packages/ui/src/components/image-mode/ImageTokenUsage.vue)
- [packages/ui/src/components/variable/TemporaryVariablesPanel.vue](packages/ui/src/components/variable/TemporaryVariablesPanel.vue)
- [packages/ui/src/composables/image/useImageGeneration.ts](packages/ui/src/composables/image/useImageGeneration.ts)
- [packages/ui/src/i18n/locales/en-US/image.ts](packages/ui/src/i18n/locales/en-US/image.ts)
- [packages/ui/src/i18n/locales/zh-CN/image.ts](packages/ui/src/i18n/locales/zh-CN/image.ts)
- [packages/ui/src/i18n/locales/zh-TW/image.ts](packages/ui/src/i18n/locales/zh-TW/image.ts)
- [packages/ui/src/services/ImageStyleExtractor.ts](packages/ui/src/services/ImageStyleExtractor.ts)
- [packages/ui/tests/integration/image-generation.spec.ts](packages/ui/tests/integration/image-generation.spec.ts)
- [packages/ui/tests/unit/components/ImageTokenUsage.spec.ts](packages/ui/tests/unit/components/ImageTokenUsage.spec.ts)
- [packages/ui/tests/unit/components/TemporaryVariablesPanel.spec.ts](packages/ui/tests/unit/components/TemporaryVariablesPanel.spec.ts)
- [packages/ui/tests/unit/composables/useImageGeneration.spec.ts](packages/ui/tests/unit/composables/useImageGeneration.spec.ts)
- [packages/ui/tests/unit/image/image-image2image-reference-guards.spec.ts](packages/ui/tests/unit/image/image-image2image-reference-guards.spec.ts)
- [packages/ui/tests/unit/services/ImageStyleExtractor.reference-migration.spec.ts](packages/ui/tests/unit/services/ImageStyleExtractor.reference-migration.spec.ts)
- [packages/ui/tests/unit/stores/session/image-session-persistence.spec.ts](packages/ui/tests/unit/stores/session/image-session-persistence.spec.ts)

</details>



**Purpose**: This document details the Image Mode workspaces within the Prompt Optimizer application, covering generation workflows for Text2Image, Image2Image, and Multi-Image, upload handling, variable integration, input validation guards, input normalizers, reference style extraction, token usage rendering, and provider-specific adapter behaviors.

**Scope**: Explores UI components (`ImageText2ImageWorkspace`, `ImageImage2ImageWorkspace`, `ImageMultiImageWorkspace`, `ImageModeSelector`, `ImageTokenUsage`), core service coordination (`ImageService`), session stores (`useImageText2ImageSession`, `useImageImage2ImageSession`), style extraction (`ImageStyleExtractor.ts`), generation composables (`useImageGeneration.ts`), and concrete provider adapters (`OpenAIImageAdapter`, `SeedreamImageAdapter`, `GeminiImageAdapter`, `DashScopeImageAdapter`, `OpenRouterImageAdapter`).

Sources: [packages/core/src/services/image/service.ts:1-48](), [packages/core/src/services/image/types.ts:90-121](), [packages/ui/src/stores/session/useImageText2ImageSession.ts:1-33](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:1-33](), [packages/ui/src/composables/image/useImageGeneration.ts:1-73](), [packages/ui/src/services/ImageStyleExtractor.ts:1-43]()

---

## 1. Overview and Architecture

Image Mode workspaces provide a split-pane user interface where text prompt optimization and variable substitution occur on one side, and image parameter configuration, execution controls, and multi-variant testing grids occur on the other. 

The architecture bridges user-facing workspace components (`ImageModeSelector.vue`, `ImageTokenUsage.vue`) with the core service layer (`ImageService` and `ImageModelManager`) and provider adapters via a registry pattern, managing state through dedicated Pinia stores (`useImageText2ImageSession`, `useImageImage2ImageSession`) and offloading large binary image assets to the `ImageStorageService`.

Title: "Image Mode Component and Code Entity Architecture"
```mermaid
graph TB
    subgraph "UI Layer Workspaces & Stores"
        T2I["ImageText2ImageWorkspace"]
        I2I["ImageImage2ImageWorkspace"]
        M2I["ImageMultiImageWorkspace"]
        ModeSel["ImageModeSelector (ImageModeSelector.vue:34)"]
        TokenUsage["ImageTokenUsage (ImageTokenUsage.vue:42)"]
        StoreT2I["useImageText2ImageSession (useImageText2ImageSession.ts:147)"]
        StoreI2I["useImageImage2ImageSession (useImageImage2ImageSession.ts:154)"]
        StoreM2I["useImageMultiImageSession (session-manager.spec.ts:9)"]
    end
    
    subgraph "Core Service Layer"
        ImageSvc["ImageService (service.ts:28)"]
        ImgModelMgr["IImageModelManager (types.ts:90)"]
        Normalizer["normalizeImageInputForLlm (input-normalizer.ts:20)"]
        Registry["ImageAdapterRegistry (registry.ts:1)"]
        ImageStorageSvc["IImageStorageService (storage.ts:6)"]
    end

    subgraph "Provider Adapters"
        OpenAI["OpenAIImageAdapter (openai.ts:26)"]
        Seedream["SeedreamImageAdapter (seedream.ts:13)"]
        Gemini["GeminiImageAdapter (gemini.ts:1)"]
        Dashscope["DashScopeImageAdapter (dashscope.ts:55)"]
        OpenRouter["OpenRouterImageAdapter (openrouter.ts:76)"]
    end

    T2I --> ModeSel
    T2I --> TokenUsage
    I2I --> StoreI2I
    M2I --> StoreM2I
    T2I --> StoreT2I
    StoreT2I --> ImageSvc
    StoreI2I --> ImageSvc
    StoreM2I --> ImageSvc
    
    ImageSvc --> ImgModelMgr
    ImageSvc --> Normalizer
    ImageSvc --> Registry
    ImageSvc --> ImageStorageSvc
    
    Registry --> OpenAI
    Registry --> Seedream
    Registry --> Gemini
    Registry --> Dashscope
    Registry --> OpenRouter
```

Sources: [packages/core/src/services/image/service.ts:28-47](), [packages/core/src/services/image/input-normalizer.ts:1-28](), [packages/core/src/services/image/adapters/registry.ts:1-15](), [packages/core/src/services/image/adapters/openai.ts:26-32](), [packages/ui/src/stores/session/useImageText2ImageSession.ts:147-155](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:154-162](), [packages/ui/src/components/image-mode/ImageModeSelector.vue:34-40](), [packages/ui/src/components/image-mode/ImageTokenUsage.vue:42-85]()

---

## 2. Workspace Components, Session Stores and Upload Handling

Image workspaces enforce strict typing and separation of concerns across sub-modes via `ImageModeSelector` [packages/ui/src/components/image-mode/ImageModeSelector.vue:34-75]():
- **ImageText2ImageWorkspace**: Restricts requests to text-to-image payloads via `Text2ImageRequest` types where `inputImage` is explicitly disallowed (`never`) [packages/core/src/services/image/types.ts:100-105]().
- **ImageImage2ImageWorkspace**: Enforces single-image input via `Image2ImageRequest` where `inputImage` is required [packages/core/src/services/image/types.ts:107-111]().
- **ImageMultiImageWorkspace**: Enforces multi-image arrays via `MultiImageGenerationRequest` requiring at least two input images [packages/core/src/services/image/types.ts:113-118]().

### Upload Handling & Constraints
- **Base64 Validation**: Uploaded attachments are converted to Base64 strings. The system rejects URL-based references (`url` strings) in input images to avoid remote fetching vectors, throwing `IMAGE_ERROR_CODES.INPUT_IMAGE_URL_NOT_SUPPORTED` [packages/core/src/services/image/service.ts:123-127](). The `normalizeImageSourceToPayload` utility handles conversion of data URLs and remote URLs into `ImagePayload` objects, which contain the base64 data and MIME type [packages/ui/src/utils/image-asset-storage.ts:131-145]().
- **MIME Type Enforcement**: Supported image MIME types are restricted to standard formats (`image/png`, `image/jpeg`), with missing types defaulting to `image/png` [packages/core/src/services/image/adapters/openai.ts:149-152](). The `inferMimeTypeFromBytes` function attempts to determine the MIME type from image bytes if not explicitly provided [packages/ui/src/utils/image-asset-storage.ts:28-79]().
- **Session State Isolation**: Each sub-mode manages temporary variables and layout configurations (such as multi-column testing grids up to 4 columns) independently within Pinia stores (`useImageText2ImageSession`, `useImageImage2ImageSession`) [packages/ui/src/stores/session/useImageText2ImageSession.ts:72-102](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:73-106](). `TemporaryVariablesPanel` manages local variable inputs and quick variable additions [packages/ui/src/components/variable/TemporaryVariablesPanel.vue:8-165]().
- **Image Persistence**: `persistImagePayloadAsAssetId` saves image payloads to the `IImageStorageService` (e.g., IndexedDB) and returns a stable asset ID. This prevents bloating session snapshots with raw base64 data [packages/ui/src/utils/image-asset-storage.ts:208-233](). The `normalizeRuntimeImageResult` function in `useImageGeneration` ensures that generated images are persisted and their base64 data is stored, while the session only holds references [packages/ui/src/composables/image/useImageGeneration.ts:19-71]().

Sources: [packages/core/src/services/image/service.ts:116-170](), [packages/core/src/services/image/types.ts:100-118](), [packages/ui/src/stores/session/useImageText2ImageSession.ts:72-102](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:73-106](), [packages/ui/src/utils/image-asset-storage.ts:131-145](), [packages/ui/src/utils/image-asset-storage.ts:28-79](), [packages/ui/src/utils/image-asset-storage.ts:208-233](), [packages/ui/src/composables/image/useImageGeneration.ts:19-71](), [packages/ui/src/components/variable/TemporaryVariablesPanel.vue:8-165]()

---

## 3. Core Service Layer, Validation Pipeline and Input Normalizer

`ImageService` coordinates request validation, parameter overrides, and adapter execution [packages/core/src/services/image/service.ts:34-80](). 

Title: "Validation and Normalization Workflow"
```mermaid
graph TD
    Req["ImageRequest (service.ts:49)"] --> CheckArr{"inputImages.length > 1?"}
    CheckArr -->|Yes| ValMulti["ImageService.validateMultiImageRequest (service.ts:152)"]
    CheckArr -->|No| CheckSingle{"inputImage present?"}
    CheckSingle -->|Yes| ValI2I["ImageService.validateImage2ImageRequest (service.ts:116)"]
    CheckSingle -->|No| ValT2I["ImageService.validateText2ImageRequest (service.ts:82)"]

    ValMulti --> Norm["normalizeImageInputsForLlm (input-normalizer.ts:27)"]
    ValI2I --> NormSingle["normalizeImageInputForLlm (input-normalizer.ts:26)"]
    ValT2I --> Exec["IImageProviderAdapter.generate (types.ts:178)"]
    Norm --> Exec
    NormSingle --> Exec
```

Sources: [packages/core/src/services/image/service.ts:49-171](), [packages/core/src/services/image/input-normalizer.ts:20-28](), [packages/core/src/services/image/types.ts:176-180]()

### Key Validation Rules and Guards
- **Text-to-Image Guard**: `validateText2ImageRequest` checks for unexpected `inputImage` or `inputImages` parameters, throwing `IMAGE_ERROR_CODES.TEXT2IMAGE_INPUT_IMAGE_NOT_ALLOWED` if present [packages/core/src/services/image/service.ts:82-91]().
- **Multi-Image Guard**: `validateMultiImageRequest` verifies that `inputImages` contains at least two items, throwing `IMAGE_ERROR_CODES.MULTI_IMAGE_AT_LEAST_TWO_REQUIRED` if fewer are supplied [packages/core/src/services/image/service.ts:152-157]().
- **Input Normalizer**: `normalizeImageInputForLlm` processes base64 strings and MIME types, estimating byte sizes and ensuring compliance with LLM payload structures [packages/core/src/services/image/input-normalizer.ts:20-28]().
- **Composables Integration**: `useImageGeneration` wraps service calls (`generateText2Image`, `generateImage2Image`, `generateMultiImage`) and handles asynchronous image runtime result normalization [packages/ui/src/composables/image/useImageGeneration.ts:19-71](). It also provides validation functions like `validateText2ImageRequest`, `validateImage2ImageRequest`, and `validateMultiImageRequest` for UI-level checks [packages/ui/src/composables/image/useImageGeneration.ts:149-162]().

Sources: [packages/core/src/services/image/service.ts:82-171](), [packages/core/src/services/image/input-normalizer.ts:20-28](), [packages/ui/src/composables/image/useImageGeneration.ts:19-147](), [packages/ui/src/composables/image/useImageGeneration.ts:149-162]()

---

## 4. Style Extraction and Reference Prompt Processing

Image workspaces provide advanced reference image analysis and style migration via `ImageStyleExtractor.ts` [packages/ui/src/services/ImageStyleExtractor.ts:1-43]().

Title: "Reference Prompt Extraction & Migration Flow"
```mermaid
graph TD
    Start["User provides reference image"] --> CheckMode{"Mode: migrate or replicate?"}
    CheckMode -->|migrate| TplMigrate["Load image-prompt-migration template (migration.ts)"]
    CheckMode -->|replicate| TplComp["Load image-prompt-from-reference-image template (image-prompt-composition.ts)"]
    TplMigrate --> Proc["TemplateProcessor.processTemplate (processor.ts:1)"]
    TplComp --> Proc
    Proc --> Understand["imageUnderstandingService.understand (ImageStyleExtractor.ts:73)"]
    Understand --> Norm["normalizeReferencePromptPreview (ImageStyleExtractor.ts:128)"]
    Norm --> Preview["Return ReferencePromptPreview (ImageStyleExtractor.ts:15)"]
```

Sources: [packages/ui/src/services/ImageStyleExtractor.ts:42-156](), [packages/core/tests/unit/template/image-reference-prompt-contracts.test.ts:1-40]()

### Key Extraction Functions
- `resolveReferencePromptPreview`: Orchestrates prompt building and multimodal understanding against an image model configuration to generate structured JSON prompt previews [packages/ui/src/services/ImageStyleExtractor.ts:42-95]().
- **Template Contracts**: Utilizes built-in templates (`image-prompt-from-reference-image` and `image-prompt-migration`) enforcing strict adherence to double-brace variable placeholders (`{{variableName}}`) and structured JSON outputs [packages/core/tests/unit/template/image-reference-prompt-contracts.test.ts:14-81](). The `imagePromptCompositionTemplate` is used for replication-first generation, focusing on translating the reference image accurately [packages/core/tests/unit/template/image-reference-prompt-contracts.test.ts:13-28](). The `imagePromptMigrationTemplate` is used for style migration when an original prompt exists, aiming to integrate the prompt's content into the reference image's style [packages/core/tests/unit/template/image-reference-prompt-contracts.test.ts:41-67]().
- **Variable Normalization**: `normalizeReferencePromptPreview` parses the model's JSON response, normalizes variable names, and constrains the number of variables to `MAX_REFERENCE_DIALOG_VARIABLES` to prevent UI overload [packages/ui/src/services/ImageStyleExtractor.ts:128-156](). It also ensures that variable names are valid using `isValidVariableName` [packages/ui/src/services/ImageStyleExtractor.ts:162-164]().

Sources: [packages/ui/src/services/ImageStyleExtractor.ts:42-156](), [packages/core/tests/unit/template/image-reference-prompt-contracts.test.ts:14-81](), [packages/ui/src/services/ImageStyleExtractor.ts:162-164]()

---

## 5. Token Usage and Generation Details Rendering

The `ImageTokenUsage` component (`ImageTokenUsage.vue`) provides real-time visibility into token metrics, pricing tiers, aspect ratios, and inference durations [packages/ui/src/components/image-mode/ImageTokenUsage.vue:42]().

Title: "Token Usage and Metadata Rendering Pipeline"
```mermaid
graph TD
    Props["ImageTokenUsage props (ImageTokenUsage.vue:75)"] --> NormUsage["normalizeUsage (ImageTokenUsage.vue:163)"]
    Props --> Dimensions["toDimensions & toNormalizedInputImageInfo (ImageTokenUsage.vue:129)"]
    NormUsage --> Overview["Render Token Overview (ImageTokenUsage.vue:4)"]
    Dimensions --> Details["Render Details Section & Pricing Tier (ImageTokenUsage.vue:10)"]
```

Sources: [packages/ui/src/components/image-mode/ImageTokenUsage.vue:42-176]()

- **Token Normalization**: Automatically scans and normalizes token consumption metrics across different provider payloads (such as `promptTokenCount`, `promptTokens`, `inputTokenCount`) [packages/ui/src/components/image-mode/ImageTokenUsage.vue:163-180]().
- **Pricing Tier Calculation**: Derives scaling multipliers based on maximum dimension thresholds (`sizeMultiplier` function) [packages/ui/src/components/image-mode/ImageTokenUsage.vue:101-105]().

Sources: [packages/ui/src/components/image-mode/ImageTokenUsage.vue:42-180]()

---

## 6. Provider Adapters and Advanced Features

Image providers implement `IImageProviderAdapter` via abstract base adapters.

### OpenAI Adapter & Parameter Quirks
- **Multi-Image Edit Support**: `OpenAIImageAdapter` serializes multiple input images into chat completion parts or edit payloads [packages/core/src/services/image/adapters/openai.ts:60-64]().
- **Response Format Handling**: Dynamically manages or omits `response_format` and batch parameters to prevent conflicts with specific model parameter definitions [packages/core/src/services/image/adapters/openai.ts:27-28]().

### Additional Provider Adapters
- **SeedreamImageAdapter**: Supports Doubao Seedream models (`doubao-seedream-4-0-250828`, `doubao-seedream-5-0-lite-260128`) with size constraints and watermark flags [packages/core/src/services/image/adapters/seedream.ts:13-79]().
- **GeminiImageAdapter**: Uses `@google/genai` to support multimodal generation and editing across models like `gemini-3.1-flash-image` [packages/core/src/services/image/adapters/gemini.ts:1-52]().
- **DashScopeImageAdapter**: Connects to Alibaba Cloud DashScope for Qwen image models (`qwen-image-3.0-pro`, `qwen-image-edit`) [packages/core/src/services/image/adapters/dashscope.ts:55-108]().
- **OpenRouterImageAdapter**: Queries OpenRouter API endpoints to dynamically discover models supporting `output_modalities: ['image']` [packages/core/src/services/image/adapters/openrouter.ts:76-120]().

Sources: [packages/core/src/services/image/adapters/openai.ts:26-96](), [packages/core/src/services/image/adapters/seedream.ts:13-79](), [packages/core/src/services/image/adapters/gemini.ts:36-52](), [packages/core/src/services/image/adapters/dashscope.ts:55-108](), [packages/core/src/services/image/adapters/openrouter.ts:76-120]()

---

## 7. Session Management, Persistence, and Storage

Image workspaces integrate with Pinia session stores (`useImageText2ImageSession`, `useImageImage2ImageSession`) and `ImageStorageService` to handle binary attachments efficiently [packages/ui/src/stores/session/useImageText2ImageSession.ts:1-33](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:1-38]().

- **Storage Separation**: Large base64 payloads are offloaded to IndexedDB or Electron file stores through `ImageStorageService`, while sessions retain lightweight `ImageRef` references to avoid bloating state snapshots [packages/ui/tests/unit/stores/session/image-session-persistence.spec.ts:93-144](). The `ImageStorageService` uses a structured schema for efficient metadata querying and lazy loading of image data [packages/core/src/services/image/storage.ts:17-20]().
- **Variable Integration**: Temporary variables and prompt templates bind directly to the active session store, ensuring complete isolation across Text2Image and Image2Image modes while maintaining persistence across browser refreshes [packages/ui/src/stores/session/useImageText2ImageSession.ts:72-84](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:80-86](). The `TemporaryVariablesPanel` component provides the UI for managing these variables [packages/ui/src/components/variable/TemporaryVariablesPanel.vue:8-165]().
- **Session Snapshot Integrity**: The `SessionManager` includes logic to repair session snapshots if referenced image assets are missing or if the snapshot itself is too large, preventing data loss and ensuring application stability [packages/ui/tests/unit/stores/session/image-session-persistence.spec.ts:49-91]().
- **Favorite Asset Maintenance**: Garbage collection utilities ensure that image assets associated with favorite prompts are properly removed when no longer referenced, preventing orphaned data in the image storage [packages/ui/src/utils/favorite-asset-maintenance.ts:39-69]().

Sources: [packages/ui/src/stores/session/useImageText2ImageSession.ts:1-33](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:1-38](), [packages/core/src/services/image/storage.ts:17-20](), [packages/ui/src/components/variable/TemporaryVariablesPanel.vue:8-165](), [packages/ui/tests/unit/stores/session/image-session-persistence.spec.ts:49-144](), [packages/ui/src/utils/favorite-asset-maintenance.ts:39-69]()

---

# Page: Model Management UI

# Model Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/superpowers/plans/2026-05-13-custom-param-json-toggle.md](docs/superpowers/plans/2026-05-13-custom-param-json-toggle.md)
- [docs/superpowers/specs/2026-05-13-custom-param-format-toggle-design.md](docs/superpowers/specs/2026-05-13-custom-param-format-toggle-design.md)
- [packages/core/src/services/model/parameter-utils.ts](packages/core/src/services/model/parameter-utils.ts)
- [packages/core/tests/unit/parameter-utils.test.ts](packages/core/tests/unit/parameter-utils.test.ts)
- [packages/ui/src/components/FunctionModelManager.vue](packages/ui/src/components/FunctionModelManager.vue)
- [packages/ui/src/components/ImageModelEditModal.vue](packages/ui/src/components/ImageModelEditModal.vue)
- [packages/ui/src/components/ImageModelManager.vue](packages/ui/src/components/ImageModelManager.vue)
- [packages/ui/src/components/ModelAdvancedSection.vue](packages/ui/src/components/ModelAdvancedSection.vue)
- [packages/ui/src/components/ModelParameterEditor.vue](packages/ui/src/components/ModelParameterEditor.vue)
- [packages/ui/src/components/ProviderPillSelect.vue](packages/ui/src/components/ProviderPillSelect.vue)
- [packages/ui/src/components/TextModelEditModal.vue](packages/ui/src/components/TextModelEditModal.vue)
- [packages/ui/src/components/TextModelList.vue](packages/ui/src/components/TextModelList.vue)
- [packages/ui/src/components/TextModelManager.vue](packages/ui/src/components/TextModelManager.vue)
- [packages/ui/src/components/common/AdaptiveModal.vue](packages/ui/src/components/common/AdaptiveModal.vue)
- [packages/ui/src/components/common/MobileModelRow.vue](packages/ui/src/components/common/MobileModelRow.vue)
- [packages/ui/src/composables/model/useFunctionModelManager.ts](packages/ui/src/composables/model/useFunctionModelManager.ts)
- [packages/ui/src/composables/model/useImageModelManager.ts](packages/ui/src/composables/model/useImageModelManager.ts)
- [packages/ui/src/composables/model/useTextModelManager.ts](packages/ui/src/composables/model/useTextModelManager.ts)
- [packages/ui/src/composables/prompt/useEvaluation.ts](packages/ui/src/composables/prompt/useEvaluation.ts)
- [packages/ui/src/composables/prompt/useEvaluationHandler.ts](packages/ui/src/composables/prompt/useEvaluationHandler.ts)
- [packages/ui/src/i18n/locales/en-US/models.ts](packages/ui/src/i18n/locales/en-US/models.ts)
- [packages/ui/src/i18n/locales/zh-CN/models.ts](packages/ui/src/i18n/locales/zh-CN/models.ts)
- [packages/ui/src/i18n/locales/zh-TW/models.ts](packages/ui/src/i18n/locales/zh-TW/models.ts)
- [packages/ui/tests/unit/components/FunctionModelManager.spec.ts](packages/ui/tests/unit/components/FunctionModelManager.spec.ts)
- [packages/ui/tests/unit/components/ImageModelManager.spec.ts](packages/ui/tests/unit/components/ImageModelManager.spec.ts)
- [packages/ui/tests/unit/components/ModelManager.spec.ts](packages/ui/tests/unit/components/ModelManager.spec.ts)
- [packages/ui/tests/unit/components/TextModelManager.spec.ts](packages/ui/tests/unit/components/TextModelManager.spec.ts)
- [packages/ui/tests/unit/composables/useEvaluation.spec.ts](packages/ui/tests/unit/composables/useEvaluation.spec.ts)
- [packages/ui/tests/unit/composables/useFunctionModelManager.spec.ts](packages/ui/tests/unit/composables/useFunctionModelManager.spec.ts)
- [packages/ui/tests/unit/composables/useTextModelManager.refresh.spec.ts](packages/ui/tests/unit/composables/useTextModelManager.refresh.spec.ts)

</details>



## Purpose and Scope

This document details the user interface components for managing model configurations across text, image, and function models within `@prompt-optimizer/ui`. The Model Management UI provides interfaces for adding, editing, testing, enabling/disabling, and deleting model configurations. Each model type has dedicated management components that bridge the user interface layer with core model management services like `ModelManager`, `ImageModelManager`, and `useTextModelManager` [packages/ui/src/components/TextModelEditModal.vue:58-67](), [packages/ui/src/composables/model/useTextModelManager.ts:106-115]().

Key features include the **Provider Pill Selector** (`ProviderProviderPillSelect.vue`), **Custom Request Headers** for enterprise proxy support [packages/ui/src/components/TextModelEditModal.vue:115-160](), **Chrome Built-in AI** support [packages/ui/src/components/TextModelEditModal.vue:74-113](), and **Function Model Management** for global evaluation and image recognition via `useFunctionModelManager` [packages/ui/src/composables/model/useFunctionModelManager.ts:18-51]().

Sources: `[packages/ui/src/components/TextModelEditModal.vue:58-67]`, `[packages/ui/src/composables/model/useTextModelManager.ts:106-115]`, `[packages/ui/src/composables/model/useFunctionModelManager.ts:18-51]`

---

## Component Architecture

The Model Management UI is hosted within the root component hierarchy, utilizing dedicated composables (`useTextModelManager`, `useImageModelManager`, `useFunctionModelManager`) and child components to handle text, image, and function model lifecycles.

Title: "Model Management UI Architecture"
```mermaid
graph TB
    subgraph RootContainer ["ModelManager.vue"]
        MM["ModelManager"]
    end
    
    subgraph TextModelManagement ["Text Model Package"]
        TxtMgr["TextModelManager.vue"]
        TxtList["TextModelList.vue"]
        TxtEdit["TextModelEditModal.vue"]
        TxtComp["useTextModelManager.ts"]
        
        TxtMgr --> TxtList
        TxtMgr --> TxtEdit
        TxtEdit --> TxtComp
    end
    
    subgraph ImageModelManagement ["Image Model Package"]
        ImgMgr["ImageModelManager.vue"]
        ImgEdit["ImageModelEditModal.vue"]
        ImgComp["useImageModelManager.ts"]
        
        ImgMgr --> ImgEdit
        ImgEdit --> ImgComp
    end
    
    subgraph FunctionModelManagement ["Function Model Package"]
        FuncMgr["FunctionModelManager.vue"]
        FuncComp["useFunctionModelManager.ts"]
        
        FuncMgr --> FuncComp
    end
    
    subgraph SharedComponents ["Shared UI & Core"]
        PillSelect["ProviderPillSelect.vue"]
        ModelMgrCore["ModelManager (Core)"]
        LLMServiceCore["LLMService (Core)"]
    end
    
    MM --> TxtMgr
    MM --> ImgMgr
    MM --> FuncMgr
    
    TxtEdit --> PillSelect
    ImgEdit --> PillSelect
    
    TxtComp --> ModelMgrCore
    TxtComp --> LLMServiceCore
```
Sources: `[packages/ui/src/components/TextModelManager.vue:3-23]`, `[packages/ui/src/components/ImageModelManager.vue:1-167]`, `[packages/ui/src/components/FunctionModelManager.vue:1-73]`, `[packages/ui/src/composables/model/useTextModelManager.ts:66-105]`

---

## Text Model Management

### TextModelManager and TextModelEditModal

`TextModelManager.vue` coordinates text model management by orchestrating the `TextModelList.vue` component and `TextModelEditModal.vue`. It invokes `useTextModelManager` to manage local form state, provider metadata loading, and CRUD actions [packages/ui/src/components/TextModelManager.vue:25-180](), [packages/ui/src/composables/model/useTextModelManager.ts:106-115]().

#### Operation Handlers
| Operation | Entry Point | Implementation |
|-----------|-------------|----------------|
| **Test Connection** | `handleTestConnection` | Validates CORS restrictions via `dialog.warning` and executes `manager.testConfigConnection(id)` [packages/ui/src/components/TextModelManager.vue:94-120](). |
| **Edit Model** | `handleEditModel` | Calls `manager.prepareForEdit(id, true)` and displays `TextModelEditModal` [packages/ui/src/components/TextModelManager.vue:122-137](). |
| **Clone Model** | `handleCloneModel` | Triggers `manager.prepareForClone(id)` to duplicate parameter mappings [packages/ui/src/components/TextModelManager.vue:148-156](). |
| **Delete Model** | `handleDeleteModel` | Prompts via `confirmDialog` before invoking `manager.deleteModel(id)` [packages/ui/src/components/TextModelManager.vue:168-180](). |

Sources: `[packages/ui/src/components/TextModelManager.vue:25-180]`, `[packages/ui/src/composables/model/useTextModelManager.ts:106-115]`

### Provider Pill Selector
The `ProviderPillSelect` component provides a horizontal pill-based selection interface for providers inside `TextModelEditModal.vue` and `ImageModelEditModal.vue`, supporting `label-overrides` and overflow handling [packages/ui/src/components/TextModelEditModal.vue:58-67](), [packages/ui/src/components/ImageModelEditModal.vue:55-64]().

Sources: `[packages/ui/src/components/TextModelEditModal.vue:58-67]`, `[packages/ui/src/components/ImageModelEditModal.vue:55-64]`

### Chrome Built-in AI Status
When `CHROME_BUILT_IN_PROVIDER_ID` is selected, `TextModelEditModal.vue` renders an `NAlert` monitoring the local Gemini Nano model readiness and download progress via `prepareChromeBuiltInModel` [packages/ui/src/components/TextModelEditModal.vue:74-113]().

Sources: `[packages/ui/src/components/TextModelEditModal.vue:74-113]`

### Custom Request Headers
Users can configure custom HTTP headers using a dynamic key-value row configuration inside `TextModelEditModal.vue`. Headers are validated against forbidden keys via `validateCustomRequestHeaders` in `@prompt-optimizer/core` [packages/ui/src/components/TextModelEditModal.vue:115-160](), [packages/ui/src/composables/model/useTextModelManager.ts:21-24]().

Sources: `[packages/ui/src/components/TextModelEditModal.vue:115-160]`, `[packages/ui/src/composables/model/useTextModelManager.ts:21-24]`

---

## CORS Warning System

The UI features a built-in CORS warning flow when interacting with restricted providers on non-Electron web targets.

### Detection and Workflow
CORS warnings verify `providerMeta.corsRestricted` when `isRunningInElectron()` returns false, opening a warning confirmation dialog before dispatching network tests [packages/ui/src/components/TextModelManager.vue:94-120]().

Title: "CORS Warning Execution Flow"
```mermaid
graph TD
    UserClick["handleTestConnection(id)"] --> CheckRestricted{"model.providerMeta.corsRestricted"}
    CheckRestricted -- "False" --> RunTest["manager.testConfigConnection(id)"]
    CheckRestricted -- "True" --> CheckEnv{"isRunningInElectron()"}
    CheckEnv -- "True" --> RunTest
    CheckEnv -- "False" --> ShowDialog["dialog.warning()"]
    ShowDialog -- "Confirm" --> RunTest
    ShowDialog -- "Cancel" --> Abort["Abort Test"]
```
Sources: `[packages/ui/src/components/TextModelManager.vue:94-120]`, `[packages/ui/src/components/ImageModelManager.vue:89-96]`

---

## Image Model Management

### ImageModelManager and ImageModelEditModal

`ImageModelManager.vue` manages image provider configurations, rendering capability badges (`text2image`, `image2image`) [packages/ui/src/components/ImageModelManager.vue:98-103]() and preview thumbnails upon successful connection testing [packages/ui/src/components/ImageModelManager.vue:125-134]().

- **Capabilities**: Rendered dynamically using capability flags from `config.model.capabilities` [packages/ui/src/components/ImageModelManager.vue:98-103]().
- **Connection Fields**: Dynamically rendered using provider connection schemas [packages/ui/src/components/ImageModelEditModal.vue:69-118]().
- **Model Refresh**: `refreshModels` triggers asynchronous discovery via image adapter registries [packages/ui/src/components/ImageModelEditModal.vue:127-149]().

Sources: `[packages/ui/src/components/ImageModelManager.vue:1-167]`, `[packages/ui/src/components/ImageModelEditModal.vue:69-158]`, `[packages/ui/src/composables/model/useImageModelManager.ts]`

---

## Function Model Management

`FunctionModelManager.vue` handles global configurations for internal application tasks like automated prompt evaluation and image recognition [packages/ui/src/components/FunctionModelManager.vue:1-73]().

### Implementation and Singleton State
- **`useFunctionModelManager`**: Manages singleton state across views for `FUNCTION_MODEL_KEYS.EVALUATION_MODEL` and `FUNCTION_MODEL_KEYS.IMAGE_RECOGNITION_MODEL` [packages/ui/src/composables/model/useFunctionModelManager.ts:18-51](), [packages/ui/src/composables/model/useFunctionModelManager.ts:157-164]().
- **Fallback Resolution**: `resolveEvaluationModelKey` resolves evaluation models in priority order: user preference, global optimization model, fallback model, or first enabled model [packages/ui/src/composables/model/useFunctionModelManager.ts:95-107]().
- **Select Integration**: Uses `TextModelSelector.vue` with `scope="function"` to allow direct navigation to model configuration settings [packages/ui/src/components/FunctionModelManager.vue:23-34]().

Sources: `[packages/ui/src/components/FunctionModelManager.vue:1-73]`, `[packages/ui/src/composables/model/useFunctionModelManager.ts:18-204]`

---

## Data Flow and Service Interaction

UI components interact with core services through composable state handlers and injected service contexts.

Title: "Model Management Data Flow Sequence"
```mermaid
sequenceDiagram
    participant UI as "TextModelEditModal.vue"
    participant Comp as "useTextModelManager.ts"
    participant Reg as "TextAdapterRegistry"
    participant LLM as "LLMService"
    participant Mgr as "ModelManager"

    UI->>Comp: onProviderChange(providerId)
    Comp->>Reg: getStaticModels(providerId)
    Reg-->>Comp: TextModel[]
    
    Note over UI,Comp: User triggers model list refresh
    UI->>Comp: refreshModels()
    Comp->>Reg: getModelsAsync(config)
    Reg-->>UI: ModelOption[]
    
    Note over UI,Mgr: User saves model configuration
    UI->>Comp: saveModel()
    Comp->>Mgr: addModel() / updateModel()
    Mgr-->>UI: Persistence Complete
    
    Note over UI,LLM: User clicks connection test
    UI->>Comp: testConfigConnection(id)
    Comp->>LLM: testConnection(config)
    LLM-->>UI: Connection Result
```
Sources: `[packages/ui/src/composables/model/useTextModelManager.ts:1-1229]`, `[packages/ui/src/components/TextModelEditModal.vue:1-170]`

---

# Page: Template Management UI

# Template Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/src/services/model/manager.ts](packages/core/src/services/model/manager.ts)
- [packages/core/src/services/model/types.ts](packages/core/src/services/model/types.ts)
- [packages/core/tests/unit/model/manager.test.ts](packages/core/tests/unit/model/manager.test.ts)
- [packages/ui/src/components/HistoryDrawer.vue](packages/ui/src/components/HistoryDrawer.vue)
- [packages/ui/src/components/Modal.vue](packages/ui/src/components/Modal.vue)
- [packages/ui/src/components/ModelManager.vue](packages/ui/src/components/ModelManager.vue)
- [packages/ui/src/components/SelectWithConfig.vue](packages/ui/src/components/SelectWithConfig.vue)
- [packages/ui/src/components/TemplateManager.vue](packages/ui/src/components/TemplateManager.vue)
- [packages/ui/src/components/TemplateSelect.vue](packages/ui/src/components/TemplateSelect.vue)
- [packages/ui/src/composables/ui/useSelectMenuViewport.ts](packages/ui/src/composables/ui/useSelectMenuViewport.ts)
- [packages/ui/tests/unit/components/SelectWithConfig.viewport.spec.ts](packages/ui/tests/unit/components/SelectWithConfig.viewport.spec.ts)
- [packages/ui/tests/unit/composables/useSelectMenuViewport.spec.ts](packages/ui/tests/unit/composables/useSelectMenuViewport.spec.ts)

</details>





## Purpose and Scope

The Template Management UI provides comprehensive user interfaces for performing CRUD operations on prompt optimization and iteration templates. Templates define the structure, message arrays, and variables that govern LLM behavior during prompt engineering workflows across Basic, Pro, and Image modes. This UI layer wraps the core `TemplateManager` service and `TemplateProcessor` with reactive Vue components.

**Key Components:**
- `TemplateManager.vue`: Modal dialog hosting template list management, category filtering, and CRUD workflows [packages/ui/src/components/TemplateManager.vue:1-110]().
- `TemplateSelect.vue`: Dropdown selector used across workspaces to select active templates [packages/ui/src/components/TemplateSelect.vue:2-30]().
- `BuiltinTemplateLanguageSwitch.vue`: UI component for switching the language of built-in templates [packages/ui/src/components/TemplateManager.vue:27]().

**Scope:**
- Template list display filtered by category (`system-optimize`, `user-optimize`, `iterate`, context modes, image modes) [packages/ui/src/components/TemplateManager.vue:34-103]().
- Create, edit, view, and delete workflows for custom templates [packages/ui/src/components/TemplateManager.vue:114-161]().
- Simple-to-advanced template migration (converting plain strings to structured message arrays).
- Fullscreen editor integration and syntax guide for template variables [packages/ui/src/components/TemplateManager.vue:17-28]().
- Session store integration for persisting selected templates per workspace.

Sources: [packages/ui/src/components/TemplateManager.vue:1-110](), [packages/ui/src/components/TemplateSelect.vue:2-30](), [packages/core/src/index.ts:21-25]()

---

## Component Architecture

The Template Management UI interacts with core services injected at the application root via the `AppServices` provider.

### Diagram: Template Management Natural Language vs Code Entity Space

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        UIModal["Template Manager Modal Dialog"]
        CategorySwitch["Category Switch Grid"]
        TemplateEditor["Template Content Editor"]
        SyntaxGuide["Syntax Guide"]
    end

    subgraph "Code_Entity_Space"
        TemplateManagerComp["TemplateManager.vue<br/>(TemplateManagerUI)"]
        TemplateSvc["TemplateManager<br/>@prompt-optimizer/core<br/>listTemplatesByType()<br/>saveTemplate()<br/>deleteTemplate()"]
        LangSvc["TemplateLanguageService<br/>changeBuiltinTemplateLanguage()"]
        StorageAdapter["StorageAdapter<br/>DexieStorageProvider"]
        TemplateEditorComp["TemplateEditor.vue"]
        SyntaxGuideModal["SyntaxGuideModal.vue"]
    end

    UIModal --> TemplateManagerComp
    CategorySwitch --> TemplateManagerComp
    TemplateManagerComp -->|"opens"| TemplateEditorComp
    TemplateManagerComp -->|"opens"| SyntaxGuideModal

    TemplateManagerComp -->|"calls"| TemplateSvc
    TemplateManagerComp -->|"calls"| LangSvc
    TemplateSvc -->|"persists via"| StorageAdapter
```

Sources: [packages/ui/src/components/TemplateManager.vue:1-120](), [packages/core/src/index.ts:21-25]()

---

## Template Categories and Types

Templates are categorized by their target operational mode and phase. The UI provides an `NGrid` container of category buttons to filter templates dynamically [packages/ui/src/components/TemplateManager.vue:48-103](). For compact layouts, `MobileTemplateList` handles category selection [packages/ui/src/components/TemplateManager.vue:34-47]().

| Category Key | Display Label | Metadata `templateType` |
|-------------|---------------|-------------------------|
| `system-optimize` | Optimize (System) | `optimize` |
| `user-optimize` | Optimize (User) | `userOptimize` |
| `basic-system-iterate` / `basic-user-iterate` | Iterate Templates | `iterate` |
| `context-system-optimize` | Context System | `contextSystemOptimize` |
| `context-user-optimize` | Context User | `contextUserOptimize` |
| `image-text2image-optimize` | Text2Image | `text2imageOptimize` |
| `image-image2image-optimize` | Image2Image | `image2imageOptimize` |
| `image-iterate` | Image Iterate | `imageIterate` |

Sources: [packages/ui/src/components/TemplateManager.vue:34-103]()

---

## CRUD Workflows and Session Integration

### Diagram: Template CRUD and Session Integration Workflow

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserClickAdd["User Clicks 'Add Template'"]
        UserEditForm["Fills Name, Description, Content"]
        UserSave["Clicks Save / Submit"]
        UserClickEdit["User Clicks 'Edit Template'"]
        UserClickDelete["User Clicks 'Delete Template'"]
    end

    subgraph "Code_Entity_Space"
        TemplateManagerUI["TemplateManager.vue"]
        ShowAddForm["showAddForm = true"]
        ShowEditForm["showEditForm = true"]
        ConfirmDelete["confirmDelete(template.id)"]
        TemplateSchema["templateSchema.parse()<br/>packages/core/src/services/template/types.ts"]
        SaveTemplateCall["templateManager.saveTemplate()<br/>packages/core/src/services/template/manager.ts"]
        DeleteTemplateCall["templateManager.deleteTemplate()<br/>packages/core/src/services/template/manager.ts"]
        StorageSync["DexieStorageProvider / LocalStorageProvider"]
    end

    UserClickAdd --> TemplateManagerUI
    TemplateManagerUI --> ShowAddForm
    ShowAddForm --> UserEditForm
    UserEditForm --> UserSave
    UserSave --> TemplateSchema
    TemplateSchema --> SaveTemplateCall
    SaveTemplateCall --> StorageSync

    UserClickEdit --> TemplateManagerUI
    TemplateManagerUI --> ShowEditForm
    ShowEditForm --> UserEditForm

    UserClickDelete --> TemplateManagerUI
    TemplateManagerUI --> ConfirmDelete
    ConfirmDelete --> DeleteTemplateCall
    DeleteTemplateCall --> StorageSync
```

Sources: [packages/ui/src/components/TemplateManager.vue:1-161](), [packages/core/src/index.ts:21-25]()

### Add, Edit, View, and Delete Operations
- **Add / Edit Modal**: Form validation ensures that `id`, `name`, and valid `content` (either string or array of `MessageTemplate`) are provided according to `templateSchema`. The `TemplateEditor.vue` component handles the actual editing interface.
- **Built-in vs Custom**: Built-in templates (`isBuiltin: true`) are read-only in place, but users can clone them using the copy action which instantiates a new editable custom record [packages/ui/src/components/TemplateManager.vue:145-149]().
- **Deletion**: Custom templates can be deleted via confirmation dialogs invoking `templateManager.deleteTemplate(id)`.

Sources: [packages/ui/src/components/TemplateManager.vue:1-161]()

---

## Simple-to-Advanced Migration and Editors

### Template Formats
1.  **Simple Format**: A single string stored in `template.content`. Rendered as an `NInput` text area in the UI.
2.  **Advanced Format**: An array of `MessageTemplate` objects (`Array<{ role, content, ... }>`). Rendered as a dynamic list editor allowing fine-grained control over system, user, assistant, and tool message blocks.

### Migration Workflow
When migrating from a simple string format to an advanced format, the UI converts the existing string into a single system message structure (`[{ role: 'system', content: string }]`), preserving all variable tags and text. This migration is typically triggered by a user action within the `TemplateEditor.vue` when switching from a simple text input to a structured message array editor.

Sources: [packages/ui/src/components/TemplateManager.vue:45]()

---

## Fullscreen Editor, Syntax Guide, and Session Store

-   **Fullscreen Editor**: Allows editing large templates or complex multi-turn message structures in an expanded modal view without spatial constraints. This is handled by the `AdaptiveModal.vue` component which adjusts its size based on content and screen size [packages/ui/src/components/ModelManager.vue:2-8](), [packages/ui/src/components/TemplateManager.vue:2-11](), [packages/ui/src/components/HistoryDrawer.vue:2-13](), [packages/ui/src/components/Modal.vue:2-43]().
-   **Syntax Guide**: Accessible via a header action button in `TemplateManager.vue` [packages/ui/src/components/TemplateManager.vue:17-28](), opening a markdown reference detailing Mustache interpolation variables (`{{originalPrompt}}`, `{{iterateInput}}`, `{{customVariables}}`).
-   **Session Store Integration**: Selected templates are synchronized with Pinia session stores per workspace, ensuring that active choices are persisted across application restarts.

Sources: [packages/ui/src/components/TemplateManager.vue:17-28](), [packages/ui/src/components/ModelManager.vue:2-8](), [packages/ui/src/components/HistoryDrawer.vue:2-13](), [packages/ui/src/components/Modal.vue:2-43]()

---

# Page: Input Panels and Optimization UI

# Input Panels and Optimization UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/extension/src/App.vue](packages/extension/src/App.vue)
- [packages/ui/src/components/InputPanel.vue](packages/ui/src/components/InputPanel.vue)
- [packages/ui/src/components/OptimizationModeSelector.vue](packages/ui/src/components/OptimizationModeSelector.vue)
- [packages/ui/src/components/PromptPanel.vue](packages/ui/src/components/PromptPanel.vue)
- [packages/ui/src/components/app-layout/PromptOptimizerApp.vue](packages/ui/src/components/app-layout/PromptOptimizerApp.vue)
- [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue](packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue)
- [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue](packages/ui/src/components/basic-mode/BasicUserWorkspace.vue)
- [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue](packages/ui/src/components/context-mode/ContextSystemWorkspace.vue)
- [packages/ui/src/components/context-mode/ContextUserWorkspace.vue](packages/ui/src/components/context-mode/ContextUserWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageImage2ImageWorkspace.vue](packages/ui/src/components/image-mode/ImageImage2ImageWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageMultiImageWorkspace.vue](packages/ui/src/components/image-mode/ImageMultiImageWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue](packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue)
- [packages/ui/src/composables/mode/useProSubMode.ts](packages/ui/src/composables/mode/useProSubMode.ts)
- [packages/ui/src/index.ts](packages/ui/src/index.ts)
- [packages/ui/tests/unit/components/TestWorkspaceControls.spec.ts](packages/ui/tests/unit/components/TestWorkspaceControls.spec.ts)
- [packages/web/src/App.vue](packages/web/src/App.vue)

</details>



## Purpose and Scope

This page documents the implementation and data flow of `InputPanelUI` (`packages/ui/src/components/InputPanel.vue`) and `PromptPanelUI` (`packages/ui/src/components/PromptPanel.vue`), which comprise the core user interface for prompt optimization and interaction workflows. It details user input collection, variable extraction, fullscreen editing, version management, iteration workflows, and evaluation integration. For workspace orchestration details, see [Workspace Components](3.2) [packages/ui/src/index.ts:63]().

Sources: [packages/ui/src/components/InputPanel.vue:1-152](), [packages/ui/src/components/PromptPanel.vue:1-150](), [packages/ui/src/index.ts:57-63]()

## Component Overview

The optimization UI uses a dual-panel layout coordinated by workspace components:

| Component | Purpose | Key Features |
|-----------|---------|-------------|
| `InputPanelUI` | Collects user prompt input and configuration | Variable extraction, fullscreen editing, model/template slot injection [packages/ui/src/components/InputPanel.vue:1-152]() |
| `PromptPanelUI` | Renders optimized results and manages lifecycle versions | Version history chain, iteration dialog, evaluation badges, diff view [packages/ui/src/components/PromptPanel.vue:1-150]() |

Both components implement strict unidirectional data flow via emit-based events handled by parent containers.

Sources: [packages/ui/src/components/InputPanel.vue:1-152](), [packages/ui/src/components/PromptPanel.vue:1-150](), [packages/ui/src/index.ts:57-63]()

## InputPanelUI Component

### Architecture

The `InputPanelUI` component (`packages/ui/src/components/InputPanel.vue`) provides the primary text entry area for user requirements. It integrates AI-powered variable extraction and modal-based fullscreen editing.

Title: "InputPanelUI Natural Language to Code Entity Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    UserRequirement["UserPromptInput<br/>(Raw Text & Variables)"]
    AIExtraction["AIVariableExtraction<br/>(Extract Placeholders)"]
    FullscreenMode["DistractionFreeEditing<br/>(Expanded Modal)"]
    end

    subgraph "CodeEntitySpace"
    InputPanelUI["InputPanel.vue<br/>(InputPanelUI Component)"]
    VariableAwareInput["VariableAwareInput.vue<br/>(Variable Parsing Engine)"]
    FullscreenDialog["FullscreenDialog.vue<br/>(Modal Overlay)"]
    HeaderExtraSlot["HeaderExtraSlot<br/>(template #header-extra)"]
    end

    UserRequirement --> InputPanelUI
    InputPanelUI --> VariableAwareInput
    AIExtraction --> VariableAwareInput
    FullscreenMode --> FullscreenDialog
    InputPanelUI --> HeaderExtraSlot
```

Sources: [packages/ui/src/components/InputPanel.vue:1-152](), [packages/ui/src/index.ts:63]()

### Props and Events

`InputPanelUI` exposes configuration props and custom events [packages/ui/src/components/InputPanel.vue:1-152]():

| Prop | Type | Purpose |
|------|------|---------|
| `modelValue` | `string` | Input text content (`v-model`) [packages/ui/src/components/InputPanel.vue:139]() |
| `label` | `string` | Panel title string [packages/ui/src/components/InputPanel.vue:7-9]() |
| `placeholder` | `string` | Input placeholder string [packages/ui/src/components/InputPanel.vue:141]() |
| `helpText` | `string` | Tooltip description next to label [packages/ui/src/components/InputPanel.vue:11-46]() |
| `enableVariableExtraction` | `boolean` | Flag to enable AI variable extraction [packages/ui/src/components/InputPanel.vue:50-51]() |
| `showExtractButton` | `boolean` | Controls visibility of extraction action [packages/ui/src/components/InputPanel.vue:51]() |
| `showPreview` | `boolean` | Controls visibility of preview action [packages/ui/src/components/InputPanel.vue:73-74]() |
| `testIdPrefix` | `string` | E2E test identifier prefix [packages/ui/src/components/InputPanel.vue:144]() |

Emitted events interface:
```typescript
interface InputPanelEmits {
  'update:modelValue': [value: string]
  'submit': []
  'analyze': []
  'extract-variables': []
  'variable-extracted': [data: {
    variableName: string
    variableValue: string
    variableType: 'global' | 'temporary'
  }]
  'add-missing-variable': [varName: string]
  'open-preview': []
}
```

Sources: [packages/ui/src/components/InputPanel.vue:50-68](), [packages/ui/src/components/InputPanel.vue:137-145]()

### Variable Extraction Integration

When `enableVariableExtraction` is active, `InputPanelUI` delegates text input rendering to `VariableAwareInput`, parsing template brackets (`{{var}}`) and synchronizing values with the variable manager [packages/ui/src/components/InputPanel.vue:137-145]().

Title: "Variable Extraction Flow"
```mermaid
sequenceDiagram
    participant User
    participant InputPanelUI["InputPanel.vue"]
    participant VariableAwareInput["VariableAwareInput.vue"]
    participant Workspace
    participant PromptService["PromptService<br/>(@prompt-optimizer/core)"]

    User->>InputPanelUI: "Type text with variables"
    InputPanelUI->>VariableAwareInput: "Render with existing context"
    User->>InputPanelUI: "Click Extract Variables"
    InputPanelUI->>Workspace: "emit('extract-variables')"
    Workspace->>PromptService: "optimizePrompt(with_extraction_template)"
    PromptService-->>Workspace: "Extracted variables JSON"
    Workspace->>InputPanelUI: "Update variable values"
    InputPanelUI->>VariableAwareInput: "Highlight variables inline"
```

Sources: [packages/ui/src/components/InputPanel.vue:49-68](), [packages/ui/src/components/InputPanel.vue:137-145](), [packages/ui/src/index.ts:72]()

### Fullscreen Editing

Fullscreen mode is driven by `FullscreenDialog` when invoked via `openFullscreen`, expanding the editing container to full viewport dimensions [packages/ui/src/components/InputPanel.vue:105-130]().

Title: "Fullscreen Transition Logic"
```mermaid
graph LR
    NormalInput["InputPanelUI_NInput<br/>(4-12 rows)"]
    FullscreenBtn["Fullscreen_Trigger"]
    Dialog["FullscreenDialog_Component<br/>(FullscreenDialog.vue)"]
    FullscreenInput["Fullscreen_NInput_Entity"]
    
    NormalInput -->|User clicks| FullscreenBtn
    FullscreenBtn -->|openFullscreen()| Dialog
    Dialog --> FullscreenInput
    FullscreenInput -->|update:modelValue| NormalInput
```

Sources: [packages/ui/src/components/InputPanel.vue:105-130](), [packages/ui/src/index.ts:63]()

Sources: [packages/ui/src/components/InputPanel.vue:1-327](), [packages/ui/src/index.ts:63]()

## PromptPanelUI Component

### Architecture

The `PromptPanelUI` component (`packages/ui/src/components/PromptPanel.vue`) manages output visualization, version history navigation, iterative prompt refinement, and evaluation feedback.

Title: "PromptPanelUI Natural Language to Code Entity Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    PromptVersionHistory["PromptVersionHistory<br/>(V1, V2, V3, V0 Original)"]
    QualityScoring["QualityEvaluationBadge<br/>(Scoring & Suggestions)"]
    IterativeRefinement["IterativeFeedbackLoop<br/>(Continue Optimization)"]
    end

    subgraph "CodeEntitySpace"
    PromptPanelUI["PromptPanel.vue<br/>(PromptPanelUI Component)"]
    EvaluationScoreBadge["EvaluationScoreBadge<br/>(Evaluation Score Component)"]
    OutputDisplay["OutputDisplay.vue<br/>(Output Renderer)"]
    IterateModal["IterateModalBridge<br/>(TemplateSelect + Input)"]
    end

    PromptVersionHistory --> PromptPanelUI
    PromptPanelUI --> OutputDisplay
    QualityScoring --> EvaluationScoreBadge
    PromptPanelUI --> IterateModal
```

Sources: [packages/ui/src/components/PromptPanel.vue:1-150](), [packages/ui/src/index.ts:57]()

### Version Management

`PromptPanelUI` maintains a chronological version chain (`V1`, `V2`, `V3...`) alongside the immutable base prompt (`V0`) [packages/ui/src/components/PromptPanel.vue:26-71]().

Title: "Prompt Versioning Space"
```mermaid
graph LR
    V0["V0_Original<br/>(originalPrompt)"]
    V1["V1_Optimized<br/>(optimizedPrompt)"]
    V2["V2_Iterated<br/>(iterationNote)"]
    V3["V3_Iterated<br/>(iterationNote)"]
    
    V0 -->|optimize| V1
    V1 -->|iterate| V2
    V2 -->|iterate| V3
```

Clicking a version tag triggers `switchVersion` or `switchToV0`, updating the active output state and firing change handlers [packages/ui/src/components/PromptPanel.vue:33-71]().

Sources: [packages/ui/src/components/PromptPanel.vue:26-71]()

### Iteration Workflow

The iteration dialog enables users to supply refinement notes and select iteration templates against existing optimized outputs.

Title: "Iteration Interaction Sequence"
```mermaid
sequenceDiagram
    participant User
    participant PromptPanelUI["PromptPanel.vue"]
    participant IterateModal
    participant TemplateSelectUI["TemplateSelect.vue"]
    participant Workspace

    User->>PromptPanelUI: "Click Continue Optimize"
    PromptPanelUI->>IterateModal: "showIterateInput = true"
    IterateModal->>TemplateSelectUI: "Load iteration templates"
    User->>IterateModal: "Enter refinement note"
    User->>IterateModal: "Click confirm"
    IterateModal->>PromptPanelUI: "submitIterate()"
    PromptPanelUI->>Workspace: "emit('iterate', payload)"
    Workspace-->>PromptPanelUI: "New PromptRecord version"
```

Sources: [packages/ui/src/components/PromptPanel.vue:1-150]()

### Evaluation Integration

Evaluations are surfaced directly inside `PromptPanelUI` via `EvaluationScoreBadge` for `prompt-only` and `prompt-iterate` scopes [packages/ui/src/components/PromptPanel.vue:134-155]().

Sources: [packages/ui/src/components/PromptPanel.vue:1-1061](), [packages/ui/src/index.ts:57]()

## Template Selection Components

### TemplateSelectUI Component

`TemplateSelectUI` (`packages/ui/src/components/TemplateSelect.vue`) provides filterable dropdown selection bound to `TemplateManager` [packages/ui/src/components/TemplateSelect.vue:72-166](). It supports async loading across distinct operational types (`optimize`, `iterate`) [packages/ui/src/components/TemplateSelect.vue:158-166]().

Sources: [packages/ui/src/components/TemplateSelect.vue:2-30](), [packages/ui/src/components/TemplateSelect.vue:72-166]()

### TemplateManagerUI Component

`TemplateManagerUI` provides comprehensive CRUD operations for system, user, context, and image optimization templates.

Title: "Template Manager Workflow"
```mermaid
graph TB
    subgraph "Template_Categories"
        SOpt["System_Optimize"]
        UOpt["User_Optimize"]
        Iter["Iterate"]
        CSOpt["Context_System"]
        CUOpt["Context_User"]
        CIter["Context_Iterate"]
    end
    
    subgraph "Template_Operations"
        View["View_Builtin"]
        Edit["Edit_Custom"]
        Migrate["Migrate_Simple_To_Advanced"]
        Delete["Delete_Custom"]
    end
    
    SOpt --> View
    UOpt --> Edit
    Iter --> Migrate
```

Sources: [packages/ui/src/index.ts:59]()

Sources: [packages/ui/src/components/TemplateSelect.vue:1-314](), [packages/ui/src/index.ts:59]()

## Output Display Core

`OutputDisplay` renders results through `OutputDisplayCore` and `OutputDisplayFullscreen` [packages/ui/src/index.ts:58](), supporting:
1. **Render Mode**: `MarkdownRenderer` or `XmlRenderer` formatting [packages/ui/src/index.ts:94-95]().
2. **Source Mode**: Raw editable text blocks using `VariableAwareInput` for Pro modes.
3. **Diff Mode**: `TextDiffUI` delta comparison against original inputs [packages/ui/src/index.ts:87]().
4. **Action Integration**: Copy payloads and deep-link exports to Claude or ChatGPT.

Sources: [packages/ui/src/index.ts:58-96]()

## Event Propagation Pattern

Unidirectional event communication links the workspace to panel components:

| Event | Source Component | Purpose |
|-------|------------------|---------|
| `submit` | `InputPanelUI` | Trigger prompt optimization request [packages/ui/src/components/InputPanel.vue:1-152](). |
| `extract-variables` | `InputPanelUI` | Request AI extraction of template variables [packages/ui/src/components/InputPanel.vue:50-68](). |
| `iterate` | `PromptPanelUI` | Request iteration run on selected output version [packages/ui/src/components/PromptPanel.vue:1-150](). |
| `switch-version` | `PromptPanelUI` | Change active version index in view state [packages/ui/src/components/PromptPanel.vue:44](). |

Sources: [packages/ui/src/components/InputPanel.vue:1-152](), [packages/ui/src/components/PromptPanel.vue:1-150]()

---

# Page: Variable Extraction and Smart Generation

# Variable Extraction and Smart Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/services/template/default-templates/variable-value-generation/generation.ts](packages/core/src/services/template/default-templates/variable-value-generation/generation.ts)
- [packages/core/src/services/template/default-templates/variable-value-generation/generation_en.ts](packages/core/src/services/template/default-templates/variable-value-generation/generation_en.ts)
- [packages/core/src/services/variable-value-generation/service.ts](packages/core/src/services/variable-value-generation/service.ts)
- [packages/core/src/services/variable-value-generation/types.ts](packages/core/src/services/variable-value-generation/types.ts)
- [packages/core/tests/unit/variable-value-generation/service-runtime.test.ts](packages/core/tests/unit/variable-value-generation/service-runtime.test.ts)
- [packages/ui/src/components/templates/MobileTemplateEditor.vue](packages/ui/src/components/templates/MobileTemplateEditor.vue)
- [packages/ui/src/components/templates/MobileTemplateList.vue](packages/ui/src/components/templates/MobileTemplateList.vue)
- [packages/ui/src/components/variable-extraction/VariableAwareInput.vue](packages/ui/src/components/variable-extraction/VariableAwareInput.vue)
- [packages/ui/src/components/variable-extraction/codemirror-extensions.ts](packages/ui/src/components/variable-extraction/codemirror-extensions.ts)
- [packages/ui/src/components/variable/MobileVariableList.vue](packages/ui/src/components/variable/MobileVariableList.vue)
- [packages/ui/src/components/variable/VariableEditor.vue](packages/ui/src/components/variable/VariableEditor.vue)
- [packages/ui/src/components/variable/VariableImporter.vue](packages/ui/src/components/variable/VariableImporter.vue)
- [packages/ui/src/components/variable/VariableManagerModal.vue](packages/ui/src/components/variable/VariableManagerModal.vue)
- [packages/ui/src/composables/variable/useSmartVariableValueGeneration.ts](packages/ui/src/composables/variable/useSmartVariableValueGeneration.ts)
- [packages/ui/src/composables/variable/useVariableValueGeneration.ts](packages/ui/src/composables/variable/useVariableValueGeneration.ts)
- [packages/ui/src/styles/compact/management.css](packages/ui/src/styles/compact/management.css)
- [packages/ui/src/utils/workspace-external-apply.ts](packages/ui/src/utils/workspace-external-apply.ts)
- [packages/ui/tests/composables/variable/useSmartVariableValueGeneration.test.ts](packages/ui/tests/composables/variable/useSmartVariableValueGeneration.test.ts)
- [packages/ui/tests/unit/components/ConversationManager.spec.ts](packages/ui/tests/unit/components/ConversationManager.spec.ts)
- [packages/ui/tests/unit/components/HistoryDrawer.mobile.spec.ts](packages/ui/tests/unit/components/HistoryDrawer.mobile.spec.ts)
- [packages/ui/tests/unit/components/TemplateManager.mobile.spec.ts](packages/ui/tests/unit/components/TemplateManager.mobile.spec.ts)
- [packages/ui/tests/unit/components/TestAreaPanel.spec.ts](packages/ui/tests/unit/components/TestAreaPanel.spec.ts)
- [packages/ui/tests/unit/components/VariableEditor.spec.ts](packages/ui/tests/unit/components/VariableEditor.spec.ts)
- [packages/ui/tests/unit/components/VariableManagerModal.spec.ts](packages/ui/tests/unit/components/VariableManagerModal.spec.ts)
- [packages/ui/tests/unit/composables/useSmartVariableValueGeneration.spec.ts](packages/ui/tests/unit/composables/useSmartVariableValueGeneration.spec.ts)
- [packages/ui/tests/unit/utils/workspace-external-apply.spec.ts](packages/ui/tests/unit/utils/workspace-external-apply.spec.ts)

</details>



## Purpose and Scope

This document details the AI-assisted variable extraction and smart value generation subsystem within `@prompt-optimizer/ui`. This system allows users to:

1.  **Extract variables** dynamically from prompt text via text selection or real-time parsing using `VariableAwareInput` and underlying CodeMirror 6 extensions [packages/ui/src/components/variable-extraction/VariableAwareInput.vue:1-80](), [packages/ui/src/components/variable-extraction/codemirror-extensions.ts:151-208]().
2.  **Generate realistic test values** automatically using LLM inference through `useSmartVariableValueGeneration` and `buildVariableValueGenerationPlan` [packages/ui/src/composables/variable/useSmartVariableValueGeneration.ts:53-160](), backed by builtin system templates like `generation.ts` [packages/core/src/services/template/default-templates/variable-value-generation/generation.ts:1-108]().
3.  **Manage session and global variables** via `TemporaryVariablesPanel`, `VariableManagerModal`, and `VariableEditor` [packages/ui/src/components/variable/VariableManagerModal.vue:2-11](), [packages/ui/src/components/variable/VariableEditor.vue:1-15]().
4.  **Support Unicode variable identifiers** across detection, validation, and completion rules [packages/ui/src/components/variable-extraction/codemirror-extensions.ts:151-154](), [packages/ui/src/components/variable/VariableEditor.vue:162-204]().

Sources: [packages/ui/src/components/variable-extraction/VariableAwareInput.vue:1-80](), [packages/ui/src/components/variable-extraction/codemirror-extensions.ts:151-208](), [packages/ui/src/composables/variable/useSmartVariableValueGeneration.ts:53-160](), [packages/ui/src/components/variable/VariableManagerModal.vue:2-11](), [packages/ui/src/components/variable/VariableEditor.vue:1-15](), [packages/core/src/services/template/default-templates/variable-value-generation/generation.ts:1-108]()

---

## System Overview

The variable system bridges static prompt templates with dynamic runtime execution contexts using a priority resolution model (`Predefined > Temporary > Global`).

| Component / Utility | Role | Code Reference |
| :--- | :--- | :--- |
| `VariableAwareInput` | CodeMirror 6 editor wrapper providing syntax highlighting, tooltips, and selection extraction. | [packages/ui/src/components/variable-extraction/VariableAwareInput.vue:1-80]() |
| `codemirror-extensions.ts` | Implements `variableHighlighter`, `variableAutocompletion`, and Unicode regex rules (`VARIABLE_CHAR_CLASS`). | [packages/ui/src/components/variable-extraction/codemirror-extensions.ts:151-234]() |
| `TemporaryVariablesPanel` | UI panel for inspecting session-scoped variables, editing values, and invoking smart generation. | [packages/ui/src/composables/variable/useSmartVariableValueGeneration.ts:112-151]() |
| `VariableManagerModal` | Modal dialog providing grouped management, import, and export of custom and predefined variables. | [packages/ui/src/components/variable/VariableManagerModal.vue:2-11]() |
| `VariableEditor` | Form modal enforcing name uniqueness, length limits, and Unicode validation. | [packages/ui/src/components/variable/VariableEditor.vue:1-15]() |
| `useSmartVariableValueGeneration` | Composable coordinating prompt context analysis, plan building, and LLM batch value generation. | [packages/ui/src/composables/variable/useSmartVariableValueGeneration.ts:96-160]() |

Sources: [packages/ui/src/components/variable-extraction/VariableAwareInput.vue:1-80](), [packages/ui/src/components/variable-extraction/codemirror-extensions.ts:151-234](), [packages/ui/src/components/variable/VariableManagerModal.vue:2-11](), [packages/ui/src/components/variable/VariableEditor.vue:1-15](), [packages/ui/src/composables/variable/useSmartVariableValueGeneration.ts:96-160]()

---

## Variable Extraction Architecture

### The VariableAwareInput Component and Extensions
`VariableAwareInput` serves as the primary text input for prompt workspaces [packages/ui/src/components/variable-extraction/VariableAwareInput.vue:1-80](). Built on CodeMirror 6, it maps raw prompt syntax to interactive code elements:
*   **Syntax Highlighting**: `variableHighlighter` creates decorations based on variable sources (`cm-variable-global`, `cm-variable-temporary`, `cm-variable-predefined`, `cm-variable-missing`) [packages/ui/src/components/variable-extraction/codemirror-extensions.ts:165-208]().
*   **Autocompletion**: `variableAutocompletion` listens for trigger patterns (`{{`) and surfaces available variables with value previews [packages/ui/src/components/variable-extraction/codemirror-extensions.ts:216-234]().
*   **Selection Extraction**: Selecting text triggers an `NPopover` positioning tool that exposes an "Extract as Variable" action [packages/ui/src/components/variable-extraction/VariableAwareInput.vue:43-67]().
*   **Unicode Support**: Variable identifiers support international characters via `VARIABLE_CHAR_CLASS` (`[\p{L}\p{N}_-\.]`) [packages/ui/src/components/variable-extraction/codemirror-extensions.ts:151-154]().

### Extraction Data Flow (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph Natural_Language_Space
        UserSelection["UserSelectsPromptText"]
        FloatingPopover["NPopoverExtractButton"]
    end

    subgraph Code_Entity_Space
        VAI["VariableAwareInput.vue"]
        Detection["codemirror-extensions.ts::variableHighlighter"]
        ExtractionDlg["VariableExtractionDialog.vue"]
        SessionStore["PiniaSessionStore"]
    end

    UserSelection -->|"Triggers"| FloatingPopover
    FloatingPopover -->|"ClickExtract"| ExtractionDlg
    Detection -->|"HighlightTokens"| VAI
    ExtractionDlg -->|"ConfirmExtraction"| SessionStore
    VAI -->|"EmitVariableExtracted"| SessionStore
```
**Diagram: Variable Extraction Bridge**

Sources: [packages/ui/src/components/variable-extraction/VariableAwareInput.vue:1-80](), [packages/ui/src/components/variable-extraction/codemirror-extensions.ts:151-234]()

---

## Smart Variable Value Generation

### Generation Logic and Planning
The smart generation system populates empty or missing test variables by evaluating prompt intent and surrounding text context [packages/ui/src/composables/variable/useSmartVariableValueGeneration.ts:53-94]().

*   **`buildVariableValueGenerationPlan`**: Inspects current variable values, partitioning them into `variablesToGenerate` (empty or whitespace values) and `contextVariables` (populated variables providing semantic background) [packages/ui/src/composables/variable/useSmartVariableValueGeneration.ts:53-94]().
*   **`useSmartVariableValueGeneration`**: Orchestrates model initialization via `useFunctionModelManager`, resolves evaluation models, and executes batch or single-variable generation requests [packages/ui/src/composables/variable/useSmartVariableValueGeneration.ts:96-160]().
*   **Builtin Templates**: Relies on structured generation prompts (`generation.ts` and `generation_en.ts`) enforcing strict JSON output containing variable names, inferred values, rationales, and confidence scores [packages/core/src/services/template/default-templates/variable-value-generation/generation.ts:1-108](), [packages/core/src/services/template/default-templates/variable-value-generation/generation_en.ts:1-108]().

### Smart Generation Data Flow (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph Natural_Language_Space
        PromptContext["PromptTextContent"]
        UserTrigger["ClickGenerateValuesButton"]
    end

    subgraph Code_Entity_Space
        Panel["TemporaryVariablesPanel.vue"]
        SmartGen["useSmartVariableValueGeneration.ts"]
        PlanBuilder["buildVariableValueGenerationPlan"]
        ModelMgr["useFunctionModelManager"]
        LLMAdapter["LLMServiceAdapter"]
    end

    PromptContext -->|"ProvidesContext"| SmartGen
    UserTrigger -->|"CallsHandleGenerate"| Panel
    Panel -->|"Invoke"| SmartGen
    SmartGen -->|"BuildsPlan"| PlanBuilder
    PlanBuilder -->|"MissingVariables"| ModelMgr
    ModelMgr -->|"ResolvedModelKey"| LLMAdapter
```
**Diagram: Smart Generation Bridge**

Sources: [packages/ui/src/composables/variable/useSmartVariableValueGeneration.ts:53-160](), [packages/core/src/services/template/default-templates/variable-value-generation/generation.ts:1-108]()

---

## Variable Management and UI Components

### TemporaryVariablesPanel
The `TemporaryVariablesPanel` component provides session-level variable management during test execution, interacting with `useSmartVariableValueGeneration` to fill out missing values [packages/ui/src/composables/variable/useSmartVariableValueGeneration.ts:112-151]().
*   **Tier Overriding & Tags**: Visualizes variable scopes (Global, Predefined, Temporary).
*   **Inline Renaming**: Supports double-click activation on variable name fields to perform inline renaming.
*   **Fullscreen Editing**: Provides modal textareas for editing large variable payloads.

Sources: [packages/ui/src/composables/variable/useSmartVariableValueGeneration.ts:112-151]()

### VariableManagerModal and VariableEditor
The `VariableManagerModal` and `VariableEditor` components handle persistent custom and predefined variable libraries [packages/ui/src/components/variable/VariableManagerModal.vue:2-11](), [packages/ui/src/components/variable/VariableEditor.vue:1-15]().
*   **Validation Rules**: `VariableEditor` enforces unique names, prevents collisions with `PREDEFINED_VARIABLES`, and restricts value lengths to a maximum of 5,000 characters [packages/ui/src/components/variable/VariableEditor.vue:162-218]().
*   **Unicode Compliance**: Unit test suites confirm full compatibility with Chinese, Japanese, and Korean variable identifiers across quick-add and modal forms [packages/ui/tests/unit/components/VariableManagerModal.spec.ts:28-48](), [packages/ui/tests/unit/components/VariableEditor.spec.ts:56-63]().
*   **Mobile Layout**: Both `VariableManagerModal` and `VariableEditor` adapt their layout for compact screens, utilizing `AdaptiveModal` and specific CSS rules for mobile responsiveness [packages/ui/src/components/variable/VariableManagerModal.vue:11](), [packages/ui/src/components/variable/VariableEditor.vue:15](), [packages/ui/src/styles/compact/management.css:1-64](). `MobileVariableList` is used within `VariableManagerModal` to display variables in a mobile-friendly format [packages/ui/src/components/variable/MobileVariableList.vue:1-19]().

Sources: [packages/ui/src/components/variable/VariableManagerModal.vue:2-11](), [packages/ui/src/components/variable/VariableEditor.vue:1-218](), [packages/ui/tests/unit/components/VariableManagerModal.spec.ts:28-48](), [packages/ui/tests/unit/components/VariableEditor.spec.ts:56-63](), [packages/ui/src/styles/compact/management.css:1-64](), [packages/ui/src/components/variable/MobileVariableList.vue:1-19]()

---

# Page: Content Display and Rendering

# Content Display and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/output-pipeline.md](docs/architecture/output-pipeline.md)
- [packages/core/tests/fixtures/evaluation-rendered/basic-user-compare.md](packages/core/tests/fixtures/evaluation-rendered/basic-user-compare.md)
- [packages/core/tests/fixtures/evaluation-rendered/basic-user-prompt-only.md](packages/core/tests/fixtures/evaluation-rendered/basic-user-prompt-only.md)
- [packages/core/tests/fixtures/evaluation-rendered/basic-user-result.md](packages/core/tests/fixtures/evaluation-rendered/basic-user-result.md)
- [packages/core/tests/fixtures/evaluation-rendered/pro-multi-compare.md](packages/core/tests/fixtures/evaluation-rendered/pro-multi-compare.md)
- [packages/core/tests/fixtures/evaluation-rendered/pro-variable-prompt-only.md](packages/core/tests/fixtures/evaluation-rendered/pro-variable-prompt-only.md)
- [packages/ui/src/components/HtmlPreview.vue](packages/ui/src/components/HtmlPreview.vue)
- [packages/ui/src/components/MarkdownRenderer.vue](packages/ui/src/components/MarkdownRenderer.vue)
- [packages/ui/src/components/OutputDisplay.vue](packages/ui/src/components/OutputDisplay.vue)
- [packages/ui/src/components/OutputDisplayCore.vue](packages/ui/src/components/OutputDisplayCore.vue)
- [packages/ui/src/components/OutputDisplayFullscreen.vue](packages/ui/src/components/OutputDisplayFullscreen.vue)
- [packages/ui/src/components/evaluation/FeedbackAnalyzeButton.vue](packages/ui/src/components/evaluation/FeedbackAnalyzeButton.vue)
- [packages/ui/src/components/evaluation/FocusAnalyzeButton.vue](packages/ui/src/components/evaluation/FocusAnalyzeButton.vue)
- [packages/ui/src/components/media/safe-preview-toolbar.ts](packages/ui/src/components/media/safe-preview-toolbar.ts)
- [packages/ui/src/i18n/locales/en-US/core.ts](packages/ui/src/i18n/locales/en-US/core.ts)
- [packages/ui/src/i18n/locales/zh-CN/core.ts](packages/ui/src/i18n/locales/zh-CN/core.ts)
- [packages/ui/src/i18n/locales/zh-TW/core.ts](packages/ui/src/i18n/locales/zh-TW/core.ts)
- [packages/ui/src/utils/html-preview.ts](packages/ui/src/utils/html-preview.ts)
- [packages/ui/src/utils/markdown-output-client.ts](packages/ui/src/utils/markdown-output-client.ts)
- [packages/ui/src/utils/markdown-output-limits.ts](packages/ui/src/utils/markdown-output-limits.ts)
- [packages/ui/src/utils/markdown-output.ts](packages/ui/src/utils/markdown-output.ts)
- [packages/ui/src/utils/markdown-output.worker.ts](packages/ui/src/utils/markdown-output.worker.ts)
- [packages/ui/tests/unit/components/MarkdownRenderer.inline-html.spec.ts](packages/ui/tests/unit/components/MarkdownRenderer.inline-html.spec.ts)
- [packages/ui/tests/unit/components/OutputDisplayCore.copy-open.spec.ts](packages/ui/tests/unit/components/OutputDisplayCore.copy-open.spec.ts)
- [packages/ui/tests/unit/image/app-preview-image-adoption.spec.ts](packages/ui/tests/unit/image/app-preview-image-adoption.spec.ts)
- [packages/ui/tests/unit/image/safe-preview-toolbar.spec.ts](packages/ui/tests/unit/image/safe-preview-toolbar.spec.ts)
- [packages/ui/tests/unit/support/markdown-worker.ts](packages/ui/tests/unit/support/markdown-worker.ts)
- [packages/ui/tests/unit/utils/html-preview.spec.ts](packages/ui/tests/unit/utils/html-preview.spec.ts)
- [packages/ui/tests/unit/utils/markdown-output-client.spec.ts](packages/ui/tests/unit/utils/markdown-output-client.spec.ts)
- [tests/e2e/regression/html-preview.spec.ts](tests/e2e/regression/html-preview.spec.ts)
- [tests/e2e/regression/output-architecture.spec.ts](tests/e2e/regression/output-architecture.spec.ts)

</details>



This page documents the content display and rendering architecture in the `@prompt-optimizer/ui` package. It covers the component hierarchy (`OutputDisplay`, `OutputDisplayCore`, `OutputDisplayFullscreen`), the underlying output document model and projection pipeline, view mode state machines, markdown and XML rendering engines with web workers, the secure HTML preview sandbox, tool call visualization, media preview components, and interaction handlers.

---

## 1. Component Architecture & Hierarchy

The display subsystem utilizes a nested component structure to isolate layout wrappers, core rendering logic, and modal presentations.

Title: "Display Component Hierarchy Bridging Workspace Output to Code Entities"
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        WS["WorkspaceOutputPanel"]
        FS["FullscreenWorkspaceReview"]
    end

    subgraph "Code_Entity_Space [packages/ui/src/components/]"
        OD["OutputDisplay.vue"]
        ODC["OutputDisplayCore.vue"]
        ODF["OutputDisplayFullscreen.vue"]
        FD["FullscreenDialog.vue"]
    end

    WS --> OD
    OD --> ODC
    OD --> ODF
    ODF --> FD
    ODF --> ODC
```
Sources: [packages/ui/src/components/OutputDisplay.vue:1-52](), [packages/ui/src/components/OutputDisplayCore.vue:1-16](), [packages/ui/src/components/OutputDisplayFullscreen.vue:1-37](), [packages/ui/src/components/FullscreenDialog.vue:1-17]()

### Component Responsibilities

| Component | File Path | Primary Responsibility |
|-----------|-----------|------------------------|
| `OutputDisplay` | `packages/ui/src/components/OutputDisplay.vue` [packages/ui/src/components/OutputDisplay.vue:1-52]() | Maps boolean configuration props (`enableCopy`, `enableFullscreen`, etc.) to an `enabledActions` array and coordinates fullscreen modal visibility (`isShowingFullscreen`) [packages/ui/src/components/OutputDisplay.vue:115-148](). |
| `OutputDisplayCore` | `packages/ui/src/components/OutputDisplayCore.vue` [packages/ui/src/components/OutputDisplayCore.vue:1-16]() | Manages view mode states (`render`, `source`, `diff`), toolbars, reasoning collapsible panels, and content rendering delegation. |
| `OutputDisplayFullscreen` | `packages/ui/src/components/OutputDisplayFullscreen.vue` [packages/ui/src/components/OutputDisplayFullscreen.vue:1-37]() | Wraps `OutputDisplayCore` within `FullscreenDialog.vue` to provide an immersive workspace review with secondary slot content [packages/ui/src/components/OutputDisplayFullscreen.vue:2-36](). |

Sources: [packages/ui/src/components/OutputDisplay.vue:1-52](), [packages/ui/src/components/OutputDisplayCore.vue:1-16](), [packages/ui/src/components/OutputDisplayFullscreen.vue:1-37](), [packages/ui/src/components/FullscreenDialog.vue:1-17]()

---

## 2. Output Pipeline and Document Model

To handle concurrent generation and long text responses without blocking the main UI thread, the application implements a dedicated output document model and projection pipeline [docs/architecture/output-pipeline.md:1-17]().

Title: "Output Pipeline and Projection Model Bridging Stream to Document"
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        LLM["LLMStreamResponse"]
    end

    subgraph "Code_Entity_Space [packages/ui/src/]"
        ODOC["OutputDocument"]
        CM["CodeMirror Text Tree"]
        Q["Projection Queue (32ms)"]
        MR["MarkdownRenderer.vue"]
    end

    LLM --> ODOC
    ODOC --> CM
    CM --> Q
    Q --> MR
```
Sources: [docs/architecture/output-pipeline.md:3-17]()

### Implementation Mechanics
- **`OutputDocument` & CodeMirror `Text` Tree**: Model increments first enter an `OutputDocument` rather than rewriting Vue/Pinia reactive strings on every token. It uses a CodeMirror `Text` tree, temporarily buffering up to 4,096 characters or 256 increments before merging, while retaining main text, reasoning tokens, and line breaks [docs/architecture/output-pipeline.md:5-9]().
- **Projection Queue**: A page-wide projection queue requests a frame every 32 ms, updating at most two views or consuming 4 ms per batch. Inactive or background views do not continuously repaint [docs/architecture/output-pipeline.md:10-13]().
- **Resource Boundaries**: Strict budgets apply to outputs, including a 1 MiB workspace contract, 8 MiB total estimated memory for active document texts, and capped queue tasks for the Markdown/comparison web worker [docs/architecture/output-pipeline.md:29-40]().

Sources: [docs/architecture/output-pipeline.md:1-52]()

---

## 3. View Mode State Machine and Editing

`OutputDisplayCore` maintains an internal view mode state (`internalViewMode`) that governs how prompts and outputs are presented to the user [packages/ui/src/components/OutputDisplayCore.vue:20-57]().

Title: "View Mode Transitions and Rendering State Machine"
```mermaid
stateDiagram-v2
    [*] --> render
    
    render --> source: "ClickSourceButton"
    render --> diff: "ClickCompareButton"
    
    source --> render: "ClickRenderButton"
    source --> diff: "ClickCompareButton"
    
    diff --> render: "ClickRenderButton"
    diff --> source: "ClickSourceButton"
    
    state render {
        [*] --> MarkdownRenderer
        MarkdownRenderer --> XmlRenderer: "ValidXMLDetected"
    }

    state source {
        [*] --> VariableAwareInput: "ProMode"
        [*] --> NInput: "BasicMode"
    }

    state diff {
        [*] --> TextDiffUI
    }
```
Sources: [packages/ui/src/components/OutputDisplayCore.vue:20-57]()

- **Render Mode**: Renders formatted text via `MarkdownRenderer.vue` or structured output via `XmlRenderer` depending on content validity and schema.
- **Source Mode**: Permits raw text manipulation. In Pro mode, it binds to `VariableAwareInput` for variable detection and highlighting; in Basic mode, it uses standard `NInput`. Editing is restricted when `streaming` is active or `mode === 'readonly'`.
- **Diff Mode**: Utilizes `TextDiffUI` for side-by-side comparison between `originalContent` and updated `content` [packages/ui/src/components/OutputDisplayCore.vue:47-56]().

Sources: [packages/ui/src/components/OutputDisplayCore.vue:1-16]()

---

## 4. Markdown, XML Rendering Systems, and Workers

The rendering layer converts raw string outputs into styled HTML using an off-main-thread worker and robust sanitization.

Title: "Markdown Worker Rendering Pipeline"
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        RawContent["Raw Markdown Content"]
    end

    subgraph "Code_Entity_Space [packages/ui/src/]"
        Client["markdown-output-client.ts"]
        Worker["markdown-output.worker.ts"]
        DOMPurify["DOMPurify Sanitizer"]
        Container["markdown-content Container"]
    end

    RawContent --> Client
    Client --> Worker
    Worker --> DOMPurify
    DOMPurify --> Container
```
Sources: [packages/ui/src/components/MarkdownRenderer.vue:25-108](), [docs/architecture/output-pipeline.md:35-44]()

### Implementation Mechanics
- **`MarkdownRenderer.vue` & Worker**: Relies on `createMarkdownOutputClient` to delegate heavy parsing tasks to `markdown-output.worker.ts` [packages/ui/src/components/MarkdownRenderer.vue:25-108](). 
- **Code Highlighting and Wrapping**: Automatically wraps `<pre>` code blocks inside `.pre-wrapper` containers with `.code-language-label` elements [packages/ui/src/components/MarkdownRenderer.vue:54-64]().
- **Sanitization**: Employs `DOMPurify` to scrub parsed HTML strings, preventing cross-site scripting (XSS) attacks [packages/ui/src/components/MarkdownRenderer.vue:53](). Html preview slots are dynamically teleported into designated container positions [packages/ui/src/components/MarkdownRenderer.vue:12-14]().

Sources: [packages/ui/src/components/MarkdownRenderer.vue:1-111](), [docs/architecture/output-pipeline.md:35-44]()

---

## 5. HTML Preview Sandbox

The application supports interactive HTML blocks embedded directly within Markdown results [docs/architecture/output-pipeline.md:41-47]().

- **Iframe Isolation**: HTML previews run inside sandboxed native `iframe` elements (`HtmlPreview.vue`) [packages/ui/src/components/HtmlPreview.vue:3-14](). Depending on the host environment injected via `HTML_PREVIEW_HOST_KEY`, the preview uses direct `srcdoc` evaluation or extension-hosted sandbox documents [packages/ui/src/components/HtmlPreview.vue:21-27]().
- **Security Policy**: Isolation protects the host application document and restricts permissions while permitting network requests subject to browser CORS rules [docs/architecture/output-pipeline.md:46-50](). In the browser extension build, strict Content Security Policies block inline scripts, utilizing sandboxed host pages to isolate worker execution from the main extension background [docs/architecture/output-pipeline.md:139-147]().

Sources: [packages/ui/src/components/HtmlPreview.vue:1-63](), [docs/architecture/output-pipeline.md:39-50]()

---

## 6. Reasoning Panels, Tool Calls, and Streaming

Modern reasoning models produce discrete thinking phases alongside final responses.

- **Reasoning Display**: Handled through an `NCollapse` component containing an `NCollapseItem` labeled `"Reasoning"` [packages/ui/src/components/OutputDisplayCore.vue:157-164]().
- **Streaming State**: While reasoning tokens stream, an `NSpin` loader accompanies a `"Generating"` status indicator [packages/ui/src/components/OutputDisplayCore.vue:165-166](). Active streams can be interrupted via the `liveDocument.interrupt()` control handle [packages/ui/src/components/OutputDisplayCore.vue:134-138]().
- **Tool Calls**: Structured tool invocations, function arguments, and execution outputs are visualized via dedicated components within conversational workspaces.

Sources: [packages/ui/src/components/OutputDisplayCore.vue:1-166]()

---

## 7. Media Preview and Image Components

Image-based workspaces and snapshot previews leverage specialized media components and toolbars.

- **Safe Preview Toolbar (`safe-preview-toolbar.ts`)**: Injects customized download controls into Naive UI's image preview modal by querying elements matching the `n-image-preview` class prefix [packages/ui/src/components/media/safe-preview-toolbar.ts:66-123]().
- **App Preview Image**: `AppPreviewImage` wrappers enforce safe asset rendering and fallback handling across media galleries.

Sources: [packages/ui/src/components/media/safe-preview-toolbar.ts:66-123]()

---

## 8. Content Interaction and Utility Actions

The display system provides rich interaction hooks for exporting, copying, and persisting prompt assets.

- **Copy and Open System**: `OutputDisplayCore` implements a split-button copy mechanism that copies output text to the clipboard and optionally opens external AI platforms in a new tab [packages/ui/tests/unit/components/OutputDisplayCore.copy-open.spec.ts:188-197](). Platform selections persist in `sessionStorage` per route [packages/ui/tests/unit/components/OutputDisplayCore.copy-open.spec.ts:168]().
- **Desktop Shell Integration**: When executing inside an Electron context, external navigation routes through `window.electronAPI.shell.openExternal` rather than `window.open` [packages/ui/tests/unit/components/OutputDisplayCore.copy-open.spec.ts:170-175]().

Sources: [packages/ui/src/components/OutputDisplayCore.vue:1-16](), [packages/ui/tests/unit/components/OutputDisplayCore.copy-open.spec.ts:161-236]()

---

# Page: Test Panels and Multi-Column Testing

# Test Panels and Multi-Column Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/workspace/test-config-compact/validation.md](docs/workspace/test-config-compact/validation.md)
- [packages/ui/src/components/TestAreaPanel.vue](packages/ui/src/components/TestAreaPanel.vue)
- [packages/ui/src/components/TestControlBar.vue](packages/ui/src/components/TestControlBar.vue)
- [packages/ui/src/components/TestPanelVersionSelect.vue](packages/ui/src/components/TestPanelVersionSelect.vue)
- [packages/ui/src/components/TestVariantConfig.vue](packages/ui/src/components/TestVariantConfig.vue)
- [packages/ui/src/components/TextModelQuickSwitch.vue](packages/ui/src/components/TextModelQuickSwitch.vue)
- [packages/ui/src/components/context-mode/ContextUserTestPanel.vue](packages/ui/src/components/context-mode/ContextUserTestPanel.vue)
- [packages/ui/src/components/context-mode/ConversationTestPanel.vue](packages/ui/src/components/context-mode/ConversationTestPanel.vue)
- [packages/ui/src/components/evaluation/CompareRoleConfigDialog.vue](packages/ui/src/components/evaluation/CompareRoleConfigDialog.vue)
- [packages/ui/src/components/evaluation/CompareRoleSummary.vue](packages/ui/src/components/evaluation/CompareRoleSummary.vue)
- [packages/ui/src/components/evaluation/EvaluationHoverCard.vue](packages/ui/src/components/evaluation/EvaluationHoverCard.vue)
- [packages/ui/src/components/evaluation/EvaluationPanel.vue](packages/ui/src/components/evaluation/EvaluationPanel.vue)
- [packages/ui/src/components/evaluation/EvaluationScoreBadge.vue](packages/ui/src/components/evaluation/EvaluationScoreBadge.vue)
- [packages/ui/src/components/evaluation/InlineDiff.vue](packages/ui/src/components/evaluation/InlineDiff.vue)
- [packages/ui/src/composables/variable/index.ts](packages/ui/src/composables/variable/index.ts)
- [packages/ui/src/composables/variable/useTestVariableManager.ts](packages/ui/src/composables/variable/useTestVariableManager.ts)
- [packages/ui/src/composables/variable/useVariableAwareInputBridge.ts](packages/ui/src/composables/variable/useVariableAwareInputBridge.ts)
- [packages/ui/src/composables/workspaces/useTestSourcePreview.ts](packages/ui/src/composables/workspaces/useTestSourcePreview.ts)
- [packages/ui/src/i18n/locales/en-US/testing.ts](packages/ui/src/i18n/locales/en-US/testing.ts)
- [packages/ui/src/i18n/locales/zh-CN/testing.ts](packages/ui/src/i18n/locales/zh-CN/testing.ts)
- [packages/ui/src/i18n/locales/zh-TW/testing.ts](packages/ui/src/i18n/locales/zh-TW/testing.ts)
- [packages/ui/tests/unit/components/EvaluationPanel.spec.ts](packages/ui/tests/unit/components/EvaluationPanel.spec.ts)
- [packages/ui/tests/unit/components/EvaluationScoreBadge.spec.ts](packages/ui/tests/unit/components/EvaluationScoreBadge.spec.ts)
- [packages/ui/tests/unit/components/TextModelQuickSwitch.spec.ts](packages/ui/tests/unit/components/TextModelQuickSwitch.spec.ts)
- [packages/ui/tests/unit/composables/compareEvaluation.spec.ts](packages/ui/tests/unit/composables/compareEvaluation.spec.ts)
- [packages/ui/tests/unit/composables/useTestSourcePreview.spec.ts](packages/ui/tests/unit/composables/useTestSourcePreview.spec.ts)
- [packages/ui/tests/unit/composables/useTestVariableManager.renameVariable.spec.ts](packages/ui/tests/unit/composables/useTestVariableManager.renameVariable.spec.ts)

</details>



## Purpose and Scope

This document details the test panel architecture and multi-column testing infrastructure used across workspace implementations in the Prompt Optimizer UI (`@prompt-optimizer/ui`). Test panels provide the runtime interface for validating prompt performance against Language Learning Models (LLMs), rendering results, executing tool calls, and managing evaluation badges. Multi-column testing enables concurrent A/B/C/D evaluation using distinct model instances and prompt versions.

Sources: [packages/ui/src/components/TestAreaPanel.vue:1-130](), [packages/ui/src/components/context-mode/ContextUserTestPanel.vue:1-89](), [packages/ui/src/components/context-mode/ConversationTestPanel.vue:1-122]()

---

## Test Panel Types and Architecture

The application implements three primary test panel components tailored to specific workspace execution modes:

| Panel Component | Primary Target Workspace | Core Capabilities | Render Modes |
|-----------------|--------------------------|-------------------|--------------|
| `TestAreaPanel` | Basic System / User | Single test execution, compare mode, tool call displays, multimodal image attachments | `full` |
| `ConversationTestPanel` | Pro Context System | Multi-turn conversation message streams, tool call outputs | `full`, `variables-only` |
| `ContextUserTestPanel` | Pro Context User | Variable-centric testing, smart variable value generation | `full`, `variables-only` |

Sources: [packages/ui/src/components/TestAreaPanel.vue:1-160](), [packages/ui/src/components/context-mode/ConversationTestPanel.vue:1-156](), [packages/ui/src/components/context-mode/ContextUserTestPanel.vue:1-112]()

### Panel Rendering Modes

Test panels accept a `mode` prop to control structural layout delegation:

- **`full`**: Renders the complete panel UI, including the `TestControlBar`, variable panels, and `TestResultSection`. [packages/ui/src/components/context-mode/ContextUserTestPanel.vue:11-81](), [packages/ui/src/components/context-mode/ConversationTestPanel.vue:8-121]()
- **`variables-only`**: Renders solely the `TemporaryVariablesPanel`, allowing parent workspaces to compose multi-column variant test decks directly. [packages/ui/src/components/context-mode/ContextUserTestPanel.vue:3-8](), [packages/ui/src/components/context-mode/ConversationTestPanel.vue:3-5]()

```mermaid
graph TB
    subgraph "NaturalLanguageSpace:FullModePanel"
        A["TestAreaPanel / ConversationTestPanel"] --> B["TemporaryVariablesPanel"]
        B --> C["TestControlBar"]
        C --> D["TestResultSection"]
    end

    subgraph "CodeEntitySpace:ComponentComposing"
        E["ContextUserWorkspace.vue"] --> F["ContextUserTestPanel.vue (mode='variables-only')"]
        E --> G["TestVariantConfig.vue"]
    end
```

**Diagram: Test Panel Architecture and Component Mapping**

Sources: [packages/ui/src/components/context-mode/ContextUserTestPanel.vue:1-90](), [packages/ui/src/components/TestAreaPanel.vue:1-45]()

---

## Multi-Column Testing Architecture and Variant Configuration

Multi-column testing permits running prompt tests simultaneously across multiple isolated columns (variants). Each variant encapsulates an independent configuration combining a prompt version and an LLM model instance.

### Variant Configuration Components

Columns are managed using `TestVariantConfig` and `TestPanelVersionSelect`, which expose version selectors, run triggers, and model selectors [packages/ui/src/components/TestVariantConfig.vue:1-28]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace:MultiColumnExecution"
        U["User Configuration"] --> V["TestVariantConfig.vue"]
    end

    subgraph "CodeEntitySpace:VariantBindings"
        V --> W["TestPanelVersionSelect.vue"]
        V --> X["TextModelSelector.vue"]
        W --> Y["useTestSourcePreview.ts"]
        X --> Z["TextModelQuickSwitch.vue"]
    end
```

**Diagram: Multi-Column Variant Configuration Flow**

Sources: [packages/ui/src/components/TestVariantConfig.vue:1-30](), [packages/ui/src/components/TestPanelVersionSelect.vue:1-47](), [packages/ui/src/components/TextModelQuickSwitch.vue:1-35]()

### Variant Identification Constants

Variants use explicit string constants to distinguish between baseline, candidate, and single-test execution channels [packages/ui/src/composables/prompt/testVariantState.ts:1-26]().

| Constant Identifier | String Value | Role / Context |
|---------------------|--------------|----------------|
| `COMPARE_BASELINE_VARIANT_ID` | `"baseline"` | Baseline variant (Variant A in comparison mode) |
| `COMPARE_CANDIDATE_VARIANT_ID` | `"candidate"` | Candidate variant (Variant B in comparison mode) |
| `SINGLE_TEST_VARIANT_ID` | `"single"` | Single column testing mode |

Sources: [packages/ui/src/composables/prompt/testVariantState.ts:1-26]()

---

## Staleness Detection System

The system evaluates configuration freshness using fingerprinting metadata stored alongside `AdvancedTestResult` objects. If model parameters, system prompts, or iteration targets change post-test, the UI flags the result as stale (`stale: true`), alerting users via banners or badges (`EvaluationPanel.vue`, `EvaluationHoverCard.vue`) [packages/ui/src/components/evaluation/EvaluationPanel.vue:40-48]().

Sources: [packages/ui/src/components/evaluation/EvaluationPanel.vue:40-48]()

---

## Test Execution Flow and Service Coordination

When a user triggers an execution via `TestControlBar`, the workspace resolves runtime variables through `useTestVariableManager` and invokes the underlying prompt or LLM service stream [packages/ui/src/components/TestAreaPanel.vue:20-33](), [packages/ui/src/composables/variable/useTestVariableManager.ts:75-87]().

Sources: [packages/ui/src/components/TestAreaPanel.vue:20-33](), [packages/ui/src/composables/variable/useTestVariableManager.ts:75-87]()

---

## Variable Sharing Across Variants

The `TemporaryVariablesPanel` exposes a session-scoped form distributing variable values across all concurrent test variants [packages/ui/src/components/context-mode/ContextUserTestPanel.vue:3-8]().

### Precedence Hierarchy

Variable resolution is coordinated by `useTestVariableManager`, enforcing the following precedence order [packages/ui/src/composables/variable/useTestVariableManager.ts:75-87]():
1. **Predefined Variables**: Highest precedence (system/builtin variables) [packages/ui/src/composables/variable/useTestVariableManager.ts:85-85]().
2. **Temporary Variables**: Mid precedence (session overrides) [packages/ui/src/composables/variable/useTestVariableManager.ts:84-84]().
3. **Global Variables**: Lowest precedence (persistent storage) [packages/ui/src/composables/variable/useTestVariableManager.ts:83-83]().

Sources: [packages/ui/src/composables/variable/useTestVariableManager.ts:75-87]()

---

## Smart Variable Value Generation

Context User mode integrates AI-driven variable value suggestions via `useSmartVariableValueGeneration` [packages/ui/src/components/context-mode/ContextUserTestPanel.vue:105-105](). Unfilled or empty variables trigger contextual generation tasks through the designated evaluation model, displaying results inside a `VariableValuePreviewDialog` prior to batch application [packages/ui/src/components/context-mode/ContextUserTestPanel.vue:85-89]().

Sources: [packages/ui/src/components/context-mode/ContextUserTestPanel.vue:85-89](), [packages/ui/src/components/context-mode/ContextUserTestPanel.vue:105-105]()

---

## Evaluation Integration and Scoring Badges

Test result sections embed scoring metrics (0-100) and qualitative levels (poor, fair, good, excellent) [packages/ui/src/components/context-mode/ContextUserTestPanel.vue:53-60](). 

- **Score Badge**: Renders numeric scores using `EvaluationScoreBadge`, translating thresholds into specific CSS style levels [packages/ui/src/components/evaluation/EvaluationScoreBadge.vue:1-61]().
- **Improvement Actions**: Suggestion patches can be applied directly to prompts via `apply-improvement` or `apply-patch` events [packages/ui/src/components/context-mode/ContextUserTestPanel.vue:66-67]().
- **Interactive Hover Cards**: Hovering over badges displays an `EvaluationHoverCard` containing detailed evaluation breakdowns, comparison metrics, and feedback submission forms [packages/ui/src/components/evaluation/EvaluationHoverCard.vue:1-38]().

Sources: [packages/ui/src/components/context-mode/ContextUserTestPanel.vue:53-67](), [packages/ui/src/components/evaluation/EvaluationScoreBadge.vue:1-61](), [packages/ui/src/components/evaluation/EvaluationHoverCard.vue:1-38]()

---

# Page: Composables and Reusable Logic

# Composables and Reusable Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/composables/app/useAppFavorite.ts](packages/ui/src/composables/app/useAppFavorite.ts)
- [packages/ui/src/composables/app/useAppHistoryRestore.ts](packages/ui/src/composables/app/useAppHistoryRestore.ts)
- [packages/ui/src/composables/index.ts](packages/ui/src/composables/index.ts)
- [packages/ui/src/composables/workspaces/useWorkspaceModelSelection.ts](packages/ui/src/composables/workspaces/useWorkspaceModelSelection.ts)
- [packages/ui/src/composables/workspaces/useWorkspaceTextModelSelection.ts](packages/ui/src/composables/workspaces/useWorkspaceTextModelSelection.ts)
- [packages/ui/tests/unit/composables/useAppFavorite.spec.ts](packages/ui/tests/unit/composables/useAppFavorite.spec.ts)
- [packages/ui/tests/unit/composables/useAppHistoryRestore.spec.ts](packages/ui/tests/unit/composables/useAppHistoryRestore.spec.ts)
- [packages/ui/tests/unit/composables/workspaceModelSelection.spec.ts](packages/ui/tests/unit/composables/workspaceModelSelection.spec.ts)

</details>



This page documents the Vue 3 composable functions that encapsulate reusable business logic across workspace components in the `@prompt-optimizer/ui` package. Composables provide stateful logic, side effects management, and cross-column coordination using Vue's Composition API and dependency injection, binding UI components to core services defined in `AppServices` [packages/ui/src/types/services.ts:29-59]().

---

## Composable Architecture Overview

The composable system is organized into functional categories that separate concerns and enable selective code reuse. Each composable follows Vue 3 Composition API patterns, returning reactive state, computed properties, and methods, while leveraging dependency injection to access services like `PromptService`, `ModelManager`, and `EvaluationService` [packages/ui/src/types/services.ts:29-59]().

Title: "UI Composable Ecosystem"
```mermaid
graph TB
    subgraph "WorkspaceComponents" ["WorkspaceComponents"]
        BasicWorkspace["BasicSystemWorkspace<br/>BasicUserWorkspace"]
        ProWorkspace["ContextSystemWorkspace<br/>ContextUserWorkspace"]
        ImageWorkspace["ImageText2ImageWorkspace<br/>ImageImage2ImageWorkspace<br/>ImageMultiImageWorkspace"]
    end
    
    subgraph "ComposableCategories" ["ComposableCategories"]
        PromptComposables["PromptOptimization<br/>━━━━━━━━━━━━━━━<br/>• useBasicWorkspaceLogic<br/>• useConversationOptimization<br/>• useContextUserOptimization"]
        
        WorkspaceSelectionComposables["WorkspaceModelSelection<br/>━━━━━━━━━━━━━━━<br/>• useWorkspaceModelSelection<br/>• useWorkspaceTextModelSelection"]
        
        EvaluationComposables["EvaluationContext<br/>━━━━━━━━━━━━━━━<br/>• useEvaluation<br/>• useEvaluationHandler"]
        
        ModelComposables["ModelManagement<br/>━━━━━━━━━━━━━━━<br/>• useTextModelManager<br/>• useImageModelManager<br/>• useFunctionModelManager"]

        AppComposables["App-level Logic<br/>━━━━━━━━━━━━━━━<br/>• useAppFavorite<br/>• useAppHistoryRestore"]
    end
    
    subgraph "SessionStores" ["SessionStores"]
        SessionStoresList["useBasicSystemSession<br/>useProMultiMessageSession<br/>useProVariableSession<br/>useImageText2ImageSession"]
    end
    
    subgraph "CoreServices" ["CoreServices"]
        Services["AppServices<br/>━━━━━━━━━━━━━━━<br/>• PromptService<br/>• LLMService<br/>• EvaluationService<br/>• HistoryManager<br/>• ModelManager<br/>• FavoriteManager"]
    end
    
    BasicWorkspace -->|uses| PromptComposables
    ProWorkspace -->|uses| WorkspaceSelectionComposables
    ImageWorkspace -->|uses| WorkspaceSelectionComposables
    ProWorkspace -->|uses| EvaluationComposables
    ImageWorkspace -->|uses| ModelComposables
    
    BasicWorkspace -->|persists via| SessionStoresList
    ProWorkspace -->|persists via| SessionStoresList
    ImageWorkspace -->|persists via| SessionStoresList
    
    PromptComposables -.calls.-> Services
    WorkspaceSelectionComposables -.calls.-> Services
    EvaluationComposables -.calls.-> Services
    ModelComposables -.calls.-> Services
    AppComposables -.calls.-> Services
```

Sources: [packages/ui/src/composables/index.ts:1-38](), [packages/ui/src/composables/prompt/useEvaluationHandler.ts:10-60](), [packages/ui/src/composables/workspaces/useWorkspaceModelSelection.ts:1-31](), [packages/ui/src/composables/app/useAppFavorite.ts:1-23](), [packages/ui/src/composables/app/useAppHistoryRestore.ts:1-24]()

---

## Model Management and Workspace Selection Composables

These composables manage the configuration, validation, and testing of AI models by wrapping core managers such as `ModelManager`, `ImageModelManager`, and workspace-specific model selection bindings.

### useTextModelManager, useImageModelManager & useModelManager
- **useTextModelManager**: Encapsulates form management, provider selection, model IDs, connection string validation, and CORS-restricted provider handling in web environments.
- **useImageModelManager**: Tracks capabilities like `text2image`, `image2image`, and resolution constraints for dynamic UI rendering.
- **useModelManager**: Coordinates model CRUD operations, auto-enablement, and settings synchronization across text and image provider configurations.

### useFunctionModelManager
Specialized composable managing utility models for internal application features like prompt evaluation and image recognition [packages/ui/src/composables/model/useFunctionModelManager.ts:1-5]().
- **Global Singleton**: Implements a singleton pattern ensuring consistent evaluation and recognition settings across components [packages/ui/src/composables/model/useFunctionModelManager.ts:46-52]().
- **Effective Model Resolution**: Computes `effectiveEvaluationModel` by prioritizing user-configured evaluation settings, falling back to runtime global optimize model keys, and persisting fallbacks via preferences [packages/ui/src/composables/model/useFunctionModelManager.ts:1-52]().
- **Image Recognition**: Exposes effective recognition models for multimodal extraction pipelines [packages/ui/src/composables/model/useFunctionModelManager.ts:1-52]().

### useWorkspaceModelSelection & useWorkspaceTextModelSelection
- **useWorkspaceModelSelection**: Generic workspace model selection for Pro and context workspaces [packages/ui/src/composables/workspaces/useWorkspaceModelSelection.ts:28-31](). It reads and writes `selectedOptimizeModelKey` and `selectedTestModelKey` directly to session stores, automatically handles fallback to the first available enabled model, and includes race condition token guards (`refreshModelToken`) during model list refreshes [packages/ui/src/composables/workspaces/useWorkspaceModelSelection.ts:36-125]().
- **useWorkspaceTextModelSelection**: Tailored text model selection for Image mode session stores (`selectedTextModelKey`) with automated session fallback and token-based race condition protection [packages/ui/src/composables/workspaces/useWorkspaceTextModelSelection.ts:25-93]().

Sources: [packages/ui/src/composables/model/useFunctionModelManager.ts:1-52](), [packages/ui/src/composables/workspaces/useWorkspaceModelSelection.ts:1-145](), [packages/ui/src/composables/workspaces/useWorkspaceTextModelSelection.ts:1-94](), [packages/ui/tests/unit/composables/workspaceModelSelection.spec.ts:1-95]()

---

## History and Prompt Management Composables

### usePromptHistory
Manages prompt version tracking, history chains, and record ancestry across optimization iterations.
- **Chain Integration**: Coordinates with `HistoryManager` in the core layer to persist optimization records and retrieve version trees.
- **Rollback and Branching**: Exposes reactive methods to switch active prompt versions, revert to previous iterations, or branch new optimization paths.

### useAppHistoryRestore
This composable handles the intelligent restoration of application state from historical records [packages/ui/src/composables/app/useAppHistoryRestore.ts:1-98]().
- **Mode Switching**: Automatically switches the application's function mode and sub-mode based on the type of the historical record [packages/ui/src/composables/app/useAppHistoryRestore.ts:130-168]().
- **State Restoration**: Restores session snapshots, message-level optimization states, and asset bindings to the appropriate workspace [packages/ui/src/composables/app/useAppHistoryRestore.ts:171-187]().
- **Persistence**: Ensures that the restored session is persisted after the history restore operation completes [packages/ui/src/composables/app/useAppHistoryRestore.ts:116-125]().

Sources: [packages/ui/src/composables/app/useAppHistoryRestore.ts:1-98](), [packages/ui/tests/unit/composables/useAppHistoryRestore.spec.ts:1-204]()

---

## Evaluation and Analysis Composables

### useEvaluationHandler
A high-level orchestrator for prompt evaluation, scoring, and analysis within active workspaces [packages/ui/src/composables/prompt/useEvaluationHandler.ts:10-60]().
- **Context Construction**: Transforms workspace state into structured evaluation content blocks, processing variable design contexts and conversation design contexts.
- **Improvement Application**: Exposes factory methods like handlers to feed AI suggestions back into prompt modification workflows.
- **Rewrite Integration**: Builds rewrite payloads from evaluation results to guide iterative prompt improvements.

### useEvaluation
Wraps underlying evaluation services to manage streaming scoring responses.
- **Score Mapping**: Maps numeric scores (0-100) to qualitative score level categories.
- **Per-Variant State**: Maintains isolated evaluation state maps per `variantId` to support multi-column test variant comparisons.

Sources: [packages/ui/src/composables/prompt/useEvaluationHandler.ts:10-60]()

---

## Application-Level Composables

### useAppFavorite
This composable manages application-level favorite prompt functionality [packages/ui/src/composables/app/useAppFavorite.ts:1-23]().
- **Save Favorite**: Handles saving prompt content, original content, and candidate source assets, including prefilling metadata like function mode, optimization mode, and reproducibility drafts [packages/ui/src/composables/app/useAppFavorite.ts:55-71]().
- **Use Favorite**: Provides logic for applying a favorite item to the current workspace, intelligently switching modes and sub-modes as needed, and applying reproducibility examples [packages/ui/src/composables/app/useAppFavorite.ts:178-181]().
- **Asset Binding**: Binds the current session to the favorite saved from the workspace, ensuring traceability [packages/ui/tests/unit/composables/useAppFavorite.spec.ts:92-146]().

Sources: [packages/ui/src/composables/app/useAppFavorite.ts:1-192](), [packages/ui/tests/unit/composables/useAppFavorite.spec.ts:1-200]()

---

## Dependency Injection Patterns in Composables

The UI layer accesses core services via Vue's provide/inject mechanism or through Pinia plugin bindings.
- **Service Injection**: Composables accept `services: Ref<AppServices | null>` or resolve them from the application container.
- **Reactivity Guards**: All composables safely handle uninitialized services or asynchronous service mounting during early boot phases, as demonstrated in `useWorkspaceModelSelection` where service watch handlers trigger automatic model list refreshing upon availability [packages/ui/src/composables/workspaces/useWorkspaceModelSelection.ts:129-136]().

Sources: [packages/ui/src/composables/workspaces/useWorkspaceModelSelection.ts:129-136]()

---

## Natural Language Space to Code Entity Space Bridges

Title: "Workspace Logic Entity Association"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Optim[""Optimize my prompt""]
        Eval[""Score this result""]
        ModelSel[""Select workspace model""]
        SaveFav[""Save current prompt as favorite""]
        RestoreHist[""Restore from history""]
    end

    subgraph "CodeEntitySpace"
        Logic_Eval[""useEvaluationHandler<br/>(useEvaluationHandler.ts)""]
        Logic_Model[""useWorkspaceModelSelection<br/>(useWorkspaceModelSelection.ts)""]
        Logic_Fav[""useAppFavorite<br/>(useAppFavorite.ts)""]
        Logic_Hist[""useAppHistoryRestore<br/>(useAppHistoryRestore.ts)""]
        
        Service_Prompt[""PromptService<br/>(@prompt-optimizer/core)""]
        Service_Eval[""EvaluationService<br/>(@prompt-optimizer/core)""]
        Service_Model[""ModelManager<br/>(@prompt-optimizer/core)""]
        Service_Fav[""FavoriteManager<br/>(@prompt-optimizer/core)""]
        Service_Hist[""HistoryManager<br/>(@prompt-optimizer/core)""]
    end

    Eval --> Logic_Eval
    ModelSel --> Logic_Model
    SaveFav --> Logic_Fav
    RestoreHist --> Logic_Hist
    
    Logic_Eval --> Service_Eval
    Logic_Model --> Service_Model
    Logic_Fav --> Service_Fav
    Logic_Hist --> Service_Hist
```

Sources: [packages/ui/src/composables/workspaces/useWorkspaceModelSelection.ts:28-144](), [packages/ui/src/composables/prompt/useEvaluationHandler.ts:10-60](), [packages/ui/src/composables/app/useAppFavorite.ts:1-192](), [packages/ui/src/composables/app/useAppHistoryRestore.ts:1-98]()

Title: "Evaluation Pipeline Entity Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Request[""Run prompt evaluation and check quality""]
    end

    subgraph "CodeEntitySpace"
        UI_Handler[""useEvaluationHandler<br/>(useEvaluationHandler.ts)""]
        Svc_Eval[""EvaluationService<br/>(@prompt-optimizer/core)""]
    end

    NL_Request --> UI_Handler
    UI_Handler --> Svc_Eval
```

Sources: [packages/ui/src/composables/prompt/useEvaluationHandler.ts:10-60]()

---

## Key Composable Registry

| Composable | Category | Primary Purpose | File Pointer |
|------------|----------|----------------|--------------|
| `useWorkspaceModelSelection` | Workspace | Pro/context workspace model selection, binding, and race-protected fallback | [packages/ui/src/composables/workspaces/useWorkspaceModelSelection.ts:28-145]() |
| `useWorkspaceTextModelSelection` | Workspace | Image mode session text model binding and auto-fallback | [packages/ui/src/composables/workspaces/useWorkspaceTextModelSelection.ts:25-94]() |
| `useEvaluationHandler` | Evaluation | High-level logic for workspace scoring, analysis, and improvement application | [packages/ui/src/composables/prompt/useEvaluationHandler.ts:10-60]() |
| `useFunctionModelManager` | Model | Global singleton managing evaluation and image recognition utility models | [packages/ui/src/composables/model/useFunctionModelManager.ts:1-52]() |
| `useAppFavorite` | App-level | Manages saving and applying favorite prompts, including mode switching and asset binding | [packages/ui/src/composables/app/useAppFavorite.ts:1-192]() |
| `useAppHistoryRestore` | App-level | Handles intelligent restoration of application state from historical records | [packages/ui/src/composables/app/useAppHistoryRestore.ts:1-98]() |

Sources: [packages/ui/src/composables/index.ts:1-38](), [packages/ui/src/composables/workspaces/useWorkspaceModelSelection.ts:28-145](), [packages/ui/src/composables/workspaces/useWorkspaceTextModelSelection.ts:25-94](), [packages/ui/src/composables/app/useAppFavorite.ts:1-192](), [packages/ui/src/composables/app/useAppHistoryRestore.ts:1-98]()

---

# Page: Session Management with Pinia

# Session Management with Pinia

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/workspace-persistence-safety.md](docs/architecture/workspace-persistence-safety.md)
- [packages/core/src/services/preference/types.ts](packages/core/src/services/preference/types.ts)
- [packages/core/tests/unit/preference/compare-and-set.test.ts](packages/core/tests/unit/preference/compare-and-set.test.ts)
- [packages/core/tests/unit/preference/indexeddb-compare-and-set.test.ts](packages/core/tests/unit/preference/indexeddb-compare-and-set.test.ts)
- [packages/core/tests/unit/preference/read-snapshot.test.ts](packages/core/tests/unit/preference/read-snapshot.test.ts)
- [packages/core/tests/utils/vcr.ts](packages/core/tests/utils/vcr.ts)
- [packages/ui/src/components/FavoritePreviewExtensionHost.vue](packages/ui/src/components/FavoritePreviewExtensionHost.vue)
- [packages/ui/src/components/GardenSnapshotPreview.vue](packages/ui/src/components/GardenSnapshotPreview.vue)
- [packages/ui/src/components/PromptGardenFavoritePreviewPanel.vue](packages/ui/src/components/PromptGardenFavoritePreviewPanel.vue)
- [packages/ui/src/composables/session/useCompactSessionAutosave.ts](packages/ui/src/composables/session/useCompactSessionAutosave.ts)
- [packages/ui/src/stores/session/imageStorageMaintenance.ts](packages/ui/src/stores/session/imageStorageMaintenance.ts)
- [packages/ui/src/stores/session/useBasicSystemSession.ts](packages/ui/src/stores/session/useBasicSystemSession.ts)
- [packages/ui/src/stores/session/useBasicUserSession.ts](packages/ui/src/stores/session/useBasicUserSession.ts)
- [packages/ui/src/stores/session/useImageImage2ImageSession.ts](packages/ui/src/stores/session/useImageImage2ImageSession.ts)
- [packages/ui/src/stores/session/useImageText2ImageSession.ts](packages/ui/src/stores/session/useImageText2ImageSession.ts)
- [packages/ui/src/stores/session/useProMultiMessageSession.ts](packages/ui/src/stores/session/useProMultiMessageSession.ts)
- [packages/ui/src/stores/session/useProVariableSession.ts](packages/ui/src/stores/session/useProVariableSession.ts)
- [packages/ui/src/stores/session/useSessionManager.ts](packages/ui/src/stores/session/useSessionManager.ts)
- [packages/ui/src/utils/garden-snapshot-preview.ts](packages/ui/src/utils/garden-snapshot-preview.ts)
- [packages/ui/tests/unit/components/GardenSnapshotPreview.spec.ts](packages/ui/tests/unit/components/GardenSnapshotPreview.spec.ts)
- [packages/ui/tests/unit/composables/useCompactSessionAutosave.spec.ts](packages/ui/tests/unit/composables/useCompactSessionAutosave.spec.ts)
- [packages/ui/tests/unit/stores/session/image-storage-maintenance.spec.ts](packages/ui/tests/unit/stores/session/image-storage-maintenance.spec.ts)
- [packages/ui/tests/unit/stores/session/pro-session-persistence.spec.ts](packages/ui/tests/unit/stores/session/pro-session-persistence.spec.ts)
- [scripts/smart-e2e.js](scripts/smart-e2e.js)
- [tests/e2e/fixtures/vcr/analysis-basic-system-spec-ts/分析提示词并显示评估结果.json](tests/e2e/fixtures/vcr/analysis-basic-system-spec-ts/分析提示词并显示评估结果.json)
- [tests/e2e/fixtures/vcr/analysis-basic-user-spec-ts/分析提示词并显示评估结果.json](tests/e2e/fixtures/vcr/analysis-basic-user-spec-ts/分析提示词并显示评估结果.json)
- [tests/e2e/fixtures/vcr/analysis-image-image2image-spec-ts/分析提示词并显示评估结果.json](tests/e2e/fixtures/vcr/analysis-image-image2image-spec-ts/分析提示词并显示评估结果.json)
- [tests/e2e/fixtures/vcr/analysis-image-text2image-spec-ts/分析提示词并显示评估结果.json](tests/e2e/fixtures/vcr/analysis-image-text2image-spec-ts/分析提示词并显示评估结果.json)
- [tests/e2e/fixtures/vcr/analysis-pro-variable-spec-ts/分析带变量的提示词并显示评估结果.json](tests/e2e/fixtures/vcr/analysis-pro-variable-spec-ts/分析带变量的提示词并显示评估结果.json)

</details>



## Purpose and Scope

This document describes the session management system implemented with Pinia stores in the `@prompt-optimizer/ui` package. Each workspace mode maintains its own isolated session state that persists across page refreshes, enabling users to resume their work seamlessly.

The system manages seven independent session stores:
- **Basic Mode**: `useBasicSystemSession`, `useBasicUserSession` `[packages/ui/src/stores/session/useBasicSystemSession.ts:1-14](), [packages/ui/src/stores/session/useBasicUserSession.ts:3-7]()`
- **Pro/Context Mode**: `useProMultiMessageSession`, `useProVariableSession` `[packages/ui/src/stores/session/useProMultiMessageSession.ts:3-10](), [packages/ui/src/stores/session/useProVariableSession.ts:3-9]()`
- **Image Mode**: `useImageText2ImageSession`, `useImageImage2ImageSession`, and `useImageMultiImageSession` `[packages/ui/src/stores/session/useImageText2ImageSession.ts:2-7](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:2-8]()`

As of recent updates, the session management layer incorporates standardized **Prompt Model Standardization** utilities (`promptSessionProjection.ts`, `sessionAssetBinding.ts`) to normalize prompt assets across all workspace types, along with robust **Compare-And-Swap (CAS)** concurrency controls, Web Locks coordination, and content-addressable image asset persistence.

Sources: [packages/ui/src/stores/session/useBasicSystemSession.ts:1-14](), [packages/ui/src/stores/session/useImageText2ImageSession.ts:1-7](), [packages/ui/src/stores/session/sessionAssetBinding.ts:1-30]()

---

## Architecture Overview

### Workspace to Code Entity Mapping

The following diagram bridges the Natural Language workspace modes to their specific Code Entities (Pinia stores and persistence keys).

**Title: Workspace to Pinia Store Mapping**
```mermaid
graph TB
    subgraph "WorkspaceComponents"
        BSW["BasicSystemWorkspace.vue"]
        BUW["BasicUserWorkspace.vue"]
        CSW["ContextSystemWorkspace.vue"]
        CUW["ContextUserWorkspace.vue"]
        IT2I["ImageText2ImageWorkspace.vue"]
        II2I["ImageImage2ImageWorkspace.vue"]
        IMI["ImageMultiImageWorkspace.vue"]
    end
    
    subgraph "PiniaSessionStores"
        BSS["useBasicSystemSession"]
        BUS["useBasicUserSession"]
        PMS["useProMultiMessageSession"]
        PVS["useProVariableSession"]
        IT2IS["useImageText2ImageSession"]
        II2IS["useImageImage2ImageSession"]
        IMIS["useImageMultiImageSession"]
    end
    
    subgraph "PersistenceKeys"
        K1["session/v1/basic-system"]
        K2["session/v1/basic-user"]
        K3["session/v1/pro-multi"]
        K4["session/v1/pro-variable"]
        K5["session/v1/image-text2image"]
        K6["session/v1/image-image2image"]
        K7["session/v1/image-multiimage"]
    end
    
    BSW --> BSS
    BUW --> BUS
    CSW --> PMS
    CUW --> PVS
    IT2I --> IT2IS
    II2I --> II2IS
    IMI --> IMIS
    
    BSS -.-> K1
    BUS -.-> K2
    PMS -.-> K3
    PVS -.-> K4
    IT2IS -.-> K5
    II2IS -.-> K6
    IMIS -.-> K7
```

**Store-to-Workspace Mapping**: Each workspace component uses exactly one session store. The stores are created using Pinia's `defineStore` API with composition-style setup functions that return reactive `ref` instances `[packages/ui/src/stores/session/useImageText2ImageSession.ts:147-154](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:154-162]()`.

Sources: [packages/ui/src/stores/session/useBasicSystemSession.ts:170-171](), [packages/ui/src/stores/session/useProMultiMessageSession.ts:145-146](), [packages/ui/src/stores/session/useImageText2ImageSession.ts:147-148]()

### Session Asset Binding

`createSessionAssetBindingState` is a utility used by all session stores to manage the relationship between the current session and persistent prompt assets (Favorites or History).

**Title: Session Asset Binding Data Flow**
```mermaid
graph TD
    subgraph "UILayer"
        SessionStore["AnyPiniaSessionStore"]
    end

    subgraph "CoreServicesLayer"
        CABS["createSessionAssetBindingState"]
        PSP["promptSessionProjection.ts"]
        SAB["sessionAssetBinding.ts"]
        FM["FavoriteManager"]
        HM["HistoryManager"]
    end

    SessionStore -- "Uses" --> CABS
    CABS -- "Manages state for" --> PromptAssetBinding["PromptAssetBinding"]
    CABS -- "Manages state for" --> PromptSessionOrigin["PromptSessionOrigin"]

    PromptAssetBinding -- "Standardized representation" --> PSP
    PromptSessionOrigin -- "Standardized representation" --> PSP

    PSP -- "Projects session data to" --> FM
    PSP -- "Projects session data to" --> HM

    FM -- "Provides source for" --> PromptAssetBinding
    HM -- "Provides source for" --> PromptAssetBinding
```

This layer ensures that if a user opens a prompt from "Favorites," the session maintains a reference to that source, allowing "Save" operations to update the existing asset rather than creating duplicates.

Sources: [packages/ui/src/stores/session/sessionAssetBinding.ts:1-30](), [packages/ui/src/stores/session/useBasicSystemSession.ts:231-239]()

---

## Session Store Structure

### Common State Elements

All session stores share a common state structure with workspace-specific extensions:

| State Field | Type | Description |
|-------------|------|-------------|
| `prompt` / `originalPrompt` | `ref<string>` | User's original input text. |
| `optimizedPrompt` | `ref<string>` | LLM-optimized result. |
| `reasoning` | `ref<string>` | Optimization reasoning/explanation. |
| `chainId` | `ref<string>` | `HistoryManager` chain ID. |
| `versionId` | `ref<string>` | Current version within chain. |
| `selectedOptimizeModelKey` | `ref<string>` | Model config ID for optimization (Text/Pro). |
| `selectedTestModelKey` | `ref<string>` | Model config ID for testing (Text/Pro). |
| `selectedTemplateId` | `ref<string \| null>` | Optimize template ID. |
| `selectedIterateTemplateId` | `ref<string \| null>` | Iterate template ID. |
| `temporaryVariables` | `ref<Record<string, string>>` | Workspace-scoped variables (Pro/Image). |
| `layout` | `ref<LayoutConfig>` | UI layout configuration (Split % and column count). |
| `testVariants` | `ref<TestVariantConfig[]>` | Test panel variant configs (4 max). |
| `testVariantResults` | `ref<TestVariantResults>` | Test execution results (LLM output or `ImageResult`). |
| `evaluationResults` | `ref<PersistedEvaluationResults>` | Evaluation scores by type. |
| `assetBinding` | `PromptAssetBinding` | Reference to source asset (Favorite/History). |
| `origin` | `PromptSessionOrigin` | Metadata about where the session started. |

Sources: [packages/ui/src/stores/session/useBasicSystemSession.ts:77-123](), [packages/ui/src/stores/session/useProMultiMessageSession.ts:32-63](), [packages/ui/src/stores/session/useImageText2ImageSession.ts:72-102](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:73-106]()

---

## Persistence Mechanisms, CAS Conflict Detection, and Concurrency

### PreferenceService and CAS Integration

Stores serialize to plain JSON objects using `Record` instead of `Map` to guarantee deterministic JSON serialization compatibility. Persistence is mediated via `sessionPersistence.ts` (`readSessionSnapshot`, `createSessionSnapshotWriter`, `runSessionWrite`) which coordinates with `PreferenceService` [packages/ui/src/stores/session/useImageText2ImageSession.ts:10-10]().

To prevent concurrent multi-tab or multi-window write corruption, the persistence pipeline implements **Compare-And-Swap (CAS)** conflict detection via atomic transaction primitives.

**Title: CAS Conflict Detection and Persistence Architecture**
```mermaid
graph TD
    subgraph "UIStoreLayer"
        Store["PiniaSessionStore"]
    end
    
    subgraph "PersistenceServiceLayer"
        Writer["createSessionSnapshotWriter"]
        Runner["runSessionWrite"]
        Permit["SessionWritePermit"]
    end
    
    subgraph "StorageBackend"
        Pref["PreferenceService"]
        Index["DexieStorageProvider/IndexedDB"]
    end
    
    Store -->|Reads existing snapshot| Writer
    Writer -->|Issues version check| Permit
    Permit -->|Compares CAS token| Pref
    Pref -->|Reads persistence store| Index
    Index -->|Returns version status| Pref
    Pref -->|Passes/Rejects write permit| Runner
    Runner -->|Saves state if valid| Pref
```

### Concurrency and Web Locks

Cross-window synchronization relies on the Web Locks API using the lock name `prompt-optimizer:workspace-persistence` [docs/architecture/workspace-persistence-safety.md:20-20]():
1. **Shared Locks**: Held during ordinary session saving, allowing multiple windows to prepare saves independently while atomic comparisons resolve final write eligibility.
2. **Exclusive Locks**: Held during import/restore operations and background image garbage collection to prevent race conditions where active assets are deleted before snapshots commit [docs/architecture/workspace-persistence-safety.md:20-27]().
3. **Conflict Resolution**: If a write conflict occurs due to an external update in another tab, the local store preserves the unsaved draft and prompts the user, avoiding silent data overrides [docs/architecture/workspace-persistence-safety.md:16-16]().

The `PreferenceService` enforces a maximum session snapshot size of `MAX_SESSION_SNAPSHOT_BYTES` (1MB) `[packages/core/src/services/preference/service.ts:10-11]`. Exceeding this limit throws a `StorageError` with reason `session_snapshot_too_large`, triggering conditional cleanup routines via `readSnapshot` and `removeIfUnchanged` `[packages/core/src/services/preference/service.ts:33-41](), [packages/core/tests/unit/preference/indexeddb-compare-and-set.test.ts:26-30]()`.

Sources: [packages/ui/src/stores/session/useImageText2ImageSession.ts:10-10](), [packages/core/src/services/preference/service.ts:10-41](), [packages/core/tests/unit/preference/indexeddb-compare-and-set.test.ts:1-62](), [docs/architecture/workspace-persistence-safety.md:1-40]()

---

## Image Asset Persistence and Maintenance

### Content-Addressable Image Management

Image mode stores and Basic/System sessions use content-addressable storage for large base64 payloads to prevent snapshot bloat `[packages/core/src/services/image/storage.ts:13-16]()`.

1. **Saving**: During `saveSession()`, stores invoke `persistImagePayloadAsAssetId` to offload base64 strings into `IImageStorageService` `[packages/ui/src/utils/image-asset-storage.ts:208-233]()`. The persisted JSON snapshot stored inside `PreferenceService` retains only an `ImageRef` referencing the stable asset identifier.
2. **Restoring**: During `restoreSession()`, stores hydrate these asset references back to base64 through `IImageStorageService` lookups `[packages/core/src/services/image/storage.ts:181-200]()`. If a referenced image asset is absent, a `StorageError` with reason `session_referenced_image_missing` is raised, prompting automatic cleanup.
3. **Maintenance & Garbage Collection**: Image garbage collection and background housekeeping are orchestrated via `queueImageStorageMaintenance` and `scheduleImageStorageGc` on each save cycle, ensuring serialization order between image writes and garbage collection `[packages/ui/src/stores/session/imageStorageMaintenance.ts:13-25]()`.

Sources: [packages/ui/src/stores/session/useImageText2ImageSession.ts:27-32](), [packages/ui/src/utils/image-asset-storage.ts:208-233](), [packages/core/src/services/image/storage.ts:181-200](), [packages/ui/src/stores/session/imageStorageMaintenance.ts:13-25]()

---

## Temporary Variables Management

### Isolation and Persistence

Pro and Image modes isolate `temporaryVariables` within their respective Pinia session stores, preventing variable state leaks between execution contexts.

| Scope | Isolation Store | Persistence Key |
|-------|-----------------|-----------------|
| **Pro Multi** | `proMultiMessageSession` | `session/v1/pro-multi` |
| **Pro Variable** | `proVariableSession` | `session/v1/pro-variable` |
| **Image T2I** | `imageText2ImageSession` | `session/v1/image-text2image` |
| **Image I2I** | `imageImage2ImageSession` | `session/v1/image-image2image` |

Mutations to temporary variables invoke `sanitizeVariableRecord` prior to triggering an auto-save checkpoint `[packages/ui/src/stores/session/useImageText2ImageSession.ts:12-13](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:13-14]()`.

Sources: [packages/ui/src/stores/session/useProVariableSession.ts:7-8](), [packages/ui/src/stores/session/useProMultiMessageSession.ts:40-45](), [packages/ui/src/stores/session/useImageText2ImageSession.ts:79-85](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:81-85]()

---

## Reactivity, Synchronization, and Mobile Autosave

### Update Handlers

Session stores expose granular action methods to keep state reactive and track activity metrics:
- `updatePrompt`: Modifies input prompts and updates `lastActiveAt` timestamps `[packages/ui/src/stores/session/useImageImage2ImageSession.ts:206-210]()`.
- `updateOptimizedResult`: Mutates generated outputs, reasoning payloads, and version metadata. If version identifiers are omitted, it invokes `assetBindingState.clearAssetBindingWithoutPersist()` to mark the session as a new unsaved draft `[packages/ui/src/stores/session/useImageText2ImageSession.ts:213-216]()`.
- `clearContent`: Resets raw prompts and output artifacts while preserving workspace configurations (selected models, active layouts, template bindings).

### Mobile Deferred Autosave

For mobile PWA environments, `useCompactSessionAutosave` queues modified workspace keys with a 750ms debounce and a 5s maximum wait ceiling. Active background evaluation status (`evaluation.isAnyEvaluating`) blocks saves until idle, preventing incomplete state commits during active LLM streaming `[docs/architecture/workspace-persistence-safety.md:41-45]()`.

Sources: [packages/ui/src/stores/session/sessionAssetBinding.ts:120-135](), [packages/ui/src/stores/session/useImageText2ImageSession.ts:195-204](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:206-210](), [docs/architecture/workspace-persistence-safety.md:41-45]()

---

# Page: Data Manager and Import/Export UI

# Data Manager and Import/Export UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/workspace/data-management-redesign/plan.md](docs/workspace/data-management-redesign/plan.md)
- [docs/workspace/data-management-redesign/validation.md](docs/workspace/data-management-redesign/validation.md)
- [packages/desktop/config/remote-storage.test.js](packages/desktop/config/remote-storage.test.js)
- [packages/desktop/remote-storage.js](packages/desktop/remote-storage.js)
- [packages/ui/src/components/DataManager.vue](packages/ui/src/components/DataManager.vue)
- [packages/ui/src/components/data-manager/BackupRecords.vue](packages/ui/src/components/data-manager/BackupRecords.vue)
- [packages/ui/src/components/data-manager/ConnectionSummary.vue](packages/ui/src/components/data-manager/ConnectionSummary.vue)
- [packages/ui/src/components/data-manager/RestoreConfirmation.vue](packages/ui/src/components/data-manager/RestoreConfirmation.vue)
- [packages/ui/src/components/data-manager/StorageSettingsPanel.vue](packages/ui/src/components/data-manager/StorageSettingsPanel.vue)
- [packages/ui/src/components/data-manager/data-manager.css](packages/ui/src/components/data-manager/data-manager.css)
- [packages/ui/src/components/data-manager/useDataManager.ts](packages/ui/src/components/data-manager/useDataManager.ts)
- [packages/ui/src/i18n/locales/en-US/context.ts](packages/ui/src/i18n/locales/en-US/context.ts)
- [packages/ui/src/i18n/locales/zh-CN/context.ts](packages/ui/src/i18n/locales/zh-CN/context.ts)
- [packages/ui/src/i18n/locales/zh-TW/context.ts](packages/ui/src/i18n/locales/zh-TW/context.ts)
- [packages/ui/src/utils/data-manager-resource-package.ts](packages/ui/src/utils/data-manager-resource-package.ts)
- [packages/ui/src/utils/favorite-resource-package.ts](packages/ui/src/utils/favorite-resource-package.ts)
- [packages/ui/src/utils/image-resource-backup.ts](packages/ui/src/utils/image-resource-backup.ts)
- [packages/ui/src/utils/remote-backup-import-code.ts](packages/ui/src/utils/remote-backup-import-code.ts)
- [packages/ui/src/utils/remote-backup.ts](packages/ui/src/utils/remote-backup.ts)
- [packages/ui/src/utils/remote-snapshot-backup.ts](packages/ui/src/utils/remote-snapshot-backup.ts)
- [packages/ui/tests/unit/components/DataManager.spec.ts](packages/ui/tests/unit/components/DataManager.spec.ts)
- [packages/ui/tests/unit/components/FavoriteImportPanel.spec.ts](packages/ui/tests/unit/components/FavoriteImportPanel.spec.ts)
- [packages/ui/tests/unit/utils/backup-integrity-roundtrip.spec.ts](packages/ui/tests/unit/utils/backup-integrity-roundtrip.spec.ts)
- [packages/ui/tests/unit/utils/data-manager-resource-package.spec.ts](packages/ui/tests/unit/utils/data-manager-resource-package.spec.ts)
- [packages/ui/tests/unit/utils/favorite-resource-package.spec.ts](packages/ui/tests/unit/utils/favorite-resource-package.spec.ts)
- [packages/ui/tests/unit/utils/google-drive-session.spec.ts](packages/ui/tests/unit/utils/google-drive-session.spec.ts)
- [packages/ui/tests/unit/utils/image-resource-backup.spec.ts](packages/ui/tests/unit/utils/image-resource-backup.spec.ts)
- [packages/ui/tests/unit/utils/remote-backup-import-code.spec.ts](packages/ui/tests/unit/utils/remote-backup-import-code.spec.ts)
- [packages/ui/tests/unit/utils/remote-backup.spec.ts](packages/ui/tests/unit/utils/remote-backup.spec.ts)
- [packages/ui/tests/unit/utils/remote-snapshot-backup-webdav.integration.spec.ts](packages/ui/tests/unit/utils/remote-snapshot-backup-webdav.integration.spec.ts)
- [packages/ui/tests/unit/utils/remote-snapshot-backup.spec.ts](packages/ui/tests/unit/utils/remote-snapshot-backup.spec.ts)
- [packages/ui/tests/unit/utils/workspace-restore-commit.spec.ts](packages/ui/tests/unit/utils/workspace-restore-commit.spec.ts)
- [scripts/desktop-ipc-handlers.test.mjs](scripts/desktop-ipc-handlers.test.mjs)
- [tests/e2e/helpers/backup-webdav.ts](tests/e2e/helpers/backup-webdav.ts)
- [tests/e2e/remote-backup-import-code.config.ts](tests/e2e/remote-backup-import-code.config.ts)
- [tests/e2e/remote-backup-import-code.spec.ts](tests/e2e/remote-backup-import-code.spec.ts)
- [tests/e2e/remote-backup-session.spec.ts](tests/e2e/remote-backup-session.spec.ts)

</details>



This document covers the data management and import/export functionality in the Prompt Optimizer UI layer. This includes bulk data backup and restore via `DataManager.vue`, integration with the `DataManager` service, resource-complete backup packages, remote snapshot backup support, lossless standard JSON import/export, and structured error formatting `[packages/ui/src/components/DataManager.vue:1-32]`, `[packages/core/src/services/data/manager.ts:29-41]`, `[packages/core/src/constants/error-codes.ts:161-165]()`.

Sources: [packages/ui/src/components/DataManager.vue:1-32](), [packages/core/src/services/data/manager.ts:29-41](), [packages/core/src/constants/error-codes.ts:161-165]()

---

## Purpose and Scope

The Data Manager subsystem provides six primary technical capabilities:

1. **Bulk Import/Export**: Export all application data (models, templates, history, preferences, context packages) to a versioned JSON file or a resource-complete ZIP package `[packages/core/src/services/data/manager.ts:34-40]()`.
2. **Resource-Complete Backups**: The UI supports exporting resource-complete packages (`.po-backup.zip`) via `createDataManagerResourcePackage` and `createFavoriteResourcePackage` which bundle JSON metadata alongside binary image assets from the image storage services `[packages/ui/src/components/DataManager.vue:101-108]`, `[packages/ui/src/utils/data-manager-resource-package.ts:63-67]`, `[packages/ui/src/utils/favorite-resource-package.ts:59-63]()`.
3. **Remote Snapshot Backup**: Allows backing up the entire application state and binary image assets to remote object stores using `RemoteObjectStore` adapters for S3-compatible endpoints, WebDAV, Google Drive, or Cloudflare R2 `[packages/ui/src/utils/remote-snapshot-backup.ts:147-155]`, `[packages/ui/src/utils/remote-backup.ts:11-16]()`.
4. **Lossless Standard JSON**: The `DataManager` service ensures full preservation of complex structures like tool calls, model parameters, and message metadata using standardized schemas `[packages/core/src/services/data/manager.ts:88-94]()`.
5. **Structured Error Formatting**: Error codes and reporting are centralized via language-neutral identifiers defined in `IMPORT_EXPORT_ERROR_CODES` and `STORAGE_ERROR_CODES` to support robust internationalized error rendering `[packages/core/src/constants/error-codes.ts:51-58]`, `[packages/core/src/constants/error-codes.ts:161-165]()`.
6. **Storage Usage Breakdown**: Provides visibility into storage consumption across categories (App Main Data, Image Cache, Favorite Images) `[packages/ui/src/components/DataManager.vue:33-42]()`.

Sources: [packages/core/src/services/data/manager.ts:34-40](), [packages/ui/src/components/DataManager.vue:101-108](), [packages/ui/src/utils/data-manager-resource-package.ts:63-67](), [packages/ui/src/utils/favorite-resource-package.ts:59-63](), [packages/ui/src/utils/remote-snapshot-backup.ts:147-155](), [packages/ui/src/utils/remote-backup.ts:11-16](), [packages/core/src/services/data/manager.ts:88-94](), [packages/core/src/constants/error-codes.ts:51-58](), [packages/core/src/constants/error-codes.ts:161-165](), [packages/ui/src/components/DataManager.vue:33-42]()

---

## System Architecture

### Component and Service Relationship

The following diagram bridges the natural language concepts of the UI and backup subsystems to exact code entities within `packages/ui/src` and `packages/core/src`.

Title: UI and Core Service Code Entity Mapping
```mermaid
graph TB
    subgraph "UILayer"
        DataManagerUI["DataManager.vue"]
        UseDataManager["useDataManager.ts"]
        RemoteSnapshotUtil["remote-snapshot-backup.ts"]
        DataManagerPackageUtil["data-manager-resource-package.ts"]
        FavoritePackageUtil["favorite-resource-package.ts"]
        RemoteBackupUtil["remote-backup.ts"]
    end
    
    subgraph "CoreServices"
        DataManagerService["DataManager"]
        ImageStorageService["ImageStorageService"]
        FavoriteManager["FavoriteManager"]
        ModelManager["ModelManager"]
        TemplateManager["TemplateManager"]
        HistoryManager["HistoryManager"]
        PreferenceService["PreferenceService"]
    end

    subgraph "RemoteInfrastructure"
        RemoteObjectStore["RemoteObjectStore"]
    end

    DataManagerUI -->|"uses controller"| UseDataManager
    UseDataManager -->|"exportAllData/importAllData"| DataManagerService
    UseDataManager -->|"createRemoteSnapshotBackup"| RemoteSnapshotUtil
    UseDataManager -->|"createDataManagerResourcePackage"| DataManagerPackageUtil
    UseDataManager -->|"createFavoriteResourcePackage"| FavoritePackageUtil

    DataManagerService --> ModelManager
    DataManagerService --> TemplateManager
    DataManagerService --> HistoryManager
    DataManagerService --> PreferenceService

    RemoteSnapshotUtil --> DataManagerService
    RemoteSnapshotUtil --> FavoriteManager
    RemoteSnapshotUtil --> ImageStorageService
    RemoteSnapshotUtil --> RemoteObjectStore

    DataManagerPackageUtil --> DataManagerService
    DataManagerPackageUtil --> FavoriteManager
    DataManagerPackageUtil --> ImageStorageService

    RemoteObjectStore --> RemoteBackupUtil
```

Sources: [packages/ui/src/components/DataManager.vue:93-153](), [packages/ui/src/components/data-manager/useDataManager.ts:1-50](), [packages/ui/src/utils/remote-snapshot-backup.ts:147-167](), [packages/ui/src/utils/data-manager-resource-package.ts:82-102](), [packages/ui/src/utils/favorite-resource-package.ts:76-80](), [packages/core/src/services/data/manager.ts:29-65](), [packages/ui/src/utils/remote-backup.ts:11-30]()

---

## DataManager Service and Bulk Import/Export

The `DataManager` service coordinates bulk operations by delegating to domain-specific managers using a coordinator pattern `[packages/core/src/services/data/manager.ts:29-50]()`.

### Export and Import Workflows

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **Local Export** | `exportAllData` in `DataManager` | Collects data from services using fixed keys for compatibility and creates a structured JSON payload `[packages/core/src/services/data/manager.ts:60-85]()`. |
| **Local Import** | `importAllData` in `DataManager` | Validates and imports data across domain services iteratively, updating underlying storage providers `[packages/core/src/services/data/manager.ts:100-140]()`. |
| **Lossless Serialization** | `DataManager` / JSON adapters | Ensures full preservation of complex structures like tool calls, model parameters, and message metadata `[packages/core/src/services/data/manager.ts:88-99]()`. |
| **Structured Errors** | `IMPORT_EXPORT_ERROR_CODES` | Maps import and export failures to centralized language-neutral error identifiers `[packages/core/src/constants/error-codes.ts:161-165]()`. |
| **Remote Backup** | `createRemoteSnapshotBackup` | Orchestrates the export of application data, favorites, and associated image assets to a `RemoteObjectStore` `[packages/ui/src/utils/remote-snapshot-backup.ts:147-167]()`. |

Sources: [packages/core/src/services/data/manager.ts:29-140](), [packages/core/src/constants/error-codes.ts:161-165](), [packages/ui/src/utils/remote-snapshot-backup.ts:147-167]()

---

## Resource-Complete Backup Packages

The `createDataManagerResourcePackage` and `createFavoriteResourcePackage` utilities generate ZIP packages combining JSON structures and raw binary asset streams `[packages/ui/src/utils/data-manager-resource-package.ts:63-80]`, `[packages/ui/src/utils/favorite-resource-package.ts:59-74]()`.

* **Manifest Files**: Contain schema versions (`DATA_MANAGER_RESOURCE_PACKAGE_SCHEMA_VERSION`), timestamps, asset paths, and cryptographic SHA-256 digests `[packages/ui/src/utils/data-manager-resource-package.ts:52-62]`, `[packages/ui/src/utils/favorite-resource-package.ts:50-58]()`.
* **Asset Management**: Collects image metadata from `imageStorageService` and `favoriteImageStorageService`, validating byte buffers and resolving correct MIME types prior to bundling `[packages/ui/src/utils/data-manager-resource-package.ts:82-108]`, `[packages/ui/src/utils/favorite-resource-package.ts:76-92]()`.

Sources: [packages/ui/src/utils/data-manager-resource-package.ts:52-108](), [packages/ui/src/utils/favorite-resource-package.ts:50-92]()

---

## Remote Backup Providers and Snapshots

The `RemoteObjectStore` interface abstracts communication across multiple cloud and local storage backends (`google-drive`, `cloudflare-r2`, `s3-compatible`, `webdav`) `[packages/ui/src/utils/remote-backup.ts:11-30]()`.

* **Content-Addressed Storage**: Assets are stored using their SHA-256 hash in the remote path hierarchy to guarantee deduplication and prevent stale object reuse `[packages/ui/src/utils/remote-snapshot-backup.ts:24-33]()`.
* **Atomic Manifests**: Each backup snapshot writes an independent directory containing `manifest.json`, `app-data.json`, and `favorites.json` `[packages/ui/src/utils/remote-snapshot-backup.ts:46-75]()`.

Sources: [packages/ui/src/utils/remote-backup.ts:11-30](), [packages/ui/src/utils/remote-snapshot-backup.ts:24-75]()

---

## Data Flow: Remote Snapshot Backup

Title: Remote Snapshot Backup Sequence Flow
```mermaid
sequenceDiagram
    participant UI as "DataManager.vue"
    participant RSB as "remote-snapshot-backup.ts"
    participant DMS as "DataManager"
    participant FM as "FavoriteManager"
    participant ISS as "ImageStorageService"
    participant ROS as "RemoteObjectStore"
    
    UI->>RSB: "createRemoteSnapshotBackup(objectStore, services, onProgress)"
    RSB->>RSB: "onProgress({ phase: 'prepare' })"
    RSB->>DMS: "exportAllData()"
    DMS-->>RSB: "appDataJson"
    RSB->>FM: "exportFavorites()"
    FM-->>RSB: "favoritesJson"

    RSB->>ISS: "listAllMetadata()"
    ISS-->>RSB: "sessionImageMetadata[]"
    RSB->>RSB: "onProgress({ phase: 'scan' })"

    loop For each image asset
        RSB->>ISS: "getImage(assetId)"
        ISS-->>RSB: "imageData"
        alt Image exists remotely
            RSB->>ROS: "exists(assetPath)"
            ROS-->>RSB: "true"
            RSB->>RSB: "Skip upload, increment skippedAssets"
        else Image missing remotely
            RSB->>ROS: "put(assetPath, binaryData, contentType)"
            ROS-->>RSB: "RemoteObjectEntry"
            RSB->>RSB: "Increment uploadedAssets"
        end
    end

    RSB->>ROS: "put(appDataPath, appDataJson, 'application/json')"
    RSB->>ROS: "put(favoritesPath, favoritesJson, 'application/json')"
    RSB->>ROS: "put(manifestPath, manifestJson, 'application/json')"
    ROS-->>RSB: "RemoteObjectEntry"
    RSB-->>UI: "RemoteSnapshotBackupResult"
```

Sources: [packages/ui/src/utils/remote-snapshot-backup.ts:147-167](), [packages/core/src/services/data/manager.ts:60-85]()

---

## Storage Estimation and Breakdown

The UI calculates and displays a granular breakdown of storage consumption across primary repositories:

* **App Main Data**: History records, model definitions, templates, and user preferences stored via `DataManager` `[packages/core/src/services/data/manager.ts:60-85]()`.
* **Image Cache**: Transient images used in session prompt generation and testing `[packages/ui/src/utils/data-manager-resource-package.ts:29-34]()`.
* **Favorite Images**: Persistent image attachments linked to saved prompt favorites `[packages/ui/src/utils/data-manager-resource-package.ts:29-34]()`.

Sources: [packages/core/src/services/data/manager.ts:60-85](), [packages/ui/src/utils/data-manager-resource-package.ts:29-34]()

---

## Image Resource Integrity and Error Handling

During import and restore routines, data integrity is strictly enforced via SHA-256 hash checks and MIME type normalization `[packages/ui/src/utils/image-resource-backup.ts:1-25]()`.

* **Atomic Restoration**: Binary image blobs are fully restored to storage targets *before* JSON records and metadata are committed, ensuring zero dangling resource references `[packages/ui/tests/unit/utils/data-manager-resource-package.spec.ts:96-147]()`.
* **Structured Errors**: Any partial failures or parsing errors throw codes aligned with `STORAGE_ERROR_CODES` and `IMPORT_EXPORT_ERROR_CODES`, which are translated upstream in the UI `[packages/core/src/constants/error-codes.ts:51-58]`, `[packages/core/src/constants/error-codes.ts:161-165]()`.

Sources: [packages/ui/src/utils/image-resource-backup.ts:1-25](), [packages/ui/tests/unit/utils/data-manager-resource-package.spec.ts:96-147](), [packages/core/src/constants/error-codes.ts:51-58](), [packages/core/src/constants/error-codes.ts:161-165]()

---

# Page: Favorites Library UI

# Favorites Library UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/mobile-business-components-acceptance.md](docs/architecture/mobile-business-components-acceptance.md)
- [docs/architecture/mobile-business-components-design.md](docs/architecture/mobile-business-components-design.md)
- [packages/ui/src/components/CategoryManager.vue](packages/ui/src/components/CategoryManager.vue)
- [packages/ui/src/components/FavoriteDetailPanel.vue](packages/ui/src/components/FavoriteDetailPanel.vue)
- [packages/ui/src/components/FavoriteEditorForm.vue](packages/ui/src/components/FavoriteEditorForm.vue)
- [packages/ui/src/components/FavoriteImportPanel.vue](packages/ui/src/components/FavoriteImportPanel.vue)
- [packages/ui/src/components/FavoriteLibraryWorkspace.vue](packages/ui/src/components/FavoriteLibraryWorkspace.vue)
- [packages/ui/src/components/FavoriteListItem.vue](packages/ui/src/components/FavoriteListItem.vue)
- [packages/ui/src/components/FavoritePreviewExtensionHost.vue](packages/ui/src/components/FavoritePreviewExtensionHost.vue)
- [packages/ui/src/components/FavoriteWorkspaceListItem.vue](packages/ui/src/components/FavoriteWorkspaceListItem.vue)
- [packages/ui/src/components/GardenSnapshotPreview.vue](packages/ui/src/components/GardenSnapshotPreview.vue)
- [packages/ui/src/components/PromptGardenFavoritePreviewPanel.vue](packages/ui/src/components/PromptGardenFavoritePreviewPanel.vue)
- [packages/ui/src/components/TagManager.vue](packages/ui/src/components/TagManager.vue)
- [packages/ui/src/components/favorites/FavoriteAssetPanelDialog.vue](packages/ui/src/components/favorites/FavoriteAssetPanelDialog.vue)
- [packages/ui/src/components/favorites/FavoriteSurfaceSection.vue](packages/ui/src/components/favorites/FavoriteSurfaceSection.vue)
- [packages/ui/src/components/favorites/FavoritesPage.vue](packages/ui/src/components/favorites/FavoritesPage.vue)
- [packages/ui/src/i18n/locales/en-US/favorites.ts](packages/ui/src/i18n/locales/en-US/favorites.ts)
- [packages/ui/src/i18n/locales/zh-CN/favorites.ts](packages/ui/src/i18n/locales/zh-CN/favorites.ts)
- [packages/ui/src/i18n/locales/zh-TW/favorites.ts](packages/ui/src/i18n/locales/zh-TW/favorites.ts)
- [packages/ui/src/router/workspaceRoutes.ts](packages/ui/src/router/workspaceRoutes.ts)
- [packages/ui/src/stores/session/imageStorageMaintenance.ts](packages/ui/src/stores/session/imageStorageMaintenance.ts)
- [packages/ui/src/utils/garden-snapshot-preview.ts](packages/ui/src/utils/garden-snapshot-preview.ts)
- [packages/ui/tests/unit/components/AppCoreNav.spec.ts](packages/ui/tests/unit/components/AppCoreNav.spec.ts)
- [packages/ui/tests/unit/components/FavoriteDetailPanel.spec.ts](packages/ui/tests/unit/components/FavoriteDetailPanel.spec.ts)
- [packages/ui/tests/unit/components/FavoriteEditorForm.spec.ts](packages/ui/tests/unit/components/FavoriteEditorForm.spec.ts)
- [packages/ui/tests/unit/components/FavoriteManager.spec.ts](packages/ui/tests/unit/components/FavoriteManager.spec.ts)
- [packages/ui/tests/unit/components/FavoritesPage.spec.ts](packages/ui/tests/unit/components/FavoritesPage.spec.ts)
- [packages/ui/tests/unit/components/GardenSnapshotPreview.spec.ts](packages/ui/tests/unit/components/GardenSnapshotPreview.spec.ts)
- [packages/ui/tests/unit/stores/session/image-storage-maintenance.spec.ts](packages/ui/tests/unit/stores/session/image-storage-maintenance.spec.ts)

</details>



The Favorites Library provides a comprehensive management system for prompts, supporting full CRUD operations, multi-dimensional filtering, category/tag administration, and cross-platform sharing. It is designed to handle complex prompt assets that include version history, associated image resources, and reproducibility metadata.

## Core Workspace Architecture

The library is primarily implemented through the `FavoriteLibraryWorkspace` component (`[packages/ui/src/components/FavoriteLibraryWorkspace.vue:1-1389]()`), which serves as the central hub for browsing and managing favorites. It supports two distinct layouts: a modal view (used for quick access within other workspaces) and a page view (`isPageLayout`) (`[packages/ui/src/components/FavoriteLibraryWorkspace.vue:1-5]()`).

### Component Hierarchy
- **`FavoriteLibraryWorkspace`**: Orchestrates the toolbar, list/grid views, and detail panels (`[packages/ui/src/components/FavoriteLibraryWorkspace.vue:1-1389]()`).
- **`FavoritesPage`**: The top-level page component that wraps the workspace for standalone navigation (`[packages/ui/src/components/favorites/FavoritesPage.vue]()`).
- **`FavoriteDetailPanel`**: The primary viewing component for favorite details, including content, versions, and reproducibility data (`[packages/ui/src/components/FavoriteDetailPanel.vue:1-1052]()`).
- **`CategoryManager`**: Manages hierarchical categories (`[packages/ui/src/components/CategoryManager.vue:1-589]()`).
- **`TagManager`**: Manages administrative tagging, renaming, and merging (`[packages/ui/src/components/TagManager.vue:1-572]()`).

### Data Flow and Filtering
The workspace uses a reactive filtering system based on search keywords, categories, and tags.
- **Search**: Real-time filtering via `searchKeyword` (`[packages/ui/src/components/FavoriteLibraryWorkspace.vue:13-23]()`).
- **Category Management**: Integrated with `CategoryTreeSelect` for hierarchical filtering (`[packages/ui/src/components/FavoriteLibraryWorkspace.vue:32-38]()`).
- **Tag Cloud & Select**: Displays popular tags and multi-select tags (`[packages/ui/src/components/FavoriteLibraryWorkspace.vue:40-51]()`, `[packages/ui/src/components/FavoriteLibraryWorkspace.vue:103-125]()`).
- **Mode Filter**: Segmented buttons to filter by `basic`, `context`, or `image` functional modes (`[packages/ui/src/components/FavoriteLibraryWorkspace.vue:87-101]()`).

Sources: `[packages/ui/src/components/FavoriteLibraryWorkspace.vue:1-1390]`, `[packages/ui/src/components/FavoriteDetailPanel.vue:1-1053]`, `[packages/ui/src/components/CategoryManager.vue:1-590]`, `[packages/ui/src/components/TagManager.vue:1-573]`

## CRUD Lifecycle and Editor

Favorites management is handled by `FavoriteEditorForm` (`[packages/ui/src/components/FavoriteEditorForm.vue:1-1644]()`), which supports both creating new entries and editing existing ones.

### Creation and Saving
Saving actions interact with core store utilities to either create a new favorite or update an existing one by matching `SourceAssetRef`. It utilizes asset binding utilities to automatically suggest updating an existing favorite if the current prompt session originated from a known favorite.

### Editor Capabilities
The `FavoriteEditorForm` provides a structured interface for:
- **Basic Info**: Title, category, and functional mode (`basic`, `context`, or `image`) (`[packages/ui/src/components/FavoriteEditorForm.vue:39-99]()`).
- **Tagging**: Auto-complete support for existing tags (`[packages/ui/src/components/FavoriteEditorForm.vue:113-137]()`).
- **Media Management**: Uploading and managing image assets associated with the prompt (`[packages/ui/src/components/FavoriteEditorForm.vue:141-169]()`).
- **Change Tracking**: Displays `pendingChangeMessages` when editing an existing favorite to warn about unsaved modifications (`[packages/ui/src/components/FavoriteEditorForm.vue:6-24]()`).

### Lifecycle Sequence Diagram

Title: "Favorite Saving Lifecycle"
```mermaid
sequenceDiagram
    participant W as "FavoriteLibraryWorkspace"
    participant SFD as "SaveFavoriteDialog"
    participant FEF as "FavoriteEditorForm"
    participant FM as "FavoriteManager"
    participant ISS as "ImageStorageService"

    W->>SFD: "open(content, candidateSource)"
    SFD->>FM: "getFavorites()"
    SFD->>SFD: "findFavoriteBySourceAssetRef(candidateSource)"
    alt Match Found
        SFD->>SFD: "targetMode = 'update'"
    else No Match
        SFD->>SFD: "targetMode = 'create'"
    end
    SFD->>FEF: "init(favorite)"
    FEF->>ISS: "saveImage() (if new images added)"
    FEF->>FM: "addFavorite() / updateFavorite()"
    FM-->>FEF: "success"
    FEF-->>SFD: "emit('saved')"
    SFD-->>W: "emit('saved')"
```
Sources: `[packages/ui/src/components/FavoriteEditorForm.vue:1-1645]`, `[packages/ui/src/i18n/locales/en-US/favorites.ts:1-145]`

## Category and Tag Management

Organization of favorites relies on hierarchical categories and flat tags with usage counts.

### Category Management (`CategoryManager.vue`)
- **Tree Structure**: Converts flat category arrays into a hierarchical tree sorted by `sortOrder` (`[packages/ui/src/components/CategoryManager.vue:193-196]()`).
- **CRUD Operations**: Supports adding root categories, editing category names, descriptions, parent associations, and hex colors via `NColorPicker` (`[packages/ui/src/components/CategoryManager.vue:6-93]()`).
- **Deletion Guards**: Warns users if a category contains child categories or active prompt usages before permanent deletion (`[packages/ui/src/components/CategoryManager.vue:116-122]()`).

### Tag Management (`TagManager.vue`)
- **Statistics & Filtering**: Computes usage counts per tag using `TagTypeConverter` (`[packages/ui/src/components/TagManager.vue:26-34]`, `[packages/ui/src/components/TagManager.vue:181-182]()`).
- **Actions**: Supports renaming tags, merging one tag into another (`GitMerge`), and batch deletion (`[packages/ui/src/components/TagManager.vue:100-137]()`).

Sources: `[packages/ui/src/components/CategoryManager.vue:1-590]`, `[packages/ui/src/components/TagManager.vue:1-573]`

## Detail Management and Versioning

The `FavoriteDetailPanel` (`[packages/ui/src/components/FavoriteDetailPanel.vue:1-1052]()`) is the primary interface for consuming favorites. It provides a Hero layout for image-based prompts (using `AppPreviewImageGroup`) and a text-centric layout for others (`[packages/ui/src/components/FavoriteDetailPanel.vue:104-142]()`).

### Version Control
Favorites track version history through asset bindings. Users can:
- View specific versions of a prompt (`[packages/ui/src/components/FavoriteDetailPanel.vue:1-1052]()`).
- Set a historical version as the "Current" version (`[packages/ui/src/i18n/locales/en-US/favorites.ts:28-28]()`).
- Delete specific versions (`[packages/ui/src/i18n/locales/en-US/favorites.ts:29-29]()`).

### Reproducibility and Examples
The library supports storing specific parameters and message histories as "Examples" within a favorite.
- **Variables**: Displays required variables and their default values (`[packages/ui/src/i18n/locales/en-US/favorites.ts:187-190]()`).
- **Examples**: Allows users to apply a saved example, restoring the model, parameters, and input images to the active workspace (`[packages/ui/src/i18n/locales/en-US/favorites.ts:183-183]()`).

Sources: `[packages/ui/src/components/FavoriteDetailPanel.vue:1-1053]`, `[packages/ui/src/i18n/locales/en-US/favorites.ts:1-145]`

## Import, Export, and Sharing System

The library supports advanced sharing and import workflows.

### Favorite Sharing (Export)
Users can export favorites in multiple formats:
1. **JSON**: Standard data format.
2. **HTML**: A self-contained, styled page generated via share export utilities.
3. **PNG**: An image with embedded metadata containing the prompt configuration (`[packages/ui/src/i18n/locales/en-US/favorites.ts:100-100]()`).

### Unified Import Panel
The `FavoriteImportPanel` (`[packages/ui/src/components/FavoriteImportPanel.vue:1-577]()`) handles multiple data sources:
- **File Upload**: Supports `.zip` (resource packages), `.json`, `.html`, and `.png` (`[packages/ui/src/components/FavoriteImportPanel.vue:32-43]()`).
- **Paste**: Direct JSON string input (`[packages/ui/src/components/FavoriteImportPanel.vue:97-104]()`).
- **Prompt Garden**: Import via `gardenImportInput` from the Prompt Garden community (`[packages/ui/src/components/FavoriteImportPanel.vue:71-95]()`).
- **Merge Strategies**: Supports `skip`, `overwrite`, or `merge` (create copy) for handling duplicate imports (`[packages/ui/src/components/FavoriteImportPanel.vue:113-130]()`).

### Resource Package Restoration
When importing `.po-favorites.zip` files, the system first restores missing image assets before recreating the favorite records (`[packages/ui/src/components/FavoriteImportPanel.vue:1-577]`, `[packages/ui/tests/unit/components/FavoriteImportPanel.spec.ts:1-212]()`).

Sources: `[packages/ui/src/components/FavoriteImportPanel.vue:1-578]`, `[packages/ui/tests/unit/components/FavoriteImportPanel.spec.ts:1-212]`

## Prompt Garden Integration and Snapshot Previews

The library includes specialized components for handling "Garden Snapshots"—visual and configuration previews of prompts imported from the Prompt Garden.

### Snapshot Components & Extension Host
- **`GardenSnapshotPreview`**: Renders the full metadata of a Garden prompt, including cover images, showcase galleries, and variable definitions.
- **`FavoritePreviewExtensionHost`**: Acts as an extension host container that dynamically loads enabled preview plugins and evaluates `plugin.match(favorite)` to render custom snapshot extensions.
- **Visual Assets**: Handles the display of visual showcases, input image examples, and schema-defined variables specifically for Garden-sourced prompts (`[packages/ui/src/i18n/locales/en-US/favorites.ts:139-173]()`).

Sources: `[packages/ui/src/components/FavoritePreviewExtensionHost.vue:1-47]`, `[packages/ui/src/i18n/locales/en-US/favorites.ts:1-145]`

## Natural Language Space to Code Entity Space Mappings

Title: "Mapping User Intent to Code Entities"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["BrowseMyFavorites"]
        B["ImportFromPNGOrZip"]
        C["ApplyExampleParameters"]
        D["ManageCategoriesAndTags"]
        E["ViewGardenSnapshot"]
    end

    subgraph "CodeEntitySpace"
        A --> FavoriteLibraryWorkspace["FavoriteLibraryWorkspace.vue"]
        B --> FavoriteImportPanel["FavoriteImportPanel.vue"]
        C --> FavoriteDetailPanel["FavoriteDetailPanel.vue"]
        D --> CategoryManager["CategoryManager.vue"]
        D --> TagManager["TagManager.vue"]
        E --> FavoritePreviewExtensionHost["FavoritePreviewExtensionHost.vue"]

        FavoriteLibraryWorkspace --> FM["FavoriteManager"]
        FavoriteImportPanel --> FRP["favorite-resource-package.ts"]
        FavoriteDetailPanel --> FRE["favorite-reproducibility.ts"]
        FavoritePreviewExtensionHost --> FPE["favoritePreviewPlugins.ts"]
    end
```
Sources: `[packages/ui/src/components/FavoriteLibraryWorkspace.vue:1-1390]`, `[packages/ui/src/components/FavoriteImportPanel.vue:1-578]`, `[packages/ui/src/components/FavoriteDetailPanel.vue:1-1053]`, `[packages/ui/src/components/CategoryManager.vue:1-590]`, `[packages/ui/src/components/TagManager.vue:1-573]`

Title: "Component Interaction and Data Flow"
```mermaid
graph TD
    subgraph "UIComponents"
        FLW["FavoriteLibraryWorkspace.vue"]
        FDP["FavoriteDetailPanel.vue"]
        FEF["FavoriteEditorForm.vue"]
        FIP["FavoriteImportPanel.vue"]
        FPEH["FavoritePreviewExtensionHost.vue"]
        CM["CategoryManager.vue"]
        TM["TagManager.vue"]
    end

    subgraph "CoreServicesAndUtils"
        FM["FavoriteManager"]
        ISS["ImageStorageService"]
        FRP["favorite-resource-package.ts"]
    end

    FLW --> FDP
    FLW --> FEF
    FLW --> FIP
    FLW --> CM
    FLW --> TM
    FDP --> FPEH
    FEF --> ISS
    FIP --> FRP
    FIP --> FM
    FEF --> FM
    FDP --> FM
    CM --> FM
    TM --> FM
```
Sources: `[packages/ui/src/components/FavoriteLibraryWorkspace.vue:1-1390]`, `[packages/ui/src/components/FavoriteDetailPanel.vue:1-1053]`, `[packages/ui/src/components/FavoriteEditorForm.vue:1-1645]`, `[packages/ui/src/components/FavoriteImportPanel.vue:1-578]`, `[packages/ui/src/components/CategoryManager.vue:1-590]`, `[packages/ui/src/components/TagManager.vue:1-573]`

---

# Page: Mobile and Compact Layout Architecture

# Mobile and Compact Layout Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design-qa.md](design-qa.md)
- [docs/architecture/mobile-all-workspaces-implementation.md](docs/architecture/mobile-all-workspaces-implementation.md)
- [docs/architecture/mobile-architecture-review.md](docs/architecture/mobile-architecture-review.md)
- [docs/architecture/mobile-basic-implementation.md](docs/architecture/mobile-basic-implementation.md)
- [docs/architecture/mobile-co-visible-workspaces.md](docs/architecture/mobile-co-visible-workspaces.md)
- [docs/architecture/mobile-focused-reading-audit.md](docs/architecture/mobile-focused-reading-audit.md)
- [docs/architecture/mobile-magpie-all-modes-acceptance.md](docs/architecture/mobile-magpie-all-modes-acceptance.md)
- [docs/architecture/mobile-magpie-local-validation.md](docs/architecture/mobile-magpie-local-validation.md)
- [docs/architecture/mobile-navigation-panels.md](docs/architecture/mobile-navigation-panels.md)
- [docs/architecture/mobile-parallel-results.md](docs/architecture/mobile-parallel-results.md)
- [docs/architecture/mobile-phone-real-size-audit.md](docs/architecture/mobile-phone-real-size-audit.md)
- [packages/ui/src/components/common/TestSourcePreview.vue](packages/ui/src/components/common/TestSourcePreview.vue)
- [packages/ui/src/components/templates/MobileTemplateEditor.vue](packages/ui/src/components/templates/MobileTemplateEditor.vue)
- [packages/ui/src/components/templates/MobileTemplateList.vue](packages/ui/src/components/templates/MobileTemplateList.vue)
- [packages/ui/src/components/variable/MobileVariableList.vue](packages/ui/src/components/variable/MobileVariableList.vue)
- [packages/ui/src/components/variable/VariableEditor.vue](packages/ui/src/components/variable/VariableEditor.vue)
- [packages/ui/src/components/variable/VariableImporter.vue](packages/ui/src/components/variable/VariableImporter.vue)
- [packages/ui/src/components/variable/VariableManagerModal.vue](packages/ui/src/components/variable/VariableManagerModal.vue)
- [packages/ui/src/i18n/locales/en-US/workspace.ts](packages/ui/src/i18n/locales/en-US/workspace.ts)
- [packages/ui/src/i18n/locales/zh-CN/workspace.ts](packages/ui/src/i18n/locales/zh-CN/workspace.ts)
- [packages/ui/src/i18n/locales/zh-TW/workspace.ts](packages/ui/src/i18n/locales/zh-TW/workspace.ts)
- [packages/ui/src/styles/compact/management.css](packages/ui/src/styles/compact/management.css)
- [packages/ui/tests/unit/components/ConversationManager.spec.ts](packages/ui/tests/unit/components/ConversationManager.spec.ts)
- [packages/ui/tests/unit/components/HistoryDrawer.mobile.spec.ts](packages/ui/tests/unit/components/HistoryDrawer.mobile.spec.ts)
- [packages/ui/tests/unit/components/TemplateManager.mobile.spec.ts](packages/ui/tests/unit/components/TemplateManager.mobile.spec.ts)
- [packages/ui/tests/unit/components/TestAreaPanel.spec.ts](packages/ui/tests/unit/components/TestAreaPanel.spec.ts)
- [packages/ui/tests/unit/components/VariableEditor.spec.ts](packages/ui/tests/unit/components/VariableEditor.spec.ts)
- [packages/ui/tests/unit/components/VariableManagerModal.spec.ts](packages/ui/tests/unit/components/VariableManagerModal.spec.ts)

</details>



This page details the implementation of responsive and compact layouts within the Prompt Optimizer application. It covers how the application detects a compact environment, adapts UI components, and manages user experience specifically for mobile and smaller screen sizes. Key areas include the `isCompact` detection mechanism, adaptive modals, mobile-specific list components, compact navigation, compact session autosave, and the design/acceptance criteria for the mobile Progressive Web App (PWA).

## Compact Layout Detection

The application determines if it's running in a compact layout primarily through the `useWorkspaceLayout` composable. This composable uses media queries or viewport dimensions to set an `isCompact` reactive property. This `isCompact` flag drives conditional rendering and styling across various UI components.

Sources:
- [packages/ui/src/components/variable/VariableEditor.vue:114-118]()
- [packages/ui/src/components/variable/VariableImporter.vue:165-169]()

## AdaptiveModal Component

The `AdaptiveModal` component (`packages/ui/src/components/common/AdaptiveModal.vue`) is a crucial part of the responsive design. It dynamically adjusts its presentation based on the `isCompact` state. In a compact layout, modals take up a larger portion of the screen, sometimes becoming full-screen sheets, to provide a better user experience on smaller devices. The `compact-class` prop allows specific styling to be applied when in compact mode.

For example, in `VariableEditor.vue`, the `NModal` component uses `AdaptiveModal` and applies `compact-class="mobile-variable-editor"` [packages/ui/src/components/variable/VariableEditor.vue:2,15,94](). Similarly, `VariableImporter.vue` uses `AdaptiveModal` with `compact-class="mobile-variable-importer"` [packages/ui/src/components/variable/VariableImporter.vue:2,12,154]().

Sources:
- [packages/ui/src/components/variable/VariableEditor.vue:2,15,94]()
- [packages/ui/src/components/variable/VariableImporter.vue:2,12,154]()
- [packages/ui/src/styles/compact/management.css:3-64]()

## Mobile-Specific List Components

To optimize for smaller screens, several management UIs switch from data tables to mobile-specific list components when `isCompact` is true. These components display essential information clearly and provide touch-friendly interactions.

### MobileVariableList

The `MobileVariableList` component (`packages/ui/src/components/variable/MobileVariableList.vue`) is used within `VariableManagerModal.vue` to display variables in a compact, scrollable list format. When `isCompact` is true and predefined variables are expanded, `MobileVariableList` is rendered instead of `NDataTable` [packages/ui/src/components/variable/VariableManagerModal.vue:102-108](). Custom variables also use `MobileVariableList` under compact mode [packages/ui/src/components/variable/VariableManagerModal.vue:147-155]().

Sources:
- [packages/ui/src/components/variable/VariableManagerModal.vue:102-108,147-155]()

### MobileTemplateList

Similar to variables, templates have a mobile-optimized list view via `MobileTemplateList` (`packages/ui/src/components/templates/MobileTemplateList.vue`), which presents templates in a compact layout, replacing standard table views.

Sources:
- [packages/ui/src/components/templates/MobileTemplateList.vue]()

### MobileModelRow

For model management, mobile-specific layouts render rows in a compact format focusing on key information and actions suitable for touch interactions, while business logic is passed via props and slots.

Sources:
- [packages/ui/src/styles/compact/management.css:3-5]()

## Compact Navigation

The design for compact navigation emphasizes accessibility and ease of use on mobile devices:
- **Toolbar Adaptation**: Toolbars adjust their layout, wrapping items or moving secondary actions into dropdown menus. For instance, `VariableManagerModal.vue` uses an `NDropdown` for list actions in compact mode [packages/ui/src/components/variable/VariableManagerModal.vue:17-21]().
- **Keyboard Avoidance**: Modals and form elements adjust textarea sizes and modal heights (e.g., `autosize` configurations with min/max rows) to prevent being obscured by virtual keyboards [packages/ui/src/components/variable/VariableEditor.vue:61]().

Sources:
- [packages/ui/src/components/variable/VariableManagerModal.vue:17-21]()
- [packages/ui/src/components/variable/VariableEditor.vue:61]()
- [packages/ui/src/components/variable/VariableImporter.vue:78]()

## Compact Session Autosave

The application ensures that user progress is preserved when switching between layout modes or navigating through views. Mobile editing components explicitly handle unsaved states, save errors via localized alerts, and debounce actions to prevent duplicate writes during state transitions [packages/ui/src/components/variable/VariableEditor.vue:17]() [packages/ui/src/components/variable/VariableImporter.vue:122]().

Sources:
- [packages/ui/src/components/variable/VariableEditor.vue:17]()
- [packages/ui/src/components/variable/VariableImporter.vue:122]()

## Mobile PWA Design and Acceptance

The application functions as a Progressive Web App (PWA) on mobile devices, offering an app-like experience backed by acceptance criteria and design specs.

### Design Principles
- **Retention of Core Functionality**: Preserves core optimization, model configuration, and persistence.
- **Explicit Compact State**: Adapts behavior strictly via the `isCompact` state.
- **Draft Preservation**: Maintains single controllers and draft stores across viewports.
- **Content-First Display**: Minimizes chrome and prioritizes reading and editing space.

Sources:
- [docs/architecture/mobile-architecture-review.md:1-25]()

### Acceptance Criteria
- **Environment and Manifest**: Verification of service worker activation, manifest validity, and secure contexts.
- **Offline Functionality**: Local caching of static bundles ensuring drafts and outputs remain readable when offline.
- **Data Import/Export**: End-to-end round-trips via standard backup archives containing workspace snapshots and image binary payloads.
- **Real Device Validations**: Verification on actual hardware (e.g., Android devices) using local debugging tunnels confirming viewport bounds and zero horizontal overflow.

Sources:
- [design-qa.md:36-74]()

### Workspace Preview Models

For development and mobile testing, special "workspace preview" models simulate execution environments without corrupting production configs:
- `WORKSPACE_PREVIEW_TEXT_MODEL_ID` and `WORKSPACE_PREVIEW_IMAGE_MODEL_ID` define the preview model identifiers.
- `relocateWorkspacePreviewModels` adjusts preview adapter `baseURL` properties when network origins change (e.g., LAN IPs vs `localhost`).
- `seedWorkspacePreviewTextModel` and `seedWorkspacePreviewImageModel` automatically provision local gateway models if absent.

Sources:
- [docs/architecture/mobile-architecture-review.md:124-134]()

### Diagram: Mobile PWA Acceptance Flow

Title: "Mobile PWA Verification Sequence"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MobilePWAUser"] --> B["DeviceBrowser"]
    end

    subgraph "CodeEntitySpace"
        B --> C["ServiceWorkerRegistration"]
        C --> D["CacheStorageFetch"]
        D --> E["IndexDBStorageProvider"]
        E --> F["WorkspacePreviewModelManager"]
        F --> G["MagpieLocalGatewayProxy"]
    end

    B -.->|"Installs PWA"| C
    C -.->|"Serves Offline Assets"| D
    D -.->|"Loads Session State"| E
    E -.->|"Seeds Fallbacks"| F
    F -.->|"Routes LLM Request"| G

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
    style G fill:none,stroke:#333,stroke-width:2px
```

Sources:
- [docs/architecture/mobile-architecture-review.md:1-25]()

### Diagram: Compact Layout Component Hierarchy

Title: "Compact Layout Architecture Component Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        L["CompactWorkspaceRenderer"] --> M["ResponsiveLayoutEngine"]
    end

    subgraph "CodeEntitySpace"
        M --> N["useWorkspaceLayout"]
        N --> O["AdaptiveModal"]
        O --> P["VariableManagerModal"]
        P --> Q["MobileVariableList"]
        O --> R["VariableEditor"]
        O --> S["VariableImporter"]
    end

    N -.->|"Evaluates Viewport"| O
    O -.->|"Renders Container"| P
    P -.->|"Lists Variables"| Q
    O -.->|"Opens Sheet Form"| R
    O -.->|"Opens File Parser"| S

    style L fill:none,stroke:#333,stroke-width:2px
    style M fill:none,stroke:#333,stroke-width:2px
    style N fill:none,stroke:#333,stroke-width:2px
    style O fill:none,stroke:#333,stroke-width:2px
    style P fill:none,stroke:#333,stroke-width:2px
    style Q fill:none,stroke:#333,stroke-width:2px
    style R fill:none,stroke:#333,stroke-width:2px
    style S fill:none,stroke:#333,stroke-width:2px
```

Sources:
- [packages/ui/src/components/variable/VariableManagerModal.vue:13-22,102-108]()
- [packages/ui/src/components/variable/VariableEditor.vue:15,94,118]()
- [packages/ui/src/components/variable/VariableImporter.vue:12,154,169]()

---

# Page: Platform Implementations

# Platform Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [packages/desktop/package.json](packages/desktop/package.json)
- [packages/extension/public/html-preview.html](packages/extension/public/html-preview.html)
- [packages/extension/public/manifest.json](packages/extension/public/manifest.json)
- [packages/extension/src/App.vue](packages/extension/src/App.vue)
- [packages/extension/src/main.ts](packages/extension/src/main.ts)
- [packages/ui/src/components/OptimizationModeSelector.vue](packages/ui/src/components/OptimizationModeSelector.vue)
- [packages/ui/src/components/PromptPanel.vue](packages/ui/src/components/PromptPanel.vue)
- [packages/ui/src/composables/mode/useProSubMode.ts](packages/ui/src/composables/mode/useProSubMode.ts)
- [packages/ui/src/index.ts](packages/ui/src/index.ts)
- [packages/ui/src/stores/session/sessionPersistence.ts](packages/ui/src/stores/session/sessionPersistence.ts)
- [packages/ui/tests/unit/components/HtmlPreview.spec.ts](packages/ui/tests/unit/components/HtmlPreview.spec.ts)
- [packages/web/src/App.vue](packages/web/src/App.vue)
- [playwright.extension.config.ts](playwright.extension.config.ts)
- [releases/v2.10.1.en.md](releases/v2.10.1.en.md)
- [releases/v2.10.1.zh-CN.md](releases/v2.10.1.zh-CN.md)
- [releases/v2.11.10.en.md](releases/v2.11.10.en.md)
- [releases/v2.11.10.zh-CN.md](releases/v2.11.10.zh-CN.md)
- [releases/v2.12.0.en.md](releases/v2.12.0.en.md)
- [releases/v2.12.0.zh-CN.md](releases/v2.12.0.zh-CN.md)
- [releases/v2.13.0.en.md](releases/v2.13.0.en.md)
- [releases/v2.13.0.zh-CN.md](releases/v2.13.0.zh-CN.md)
- [scripts/package-scripts.test.mjs](scripts/package-scripts.test.mjs)

</details>



This page introduces the four deployment targets supported by the Prompt Optimizer repository: the **Web Application**, **Browser Extension**, **Desktop Application (Electron)**, and **MCP Server Integration** [packages/web/src/App.vue:10-15](), [packages/extension/src/App.vue:10-14](), [packages/desktop/package.json:1-34](), [package.json:67-70](). Each platform leverages the shared `@prompt-optimizer/core` and `@prompt-optimizer/ui` packages while introducing platform-specific execution environments, storage mechanisms, and communication bridges [packages/core/package.json:1-48](), [packages/ui/package.json:1-81]().

As a parent page, this document provides a high-level architectural overview of each target. For deep technical specifications, configuration details, and implementation workflows, refer to the child pages linked throughout.

---

## 1. Multi-Platform Architecture Overview

The repository utilizes a pnpm monorepo structure where business logic and user interfaces are decoupled from platform shells [packages/core/package.json:1-48](), [packages/ui/package.json:1-81](). The web and extension targets act as thin UI wrappers around `PromptOptimizerApp`, whereas the desktop target employs an Electron main-renderer architecture with IPC bridges, and the MCP server runs as a headless backend process [packages/web/src/App.vue:13-24](), [packages/extension/src/App.vue:13-24]().

Title: "Multi-Platform Architecture Bridges"
```mermaid
graph TD
    subgraph "Natural Language Space and Deployment Targets"
        WebTarget["Web Deployment Target"]
        ExtTarget["Extension Deployment Target"]
        DesktopTarget["Desktop Deployment Target"]
        McpTarget["MCP Server Deployment Target"]
    end

    subgraph "Code Entity Space"
        WebEntry["packages/web/src/App.vue"]
        ExtEntry["packages/extension/src/App.vue"]
        DesktopMain["packages/desktop/main.js"]
        DesktopPreload["packages/desktop/preload.js"]
        AppComp["PromptOptimizerApp (@prompt-optimizer/ui)"]
        CorePkg["@prompt-optimizer/core"]
        UIPkg["@prompt-optimizer/ui"]
        McpServer["packages/mcp-server/src/index.ts"]
    end

    WebTarget --> WebEntry
    WebEntry -- "Renders" --> AppComp
    ExtTarget --> ExtEntry
    ExtEntry -- "Renders" --> AppComp
    DesktopTarget --> DesktopMain
    DesktopMain -- "Spawns Renderer" --> DesktopPreload
    DesktopPreload -- "IPC Bridge" --> AppComp
    AppComp -- "Uses Services" --> CorePkg
    McpTarget --> McpServer
    McpServer -- "Uses Services" --> CorePkg
    UIPkg -- "Provides Components" --> AppComp
```

Sources: [packages/web/src/App.vue:13-24](), [packages/extension/src/App.vue:13-24](), [packages/core/package.json:1-48](), [packages/ui/package.json:1-81]()

---

## 2. Web Application (`packages/web`)

The web application (`@prompt-optimizer/web`) serves as the primary browser-based deployment target [packages/web/package.json:1-28](). It uses a Vite-based configuration to mount a minimal application shell containing `PromptOptimizerApp` [packages/web/src/App.vue:13-17]().

- **Hosting & Static Delivery**: Designed for static hosting environments such as Vercel and Docker containers, relying entirely on client-side state and browser storage [Dockerfile:25-26]().
- **PWA Support**: Includes progressive web app controls and service worker updates via `PwaControls` [packages/web/src/App.vue:16]().

For details, see [Web Application](#4.1).

Sources: [packages/web/src/App.vue:1-36](), [packages/web/package.json:1-28](), [Dockerfile:25-26]()

---

## 3. Browser Extension (`packages/extension`)

The browser extension (`@prompt-optimizer/extension`) packages the core prompt optimization workflows into an extension popup suitable for Chrome and Edge [packages/extension/package.json:1-27](). The `App.vue` component acts as a lightweight wrapper rendering `PromptOptimizerApp` [packages/extension/src/App.vue:1-14]().

- **Manifest Configuration**: Implements Manifest Version 3 with dedicated background service workers and content security policies [packages/extension/public/manifest.json:1-40]().
- **UI Shell**: Reuses the exact same `PromptOptimizerApp` component entry point as the web application [packages/extension/src/App.vue:13-14](), ensuring complete feature parity inside browser popup windows.

For details, see [Browser Extension](#4.2).

Sources: [packages/extension/src/App.vue:1-14](), [packages/extension/package.json:1-27](), [packages/extension/public/manifest.json:1-40]()

---

## 4. Desktop Application (Electron) (`packages/desktop`)

The desktop application (`@prompt-optimizer/desktop`) provides a native desktop wrapper using Electron, enabling direct file system access, bypass of web CORS restrictions, and robust background operations [packages/desktop/package.json:1-34]().

- **Main Process Initialization**: Core services are initialized in the main process and exposed securely via preload bridges using `contextBridge` [packages/desktop/package.json:42-51]().
- **IPC Routing & Proxies**: Frontend components interact with backend services through IPC handlers and remote storage configurations [packages/desktop/package.json:46]().
- **Native Capabilities**: Includes automatic updates via `electron-updater`, remote backup IPC handlers, and file system storage via `FileStorageProvider` [packages/desktop/package.json:30-31]().

For details, see [Desktop Application (Electron)](#4.3).

Sources: [packages/desktop/package.json:1-106]()

---

## 5. MCP Server Integration (`packages/mcp-server`)

The Model Context Protocol (MCP) server (`@prompt-optimizer/mcp-server`) exposes prompt optimization tools programmatically to AI clients like Claude Desktop over HTTP/Express [package.json:67-70]().

- **Available Tools**: Exposes core workflows including `optimize-user-prompt`, `optimize-system-prompt`, and `iterate-prompt` [package.json:67-70]().
- **Infrastructure**: Features a dedicated `/healthz` endpoint for container orchestration probes and is optimized for deployment via Docker containers running `node` [CHANGELOG.md:46](), [package.json:67-70]().
- **Core Service Integration**: The server directly utilizes the `@prompt-optimizer/core` package to perform prompt optimization logic [packages/desktop/package.json:28]().

For details, see [MCP Server Integration](#4.4).

Sources: [package.json:67-70](), [CHANGELOG.md:46]()

---

## 6. Build and Packaging Pipeline

The monorepo enforces strict dependency compilation order across all platform targets. Core and UI packages must be built before platform-specific frontend bundles or Electron installers are generated [package.json:11-21](), [packages/core/package.json:1-48](), [packages/ui/package.json:1-81]().

Title: "Monorepo Build and Compilation Pipeline"
```mermaid
graph TD
    subgraph "Source Workspace Entities"
        CorePkg["@prompt-optimizer/core Source"]
        UIPkg["@prompt-optimizer/ui Source"]
        WebPkg["packages/web Source"]
        ExtPkg["packages/extension Source"]
        DesktopPkg["packages/desktop Source"]
        McpServerPkg["packages/mcp-server Source"]
    end

    subgraph "Build Pipeline Commands and Artifacts"
        CoreBuild["tsup build (@prompt-optimizer/core)"]
        UIBuild["vite build (@prompt-optimizer/ui)"]
        WebBuild["vite build (packages/web)"]
        ExtBuild["vite build (packages/extension)"]
        DesktopBuild["electron-builder (packages/desktop)"]
        McpServerBuild["tsup build (packages/mcp-server)"]
    end

    CorePkg --> CoreBuild
    UIPkg --> UIBuild
    WebPkg --> WebBuild
    ExtPkg --> ExtBuild
    DesktopPkg --> DesktopBuild
    McpServerPkg --> McpServerBuild

    CoreBuild --> UIBuild
    UIBuild --> WebBuild
    UIBuild --> ExtBuild
    UIBuild --> DesktopBuild
    CoreBuild --> McpServerBuild
```

Sources: [package.json:11-21](), [packages/core/package.json:1-48](), [packages/ui/package.json:1-81]()

---

# Page: Web Application

# Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/mobile-pwa-acceptance.md](docs/architecture/mobile-pwa-acceptance.md)
- [packages/extension/src/App.vue](packages/extension/src/App.vue)
- [packages/ui/src/components/OptimizationModeSelector.vue](packages/ui/src/components/OptimizationModeSelector.vue)
- [packages/ui/src/components/PromptPanel.vue](packages/ui/src/components/PromptPanel.vue)
- [packages/ui/src/composables/mode/useProSubMode.ts](packages/ui/src/composables/mode/useProSubMode.ts)
- [packages/ui/src/composables/system/useAppInitializer.ts](packages/ui/src/composables/system/useAppInitializer.ts)
- [packages/ui/src/index.ts](packages/ui/src/index.ts)
- [packages/ui/src/utils/workspace-preview-models.ts](packages/ui/src/utils/workspace-preview-models.ts)
- [packages/ui/tests/unit/utils/workspace-preview-models.spec.ts](packages/ui/tests/unit/utils/workspace-preview-models.spec.ts)
- [packages/web/public/pwa/apple-touch-icon.png](packages/web/public/pwa/apple-touch-icon.png)
- [packages/web/public/pwa/icon-192.png](packages/web/public/pwa/icon-192.png)
- [packages/web/public/pwa/icon-512.png](packages/web/public/pwa/icon-512.png)
- [packages/web/src/App.vue](packages/web/src/App.vue)
- [packages/web/vite.workspace-preview.config.ts](packages/web/vite.workspace-preview.config.ts)

</details>



## Purpose and Scope

The `@prompt-optimizer/web` package provides the browser-based web application deployment of Prompt Optimizer [packages/web/vite.config.ts:1-60](). It functions as a minimal container shell [packages/web/src/App.vue:1-36]() wrapping the shared UI package `@prompt-optimizer/ui`, leveraging Vite for build orchestration [packages/web/vite.config.ts:1-60](), and enforcing pure client-side processing via IndexedDB and direct HTTPS calls to LLM provider endpoints.

For browser extension deployments, refer to **4.2 Browser Extension**. For the Electron desktop application, refer to **4.3 Desktop Application (Electron)**.

Sources: [packages/web/src/App.vue:1-36](), [packages/web/vite.config.ts:1-60]()

---

## Minimal Application Shell (`App.vue`)

The web application entry point is defined in `packages/web/src/App.vue`. Rather than containing business logic, `App.vue` renders the root orchestrator component `PromptOptimizerApp` imported from `@prompt-optimizer/ui` alongside PWA control widgets [packages/web/src/App.vue:1-36]().

### Shell Implementation Details
- **Inert Boundary Control**: Manages an `updateLocked` state reactive flag that toggles the HTML `inert` attribute and `aria-busy` property on `.web-workspace` during background asset updates [packages/web/src/App.vue:13-15]().
- **PWA Controls Integration**: Integrates `PwaControls` to handle service worker lifecycle updates via the `prepareForUpdate` host hook [packages/web/src/App.vue:16]().

### System Entity Mapping: Web Shell Architecture
The following diagram links natural language web components to their respective code entities.

Title: "Web Shell Architecture Entity Mapping"
```mermaid
graph TB
    subgraph "Web Package [packages/web]"
        WEB_APP["App.vue (Web Shell Entry)"]
        PWA_CTRL["PwaControls.vue (Service Worker UI)"]
    end

    subgraph "UI Package [@prompt-optimizer/ui]"
        ROOT_APP["PromptOptimizerApp (Root Orchestrator)"]
    end

    WEB_APP -- "renders" --> ROOT_APP
    WEB_APP -- "controls update" --> PWA_CTRL
```

Sources: [packages/web/src/App.vue:1-36]()

---

## Runtime Configuration Injection (`config.js`)

To support containerized or deployment environments where build-time variables are insufficient, the web application injects runtime configuration variables through a dynamically generated global `window.runtime_config` object.

### Generation Pipeline (`generate-config.sh`)
The shell script `docker/generate-config.sh` executes during container initialization to create `/usr/share/nginx/html/config.js` via the following steps:
1. **Environment Scanning**: Scans all environment variables prefixed with `VITE_` using `env | grep`.
2. **Dual-Key Duplication**: Strips the `VITE_` prefix to generate non-prefixed keys while retaining the original prefixed keys, writing both into `window.runtime_config` to support different configuration readers.
3. **Synchronous Injection**: `packages/web/index.html` loads `config.js` synchronously before the main Vite entry script executes.

Title: "Runtime Configuration Flow"
```mermaid
graph LR
    subgraph "Environment Space"
        ENV["Process Environment VITE_*"]
    end

    subgraph "Script Entity [docker]"
        GEN["generate-config.sh"]
    end

    subgraph "Browser Runtime"
        CFG["config.js (window.runtime_config)"]
        BOOT["PromptOptimizerApp Initialization"]
    end

    ENV -- "scanned by" --> GEN
    GEN -- "writes" --> CFG
    CFG -- "injected into" --> BOOT
```

Sources: [packages/web/src/App.vue:1-36]()

---

## Workspace Preview and Local Gateway Proxy

For development, testing, and mobile preview scenarios, the web application utilizes a specialized Vite config (`packages/web/vite.workspace-preview.config.ts`) and utility functions (`packages/ui/src/utils/workspace-preview-models.ts`) to proxy model requests through a local gateway [packages/web/vite.workspace-preview.config.ts:1-61]().

### Proxy Configuration
- **Gateway Route Matching**: Intercepts requests matching `^/__local_magpie/v1/(models|chat/completions|images/(generations|edits))$` and proxies them to `http://127.0.0.1:3425` [packages/web/vite.workspace-preview.config.ts:17-19]().
- **Authorization Injection**: Dynamically attaches `MAGPIE_WORKSPACE_PREVIEW_KEY` as a `Bearer` token to proxied chat and image requests [packages/web/vite.workspace-preview.config.ts:22-26]().
- **Model Seeding & Relocation**: Functions such as `seedWorkspacePreviewTextModel`, `seedWorkspacePreviewImageModel`, and `relocateWorkspacePreviewModels` manage built-in preview presets (`WORKSPACE_PREVIEW_TEXT_MODEL_ID`, `WORKSPACE_PREVIEW_IMAGE_MODEL_ID`) without overwriting user-edited configurations [packages/ui/src/utils/workspace-preview-models.ts:1-115]().

Sources: [packages/web/vite.workspace-preview.config.ts:1-61](), [packages/ui/src/utils/workspace-preview-models.ts:1-115]()

---

## Progressive Web App (PWA) Support

The web application includes Progressive Web App support, enabling installation on mobile and desktop operating systems for offline capabilities and native window execution [docs/architecture/mobile-pwa-acceptance.md:1-64]().

### Key PWA Capabilities
- **Asset Caching**: Caches static bundles via Service Workers to support offline startup of previously loaded views [docs/architecture/mobile-pwa-acceptance.md:16]().
- **Standalone Mode**: Runs in `display-mode: standalone` with hidden browser navigation headers when launched from the desktop icon [docs/architecture/mobile-pwa-acceptance.md:11]().
- **Multi-Window Protection**: Protects session storage integrity by prompting users to close duplicate active application windows prior to applying background service worker updates [docs/architecture/mobile-pwa-acceptance.md:25]().

Sources: [docs/architecture/mobile-pwa-acceptance.md:1-64]()

---

## Vercel Deployment and Build Pipeline

The web application build pipeline relies on Vite (`packages/web/vite.config.ts`) to produce optimized static artifacts suitable for deployment on static hosting platforms like Vercel or Cloudflare Pages [packages/web/vite.config.ts:1-60]().

- **Workspace Resolution**: Path aliases are mapped to monorepo workspace packages (`@prompt-optimizer/core`, `@prompt-optimizer/ui`) to enable HMR [packages/web/vite.workspace-preview.config.ts:48-51]().
- **SPA Rewrites**: Hosting providers must be configured with SPA rewrite rules (`/*` -> `/index.html`) to support Vue Router client-side navigation.

Sources: [packages/web/vite.config.ts:1-60](), [packages/web/vite.workspace-preview.config.ts:48-51]()

---

## Browser-Specific Considerations and CORS

As a pure client-side application running inside standard browser security sandboxes, the web variant encounters several platform limitations:

- **Direct Provider Fetch**: The browser executes direct HTTPS `fetch` calls to AI provider APIs (OpenAI, Anthropic, Gemini, SiliconFlow).
- **CORS Requirements for Local Backends**: When communicating with local model servers (e.g., Ollama or custom local gateways), the target server must explicitly configure CORS response headers allowing the web application origin (`localhost:18181`).

Sources: [packages/web/vite.config.ts:1-60](), [docs/architecture/mobile-pwa-acceptance.md:1-64]()

---

# Page: Browser Extension

# Browser Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/architecture/output-pipeline.md](docs/architecture/output-pipeline.md)
- [package.json](package.json)
- [packages/desktop/package.json](packages/desktop/package.json)
- [packages/extension/public/html-preview.html](packages/extension/public/html-preview.html)
- [packages/extension/public/manifest.json](packages/extension/public/manifest.json)
- [packages/extension/src/main.ts](packages/extension/src/main.ts)
- [packages/ui/src/components/HtmlPreview.vue](packages/ui/src/components/HtmlPreview.vue)
- [packages/ui/src/i18n/locales/en-US/core.ts](packages/ui/src/i18n/locales/en-US/core.ts)
- [packages/ui/src/i18n/locales/zh-CN/core.ts](packages/ui/src/i18n/locales/zh-CN/core.ts)
- [packages/ui/src/i18n/locales/zh-TW/core.ts](packages/ui/src/i18n/locales/zh-TW/core.ts)
- [packages/ui/src/stores/session/sessionPersistence.ts](packages/ui/src/stores/session/sessionPersistence.ts)
- [packages/ui/src/utils/html-preview.ts](packages/ui/src/utils/html-preview.ts)
- [packages/ui/tests/unit/components/HtmlPreview.spec.ts](packages/ui/tests/unit/components/HtmlPreview.spec.ts)
- [packages/ui/tests/unit/utils/html-preview.spec.ts](packages/ui/tests/unit/utils/html-preview.spec.ts)
- [playwright.extension.config.ts](playwright.extension.config.ts)
- [releases/v2.10.1.en.md](releases/v2.10.1.en.md)
- [releases/v2.10.1.zh-CN.md](releases/v2.10.1.zh-CN.md)
- [releases/v2.11.10.en.md](releases/v2.11.10.en.md)
- [releases/v2.11.10.zh-CN.md](releases/v2.11.10.zh-CN.md)
- [releases/v2.12.0.en.md](releases/v2.12.0.en.md)
- [releases/v2.12.0.zh-CN.md](releases/v2.12.0.zh-CN.md)
- [releases/v2.13.0.en.md](releases/v2.13.0.en.md)
- [releases/v2.13.0.zh-CN.md](releases/v2.13.0.zh-CN.md)
- [scripts/package-scripts.test.mjs](scripts/package-scripts.test.mjs)
- [tests/e2e/regression/html-preview.spec.ts](tests/e2e/regression/html-preview.spec.ts)
- [tests/e2e/regression/output-architecture.spec.ts](tests/e2e/regression/output-architecture.spec.ts)

</details>



## Purpose and Scope

The Browser Extension platform provides the Prompt Optimizer application as a Chrome extension packaged using Manifest V3 (`[packages/extension/public/manifest.json:2-34]()`). This implementation enables users to access the full optimization interface directly within their browser, offering a pure client-side experience where data is persisted locally via IndexedDB and communication with AI providers occurs directly from the browser context `[packages/extension/privacy-policy.md:9-10]()`.

This document covers the extension-specific packaging, manifest configuration, build pipeline, browser integration, sandboxed HTML preview host, privacy policies, store assets, and architectural differences from the web application.

Sources: `[packages/extension/public/manifest.json:2-34]`, `[packages/extension/privacy-policy.md:9-10]()`

---

## Architecture Overview

The browser extension follows a **minimal wrapper pattern**, where the extension package (`@prompt-optimizer/extension`) provides platform-specific configuration and entry points, while delegating all application logic to the shared `@prompt-optimizer/ui` and `@prompt-optimizer/core` packages `[packages/extension/src/main.ts:1-31]()`.

### Extension Build and Boot Architecture

```mermaid
graph TB
    subgraph "ExtensionPackage [packages/extension]"
        manifestJSON["packages/extension/public/manifest.json"] -- "Manifest V3 Config" --> backgroundWorker["background.js Service Worker"]
        mainTS["packages/extension/src/main.ts"] -- "Vue App Entry" --> appVue["App.vue Shell"]
        htmlPreview["packages/extension/public/html-preview.html"] -- "Sandboxed Preview Host" --> sandboxCSP["sandbox CSP policy"]
    end
    
    subgraph "SharedUI [packages/ui]"
        appVue --> router["router"]
        appVue --> pinia["pinia"]
        appVue --> i18n["i18n"]
        appVue --> installI18n["installI18nOnly()"]
        appVue --> installPinia["installPinia()"]
        appVue --> htmlPreviewHostKey["HTML_PREVIEW_HOST_KEY"]
    end
    
    subgraph "CorePackage [packages/core]"
        promptSvc["PromptService"] --> llmSvc["LLMService"]
        llmSvc --> chromeAI["Chrome Built-in AI"]
        promptSvc --> dexieStorage["DexieStorageProvider"]
    end
    
    subgraph "BrowserRuntime"
        dexieStorage --> indexedDB["IndexedDB"]
        manifestJSON --> csp["content_security_policy"]
    end
```
Sources: `[packages/extension/public/manifest.json:1-34]`, `[packages/extension/src/main.ts:1-31]`, `[packages/extension/public/html-preview.html:1-30]()`

---

## Manifest V3 and Permissions

The extension uses Chrome's Manifest V3 format, emphasizing background service workers and strict content security policies.

### Manifest Configuration
The `manifest.json` defines the extension's behavior, including its service worker, locale settings, sandboxed pages, and CSP settings.

| Field | Value / Purpose |
|-------|-----------------|
| `manifest_version` | `3` `[packages/extension/public/manifest.json:2]()` |
| `background.service_worker` | `background.js` (Type: module) `[packages/extension/public/manifest.json:20-23]()` |
| `default_locale` | `zh_CN` `[packages/extension/public/manifest.json:3]()` |
| `sandbox.pages` | `["html-preview.html"]` `[packages/extension/public/manifest.json:31-34]()` |
| `offline_enabled` | `true` `[packages/extension/public/manifest.json:36]()` |
| `incognito` | `split` `[packages/extension/public/manifest.json:37]()` |

Sources: `[packages/extension/public/manifest.json:1-40]()`

### Security and Network Access
The extension utilizes host permissions to communicate directly with AI provider endpoints without custom intermediate proxy servers.

- **CSP**: Restricts script execution to the extension package (`script-src 'self'`) and allows safe styles `[packages/extension/public/manifest.json:27-28]()`.
- **Sandbox CSP**: The sandboxed preview host page (`html-preview.html`) enforces a specialized sandbox policy allowing safe blob scripts and external styles for rendering isolated HTML blocks `[packages/extension/public/manifest.json:29]()`.
- **Direct Requests**: Requests to providers like OpenAI, Gemini, or DeepSeek are made directly from the extension context `[packages/extension/privacy-policy.md:34-43]()`.
- **Chrome Built-in AI**: Supports the browser-native Prompt API, allowing the extension to perform LLM tasks without remote API keys if supported by the host browser.
- **Data Privacy**: As outlined in `privacy-policy.md`, the extension operates entirely client-side. API keys are encrypted locally, settings and optimization histories reside in local IndexedDB storage, and no personal data or prompt content is collected by any proprietary backend server `[packages/extension/privacy-policy.md:25-33]()`.

Sources: `[packages/extension/public/manifest.json:1-40]`, `[packages/extension/privacy-policy.md:1-68]()`

---

## Sandboxed HTML Preview Host

To securely render interactive HTML output blocks generated within Markdown results, the extension provides a sandboxed HTML preview host page (`html-preview.html`) registered in `manifest.json` `[packages/extension/public/manifest.json:31-34]()`.

- **Host Key Injection**: `packages/extension/src/main.ts` injects `HTML_PREVIEW_HOST_KEY` with the resolved URL of `html-preview.html` into the Vue application context `[packages/extension/src/main.ts:9]()`.
- **Isolation**: The sandboxed page prevents arbitrary script execution from interfering with the main extension runtime while allowing interactive UI components or sandboxed frames to execute properly under the restricted sandbox CSP directives `[packages/extension/public/manifest.json:29]()`.

Sources: `[packages/extension/public/manifest.json:27-35]`, `[packages/extension/src/main.ts:1-15]`, `[packages/extension/public/html-preview.html:1-30]()`

---

## Entry Point and Application Shell

The extension entry point is defined in `packages/extension/src/main.ts` `[packages/extension/src/main.ts:1-31]()` and built via Vite. It initializes the Vue instance, mounts internationalization (`installI18nOnly`), sets up Pinia (`installPinia`), provides the HTML preview host URL, and registers the Vue Router `[packages/extension/src/main.ts:8-13]()`.

```ts
import { createApp, watch } from 'vue'
import { installI18nOnly, installPinia, i18n, router, HTML_PREVIEW_HOST_KEY } from '@prompt-optimizer/ui'
import App from './App.vue'

import './style.css'
import '@prompt-optimizer/ui/dist/style.css'

const app = createApp(App)
app.provide(HTML_PREVIEW_HOST_KEY, new URL('html-preview.html', window.location.href).href)
installI18nOnly(app)
installPinia(app)
app.use(router)

// Sync document title and HTML language attributes with active locale
if (typeof document !== 'undefined') {
  const syncDocumentTitle = () => {
    document.title = i18n.global.t('common.appName')
    const currentLocale = String(i18n.global.locale.value || '')
    const htmlLang = currentLocale.startsWith('zh') ? 'zh' : 'en'
    document.documentElement.setAttribute('lang', htmlLang)
  }
  syncDocumentTitle()
  watch(i18n.global.locale, syncDocumentTitle)
}

void router.isReady().then(() => {
  app.mount('#app')
})
```
`[packages/extension/src/main.ts:1-32]()`

### Data Flow and Runtime Execution

```mermaid
sequenceDiagram
    participant User as "User Browser Context"
    participant Main as "packages/extension/src/main.ts"
    participant UI as "packages/ui App Shell"
    participant Core as "packages/core PromptService"
    participant Storage as "DexieStorageProvider"
    participant API as "External AI Provider API"

    User->>Main: "Open Extension Popup/Tab"
    Main->>UI: "Mount createApp(App)"
    UI->>Storage: "Read Local Settings & History"
    Storage-->>UI: "Return IndexedDB Records"
    User->>UI: "Trigger optimizePrompt()"
    UI->>Core: "PromptService.optimizePrompt()"
    Core->>API: "Fetch Direct HTTPS Request"
    API-->>Core: "Stream Response Chunks"
    Core-->>UI: "Render Optimized Output"
```
Sources: `[packages/extension/src/main.ts:1-31]`, `[packages/extension/privacy-policy.md:34-43]()`

### Base Styling
The extension enforces strict font and scaling constraints via `packages/extension/src/style.css` to prevent unintended browser-level zooming inside popup or extension views `[packages/extension/src/style.css:1-18]`:

```css
:root {
  font-size: 16px;
  zoom: 1;
}

html {
  font-size: 100%;
  -webkit-text-size-adjust: 100%;
}

body {
  font-size: 1rem;
  text-rendering: optimizeLegibility;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}
```
`[packages/extension/src/style.css:1-18]()`

Sources: `[packages/extension/src/main.ts:1-32]`, `[packages/extension/src/style.css:1-18]()`

---

## Store Assets, Privacy, and Localization

The extension package includes store assets metadata (`chrome.md`), permission details (`permissions-explanation.md`), and a comprehensive privacy policy (`privacy-policy.md`).

### Internationalization Metadata
Extension localization files (such as `packages/extension/public/_locales/en/messages.json`) define store metadata bindings like `extName` and `extDesc` consumed by Chrome's extension system `[packages/extension/public/_locales/en/messages.json:1-10]`:

```json
{
  "extName": {
    "message": "Prompt Optimizer"
  },
  "extDesc": {
    "message": "Large Language Model Prompt Optimization Tool: One-click prompt optimization with multi-round iterative improvements and version tracking. Supports major AI models (OpenAI/Gemini/DeepSeek etc.), fully open-source, client-side processing ensures data security."
  },
  "extShortName": {
    "message": "Prompt Optimizer"
  }
}
```
`[packages/extension/public/_locales/en/messages.json:1-10]()`

### Privacy Policy Architecture
The privacy policy (`packages/extension/privacy-policy.md`) guarantees:
1. **No Backend Collection**: The extension operates entirely client-side with no intermediate server collection `[packages/extension/privacy-policy.md:9-10]()`.
2. **Local Storage Only**: API keys, user preferences, and history logs persist strictly inside local browser storage mechanisms (`[packages/extension/privacy-policy.md:25-33]()`).
3. **Direct API Routing**: Prompts are transmitted over HTTPS directly from the browser instance to configured providers using user-supplied keys (`[packages/extension/privacy-policy.md:34-43]()`).

Sources: `[packages/extension/privacy-policy.md:1-68]`, `[packages/extension/public/_locales/en/messages.json:1-10]()`

---

## Platform Features and Differences

The extension shares core services with the web and desktop apps, but exhibits distinct operational behavior due to Chrome extension runtime constraints.

| Feature | Extension | Web Application | Desktop (Electron) |
|---------|-----------|-----------------|--------------------|
| **Lifecycle** | Background Service Worker `[packages/extension/public/manifest.json:20-23]()` | Standard Browser Page | Main/Renderer Process |
| **CORS** | Bypassed via Host Permissions | Restricted (Needs Proxy/CORS) | Bypassed via Main Process |
| **Storage** | Local IndexedDB | Local IndexedDB | Local File System / SQLite |
| **HTML Preview** | Sandboxed via `html-preview.html` `[packages/extension/public/manifest.json:31-34]()` | Direct DOM Sandbox | Direct DOM Sandbox |
| **Chrome Built-in AI** | Supported `[CHANGELOG.md:47]()` | Supported `[CHANGELOG.md:47]()` | Not applicable |
| **Analytics** | Isolated from release builds `[CHANGELOG.md:47]()` | Vercel Analytics supported `[packages/web/src/main.ts:51-66]()` | Disabled |

Sources: `[packages/extension/public/manifest.json:20-23]`, `[packages/extension/public/manifest.json:31-34]`, `[packages/web/src/main.ts:51-66]`, `[packages/extension/privacy-policy.md:1-43]`, `[CHANGELOG.md:47]()`

---

# Page: Desktop Application (Electron)

# Desktop Application (Electron)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/archives/112-desktop-ipc-fixes/ipc-architecture-analysis.md](docs/archives/112-desktop-ipc-fixes/ipc-architecture-analysis.md)
- [docs/archives/115-ipc-serialization-fixes/README.md](docs/archives/115-ipc-serialization-fixes/README.md)
- [docs/archives/115-ipc-serialization-fixes/architecture-evolution.md](docs/archives/115-ipc-serialization-fixes/architecture-evolution.md)
- [docs/archives/115-ipc-serialization-fixes/proxy-layer-serialization.md](docs/archives/115-ipc-serialization-fixes/proxy-layer-serialization.md)
- [docs/user/desktop-user-manual.md](docs/user/desktop-user-manual.md)
- [packages/core/src/services/llm/electron-proxy.ts](packages/core/src/services/llm/electron-proxy.ts)
- [packages/core/src/services/prompt/electron-proxy.ts](packages/core/src/services/prompt/electron-proxy.ts)
- [packages/core/src/types/global.d.ts](packages/core/src/types/global.d.ts)
- [packages/desktop/config/constants.js](packages/desktop/config/constants.js)
- [packages/desktop/config/model-network.js](packages/desktop/config/model-network.js)
- [packages/desktop/config/model-network.test.js](packages/desktop/config/model-network.test.js)
- [packages/desktop/config/network-settings.js](packages/desktop/config/network-settings.js)
- [packages/desktop/config/network-settings.test.js](packages/desktop/config/network-settings.test.js)
- [packages/desktop/config/update-config.js](packages/desktop/config/update-config.js)
- [packages/desktop/config/update-config.test.js](packages/desktop/config/update-config.test.js)
- [packages/desktop/config/update-delivery-policy.js](packages/desktop/config/update-delivery-policy.js)
- [packages/desktop/config/update-delivery-policy.test.js](packages/desktop/config/update-delivery-policy.test.js)
- [packages/desktop/main.js](packages/desktop/main.js)
- [packages/desktop/preload.js](packages/desktop/preload.js)
- [packages/ui/src/components/ModelNetworkStatus.vue](packages/ui/src/components/ModelNetworkStatus.vue)
- [packages/ui/src/components/NetworkSettingsModal.vue](packages/ui/src/components/NetworkSettingsModal.vue)
- [packages/ui/src/components/UpdaterModal.vue](packages/ui/src/components/UpdaterModal.vue)
- [packages/ui/src/composables/system/useUpdater.ts](packages/ui/src/composables/system/useUpdater.ts)
- [packages/ui/src/config/naive-theme.ts](packages/ui/src/config/naive-theme.ts)
- [packages/ui/src/types/electron.d.ts](packages/ui/src/types/electron.d.ts)

</details>



## Purpose and Scope

This document details the Electron desktop application implementation of Prompt Optimizer (`packages/desktop`), explaining how the shared core and UI packages are packaged and executed as a native desktop application across Windows, macOS, and Linux platforms. The desktop architecture provides full Node.js capabilities, bypassing browser CORS restrictions and enabling local file storage via `FileStorageProvider` [packages/desktop/main.js:93-97]().

Key technical components include `main.js` initialization [packages/desktop/main.js:1-104](), the `preload.js` context-bridge IPC layer [packages/desktop/preload.js:1-100](), window lifecycle management, dynamic native context menus, dual-channel auto-updates with manual-release policy guardrails [packages/desktop/config/update-delivery-policy.js:35-46](), network settings configuration [packages/desktop/config/network-settings.js:56-99](), model network routing [packages/desktop/config/model-network.js:6-91](), safe shutdown handlers with emergency exit timers [packages/desktop/main.js:215-221](), native image conversion [packages/desktop/main.js:105-106](), remote storage IPC [packages/desktop/main.js:61-61](), page zoom restoration [packages/desktop/config/page-zoom.js:56-60](), and asynchronous IPC handler routing [packages/desktop/main.js:32-62]().

Sources: [packages/desktop/main.js:93-97](), [packages/desktop/main.js:1-104](), [packages/desktop/preload.js:1-100](), [packages/desktop/config/update-delivery-policy.js:35-46](), [packages/desktop/main.js:215-221](), [packages/desktop/main.js:105-106](), [packages/desktop/main.js:61-61](), [packages/desktop/config/page-zoom.js:56-60](), [packages/desktop/main.js:32-62]()

## Architecture Overview

The Electron desktop application implements a secure three-tier architecture separating the sandboxed renderer process (Chromium) from privileged Node.js services in the main process via an isolated preload bridge (`preload.js`) [packages/desktop/preload.js:1-100]().

### Three-Tier Architecture and Data Flow

Title: "Three-Tier Architecture and IPC Data Flow"
```mermaid
graph TB
    subgraph RendererProcess["RendererProcess(Chromium)"]
        VueApp["PromptOptimizerApp"]
        ElectronProxies["ElectronLLMProxy"]
        WindowAPI["window.electronAPI"]
    end
    
    subgraph PreloadScript["PreloadScript(Bridge)"]
        ContextBridge["contextBridge.exposeInMainWorld"]
        IPCRenderer["ipcRenderer.invoke"]
        SafeSerialization["safeSerialize"]
    end
    
    subgraph MainProcess["MainProcess(Node.js)"]
        MainJS["packages/desktop/main.js"]
        IPCMain["ipcMain.handle"]
        CoreServices["ModelManager"]
        FileStorage["FileStorageProvider"]
        RemoteStorage["remote-storage.js"]
        NativeImage["nativeImage"]
    end
    
    VueApp --> ElectronProxies
    ElectronProxies --> WindowAPI
    WindowAPI --> ContextBridge
    ContextBridge --> IPCRenderer
    IPCRenderer -->|"IPC Channel"| IPCMain
    IPCMain --> MainJS
    MainJS --> CoreServices
    MainJS --> RemoteStorage
    CoreServices --> FileStorage
    MainJS --> NativeImage
    
    FileStorage -->|"fs/promises"| Disk["Filesystem"]
```

Sources: [packages/desktop/main.js:32-41](), [packages/desktop/preload.js:1-100](), [packages/desktop/main.js:116-132](), [packages/desktop/main.js:61-61](), [packages/core/src/services/llm/electron-proxy.ts:10-19]()

### Process Responsibilities

| Process | Code Entity / Module | Responsibility | Security Level | Storage Access |
|---------|---------------------|---------------|----------------|----------------|
| **Main Process** | `packages/desktop/main.js` | Core services initialization, IPC handling, file I/O, system proxy resolution, remote storage, native image conversion | Full Node.js privileges | Direct filesystem access via `FileStorageProvider` |
| **Preload Script** | `packages/desktop/preload.js` | Secure IPC bridge, API exposure via `contextBridge`, error normalization, stream ID generation | Restricted context with access to Node.js and DOM | None (pure message bridge) |
| **Renderer Process** | `packages/ui/src/App.vue` | Vue UI rendering, user interaction, proxy-based service access | Sandboxed Chromium environment | IndexedDB (`PromptOptimizerImageDB`) and Proxy access to Main |

Sources: [packages/desktop/main.js:32-41](), [packages/desktop/preload.js:91-100](), [packages/desktop/main.js:61-61](), [packages/core/src/services/llm/electron-proxy.ts:10-19]()

## Main Process Service Initialization & FileStorageProvider

The main entry point `packages/desktop/main.js` initializes logging (`ConsoleLogger`), global error handlers, environment variables (`.env` and `.env.local`), and core business services [packages/desktop/main.js:20-79](). 

### Service Instantiation Flow

Title: "Service Instantiation Flow"
```mermaid
sequenceDiagram
    participant App as "app.whenReady()"
    participant Init as "main.js"
    participant Storage as "FileStorageProvider"
    participant Core as "CoreServices"
    participant Remote as "setupRemoteStorageHandlers"
    participant IPC as "ipcMain.handle()"
    
    App->>Init: "app.whenReady() resolved"
    Init->>Storage: "new FileStorageProvider(userDataPath)"
    
    Init->>Core: "createModelManager(storage)"
    Init->>Core: "createLLMService(modelManager)"
    Init->>Core: "createImageUnderstandingService()"
    Init->>Core: "createPromptService()"
    Init->>Core: "createImageService()"
    
    Init->>Remote: "setupRemoteStorageHandlers()"
    
    Init->>IPC: "ipcMain.handle('llm-sendMessage')"
    Init->>IPC: "ipcMain.handle('image-understanding-understand')"
    Init->>IPC: "ipcMain.handle('remote-storage:invoke')"
```

Sources: [packages/desktop/main.js:82-104](), [packages/desktop/main.js:61-61](), [packages/desktop/main.js:93-104]()

The `FileStorageProvider` binds directly to `app.getPath('userData')`, providing persistent JSON storage for models, templates, preferences, and prompt histories. Startup safety checks (`runStorageStartupSafetyCheck`) and recovery report writers (`writeStartupRepairReport`) run during early initialization to guard against corrupted preference states [packages/desktop/main.js:93-99]().

Sources: [packages/desktop/main.js:93-99](), [packages/core/src/services/llm/electron-proxy.ts:10-19]()

## IPC Communication, Routing, & Async Handlers

The preload script (`packages/desktop/preload.js`) exposes a secure API under `window.electronAPI` using `contextBridge.exposeInMainWorld` [packages/desktop/preload.js:91-100]().

### IPC Error Normalization and Serialization
- `safeSerialize(obj)`: Cleans Vue reactive proxies into plain JavaScript objects before they cross the IPC boundary [packages/desktop/main.js:116-132]().
- `createIpcError(payload)`: Inspects error payloads coming from the main process, extracting structured `code` and `params` so that the renderer UI can translate them via `getI18nErrorMessage` [packages/desktop/preload.js:46-81]().
- **Async IPC Routing**: Data management and import/export IPC handlers run asynchronously in the main process to prevent blocking the UI thread during large bundle reads/writes [packages/desktop/main.js:32-62]().

### Streaming IPC Pattern
Streaming LLM requests are multiplexed using unique `streamId` strings generated by `generateStreamId()` [packages/desktop/preload.js:42-44]() to route chunk events back to specific renderer listeners.

| Renderer Callback | Preload Listener Channel | Purpose |
|-------------------|--------------------------|---------|
| `onContent` | `stream-content-${streamId}` | Main text generation chunks |
| `onThinking` | `stream-thinking-${streamId}` | Reasoning/Thinking tokens |
| `onToolCall` | `stream-tool-call-${streamId}` | Tool call invocation arguments |
| `onFinish` | `stream-finish-${streamId}` | Stream completion signal |
| `onError` | `stream-error-${streamId}` | Error propagation |

Sources: [packages/desktop/preload.js:42-81](), [packages/desktop/preload.js:152-185](), [packages/ui/src/types/electron.d.ts:124-130]()

## Image Input Converter & Image Understanding IPC

For multimodal testing and evaluations, image inputs are processed by `convertImageInputWithElectronNativeImage` in `main.js` [packages/desktop/main.js:105-106]().

### Image Normalization Flow

Title: "Image Normalization Flow"
```mermaid
graph LR
    Input["ImageInput"] --> Check{"Valid Base64?"}
    Check -- Yes --> DataURL["BuildDataURL"]
    DataURL --> Create["nativeImage.createFromDataURL"]
    Create --> IsEmpty{"isEmpty?"}
    IsEmpty -- No --> ToPNG["image.toPNG()"]
    ToPNG --> Output["NormalizedPNG"]
    IsEmpty -- Yes --> Null["ReturnNull"]
    Check -- No --> Null
```

Sources: [packages/desktop/main.js:105-106]()

This converted output is routed through `image-understanding-understand` IPC channel, handled by `ElectronImageUnderstandingServiceProxy` in the renderer and processed by `imageUnderstandingService` in the main process [packages/core/src/types/electron.d.ts:141-143]().

Sources: [packages/desktop/main.js:105-106](), [packages/core/src/types/electron.d.ts:141-143]()

## Network Settings and Model Network Dispatcher

The desktop app includes a dedicated network routing subsystem that manages proxy configurations independently from general application preferences.

- **`NetworkSettingsStore`**: Manages network configurations stored in `model-network-settings.json` under the user data directory [packages/desktop/config/network-settings.js:56-63](). It supports three modes: `system`, `direct`, and `manual` [packages/desktop/config/network-settings.js:13-16](), alongside custom domain bypass rules (`bypassRules`) [packages/desktop/config/network-settings.js:27-40]().
- **`ModelNetworkDispatcher`**: Extends Node.js event emitters and integrates with `AsyncLocalStorage` to dynamically route model fetch, connection test, and generation requests [packages/desktop/config/model-network.js:6-25](). It evaluates system proxy rules or initializes dedicated `ProxyAgent` and `Socks5ProxyAgent` instances per proxy URL [packages/desktop/config/model-network.js:35-58]().

Sources: [packages/desktop/config/network-settings.js:56-99](), [packages/desktop/config/model-network.js:6-91]()

## Remote Storage IPC Integration

Remote storage backup operations (S3, WebDAV, Cloudflare R2) are handled by `packages/desktop/remote-storage.js` and registered in the main process via `setupRemoteStorageHandlers()` [packages/desktop/main.js:61-61](). The renderer calls these handlers over the `remote-storage:invoke` IPC channel [packages/desktop/preload.js:24-24](), enabling encrypted cloud backups and synchronization without browser CORS restrictions.

Sources: [packages/desktop/main.js:61-61](), [packages/desktop/preload.js:24-24]()

## Auto-Updater and Delivery Policy

The desktop application integrates `electron-updater` with a dual-channel update model (Stable and Prerelease) and platform-specific delivery policies [packages/desktop/main.js:33-46]().

### Updater Architecture and Manual-Release Policy

Title: "Updater Architecture and Policy Guard"
```mermaid
graph TB
    UpdaterModal["UpdaterModal.vue"] --> IPCInvoke["ipcRenderer.invoke(UPDATE_START_DOWNLOAD)"]
    IPCInvoke --> IPCMainHandler["ipcMain.handle(UPDATE_START_DOWNLOAD)"]
    IPCMainHandler --> PolicyCheck{"isManualReleaseDelivery"}
    PolicyCheck -- Yes --> ManualError["Throw createManualUpdateRequiredError"]
    PolicyCheck -- No --> AutoUpdaterExec["autoUpdater.downloadUpdate"]
    
    AutoUpdaterExec --> EventEmit["autoUpdater.on(download-progress)"]
    EventEmit --> RendererListener["ipcRenderer.send(update-download-progress)"]
```

Sources: [packages/desktop/main.js:33-46](), [packages/ui/src/components/UpdaterModal.vue:90-98]()

- **Manual-Release Policy**: Mutating updater entry points (Start Download, Install, Download Specific Version) are guarded by `isManualReleaseDelivery()` to prevent silent failures on unsigned platforms [packages/desktop/config/update-delivery-policy.js:43-46]().
- **Unified Check**: `UPDATE_CHECK_ALL_VERSIONS` fetches stable and prerelease update statuses concurrently, returning an `UpdateDelivery` configuration object [packages/ui/src/types/electron.d.ts:50-79]().
- **State Locks**: Mutating and checking actions use state flags with `finally` blocks to ensure operation locks are never orphaned on error [packages/ui/src/components/UpdaterModal.vue:93-154]().

Sources: [packages/desktop/config/update-delivery-policy.js:35-46](), [packages/ui/src/components/UpdaterModal.vue:21-31](), [packages/desktop/config/constants.js:8-26]()

## Page Zoom Restoration & Context Menus

### Page Zoom
The desktop app restores visual page zoom persistence across sessions using `VISUAL_ZOOM_LIMITS` and `applyPageZoomAction` [packages/desktop/main.js:56-60](), mapped to application menu shortcuts in `packages/desktop/config/app-menu.js` [packages/desktop/main.js:52-54]().

### Native Context Menus
Since Electron does not provide default right-click context menus for input fields in Chromium, `main.js` listens to window `context-menu` events and constructs native menus (`Menu.buildFromTemplate`) for text editing actions [packages/desktop/main.js:32-62](). Menu text is localized via `uiLocale` synchronized from the renderer via `app.setLocale` [packages/ui/src/types/electron.d.ts:35-38]().

Sources: [packages/desktop/main.js:56-60](), [packages/desktop/main.js:52-54](), [packages/desktop/main.js:32-62](), [packages/ui/src/types/electron.d.ts:35-38]()

## Safe Shutdown Procedures & Window Lifecycle

To protect user data from corruption during termination, the main process intercepts the `before-quit` application event to execute safe shutdown routines [packages/desktop/main.js:207-221]().

### Shutdown Sequence

Title: "Application Shutdown Sequence"
```mermaid
sequenceDiagram
    participant User as "User / OS"
    participant App as "app.on(before-quit)"
    participant Storage as "FileStorageProvider"
    participant Updater as "isUpdaterQuitting"
    participant Exit as "app.quit()"
    
    User->>App: "Quit Command"
    App->>Updater: "check isUpdaterQuitting"
    Updater -- Yes --> Exit: "Skip flush"
    Updater -- No --> Storage: "Flush buffers"
    Storage->>Exit: "Clean Exit"
    Note over App,Exit: "Emergency Timer (10s fallback)"
```

Sources: [packages/desktop/main.js:207-221]()

- **`isQuitting` Flag**: Prevents duplicate save/quit cycles [packages/desktop/main.js:207-207]().
- **`isUpdaterQuitting` Flag**: Bypasses local data flush when exiting specifically to install an update package [packages/desktop/main.js:208-208]().
- **Emergency Exit Timer**: A 10-second `EMERGENCY_EXIT_TIME` timer forces process termination (`app.exit(1)`) if storage buffer flushing hangs or deadlocks [packages/desktop/main.js:211-221]().

Sources: [packages/desktop/main.js:207-221]()

---

# Page: MCP Server Integration

# MCP Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [docs/user/mcp-server.md](docs/user/mcp-server.md)
- [docs/user/mcp-server_en.md](docs/user/mcp-server_en.md)
- [mkdocs/docs/zh/user/mcp-server.md](mkdocs/docs/zh/user/mcp-server.md)
- [packages/core/package.json](packages/core/package.json)
- [packages/extension/package.json](packages/extension/package.json)
- [packages/mcp-server/package.json](packages/mcp-server/package.json)
- [packages/mcp-server/src/index.ts](packages/mcp-server/src/index.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/web/package.json](packages/web/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [site/package.json](site/package.json)
- [site/pnpm-lock.yaml](site/pnpm-lock.yaml)

</details>



## Purpose and Scope

The Model Context Protocol (MCP) server implementation (`@prompt-optimizer/mcp-server`) provides a standardized interface for external AI applications, such as Claude Desktop, to access the prompt optimization capabilities of the Prompt Optimizer [packages/mcp-server/src/index.ts:21-29](). It functions as a bridge between the MCP standard and the project's internal core logic, exposing the `PromptService` functionality through a set of tools managed by `CoreServicesManager` [packages/mcp-server/src/index.ts:59-60]().

The server utilizes an HTTP/Express architecture alongside `StreamableHTTPServerTransport` and `StdioServerTransport` to expose specific tools for prompt refinement, allowing users to optimize user prompts, system prompts, and iterate on existing prompts directly from within their preferred AI chat interface [packages/mcp-server/src/index.ts:28-45]().

Sources: [packages/mcp-server/src/index.ts:21-45](), [packages/mcp-server/src/index.ts:59-60]()

---

## Architecture Overview

The MCP server is a standalone Node.js service that wraps the `@prompt-optimizer/core` package. It is designed for stateless operation, leveraging core services to handle optimization requests on the fly. In production environments like Docker, the server is proxied via Nginx and exposed on `/mcp` [Dockerfile:27-31]().

### MCP Server in System Context (Code Entity Mapping)

The following diagram bridges the conceptual external clients and deployment routing to the actual code entities and configuration files handling the requests.

Title: "MCP Server System Context and Code Entity Mapping"
```mermaid
graph TB
    subgraph External_Natural_Language_Space["External Natural Language Space"]
        CLAUDE["Claude Desktop Client"]
        MCPCLIENT["MCP Inspector / Client"]
    end
    
    subgraph Code_Entity_Space["Code Entity Space"]
        NGINX["nginx.conf<br/>(Docker / Express Proxy)"]
        HEALTHROUTE["registerHealthzRoute<br/>[packages/mcp-server/src/health.ts:22-36]()"]
        INDEXSERVER["createServerInstance<br/>[packages/mcp-server/src/index.ts:47-63]()"]
        CORESVC["CoreServicesManager<br/>[packages/mcp-server/src/adapters/core-services.ts:30-49]()"]
        PROMPTSVC["PromptService<br/>@prompt-optimizer/core"]
    end
    
    CLAUDE -->|"POST /mcp"| NGINX
    MCPCLIENT -->|"HTTP/stdio"| NGINX
    NGINX -->|"proxy_pass /mcp"| INDEXSERVER
    NGINX -->|"proxy_pass /healthz"| HEALTHROUTE
    
    INDEXSERVER -->|"CoreServicesManager.initialize()"| CORESVC
    INDEXSERVER -->|"callToolRequest"| PROMPTSVC
```

Sources: [Dockerfile:27-31](), [packages/mcp-server/src/index.ts:47-63](), [packages/mcp-server/src/health.ts:22-36](), [packages/mcp-server/src/adapters/core-services.ts:30-49]()

---

## MCP Server Internal Structure & Tools

The server is built using `@modelcontextprotocol/sdk` [packages/mcp-server/src/index.ts:33-36](). It supports two primary transport methods: `StreamableHTTPServerTransport` (HTTP) and `StdioServerTransport` (Standard I/O) [packages/mcp-server/src/index.ts:34-35]().

### Key Components and Classes

| Component | File Path | Role |
|-----------|-----------|------|
| `Server` | `packages/mcp-server/src/index.ts` | Main MCP server instance from the SDK, defining tools and request handlers [packages/mcp-server/src/index.ts:49-56](). |
| `registerHealthzRoute` | `packages/mcp-server/src/health.ts` | Provides the `/healthz` endpoint for container health monitoring [packages/mcp-server/src/health.ts:22-36](). |
| `CoreServicesManager` | `packages/mcp-server/src/adapters/core-services.ts` | Orchestrates the singleton lifecycle and initialization of core services [packages/mcp-server/src/adapters/core-services.ts:30-49](). |

### Available Tools

The server exposes three primary tools registered via the MCP schema:
1. `optimize-user-prompt`: Optimizes a user prompt to improve clarity, specificity, and response quality [packages/mcp-server/src/index.ts:86-103]().
2. `optimize-system-prompt`: Optimizes a system prompt to improve role definition, instruction quality, and behavior control [packages/mcp-server/src/index.ts:106-123]().
3. `iterate-prompt`: Iteratively improves an existing prompt based on concrete requirements [packages/mcp-server/src/index.ts:126-146]().

Title: "MCP Tool Execution Sequence"
```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Index as "index.ts"
    participant CoreMgr as "CoreServicesManager"
    participant PromptSvc as "PromptService"
    
    Client->>Index: CallToolRequest ("optimize-user-prompt")
    Index->>CoreMgr: getInstance()
    CoreMgr->>PromptSvc: optimizePrompt({ prompt, templateId })
    PromptSvc-->>CoreMgr: OptimizationResult
    CoreMgr-->>Index: Result Data
    Index-->>Client: ToolResponse (JSON-RPC)
```

Sources: [packages/mcp-server/src/index.ts:33-146](), [packages/mcp-server/src/adapters/core-services.ts:30-49]()

---

## Health Monitoring and `/healthz` Endpoint

The health monitoring system ensures that container environments and reverse proxies can verify the operational readiness of the MCP server.

### Implementation Details
- `registerHealthzRoute`: Registers the `GET /healthz` endpoint on the Express application instance [packages/mcp-server/src/health.ts:22-36]().
- `buildHealthzResponse`: Evaluates the initialization state and individual service health, returning HTTP `200` when fully healthy and `503` when uninitialized or degraded [packages/mcp-server/src/health.ts:12-20]().

Title: "Health Check Verification Flow"
```mermaid
flowchart TD
    REQ["GET /healthz request"] --> CHECK["healthProvider.getHealthStatus()"]
    CHECK --> EVAL{"isHealthyStatus()?"}
    EVAL -->|Yes| RES200["Return HTTP 200 & Status Body"]
    EVAL -->|No| RES503["Return HTTP 503 & Status Body"]
    CHECK -->|Error caught| RESCATCH["Return HTTP 503 & Error Message"]

    subgraph Code_Entity_Space["Code Entity Space"]
        CHECK -.->|Implemented in| HROUTER["registerHealthzRoute<br/>[packages/mcp-server/src/health.ts:22-36]()"]
        EVAL -.->|Implemented in| BBUILD["buildHealthzResponse<br/>[packages/mcp-server/src/health.ts:12-20]()"]
    end
```

Sources: [packages/mcp-server/src/health.ts:1-36](), [packages/mcp-server/src/index.ts:42]()

---

## Configuration and Environment Options

The MCP server relies on environment variables for API keys and operational parameters.

### Configuration Options Reference

| Environment Variable | Default | Description |
|----------------------|---------|-------------|
| `MCP_DEFAULT_MODEL_PROVIDER` | `openai` | Preferred provider for the `mcp-default` model selection [mkdocs/docs/zh/user/mcp-server.md:81](). |
| `MCP_HTTP_PORT` | `3000` | Port for the Express server to listen on [mkdocs/docs/zh/user/mcp-server.md:154](). |
| `MCP_DEFAULT_LANGUAGE` | `zh` | Default prompt template language (`zh` or `en`) [mkdocs/docs/zh/user/mcp-server.md:155](). |
| `MCP_LOG_LEVEL` | `debug` | Logging verbosity (`debug`, `info`, `warn`, `error`) [docs/user/mcp-server_en.md:79-81](). |

### Client Integration (Claude Desktop)
To connect Claude Desktop to the local or Docker-hosted MCP server, configure the `services.json` file under the respective OS configuration directory (`%APPDATA%\Claude\services`, `~/Library/Application Support/Claude/services`, or `~/.config/Claude/services`) [docs/user/mcp-server_en.md:95-114]():

```json
{
  "services": [
    {
      "name": "Prompt Optimizer",
      "url": "http://localhost:8081/mcp"
    }
  ]
}
```

Sources: [mkdocs/docs/zh/user/mcp-server.md:151-156](), [docs/user/mcp-server_en.md:91-118]()

---

# Page: Deployment and Configuration

# Deployment and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/user/README.md](docs/user/README.md)
- [docs/user/context-mode.md](docs/user/context-mode.md)
- [docs/user/context-mode_en.md](docs/user/context-mode_en.md)
- [docs/user/deployment/cloudflare-pages.md](docs/user/deployment/cloudflare-pages.md)
- [docs/user/deployment/cloudflare-pages_en.md](docs/user/deployment/cloudflare-pages_en.md)
- [docs/user/deployment/vercel.md](docs/user/deployment/vercel.md)
- [docs/user/deployment/vercel_en.md](docs/user/deployment/vercel_en.md)
- [mkdocs/docs/en/deployment/web.md](mkdocs/docs/en/deployment/web.md)
- [mkdocs/docs/zh/deployment/web.md](mkdocs/docs/zh/deployment/web.md)
- [vercel.json](vercel.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



This document provides a high-level overview of deployment options, environment configuration patterns, and security considerations across the supported platforms of the Prompt Optimizer repository [README.md:25-58](). The system supports multi-platform targets—including web applications, containerized environments, desktop runtimes, and browser extensions—while sharing a unified core architecture [README.md:25-58]().

**Scope**: This parent page summarizes high-level deployment architectures and common configuration patterns. For deep technical implementation details, refer to the dedicated child pages:
- [Docker Deployment](#5.1) — Document Docker container architecture (Nginx + web app + MCP server), docker-compose configuration, supervisord and config generation scripts, multi-arch builds, environment variables, Basic Auth, and health checks.
- [Vercel and Cloudflare Deployment](#5.2) — Explain Vercel deployment via `vercel.json`, Cloudflare Workers via `wrangler.jsonc`, branch-based control, build commands, SPA rewrites, and access-password middleware (`middleware.js`, `api/auth.js`).
- [Desktop Distribution](#5.3) — Cover GitHub Releases workflow, `electron-builder` configuration, multi-platform builds, installer vs portable versions, auto-update manifests, release-notes generation scripts, and unsigned macOS policy.
- [Environment Configuration and API Keys](#5.4) — Document environment variable patterns (`VITE_*`, `MCP_*`, `ACCESS_*`), API key configuration methods, custom API setup (`VITE_CUSTOM_API_BASE_URL_{name}`), Electron env sync, and Prompt Garden env vars.
- [Security Architecture and CORS](#5.5) — Explain the pure client-side architecture, CORS challenges and solutions (Ollama config, proxy patterns, desktop CORS bypass), mixed content policies, proxy-route removal for SSRF safety, and access-password protection.

Sources: [README.md:25-58](), [docs/user/README.md:1-30]()

---

## Deployment Target Overview

The Prompt Optimizer repository supports four primary deployment pathways, each derived from the monorepo workspace to serve specific operational needs [README.md:25-58](). The frontend static assets, desktop packaging definitions, and container images are generated through modular build pipelines.

Title: "Deployment Artifacts and Distribution Mapping"
```mermaid
graph TB
    subgraph "Monorepo Workspace"
        [MONO]:::node["Prompt Optimizer Monorepo<br/>(pnpm-workspace.yaml)"]
    end
    
    subgraph "Build Artifacts"
        [WEB_DIST]:::node["packages/web/dist<br/>(Vite SPA bundle)"]
        [MCP_DIST]:::node["packages/mcp-server/dist<br/>(Node.js server index.js)"]
        [DESKTOP_PKG]:::node["packages/desktop/dist<br/>(electron-builder package)"]
        [DOCKER_CFG]:::node["docker/ directory<br/>(Dockerfile & compose files)"]
    end
    
    subgraph "Distribution Channels"
        [VERCEL]:::node["vercel.json<br/>(Vercel CDN Edge)"]
        [CLOUDFLARE]:::node["wrangler.jsonc<br/>(Cloudflare Workers/Pages)"]
        [DOCKERHUB]:::node["Docker Hub Registry<br/>(linshen/prompt-optimizer)"]
        [GH_RELEASES]:::node["GitHub Release Workflow<br/>(GitHub Releases)"]
    end
    
    [MONO] --> [WEB_DIST]
    [MONO] --> [MCP_DIST]
    [MONO] --> [DESKTOP_PKG]
    [MONO] --> [DOCKER_CFG]
    
    [WEB_DIST] --> [VERCEL]
    [WEB_DIST] --> [CLOUDFLARE]
    [WEB_DIST] --> [DOCKERHUB]
    [MCP_DIST] --> [DOCKERHUB]
    [DESKTOP_PKG] --> [GH_RELEASES]

    classDef node border-style:solid;
```

Sources: [README.md:25-58](), [docs/user/README.md:1-30]()

---

## 5.1 Docker Deployment

Docker deployment packages the static frontend bundle alongside the Model Context Protocol (MCP) server inside a single container image. Process management is handled by `supervisord`, which coordinates an Nginx reverse proxy routing root HTTP traffic (`/`) to the static SPA assets and API requests (`/mcp`) to the Node.js MCP server runtime [mkdocs/docs/zh/deployment/web.md:9-20]().

Title: "Docker Container Internal Routing Architecture"
```mermaid
graph TB
    subgraph "Container Boundary"
        [PORT]:::node["HTTP Port 8081/28081<br/>(docker-compose.yml)"]
    end
    
    subgraph "Runtime Services"
        [SUPERVISOR]:::node["supervisord<br/>(Process Manager)"]
        [NGINX]:::node["Nginx Reverse Proxy<br/>(/etc/nginx/http.d/)"]
        [STATIC_WEB]:::node["/usr/share/nginx/html<br/>(packages/web/dist)"]
        [MCP_SERVER]:::node["Node.js Server<br/>(packages/mcp-server/dist/index.js)"]
        [HEALTHZ]:::node["/healthz Endpoint<br/>(Container Health Check)"]
    end
    
    [PORT] --> [NGINX]
    [NGINX] -->|"Route /"| [STATIC_WEB]
    [NGINX] -->|"Route /mcp"| [MCP_SERVER]
    [NGINX] -->|"Route /healthz"| [HEALTHZ]
    
    [SUPERVISOR] -.-> [NGINX]
    [SUPERVISOR] -.-> [MCP_SERVER]

    classDef node border-style:solid;
```

For detailed configuration files, container health check endpoints, environment variable injection, and multi-architecture build scripts, see [Docker Deployment](#5.1).

Sources: [README.md:141-152](), [mkdocs/docs/zh/deployment/web.md:9-20]()

---

## 5.2 Vercel and Cloudflare Deployment

The web frontend can be deployed statically to cloud edge networks such as Vercel (configured via `vercel.json`) and Cloudflare Workers/Pages (configured via `wrangler.jsonc`) [vercel.json:1-30](), [mkdocs/docs/zh/deployment/web.md:50-88](). Vercel builds the SPA bundle and redirects client-side routing back to `index.html`, while optionally enforcing password protection through edge middleware (`middleware.js` and `api/auth.js`) [vercel.json:6-14](), [mkdocs/docs/zh/deployment/web.md:73-79](). Cloudflare uses Workers Static Assets routing defined in `wrangler.jsonc` [mkdocs/docs/zh/deployment/web.md:81-88]().

Title: "Vercel Edge Routing and Middleware Architecture"
```mermaid
graph LR
    subgraph "Vercel Edge Network"
        [INCOMING_REQ]:::node["HTTP Request<br/>(Prompt Optimizer URL)"]
        [MIDDLEWARE]:::node["middleware.js<br/>(Access Password Check)"]
    end
    
    subgraph "Serverless Functions"
        [AUTH_API]:::node["api/auth.js<br/>(Password Verification Endpoint)"]
    end
    
    subgraph "Static Storage"
        [INDEX_HTML]:::node["packages/web/dist/index.html<br/>(SPA Entrypoint)"]
    end
    
    [INCOMING_REQ] --> [MIDDLEWARE]
    [MIDDLEWARE] -->|"If Unauthenticated"| [AUTH_API]
    [MIDDLEWARE] -->|"If Authenticated or Public"| [INDEX_HTML]

    classDef node border-style:solid;
```

For details on branch-based deployment controls, build scripts, SPA rewrites, environment variables, and password protection middleware, see [Vercel and Cloudflare Deployment](#5.2).

Sources: [vercel.json:1-30](), [mkdocs/docs/zh/deployment/web.md:50-88](), [docs/user/deployment/vercel.md:47-50]()

---

## 5.3 Desktop Distribution

The desktop application targets Windows, macOS, and Linux using `electron-builder` bundled with GitHub Actions workflows [README.md:25-27](). It supports auto-updates via `electron-updater` for installer formats (`.exe`, `.dmg`, `.AppImage`), while portable archives are provided as companion downloads [README.zh-CN.md:123-128]().

Title: "Desktop Release and Update Pipeline"
```mermaid
graph TB
    subgraph "GitHub Actions CI/CD"
        [RELEASE_YML]:::node["Release Workflow<br/>(Workflow Trigger on v*.*.*)"]
        [RELEASE_NOTES]:::node["scripts/release-notes.js<br/>(Release Notes Generation)"]
    end
    
    subgraph "Build Packaging"
        [ELECTRON_BUILDER]:::node["electron-builder<br/>(Multi-platform packaging)"]
    end
    
    subgraph "Distribution & Updates"
        [GH_RELEASES]:::node["GitHub Releases<br/>(.exe, .dmg, .AppImage)"]
        [ELECTRON_UPDATER]:::node["electron-updater<br/>(In-app Auto-Update)"]
    end
    
    [RELEASE_YML] --> [RELEASE_NOTES]
    [RELEASE_YML] --> [ELECTRON_BUILDER]
    [RELEASE_NOTES] --> [GH_RELEASES]
    [ELECTRON_BUILDER] --> [GH_RELEASES]
    [GH_RELEASES] -.-> [ELECTRON_UPDATER]

    classDef node border-style:solid;
```

For details on tagging strategies, installer vs portable builds, release notes generation scripts, and unsigned macOS distribution policies, see [Desktop Distribution](#5.3).

Sources: [README.md:25-27](), [README.zh-CN.md:123-128]()

---

## 5.4 Environment Configuration and API Keys

Configuration variables are organized by prefixes to dictate where and how they apply (`VITE_*` for frontend build-time injection, `MCP_*` for server-side runtime options, and `ACCESS_*` for authentication control) [mkdocs/docs/zh/deployment/web.md:65-77](), [docs/user/deployment/vercel.md:43-49](). Custom dynamic models are supported via `VITE_CUSTOM_API_KEY_{suffix}` and `VITE_CUSTOM_API_BASE_URL_{suffix}` variables processed during initialization [README.zh-CN.md:106-108]().

Title: "Environment Variable Injection Flow"
```mermaid
graph TB
    subgraph "Configuration Sources"
        [ENV_FILE]:::node[".env / .env.local<br/>(Development & Docker)"]
        [VERCEL_SETTINGS]:::node["Vercel Dashboard<br/>Environment Variables"]
        [WRANGLER]:::node["wrangler.jsonc<br/>(Cloudflare Configuration)"]
    end
    
    subgraph "Build Pipeline"
        [VITE_INJECT]:::node["Vite Build Process<br/>(import.meta.env.* replacement)"]
    end
    
    subgraph "Application Consumption"
        [MODEL_MANAGER]:::node["ModelManager<br/>(API Key Storage & CRUD)"]
        [MCP_SERVER_CFG]:::node["MCP Server<br/>(process.env.MCP_*)"]
    end
    
    [ENV_FILE] --> [VITE_INJECT]
    [VERCEL_SETTINGS] --> [VITE_INJECT]
    [WRANGLER] --> [VITE_INJECT]
    
    [VITE_INJECT] --> [MODEL_MANAGER]
    [ENV_FILE] --> [MCP_SERVER_CFG]

    classDef node border-style:solid;
```

For complete documentation on environment patterns, custom API bases, Electron environment synchronization, and Prompt Garden variables, see [Environment Configuration and API Keys](#5.4).

Sources: [README.zh-CN.md:106-108](), [docs/user/deployment/vercel.md:43-49]()

---

## 5.5 Security Architecture and CORS

The Prompt Optimizer is built around a **pure client-side processing architecture**, meaning user data, history, and configuration reside locally in browser storage (IndexedDB via Dexie) while API requests communicate directly with AI providers [README.md:55](), [mkdocs/docs/zh/deployment/web.md:3-8](). Server-side proxy routes have been removed from the web app to eliminate Server-Side Request Forgery (SSRF) risks [docs/user/deployment/vercel_en.md:85-94]().

Title: "Client-Side Security and Direct Provider Communication"
```mermaid
graph TB
    subgraph "Client Runtime"
        [WEB_BROWSER]:::node["Browser / Desktop App<br/>(Pure Client-Side Processing)"]
        [INDEXED_DB]:::node["IndexedDBStorageProvider<br/>(Local API Keys & History)"]
    end
    
    subgraph "External Providers"
        [AI_PROVIDERS]:::node["AI Service Providers<br/>(OpenAI, Gemini, Ollama, etc.)"]
    end
    
    [WEB_BROWSER] -->|"Direct HTTPS / API Request"| [AI_PROVIDERS]
    [WEB_BROWSER] -.->|"Local Read/Write"| [INDEXED_DB]

    classDef node border-style:solid;
```

For information on addressing CORS challenges (such as Ollama headers and desktop CORS bypass), mixed content policies, proxy-route removal, and access-password protection middleware, see [Security Architecture and CORS](#5.5).

Sources: [README.md:55](), [mkdocs/docs/zh/deployment/web.md:3-8](), [docs/user/deployment/vercel_en.md:85-94]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [docker/nginx.conf](docker/nginx.conf)
- [docker/supervisord.conf](docker/supervisord.conf)
- [docs/deployment/docker-mcp-integration.md](docs/deployment/docker-mcp-integration.md)
- [docs/developer/README.md](docs/developer/README.md)
- [docs/developer/project-structure.md](docs/developer/project-structure.md)
- [docs/user/multi-custom-models.md](docs/user/multi-custom-models.md)
- [docs/user/multi-custom-models_en.md](docs/user/multi-custom-models_en.md)
- [mkdocs/docs/en/deployment/docker-basic.md](mkdocs/docs/en/deployment/docker-basic.md)
- [mkdocs/docs/zh/deployment/docker-advanced.md](mkdocs/docs/zh/deployment/docker-advanced.md)
- [mkdocs/docs/zh/deployment/docker-basic.md](mkdocs/docs/zh/deployment/docker-basic.md)
- [mkdocs/docs/zh/deployment/docker-troubleshooting.md](mkdocs/docs/zh/deployment/docker-troubleshooting.md)
- [packages/core/package.json](packages/core/package.json)
- [packages/extension/package.json](packages/extension/package.json)
- [packages/mcp-server/package.json](packages/mcp-server/package.json)
- [packages/mcp-server/src/index.ts](packages/mcp-server/src/index.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/web/package.json](packages/web/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [site/package.json](site/package.json)
- [site/pnpm-lock.yaml](site/pnpm-lock.yaml)

</details>



This document covers the Docker deployment architecture for Prompt Optimizer, detailing the container process structure managed by `supervisord` [docker/supervisord.conf:1-36](), Docker Compose configurations under `docker/`, runtime configuration generation scripts (`docker/generate-config.sh`), Basic Authentication rules [docker/nginx.conf:22-25](), and health checks (`/healthz`) [docker/nginx.conf:122-131]().

---

## Purpose and Scope

The Docker deployment strategy packages the entire application stack into a self-contained unit capable of running both the static web frontend (`packages/web`) and the Model Context Protocol (MCP) server (`packages/mcp-server`) [Dockerfile:24-31](). This page details the container image layers, multi-process management via `supervisord`, Nginx reverse proxying, environment variable injection, and security configurations.

Sources: [Dockerfile:1-63](), [docker/nginx.conf:1-174](), [docker/supervisord.conf:1-36]()

---

## 1. Container Architecture and Process Management

The Docker deployment utilizes a multi-stage Alpine/Node base image to compile the monorepo packages and package them alongside Nginx and `supervisor` [Dockerfile:1-63](). Inside the runtime container, `supervisord` acts as the process manager (`[supervisord]` block in `docker/supervisord.conf`) maintaining two primary background services:
1. **Nginx**: Serves the compiled static Single Page Application (SPA) files from `/usr/share/nginx/html` and reverse-proxies API or protocol requests [docker/nginx.conf:27-31](), [docker/nginx.conf:81-120]().
2. **Node.js MCP Server**: Executes the compiled MCP server distribution (`dist/start.cjs`) over HTTP transport listening on port `3000` [docker/supervisord.conf:16-28](), [packages/mcp-server/src/index.ts:33-45]().

### Runtime Architecture Diagram (Code Entity Mapping)

```mermaid
graph TB
    subgraph "ContainerRuntime" ["Docker Container (linshen/prompt-optimizer)"]
        subgraph "ProcessManagement" ["Process Management Layer"]
            SUPERVISOR["supervisord<br/>docker/supervisord.conf"] --> NGINX_PROC["nginx -g 'daemon off;'<br/>docker/nginx.conf"]
            SUPERVISOR --> MCP_PROC["node dist/start.cjs<br/>--transport=http --port=3000<br/>packages/mcp-server"]
        end

        subgraph "WebServer" ["Nginx Server Layer"]
            NGINX_CONF["nginx.conf<br/>docker/nginx.conf"]
            STATIC_ROOT["/usr/share/nginx/html"]
        end

        subgraph "MCPServer" ["MCP Server Layer"]
            MCP_ENTRY["dist/start.cjs<br/>packages/mcp-server/src/index.ts"]
            HEALTH_EP["/healthz<br/>packages/mcp-server/src/health.ts"]
        end

        subgraph "InitializationScripts" ["Entrypoint Scripts"]
            GEN_CONF["generate-config.sh<br/>docker/generate-config.sh"]
            GEN_AUTH["generate-auth.sh<br/>docker/generate-auth.sh"]
        end
    end

    subgraph "ExternalTraffic" ["External Traffic"]
        BROWSER["Web Browser<br/>(SPA / Basic Auth)"]
        MCP_CLIENT["MCP Client<br/>(/mcp No Auth)"]
    end

    BROWSER --> NGINX_PROC
    MCP_CLIENT --> NGINX_PROC
    NGINX_PROC -.-> MCP_PROC
    NGINX_PROC -.-> HEALTH_EP
    GEN_CONF -.-> NGINX_CONF
    GEN_AUTH -.-> NGINX_CONF

    style SUPERVISOR fill:none,stroke:#000,stroke-width:1px
    style NGINX_PROC fill:none,stroke:#000,stroke-width:1px
    style MCP_PROC fill:none,stroke:#000,stroke-width:1px
```

Sources: [Dockerfile:1-63](), [docker/nginx.conf:1-174](), [docker/supervisord.conf:1-36](), [packages/mcp-server/src/index.ts:33-45]()

---

## 2. Docker Compose and Environment Configuration

Container orchestration is managed using configurations found in the `docker/` directory [mkdocs/docs/zh/deployment/docker-basic.md:50-57](). 
- **Production Composition**: References pre-built images or builds via the main `Dockerfile`, exposing ports and mapping volume mounts for persistent configurations.
- **Development Composition (`docker/docker-compose.dev.yml`)**: Builds directly from local monorepo sources, loads environment overrides via `.env.local`, and injects `host.docker.internal:host-gateway` rules.

### Request Routing & Custom Models Data Flow Diagram

```mermaid
graph TD
    subgraph "ClientSpace" ["Client Request Space"]
        REQ_WEB["HTTP GET /<br/>packages/web"]
        REQ_MCP["HTTP POST /mcp<br/>packages/mcp-server/src/index.ts"]
    end

    subgraph "NginxProxy" ["Nginx Routing Layer (nginx.conf)"]
        MATCH_ROOT["location /<br/>Basic Auth Checked"]
        MATCH_MCP["location ^~ /mcp<br/>auth_basic off"]
    end

    subgraph "BackendExecution" ["Container Backend"]
        STATIC_FILES["Static SPA Files<br/>/usr/share/nginx/html"]
        PROXY_PASS["proxy_pass http://localhost:3000<br/>packages/mcp-server"]
    end

    REQ_WEB --> MATCH_ROOT
    REQ_MCP --> MATCH_MCP
    MATCH_ROOT --> STATIC_FILES
    MATCH_MCP --> PROXY_PASS

    style REQ_WEB fill:none,stroke:#000,stroke-width:1px
    style REQ_MCP fill:none,stroke:#000,stroke-width:1px
    style MATCH_ROOT fill:none,stroke:#000,stroke-width:1px
    style MATCH_MCP fill:none,stroke:#000,stroke-width:1px
```

Sources: [docker/nginx.conf:27-145](), [docker/supervisord.conf:16-28](), [mkdocs/docs/zh/deployment/docker-basic.md:50-94]()

---

## 3. Configuration Generation Scripts (`generate-config.sh` & `generate-auth.sh`)

During container initialization, entrypoint scripts execute under `/docker-entrypoint.d/` [Dockerfile:45-46]():
- **`40-generate-config.sh`**: Scans container environment variables matching `VITE_*` and generates a runtime `config.js` script inside the Nginx web root. This allows the client-side SPA to access environment parameters without triggering a rebuild.
- **`30-generate-auth.sh`**: Inspects `ACCESS_USERNAME` and `ACCESS_PASSWORD` environmental settings to create htpasswd entries via `apache2-utils`, dynamically configuring Nginx authentication blocks.

Sources: [Dockerfile:15-16](), [Dockerfile:45-58](), [docker/nginx.conf:71-142]()

---

## 4. Basic Authentication and Route Exemptions

Optional HTTP Basic Authentication protects the frontend user interface when `ACCESS_PASSWORD` is supplied [mkdocs/docs/zh/deployment/docker-basic.md:129-138]():
- **Authentication Enforcement**: Nginx references an `auth.conf` include on the root SPA locations (`location /`) [docker/nginx.conf:140-145]().
- **Route Exemptions**: The `/mcp` proxy location and `/healthz` check explicitly override this directive with `auth_basic off;`, permitting external MCP clients and health probes to bypass authentication [docker/nginx.conf:81-131]().

```nginx
    location ^~ /mcp {
        # 禁用Basic认证，MCP服务器无需Web访问认证
        auth_basic off;
        proxy_pass http://localhost:3000;
        ...
    }

    location = /healthz {
        auth_basic off;
        proxy_pass http://localhost:3000/healthz;
    }
```

Sources: [docker/nginx.conf:81-131](), [docker/nginx.conf:140-145](), [mkdocs/docs/zh/deployment/docker-basic.md:129-138]()

---

## 5. Health Checks, Multi-Arch Builds, and Monitoring

System availability and liveness probes are handled through dedicated container hooks:
- **Health Probe Endpoint**: The MCP server registers a `/healthz` route verifying internal service readiness [docker/nginx.conf:122-131](), [packages/mcp-server/src/index.ts:42]().
- **Nginx Reverse Proxy**: Incoming `GET /healthz` requests hit Nginx and are forwarded internally to `http://localhost:3000/healthz` [docker/nginx.conf:122-131]().
- **Process Logging**: Logs from Nginx and the Node.js process are aggregated by `supervisord` into stdout/stderr streams or specific log files under `/var/log/supervisor/` [docker/supervisord.conf:1-28]().

Sources: [docker/nginx.conf:122-131](), [docker/supervisord.conf:1-28](), [packages/mcp-server/src/index.ts:42]()

---

# Page: Vercel and Cloudflare Deployment

# Vercel and Cloudflare Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/user/README.md](docs/user/README.md)
- [docs/user/context-mode.md](docs/user/context-mode.md)
- [docs/user/context-mode_en.md](docs/user/context-mode_en.md)
- [docs/user/deployment/cloudflare-pages.md](docs/user/deployment/cloudflare-pages.md)
- [docs/user/deployment/cloudflare-pages_en.md](docs/user/deployment/cloudflare-pages_en.md)
- [docs/user/deployment/vercel.md](docs/user/deployment/vercel.md)
- [docs/user/deployment/vercel_en.md](docs/user/deployment/vercel_en.md)
- [middleware.js](middleware.js)
- [mkdocs/docs/en/deployment/web.md](mkdocs/docs/en/deployment/web.md)
- [mkdocs/docs/zh/deployment/web.md](mkdocs/docs/zh/deployment/web.md)
- [scripts/middleware-auth.test.mjs](scripts/middleware-auth.test.mjs)
- [vercel.json](vercel.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



## Purpose and Scope

This document covers the cloud hosting and deployment configurations for the Prompt Optimizer web application (`@prompt-optimizer/web`). It details static single-page application (SPA) builds on **Vercel** via `vercel.json` and **Cloudflare Workers / Pages** via `wrangler.jsonc`. It explains build pipelines, branch-based deployment controls, SPA routing rewrites, and Vercel's serverless access-password protection mechanism (`middleware.js` and `api/auth.js`), with a focus on exact-path authentication security enforcement.

For containerized deployments, see [5.1 Docker Deployment](). For desktop packaging, see [5.3 Desktop Distribution](). For general environment settings, see [5.4 Environment Configuration and API Keys]().

Sources: [vercel.json:1-30](), [middleware.js:1-11](), [docs/user/deployment/web.md:55-144]()

## Deployment Architecture and Code Entities

Prompt Optimizer deploys its web frontend as a pure client-side SPA across serverless platforms. In both Vercel and Cloudflare environments, model API requests originate directly from the browser to external LLM providers, while hosting platforms manage static asset delivery and edge-level security policies [mkdocs/docs/en/deployment/web.md:3-8](), [docs/user/deployment/vercel_en.md:88-92]().

```mermaid
graph TD
    subgraph "Hosting Targets"
        VercelTarget["VercelDeployment<br/>(vercel.json)"]
        CloudflareTarget["CloudflareWorkers<br/>(wrangler.jsonc)"]
    end

    subgraph "Build Outputs"
        StaticBundle["StaticSPABundle<br/>(packages/web/dist)"]
    end

    subgraph "Edge Security Layers"
        VercelMiddleware["EdgeMiddleware<br/>(middleware.js)"]
        VercelAuthApi["AuthHandler<br/>(api/auth.js)"]
        CloudflareAccess["CloudflareZeroTrust<br/>(CloudflareAccess)"]
    end

    subgraph "Client Runtime"
        AppShell["PromptOptimizerApp<br/>(packages/ui/src/PromptOptimizerApp.vue)"]
        Database["DexieStorageProvider<br/>(IndexedDB)"]
    end

    VercelTarget -- "pnpm build" --> StaticBundle
    CloudflareTarget -- "Wrangler Build" --> StaticBundle
    
    StaticBundle -- "Served by Vercel" --> VercelMiddleware
    VercelMiddleware -- "Exact Path Match (/api/auth)" --> VercelAuthApi
    StaticBundle -- "Served by Cloudflare" --> CloudflareAccess

    VercelMiddleware -- "Forward to SPA" --> AppShell
    CloudflareAccess -- "Forward to SPA" --> AppShell
    AppShell --> Database
```

Sources: [vercel.json:1-30](), [wrangler.jsonc](), [middleware.js:1-63](), [mkdocs/docs/en/deployment/web.md:81-144]()

## Vercel Build Configuration

The Vercel build process is governed by `vercel.json`, which configures monorepo root resolution, output directories, and serverless rewrites [vercel.json:1-30]().

### vercel.json Specifications

| Configuration Key | Value | Purpose |
|------------------|-------|---------|
| `buildCommand` | Conditional bash script | Handles root workspace build vs. extension subdirectory context [vercel.json:3]() |
| `outputDirectory` | `packages/web/dist` | Designates the compiled static SPA location [vercel.json:4]() |
| `installCommand` | Conditional `pnpm install` | Restores monorepo workspace dependencies [vercel.json:5]() |
| `rewrites` | API passthrough & SPA fallback | Routes `/api/*` to serverless functions and fallback routes to `/index.html` [vercel.json:6-15]() |
| `git.deploymentEnabled` | `main: true`, `master: true` | Restricts automated production deployments to designated branches [vercel.json:19-24]() |
| `build.env.VITE_VERCEL_DEPLOYMENT` | `true` | Sets an environment variable during build for Vercel-specific logic [vercel.json:26-28]() |

Sources: [vercel.json:1-30]()

### Build Command Execution

The `buildCommand` in `vercel.json` supports dual build contexts:
1. **Root Context**: Executes `pnpm build`, triggering sequential compilation of `@prompt-optimizer/core`, `@prompt-optimizer/ui`, and `@prompt-optimizer/web` [vercel.json:3]().
2. **Extension Subdirectory Context**: If executed within `packages/extension`, it shifts to the monorepo root, executes the build, and stages web assets by copying `packages/web/dist` into `packages/extension/packages/web/dist` [vercel.json:3]().

Sources: [vercel.json:3](), [vercel.json:5]()

## Branch-Based Deployment Control

Automatic production deployments are restricted to the `main` and `master` branches using the `git.deploymentEnabled` configuration [vercel.json:19-24](). This prevents feature branches or pull requests from generating unintended production deployments. The `github.silent` setting suppresses verbose commit notifications [vercel.json:16-18]().

Sources: [vercel.json:16-24]()

## Cloudflare Workers and Pages Deployment

In addition to Vercel, the application supports deployment to **Cloudflare Workers** using static asset bindings configured in `wrangler.jsonc` [mkdocs/docs/en/deployment/web.md:81-144]().

### Cloudflare Build & Static Assets Integration
- **Build Command**: Cloudflare builds the frontend using monorepo workspace commands, outputting artifacts to `packages/web/dist` [mkdocs/docs/en/deployment/web.md:118-119](). For Cloudflare Pages, the build command is `pnpm -F @prompt-optimizer/core build && pnpm -F @prompt-optimizer/ui build && pnpm -F @prompt-optimizer/web build` [mkdocs/docs/en/deployment/web.md:118-119]().
- **Static Asset Routing**: `wrangler.jsonc` maps `packages/web/dist` as the Workers Static Assets directory, automatically serving HTML, JS, CSS, and media assets.
- **SPA Routing Fallbacks**: Single-page application routing within Cloudflare Workers relies on static asset fallback rules directing missing asset requests back to `index.html`.
- **Access Control**: Rather than custom middleware, access restriction on Cloudflare is managed via Cloudflare Zero Trust / Cloudflare Access rules applied at the domain level [mkdocs/docs/en/deployment/web.md:133-136]().

Sources: [mkdocs/docs/en/deployment/web.md:81-144]()

## Access-Password Middleware and Authentication

For Vercel deployments, optional password protection is enforced via Edge Middleware (`middleware.js`) and a serverless authentication handler (`api/auth.js`) [middleware.js:1-63]().

### Middleware Implementation and Exact-Path Security

1.  **Request Interception**: Incoming requests are evaluated against the matcher glob pattern defined in `config.matcher` [middleware.js:1-11](). This pattern `'/((?!_next/static|_next/image|favicon.ico|assets/|.*\\.).*)'` matches all paths except static resources [middleware.js:9]().
2.  **Exact-Path Bypass**: The authentication endpoint `/api/auth` is explicitly exempted using strict equality (`pathname === '/api/auth'`) rather than prefix matching [middleware.js:17-20](). This prevents path traversal bypasses (e.g., `/api/auth-bypass`) [scripts/middleware-auth.test.mjs:34-52]().
3.  **Cookie Verification**: When `ACCESS_PASSWORD` is defined in the environment [middleware.js:23](), the middleware inspects incoming cookies for `vercel_access_token` and validates its value against `ACCESS_PASSWORD` [middleware.js:31-44]().
4.  **Auth Challenge Page**: Unauthenticated requests receive an inline HTML authentication dialog generated by `generateAuthPage()` with automatic English/Chinese localization based on the `accept-language` header [middleware.js:51-77]().

Sources: [middleware.js:1-63](), [scripts/middleware-auth.test.mjs:1-65]()

### Authentication Data Flow and Code Mapping

```mermaid
sequenceDiagram
    participant Browser as "UserBrowser"
    participant Mw as "EdgeMiddleware<br/>(middleware.js)"
    participant AuthApi as "AuthHandler<br/>(api/auth.js)"
    participant CookieStore as "BrowserCookie<br/>(vercel_access_token)"

    Browser->>Mw: "HTTPRequest(e.g., / or /api/data)"
    Note over Mw: "1. Checkconfig.matcher<br/>2. CheckACCESS_PASSWORDenv"

    alt ACCESS_PASSWORD not configured
        Mw->>Browser: "Bypass&ForwardRequest"
    else Path matches /api/auth exactly
        Mw->>AuthApi: "Forwardto/api/auth"
        AuthApi->>Browser: "ProcessLogin/Logout"
    else Cookie vercel_access_token is valid
        Mw->>Browser: "Bypass&ForwardRequest"
    else Unauthenticated
        Mw->>Browser: "ReturnAuthHTML(generateAuthPage())"
        Browser->>AuthApi: "POST/api/auth{password:'...'}"
        AuthApi->>CookieStore: "SetHttpOnlyCookie(vercel_access_token)"
        AuthApi->>Browser: "JSON{success:true}"
    end
```

Sources: [middleware.js:1-63]()

### Serverless Authentication Endpoint (`api/auth.js`)

The serverless function at `api/auth.js` manages credential verification and cookie persistence:
-   **`POST /api/auth`**: Validates the payload password against `process.env.ACCESS_PASSWORD`. Upon success, sets an `HttpOnly`, `SameSite=Strict` cookie named `vercel_access_token` with a 7-day expiration (`Max-Age=604800`).
-   **`GET /api/auth?action=logout`**: Clears the `vercel_access_token` cookie by setting `Max-Age=0`.
-   **CORS Handling**: Attaches explicit `Access-Control-Allow-Origin` headers and responds to `OPTIONS` preflight requests.

Sources: [middleware.js:1-63]()

---

# Page: Desktop Distribution

# Desktop Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [docs/project/mobile-pwa-release-preparation.md](docs/project/mobile-pwa-release-preparation.md)
- [docs/project/release-channels.md](docs/project/release-channels.md)
- [docs/project/release-notes.md](docs/project/release-notes.md)
- [mkdocs/docs/en/basic/models.md](mkdocs/docs/en/basic/models.md)
- [mkdocs/docs/en/deployment/desktop.md](mkdocs/docs/en/deployment/desktop.md)
- [mkdocs/docs/en/user/testing-evaluation.md](mkdocs/docs/en/user/testing-evaluation.md)
- [mkdocs/docs/zh/basic/models.md](mkdocs/docs/zh/basic/models.md)
- [mkdocs/docs/zh/deployment/desktop.md](mkdocs/docs/zh/deployment/desktop.md)
- [mkdocs/docs/zh/user/testing-evaluation.md](mkdocs/docs/zh/user/testing-evaluation.md)
- [releases/v2.11.2.en.md](releases/v2.11.2.en.md)
- [releases/v2.11.2.zh-CN.md](releases/v2.11.2.zh-CN.md)
- [releases/v2.12.0-beta.1.en.md](releases/v2.12.0-beta.1.en.md)
- [releases/v2.12.0-beta.1.zh-CN.md](releases/v2.12.0-beta.1.zh-CN.md)
- [scripts/release-channel.js](scripts/release-channel.js)
- [scripts/release-channel.test.mjs](scripts/release-channel.test.mjs)
- [scripts/release-notes.js](scripts/release-notes.js)
- [scripts/release-notes.test.mjs](scripts/release-notes.test.mjs)

</details>



## Purpose and Scope

This document describes the automated desktop application distribution system for the Prompt Optimizer codebase. It covers the GitHub Releases workflow, multi-platform builds for Windows, macOS, and Linux using `electron-builder`, installer versus portable/archive artifact formats, auto-update manifests, version tagging strategies, release-notes generation scripts, and the unsigned macOS manual-release policy.

The desktop application is prioritized for users requiring local model access (e.g., Ollama, LM Studio) to bypass browser CORS and mixed-content restrictions by leveraging Electron's main process for network requests.

Sources: [.github/workflows/release.yml:1-15](), [mkdocs/docs/en/deployment/desktop.md:1-12]()

## Release Workflow Architecture

The desktop distribution system utilizes a multi-stage GitHub Actions workflow defined in `.github/workflows/release.yml`. This workflow automates the validation of release notes, building platform-specific installers across runners, generating bilingual release summaries, and publishing draft or live releases.

### Workflow Trigger Configuration

The release workflow supports two primary execution paths:
*   **Push Tags**: Automatically triggered when pushing tags matching `v*.*.*` (stable release) or `v*.*.*-*` (prerelease/beta). [.github/workflows/release.yml:3-7]()
*   **Workflow Dispatch**: Manual execution via the GitHub Actions UI, accepting an explicit `version` input (e.g., `v2.11.8` or `2.11.8`). [.github/workflows/release.yml:8-13]()

Sources: [.github/workflows/release.yml:3-13]()

### Multi-Stage Pipeline

Before platform builders execute, the pipeline enforces quality gates by invoking `.github/workflows/test.yml` to run test suites, repo checks, and VCR replay E2E tests. [.github/workflows/release.yml:24-26](), [.github/workflows/test.yml:43-50]()

Title: "Release Workflow Pipeline"
```mermaid
graph TB
    subgraph "Trigger_Space"
        TAG["push:tags \"v*.*.*\"<br/>.github/workflows/release.yml:3-7"]
        MANUAL["workflow_dispatch:version<br/>.github/workflows/release.yml:8-13"]
    end

    subgraph "Quality_Gate"
        TEST["pnpm test:gate<br/>.github/workflows/test.yml:43-50"]
        VAL["node scripts/release-notes.js check<br/>.github/workflows/release.yml:55-57"]
    end

    subgraph "Parallel_Build_Jobs"
        WIN["build-windows<br/>windows-latest"]
        MAC["build-macos<br/>macos-latest"]
        LINUX["build-linux<br/>ubuntu-latest"]
    end

    subgraph "Release_Publication"
        PREP["prepare-release<br/>.github/workflows/release.yml:60"]
        PUBLISH["Create/Edit Draft Release<br/>gh release create/edit"]
    end

    TAG --> TEST
    MANUAL --> TEST
    TEST --> VAL
    VAL --> PREP
    PREP --> WIN
    PREP --> MAC
    PREP --> LINUX
    WIN --> PUBLISH
    MAC --> PUBLISH
    LINUX --> PUBLISH
```

Sources: [.github/workflows/release.yml:3-60](), [.github/workflows/test.yml:43-50]()

## Multi-Platform Build Configuration and Artifacts

### Platform-Specific Runners and Targets

The project packages the desktop app via `electron-builder` configuration embedded within the desktop workspace. Naming conventions follow standard distribution patterns: `PromptOptimizer-<version>-<os>-<arch>.<ext>`. [mkdocs/docs/en/deployment/desktop.md:17-21]()

| Platform | Runner | Target Formats | Artifact Output Examples |
|----------|--------|----------------|--------------------------|
| Windows x64 | `windows-latest` | `nsis`, `zip` | `PromptOptimizer-win-x64.exe`, `.zip`, `.blockmap` [.github/workflows/release.yml:134-136]() |
| macOS | `macos-latest` | `dmg`, `zip` | `PromptOptimizer-mac-arm64.dmg`, `.zip`, `.blockmap` [mkdocs/docs/en/deployment/desktop.md:27]() |
| Linux x64 | `ubuntu-latest` | `AppImage`, `zip` | `PromptOptimizer-linux-x64.AppImage`, `.zip`, `.blockmap` [mkdocs/docs/en/deployment/desktop.md:28]() |

Sources: [.github/workflows/release.yml:134-136](), [mkdocs/docs/en/deployment/desktop.md:17-29]()

### Dynamic Configuration Injection

Prior to executing builds, GitHub workflow steps dynamically modify `packages/desktop/package.json` to inject precise version strings, Git repository URLs, and publication metadata required by `electron-updater`. [.github/workflows/release.yml:158-188]()

Title: "Dynamic package.json Mutation and Build Entity Association"
```mermaid
graph LR
    subgraph "Code_Entity_Space"
        PKG["packages/desktop/package.json"]
        WFLOW[".github/workflows/release.yml"]
        SCRIPT["scripts/release-notes.js"]
    end

    subgraph "Mutation_Flow"
        EXTRACT["Extract Version<br/>v2.11.8 -> 2.11.8"]
        INJECT_VER["Update pkgJson.version"]
        INJECT_REPO["Update pkgJson.repository.url"]
        INJECT_PUB["Update build.publish.owner/repo"]
    end

    WFLOW -->|Executes in pwsh/bash| EXTRACT
    EXTRACT --> INJECT_VER
    EXTRACT --> INJECT_REPO
    INJECT_REPO --> INJECT_PUB
    INJECT_PUB --> PKG
```

Sources: [.github/workflows/release.yml:74-111](), [.github/workflows/release.yml:158-188]()

## Release Notes Generation and Validation Scripts

The repository uses `scripts/release-notes.js` as the single source of truth for release notes generation and structure validation, enforcing bilingual documentation standards (`en` and `zh-CN`). [docs/project/release-notes.md:5-10]()

### Validation and Rendering Functions

*   `normalizeVersion(value, cwd)`: Validates and strips `v` prefixes from version inputs. [scripts/release-notes.js:44-52]()
*   `validateReleaseArtifacts({ cwd, version })`: Confirms that `releases/vX.Y.Z.en.md` and `releases/vX.Y.Z.zh-CN.md` exist, match heading structures (`## Summary` / `## 概括`, `## Highlights` / `## 亮点`, etc.), and lack placeholder tokens (`TODO`, `TBD`, `待补充`, `XX`). [scripts/release-notes.js:171-232](), [docs/project/release-notes.md:88-99]()
*   `renderGitHubReleaseBody(currentTag, repo)`: Assembles bilingual files into a structured GitHub release markdown body. [scripts/release-notes.js:112-117]()

Title: "Release Note Data Flow and Script Association"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        EN_MD["releases/vX.Y.Z.en.md"]
        ZH_MD["releases/vX.Y.Z.zh-CN.md"]
        CHANGELOG["CHANGELOG.md"]
    end

    subgraph "Code_Entity_Space"
        SCRIPT["scripts/release-notes.js"]
        NORM["normalizeVersion()"]
        VAL["validateReleaseArtifacts()"]
        RENDER["renderGitHubReleaseBody()"]
    end

    subgraph "Output_Space"
        GH_REL["GitHub Release Body"]
    end

    CHANGELOG -->|Verified top entry| VAL
    EN_MD --> VAL
    ZH_MD --> VAL
    SCRIPT --> NORM
    NORM --> VAL
    VAL -->|Valid| RENDER
    RENDER --> GH_REL
```

Sources: [docs/project/release-notes.md:5-12](), [scripts/release-notes.js:44-81](), [scripts/release-notes.js:171-232]()

## Auto-Update Manifests and Version Tagging Strategy

### Auto-Update Manifests

During builds, `electron-builder` generates update manifests (`latest.yml` for Windows, `latest-mac.yml`, and `latest-linux.yml`) containing cryptographic checksums and relative file paths. The frontend component `UpdaterModal.vue` interacts with the Electron main process via IPC events (`UPDATE_CHECK`, `UPDATE_START_DOWNLOAD`) defined in `constants.js`. [packages/desktop/config/constants.js:8-26]()

Sources: [packages/desktop/config/constants.js:8-26]()

### Prerelease Versioning and Tagging Constraints

To ensure version and channel consistency across packages, `scripts/release-channel.js` implements strict parsing and assertion routines:
*   `releaseChannel(value)`: Validates semantic format and computes image tags and prerelease status. [scripts/release-channel.js:7-22]()
*   `validateVersions(...)`: Ensures root, desktop, and extension manifests match the requested tag. [scripts/release-channel.js:24-35]()
*   `assertReleaseState(...)`: Guards against overwriting published releases or utilizing stale drafts. [scripts/release-channel.js:52-62]()

Title: "Release Channel Policy and Version Validation"
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        RC["releaseChannel()"]
        VV["validateVersions()"]
        ARS["assertReleaseState()"]
        VS["validateSource()"]
    end

    subgraph "Policy_Validation"
        INPUT["Requested Version / Tag"]
        ROOT_PKG["root package.json"]
        DESK_PKG["packages/desktop/package.json"]
        EXT_MANIFEST["packages/extension/public/manifest.json"]
    end

    INPUT --> RC
    RC --> VV
    ROOT_PKG --> VV
    DESK_PKG --> VV
    EXT_MANIFEST --> VV
    VV --> VS
    VS --> ARS
```

Sources: [scripts/release-channel.js:7-62](), [docs/project/release-channels.md:7-16]()

### Unsigned macOS Manual-Release Policy

Unsigned macOS builds cannot utilize the standard background `electron-updater` channel due to macOS Gatekeeper quarantine restrictions. The application detects unsigned builds and redirects users to GitHub Releases, supplying manual terminal guidance (`xattr -cr`) via `UpdaterModal.vue`. [mkdocs/docs/en/deployment/desktop.md:38-43]()

Sources: [.github/workflows/release.yml:210-212](), [mkdocs/docs/en/deployment/desktop.md:38-43]()

---

# Page: Environment Configuration and API Keys

# Environment Configuration and API Keys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [env.local.example](env.local.example)
- [mkdocs/docs/en/deployment/docker-advanced.md](mkdocs/docs/en/deployment/docker-advanced.md)
- [packages/core/src/services/model/converter.ts](packages/core/src/services/model/converter.ts)
- [packages/core/src/services/model/model-utils.ts](packages/core/src/services/model/model-utils.ts)
- [packages/core/src/utils/default-env.ts](packages/core/src/utils/default-env.ts)
- [packages/core/src/utils/environment.ts](packages/core/src/utils/environment.ts)
- [packages/core/tests/unit/model/model-utils.test.ts](packages/core/tests/unit/model/model-utils.test.ts)
- [packages/core/tests/unit/utils/environment.test.ts](packages/core/tests/unit/utils/environment.test.ts)
- [packages/extension/vite.config.ts](packages/extension/vite.config.ts)
- [packages/ui/postcss.config.js](packages/ui/postcss.config.js)
- [packages/ui/src/composables/app/useAppPromptGardenImport.ts](packages/ui/src/composables/app/useAppPromptGardenImport.ts)
- [packages/ui/src/integrations/prompt-garden.integration.ts](packages/ui/src/integrations/prompt-garden.integration.ts)
- [packages/ui/src/integrations/registerOptionalIntegrations.ts](packages/ui/src/integrations/registerOptionalIntegrations.ts)
- [packages/ui/src/integrations/types.ts](packages/ui/src/integrations/types.ts)
- [packages/ui/src/styles/index.css](packages/ui/src/styles/index.css)
- [packages/ui/tailwind.config.js](packages/ui/tailwind.config.js)
- [packages/ui/tests/unit/composables/useAppPromptGardenImport.spec.ts](packages/ui/tests/unit/composables/useAppPromptGardenImport.spec.ts)
- [packages/ui/vite.config.ts](packages/ui/vite.config.ts)
- [packages/web/vite.config.ts](packages/web/vite.config.ts)
- [scripts/check-extension-release-secrets.mjs](scripts/check-extension-release-secrets.mjs)

</details>



This document describes the multi-tier configuration system for API keys, model settings, and runtime variables in Prompt Optimizer. The system supports three primary configuration methods: UI-based settings, environment variables (for deployment scenarios like Docker, Vercel, or Cloudflare), and runtime configuration injection. This page covers the configuration architecture, built-in model setup, custom model patterns (`VITE_CUSTOM_API_BASE_URL_{name}`), platform-specific synchronization (Electron, Cloudflare Pages/Workers via `wrangler.jsonc`), and Prompt Garden integration.

Sources: [packages/core/src/utils/environment.ts:1-20](), [env.local.example:1-40]()

## Configuration Architecture Overview

The configuration system is designed with multiple tiers to support different deployment scenarios while maintaining consistent behavior across Web, Desktop (Electron), Chrome Extension, and MCP server platforms.

Title: "Configuration Data Flow and Priority"
```mermaid
graph TB
    subgraph "Configuration Sources (Priority Order)"
        Runtime["window.runtime_config<br/>(Docker injection)<br/>Priority: 3 (Highest)"]
        ProcessEnv["process.env<br/>(Node.js, Electron)<br/>Priority: 2"]
        ImportMeta["import.meta.env<br/>(Vite build-time)<br/>Priority: 1 (Lowest)"]
    end
    
    subgraph "Access Layer"
        GetEnvVar["getEnvVar(key)<br/>packages/core/src/utils/environment.ts"]
    end
    
    subgraph "Configuration Consumers"
        ModelDefaults["getDefaultTextModels()<br/>packages/core/src/services/model/defaults.ts"]
        CustomModelScanner["scanCustomModelEnvVars()<br/>packages/core/src/utils/environment.ts"]
    end
    
    subgraph "Persistence & UI"
        ModelManager["ModelManager<br/>packages/core/src/services/model/manager.ts"]
        Storage["Storage Layer<br/>IndexedDB / File System"]
    end
    
    Runtime -->|"Highest priority"| GetEnvVar
    ProcessEnv -->|"Medium priority"| GetEnvVar
    ImportMeta -->|"Lowest priority"| GetEnvVar
    
    GetEnvVar --> ModelDefaults
    GetEnvVar --> CustomModelScanner
    
    ModelDefaults --> ModelManager
    
    ModelManager --> Storage
```
Sources: [packages/core/src/utils/environment.ts:182-200](), [packages/core/src/utils/default-env.ts:5-10](), [packages/core/src/services/model/defaults.ts:4-6]()

## Configuration Priority System

The system implements a priority logic that determines which configuration source takes precedence. This is critical for supporting both static builds and dynamic Docker environments.

| Priority | Source | Use Case |
|----------|--------|----------|
| **3 (Highest)** | `window.runtime_config` | Docker runtime injection (allows changing keys without rebuilding) |
| **2 (Medium)** | `process.env` | Node.js environments and Electron main process |
| **1 (Lowest)** | `import.meta.env` | Vite build-time variables (embedded in static assets) |

Sources: [packages/core/src/utils/environment.ts:182-236](), [packages/core/src/utils/default-env.ts:5-10]()

## Built-in Model Configuration and Provider Mapping

The system recognizes several built-in providers, each configurable through environment variables following the pattern `VITE_{PROVIDER}_API_KEY`.

Title: "Built-in Provider Mapping to Code Entities"
```mermaid
graph LR
    subgraph "Environment Variables"
        OpenAI["VITE_OPENAI_API_KEY"]
        Gemini["VITE_GEMINI_API_KEY"]
        DeepSeek["VITE_DEEPSEEK_API_KEY"]
        Anthropic["VITE_ANTHROPIC_API_KEY"]
        Cloudflare["VITE_CF_API_TOKEN<br/>VITE_CF_ACCOUNT_ID"]
        Minimax["VITE_MINIMAX_API_KEY"]
        SiliconFlow["VITE_SILICONFLOW_API_KEY"]
        Zhipu["VITE_ZHIPU_API_KEY"]
        Grok["VITE_GROK_API_KEY<br/>VITE_XAI_API_KEY"]
    end
    
    subgraph "Model Defaults Logic"
        TKeys["PROVIDER_ENV_KEYS<br/>packages/core/src/services/model/defaults.ts"]
        TGen["getDefaultTextModels()"]
    end

    subgraph "Adapter Registry"
        TextRegistry["TextAdapterRegistry<br/>packages/core/src/services/llm/adapters/registry.ts"]
        OpenAIAdapter["OpenAIAdapter"]
    end
    
    OpenAI --> TKeys
    Gemini --> TKeys
    DeepSeek --> TKeys
    Anthropic --> TKeys
    Minimax --> TKeys
    SiliconFlow --> TKeys
    Zhipu --> TKeys
    Cloudflare --> TKeys
    Grok --> TKeys

    TKeys --> TGen
    TGen --> TextRegistry
    TextRegistry --> OpenAIAdapter
```
Sources: [packages/core/src/services/model/defaults.ts:13-37](), [packages/core/src/services/llm/adapters/registry.ts:55-93](), [env.local.example:4-72]()

### Automatic Enablement and Required Fields
Models are automatically enabled if their required environment variables are present. The `getDefaultTextModels` function iterates through `PROVIDER_ENV_KEYS` and checks for values using `getFirstEnvValue`.

- **Standard Models**: Usually require just an API Key (e.g., `openai`, `gemini`) [packages/core/src/services/model/defaults.ts:13-28]().
- **Complex Models**: Require multiple fields (e.g., `cloudflare` requires both `apiKey` and `accountId`) [packages/core/src/services/model/defaults.ts:39-42]().

Sources: [packages/core/src/services/model/defaults.ts:81-123](), [env.local.example:9-72]()

## Custom Model Configuration (`VITE_CUSTOM_API_BASE_URL_{name}`)

Beyond built-in providers, the system supports unlimited custom models through a pattern-based convention: `VITE_CUSTOM_API_{TYPE}_{SUFFIX}` (where `{TYPE}` can be `KEY`, `BASE_URL`, `MODEL`, `PARAMS`, or `HEADERS`, and `{SUFFIX}` represents the custom model identifier) [packages/core/src/utils/environment.ts:11-15]().

### Custom Model Environment Variable Pattern

Each custom model requires variables with matching suffixes:

| Variable Pattern | Purpose | Example |
|------------------|---------|---------|
| `VITE_CUSTOM_API_KEY_{suffix}` | API key for authentication | `VITE_CUSTOM_API_KEY_qwen3=ollama-key` |
| `VITE_CUSTOM_API_BASE_URL_{suffix}` | Base URL for API endpoint | `VITE_CUSTOM_API_BASE_URL_qwen3=http://localhost:11434/v1` |
| `VITE_CUSTOM_API_MODEL_{suffix}` | Model identifier | `VITE_CUSTOM_API_MODEL_qwen3=qwen3:8b` |
| `VITE_CUSTOM_API_PARAMS_{suffix}` | (Optional) Extra JSON params | `VITE_CUSTOM_API_PARAMS_qwen3={"temperature":0.3}` |
| `VITE_CUSTOM_API_HEADERS_{suffix}` | (Optional) Extra JSON headers | `VITE_CUSTOM_API_HEADERS_qwen3={"x-auth-token":"abc"}` |

The `suffix` must follow the `SUFFIX_PATTERN` (`/^[a-zA-Z0-9_-]+$/`) and not exceed `MAX_SUFFIX_LENGTH` (50) [packages/core/src/utils/environment.ts:11-13]().

Sources: [packages/core/src/utils/environment.ts:11-37](), [env.local.example:79-117]()

### Custom Model Discovery and Generation

The `scanCustomModelEnvVars` function is responsible for discovering and parsing custom model configurations from environment variables [packages/core/src/utils/environment.ts:11-177]().

Title: "Custom Model Configuration Flow"
```mermaid
graph TD
    EnvVars["Environment Variables<br/>(e.g., VITE_CUSTOM_API_KEY_qwen3)"]
    ScanEnv["scanCustomModelEnvVars()<br/>packages/core/src/utils/environment.ts"]
    ParseSuffix["Extract Suffix<br/>(e.g., 'qwen3')"]
    GroupConfig["Group by Suffix<br/>(CustomModelEnvConfig)"]
    ValidateConfig["validateCustomModelConfig()<br/>packages/core/src/utils/environment.ts"]
    ParseParams["parseCustomModelParams()<br/>packages/core/src/utils/environment.ts"]
    ParseHeaders["parseCustomModelHeaders()<br/>packages/core/src/utils/environment.ts"]
    GenerateTextModelConfig["generateTextModelConfig()<br/>packages/core/src/services/model/model-utils.ts"]
    DynamicModels["Dynamic TextModelConfig<br/>(e.g., custom_qwen3)"]
    ModelManager["ModelManager<br/>(Registers Dynamic Models)"]

    EnvVars --> ScanEnv
    ScanEnv --> ParseSuffix
    ParseSuffix --> GroupConfig
    GroupConfig --> ValidateConfig
    ValidateConfig -- Valid --> ParseParams
    ValidateConfig -- Valid --> ParseHeaders
    ParseParams --> GenerateTextModelConfig
    ParseHeaders --> GenerateTextModelConfig
    GenerateTextModelConfig --> DynamicModels
    DynamicModels --> ModelManager

    ValidateConfig -- Invalid --> ErrorLog["Log Warning/Error"]
    ParseParams -- Invalid JSON --> ErrorLog
    ParseHeaders -- Invalid JSON --> ErrorLog
```
Sources: [packages/core/src/utils/environment.ts:11-177](), [packages/core/src/services/model/model-utils.ts:31-140]()

### Validation Logic
The `validateCustomModelConfig` function ensures that all required fields (`apiKey`, `baseURL`, `model`) are present and valid [packages/core/src/utils/environment.ts:75-122](). It also sanitizes `params` by removing forbidden keys like `model`, `messages`, and `stream` [packages/core/src/utils/environment.ts:124-154](). Invalid JSON for `PARAMS` or `HEADERS` results in a warning, ignoring the parameter while keeping the model registered if other required fields are valid [packages/core/tests/unit/utils/environment.test.ts:110-149]().

Sources: [packages/core/src/utils/environment.ts:75-177](), [packages/core/tests/unit/utils/environment.test.ts:110-149]()

### Display Names
The `generateCustomModelName` function formats the `suffix` into a user-friendly display name for the UI (e.g., `qwen2_5` becomes `Qwen2.5`, and `claude_local` becomes `Claude Local`) [packages/core/src/services/model/model-utils.ts:19-28]().

Sources: [packages/core/src/services/model/model-utils.ts:19-28](), [env.local.example:79-121]()

## Platform-Specific Environment Handling

### Electron Environment Synchronization
In the Desktop application, environment variables are synchronized between processes:
1.  **Detection**: The renderer process detects the Electron environment via `isRunningInElectron` which checks for `VITE_APP_PLATFORM`, `window.electronAPI`, or `process.versions.electron` [packages/core/src/utils/environment.ts:205-236]().
2.  **Environment Variable Access**: The `getEnvVar` function retrieves environment variables, prioritizing `window.runtime_config` (for Docker), then `process.env` (for Node.js/Electron main process), and finally `import.meta.env` (for Vite build-time) [packages/core/src/utils/environment.ts:182-200]().

Sources: [packages/core/src/utils/environment.ts:182-236](), [docs/developer/desktop-developer-guide.md:20-51]()

### Cloudflare Pages/Workers Deployment (`wrangler.jsonc`)
Deployment on Cloudflare utilizes `wrangler.jsonc` for static asset configuration and SPA routing fallbacks [docs/user/deployment/cloudflare-pages.md:1-15]().

Sources: [docs/user/deployment/cloudflare-pages.md:1-15]()

## Prompt Garden and MCP Server Configuration

### Prompt Garden Integration Variables
Prompt Garden integration is controlled via specific environment variables:
-   `VITE_ENABLE_PROMPT_GARDEN_IMPORT`: Flag to enable/disable import integration (defaults to `'1'`) [env.local.example:33-38]().
-   `VITE_PROMPT_GARDEN_BASE_URL`: URL of the Prompt Garden instance (defaults to `https://garden.always200.com`) [env.local.example:33-38]().

Sources: [env.local.example:33-38](), [packages/ui/src/integrations/prompt-garden.integration.ts:1-33]()

### MCP Server Variables and Access Control
The Model Context Protocol (MCP) server utilizes variables prefixed with `MCP_` for port configuration and default provider selection [env.local.example:123-141]():
-   `MCP_HTTP_PORT`: Port for the HTTP/Express server (default `3000`) [env.local.example:131-132]().
-   `MCP_DEFAULT_MODEL_PROVIDER`: Preferred provider (e.g., `openai`, `custom_qwen3`) [env.local.example:125-129]().
-   `MCP_LOG_LEVEL`: Log level for the MCP server (default `debug`) [env.local.example:135-136]().
-   `ACCESS_PASSWORD`: Enables Basic Authentication protection for the web interface when set [env.local.example:148-149]().
-   `ACCESS_USERNAME`: Username for Basic Auth (defaults to `admin`) [env.local.example:145-146]().

Sources: [env.local.example:123-149](), [mkdocs/docs/en/deployment/docker-advanced.md:1-44]()

---

# Page: Security Architecture and CORS

# Security Architecture and CORS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/archives/119-csp-safe-template-processing/README.md](docs/archives/119-csp-safe-template-processing/README.md)
- [docs/archives/119-csp-safe-template-processing/experience.md](docs/archives/119-csp-safe-template-processing/experience.md)
- [docs/archives/119-csp-safe-template-processing/implementation.md](docs/archives/119-csp-safe-template-processing/implementation.md)
- [docs/archives/119-csp-safe-template-processing/technical-details.md](docs/archives/119-csp-safe-template-processing/technical-details.md)
- [docs/user/README.md](docs/user/README.md)
- [docs/user/context-mode.md](docs/user/context-mode.md)
- [docs/user/context-mode_en.md](docs/user/context-mode_en.md)
- [docs/user/deployment/cloudflare-pages.md](docs/user/deployment/cloudflare-pages.md)
- [docs/user/deployment/cloudflare-pages_en.md](docs/user/deployment/cloudflare-pages_en.md)
- [docs/user/deployment/vercel.md](docs/user/deployment/vercel.md)
- [docs/user/deployment/vercel_en.md](docs/user/deployment/vercel_en.md)
- [middleware.js](middleware.js)
- [mkdocs/docs/en/deployment/web.md](mkdocs/docs/en/deployment/web.md)
- [mkdocs/docs/zh/deployment/web.md](mkdocs/docs/zh/deployment/web.md)
- [packages/core/src/services/template/minimal.ts](packages/core/src/services/template/minimal.ts)
- [packages/core/src/services/template/processor.ts](packages/core/src/services/template/processor.ts)
- [packages/core/tests/unit/template/extension-environment.test.ts](packages/core/tests/unit/template/extension-environment.test.ts)
- [packages/core/tests/unit/template/minimal.test.ts](packages/core/tests/unit/template/minimal.test.ts)
- [packages/ui/src/docs/syntax-guide.ts](packages/ui/src/docs/syntax-guide.ts)
- [scripts/middleware-auth.test.mjs](scripts/middleware-auth.test.mjs)
- [vercel.json](vercel.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



## Purpose and Scope

This page documents the security architecture of Prompt Optimizer, detailing how user data privacy is maintained through a pure client-side processing model. It covers Cross-Origin Resource Sharing (CORS) enforcement and workarounds (such as local Ollama configurations and Electron desktop bypasses), mixed content policies, Content Security Policy (CSP)-safe template processing via Mustache rendering, the design decision to remove server-side proxy routes for Server-Side Request Forgery (SSRF) safety, and the access-password protection middleware implemented for public deployments.

Sources:
[README.md:55-56]()

---

## Pure Client-Side Architecture and Data Sovereignty

Prompt Optimizer enforces a strict pure client-side security model where all business logic execution, prompt mutation, template rendering, and history tracking occur entirely within the user's browser runtime or desktop application container. 

Data persistence is delegated to client-local storage backends:
- **Web and Extension Environments**: Utilize `DexieStorageProvider` to persist sessions, templates, and history inside browser-managed `IndexedDB`.
- **Desktop Environment**: Utilizes `FileStorageProvider` to write serialized JSON assets directly to the user data directory on the local file system.

API keys and model configurations managed by `ModelManager` and `ImageModelManager` are stored locally and injected directly into requests heading toward AI providers, ensuring zero intermediary server logging.

### Diagram: Client Storage and LLM Communication Mapping

```mermaid
graph TD
    UI["PromptOptimizerApp"]
    ModelMgr["ModelManager"]
    StorageAdapter["DexieStorageProvider"]
    LLMService["LLMService"]
    Registry["AdapterRegistry"]
    OpenAIAPI["OpenAI_API_Gateway"]

    UI -->|"Configures models"| ModelMgr
    ModelMgr -->|"Persists state"| StorageAdapter
    UI -->|"Triggers optimization"| LLMService
    LLMService -->|"Resolves adapter"| Registry
    LLMService -->|"Direct HTTPS request"| OpenAIAPI

    subgraph "Code_Entity_Space"
        UI
        ModelMgr
        StorageAdapter
        LLMService
        Registry
    end
```

Sources:
[README.md:55-56]()

---

## CORS Challenges and Mitigation Strategies

When running as a web application (e.g., hosted on Vercel or a static server), Prompt Optimizer executes JavaScript in a browser context subject to Cross-Origin Resource Sharing (CORS) policies. Browsers restrict web apps from issuing fetch requests to third-party endpoints unless the remote server returns explicit `Access-Control-Allow-Origin` headers.

### Provider CORS Matrix
- **OpenAI & Gemini APIs**: Fully support browser-origin requests with appropriate CORS headers enabled out-of-the-box.
- **Local Ollama Instances**: By default, running local models via Ollama (`http://localhost:11434`) blocks browser fetch requests unless explicitly configured with the `OLLAMA_ORIGINS=*` environment variable on the host machine.
- **Restricted Enterprise Endpoints**: Many enterprise gateways or custom proxies lack browser CORS headers entirely.

### Desktop CORS Bypass via Electron
To circumvent browser-enforced CORS and Mixed Content restrictions (such as an HTTPS web page trying to query an HTTP local server), the desktop application packages Prompt Optimizer inside Electron. 

The Electron main process and IPC bridge execute network requests using Node.js network stacks, which bypass browser sandbox security rules entirely. This is highlighted as a core advantage of the desktop application [README.zh-CN.md:128-132]().

Sources:
[README.zh-CN.md:128-132]()
[mkdocs/docs/zh/deployment/web.md:169-179]()
[mkdocs/docs/en/deployment/web.md:169-179]()

---

## CSP-Safe Template Processing

To guarantee strict compliance with Content Security Policies (CSP) across browser extension, web, and desktop runtimes, Prompt Optimizer avoids any dynamic code execution mechanisms such as `eval()` or `new Function()`. 

Instead, template parsing and variable interpolation are handled securely by `TemplateProcessor` utilizing a localized Mustache engine (`packages/core/src/services/template/processor.ts`) [packages/core/src/services/template/processor.ts:45-125](). This ensures that user-defined templates and prompt structures are processed strictly as data values, neutralizing script injection vectors during template rendering.

Sources:
[packages/core/src/services/template/processor.ts:45-125]()

---

## Proxy-Route Removal for SSRF Safety

Earlier architectural iterations or alternative self-hosted deployment patterns sometimes consider server-side proxy routes to bypass CORS constraints. However, Prompt Optimizer deliberately removes and avoids server-side proxy routes for API forwarding.

The web version is a pure frontend application, meaning the browser directly calls the configured model service. If the model service does not allow browser CORS requests, Vercel deployment cannot bypass that by itself [docs/user/deployment/vercel_en.md:88-91](). Allowing an application backend to accept arbitrary target URLs and forward API tokens opens severe vectors for Server-Side Request Forgery (SSRF) attacks, where malicious actors could exploit the proxy to scan internal cloud metadata services, local network routers, or private VPC resources. By enforcing direct client-to-provider communication or desktop-level socket execution, the application eliminates server-side SSRF exposure entirely.

Sources:
[docs/user/deployment/vercel_en.md:85-95]()
[docs/user/deployment/vercel.md:78-87]()
[mkdocs/docs/zh/deployment/web.md:1-8]()
[mkdocs/docs/en/deployment/web.md:1-5]()

---

## Access-Password Protection Middleware

For public web deployments where administrators want to restrict unauthorized visitors from accessing the Prompt Optimizer instance, an authentication middleware layer is provided [middleware.js:13-63]().

### Middleware Implementation (`middleware.js`)
The Vercel-compatible edge middleware intercepts incoming HTTP requests, evaluating cookie headers for a valid session token matching the configured server-side secret [middleware.js:13-44]().

### Security Hardening Features:
1. **Exact-Path Auth Endpoint Bypass**: The middleware checks `pathname === '/api/auth'` explicitly to prevent path traversal or prefix collision attacks [middleware.js:18-20]().
2. **Secure Token Cookie**: Validated via `vercel_access_token` cookies matched against `process.env.ACCESS_PASSWORD` [middleware.js:36-42]().
3. **Automated Validation Tests**: Unit test suites verify matcher compliance and strict endpoint exclusion [scripts/middleware-auth.test.mjs:34-52]().

### Diagram: Middleware Authentication Flow

```mermaid
graph TD
    IncomingReq["Incoming_HTTP_Request"] --> MatcherCheck{Matches_Config_Matcher}
    MatcherCheck -->|No| AllowBypass["Bypass_Middleware_Static"]
    MatcherCheck -->|Yes| PathCheck{pathname_eq_api_auth}
    
    PathCheck -->|Yes| AllowAuth["Allow_Direct_Access_To_Auth_API"]
    PathCheck -->|No| EnvCheck{ACCESS_PASSWORD_Defined}
    
    EnvCheck -->|No| AllowOpen["Allow_Public_Access"]
    EnvCheck -->|Yes| CookieCheck{Cookie_Has_Token}
    
    CookieCheck -->|No| ReturnAuthPage["Return_generateAuthPage_Modal"]
    CookieCheck -->|Yes| TokenMatch{Token_Eq_Password}
    
    TokenMatch -->|Yes| AllowValid["Allow_Request_Processing"]
    TokenMatch -->|No| ReturnAuthPage

    subgraph "Code_Entity_Space"
        E1["middleware.js"]
        E2["generateAuthPage"]
    end
```

Sources:
[middleware.js:1-63]()
[scripts/middleware-auth.test.mjs:34-52]()
[docs/user/deployment/vercel.md:47-50]()
[docs/user/deployment/vercel_en.md:48-51]()

---

## Summary of Security Controls

| Security Domain | Mechanism | Implementation Reference |
|-----------------|-----------|--------------------------|
| **Data Privacy** | Zero-server storage; local IndexedDB & File system persistence | `DexieStorageProvider`, `FileStorageProvider` |
| **Network Requests** | Direct client-to-API transmission; Desktop Electron socket bypass | `LLMService`, `AdapterRegistry` |
| **CSP Compliance** | Mustache-based template interpolation without dynamic code evaluation | `TemplateProcessor` [packages/core/src/services/template/processor.ts:45-125]() |
| **SSRF Prevention** | Complete omission of server-side URL forwarding proxy routes | Pure client-side HTTP architecture [docs/user/deployment/vercel_en.md:88-91]() |
| **Deployment Access** | Edge middleware password verification with exact-path protection | `middleware.js` [middleware.js:13-20]() |

Sources:
[docs/user/deployment/vercel_en.md:88-91]()
[middleware.js:13-20]()
[packages/core/src/services/template/processor.ts:45-125]()

---

# Page: Testing Infrastructure

# 6. Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [packages/desktop/package.json](packages/desktop/package.json)
- [packages/extension/public/html-preview.html](packages/extension/public/html-preview.html)
- [packages/extension/public/manifest.json](packages/extension/public/manifest.json)
- [packages/extension/src/main.ts](packages/extension/src/main.ts)
- [packages/ui/src/stores/session/sessionPersistence.ts](packages/ui/src/stores/session/sessionPersistence.ts)
- [packages/ui/tests/e2e/pro-multi-context-actions.e2e.spec.ts](packages/ui/tests/e2e/pro-multi-context-actions.e2e.spec.ts)
- [packages/ui/tests/unit/components/HtmlPreview.spec.ts](packages/ui/tests/unit/components/HtmlPreview.spec.ts)
- [packages/ui/tests/unit/e2e/vcrAutoReplay.spec.ts](packages/ui/tests/unit/e2e/vcrAutoReplay.spec.ts)
- [playwright.config.ts](playwright.config.ts)
- [playwright.extension.config.ts](playwright.extension.config.ts)
- [releases/v2.10.1.en.md](releases/v2.10.1.en.md)
- [releases/v2.10.1.zh-CN.md](releases/v2.10.1.zh-CN.md)
- [releases/v2.11.10.en.md](releases/v2.11.10.en.md)
- [releases/v2.11.10.zh-CN.md](releases/v2.11.10.zh-CN.md)
- [releases/v2.12.0.en.md](releases/v2.12.0.en.md)
- [releases/v2.12.0.zh-CN.md](releases/v2.12.0.zh-CN.md)
- [releases/v2.13.0.en.md](releases/v2.13.0.en.md)
- [releases/v2.13.0.zh-CN.md](releases/v2.13.0.zh-CN.md)
- [scripts/package-scripts.test.mjs](scripts/package-scripts.test.mjs)
- [scripts/run-e2e-group.js](scripts/run-e2e-group.js)
- [scripts/run-e2e-record.js](scripts/run-e2e-record.js)
- [tests/e2e/fixtures/vcr/analysis-basic-user-spec-ts/对比评估在工作区内容变更后应保留并标记为过期.json](tests/e2e/fixtures/vcr/analysis-basic-user-spec-ts/对比评估在工作区内容变更后应保留并标记为过期.json)
- [tests/e2e/fixtures/vcr/optimize-pro-multi-spec-ts/自动选择最新消息并优化-生成优化结果.json](tests/e2e/fixtures/vcr/optimize-pro-multi-spec-ts/自动选择最新消息并优化-生成优化结果.json)
- [tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/先优化-再在对比模式下测试-原始-优化结果都非空.json](tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/先优化-再在对比模式下测试-原始-优化结果都非空.json)
- [tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/对比评估详情会显示-structured-compare-产物-并可通过智能改写生成新版本.json](tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/对比评估详情会显示-structured-compare-产物-并可通过智能改写生成新版本.json)
- [tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/测试后可触发单结果评估与对比评估.json](tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/测试后可触发单结果评估与对比评估.json)
- [tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/测试文本清空后旧评估仍可查看且-result-compare-都不能重跑.json](tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/测试文本清空后旧评估仍可查看且-result-compare-都不能重跑.json)
- [tests/e2e/fixtures/vcr/test-basic-user-test-spec-ts/优化后直接测试-原始-优化结果都非空.json](tests/e2e/fixtures/vcr/test-basic-user-test-spec-ts/优化后直接测试-原始-优化结果都非空.json)
- [tests/e2e/helpers/evaluation.ts](tests/e2e/helpers/evaluation.ts)
- [tests/e2e/helpers/optimize.ts](tests/e2e/helpers/optimize.ts)
- [tests/e2e/helpers/vcr.ts](tests/e2e/helpers/vcr.ts)
- [tests/e2e/test/basic-system-compare-test.spec.ts](tests/e2e/test/basic-system-compare-test.spec.ts)
- [tests/e2e/test/basic-user-test.spec.ts](tests/e2e/test/basic-user-test.spec.ts)
- [tests/e2e/test/image-image2image-generate.spec.ts](tests/e2e/test/image-image2image-generate.spec.ts)

</details>





The testing infrastructure provides automated quality gates that intercept UI errors, enable deterministic LLM testing through VCR (Video Cassette Recorder) fixtures [packages/core/tests/utils/vcr.ts:1-12](), and enforce pre-commit/CI validation. The primary goal is to prevent UI errors and LLM integration regressions—which would otherwise only be discoverable through manual browser testing—from reaching production.

As a parent page, this document provides a high-level overview of the testing strategy. For detailed specifications, refer to the following child pages:
- For complete documentation on test suite structure, test commands (`test:gate`, `test:record`, `test:replay`, `test:real`), pre-commit hooks, and E2E categories (optimize, analysis/evaluation, session persistence, regression, route smoke), see [Testing Strategy and Tools](#6.1).
- For detailed information on fixture structures, MSW integration, stream simulation, UI/E2E error detection, and per-test IndexedDB isolation, see [VCR Testing System](#6.2).
- For detailed documentation on GitHub Actions workflows (`test.yml`, `release.yml`, `docker.yml`), version synchronization scripts, and CI skip rules, see [CI/CD Pipeline](#6.3).

---

## Testing Philosophy and Quality Gates

The testing system enforces a strict "fail-fast" philosophy where any unhandled exception, console error, console warning (excluding known harmless patterns), or page error automatically fails tests [tests/e2e/fixtures.ts:51-124]().

Title: Error Detection and Test Gate Architecture
```mermaid
graph TD
    subgraph CodeEntitySpace ["Code Entity Space"]
        PLAYWRIGHT_CONFIG["playwright.config.ts"]
        E2E_FIXTURES["tests/e2e/fixtures.ts"]
        TEST_GATE_CORE["pnpm test:gate:core"]
        TEST_GATE_E2E["pnpm test:gate:e2e"]
    end

    subgraph NaturalLanguageSpace ["Natural Language Space"]
        FAIL_FAST["Fail-Fast Policy"]
        ATTACHMENT["Test Failure Attachment and Logging"]
        VCR_FAILURE_DETECTION["VCR Mismatch Detection"]
        CONSOLE_ERROR_DETECTION["Console/Page Error Detection"]
    end

    E2E_FIXTURES -- "Monitors console/page errors" --> CONSOLE_ERROR_DETECTION
    E2E_FIXTURES -- "Checks VCR status" --> VCR_FAILURE_DETECTION
    CONSOLE_ERROR_DETECTION --> FAIL_FAST
    VCR_FAILURE_DETECTION --> FAIL_FAST
    FAIL_FAST --> ATTACHMENT
    TEST_GATE_CORE -- "Includes core VCR tests" --> VCR_FAILURE_DETECTION
    TEST_GATE_E2E -- "Includes E2E VCR tests" --> VCR_FAILURE_DETECTION
    PLAYWRIGHT_CONFIG -- "Configures E2E environment" --> E2E_FIXTURES
```
Sources: [tests/e2e/fixtures.ts:51-124](), [playwright.config.ts:39-134](), [package.json:45](), [package.json:48]()

This approach ensures that errors manifesting in the browser console during development are automatically caught, preventing silent failures in the UI. In E2E tests, the infrastructure uses a VCR system to ensure that any network mismatch or unexpected API response immediately halts execution [tests/e2e/fixtures.ts:90-95]().

Sources: [tests/e2e/fixtures.ts:90-95](), [packages/core/tests/utils/vcr.ts:1-12]()

---

## 6.1 Testing Strategy and Tools

The testing suite is organized into core unit/integration tests (`packages/core/tests`), component tests (`packages/ui/tests`), and end-to-end user flow tests (`tests/e2e`) [playwright.config.ts:41](). Tools like Vitest, Playwright, and MSW (Mock Service Worker) are coordinated via test scripts and pre-commit hooks. Test execution is grouped into fast feedback gates (`pnpm test:gate`) and extended verification suites [scripts/e2e-groups.js:5-36](). The `test:gate` command orchestrates various checks including repository-level scripts, core unit tests, UI component tests, web unit tests, and a subset of E2E tests in replay mode [package.json:49](). Specific E2E groups like `uiSmoke`, `workspaceRegression`, and `gate` are defined to categorize tests based on their scope and execution mode [scripts/e2e-groups.js:2-19]().

For details, see [Testing Strategy and Tools](#6.1).

Sources: [playwright.config.ts:41](), [scripts/e2e-groups.js:5-36](), [package.json:49](), [scripts/e2e-groups.js:2-19]()

---

## 6.2 VCR Testing System

The VCR system acts as a deterministic bridge for LLM interactions, allowing test suites to run offline without incurring API costs or network latency [packages/core/tests/utils/vcr.ts:1-10](). It supports modes such as `record`, `replay`, `auto`, and `off`, manages fixture persistence under test directories [tests/e2e/helpers/vcr.ts:1-35](), and provides stream simulation for Server-Sent Events (SSE) responses. Each E2E test runs in an isolated browser context with a unique IndexedDB name to prevent state leakage between tests [tests/e2e/fixtures.ts:38-70]().

Title: VCR Testing System Architecture
```mermaid
graph TD
    subgraph CodeEntitySpace ["Code Entity Space"]
        VCR_HELPER["tests/e2e/helpers/vcr.ts"]
        CORE_VCR["packages/core/tests/utils/vcr.ts"]
        FIXTURE_STORE["tests/e2e/fixtures/vcr/"]
        PW_CONFIG["playwright.config.ts"]
    end

    subgraph NaturalLanguageSpace ["Natural Language Space"]
        RECORD_MODE["Record Mode"]
        REPLAY_MODE["Replay Mode"]
        STREAM_SIM["SSE Stream Simulation"]
        DB_ISOLATION["Per-Test IndexedDB Isolation"]
    end

    PW_CONFIG -- "Configures VCR mode" --> REPLAY_MODE
    VCR_HELPER -- "Manages request hashing and fallback" --> REPLAY_MODE
    VCR_HELPER -- "Captures live traffic" --> RECORD_MODE
    CORE_VCR -- "Provides core deterministic stubs" --> STREAM_SIM
    FIXTURE_STORE -- "Stores JSON interaction snapshots" --> REPLAY_MODE
    PW_CONFIG -- "Injects DB name per worker/test" --> DB_ISOLATION
```
Sources: [tests/e2e/helpers/vcr.ts:1-35](), [packages/core/tests/utils/vcr.ts:1-12](), [playwright.config.ts:10-15]()

For details, see [VCR Testing System](#6.2).

Sources: [packages/core/tests/utils/vcr.ts:1-35](), [playwright.config.ts:10-15]()

---

## 6.3 CI/CD Pipeline

The CI/CD pipeline automates verification, artifact building, and publishing through GitHub Actions workflows. It handles dependency graphing between unit tests, integration gates, and release packaging, while incorporating optimizations such as documentation-only change detection to skip redundant builds [playwright.config.ts:48-49](). The `test.yml` workflow runs the `pnpm test:gate` and `pnpm test:gate:e2e` commands, ensuring that all critical tests pass before further steps [scripts/package-scripts.test.mjs:104-106](). The `release.yml` and `docker.yml` workflows manage version synchronization, artifact generation for desktop and extension platforms, and Docker image publishing, with strict rules for prerelease and stable channels [docs/project/release-channels.md:1-50]().

For details, see [CI/CD Pipeline](#6.3).

Sources: [playwright.config.ts:48-49](), [scripts/package-scripts.test.mjs:104-106](), [docs/project/release-channels.md:1-50]()

---

# Page: Testing Strategy and Tools

# Testing Strategy and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/tests/integration/llm/common.test.js](packages/core/tests/integration/llm/common.test.js)
- [packages/core/tests/integration/llm/custom.test.js](packages/core/tests/integration/llm/custom.test.js)
- [packages/core/tests/integration/llm/deepseek.test.js](packages/core/tests/integration/llm/deepseek.test.js)
- [packages/core/tests/integration/llm/gemini.test.js](packages/core/tests/integration/llm/gemini.test.js)
- [packages/core/tests/setup.js](packages/core/tests/setup.js)
- [packages/core/tests/unit/llm/service.test.ts](packages/core/tests/unit/llm/service.test.ts)
- [packages/core/vitest.config.js](packages/core/vitest.config.js)
- [packages/ui/tests/e2e/workspace-session-reactivity.e2e.spec.ts](packages/ui/tests/e2e/workspace-session-reactivity.e2e.spec.ts)
- [packages/ui/tests/unit/components.test.js](packages/ui/tests/unit/components.test.js)
- [packages/ui/tests/unit/components/evaluation-action-wiring.spec.ts](packages/ui/tests/unit/components/evaluation-action-wiring.spec.ts)
- [packages/ui/tests/unit/i18n/runtime-english-guards.spec.ts](packages/ui/tests/unit/i18n/runtime-english-guards.spec.ts)
- [packages/ui/tests/unit/image/image-multiimage-columns-guard.spec.ts](packages/ui/tests/unit/image/image-multiimage-columns-guard.spec.ts)
- [packages/ui/tests/unit/image/image-text2image-columns-guard.spec.ts](packages/ui/tests/unit/image/image-text2image-columns-guard.spec.ts)
- [tests/e2e/fixtures.ts](tests/e2e/fixtures.ts)
- [tests/e2e/helpers/model-selector.ts](tests/e2e/helpers/model-selector.ts)
- [tests/e2e/optimize/basic-user.spec.ts](tests/e2e/optimize/basic-user.spec.ts)
- [tests/e2e/regression/model-configuration-smoke.spec.ts](tests/e2e/regression/model-configuration-smoke.spec.ts)
- [tests/e2e/regression/root-route-bootstrap.spec.ts](tests/e2e/regression/root-route-bootstrap.spec.ts)
- [tests/e2e/session-persistence/basic-user-persistence.spec.ts](tests/e2e/session-persistence/basic-user-persistence.spec.ts)
- [tests/e2e/session-persistence/image-text2image-persistence.spec.ts](tests/e2e/session-persistence/image-text2image-persistence.spec.ts)
- [tests/e2e/session-persistence/model-default-and-cross-mode.spec.ts](tests/e2e/session-persistence/model-default-and-cross-mode.spec.ts)
- [tests/e2e/session-persistence/pro-variable-persistence.spec.ts](tests/e2e/session-persistence/pro-variable-persistence.spec.ts)
- [tests/e2e/session-persistence/template-default-and-cross-mode.spec.ts](tests/e2e/session-persistence/template-default-and-cross-mode.spec.ts)
- [tests/e2e/session-persistence/workspace-source-preview.spec.ts](tests/e2e/session-persistence/workspace-source-preview.spec.ts)
- [tests/e2e/test/image-text2image-generate.spec.ts](tests/e2e/test/image-text2image-generate.spec.ts)
- [tests/e2e/workflows/p0-route-smoke.spec.ts](tests/e2e/workflows/p0-route-smoke.spec.ts)

</details>



This document describes the testing strategy, tools, and infrastructure used in the Prompt Optimizer codebase. It covers the test pyramid architecture, error detection mechanisms, test gate system, and guidelines for when to use each test type. For detailed information about the VCR (Video Cassette Recorder) pattern used for LLM API testing, see **6.2 VCR Testing System**. For CI/CD pipeline configuration and workflows, see **6.3 CI/CD Pipeline**.

Sources: `[playwright.config.ts:1-134]`, `[tests/e2e/fixtures.ts:1-140]`

## Testing Philosophy and Goals

The testing infrastructure is designed to solve a critical problem: **UI errors that require manual interface testing and console inspection should be automatically detected and cause test failures**. The system achieves this through aggressive error interception at multiple layers.

**Primary Goals:**

1.  **Automatic Error Detection**: Console errors, warnings, unhandled exceptions, and page errors automatically fail tests via strict listener checks in `[tests/e2e/fixtures.ts:87-103]()`.
2.  **Offline-First Testing**: Tests run without real API calls by default using VCR fixtures.
3.  **Fast Feedback**: Pre-commit gate completes rapidly.
4.  **Deterministic**: Zero flaky tests through VCR replay and proper error handling.
5.  **Cost Control**: Real LLM APIs only accessed with explicit opt-in commands via `RUN_REAL_API=1` `[packages/core/tests/integration/llm/deepseek.test.js:11-13]()`.

**Current Status:**

| Metric | Value | Target | Status |
| :--- | :--- | :--- | :--- |
| Total Tests | 250+ | - | ✅ |
| Fast Gate Time | < 1 minute | < 10 minutes | ✅ |
| E2E Gate Time | < 1 minute (Replay) | - | ✅ |
| Flaky Test Rate | 0% | < 1% | ✅ |
| Console Error Detection | 100% | 100% | ✅ |

Sources: `[packages/core/tests/integration/llm/deepseek.test.js:11-13]`, `[playwright.config.ts:39-134]`, `[tests/e2e/fixtures.ts:87-103]`

## Test Pyramid Architecture and Tools

The testing strategy follows a three-layer pyramid backed by three primary testing tools: **Vitest** (Core and UI unit/integration tests), **Playwright** (`playwright.config.ts`) for browser E2E workflows, and network interception adapters.

### Testing Infrastructure Bridge and Code Entity Mapping

Title: "Testing Infrastructure Bridge"
```mermaid
graph TB
    subgraph Layer3_E2E ["Layer 3: E2E Tests (Playwright)"]
        PlaywrightConfig["Playwright Config<br/>playwright.config.ts"]
        E2EFixtures["E2E Fixtures<br/>tests/e2e/fixtures.ts"]
        E2EPersist["Session Persistence Spec<br/>tests/e2e/session-persistence/image-text2image-persistence.spec.ts"]
        E2ESourcePreview["Source Preview Spec<br/>tests/e2e/session-persistence/workspace-source-preview.spec.ts"]
        E2ERootRoute["Root Route Bootstrap Spec<br/>tests/e2e/regression/root-route-bootstrap.spec.ts"]
    end
    
    subgraph Layer2_UI ["Layer 2: UI Integration & Unit Tests (Vitest + Vue Test Utils)"]
        UIComponentsTest["UI Components Test<br/>packages/ui/tests/unit/components.test.js"]
        UIi18nGuards["Runtime i18n Guards Spec<br/>packages/ui/tests/unit/i18n/runtime-english-guards.spec.ts"]
        UISessionReactivity["Workspace Session Reactivity Spec<br/>packages/ui/tests/e2e/workspace-session-reactivity.e2e.spec.ts"]
    end
    
    subgraph Layer1_Core ["Layer 1: Core Unit/Integration Tests (Vitest)"]
        CoreVitestConfig["Vitest Config<br/>packages/core/vitest.config.js"]
        CoreSetup["Test Setup<br/>packages/core/tests/setup.js"]
        CoreLLMServiceUnit["LLMService Unit Tests<br/>packages/core/tests/unit/llm/service.test.ts"]
        CoreDeepSeekInt["DeepSeek Integration Test<br/>packages/core/tests/integration/llm/deepseek.test.js"]
    end
    
    PlaywrightConfig --> E2EFixtures
    E2EFixtures --> E2EPersist
    E2EFixtures --> E2ESourcePreview
    E2EFixtures --> E2ERootRoute
    CoreVitestConfig --> CoreSetup
    CoreSetup --> MSWNode["MSW (msw/node)"]
    CoreLLMServiceUnit --> LLMService["LLMService"]
    CoreLLMServiceUnit --> ModelManager["ModelManager"]
    CoreDeepSeekInt --> LLMService
    
    LLMService -.-> MSWNode
```
Sources: `[playwright.config.ts:1-134]`, `[tests/e2e/fixtures.ts:1-140]`, `[tests/e2e/session-persistence/image-text2image-persistence.spec.ts:1-92]`, `[tests/e2e/session-persistence/workspace-source-preview.spec.ts:1-134]`, `[tests/e2e/regression/root-route-bootstrap.spec.ts:1-29]`, `[packages/ui/tests/unit/components.test.js:1-45]`, `[packages/ui/tests/unit/i18n/runtime-english-guards.spec.ts:1-130]`, `[packages/ui/tests/e2e/workspace-session-reactivity.e2e.spec.ts:1-203]`, `[packages/core/vitest.config.js:1-25]`, `[packages/core/tests/setup.js:1-55]`, `[packages/core/tests/unit/llm/service.test.ts:1-192]`, `[packages/core/tests/integration/llm/deepseek.test.js:1-66]`

**Layer Characteristics:**

| Layer | Framework | Environment | Speed | Coverage Focus |
| :--- | :--- | :--- | :--- | :--- |
| **Core Unit/Integration** | Vitest | Node.js | Fastest | Business logic (`LLMService`, `ModelManager`), adapters, model management `[packages/core/tests/unit/llm/service.test.ts:13-23]()` |
| **UI Unit/Integration** | Vitest + Vue Test Utils | jsdom / Node | Fast | Composables, Pinia stores (`useBasicUserSession`, `useProVariableSession`), component rendering, runtime i18n guards `[packages/ui/tests/unit/i18n/runtime-english-guards.spec.ts:11-21]`, `[packages/ui/tests/e2e/workspace-session-reactivity.e2e.spec.ts:194-203]()` |
| **E2E** | Playwright | Real browser | Slower | User workflows, visual regression, route smoke, state persistence, source preview behavior `[tests/e2e/session-persistence/workspace-source-preview.spec.ts:89-134]()` |

Sources: `[packages/core/tests/unit/llm/service.test.ts:13-23]`, `[packages/ui/tests/unit/i18n/runtime-english-guards.spec.ts:11-21]`, `[packages/ui/tests/e2e/workspace-session-reactivity.e2e.spec.ts:194-203]`, `[tests/e2e/session-persistence/workspace-source-preview.spec.ts:89-134]`, `[playwright.config.ts:39-134]`

### Core Package Tests
Located in `packages/core/tests/`, these tests cover underlying business logic and provider integrations:
*   **Unit Tests**: Validate services like `LLMService` for model configuration validation, message structure checks, connection testing, and dynamic model fetching `[packages/core/tests/unit/llm/service.test.ts:46-175]()`.
*   **Integration Tests**: Test interactions across provider endpoints with real environment variables under `RUN_REAL_API=1` (e.g., DeepSeek `[packages/core/tests/integration/llm/deepseek.test.js:11-66]()`). These tests are skipped by default unless `RUN_REAL_API` is set `[packages/core/tests/integration/llm/deepseek.test.js:11-13]()`.

Sources: `[packages/core/tests/unit/llm/service.test.ts:46-175]`, `[packages/core/tests/integration/llm/deepseek.test.js:11-66]`

### UI Package Tests
Located in `packages/ui/tests/`, these tests focus on Vue components, composables, and runtime validation:
*   **Component & Localization Tests**: Verify prop passing, event emission, and ensure no hardcoded unlocalized strings exist via runtime guards (`packages/ui/tests/unit/i18n/runtime-english-guards.spec.ts:11-130`) `[packages/ui/tests/unit/i18n/runtime-english-guards.spec.ts:11-130]()`.
*   **Session Reactivity Tests**: Validate Pinia store hydration and reactivity across session replacements (`packages/ui/tests/e2e/workspace-session-reactivity.e2e.spec.ts:188-203`) `[packages/ui/tests/e2e/workspace-session-reactivity.e2e.spec.ts:188-203]()`.

Sources: `[packages/ui/tests/unit/i18n/runtime-english-guards.spec.ts:1-130]`, `[packages/ui/tests/e2e/workspace-session-reactivity.e2e.spec.ts:1-203]`

### E2E Categories and Test Groups
Located in `tests/e2e/`, these tests use Playwright to simulate user workflows. The `playwright.config.ts` `[playwright.config.ts:39-134]()` defines the overall configuration, including running tests in parallel `[playwright.config.ts:43]()`, retries `[playwright.config.ts:49]()`, and reporter settings `[playwright.config.ts:68-71]()`. The `tests/e2e/fixtures.ts` `[tests/e2e/fixtures.ts:35-140]()` file provides custom test fixtures, including:
*   **Isolated Browser Contexts**: Each test runs in a new `BrowserContext` to prevent state leakage `[tests/e2e/fixtures.ts:37-61]()`.
*   **Unique Database Names**: A unique IndexedDB name (`__TEST_DB_NAME__`) is generated per test worker and injected via initialization scripts `[tests/e2e/fixtures.ts:68-85]()`.
*   **Console Error/Warning Detection**: Automatically fails tests if unignored console errors or page errors occur `[tests/e2e/fixtures.ts:87-103]()`.
*   **VCR Setup**: Integrates the VCR system for recording and replaying LLM API calls per test case `[tests/e2e/fixtures.ts:105-111]()`.

E2E tests are categorized into groups:
1.  **UI Smoke**: Quick checks for regression scenarios (`tests/e2e/regression/root-route-bootstrap.spec.ts`, model configuration smoke).
2.  **Gate**: Essential P0 route smokes and core optimization workflows (`tests/e2e/optimize/basic-user.spec.ts`).
3.  **Extended & Generation**: Advanced generation scenarios like image text-to-image testing (`tests/e2e/test/image-text2image-generate.spec.ts`).
4.  **Session Persistence & Source Preview**: Verifies state restoration across page reloads and modal preview behaviors (`tests/e2e/session-persistence/workspace-source-preview.spec.ts:89-134`) `[tests/e2e/session-persistence/workspace-source-preview.spec.ts:89-134]()`.

Sources: `[playwright.config.ts:39-134]`, `[tests/e2e/fixtures.ts:35-140]`, `[tests/e2e/session-persistence/workspace-source-preview.spec.ts:89-134]`, `[tests/e2e/test/image-text2image-generate.spec.ts:21-110]`

## Test Command Suite and Execution Infrastructure

The repository provides modular scripts and runner wrappers to execute tests across packages and environments:

| Command | Purpose | Tools / Script Source |
| :--- | :--- | :--- |
| `pnpm test` | Daily development: runs unit tests across packages | Vitest |
| `pnpm test:gate` | Pre-commit gate: core/ui unit tests, excludes Playwright | Vitest |
| `pnpm test:e2e:record` | Re-record fixtures for a specific spec file | `scripts/run-e2e-record.js` |
| `pnpm test:e2e:replay` | Offline regression using existing VCR fixtures | Playwright (`E2E_VCR_MODE='replay'`) `[playwright.config.ts:12-13]()` |
| `pnpm test:real` | Runs integration tests against real LLM APIs | Vitest (`RUN_REAL_API=1`) `[packages/core/tests/integration/llm/deepseek.test.js:11-13]()` |

The E2E test runner relies on `playwright.config.ts` `[playwright.config.ts:39-134]()`, which automatically builds workspace packages (`@prompt-optimizer/core` and `@prompt-optimizer/ui`) before launching the Vite development server on `E2E_PORT` (`15555`) `[playwright.config.ts:10-11]()` with isolated worker contexts and VCR placeholder keys `[playwright.config.ts:120-125]()`.

Sources: `[playwright.config.ts:10-134]`, `[packages/core/tests/integration/llm/deepseek.test.js:11-13]`

## LLM Testing Data Flow (VCR)

Title: "LLM Testing Data Flow"
```mermaid
sequenceDiagram
    participant Test as "PlaywrightSpec<br/>tests/e2e/test/image-text2image-generate.spec.ts"
    participant LLMService as "LLMService<br/>packages/core/src/services/llm/llmService.ts"
    participant VCR as "VCRInterceptor<br/>tests/e2e/helpers/vcr.ts"
    participant MSW as "MSW (msw/node)<br/>packages/core/tests/setup.js"
    participant RealAIProviderAPI as "Real AI Provider API"
    
    Test->>LLMService: "sendMessage(messages, modelId)"
    LLMService->>MSW: "HTTP Request (intercepted)"
    alt E2E_VCR_MODE == "replay"
        MSW-->>VCR: "Load Fixture (tests/e2e/fixtures/vcr/...)"
        VCR-->>LLMService: "Mock Stream Response"
    else E2E_VCR_MODE == "record"
        MSW->>RealAIProviderAPI: "Forward Request"
        RealAIProviderAPI-->>MSW: "Real API Stream"
        MSW->>VCR: "Persist Fixture"
        VCR-->>LLMService: "Real Stream Response"
    end
    LLMService-->>Test: "Resolved Result"
```
Sources: `[playwright.config.ts:10-134]`, `[packages/core/tests/unit/llm/service.test.ts:109-135]`, `[packages/core/tests/setup.js:10-20]`, `[tests/e2e/fixtures.ts:105-111]`, `[tests/e2e/test/image-text2image-generate.spec.ts:21-110]`

## Pre-commit Hooks and Quality Gates

The project enforces quality assurance before code enters the repository via `husky` and `lint-staged`, executing the `pnpm test:gate` command to run core and UI test suites rapidly without requiring full browser initialization. This command primarily runs Vitest tests, which are configured to use `threads` for parallel execution `[packages/core/vitest.config.js:12]()` and have a `testTimeout` of 30 seconds `[packages/core/vitest.config.js:17]()`. The `packages/core/tests/setup.js` `[packages/core/tests/setup.js:1-55]()` file sets up MSW for mocking LLM API calls during unit tests, ensuring that tests are deterministic and do not rely on external services unless explicitly configured.

Sources: `[packages/core/tests/unit/llm/service.test.ts:18-84]`, `[packages/ui/tests/unit/components.test.js:1-45]`, `[packages/core/vitest.config.js:12-17]`, `[packages/core/tests/setup.js:1-55]`

---

# Page: VCR Testing System

# VCR Testing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/tests/e2e/pro-multi-context-actions.e2e.spec.ts](packages/ui/tests/e2e/pro-multi-context-actions.e2e.spec.ts)
- [packages/ui/tests/unit/e2e/vcrAutoReplay.spec.ts](packages/ui/tests/unit/e2e/vcrAutoReplay.spec.ts)
- [playwright.config.ts](playwright.config.ts)
- [scripts/run-e2e-group.js](scripts/run-e2e-group.js)
- [scripts/run-e2e-record.js](scripts/run-e2e-record.js)
- [tests/e2e/fixtures/images/.gitkeep](tests/e2e/fixtures/images/.gitkeep)
- [tests/e2e/fixtures/images/text2image-output.png](tests/e2e/fixtures/images/text2image-output.png)
- [tests/e2e/fixtures/vcr/analysis-basic-user-spec-ts/对比评估在工作区内容变更后应保留并标记为过期.json](tests/e2e/fixtures/vcr/analysis-basic-user-spec-ts/对比评估在工作区内容变更后应保留并标记为过期.json)
- [tests/e2e/fixtures/vcr/optimize-pro-multi-spec-ts/自动选择最新消息并优化-生成优化结果.json](tests/e2e/fixtures/vcr/optimize-pro-multi-spec-ts/自动选择最新消息并优化-生成优化结果.json)
- [tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/先优化-再在对比模式下测试-原始-优化结果都非空.json](tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/先优化-再在对比模式下测试-原始-优化结果都非空.json)
- [tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/对比评估详情会显示-structured-compare-产物-并可通过智能改写生成新版本.json](tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/对比评估详情会显示-structured-compare-产物-并可通过智能改写生成新版本.json)
- [tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/测试后可触发单结果评估与对比评估.json](tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/测试后可触发单结果评估与对比评估.json)
- [tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/测试文本清空后旧评估仍可查看且-result-compare-都不能重跑.json](tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/测试文本清空后旧评估仍可查看且-result-compare-都不能重跑.json)
- [tests/e2e/fixtures/vcr/test-basic-user-test-spec-ts/优化后直接测试-原始-优化结果都非空.json](tests/e2e/fixtures/vcr/test-basic-user-test-spec-ts/优化后直接测试-原始-优化结果都非空.json)
- [tests/e2e/fixtures/vcr/test-image-image2image-generate-spec-ts/上传输入图并在对比模式下生成-original-optimized-两张图.json](tests/e2e/fixtures/vcr/test-image-image2image-generate-spec-ts/上传输入图并在对比模式下生成-original-optimized-两张图.json)
- [tests/e2e/fixtures/vcr/test-image-text2image-generate-spec-ts/切换到-siliconflow-图像模型并生成图片-对比模式.json](tests/e2e/fixtures/vcr/test-image-text2image-generate-spec-ts/切换到-siliconflow-图像模型并生成图片-对比模式.json)
- [tests/e2e/helpers/evaluation.ts](tests/e2e/helpers/evaluation.ts)
- [tests/e2e/helpers/optimize.ts](tests/e2e/helpers/optimize.ts)
- [tests/e2e/helpers/vcr.ts](tests/e2e/helpers/vcr.ts)
- [tests/e2e/test/basic-system-compare-test.spec.ts](tests/e2e/test/basic-system-compare-test.spec.ts)
- [tests/e2e/test/basic-user-test.spec.ts](tests/e2e/test/basic-user-test.spec.ts)
- [tests/e2e/test/image-image2image-generate.spec.ts](tests/e2e/test/image-image2image-generate.spec.ts)

</details>



## Purpose and Scope
The VCR (Video Cassette Recorder) Testing System provides deterministic, offline-capable testing for LLM API interactions within the Prompt Optimizer codebase [tests/e2e/helpers/vcr.ts:1-12](). It intercepts real API requests (OpenAI, DeepSeek, SiliconFlow, etc.), records responses as JSON fixtures, and replays them during subsequent test runs [tests/e2e/helpers/vcr.ts:1-12](). This eliminates external provider dependencies, prevents recurring API costs during CI/CD pipelines, and ensures test stability by removing network latency and variability [tests/e2e/helpers/vcr.ts:1-12]().

Sources: [tests/e2e/helpers/vcr.ts:1-12]()

---

## Architecture and Modes

The VCR system operates in distinct modes controlled by environment variables such as `E2E_VCR_MODE` for Playwright E2E tests [tests/e2e/helpers/vcr.ts:27-28]() and `VCR_MODE` for core unit tests.

### Operating Modes

| Mode | Behavior | Use Case |
|------|----------|----------|
| `replay` | Uses existing fixtures exclusively; fails with a deterministic 400 error if a matching interaction hash is missing [packages/ui/tests/unit/e2e/vcrAutoReplay.spec.ts:54-145](). | CI/CD pipelines, strict regression validation [packages/ui/tests/unit/e2e/vcrAutoReplay.spec.ts:54-145](). |
| `record` | Invokes real APIs and overwrites or creates fixtures, clearing stale interactions first [tests/e2e/helpers/vcr.ts:225-231](). | Initial test creation or updating model prompt logic [tests/e2e/helpers/vcr.ts:225-231](). |
| `auto` | Replays if a matching fixture exists; falls back to live recording if missing [tests/e2e/helpers/vcr.ts:27-28](). | Standard local development workflow [tests/e2e/helpers/vcr.ts:27-28](). |
| `live` | Bypasses VCR interception completely, always executing real network calls [tests/e2e/helpers/vcr.ts:242-242](). | Debugging provider-side API modifications [tests/e2e/helpers/vcr.ts:242-242](). |

**VCR Mode Decision Flow**

Title: "VCR Mode Decision Logic"
```mermaid
graph TB
    Start["TestExecutionSetup"]
    CheckMode{"CheckVCRMode"}
    CheckOff["ModeIsLive"]
    CheckReplay["ModeIsReplay"]
    CheckRecord["ModeIsRecord"]
    CheckAuto["ModeIsAuto"]
    
    CheckFixture{"FixtureExists"}
    
    RealAPI["fetchLiveResponseWithRetry"]
    LoadFixture["LoadInteractionFromJSON"]
    SaveFixture["AppendToInteractions"]
    FailMissing["FulfillWith400Error"]
    
    Start --> CheckMode
    CheckMode --> CheckOff
    
    CheckOff -- "Yes" --> RealAPI
    CheckOff -- "No" --> CheckReplay
    
    CheckReplay -- "Yes" --> CheckFixture
    CheckFixture -- "Yes" --> LoadFixture
    CheckFixture -- "No" --> FailMissing
    
    CheckReplay -- "No" --> CheckRecord
    CheckRecord -- "Yes" --> RealAPI
    RealAPI --> SaveFixture
    
    CheckRecord -- "No" --> CheckAuto
    CheckAuto -- "Yes" --> CheckFixture
    CheckFixture -- "No" --> RealAPI
    RealAPI --> SaveFixture
```
Sources: [tests/e2e/helpers/vcr.ts:27-35](), [tests/e2e/helpers/vcr.ts:172-250](), [packages/ui/tests/unit/e2e/vcrAutoReplay.spec.ts:54-145]()

---

## Core Entities and Implementation

The system bridges high-level E2E test scenarios with low-level network interception via the `E2EVCR` class implemented in `tests/e2e/helpers/vcr.ts` [tests/e2e/helpers/vcr.ts:150-161]().

### Code Entity Mapping (Part 1)

Title: "VCR Natural Language to Code Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Recording[""Recording a Session""]
        Replaying[""Replaying a Session""]
        Matching[""Request Matching""]
        ImagePlaceholder[""Omitted Image Handling""]
        StreamReplay[""Chunk-by-chunk Stream Replay""]
    end

    subgraph "Code Entity Space"
        E2EVCR[""E2EVCR (tests/e2e/helpers/vcr.ts)""]
        setupVCRForTest[""setupVCRForTest (tests/e2e/helpers/vcr.ts)""]
        identifyProvider[""identifyProvider (tests/e2e/helpers/vcr.ts)""]
        VCRInteraction[""VCRInteraction (tests/e2e/helpers/vcr.ts)""]
        REPLAY_PLACEHOLDER_DATA_URL[""REPLAY_PLACEHOLDER_DATA_URL (tests/e2e/helpers/vcr.ts)""]
        PlaywrightRoute[""page.route() (Playwright)""]
        streamSimulator[""streamSimulator (tests/e2e/helpers/vcr.ts)""]
    end

    Recording --> setupVCRForTest
    setupVCRForTest --> E2EVCR
    Replaying --> E2EVCR
    Matching --> E2EVCR
    E2EVCR --> identifyProvider
    E2EVCR --> VCRInteraction
    ImagePlaceholder --> REPLAY_PLACEHOLDER_DATA_URL
    StreamReplay --> streamSimulator
    streamSimulator --> PlaywrightRoute
```
Sources: [tests/e2e/helpers/vcr.ts:86-95](), [tests/e2e/helpers/vcr.ts:150-160](), [tests/e2e/helpers/vcr.ts:240-250](), [tests/e2e/helpers/vcr.ts:412-450]()

### Request Matching and Hashing
To route responses correctly, the system computes a unique hash for every intercepted request:
- **Provider Identification**: `identifyProvider` parses URL patterns to categorize endpoints into supported providers like `openai`, `deepseek`, `anthropic`, `gemini`, and `siliconflow` [tests/e2e/helpers/vcr.ts:20-23]().
- **Deterministic Hashing**: The request body, method, and URL are combined into a cryptographic hash (`requestHash`) [tests/e2e/helpers/vcr.ts:40-46](). For multimodal image requests, volatile binary fields (`b64`, `base64`, `b64_json`, `data`) are normalized to ensure successful replay even when runtime payloads differ slightly from record time [tests/e2e/helpers/vcr.ts:83-85]().
- **Sequence Tracking**: `replayConsumedByHash` tracks consumed interactions per hash within a test case to support identical repeated API calls in a single session [tests/e2e/helpers/vcr.ts:157-158]().

Sources: [tests/e2e/helpers/vcr.ts:20-46](), [tests/e2e/helpers/vcr.ts:83-85](), [tests/e2e/helpers/vcr.ts:157-158]()

---

## Fixture Structure

Fixtures are stored as JSON files containing metadata and an array of interactions (`VCRInteraction`) under designated directory paths [tests/e2e/helpers/vcr.ts:34-80]().

### Fixture Format (`VCRFixture`)
Each interaction records the complete lifecycle and context of an LLM exchange [tests/e2e/helpers/vcr.ts:40-61]():
- `provider`: The identified LLM provider (`openai`, `deepseek`, `siliconflow`, etc.) [tests/e2e/helpers/vcr.ts:41]().
- `requestHash`: The cryptographic request signature used for replay matching [tests/e2e/helpers/vcr.ts:45]().
- `rawBody`: Raw UTF-8 string containing JSON payloads or Server-Sent Events (SSE) streams [tests/e2e/helpers/vcr.ts:48]().
- `responseHeaders`: Captured headers such as `content-type` [tests/e2e/helpers/vcr.ts:51]().
- `duration`: Execution duration in milliseconds [tests/e2e/helpers/vcr.ts:59]().
- `status`: HTTP response status code [tests/e2e/helpers/vcr.ts:60]().

Example fixture content:
```json
{
  "testName": "test\\image-text2image-generate.spec.ts",
  "testCase": "切换到 SiliconFlow 图像模型并生成图片（对比模式）",
  "interactions": [
    {
      "provider": "deepseek",
      "url": "https://api.deepseek.com/chat/completions",
      "method": "POST",
      "requestBody": {
        "model": "deepseek-v4-flash",
        "messages": [
          {
            "role": "system",
            "content": "__system_role:[Role Name]__"
          },
          {
            "role": "user",
            "content": "corgi, studio photo"
          }
        ],
        "stream": true,
        "thinking": {
          "type": "disabled"
        }
      },
      "requestHash": "fceaf543052e4fc7cd03d5540c43dc5b73147bb374fdb5317e269f0928fafa77",
      "rawBody": "...",
      "responseHeaders": {
        "content-type": "text/event-stream"
      },
      "responseBody": "...",
      "duration": 1234,
      "status": 200
    }
  ]
}
```
Sources: [tests/e2e/fixtures/vcr/test-image-text2image-generate-spec-ts/切换到-siliconflow-图像模型并生成图片-对比模式.json:1-13](), [tests/e2e/helpers/vcr.ts:34-80]()

---

## Network Interception and Stream Simulation

The VCR helper integrates with Playwright's `page.route` to intercept fetch and XHR requests [tests/e2e/helpers/vcr.ts:14-16]().

### Stream Simulator
For streaming responses (SSE), `streamSimulator` replays recorded `rawBody` data chunk-by-chunk with controlled timing [tests/e2e/helpers/vcr.ts:412-450](). This simulates real-time token generation, ensuring frontend typing effects and incremental rendering logic execute correctly during test replays.

### Image Placeholders and Fallbacks
When replaying image generation or vision tests where binary image roundtrips are omitted or replaced, the system uses SVG-based placeholder data URLs (`REPLAY_PLACEHOLDER_DATA_URL`) to satisfy DOM assertions without requiring external storage assets [tests/e2e/helpers/vcr.ts:86-95](). For example, in `replay` mode, image `src` attributes will contain `data:image/svg+xml` instead of actual image data or URLs [tests/e2e/test/image-text2image-generate.spec.ts:111](), [tests/e2e/test/image-image2image-generate.spec.ts:158-164]().

Sources: [tests/e2e/helpers/vcr.ts:14-16](), [tests/e2e/helpers/vcr.ts:86-95](), [tests/e2e/helpers/vcr.ts:412-450](), [tests/e2e/test/image-text2image-generate.spec.ts:111](), [tests/e2e/test/image-image2image-generate.spec.ts:158-164]()

---

## UI and E2E Error Detection

The testing infrastructure actively monitors multiple error channels during test execution [tests/e2e/fixtures.ts:72-88]().

### Code Entity Mapping (Part 2)

Title: "Error Detection and Isolation Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        ConsoleMonitoring[""Console Error Filtering""]
        PageErrorCapture[""Page Exception Handling""]
        VCRFailureDetection[""Missing Fixture Abort""]
        ConditionPolling[""UI Synchronization Wait""]
    end

    subgraph "Code Entity Space"
        shouldIgnoreConsoleMessage[""shouldIgnoreConsoleMessage (tests/e2e/fixtures.ts)""]
        onPageError[""page.on('pageerror') (tests/e2e/fixtures.ts)""]
        throwIfCurrentTestHasVCRFailure[""throwIfCurrentTestHasVCRFailure (tests/e2e/helpers/vcr.ts)""]
        waitForConditionOrVCRFailure[""waitForConditionOrVCRFailure (tests/e2e/helpers/vcr.ts)""]
    end

    ConsoleMonitoring --> shouldIgnoreConsoleMessage
    PageErrorCapture --> onPageError
    VCRFailureDetection --> throwIfCurrentTestHasVCRFailure
    ConditionPolling --> waitForConditionOrVCRFailure
```
Sources: [tests/e2e/fixtures.ts:4-88](), [tests/e2e/helpers/vcr.ts:113-145]()

### Monitored Channels
- **Console Errors and Warnings**: Intercepts `console.error` and `console.warning` output, filtering out known non-critical noise like `favicon.ico` or `ResizeObserver` loop limit warnings [tests/e2e/fixtures.ts:4-16](), [tests/e2e/fixtures.ts:72-79]().
- **Page Errors**: Captures unhandled page exceptions via `page.on('pageerror')` [tests/e2e/fixtures.ts:81-88]().
- **VCR Failures**: If an expected interaction is missing during replay or auto mode, execution halts immediately via `throwIfCurrentTestHasVCRFailure`, returning a deterministic `400` status [tests/e2e/helpers/vcr.ts:113-118](), [packages/ui/tests/unit/e2e/vcrAutoReplay.spec.ts:118-145]().
- **Wait Synchronization**: `waitForConditionOrVCRFailure` polls UI assertion conditions while checking for concurrent VCR failures to prevent test hangs [tests/e2e/helpers/vcr.ts:126-145](). This is used in helpers like `expectOptimizedResultNotEmpty` to wait for UI elements to become visible and contain text, while also checking for VCR failures [tests/e2e/helpers/optimize.ts:126-136]().

Sources: [tests/e2e/fixtures.ts:4-88](), [tests/e2e/helpers/vcr.ts:113-145](), [packages/ui/tests/unit/e2e/vcrAutoReplay.spec.ts:118-145](), [tests/e2e/helpers/optimize.ts:126-136]()

---

## Per-Test IndexedDB Isolation

To enable reliable parallel execution (`fullyParallel: true`), each E2E test runs in an isolated `BrowserContext` with a distinct storage environment [tests/e2e/fixtures.ts:35-46]().

Title: "Per-Test Storage and IndexedDB Isolation"
```mermaid
graph TD
    subgraph "Playwright Test Lifecycle (tests/e2e/fixtures.ts)"
        test[""test.extend()""]
        context[""browser.newContext()""]
        page[""context.newPage()""]
    end

    subgraph "Isolation and Initialization"
        genDb[""Generate unique testDbName""]
        addScript[""page.addInitScript()""]
        clearStorage[""localStorage.clear() & sessionStorage.clear()""]
    end

    subgraph "Execution Target"
        windowDb[""window.__TEST_DB_NAME__ (Isolated IndexedDB)""]
    end

    test --> context
    context --> page
    page --> genDb
    genDb --> addScript
    addScript --> clearStorage
    clearStorage --> windowDb
```
Sources: [tests/e2e/fixtures.ts:35-70]()

As shown above, every test receives a randomly generated `testDbName` injected through `page.addInitScript`, ensuring that IndexedDB operations, `localStorage`, and `sessionStorage` are completely partitioned between concurrent worker threads [tests/e2e/fixtures.ts:53-70]().

Sources: [tests/e2e/fixtures.ts:35-70]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [docs/project/mobile-pwa-release-preparation.md](docs/project/mobile-pwa-release-preparation.md)
- [docs/project/release-channels.md](docs/project/release-channels.md)
- [docs/project/release-notes.md](docs/project/release-notes.md)
- [releases/v2.11.2.en.md](releases/v2.11.2.en.md)
- [releases/v2.11.2.zh-CN.md](releases/v2.11.2.zh-CN.md)
- [releases/v2.12.0-beta.1.en.md](releases/v2.12.0-beta.1.en.md)
- [releases/v2.12.0-beta.1.zh-CN.md](releases/v2.12.0-beta.1.zh-CN.md)
- [scripts/release-channel.js](scripts/release-channel.js)
- [scripts/release-channel.test.mjs](scripts/release-channel.test.mjs)
- [scripts/release-notes.js](scripts/release-notes.js)
- [scripts/release-notes.test.mjs](scripts/release-notes.test.mjs)

</details>



This page documents the continuous integration and continuous deployment (CI/CD) infrastructure for the Prompt Optimizer repository. The pipeline consists of GitHub Actions workflows that handle automated testing, release channel policy enforcement, version synchronization, multi-platform desktop application releases, and multi-architecture Docker image publishing.

## 1. Workflow Architecture

The CI/CD pipeline implements a quality gate pattern where release and deployment workflows depend on passing tests before proceeding.

Title: CI/CD Workflow Dependency Graph and Code Entities
```mermaid
graph TB
    subgraph "Natural Language Space: Workflow Triggers"
        GitTagPush["Git Tag Push v*.*.*"] --> ReleaseWorkflow[".github/workflows/release.yml"]
        PushMain["Push to main/master"] --> TestWorkflow[".github/workflows/test.yml"]
        WorkflowDispatch["workflow_dispatch"] -.-> TestWorkflow
        WorkflowDispatch -.-> DockerWorkflow[".github/workflows/docker.yml"]
    end
    
    subgraph "Code Entity Space: Gatekeeper Workflow"
        TestWorkflow --> TestGate["pnpm test:gate"]
        TestGate -- "Unit/UI Tests" --> TestE2E["pnpm test:gate:e2e"]
        TestE2E -- "VCR replay mode" --> TestSuccess["Test Success Status"]
    end
    
    subgraph "Code Entity Space: Desktop Release"
        ReleaseWorkflow --> JobTest["job: test (uses ./.github/workflows/test.yml)"]
        JobTest -- "Success" --> JobWin["job: build-windows"]
        JobTest -- "Success" --> JobMac["job: build-macos"]
        JobTest -- "Success" --> JobLinux["job: build-linux"]
        JobWin --> GhRelease["gh release create / edit"]
        JobMac --> GhRelease
        JobLinux --> GhRelease
    end
    
    subgraph "Code Entity Space: Container Deployment"
        ReleaseWorkflow -- "Calls" --> DockerWorkflow
        DockerWorkflow --> BuildPush["docker/build-push-action@v7"]
        BuildPush -- "linux/amd64,linux/arm64" --> Registry["Docker Hub & Aliyun Registry"]
    end

    JobTest -- "Success" --> DockerWorkflow
```
Sources: [.github/workflows/test.yml:1-20](), [.github/workflows/release.yml:1-27](), [.github/workflows/docker.yml:1-13]()

## 2. Testing Workflow (`test.yml`)

The `test.yml` workflow serves as the primary quality gate. It executes on every push to `develop`, `main`, or `master` branches as well as pull requests [.github/workflows/test.yml:4-17](). It can also be triggered manually via `workflow_dispatch` or called by other workflows via `workflow_call` [.github/workflows/test.yml:18-19]().

### Docs-Only CI Skip Logic
To optimize CI resource consumption, the workflow implements `paths-ignore` filters so that changes strictly affecting documentation, markdown files, or release notes do not trigger the full test suite [.github/workflows/test.yml:6-17](). The ignored path patterns include:
*   Markdown files (`**.md`) [.github/workflows/test.yml:7-7]().
*   Documentation directories (`docs/**`, `mkdocs/**`) [.github/workflows/test.yml:8-9]().
*   Release assets directory (`releases/**`) [.github/workflows/test.yml:10-10]().

### Test Execution Phases

1.  **Fast Gate**: Executes `pnpm test:gate` which runs unit and integration test suites across monorepo packages [.github/workflows/test.yml:43-44](). This includes repository-level checks (`test:repo`), core package gate tests (`test:gate:core`), UI package tests (`test:gate:ui`), and web package unit tests (`test:gate:web`) [package.json:49-50](). The `test:gate:web` script ensures that core and UI packages are built before running web unit tests [package.json:47-47]().
2.  **E2E Gate**: Installs Playwright browser binaries (`chromium`) via `pnpm exec playwright install --with-deps chromium` [.github/workflows/test.yml:46-47]() and executes `pnpm test:gate:e2e` [.github/workflows/test.yml:49-50](). This command runs UI smoke tests, workspace regression tests, and gate E2E tests in replay mode [package.json:48-48]().
3.  **VCR Replay Mode**: E2E runs leverage the VCR testing system in replay mode to ensure deterministic LLM behavior without making external network requests [package.json:40-40]().

Sources: [.github/workflows/test.yml:1-50](), [package.json:40-50]()

## 3. Release Workflow (`release.yml`), Version Synchronization, and Release Policy

The `release.yml` workflow automates desktop builds and publishing via `electron-builder`. It triggers on version tags matching `v*.*.*` or `v*.*.*-*` (for pre-releases) or via manual `workflow_dispatch` [.github/workflows/release.yml:3-13](). A `concurrency` group serializes release side effects [.github/workflows/release.yml:16-19]().

Title: Desktop Release and Version Sync Flow
```mermaid
graph TD
    A[Git Tag Push or Workflow Dispatch] --> B{validate-release-notes}
    B --> C{prepare-release}
    C --> D[build-windows]
    C --> E[build-macos]
    C --> F[build-linux]
    D --> G[gh release create / edit]
    E --> G
    F --> G
    C --> H[Call docker.yml]

    subgraph "validate-release-notes job"
        B1[Checkout Code]
        B2[Setup Node.js]
        B3[Verify Version & Source Identity] --> scripts_release_channel_js["scripts/release-channel.js"]
        B4[Validate Release Notes File] --> scripts_release_notes_js_check["scripts/release-notes.js check"]
    end

    subgraph "prepare-release job"
        C1[Checkout Code]
        C2[Setup Node.js]
        C3[Get Validated Version Identity] --> scripts_release_channel_js
        C4[Check Published Versions] --> scripts_release_channel_js_check_state["scripts/release-channel.js --check-state"]
        C5[Generate Release Body] --> scripts_release_notes_js_render_body["scripts/release-notes.js render-body"]
        C6[Create or Update Draft Release]
    end

    subgraph "Build Jobs (Windows, macOS, Linux)"
        D1[Checkout Code]
        D2[Install pnpm]
        D3[Setup Node.js]
        D4[Dynamically Configure package.json]
        D5[Install Dependencies]
        D6[Build Desktop App] --> pnpm_build_desktop_ci["pnpm build:desktop:ci"]
        D7[Verify Build Artifacts]
        D8[Upload Release Asset]
    end

    subgraph "Version Synchronization"
        scripts_release_channel_js --> version_output["version, is_prerelease, version_no_prefix, extension_version"]
        scripts_release_notes_js_check --> version_output
        scripts_release_notes_js_render_body --> release_body_md["release_body.md"]
        D4 --> packages_desktop_package_json["packages/desktop/package.json"]
        D4 --> packages_extension_public_manifest_json["packages/extension/public/manifest.json"]
    end

    subgraph "scripts/sync-versions.js"
        sync_versions_js["scripts/sync-versions.js"]
        sync_versions_js --> packages_desktop_package_json
        sync_versions_js --> packages_extension_public_manifest_json
    end

    style scripts_release_channel_js fill:#f9f,stroke:#333,stroke-width:2px
    style scripts_release_notes_js_check fill:#f9f,stroke:#333,stroke-width:2px
    style scripts_release_channel_js_check_state fill:#f9f,stroke:#333,stroke-width:2px
    style scripts_release_notes_js_render_body fill:#f9f,stroke:#333,stroke-width:2px
    style pnpm_build_desktop_ci fill:#f9f,stroke:#333,stroke-width:2px
    style sync_versions_js fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [.github/workflows/release.yml:22-132](), [package.json:58-62](), [packages/desktop/package.json:3-3]()

### Release Channel Policy (`scripts/release-channel.js`)
The `scripts/release-channel.js` utility unifies version validation, pre-release detection, extension manifest version mapping, and tag policies [scripts/release-channel.js:5-22](). It validates that root `package.json`, desktop package version, and release tags match precisely [scripts/release-channel.js:24-35](). It also queries GitHub release history via `gh` CLI to enforce forward-stable release rules and prevent overwriting published releases [scripts/release-channel.js:52-62,92-104]().

### Version Sync Utility (`scripts/sync-versions.js`)
The root `package.json` version serves as the single source of truth. The script `scripts/sync-versions.js` automatically propagates this version to secondary package metadata files:
*   Browser extension manifest: `packages/extension/public/manifest.json` (`version` and `version_name` fields) [packages/extension/public/manifest.json:5-5,34-34]().
*   Desktop application package: `packages/desktop/package.json` (`version` field) [packages/desktop/package.json:3-3]().

The `release.yml` workflow dynamically configures `packages/desktop/package.json` during builds to set the version, repository URL, and publish metadata [.github/workflows/release.yml:158-177]().

### Release Notes Validation and Rendering (`scripts/release-notes.js`)
The `validate-release-notes` job uses `scripts/release-channel.js` to verify identity [.github/workflows/release.yml:48-52]() and `scripts/release-notes.js check` to validate that bilingual release notes exist under `releases/` (e.g., `releases/vX.Y.Z.en.md` and `releases/vX.Y.Z.zh-CN.md`) and adhere to strict section headings and ordering requirements [.github/workflows/release.yml:54-57](). The `prepare-release` job then uses `scripts/release-notes.js render-body` to assemble the GitHub Release body from these markdown files [.github/workflows/release.yml:97-103]().

Sources: [package.json:3-3,58-62](), [packages/desktop/package.json:3-3](), [packages/extension/public/manifest.json:5-5,34-34](), [.github/workflows/release.yml:48-57,91-131,158-177](), [scripts/release-channel.js:1-118](), [scripts/release-notes.js:1-132]()

## 4. Docker Build Workflow (`docker.yml`)

The `docker.yml` workflow builds multi-architecture container images (`linux/amd64`, `linux/arm64`) and pushes them to Docker Hub and Aliyun Container Registry [.github/workflows/docker.yml:75-79](). It is invoked as a reusable workflow by `release.yml`, ensuring images are built only after successful desktop application releases using the same tested commit and version [.github/workflows/docker.yml:4-13]().

### Build Pipeline and Triggers
*   **Workflow Call Trigger**: Invoked by `release.yml`, receiving `version` and `source_sha` inputs [.github/workflows/docker.yml:4-13]().
*   **Version Verification**: Uses `scripts/release-channel.js` to verify release identity and inspect publication state [.github/workflows/docker.yml:44-57]().
*   **Registry Login**: Authenticates with Docker Hub and Aliyun Container Registry [.github/workflows/docker.yml:59-69]().
*   **Buildx and QEMU**: Configures QEMU and Docker Buildx for multi-platform compilation (`linux/amd64`, `linux/arm64`) [.github/workflows/docker.yml:70-71]().
*   **Build & Push Action**: Uses `docker/build-push-action@v7` with GitHub Actions caching (`type=gha`) to push tagged images (`<version>` and `latest` for stable releases) to both registries [.github/workflows/docker.yml:73-90]().
*   **Image Verification & Promotion**: Verifies manifest digests across both registries before promoting stable images to the `latest` tag via `docker buildx imagetools create` [.github/workflows/docker.yml:91-112]().

Sources: [.github/workflows/docker.yml:1-112](), [scripts/release-channel.js:1-118]()

## 5. Deployment Summary

| Target Platform | Workflow File | Trigger Condition | Output / Artifacts |
| :--- | :--- | :--- | :--- |
| **Desktop App** | `release.yml` | Git Tag Push (`v*.*.*`, `v*.*.*-*`) or Dispatch | Windows EXE/ZIP, macOS/Linux binaries via `electron-builder` |
| **Docker Container**| `docker.yml` | Called by `release.yml` (after `test.yml` success) | `linux/amd64`, `linux/arm64` images on Docker Hub & Aliyun |
| **Web Application** | Vercel Integration | Push to `main`/`master` branches | Static SPA distribution (`packages/web/dist`) |
| **Automated Tests** | `test.yml` | Push / PR to `develop`/`main`/`master`, `workflow_dispatch`, `workflow_call` | Vitest unit/integration reports & Playwright VCR E2E reports |

Sources: [.github/workflows/test.yml:1-20](), [.github/workflows/release.yml:3-13](), [.github/workflows/docker.yml:4-13]()

---

# Page: Documentation and Project Knowledge Base

# Documentation and Project Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/archives/106-template-management/README.md](docs/archives/106-template-management/README.md)
- [docs/archives/106-template-management/event-propagation-fix.md](docs/archives/106-template-management/event-propagation-fix.md)
- [docs/archives/106-template-management/troubleshooting.md](docs/archives/106-template-management/troubleshooting.md)
- [docs/archives/112-desktop-ipc-fixes/README.md](docs/archives/112-desktop-ipc-fixes/README.md)
- [docs/archives/112-desktop-ipc-fixes/language-switch-fix.md](docs/archives/112-desktop-ipc-fixes/language-switch-fix.md)
- [docs/archives/123-advanced-features-implementation/README.md](docs/archives/123-advanced-features-implementation/README.md)
- [docs/archives/123-advanced-features-implementation/experience.md](docs/archives/123-advanced-features-implementation/experience.md)
- [docs/archives/123-advanced-features-implementation/implementation.md](docs/archives/123-advanced-features-implementation/implementation.md)
- [docs/archives/README.md](docs/archives/README.md)
- [docs/developer/general-experience.md](docs/developer/general-experience.md)
- [docs/developer/todo.md](docs/developer/todo.md)
- [mkdocs/docs/en/basic/data.md](mkdocs/docs/en/basic/data.md)
- [mkdocs/docs/en/basic/favorites.md](mkdocs/docs/en/basic/favorites.md)
- [mkdocs/docs/en/basic/prompt-garden.md](mkdocs/docs/en/basic/prompt-garden.md)
- [mkdocs/docs/en/index.md](mkdocs/docs/en/index.md)
- [mkdocs/docs/zh/basic/data.md](mkdocs/docs/zh/basic/data.md)
- [mkdocs/docs/zh/basic/favorites.md](mkdocs/docs/zh/basic/favorites.md)
- [mkdocs/docs/zh/basic/prompt-garden.md](mkdocs/docs/zh/basic/prompt-garden.md)
- [mkdocs/docs/zh/index.md](mkdocs/docs/zh/index.md)
- [mkdocs/mkdocs-dev.yml](mkdocs/mkdocs-dev.yml)
- [mkdocs/mkdocs-zh.yml](mkdocs/mkdocs-zh.yml)
- [mkdocs/mkdocs.yml](mkdocs/mkdocs.yml)
- [mkdocs/overrides/partials/header.html](mkdocs/overrides/partials/header.html)
- [mkdocs/requirements.txt](mkdocs/requirements.txt)

</details>



This parent page provides a high-level overview of the `docs/` directory and project knowledge base for the Prompt Optimizer repository. The documentation ecosystem encompasses structured technical guides, numbered architecture decision archives, workspace design notes, a bilingual user documentation site built with `mkdocs`, and a standalone marketing landing page.

For detailed information, please refer to the child pages:
- [Architecture Decision Archives](#7.1) — Summarize `docs/archives/` numbered refactor records (IPC fixes, template management, session stores) and maintenance rules.
- [User Documentation Site (mkdocs) and Marketing Site](#7.2) — Document the `docs/` tree content organization, bilingual configuration (`mkdocs/mkdocs.yml`), and auxiliary features.

Sources: [docs/archives/README.md:1-17](), [docs/developer/general-experience.md:1-6](), [mkdocs/mkdocs.yml:1-22]()

---

## Documentation Ecosystem Overview

The project documentation is organized by target audience and function, separating end-user manuals, developer guides, project management artifacts, and historical refactor archives. 

```mermaid
graph TD
    Root["docs/ Documentation Root"] --> User["user/ User Manuals & Deployment"]
    Root --> Dev["developer/ Technical & Architecture Guides"]
    Root --> Pro["project/ PRD & Status Tracking"]
    Root --> Arc["archives/ Numbered Refactor Records"]
    Root --> Wks["workspace/ Temporary Notes & Experiments"]
    
    Arc --> Arc101["101-singleton-refactor/"]
    Arc --> Arc102["102-web-architecture-refactor/"]
    Arc --> Arc103["103-desktop-architecture/"]
    Arc --> Arc106["106-template-management/"]
    Arc --> Arc112["112-desktop-ipc-fixes/"]
    Arc --> Arc123["123-advanced-features-implementation/"]
    Dev --> GenExp["general-experience.md"]
    Dev --> Todo["todo.md"]
```
*Diagram: Documentation Tree and Knowledge Base Organization linking repository paths to architectural records*

Sources: [docs/archives/README.md:19-74](), [docs/developer/general-experience.md:1-18](), [docs/developer/todo.md:1-147]()

---

## 7.1 Architecture Decision Archives

The `docs/archives/` directory preserves historical refactor records, design documents, troubleshooting guides, and lessons learned during the evolution of the prompt optimizer codebase. Each functional series is tracked using a sequential numbering system starting from `101`, ensuring that architectural decisions and migration contexts remain traceable even if specific features or patterns are subsequently updated [docs/archives/README.md:1-17]().

The archives are categorized into architecture refactoring, feature development, system optimization, and problem fixes. Each archived record contains a `README.md` for an overview and auxiliary files like `plan.md`, `design.md`, `implementation.md`, `experience.md`, and `troubleshooting.md` [docs/archives/README.md:75-85](). For instance, `112-desktop-ipc-fixes/` details solutions for asynchronous IPC call serialization bugs [docs/archives/112-desktop-ipc-fixes/README.md:9-12](), [docs/archives/112-desktop-ipc-fixes/language-switch-fix.md:3-14](). `106-template-management/` addresses event propagation chains across components like `TemplateManager` and `PromptPanelUI` [docs/archives/106-template-management/event-propagation-fix.md:21-47]().

For detailed analysis of historical refactor records, IPC serialization fixes, and governance rules, see [Architecture Decision Archives](#7.1).

Sources: [docs/archives/README.md:1-147](), [docs/archives/112-desktop-ipc-fixes/README.md:1-31](), [docs/archives/112-desktop-ipc-fixes/language-switch-fix.md:3-70](), [docs/archives/106-template-management/event-propagation-fix.md:21-47](), [docs/developer/general-experience.md:9-18]()

---

## 7.2 User Documentation Site (mkdocs) and Marketing Site

The repository maintains public-facing web presences alongside core application packages via `mkdocs/mkdocs.yml` and related configuration files (`mkdocs/mkdocs-dev.yml`):
1. **User Documentation Site**: Built using `mkdocs` with the `material` theme, providing bilingual (English/Chinese) user guides, deployment instructions, workspace overviews (`basic/system-optimization.md`, `image/text2image-workspace.md`), and troubleshooting procedures [mkdocs/mkdocs.yml:1-125]().
2. **Marketing Site / Landing Page (`site/`)**: A standalone landing page and product presentation interface targeting potential users across web and desktop platforms, integrated with auxiliary guides like Prompt Garden (`basic/prompt-garden.md`) and Favorites (`basic/favorites.md`) [mkdocs/docs/zh/index.md:1-209](), [mkdocs/docs/zh/basic/favorites.md:1-210]().

For detailed configuration parameters, content organization conventions, and build instructions, see [User Documentation Site (mkdocs) and Marketing Site](#7.2).

Sources: [mkdocs/mkdocs.yml:1-177](), [mkdocs/docs/zh/index.md:1-209](), [mkdocs/docs/zh/basic/favorites.md:1-210](), [mkdocs/mkdocs-dev.yml:1-177]()

---

# Page: Architecture Decision Archives

# Architecture Decision Archives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/archives/106-template-management/README.md](docs/archives/106-template-management/README.md)
- [docs/archives/106-template-management/event-propagation-fix.md](docs/archives/106-template-management/event-propagation-fix.md)
- [docs/archives/106-template-management/troubleshooting.md](docs/archives/106-template-management/troubleshooting.md)
- [docs/archives/112-desktop-ipc-fixes/README.md](docs/archives/112-desktop-ipc-fixes/README.md)
- [docs/archives/112-desktop-ipc-fixes/ipc-architecture-analysis.md](docs/archives/112-desktop-ipc-fixes/ipc-architecture-analysis.md)
- [docs/archives/112-desktop-ipc-fixes/language-switch-fix.md](docs/archives/112-desktop-ipc-fixes/language-switch-fix.md)
- [docs/archives/115-ipc-serialization-fixes/README.md](docs/archives/115-ipc-serialization-fixes/README.md)
- [docs/archives/115-ipc-serialization-fixes/architecture-evolution.md](docs/archives/115-ipc-serialization-fixes/architecture-evolution.md)
- [docs/archives/115-ipc-serialization-fixes/proxy-layer-serialization.md](docs/archives/115-ipc-serialization-fixes/proxy-layer-serialization.md)
- [docs/archives/119-csp-safe-template-processing/README.md](docs/archives/119-csp-safe-template-processing/README.md)
- [docs/archives/119-csp-safe-template-processing/experience.md](docs/archives/119-csp-safe-template-processing/experience.md)
- [docs/archives/119-csp-safe-template-processing/implementation.md](docs/archives/119-csp-safe-template-processing/implementation.md)
- [docs/archives/119-csp-safe-template-processing/technical-details.md](docs/archives/119-csp-safe-template-processing/technical-details.md)
- [docs/archives/123-advanced-features-implementation/README.md](docs/archives/123-advanced-features-implementation/README.md)
- [docs/archives/123-advanced-features-implementation/experience.md](docs/archives/123-advanced-features-implementation/experience.md)
- [docs/archives/123-advanced-features-implementation/implementation.md](docs/archives/123-advanced-features-implementation/implementation.md)
- [docs/archives/README.md](docs/archives/README.md)
- [docs/developer/general-experience.md](docs/developer/general-experience.md)
- [docs/developer/todo.md](docs/developer/todo.md)
- [packages/core/src/services/llm/electron-proxy.ts](packages/core/src/services/llm/electron-proxy.ts)
- [packages/core/src/services/prompt/electron-proxy.ts](packages/core/src/services/prompt/electron-proxy.ts)
- [packages/core/src/services/template/minimal.ts](packages/core/src/services/template/minimal.ts)
- [packages/core/src/services/template/processor.ts](packages/core/src/services/template/processor.ts)
- [packages/core/src/types/global.d.ts](packages/core/src/types/global.d.ts)
- [packages/core/tests/unit/template/extension-environment.test.ts](packages/core/tests/unit/template/extension-environment.test.ts)
- [packages/core/tests/unit/template/minimal.test.ts](packages/core/tests/unit/template/minimal.test.ts)
- [packages/ui/src/docs/syntax-guide.ts](packages/ui/src/docs/syntax-guide.ts)

</details>



## Purpose and Scope
This page summarizes the architectural decision records (ADRs), refactor logs, and historical design documents stored under the `docs/archives/` directory [docs/archives/README.md](). The archive collection tracks the codebase's evolution from its initial designs through major refactoring milestones—including Electron IPC boundary hardening, CSP-safe template processing migrations, Pinia state centralization, and multi-platform service decoupling—numbered sequentially starting from `101` [docs/archives/README.md](). It serves as an authoritative historical index and technical reference for developers diagnosing past regressions or understanding foundational design constraints.

Sources: [docs/archives/README.md]()

---

## 1. IPC Communication and Serialization Evolution (Records 112 & 115)

Early iterations of desktop deployments suffered from cross-process serialization errors when Vue reactive proxies were passed across the Electron IPC bridge (`Error: An object could not be cloned`). Record `115` (`115-ipc-serialization-fixes`) details the architectural evolution from manual UI-layer object sanitization to transparent, automated serialization inside proxy classes [docs/archives/115-ipc-serialization-fixes/architecture-evolution.md](). The `safeSerializeForIPC` utility [packages/core/src/services/llm/electron-proxy.ts:3]() is used within `ElectronLLMProxy` to ensure that messages and configurations are correctly serialized before being sent over IPC [packages/core/src/services/llm/electron-proxy.ts:25-29]().

Furthermore, Record `112` (`112-desktop-ipc-fixes`) resolved asynchronous UI bugs (such as language switch buttons rendering `Object Promise`) by enforcing strict `await` chains and standardized interfaces like `ITemplateLanguageService` across both Web and Electron renderer environments [docs/archives/112-desktop-ipc-fixes/language-switch-fix.md](). This involved unifying asynchronous interface designs and correctly handling `Promise` returns in Vue components [docs/archives/112-desktop-ipc-fixes/language-switch-fix.md:21-50]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User UI Component Click"] --> B["Vue Reactive Object Input"]
    end

    subgraph "Code Entity Space"
        B --> C["packages/ui/src/components/ModelManager.vue"]
        C --> D["packages/core/src/services/llm/electron-proxy.ts::ElectronLLMProxy.sendMessage"]
        D -- Calls --> E["packages/core/src/utils/ipc-serialization.ts::safeSerializeForIPC"]
        E -- Returns serialized data --> D
        D -- Invokes --> F["window.electronAPI.llm.sendMessage"]
        F -- Handled by --> G["Electron Main Process ipcMain.handle"]
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: IPC Serialization Data Flow bridging UI components to Electron IPC handlers.*

Sources: [docs/archives/README.md](), [docs/archives/115-ipc-serialization-fixes/architecture-evolution.md](), [docs/archives/112-desktop-ipc-fixes/language-switch-fix.md](), [packages/core/src/services/llm/electron-proxy.ts:1-93](), [packages/core/src/types/global.d.ts:13-132]()

---

## 2. Universal CSP-Safe Template Processing (Record 119)

Record `119` (`119-csp-safe-template-processing`) documents the resolution of Content Security Policy (CSP) violations encountered in Chrome Extension environments (`unsafe-eval` restrictions). Initially reliant on engines compiling templates using `new Function()`, the codebase transitioned to a universal, CSP-compliant Mustache engine (`packages/core/src/services/template/minimal.ts`) managed by `TemplateProcessor` [packages/core/src/services/template/processor.ts:45-125]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        H["Prompt Template Content"] --> I["Variable Substitution Request"]
    end

    subgraph "Code Entity Space"
        I --> J["packages/core/src/services/template/processor.ts::TemplateProcessor.processTemplate"]
        J -- Uses --> K["packages/core/src/services/template/minimal.ts::Mustache.render"]
        K -- Validated by --> L["packages/core/tests/unit/template/extension-environment.test.ts"]
    end

    subgraph "Execution Output Space"
        L --> M["Message Array Output"]
    end

    style H fill:none,stroke:#000,stroke-width:2px
    style M fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: Template Processing Pipeline bridging template definitions to the Mustache engine.*

### Key Technical Characteristics of Template Migration
- **Zero Eval Execution**: Eliminates runtime code generation, satisfying Chrome Extension Manifest V3 security requirements.
- **Unified Context Binding**: Merges custom variables and pre-defined runtime keys into `TemplateContext` [packages/core/src/services/template/processor.ts:14-34]().
- **JSON Evidence Helpers**: Implements safe lambda helpers like `helpers.toJson` for structured prompt injection [packages/core/src/services/template/processor.ts:172-177]().

Sources: [docs/archives/README.md](), [docs/archives/119-csp-safe-template-processing/implementation.md](), [packages/core/src/services/template/processor.ts:45-177](), [packages/core/tests/unit/template/extension-environment.test.ts:1-112]()

---

## 3. State Management, Pinia Refactor, and Single Source Architecture (Records 117, 126, 129)

State synchronization across deep component hierarchies caused intermittent UI staleness and broken event propagation (e.g., inside modals or nested workspace columns). The architecture archives capture pivotal state management milestones:

| Record ID | Title | Core Architectural Impact |
| :--- | :--- | :--- |
| **117** | Import/Export Architecture Refactor | Establishes robust schema validation and lossless round-trips for configuration bundles [docs/archives/README.md:46](). |
| **126** | Submode Persistence | Establishes persistent sub-mode state across application reloads, preventing state isolation issues [docs/archives/README.md:63](). |
| **129** | Session Store Single Source Refactor | Centralizes session stores into single sources of truth, removing duplicate reactive states and resolving cross-mode state pollution [docs/archives/README.md:64](). |
| **131** | Testing Redesign & UI Error Gate | Introduces VCR-based deterministic LLM testing and UI error gates to prevent regressions [docs/archives/README.md:73](). |
| **132** | Architecture Migration and Session Persistence Plans | Outlines plans for broader architectural migration and enhanced session persistence [docs/archives/README.md:66](). |

```mermaid
graph TD
    subgraph "Natural Language Space"
        N["User Workspace State Change"] --> O["Session Action Trigger"]
    end

    subgraph "Code Entity Space"
        O --> P["packages/ui/src/stores/session.ts::useSessionStore"]
        P -- Enforces Single Source --> Q["packages/core/src/services/storage/"]
        Q -- Persists to --> R["IndexedDB or FileStorageProvider"]
    end

    style N fill:none,stroke:#000,stroke-width:2px
    style R fill:none,stroke:#000,stroke-width:2px
```
*Diagram 3: Pinia Session Store Architecture bridging user actions to state stores and storage providers.*

To mitigate multi-root component attribute inheritance warnings and deep event propagation breakdown, the team standardized Vue development best practices [docs/developer/general-experience.md]():
- Disabling default attribute inheritance (`defineOptions({ inheritAttrs: false })`) and explicitly binding `v-bind="$attrs"` [docs/developer/general-experience.md:73-89]().
- Replacing `v-if` with `v-show` on modal shells to keep component instances mounted and prevent ref invalidation [docs/developer/general-experience.md:105-116]().
- Enforcing standard `refresh()` exposure methods across nested child components [docs/developer/general-experience.md:147-157]().

Sources: [docs/archives/README.md](), [docs/developer/general-experience.md:68-172]()

---

## 4. System Optimization and Theme Systems (Records 108 & 109)

Records `108` (`108-layout-system`) and `109` (`109-theme-system`) document the stabilization of multi-theme support and layout constraints [docs/archives/README.md:32](). These records detail the CSS variable orchestration, semantic layout wrappers, and dynamic class bindings that allow seamless transitions between light, dark, and specialized operational themes without breaking flexbox constraints (`min-h-0` enforcement and scroll containers).

Sources: [docs/archives/README.md:32](), [docs/developer/general-experience.md:173-184]()

---

## 5. How to Use and Maintain the Architecture Archives

The `docs/archives/` directory is structured to provide full historical context for every major engineering effort [docs/archives/README.md:12-16](). 

### Directory Layout Convention
Every feature or refactor folder adheres to a rigid structural standard [docs/archives/README.md:133-142]():
```
{number}-{feature-name}/
├── README.md           # Overview, timeline, and completion status
├── plan.md             # Initial planning and requirement analysis (optional)
├── design.md           # Architecture and API design specifications (optional)
├── implementation.md   # Step-by-step implementation log (optional)
├── experience.md       # Lessons learned, pitfalls, and best practices (mandatory)
└── troubleshooting.md  # Known issues and diagnostic checklists (optional)
```

### Contribution and Maintenance Rules
1. **Sequential Numbering**: Assign the next incremental number (current max `131`, next suggested `132`) when creating a new archive record [docs/archives/README.md:120](). Numbers are never reused, even if a feature is deprecated [docs/archives/README.md:10]().
2. **Mandatory Experience Summaries**: Every completed archive folder must contain an `experience.md` summarizing technical takeaways to guide future development [docs/archives/README.md:140]().
3. **Cross-Referencing**: Link relevant documentation files back to the primary archive index to preserve traceability across Pull Requests and release notes [docs/archives/README.md:122]().

Sources: [docs/archives/README.md:1-147]()

---

# Page: User Documentation Site (mkdocs) and Marketing Site

# User Documentation Site (mkdocs) and Marketing Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [mkdocs/docs/en/auxiliary/replicate.md](mkdocs/docs/en/auxiliary/replicate.md)
- [mkdocs/docs/en/auxiliary/smart-fill.md](mkdocs/docs/en/auxiliary/smart-fill.md)
- [mkdocs/docs/en/auxiliary/style-learn.md](mkdocs/docs/en/auxiliary/style-learn.md)
- [mkdocs/docs/en/basic/data.md](mkdocs/docs/en/basic/data.md)
- [mkdocs/docs/en/basic/favorites.md](mkdocs/docs/en/basic/favorites.md)
- [mkdocs/docs/en/basic/prompt-garden.md](mkdocs/docs/en/basic/prompt-garden.md)
- [mkdocs/docs/en/index.md](mkdocs/docs/en/index.md)
- [mkdocs/docs/zh/auxiliary/replicate.md](mkdocs/docs/zh/auxiliary/replicate.md)
- [mkdocs/docs/zh/auxiliary/smart-fill.md](mkdocs/docs/zh/auxiliary/smart-fill.md)
- [mkdocs/docs/zh/auxiliary/style-learn.md](mkdocs/docs/zh/auxiliary/style-learn.md)
- [mkdocs/docs/zh/basic/data.md](mkdocs/docs/zh/basic/data.md)
- [mkdocs/docs/zh/basic/favorites.md](mkdocs/docs/zh/basic/favorites.md)
- [mkdocs/docs/zh/basic/prompt-garden.md](mkdocs/docs/zh/basic/prompt-garden.md)
- [mkdocs/docs/zh/index.md](mkdocs/docs/zh/index.md)
- [mkdocs/mkdocs-dev.yml](mkdocs/mkdocs-dev.yml)
- [mkdocs/mkdocs-zh.yml](mkdocs/mkdocs-zh.yml)
- [mkdocs/mkdocs.yml](mkdocs/mkdocs.yml)
- [mkdocs/overrides/main.html](mkdocs/overrides/main.html)
- [mkdocs/overrides/partials/header.html](mkdocs/overrides/partials/header.html)
- [mkdocs/requirements.txt](mkdocs/requirements.txt)
- [site/src/main.js](site/src/main.js)
- [site/src/styles.css](site/src/styles.css)

</details>



## Purpose and Scope
This document details the architecture, configuration, and content organization of the bilingual user documentation site (powered by MkDocs and the Material theme) and the standalone marketing landing page (located in `site/`). It covers build pipelines, i18n configurations, auxiliary feature documentation structures, and client-side runtime scripts.

---

## 1. MkDocs Bilingual Documentation Site Architecture
The documentation infrastructure relies on MkDocs with folder-based internationalization (`docs_structure: folder`) managing Chinese (`zh`) and English (`en`) versions [mkdocs/mkdocs.yml:62-63](). The configuration defines source directories, output targets, theme attributes, and active plugins (`search`, `mermaid2`, `i18n`) [mkdocs/mkdocs.yml:8-62]().

Development environments utilize a streamlined configuration (`mkdocs-dev.yml`) which optimizes build speed by disabling heavy pygments server-side highlighting (`use_pygments: false`) and simplifying URL patterns (`use_directory_urls: false`) [mkdocs/mkdocs-dev.yml:138-172]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    
    A["MarkdownSources\n(mkdocs/docs/)"] --> B["i18nPlugin\n(mkdocs/mkdocs.yml:61)"]
    B --> C["ChineseNavTree\n(docs/zh/)"]
    B --> D["EnglishNavTree\n(docs/en/)"]
    C --> E["MaterialThemeRenderer\n(mkdocs/overrides/)"]
    D --> E
    E --> F["StaticSiteOutput\n(mkdocs/site/)"]

    classDef default stroke:#000,fill:none;
```
*Diagram 1: MkDocs Build and i18n Data Flow linking documentation namespaces to build configuration components.*

Sources: [mkdocs/mkdocs.yml:1-177](), [mkdocs/mkdocs-dev.yml:1-177]()

---

## 2. Content Organization and Navigation Tree
The `docs/` directory is structured hierarchically by language and functional domain. The navigation schema segregates getting started guides, workspace specifications, general capabilities, auxiliary features, deployment instructions, and use-case examples [mkdocs/mkdocs.yml:69-177]().

| Navigation Category | Directory Path / Focus | Target Audience / Purpose |
| :--- | :--- | :--- |
| **Getting Started** | `docs/user/`, `docs/basic/models.md` | Initial model configuration, quick start, workspace selection [mkdocs/mkdocs.yml:69-75]() |
| **Workspace Guides** | `docs/basic/`, `docs/advanced/`, `docs/image/` | Detailed workspace rules (System, User, Variable, Context, T2I, I2I, Multi-Image) [mkdocs/mkdocs.yml:76-83]() |
| **General Capabilities**| `docs/basic/templates.md`, `history.md`, `favorites.md` | Template management, version chains, favorites, prompt garden integration [mkdocs/mkdocs.yml:84-90]() |
| **Auxiliary Features** | `docs/auxiliary/` | Smart Variable Fill, Text-to-Image Replicate, Style Learning [mkdocs/mkdocs.yml:91-94]() |
| **Deployment & Support** | `docs/deployment/`, `docs/help/` | Web, desktop, extension, Docker configurations, troubleshooting [mkdocs/mkdocs.yml:95-107]() |

Sources: [mkdocs/mkdocs.yml:68-177](), [mkdocs/docs/zh/index.md:1-209]()

---

## 3. Auxiliary Feature Guides and Domain Documentation
The documentation tree includes operational guides for specialized prompt optimization features:
- **Smart Variable Fill**: Documents automatic variable derivation using evaluation models, batch/single field filling, and preview dialog validation [mkdocs/docs/en/auxiliary/smart-fill.md:1-55]().
- **Text-to-Image Replicate**: Explains reverse-engineering prompt parameters, composition rules, and semantic variable extraction from reference images [mkdocs/docs/en/auxiliary/replicate.md:1-53]().
- **Style Learning**: Covers color tone, lighting, and composition extraction while preserving the base prompt's subject [mkdocs/docs/en/auxiliary/style-learn.md:1-65]().
- **Favorites & Import**: Outlines curation distinctions between history chains and favorites, resource-aware `.po-favorites.zip` packages, and single-favorite HTML/PNG export [mkdocs/docs/en/basic/favorites.md:1-193]().
- **Data Management**: Documents local full-environment JSON backups, remote storage providers (v2.11.0), storage overview diagnostics, and startup recovery safety checks [mkdocs/docs/en/basic/data.md:1-143]().

Sources: [mkdocs/docs/en/auxiliary/smart-fill.md:1-55](), [mkdocs/docs/en/auxiliary/replicate.md:1-53](), [mkdocs/docs/en/auxiliary/style-learn.md:1-65](), [mkdocs/docs/en/basic/favorites.md:1-193](), [mkdocs/docs/en/basic/data.md:1-143]()

---

## 4. Standalone Marketing Landing Page (`site/`) Implementation
The root-level marketing site (`site/`) serves as the public landing page. It features client-side state management, locale switching between Simplified Chinese (`zh-CN`) and English (`en`), theme toggling (`system`, `dark`, `light`), and Vercel Analytics integration [site/src/main.js:1-32]().

The site's content is defined within the `translations` object in `site/src/main.js`, which holds all text strings for both supported languages, including navigation, hero section, workflow steps, scenario descriptions, access points, and footer details [site/src/main.js:11-155](). This allows for a fully localized user experience without server-side rendering.

The build process for the marketing site is handled by Vite, as defined in package scripts (`dev`, `build`, `preview`) [site/src/main.js:1-32]().

```mermaid
graph TD
    sub3["NaturalLanguageSpace"]
    sub4["CodeEntitySpace"]

    A["UserAction\n(ToggleLocale/Theme)"] --> B["EventHandlers\n(site/src/main.js:6)"]
    B --> C["TranslationDictionary\n(site/src/main.js:11)"]
    C --> D["DOMAttributeUpdater\n(site/src/main.js:13)"]
    B --> E["AnalyticsInjector\n(site/src/main.js:2)"]
    E --> F["VercelAnalytics\n(inject)"]

    classDef default stroke:#000,fill:none;
```
*Diagram 2: Marketing Site Localization & Rendering Architecture mapping user inputs to entry point functions in `site/src/main.js`.*

Sources: [site/src/main.js:1-226]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/user/README.md](docs/user/README.md)
- [docs/user/context-mode.md](docs/user/context-mode.md)
- [docs/user/context-mode_en.md](docs/user/context-mode_en.md)
- [docs/user/deployment/cloudflare-pages.md](docs/user/deployment/cloudflare-pages.md)
- [docs/user/deployment/cloudflare-pages_en.md](docs/user/deployment/cloudflare-pages_en.md)
- [docs/user/deployment/vercel.md](docs/user/deployment/vercel.md)
- [docs/user/deployment/vercel_en.md](docs/user/deployment/vercel_en.md)
- [mkdocs/docs/en/deployment/web.md](mkdocs/docs/en/deployment/web.md)
- [mkdocs/docs/zh/deployment/web.md](mkdocs/docs/zh/deployment/web.md)
- [packages/core/src/services/adapters/index.ts](packages/core/src/services/adapters/index.ts)
- [packages/core/src/services/compare/errors.ts](packages/core/src/services/compare/errors.ts)
- [packages/core/src/services/compare/index.ts](packages/core/src/services/compare/index.ts)
- [packages/core/src/services/compare/types.ts](packages/core/src/services/compare/types.ts)
- [packages/core/src/services/evaluation/errors.ts](packages/core/src/services/evaluation/errors.ts)
- [packages/core/src/services/history/errors.ts](packages/core/src/services/history/errors.ts)
- [packages/core/src/services/llm/errors.ts](packages/core/src/services/llm/errors.ts)
- [packages/core/src/services/model/errors.ts](packages/core/src/services/model/errors.ts)
- [packages/core/src/services/prompt/factory.ts](packages/core/src/services/prompt/factory.ts)
- [packages/core/src/services/shared/index.ts](packages/core/src/services/shared/index.ts)
- [packages/ui/src/components/InputPanel.vue](packages/ui/src/components/InputPanel.vue)
- [packages/ui/src/components/app-layout/PromptOptimizerApp.vue](packages/ui/src/components/app-layout/PromptOptimizerApp.vue)
- [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue](packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue)
- [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue](packages/ui/src/components/basic-mode/BasicUserWorkspace.vue)
- [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue](packages/ui/src/components/context-mode/ContextSystemWorkspace.vue)
- [packages/ui/src/components/context-mode/ContextUserWorkspace.vue](packages/ui/src/components/context-mode/ContextUserWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageImage2ImageWorkspace.vue](packages/ui/src/components/image-mode/ImageImage2ImageWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageMultiImageWorkspace.vue](packages/ui/src/components/image-mode/ImageMultiImageWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue](packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue)
- [packages/ui/tests/unit/components/TestWorkspaceControls.spec.ts](packages/ui/tests/unit/components/TestWorkspaceControls.spec.ts)
- [vercel.json](vercel.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



## Purpose and Scope

This glossary defines technical terms, codebase-specific jargon, abbreviations, and domain concepts within the Prompt Optimizer repository (`https://github.com/linshenkx/prompt-optimizer`). It provides precise definitions and code pointers for onboarding developers and contributors, covering prompt engineering concepts, architecture patterns, testing terminology, and platform-specific implementations.

---

## 1. Core Architecture Patterns

### Workspace
A workspace is a top-level UI container corresponding to a specific prompt optimization mode. Each workspace manages a split-pane layout for input, optimization, and testing results, maintaining session state and coordinating interactions.

- **Basic Mode**: Simple optimization for System or User prompts (`BasicSystemWorkspace`, `BasicUserWorkspace`).
- **Pro/Context Mode**: Multi-turn conversation or variable-driven complex prompts (`ContextSystemWorkspace`, `ContextUserWorkspace`).
- **Image Mode**: Workflows for Text-to-Image (`ImageText2ImageWorkspace`), Image-to-Image (`Image2ImageWorkspace`), and Multi-Image generation (`ImageMultiImageWorkspace`).

**Code pointers:**
- Basic system workspace implementation: [packages/ui/src/stores/session/useBasicSystemSession.ts:80-126]()
- Context system workspace implementation: [packages/ui/src/stores/session/useProMultiMessageSession.ts:33-64]()
- Context user workspace implementation: [packages/ui/src/stores/session/useProVariableSession.ts:66-100]()
- Image Text-to-Image workspace: [packages/ui/src/stores/session/useImageText2ImageSession.ts:73-103]()
- Image-to-Image workspace: [packages/ui/src/stores/session/useImageImage2ImageSession.ts:74-107]()
- Multi-Image workspace: [packages/ui/src/stores/session/useImageMultiImageSession.ts:74-107]()

Sources: [packages/ui/src/stores/session/useBasicSystemSession.ts:80-126](), [packages/ui/src/stores/session/useProMultiMessageSession.ts:33-64](), [packages/ui/src/stores/session/useProVariableSession.ts:66-100](), [packages/ui/src/stores/session/useImageText2ImageSession.ts:73-103](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:74-107](), [packages/ui/src/stores/session/useImageMultiImageSession.ts:74-107]()

---

### Session Store
Pinia-based reactive stores that persist workspace state, including current prompts, selected AI models, variable values, and test variants.

- Sessions are isolated per mode to prevent state leakage.
- Sessions support multimodal state and session projection utilities for standard exports.

**Code pointers:**
- Basic System Session Store: [packages/ui/src/stores/session/useBasicSystemSession.ts:1-14]()
- Pro Variable Session Store: [packages/ui/src/stores/session/useProVariableSession.ts:1-8]()
- Pro Multi-Message Session Store: [packages/ui/src/stores/session/useProMultiMessageSession.ts:1-9]()
- Image Text2Image Session Store: [packages/ui/src/stores/session/useImageText2ImageSession.ts:1-7]()
- Image Image2Image Session Store: [packages/ui/src/stores/session/useImageImage2ImageSession.ts:1-8]()
- Image MultiImage Session Store: [packages/ui/src/stores/session/useImageMultiImageSession.ts:1-8]()
- Session Persistence Utilities: [packages/ui/src/stores/session/sessionPersistence.ts:1-10]()

Sources: [packages/ui/src/stores/session/useBasicSystemSession.ts:1-14](), [packages/ui/src/stores/session/useProVariableSession.ts:1-8](), [packages/ui/src/stores/session/useProMultiMessageSession.ts:1-9](), [packages/ui/src/stores/session/useImageText2ImageSession.ts:1-7](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:1-8](), [packages/ui/src/stores/session/useImageMultiImageSession.ts:1-8](), [packages/ui/src/stores/session/sessionPersistence.ts:1-10]()

---

### Adapter Pattern
A design pattern used in the `LLMService` and image service layers to abstract provider-specific API details across various vendors.

- The text adapter registry maintains a map of providers to their implementations.
- Adapters transform standard message arrays into provider-specific payloads.

**Code pointers:**
- `LLMService` constructor using `ITextAdapterRegistry`: [packages/core/src/services/llm/service.ts:26-31]()
- `TextAdapterRegistry` export: [packages/core/src/index.ts:53]()
- `ImageAdapterRegistry` export: [packages/core/src/index.ts:85]()

Sources: [packages/core/src/services/llm/service.ts:26-31](), [packages/core/src/index.ts:53](), [packages/core/src/index.ts:85]()

---

### Natural Language to Code Entity Mapping (Part 1)

This diagram bridges the gap between user-facing prompt operations and the underlying code entities responsible for model configuration and execution.

**Diagram: UI Action to Core Service Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        U1[""AddCustomModel""]
        U2[""InitializeModels""]
        U3[""ConvertLegacyConfig""]
    end

    subgraph "CodeEntitySpace"
        C1["ModelManager.addModel"]
        C2["ModelManager.init"]
        C3["convertLegacyToTextModelConfig"]
    end

    subgraph "ImplementationFiles"
        F1["packages/core/src/services/model/manager.ts"]
        F2["packages/core/src/services/model/manager.ts"]
        F3["packages/core/src/services/model/converter.ts"]
    end

    U1 --> C1
    U2 --> C2
    U3 --> C3

    C1 --> F1
    C2 --> F2
    C3 --> F3
```

Sources: [packages/core/src/services/model/manager.ts:28-82](), [packages/core/src/services/model/converter.ts:1-21]()

---

### Natural Language to Code Entity Mapping (Part 2)

This second mapping diagram links utility-level natural language requests (such as text model configuration and metadata handling) to their implementation structures.

**Diagram: Dynamic Configuration to Utility Code Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1[""GetTextModelConfigIdentity""]
        NL2[""ResolveTextModelMetadata""]
        NL3[""HasExplicitTextModelIdentity""]
    end

    subgraph "CodeEntitySpace"
        CE1["getTextModelConfigIdentity"]
        CE2["resolveTextModelMetadata"]
        CE3["hasExplicitTextModelIdentity"]
    end

    subgraph "ImplementationFiles"
        IF1["packages/core/src/services/model/metadata-resolver.ts"]
        IF2["packages/core/src/services/model/metadata-resolver.ts"]
        IF3["packages/core/src/services/model/metadata-resolver.ts"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3

    CE1 --> IF1
    CE2 --> IF2
    CE3 --> IF3
```

Sources: [packages/core/src/services/model/metadata-resolver.ts:1-25]()

---

## 2. Advanced Concepts & Key Terminology

### prompt-optimizer-standard
A format marker (metadata tag) used in exported JSON files to identify native standard formats. This enables lossless round-trip processing, ensuring complex data like message histories, tool calls, and precise model parameters are preserved during import/export.

**Code pointers:**
- Core service entry point and data exports: [packages/core/src/index.ts:152-165]()

Sources: [packages/core/src/index.ts:152-165]()

---

### Preflight Validation
A safety mechanism used in batch imports and model managers. Before data is written to persistence layers, the system validates the entire batch structure and capabilities. If any entry is malformed or violates provider/model metadata consistency, the operation aborts to prevent partial data corruption.

**Code pointers:**
- Model manager unit tests checking metadata mismatches: [packages/core/tests/unit/model/manager.test.ts:82-95]()
- `LLMService.validateMessages` for message format validation: [packages/core/src/services/llm/service.ts:34-54]()
- `LLMService.validateModelConfig` for model configuration validation: [packages/core/src/services/llm/service.ts:58-77]()

Sources: [packages/core/tests/unit/model/manager.test.ts:82-95](), [packages/core/src/services/llm/service.ts:34-54](), [packages/core/src/services/llm/service.ts:58-77]()

---

### Lossless Round-Trip Import/Export
An architecture pattern ensuring that exporting user data (prompts, model configurations, history chains, metadata) to JSON and subsequently re-importing it results in zero data loss or structural degradation.

**Code pointers:**
- Core package entry point and storage exports: [packages/core/src/index.ts:127-144]()
- DataManager for import/export functionality: [packages/core/src/index.ts:161-165]()

Sources: [packages/core/src/index.ts:127-144](), [packages/core/src/index.ts:161-165]()

---

### Built-in Model Auto-Migration
A background initialization process in `ModelManager` and `ImageModelManager` that updates built-in model definitions and metadata without overwriting user customizations, and automatically enables built-in models when corresponding API keys are supplied.

**Code pointers:**
- Model manager initialization loop and built-in patching: [packages/core/src/services/model/manager.ts:96-180]()
- `ModelManager` constructor and `init` method: [packages/core/src/services/model/manager.ts:34-42]()

Sources: [packages/core/src/services/model/manager.ts:34-180]()

---

## 3. Platform & Data Flow Mapping

**Diagram: System Data Flow Architecture**
```mermaid
graph LR
    subgraph "DeploymentTargets"
        Web[""WebClient""]
        Desktop[""ElectronApp""]
        Docker[""DockerContainer""]
    end

    subgraph "CoreServices"
        MM[""ModelManager""]
        IMM[""ImageModelManager""]
        TM[""TemplateManager""]
        HS[""HistoryManager""]
    end

    subgraph "StorageAdapters"
        Storage[""StorageAdapter""]
        Dexie[""DexieStorageProvider""]
        File[""FileStorageProvider""]
        Local[""LocalStorageProvider""]
        Memory[""MemoryStorageProvider""]
    end

    Web --> MM
    Web --> IMM
    Web --> TM
    Web --> HS

    Desktop --> MM
    Desktop --> IMM
    Desktop --> TM
    Desktop --> HS

    Docker --> MM
    Docker --> IMM
    Docker --> TM
    Docker --> HS

    MM --> Storage
    IMM --> Storage
    TM --> Storage
    HS --> Storage

    Storage --> Dexie
    Storage --> File
    Storage --> Local
    Storage --> Memory
```

Sources: [packages/core/src/services/model/manager.ts:28-42](), [packages/core/src/services/image-model/manager.ts:1-35](), [packages/core/src/services/template/manager.ts:1-30](), [packages/core/src/services/history/manager.ts:1-30](), [packages/core/src/index.ts:127-134]()

---

## 4. Technical Terms Reference Table

| Term | Definition | Code Pointers |
| :--- | :--- | :--- |
| **TextModelConfig** | Core configuration schema defining text models, capabilities, connection properties, and parameter overrides. | [packages/core/src/services/model/types.ts:1-100]() |
| **ImageModelConfig** | Configuration schema for text-to-image and image-to-image generation models. | [packages/core/src/services/image/types.ts:100-103]() |
| **ModelIdentity** | Unique provider/model strings used for schema validation and cross-storage normalization. | [packages/core/src/services/model/metadata-resolver.ts:1-10]() |
| **StorageAdapter** | Bridge wrapper providing advanced CRUD capabilities across various concrete storage providers. | [packages/core/src/services/storage/adapter.ts:1-20]() |
| **PromptOptimizerApp** | Root orchestrator component uniting application shell, internationalization, and service injection. | [packages/ui/src/components/PromptOptimizerApp.vue:1-30]() |
| **ModelManager** | Manages the lifecycle of text model configurations, including CRUD operations, migration, and auto-enablement. | [packages/core/src/services/model/manager.ts:28-42]() |
| **ImageModelManager** | Manages the lifecycle of image model configurations, similar to `ModelManager` but for image generation models. | [packages/core/src/services/image-model/manager.ts:1-35]() |
| **TemplateManager** | Manages prompt templates, including categories, CRUD operations, and language-specific content. | [packages/core/src/services/template/manager.ts:1-30]() |
| **HistoryManager** | Manages the history of prompt optimizations, tracking versions and chains of iterations. | [packages/core/src/services/history/manager.ts:1-30]() |
| **TestPanelVersionValue** | Defines the source for a test variant's prompt content, e.g., 'workspace', 'previous', 'v0', or a specific version number. | [packages/ui/src/stores/session/useBasicSystemSession.ts:40-47](), [packages/ui/src/stores/session/useProVariableSession.ts:35-36](), [packages/ui/src/stores/session/useProMultiMessageSession.ts:67-73](), [packages/ui/src/stores/session/useImageText2ImageSession.ts:48-51](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:48-51]() |

Sources: [packages/core/src/services/model/types.ts:1-100](), [packages/core/src/services/image/types.ts:100-103](), [packages/core/src/services/model/metadata-resolver.ts:1-10](), [packages/core/src/services/storage/adapter.ts:1-20](), [packages/ui/src/components/PromptOptimizerApp.vue:1-30](), [packages/core/src/services/model/manager.ts:28-42](), [packages/core/src/services/image-model/manager.ts:1-35](), [packages/core/src/services/template/manager.ts:1-30](), [packages/core/src/services/history/manager.ts:1-30](), [packages/ui/src/stores/session/useBasicSystemSession.ts:40-47]()