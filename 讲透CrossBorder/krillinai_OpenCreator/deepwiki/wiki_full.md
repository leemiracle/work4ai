# Page: Overview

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

# Page: Getting Started & Development Workflow

# Getting Started & Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [apps/daemon/package.json](apps/daemon/package.json)
- [apps/desktop/packaging/daemon-runtime/package.json](apps/desktop/packaging/daemon-runtime/package.json)
- [apps/desktop/packaging/daemon-runtime/pnpm-lock.yaml](apps/desktop/packaging/daemon-runtime/pnpm-lock.yaml)
- [apps/desktop/test/release-runtime-regressions.test.mjs](apps/desktop/test/release-runtime-regressions.test.mjs)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/vite.config.ts](apps/web/vite.config.ts)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page details the developer setup, workspace configuration, compilation chains, build tools, environment variables, and runtime layout for OpenCreator (`https://github.com/krillinai/OpenCreator`). It targets engineers setting up a local development environment or working with the monorepo's core build tools, Vite integration plugins, and execution scripts.

---

## 1. Monorepo Setup & pnpm Workspace Configuration

OpenCreator is structured as a pnpm workspace managed by a root `package.json` [package.json:1-58] and `pnpm-lock.yaml` [pnpm-lock.yaml:1-23]. The project relies on `pnpm@9.15.0` [package.json:5] to enforce strict hoisting rules, workspace linking (`workspace:*`), and deterministic dependency management across packages (`packages/*`), applications (`apps/*`), and runtime services (`runtime/*`).

The workspace root coordinates builds through inter-package dependencies where protocol definitions and shared configurations must be built before downstream services (`apps/daemon`, `apps/web`, `apps/desktop`) can typecheck or run.

```mermaid
graph TD
  Root["root package.json"] --> Protocol["@opencreator/protocol packages/protocol"]
  Root --> Config["@opencreator/config packages/config"]
  Root --> SkillMarket["@opencreator/skill-market packages/skill-market"]
  Root --> WritingTemplates["@opencreator/writing-templates packages/writing-templates"]
  Protocol --> Daemon["@opencreator/daemon apps/daemon"]
  Config --> Daemon
  SkillMarket --> Daemon
  WritingTemplates --> Daemon
  Daemon --> Web["@opencreator/web apps/web"]
  Daemon --> Desktop["@opencreator/desktop apps/desktop"]

  classDef code fill:none,stroke:#000,stroke-width:1px;
  class Root,Protocol,Config,SkillMarket,WritingTemplates,Daemon,Web,Desktop code;
```
*Figure 1: Workspace dependency topology linking root packages to application containers.*

Sources: [package.json:1-39](), [apps/daemon/package.json:23-31]()

---

## 2. Development Commands & Workspace Dependency Chains

Development workflows are driven by root-level and package-level scripts. Before executing any development or build command, workspace protocols and compiler packages must be built to resolve TypeScript path mappings and contract definitions.

### Key Development Scripts

| Command | Target Workspace | Description |
| :--- | :--- | :--- |
| `pnpm daemon:dev` | `@opencreator/daemon` | Compiles shared packages and launches the Fastify backend via `scripts/dev.mjs` [package.json:16] |
| `pnpm web:dev` | `@opencreator/web` | Prepares runtimes, builds protocol dependencies, and starts the Vite SPA [package.json:17] |
| `pnpm desktop:dev` | `@opencreator/desktop` | Boots the Electron host environment [package.json:19] |
| `pnpm templates:compile` | `@opencreator/daemon` | Compiles creator templates into `.runtime/generated/creator-presets` [package.json:26] |

The daemon pre-dev script enforces that protocol schemas, configuration types, skill markets, and writing templates are pre-built:
```json
"predev": "pnpm --filter @opencreator/protocol build && pnpm --filter @opencreator/config build && pnpm --filter @opencreator/skill-market build && pnpm --filter @opencreator/writing-templates build"
```
Sources: [apps/daemon/package.json:9-11](), [package.json:16-19]()

---

## 3. Environment Variables & Runtime Layout

OpenCreator uses dedicated environment variables to locate data stores, model caches, and local configurations. These variables govern file paths during development and packaging:

* `OPENCREATOR_DATA_DIR`: Defines the root directory for SQLite databases, temporary artifacts, and generated media outputs. Defaults to the local user data path or `.runtime/` in development.
* `CODEX_HOME`: Points to the Codex CLI home directory, determining where model adapters, agent definitions, and local capabilities reside.
* `OPENCREATOR_PRESET_CATALOG_ROOT`: Overrides the default compilation destination for creator templates, falling back to `../../.runtime/generated/creator-presets` [apps/web/vite.config.ts:37-40].

### Local `.runtime` Layout
During local development and test runs, a `.runtime/` directory is generated at the monorepo root [.gitignore:6]. Its structure includes:
```text
.runtime/
├── generated/
│   └── creator-presets/
│       ├── catalog.json
│       ├── manifest.json
│       └── assets/
└── daemon/
    ├── opencreator.db
    └── logs/
```

```mermaid
graph TD
  Env["Environment Variables"] --> DataDir["OPENCREATOR_DATA_DIR"]
  Env --> CodexHome["CODEX_HOME"]
  Env --> PresetRoot["OPENCREATOR_PRESET_CATALOG_ROOT"]
  
  DataDir --> Runtime["Local .runtime/ Layout"]
  CodexHome --> Runtime
  PresetRoot --> Generated["Generated Presets Directory"]
  Generated --> Catalog["catalog.json & manifest.json"]

  classDef code fill:none,stroke:#000,stroke-width:1px;
  class Env,DataDir,CodexHome,PresetRoot,Runtime,Generated,Catalog code;
```
*Figure 2: Environment configuration routing into the local `.runtime` directory layout.*

Sources: [.gitignore:6-7](), [apps/web/vite.config.ts:37-40]()

---

## 4. Vite Configuration & Static Resource Plugins

The web frontend (`apps/web`) uses Vite with custom plugins defined in `apps/web/vite.config.ts` [apps/web/vite.config.ts:46-61]. Two core plugins manage local assets and runtime proxies:
1. `opencreatorStaticResourcesPlugin()`: Intercepts requests for creator preset images, videos, and subtitle fonts, streaming files directly from the compiled catalog root or font directories with support for `Range` requests and `HEAD` operations [apps/web/vite.config.ts:63-116].
2. `opencreatorRuntimeDevPlugin()`: Coordinates proxying between the Vite development server and the background Fastify daemon.

```mermaid
sequenceDiagram
  participant Client as "Browser SPA"
  participant Vite as "Vite Dev Server apps/web/vite.config.ts"
  participant Plugin as "opencreatorStaticResourcesPlugin"
  participant FileSys as "Local Filesystem .runtime/"

  Client->>Vite: GET /creator-presets/hash.mp4
  Vite->>Plugin: configureServer() middleware check
  Plugin->>FileSys: sendStaticFile() with Range validation
  FileSys--Returned->>Plugin: ReadStream chunk / 206 Partial Content
  Plugin--Response->>Client: Stream video asset with caching headers
```
*Sequence 1: Static resource handling through Vite middleware.*

Sources: [apps/web/vite.config.ts:63-161]()

---

# Page: System Architecture & Data Flow

# System Architecture & Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/daemon/src/api/server.ts](apps/daemon/src/api/server.ts)
- [apps/daemon/src/main.ts](apps/daemon/src/main.ts)
- [apps/web/e2e/fixtures/runtime.ts](apps/web/e2e/fixtures/runtime.ts)
- [apps/web/e2e/web-desktop-parity.spec.ts](apps/web/e2e/web-desktop-parity.spec.ts)
- [docs/id/README.md](docs/id/README.md)
- [docs/ja/README.md](docs/ja/README.md)
- [docs/ko/README.md](docs/ko/README.md)
- [docs/ru/README.md](docs/ru/README.md)
- [docs/zh/README.md](docs/zh/README.md)

</details>



This document details the core architectural patterns, execution boundaries, data persistence strategies, and communication protocols governing the OpenCreator runtime daemon (`apps/daemon`), frontend applications (`apps/web` and `apps/desktop`), and its underlying Codex CLI integration.

---

## 1. Security Boundaries: Loopback Binding & Cryptographic Tokens

OpenCreator enforces a strict local security boundary to ensure that file attachments, configuration credentials, and execution logs remain bound to the host environment. The Fastify HTTP server binds exclusively to the loopback interface (`127.0.0.1`) and requires a cryptographically secure runtime token for all incoming requests.

During bootstrap (`apps/daemon/src/main.ts`), the daemon generates a runtime bearer token using `createRuntimeToken()` [apps/daemon/src/main.ts:25-65]() and binds the Fastify server instance created by `buildServer()` to port `0` on localhost [apps/daemon/src/main.ts:140-164](). The resulting address and token are communicated to the parent process (such as the Electron desktop host) via secure parent-port messaging or standard output streams [apps/daemon/src/main.ts:175-180]().

```mermaid
title "OpenCreator Boot and Security Boundary Architecture"
graph TD
    subgraph HostSystem["Host Operating System"]
        Electron["apps/desktop (Electron Host)"]
        Browser["apps/web (SPA Frontend)"]
    end

    subgraph Daemon["apps/daemon (Fastify Server)"]
        Main["apps/daemon/src/main.ts"] --> TokenGen["createRuntimeToken()"]
        TokenGen --> FastifyCore["buildServer() apps/daemon/src/api/server.ts"]
        FastifyCore --> LoopbackBind["HTTP Listen 127.0.0.1:0"]
    end

    Electron -->|Spawn & Monitor| Main
    Browser -->|HTTP + Bearer Token| LoopbackBind
    Electron -->|HTTP + Bearer Token| LoopbackBind

    classDef process fill:none,stroke:#000,stroke-width:2px;
    class Main,FastifyCore process;
```

Sources: [apps/daemon/src/main.ts:25-180](), [apps/daemon/src/api/server.ts:1-1426]()

---

## 2. Dual-Mode Workspace & Agent State Machine

OpenCreator unifies two primary interaction paradigms—visual creator workspaces (content tools such as video translation, smart dubbing, and thumbnail generation) and natural language Agent conversations—under a single collaborative state machine. 

Job execution states, multi-stage runner pipelines (`createCreatorStageRunner`), and command dispatchers (`createCreatorCommandDispatcher`) operate on shared database records. When a user modifies parameters in the visual workspace or issues a conversational instruction via the Agent chat panel, both actions write through identical REST APIs or internal tool routing handlers, preventing divergence between conversational state and UI controls.

```mermaid
title "Dual-Mode State Machine Synchronization Flow"
graph TD
    subgraph VisualSpace["Visual Workspace UI (apps/web)"]
        UIAction["User Parameter Update"]
    end

    subgraph AgentSpace["Agent Conversation (Codex CLI Integration)"]
        ChatPrompt["Natural Language Prompt / Run"]
    end

    subgraph CoreEngine["Creator Engine & Daemon (apps/daemon)"]
        Dispatcher["createCreatorCommandDispatcher()"]
        StageRunner["createCreatorStageRunner()"]
        Database[(SQLite Persistence Layer)]
    end

    UIAction -->|HTTP API Request| Dispatcher
    ChatPrompt -->|Internal Tool Call| Dispatcher
    Dispatcher --> StageRunner
    StageRunner -->|State Persistence| Database
    Database -->|SSE / Runtime Events| VisualSpace
    Database -->|SSE / Runtime Events| ChatPrompt

    classDef engine fill:none,stroke:#000,stroke-width:2px;
    class Dispatcher,StageRunner,Database engine;
```

Sources: [apps/daemon/src/api/server.ts:27-40](), [README.md:36-55]()

---

## 3. SSE & Runtime API Layer

The Fastify application container assembled in `apps/daemon/src/api/server.ts` exposes a comprehensive RESTful Runtime API alongside Server-Sent Events (SSE) endpoints. 

The API layer coordinates subsystems including:
- **Agent and Thread management**: Handling conversation history, execution runs, and schedule injections (`createAgentScheduleProcessInjector`, `createAgentScheduleRunInjector`).
- **Creator Tool Operations**: Executing media processing, translation pipelines, and document uploads via specialized executors (`createVideoTranslationExecutor`, `createSmartDubbingExecutor`, etc.).
- **Real-Time Event Streams**: Broadcasting background run statuses, job stage changes, and component readiness probes to connected clients (`apps/web`).

Sources: [apps/daemon/src/api/server.ts:80-123](), [apps/daemon/src/main.ts:140-164]()

---

## 4. SQLite Persistence & Runtime Locking

State consistency and persistence across daemon lifecycles are maintained using SQLite (`better-sqlite3`). The runtime data directory defined by `OPENCREATOR_DATA_DIR` houses project databases, thread logs, artifact snapshots, and configuration files.

To prevent corruption or data races caused by multi-process concurrency, daemon initialization invokes `acquireRuntimeLock(dataDir)` [apps/daemon/src/runtime-lock.js](), throwing a `RuntimeDataInUseError` if another daemon instance holds an active lock on the target data directory [apps/daemon/src/main.ts:34-36]().

```mermaid
title "SQLite Persistence and Runtime Isolation Lifecycle"
graph TD
    subgraph Initialization["Daemon Startup (apps/daemon/src/main.ts)"]
        StartMain["main()"] --> CheckLock["acquireRuntimeLock(dataDir)"]
        CheckLock -->|Locked| ErrorOut["Throw RuntimeDataInUseError"]
        CheckLock -->|Acquired| InitDB["Initialize Better-SQLite3 Database"]
    end

    subgraph Repositories["Data Repositories"]
        InitDB --> ThreadMgr["Thread & Run Manager"]
        InitDB --> CreatorAgentRepo["createCreatorAgentRepository()"]
        InitDB --> ArtifactStore["Artifact & Version Snapshots"]
    end

    classDef flow fill:none,stroke:#000,stroke-width:2px;
    class StartMain,CheckLock,InitDB flow;
```

Sources: [apps/daemon/src/main.ts:34-89](), [apps/daemon/src/api/server.ts:1-35]()

---

# Page: Documentation & Localization

# Documentation & Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ar/README.md](docs/ar/README.md)
- [docs/de/README.md](docs/de/README.md)
- [docs/es/README.md](docs/es/README.md)
- [docs/fr/README.md](docs/fr/README.md)
- [docs/images/contributors/xiaheyuan.svg](docs/images/contributors/xiaheyuan.svg)
- [docs/images/examples/video-generation-seedance-en.png](docs/images/examples/video-generation-seedance-en.png)
- [docs/images/models/gemini.png](docs/images/models/gemini.png)
- [docs/images/models/jimeng.png](docs/images/models/jimeng.png)
- [docs/images/models/kling.png](docs/images/models/kling.png)
- [docs/images/models/seedance.png](docs/images/models/seedance.png)
- [docs/images/product/creation-templates-detail-en.png](docs/images/product/creation-templates-detail-en.png)
- [docs/images/product/creation-templates-gallery-en.png](docs/images/product/creation-templates-gallery-en.png)
- [docs/pt/README.md](docs/pt/README.md)

</details>



## Purpose and Scope

The `docs/` subsystem provides comprehensive technical documentation, multilingual user guides, architecture plans, operational specifications, performance reports, and visual media assets for OpenCreator. It serves as the primary repository for project knowledge, translation synchronization across 10+ languages, and product UI/brand assets used in both the web frontend (`apps/web`) and desktop shell (`apps/desktop`).

---

## 1. Multilingual Documentation Tree (`docs/`)

OpenCreator maintains its root documentation and localized translations within dedicated directory structures under `docs/`. Each localized variant (such as German, Spanish, Portuguese, French, and Arabic) mirrors the primary English README specification, adapting product features, project highlights, creator tools, and installation steps for international communities.

The table below outlines the core documentation modules and localized entry points:

| Language / Module | File Path | Scope & Content |
| :--- | :--- | :--- |
| **German (DE)** | `[docs/de/README.md](docs/de/README.md:1-86)` | German translation of the OpenCreator workspace overview, core highlights, and creator tools. |
| **Spanish (ES)** | `[docs/es/README.md](docs/es/README.md:1-85)` | Spanish localization covering agent workflows, local runtime specs, and tool matrices. |
| **Portuguese (PT)** | `[docs/pt/README.md](docs/pt/README.md:1-86)` | Portuguese README detailing multimodal creation and Codex integration. |
| **French (FR)** | `[docs/fr/README.md](docs/fr/README.md:1-84)` | French translation outlining dual-mode workspace and runtime management. |
| **Arabic (AR)** | `[docs/ar/README.md](docs/ar/README.md:1-91)` | Arabic localization of project features, creation tools, and quick start guides. |

Sources: `[docs/de/README.md](docs/de/README.md:1-86)`, `[docs/es/README.md](docs/es/README.md:1-85)`, `[docs/pt/README.md](docs/pt/README.md:1-86)`, `[docs/fr/README.md](docs/fr/README.md:1-84)`, `[docs/ar/README.md](docs/ar/README.md:1-91)`

---

## 2. Natural Language Space to Code Entity Space Mapping

The documentation infrastructure bridges natural language concepts, community contributor records, and AI model specifications to concrete file paths within the monorepo. 

```mermaid
graph TD
    LangDE["GermanReadme"] --> FileDE["docs/de/README.md"]
    LangES["SpanishReadme"] --> FileES["docs/es/README.md"]
    LangPT["PortugueseReadme"] --> FilePT["docs/pt/README.md"]
    LangFR["FrenchReadme"] --> FileFR["docs/fr/README.md"]
    LangAR["ArabicReadme"] --> FileAR["docs/ar/README.md"]
    AvatarContrib["ContributorXiaHeyuan"] --> FileContrib["docs/images/contributors/xiaheyuan.svg"]
    ModelKling["KlingModelAsset"] --> FileKling["docs/images/models/kling.png"]
    ModelGemini["GeminiModelAsset"] --> FileGemini["docs/images/models/gemini.png"]

    subgraph "NaturalLanguageSpace"
        LangDE
        LangES
        LangPT
        LangFR
        LangAR
        AvatarContrib
        ModelKling
        ModelGemini
    end

    subgraph "CodeEntitySpace"
        FileDE
        FileES
        FilePT
        FileFR
        FileAR
        FileContrib
        FileKling
        FileGemini
    end
```

Sources: `[docs/de/README.md](docs/de/README.md:1-19)`, `[docs/es/README.md](docs/es/README.md:1-19)`, `[docs/pt/README.md](docs/pt/README.md:1-19)`, `[docs/fr/README.md](docs/fr/README.md:1-19)`, `[docs/ar/README.md](docs/ar/README.md:1-19)`, `[docs/images/contributors/xiaheyuan.svg](docs/images/contributors/xiaheyuan.svg:1-20)`, `[docs/images/models/kling.png](docs/images/models/kling.png:1-4)`, `[docs/images/models/gemini.png](docs/images/models/gemini.png:1-4)`

---

## 3. Visual Assets & Media Repository (`docs/images/`)

The `docs/images/` directory stores vector logos, product screenshots, contributor profile vectors, and AI provider badges referenced across documentation files and web templates.

```mermaid
graph TD
    RootDocs["DocsDirectory"] --> SubLangs["MultilingualDirectories"]
    RootDocs --> SubImages["ImageAssetDirectory"]
    SubLangs --> DE["docs/de/README.md"]
    SubLangs --> ES["docs/es/README.md"]
    SubLangs --> PT["docs/pt/README.md"]
    SubLangs --> FR["docs/fr/README.md"]
    SubLangs --> AR["docs/ar/README.md"]
    SubImages --> Prod["docs/images/product/"]
    SubImages --> Models["docs/images/models/"]
    SubImages --> Contrib["docs/images/contributors/"]
    Models --> Kling["docs/images/models/kling.png"]
    Models --> Gemini["docs/images/models/gemini.png"]
    Models --> Jimeng["docs/images/models/jimeng.png"]
    Models --> Seedance["docs/images/models/seedance.png"]
    Contrib --> Xia["docs/images/contributors/xiaheyuan.svg"]

    subgraph "SystemNames"
        RootDocs
        SubLangs
        SubImages
    end

    subgraph "CodeEntities"
        DE
        ES
        PT
        FR
        AR
        Prod
        Models
        Contrib
        Kling
        Gemini
        Jimeng
        Seedance
        Xia
    end
```

### Key Image & Asset Modules
* **Contributor Vectors**: Stored as standalone SVG elements utilizing embedded Base64 JPEGs and circular clip paths, such as `[docs/images/contributors/xiaheyuan.svg](docs/images/contributors/xiaheyuan.svg:1-20)`.
* **AI Model Badges**: PNG assets representing supported generative backends including Kling (`[docs/images/models/kling.png](docs/images/models/kling.png:1-4)`), Gemini (`[docs/images/models/gemini.png](docs/images/models/gemini.png:1-4)`), Jimeng (`[docs/images/models/jimeng.png](docs/images/models/jimeng.png:1-3)`), and Seedance (`[docs/images/models/seedance.png](docs/images/models/seedance.png:1-3)`).
* **Product Galleries**: Detailed UI snapshots showcasing creation templates (`[docs/images/product/creation-templates-detail-en.png](docs/images/product/creation-templates-detail-en.png:1-4)` and `[docs/images/product/creation-templates-gallery-en.png](docs/images/product/creation-templates-gallery-en.png:1-4)`).

Sources: `[docs/images/contributors/xiaheyuan.svg](docs/images/contributors/xiaheyuan.svg:1-20)`, `[docs/images/models/kling.png](docs/images/models/kling.png:1-4)`, `[docs/images/models/gemini.png](docs/images/models/gemini.png:1-4)`, `[docs/images/models/jimeng.png](docs/images/models/jimeng.png:1-3)`, `[docs/images/models/seedance.png](docs/images/models/seedance.png:1-3)`, `[docs/images/product/creation-templates-detail-en.png](docs/images/product/creation-templates-detail-en.png:1-4)`, `[docs/images/product/creation-templates-gallery-en.png](docs/images/product/creation-templates-gallery-en.png:1-4)`

---

## 4. Plans, Specs & Operations Runbooks

In addition to user-facing localized guides, the documentation directory structure houses technical specifications, plans, and operational runbooks that define the behavior of the Fastify daemon (`apps/daemon`), React frontend (`apps/web`), Electron host (`apps/desktop`), and Go runtime (`runtime/krillinai`).

* **Plans & Specifications**: Outline feature roadmaps for the dual-mode workspace/agent state machine, SQLite schema persistence, and SSE event streaming.
* **Operations Runbooks**: Detail packaging scripts, dependency loading (`yt-dlp`, `ffmpeg`), and binary verification procedures for macOS and cross-platform targets.
* **Performance Reports**: Document benchmarks across media execution pipelines, video translation stages, and LLM context management.

Sources: `[docs/de/README.md](docs/de/README.md:32-64)`, `[docs/es/README.md](docs/es/README.md:32-64)`, `[docs/pt/README.md](docs/pt/README.md:32-64)`, `[docs/fr/README.md](docs/fr/README.md:32-64)`, `[docs/ar/README.md](docs/ar/README.md:32-64)`

---

# Page: Local Runtime Daemon (apps/daemon)

# Local Runtime Daemon (apps/daemon)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/api/routes.creator.ts](apps/daemon/src/api/routes.creator.ts)
- [apps/daemon/src/api/server.ts](apps/daemon/src/api/server.ts)
- [apps/daemon/src/main.ts](apps/daemon/src/main.ts)
- [apps/web/e2e/fixtures/runtime.ts](apps/web/e2e/fixtures/runtime.ts)
- [apps/web/e2e/web-desktop-parity.spec.ts](apps/web/e2e/web-desktop-parity.spec.ts)

</details>



## Purpose and Scope

The `apps/daemon` package provides the local-first Fastify backend engine for OpenCreator [apps/daemon/src/api/server.ts:1-149](). It manages the local SQLite persistence layer, supervises the Codex CLI and app-server adapters, coordinates the creator execution pipeline, and exposes a secure loopback HTTP API and Server-Sent Events (SSE) stream for the web frontend and desktop host.

This is a parent page providing a high-level architectural overview of the daemon's bootstrap sequence, server assembly, and major subsystems. Detailed technical documentation is maintained in the child pages:
- For API routing details, see [HTTP API & Route Modules](#2.1).
- For data repositories, threads, and run lifecycles, see [Persistence, Threads & Runs](#2.2).
- For Codex CLI wrappers, app-server clients, and credential management, see [Codex Integration & Provider Configuration](#2.3).

---

## Daemon Bootstrap and Server Assembly

The daemon initialization sequence begins in `apps/daemon/src/main.ts`, which sets up runtime locks, verifies the Codex CLI environment, resolves capabilities, and assembles the Fastify application instance.

```mermaid
graph TD
    subgraph "Bootstrap Flow"
        A["main()"] --> B["createRuntimeToken()"]
        B --> C["acquireRuntimeLock()"]
        C --> D["probeCodexVersionAsync()"]
        D --> E["collectStartupCapabilityMatrixAsync()"]
        E --> F["buildServer()"]
        F --> G["server.listen()"]
    end
```
*Sources: [apps/daemon/src/main.ts:64-164]()*

The Fastify server is assembled via `buildServer()` in `apps/daemon/src/api/server.ts`, which injects authentication middleware, registers CORS policies, mounts domain-specific route modules, and wires up background background schedulers and event hubs.

```mermaid
graph TD
    subgraph "Code Entity Space: Server Assembly"
        BS["buildServer()"] --> AF["FastifyInstance"]
        AF --> AUTH["Runtime Token Middleware"]
        AF --> R_CREATOR["registerCreatorRoutes()"]
        AF --> R_AGENT["registerAgentToolRoutes()"]
        AF --> R_MCP["registerCreatorMcpRoute()"]
        AF --> APP_MGR["AppServerRuntimeManager"]
    end
```
*Sources: [apps/daemon/src/api/server.ts:1-149](), [apps/daemon/src/main.ts:139-163]()*

---

## Subsystem Architecture Overview

The daemon is structured around several tightly integrated subsystems communicating through event emitters, SQLite repositories, and service managers:

1. **HTTP Routing & API Layer**: Exposes REST endpoints and real-time SSE streams. For details, see [HTTP API & Route Modules](#2.1).
2. **Persistence & Thread Management**: Manages SQLite stores, conversation threads, background task runs, and garbage collection. For details, see [Persistence, Threads & Runs](#2.2).
3. **Codex & Provider Integrations**: Interfaces with Codex CLI/app-server instances, capability matrices, and API key credential stores. For details, see [Codex Integration & Provider Configuration](#2.3).

---

## Child Pages Reference

- **2.1 HTTP API & Route Modules**: Covers `buildServer`, authentication middleware, SSE broadcasting, and individual route domains (`creator`, `codex`, `settings`, `runs`, `schedules`, `skills`, `mcp`, `diagnostics`).
- **2.2 Persistence, Threads & Runs**: Covers SQLite storage repositories, thread managers, run lifecycles, schedulers, notifications, and memory cleanup.
- **2.3 Codex Integration & Provider Configuration**: Covers Codex CLI/app-server adapters, capability matrices, provider configurations, credential storage, and model catalogs.

*Sources: [apps/daemon/src/api/server.ts:1-149](), [apps/daemon/src/main.ts:1-217]()*

---

# Page: HTTP API & Route Modules

# HTTP API & Route Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/api/routes.creator.ts](apps/daemon/src/api/routes.creator.ts)
- [apps/daemon/src/api/server.ts](apps/daemon/src/api/server.ts)
- [apps/daemon/src/creator/presets/catalog.ts](apps/daemon/src/creator/presets/catalog.ts)
- [apps/daemon/src/creator/presets/presentation.ts](apps/daemon/src/creator/presets/presentation.ts)
- [apps/daemon/src/main.ts](apps/daemon/src/main.ts)
- [apps/daemon/test/integration/creator-api.test.ts](apps/daemon/test/integration/creator-api.test.ts)
- [apps/daemon/test/unit/creator-preset-registry.test.ts](apps/daemon/test/unit/creator-preset-registry.test.ts)
- [apps/web/e2e/creator-presets.spec.ts](apps/web/e2e/creator-presets.spec.ts)
- [apps/web/e2e/fixtures/runtime.ts](apps/web/e2e/fixtures/runtime.ts)
- [apps/web/e2e/web-desktop-parity.spec.ts](apps/web/e2e/web-desktop-parity.spec.ts)
- [apps/web/src/app/App.test.tsx](apps/web/src/app/App.test.tsx)
- [packages/protocol/src/creator.ts](packages/protocol/src/creator.ts)

</details>



## Purpose & Scope
The HTTP API and Route Modules subsystem, rooted in `apps/daemon/src/api/server.ts` [apps/daemon/src/api/server.ts:]() and initialized by `apps/daemon/src/main.ts` [apps/daemon/src/main.ts:139-163](), forms the backend communication layer of the OpenCreator daemon. Built on Fastify, it provides RESTful endpoints, streaming Server-Sent Events (SSE), and domain-specific route modules (`creator`, `codex`, `settings`, `runs`, `schedules`, `skills`, `mcp`, `diagnostics`) that manage local AI workloads, creator pipelines, and state coordination.

Sources: `apps/daemon/src/api/server.ts`, `apps/daemon/src/main.ts`

---

## Server Assembly & `buildServer`
The Fastify application instance is instantiated and configured asynchronously via the `buildServer` factory function. This function initializes core databases, registers cross-origin resource sharing (`cors`), wires up file attachments, tool approval managers, and injects runtime capabilities before mounting domain route groups.

```mermaid
graph TD
    A["main.ts"] -->|"calls buildServer()"| B["server.ts:buildServer"]
    B --> C["Fastify.instance"]
    C --> D["@fastify/cors"]
    C --> E["createAttachmentService()"]
    C --> F["createApprovalManager()"]
    C --> G["registerCreatorRoutes()"]
    C --> H["registerCodexRoutes()"]
    C --> I["registerSettingsRoutes()"]
    C --> J["registerAgentToolRoutes()"]
```
*Diagram 1: Daemon Bootstrap and Server Assembly Flow*

Sources: `apps/daemon/src/api/server.ts`, `apps/daemon/src/main.ts`

---

## Authentication & Security Middleware
OpenCreator operates under a local-first security model. Communication between the React frontend (`apps/web`), the Electron host (`apps/desktop`), and the Fastify daemon is bound to the loopback interface (`127.0.0.1`) and secured using a short-lived bearer token.

- **Token Generation:** The daemon creates a cryptographic runtime token on startup via `createRuntimeToken()` (`apps/daemon/src/security/token.ts`, referenced in `apps/daemon/src/main.ts:65` [apps/daemon/src/main.ts:64-66]()).
- **Authorization Header:** Incoming requests are inspected for a valid `Authorization: Bearer <token>` header, rejecting unauthenticated clients to prevent unauthorized local process access.

Sources: `apps/daemon/src/main.ts`

---

## Server-Sent Events (SSE) & Event Hub
Real-time updates—such as creator job state transitions, stage progress, agent turn progress, and terminal logs—are pushed to connected clients using Server-Sent Events (SSE).

- **Event Formatting:** Events are formatted via `formatSseEvent()` (`apps/daemon/src/api/sse.ts`, utilized in `apps/daemon/src/api/routes.creator.ts:34` [apps/daemon/src/api/routes.creator.ts:30-35]()).
- **Event Hubs:** The `CreatorEventHub` broadcasts domain-specific signals (`snapshot_changed`, `stage_progress`, `agent_turn_changed`, etc.) as defined in `packages/protocol/src/creator.ts` [packages/protocol/src/creator.ts:45-52]() to active SSE client streams.

Sources: `apps/daemon/src/api/routes.creator.ts`, `packages/protocol/src/creator.ts`

---

## Route Modules Overview
The HTTP API exposes several distinct functional route families under modular plugins.

| Route Module Prefix | Primary File Pointers | Core Responsibilities |
| :--- | :--- | :--- |
| `/creator` | `apps/daemon/src/api/routes.creator.ts` [apps/daemon/src/api/routes.creator.ts:81-103]() | Creator job lifecycle, stage dispatch, imports, visual assets, and preset catalogs. |
| `/codex` | `apps/daemon/src/api/server.ts` | Codex CLI/app-server bindings, status probes, model catalogs, and capability matrices. |
| `/settings` | `apps/daemon/src/api/server.ts` | UI preferences, language, color mode, and provider credential configurations. |
| `/runs` & `/schedules` | `apps/daemon/src/agent-tools/internal-routes.ts` [apps/daemon/src/agent-tools/internal-routes.ts:22-26]() | Agent tool execution, background scheduling, and process injection. |
| `/skills` & `/mcp` | `apps/daemon/src/agent-tools/mcp-routes.ts` [apps/daemon/src/agent-tools/mcp-routes.ts:114-116]() | Model Context Protocol server endpoints and skill discovery/execution. |
| `/diagnostics` | `apps/daemon/src/api/server.ts` | Runtime health checks (`/healthz`) and system telemetry probing. |

Sources: `apps/daemon/src/api/routes.creator.ts`, `apps/daemon/src/agent-tools/internal-routes.ts`, `apps/daemon/src/agent-tools/mcp-routes.ts`, `apps/daemon/src/api/server.ts`

---

## Architectural Mapping: Natural Language to Code Entities

To trace user intentions from the natural language interface down to code execution boundaries, the following mappings link UI and workflow actions to their respective HTTP route handlers and execution functions.

```mermaid
graph TD
    UserAction["User Action: Import Subtitle"] --> Route["Fastify Route: POST /creator/jobs/:id/actions"]
    Route --> Handler["Module: registerCreatorRoutes() in routes.creator.ts"]
    Handler --> Workflow["Workflow Action: import-subtitle"]
    Workflow --> Persistence["SQLite Artifact Storage Repository"]
```
*Diagram 2: Natural Language Action to Code Entity Mapping for Subtitle Import*

Sources: `apps/daemon/src/api/routes.creator.ts`, `apps/daemon/test/integration/creator-api.test.ts`

```mermaid
graph TD
    ClientRequest["Client Request: List Preset Catalogs"] --> FastifyEndpoint["Fastify Route: GET /creator/presets"]
    FastifyEndpoint --> PresetRegistry["Function: loadCreatorPresetCatalog() in catalog.ts"]
    PresetRegistry --> Compiler["Compiler Helpers: compileCreatorPresets()"]
```
*Diagram 3: Preset Catalog Request Mapping to Registry Entities*

Sources: `apps/daemon/src/api/routes.creator.ts`, `apps/daemon/src/creator/presets/catalog.ts`

---

# Page: Persistence, Threads & Runs

# Persistence, Threads & Runs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/storage/repositories.ts](apps/daemon/src/storage/repositories.ts)
- [apps/daemon/src/threads/manager.ts](apps/daemon/src/threads/manager.ts)
- [apps/daemon/src/threads/types.ts](apps/daemon/src/threads/types.ts)
- [apps/daemon/test/unit/storage.test.ts](apps/daemon/test/unit/storage.test.ts)

</details>



This section covers the persistence layer, thread management, and run lifecycle subsystems within `apps/daemon`. It details how SQLite repositories manage storage, how the thread manager enforces project ownership and execution invariants, and how runtime types structure projects, threads, and agent execution runs.

---

## 1. SQLite Storage Repositories & Schema Design

The OpenCreator runtime database is initialized via `openRuntimeDatabase` and managed through specialized TypeScript repositories (`RunRepository`, `ThreadRepository`, and `ProjectRepository`) located in `apps/daemon/src/storage/repositories.ts` and tested in `apps/daemon/test/unit/storage.test.ts`. 

The storage architecture relies on `better-sqlite3` to ensure synchronous, reliable persistence of runs, run events, threads, and projects. Timestamp fields are automatically normalized to UTC ISO strings by helper functions [apps/daemon/src/storage/repositories.ts:10]().

### Storage Repositories Architecture

```mermaid
graph TD
    subgraph "Code Entity Space: Storage"
        DB["openRuntimeDatabase"] --> RR["createRunRepository"]
        DB --> TR["createThreadRepository"]
        DB --> PR["createProjectRepository"]
        RR --> RunTable["runs & run_events Tables"]
        TR --> ThreadTable["threads Table"]
        PR --> ProjTable["projects & project_migrations Tables"]
    end
    style DB fill:none,stroke:#000,stroke-width:1px
    style RR fill:none,stroke:#000,stroke-width:1px
    style TR fill:none,stroke:#000,stroke-width:1px
    style PR fill:none,stroke:#000,stroke-width:1px
    style RunTable fill:none,stroke:#000,stroke-width:1px
    style ThreadTable fill:none,stroke:#000,stroke-width:1px
    style ProjTable fill:none,stroke:#000,stroke-width:1px
```

* **Run Repository (`RunRepository`)**: Handles run insertions, updates, event streaming, and queue tracking. Key methods include `insertRun`, `getRun`, `listRuns`, `listRunsByThread`, `insertRunEvent`, and `listRunEvents` [apps/daemon/src/storage/repositories.ts:86-100]().
* **Thread Repository (`ThreadRepository`)**: Persists thread metadata, bindings to Codex threads, and purpose classifications (`conversation`, `schedule_task`, etc.) [apps/daemon/src/storage/repositories.ts:212-231]().
* **Project Repository (`ProjectRepository`)**: Manages project directories, statuses (`active`, `archived`), and configuration migrations [apps/daemon/src/storage/repositories.ts:148-167]().

Sources: [apps/daemon/src/storage/repositories.ts:1-231](), [apps/daemon/test/unit/storage.test.ts:1-200]()

---

## 2. Thread Manager & Runtime Types

Threads represent interactive conversation scopes or scheduled background tasks mapped to Codex thread instances. The `ThreadManager` interface is implemented by `createThreadManager` in `apps/daemon/src/threads/manager.ts`, leveraging underlying database repositories and project managers.

### Thread Management Flow

```mermaid
graph TD
    subgraph "Code Entity Space: Thread Management"
        CM["createThreadManager"] --> CCT["createConversationThread"]
        CM --> CST["createScheduleThread"]
        CM --> ART["assertRunnableThread"]
        CCT --> PM["projects.getProject"]
        CCT --> CRT["createRuntimeThread"]
        ART --> TR["threads.getThread"]
    end
    style CM fill:none,stroke:#000,stroke-width:1px
    style CCT fill:none,stroke:#000,stroke-width:1px
    style CST fill:none,stroke:#000,stroke-width:1px
    style ART fill:none,stroke:#000,stroke-width:1px
    style PM fill:none,stroke:#000,stroke-width:1px
    style CRT fill:none,stroke:#000,stroke-width:1px
    style TR fill:none,stroke:#000,stroke-width:1px
```

### Core Data Types and Error Handling

* **`RuntimeThread`**: The canonical representation of a thread within the daemon containing configuration fields like `id`, `cwd`, `canonicalCwd`, `workspaceMode`, `profile`, `sandbox`, `purpose`, and `status` [apps/daemon/src/threads/types.ts:10-30]().
* **Input Types**: Specialized creation inputs include `CreateConversationThreadInput`, `CreateScheduleThreadInput`, and `CreateRuntimeThreadInput` [apps/daemon/src/threads/types.ts:32-60]().
* **`ThreadManagerError`**: Thrown when validation fails, containing error codes such as `THREAD_NOT_FOUND`, `PROJECT_NOT_FOUND`, `PROJECT_ARCHIVED`, `PROJECT_DIRECTORY_UNAVAILABLE`, and `THREAD_ALREADY_ASSIGNED` [apps/daemon/src/threads/types.ts:77-92]().

The `assertRunnableThread` function validates that a requested thread exists, is not orphaned from an archived or missing project, and has an accessible directory state before allowing agent execution [apps/daemon/src/threads/manager.ts:91-115]().

Sources: [apps/daemon/src/threads/manager.ts:1-184](), [apps/daemon/src/threads/types.ts:1-129]()

---

## 3. Run Lifecycle & Execution Storage

Runs capture individual agent execution instances tied to a thread or triggered independently. Runs are persisted via `InsertRunInput` data structures containing parameters such as sandbox mode, Codex versions, binaries, and prompts [apps/daemon/src/storage/repositories.ts:15-42]().

### Run Attributes and Event Sequences
* **Run Statuses**: Each run tracks both `publicStatus` and `internalStatus` to separate user-facing states (e.g., `queued`, `started`, `succeeded`) from internal engine states [apps/daemon/src/storage/repositories.ts:22-23]().
* **Run Events**: Event logs are recorded in the `run_events` table with unique sequence identifiers (`seq`) per run to preserve execution order and ensure deterministic replay or debugging [apps/daemon/test/unit/storage.test.ts:57-95]().
* **Timestamps**: Stored events are normalized to ensure consistent UTC ISO strings (`ts`) upon retrieval via `listRunEvents` [apps/daemon/test/unit/storage.test.ts:97-135]().

Sources: [apps/daemon/src/storage/repositories.ts:1-100](), [apps/daemon/test/unit/storage.test.ts:21-135]()

---

## 4. Summary of Persistence Invariants

The storage and runtime subsystems enforce strict database constraints:
1. **Active Canonical Cwd Uniqueness**: Enforced via SQLite indexes (`idx_projects_active_canonical_cwd`) to prevent duplicate active projects in the same working directory [apps/daemon/test/unit/storage.test.ts:154-172]().
2. **Codex Thread ID Uniqueness**: Ensured by partial indexes (`idx_threads_unique_codex_thread_id`) where `codex_thread_id IS NOT NULL` [apps/daemon/test/unit/storage.test.ts:154-172]().
3. **Event Sequencing**: Enforced unique sequence numbers per run ID via the `run_events` relation [apps/daemon/test/unit/storage.test.ts:57-95]().

Sources: [apps/daemon/src/storage/repositories.ts:1-231](), [apps/daemon/test/unit/storage.test.ts:137-199]()

---

# Page: Codex Integration & Provider Configuration

# Codex Integration & Provider Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/skills/oc-pr/SKILL.md](.codex/skills/oc-pr/SKILL.md)
- [.codex/skills/oc-pr/agents/openai.yaml](.codex/skills/oc-pr/agents/openai.yaml)
- [.codex/skills/oc-pr/references/review-checklist.md](.codex/skills/oc-pr/references/review-checklist.md)
- [.codex/skills/oc-verify/SKILL.md](.codex/skills/oc-verify/SKILL.md)
- [.codex/skills/oc-verify/agents/openai.yaml](.codex/skills/oc-verify/agents/openai.yaml)
- [.codex/skills/oc-verify/references/verification-matrix.md](.codex/skills/oc-verify/references/verification-matrix.md)
- [apps/daemon/src/codex/provider-config.ts](apps/daemon/src/codex/provider-config.ts)
- [apps/daemon/src/codex/provider-credential-store.ts](apps/daemon/src/codex/provider-credential-store.ts)
- [apps/daemon/src/config/credentials-file.ts](apps/daemon/src/config/credentials-file.ts)
- [apps/daemon/test/unit/codex-provider-config.test.ts](apps/daemon/test/unit/codex-provider-config.test.ts)
- [apps/daemon/test/unit/codex-provider-credential-store.test.ts](apps/daemon/test/unit/codex-provider-credential-store.test.ts)

</details>



## Purpose and Scope

This page documents the Codex integration layer and provider configuration subsystems within the OpenCreator Fastify daemon (`apps/daemon/src/codex/`). It covers the interaction protocols with Codex CLI/app-server instances, the implementation of `CodexProviderConfigService`, credential store abstractions (`CodexProviderCredentialStore`), secure file-backed and shared credential management, and configuration validation workflows.

Sources: `apps/daemon/src/codex/provider-config.ts:1-141`, `apps/daemon/src/codex/provider-credential-store.ts:1-37`

---

## 1. Codex App-Server & CLI Integration Architecture

The Fastify daemon communicates with the local Codex runtime through an app-server JSON-RPC / request client interface. The abstraction allows restarting and re-establishing sessions when user configurations or model providers change.

Key interactions involve reading user configuration layers (`config/read`), reading account authorization status (`account/read`), performing batch edits (`config/batchWrite`), and authenticating via API keys (`account/login/start`).

```mermaid
graph TD
    subgraph "Natural Language Space: Daemon Request Routing"
        A["User Updates Provider Config"] --> B["Validate Update Parameters"]
        B --> C["Dispatch Batch Config Edits"]
        C --> D["Restart Codex App-Server Client"]
        D --> E["Authenticate via API Key"]
    end

    subgraph "Code Entity Space: Codex Subsystem"
        B --> F["CodexProviderConfigValidationError apps/daemon/src/codex/provider-config.ts:27-32"]
        C --> G["createCodexProviderConfigService apps/daemon/src/codex/provider-config.ts:34-141"]
        D --> H["RestartableCodexAppServerRequestClient apps/daemon/src/codex/provider-config.ts:35"]
        E --> I["LoginAccountParams apps/daemon/src/codex/provider-config.ts:118-121"]
    end
```

Sources: `apps/daemon/src/codex/provider-config.ts:1-141`, `apps/daemon/test/unit/codex-provider-config.test.ts:1-115`

---

## 2. Provider Configuration Service (`CodexProviderConfigService`)

The `CodexProviderConfigService` manages reading, normalizing, and writing model provider preferences and base URLs. It uses an update queue to serialize configuration operations and prevent race conditions.

### Key Functions and Classes

- `createCodexProviderConfigService`: Factory function that initializes the service using an underlying `RestartableCodexAppServerRequestClient` and readiness hooks [apps/daemon/src/codex/provider-config.ts:34-47].
- `CodexProviderConfigValidationError`: Custom error thrown when required configuration fields (such as missing API keys for custom base URLs) are absent [apps/daemon/src/codex/provider-config.ts:27-32,81-90].
- `update()`: Serializes updates through `updateQueue`, processes batch edits using `config/batchWrite`, restarts the client, and triggers account login when an API key is provided [apps/daemon/src/codex/provider-config.ts:56-138].

```mermaid
graph TD
    subgraph "Natural Language Space: Provider Configuration Flow"
        AA["Read Configuration Request"] --> AB["Normalize Update Parameters"]
        AB --> AC["Check Stored API Key & Authentication"]
        AC --> AD["Execute config/batchWrite"]
        AD --> AE["Trigger client.restart()"]
        AE --> AF["Execute account/login/start"]
    end

    subgraph "Code Entity Space: Implementation Functions"
        AB --> AG["normalizeUpdateRequest apps/daemon/src/codex/provider-config.ts:65"]
        AC --> AH["readStoredApiKey apps/daemon/src/codex/provider-config.ts:158-171"]
        AD --> AI["RestartableCodexAppServerRequestClient apps/daemon/src/codex/provider-config.ts:35"]
        AF --> AJ["LoginAccountParams apps/daemon/src/codex/provider-config.ts:118-121"]
    end
```

Sources: `apps/daemon/src/codex/provider-config.ts:34-141`, `apps/daemon/test/unit/codex-provider-config.test.ts:9-115`

---

## 3. Credential Store & Key Management

API keys and provider secrets are handled via the `CodexProviderCredentialStore` abstraction. Multiple backends are supported to accommodate direct credential entries, isolated local JSON files, and shared OpenCreator credential files.

### Credential Store Implementations

- `createCodexProviderCredentialStore`: Wraps an entry object providing `getPassword` and `setPassword` bindings [apps/daemon/src/codex/provider-credential-store.ts:25-37].
- `createFileCodexProviderCredentialStore`: Persists provider keys into a private JSON configuration file with version checking (`version: 1`) and base URL normalization [apps/daemon/src/codex/provider-credential-store.ts:39-68].
- `createOpenCreatorCodexProviderCredentialStore`: Integrates with the shared OpenCreator credentials document (`credentials.json`), managing the `codexProvider` subfield [apps/daemon/src/codex/provider-credential-store.ts:70-93].
- `readCodexProviderApiKey`: Implements fallback resolution and legacy migration rules when transitioning between key storage formats [apps/daemon/src/codex/provider-credential-store.ts:95-128].

Sources: `apps/daemon/src/codex/provider-credential-store.ts:1-137`, `apps/daemon/test/unit/codex-provider-credential-store.test.ts:1-120`

---

## 4. Shared Credentials Structure

The shared credential document (`OpenCreatorCredentialsDocument`) defines the structure for persistent storage of service tokens and Codex keys across the application lifecycle.

```typescript
export type OpenCreatorCredentialsDocument = {
  version: 1;
  creatorServices?: Record<string, string>;
  codexProvider?: {
    apiKey: string;
    baseUrl?: string;
  };
};
```

Updates to this structure are serialized via `updateOpenCreatorCredentials` to avoid concurrent write corruption on disk [apps/daemon/src/config/credentials-file.ts:38-52].

Sources: `apps/daemon/src/config/credentials-file.ts:1-62`, `apps/daemon/src/codex/provider-credential-store.ts:70-93`

---

# Page: Creator Engine

# Creator Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/creator/stage-runner.ts](apps/daemon/src/creator/stage-runner.ts)
- [apps/daemon/src/creator/templates/registry.ts](apps/daemon/src/creator/templates/registry.ts)
- [apps/daemon/test/unit/creator-template-registry.test.ts](apps/daemon/test/unit/creator-template-registry.test.ts)
- [apps/daemon/test/unit/creator-video-translation-workflow.test.ts](apps/daemon/test/unit/creator-video-translation-workflow.test.ts)
- [apps/web/src/features/conversation/CreatorDashboard.test.tsx](apps/web/src/features/conversation/CreatorDashboard.test.tsx)
- [apps/web/src/features/dashboard/CreatorCollaborationPanel.test.tsx](apps/web/src/features/dashboard/CreatorCollaborationPanel.test.tsx)
- [apps/web/src/features/dashboard/DashboardPage.test.tsx](apps/web/src/features/dashboard/DashboardPage.test.tsx)
- [apps/web/src/features/dashboard/DashboardPage.tsx](apps/web/src/features/dashboard/DashboardPage.tsx)
- [apps/web/src/features/dashboard/creator-panel-adapters.ts](apps/web/src/features/dashboard/creator-panel-adapters.ts)
- [apps/web/src/features/dashboard/creator-workspace.ts](apps/web/src/features/dashboard/creator-workspace.ts)

</details>



The Creator Engine is the core subsystem responsible for orchestrating AI-driven media generation, text writing, video translation, and animation pipelines within OpenCreator. It implements a robust state machine model where user intents and workspace settings translate into versioned `CreatorJob` entities composed of discrete `CreatorStageRun` steps and managed `CreatorArtifact` assets.

For deep technical specifications, refer to the child pages:
- [Templates, Stages & Versioned Artifacts](#3.1)
- [Media Executors](#3.2)
- [Text & Image Generation Executors](#3.3)
- [Stickman Animation Pipeline](#3.4)
- [Presets & Creation Templates](#3.5)

Sources: [apps/daemon/src/creator/templates/registry.ts:46-65](), [apps/daemon/src/creator/stage-runner.ts:26-36]()

---

## Architecture Overview & Subsystem Mapping

The Creator Engine bridges high-level user workspaces in the React application shell with underlying task runners, command dispatchers, and modular executors inside the Fastify daemon.

Diagram: Creator Engine Subsystem Topology
```mermaid
graph TD
    subgraph "Natural Language & UI Space"
        U["CreatorDashboard.tsx"] --> W["DashboardPage.tsx"]
        W --> S["creator-workspace.ts"]
    end
    subgraph "Code Entity Space"
        S --> R["registry.ts:createDefaultCreatorTemplateRegistry"]
        R --> SR["stage-runner.ts:createCreatorStageRunner"]
        SR --> EX["executor.ts:CreatorExecutor"]
        SR --> REPO["repository.ts:CreatorRepository"]
    end
    U -.->|"user actions / prompts"| EX
```
Sources: [apps/web/src/features/conversation/CreatorDashboard.test.tsx:10-25](), [apps/web/src/features/dashboard/DashboardPage.tsx:70-92](), [apps/web/src/features/dashboard/creator-workspace.ts:23-50](), [apps/daemon/src/creator/templates/registry.ts:46-65](), [apps/daemon/src/creator/stage-runner.ts:26-36]()

---

## 3.1 Templates, Stages & Versioned Artifacts

The template registry manages template definitions like video translation, cover generation, and text workflows (`[apps/daemon/src/creator/templates/registry.ts:46-65]()`). Templates declare input schemas using Zod, sequence stages, and specify completion policies. The stage runner (`[apps/daemon/src/creator/stage-runner.ts:26-36]`) coordinates concurrency-safe execution lanes (`laneTails`), tracks artifact lineality, and evaluates input dependencies before invoking concrete executors.

For full details on registry compilation, command dispatching, artifact staleness propagation, and result snapshots, see [Templates, Stages & Versioned Artifacts](#3.1).

Sources: [apps/daemon/src/creator/templates/registry.ts:46-65](), [apps/daemon/src/creator/stage-runner.ts:26-36](), [apps/daemon/test/unit/creator-template-registry.test.ts:86-113]()

---

## 3.2 Media Executors

Media executors handle complex, compute-intensive operations such as video translation, URL downloading/probing via `yt-dlp`, smart dubbing, highlighting/auto-clip extraction, and thumbnail/cover synthesis (`[apps/daemon/test/unit/creator-template-registry.test.ts:189-208]()`). They operate via standard `CreatorExecutor` contracts located under `apps/daemon/src/creator/`.

For complete implementation notes on media processing pipelines and failure recovery, see [Media Executors](#3.2).

Diagram: Media Pipeline Execution Flow
```mermaid
graph LR
    subgraph "Code Entity Space"
        CD["video-translation-actions.ts"] --> SR["stage-runner.ts:run"]
        SR --> EX["executor.ts:CreatorExecutor"]
        EX --> ARF["CreatorArtifact"]
    end
    CD -.->|"dispatch stage"| SR
```
Sources: [apps/daemon/test/unit/creator-template-registry.test.ts:189-208](), [apps/daemon/test/unit/creator-video-translation-workflow.test.ts:28-38](), [apps/daemon/src/creator/stage-runner.ts:45-60]()

---

## 3.3 Text & Image Generation Executors

Text and image generation templates power structured content pipelines including WeChat/public account articles, Xiaohongshu social media posts (`[apps/daemon/test/unit/creator-template-registry.test.ts:140-162]()`), short-video scripts (`[apps/daemon/test/unit/creator-template-registry.test.ts:164-188]()`), and multi-candidate image generation providers (`[apps/daemon/test/unit/creator-template-registry.test.ts:86-113]()`). These workflows validate inputs, manage multi-turn generation states, and output structured markdown or generated image assets.

For specifications on prompt compilation, model routing, and document upload handlers, see [Text & Image Generation Executors](#3.3).

Sources: [apps/daemon/test/unit/creator-template-registry.test.ts:86-188](), [apps/web/src/features/dashboard/DashboardPage.test.tsx:180-200]()

---

## 3.4 Stickman Animation Pipeline

The stickman animation pipeline (`stickman-video`) integrates timeline management, asset configuration, and Remotion-based rendering packages (`packages/stickman-remotion`). It supports character style attributes (e.g. pencil sketch vs. vector lines), shot sequencing, and automated package validation stages (`[apps/daemon/test/unit/creator-template-registry.test.ts:27-43]()`).

For deeper details on bundled runtimes, visual asset catalogs, and timeline delivery, see [Stickman Animation Pipeline](#3.4).

Sources: [apps/daemon/test/unit/creator-template-registry.test.ts:27-43](), [apps/web/src/features/dashboard/DashboardPage.test.tsx:139-178]()

---

## 3.5 Presets & Creation Templates

The preset ecosystem provides ready-to-use project templates, metadata tags, UI cards, and prompt highlights. Presets are stored within the template directory (`assets/creator-preset-video-sources/`) and provide default values for user workspaces in the web frontend (`[apps/web/src/features/conversation/CreatorDashboard.test.tsx:10-102]()`).

For catalog schemas, compiler routines, and preset authoring guides, see [Presets & Creation Templates](#3.5).

Sources: [apps/web/src/features/conversation/CreatorDashboard.test.tsx:10-102](), [apps/daemon/src/creator/templates/registry.ts:46-65]()

---

# Page: Templates, Stages & Versioned Artifacts

# Templates, Stages & Versioned Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/creator/stage-runner.ts](apps/daemon/src/creator/stage-runner.ts)
- [apps/daemon/src/creator/templates/registry.ts](apps/daemon/src/creator/templates/registry.ts)
- [apps/daemon/src/creator/templates/video-translation-actions.ts](apps/daemon/src/creator/templates/video-translation-actions.ts)
- [apps/daemon/src/creator/templates/video-translation.ts](apps/daemon/src/creator/templates/video-translation.ts)
- [apps/daemon/src/creator/validators/srt.ts](apps/daemon/src/creator/validators/srt.ts)
- [apps/daemon/test/integration/creator-artifact-versions.test.ts](apps/daemon/test/integration/creator-artifact-versions.test.ts)
- [apps/daemon/test/unit/creator-command-dispatcher.test.ts](apps/daemon/test/unit/creator-command-dispatcher.test.ts)
- [apps/web/src/features/dashboard/CoverGeneratorWorkspace.test.tsx](apps/web/src/features/dashboard/CoverGeneratorWorkspace.test.tsx)
- [apps/web/src/features/dashboard/CreatorArtifactDetails.tsx](apps/web/src/features/dashboard/CreatorArtifactDetails.tsx)
- [apps/web/src/features/dashboard/CreatorCollaborationPanel.test.tsx](apps/web/src/features/dashboard/CreatorCollaborationPanel.test.tsx)
- [apps/web/src/features/dashboard/CreatorResultVersionMenu.tsx](apps/web/src/features/dashboard/CreatorResultVersionMenu.tsx)
- [apps/web/src/features/dashboard/DashboardPage.tsx](apps/web/src/features/dashboard/DashboardPage.tsx)
- [apps/web/src/features/dashboard/creator-panel-adapters.ts](apps/web/src/features/dashboard/creator-panel-adapters.ts)
- [apps/web/src/features/dashboard/creator-workspace.ts](apps/web/src/features/dashboard/creator-workspace.ts)

</details>



## Purpose & Scope
This page details the creator engine subsystem responsible for declarative template management, stateful stage execution, transactional command dispatching, artifact lineage tracking, and immutable multi-version result snapshots in the OpenCreator backend daemon (`apps/daemon/src/creator/`).

---

## 1. Template Registry & Validation
The template registry acts as the central catalog for all creator workflows (e.g., video translation, cover generation, image generation, stickman animations). Templates are defined as versioned schemas containing input parameters, execution stages, and allowed actions.

The registry is initialized via `createDefaultCreatorTemplateRegistry()` which aggregates built-in template definitions [apps/daemon/src/creator/templates/registry.ts:46-65](). Each definition undergoes strict validation through `validateTemplate()` to prevent circular stage dependencies and verify artifact selector bindings [apps/daemon/src/creator/templates/registry.ts:136-162]().

```mermaid
graph TD
  subgraph NaturalLanguageSpace["Creator Template Loading & Validation"]
    A["User selects a template"] --> B["Default Template Registry"]
  end

  subgraph CodeEntitySpace["Code Entity Mapping"]
    B --> C["createDefaultCreatorTemplateRegistry() apps/daemon/src/creator/templates/registry.ts:46-65"]
    C --> D["createCreatorTemplateRegistry() apps/daemon/src/creator/templates/registry.ts:67-109"]
    D --> E["validateTemplate() apps/daemon/src/creator/templates/registry.ts:136-162"]
    E --> F["propagateArtifacts() apps/daemon/src/creator/templates/registry.ts:111-134"]
  end

  style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px
  style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: Template registry initialization and validation flow.*

Sources: [apps/daemon/src/creator/templates/registry.ts:46-162]()

---

## 2. Stage Runner & Execution Subsystem
The stage runner (`createCreatorStageRunner`) controls the execution lifecycle of individual stages within a creator job [apps/daemon/src/creator/stage-runner.ts:26-36](). It implements concurrency isolation per job and stage scope via `laneTails` to prevent conflicting parallel writes [apps/daemon/src/creator/stage-runner.ts:39-80]().

```mermaid
graph TD
  subgraph NaturalLanguageSpace["Stage Scheduling & Execution"]
    I["Run Job Stage Request"] --> J["Queue Stage Run"]
  end

  subgraph CodeEntitySpace["Code Entity Mapping"]
    J --> K["createCreatorStageRunner() apps/daemon/src/creator/stage-runner.ts:26-36"]
    K --> L["run() apps/daemon/src/creator/stage-runner.ts:45-60"]
    L --> M["runStageRun() apps/daemon/src/creator/stage-runner.ts:62-80"]
    M --> N["execute() apps/daemon/src/creator/stage-runner.ts:82-148"]
  end

  style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px
  style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Stage runner execution pipeline.*

During execution, `execute()` resolves input artifacts from previous stages or state snapshots, allocates an isolated working directory (`workdir`), and invokes the mapped `CreatorExecutor` [apps/daemon/src/creator/stage-runner.ts:104-148]().

Sources: [apps/daemon/src/creator/stage-runner.ts:26-148]()

---

## 3. Command Dispatcher & Action Handling
Commands modifying job state or invoking actions are processed through the `CreatorCommandDispatcher`. Actions such as `update-settings`, `edit-subtitle`, `run-stage`, and `select-result-version` are validated against the template's declared action schemas and allowed stages [apps/daemon/src/creator/templates/registry.ts:77-82]().

Idempotency keys and expected revision counters protect against race conditions and duplicate dispatches during agent turns or web UI interactions [apps/daemon/test/integration/creator-artifact-versions.test.ts:35-46]().

Sources: [apps/daemon/src/creator/templates/registry.ts:77-109](), [apps/daemon/test/integration/creator-artifact-versions.test.ts:35-58]()

---

## 4. Artifact Staleness & Lineage Propagation
When downstream inputs are modified (e.g., editing a subtitle file via `edit-subtitle`), dependent artifacts must be marked as stale. The registry calculates invalidated artifact kinds by traversing the stage graph using `propagateArtifacts()` [apps/daemon/src/creator/templates/registry.ts:111-134]().

| Action Type | Target Artifact Kind | Propagation Behavior | Source Code Reference |
| :--- | :--- | :--- | :--- |
| `edit-subtitle` | `target_subtitle` | Propagates through stage graph to downstream renders | [apps/daemon/src/creator/templates/video-translation.ts:133-140]() |
| `edit-subtitle` | `vertical_subtitle` | Propagates through stage graph to vertical renders | [apps/daemon/src/creator/templates/video-translation.ts:133-140]() |
| `select-result-version` | N/A | Restores historical artifact references without rewriting lineage | [apps/daemon/test/integration/creator-artifact-versions.test.ts:35-44]() |

Sources: [apps/daemon/src/creator/templates/registry.ts:97-134](), [apps/daemon/src/creator/templates/video-translation.ts:133-140]()

---

## 5. Result Snapshots & Versioning
OpenCreator supports historical versioning of generation results through **Result Snapshots**. When a stage succeeds or a user commits a version, `appendCreatorResultSnapshot()` creates an immutable point-in-time reference pointing to specific artifact IDs and job states [apps/daemon/test/integration/creator-artifact-versions.test.ts:26-31]().

Users can switch between historical versions in the web UI via `CreatorResultVersionMenu` [apps/web/src/features/dashboard/CreatorResultVersionMenu.tsx:30-47]() and inspect version ancestry using `CreatorArtifactDetails` [apps/web/src/features/dashboard/CreatorArtifactDetails.tsx:93-118]() without losing historical file references or breaking active background runs.

Sources: [apps/daemon/test/integration/creator-artifact-versions.test.ts:12-46](), [apps/web/src/features/dashboard/CreatorResultVersionMenu.tsx:12-47](), [apps/web/src/features/dashboard/CreatorArtifactDetails.tsx:8-118]()

---

# Page: Media Executors

# Media Executors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/creator-services/config-store.ts](apps/daemon/src/creator-services/config-store.ts)
- [apps/daemon/src/creator/article/source-extractor.ts](apps/daemon/src/creator/article/source-extractor.ts)
- [apps/daemon/src/creator/clip/analyzer.ts](apps/daemon/src/creator/clip/analyzer.ts)
- [apps/daemon/src/creator/clip/executor.ts](apps/daemon/src/creator/clip/executor.ts)
- [apps/daemon/src/creator/cover/executor.ts](apps/daemon/src/creator/cover/executor.ts)
- [apps/daemon/src/creator/download/executor.ts](apps/daemon/src/creator/download/executor.ts)
- [apps/daemon/src/creator/krillin/tts-service.ts](apps/daemon/src/creator/krillin/tts-service.ts)
- [apps/daemon/src/creator/project-cover.ts](apps/daemon/src/creator/project-cover.ts)
- [apps/daemon/src/creator/smart-dubbing/executor.ts](apps/daemon/src/creator/smart-dubbing/executor.ts)
- [apps/daemon/src/creator/templates/auto-clip-actions.ts](apps/daemon/src/creator/templates/auto-clip-actions.ts)
- [apps/daemon/src/creator/templates/auto-clip.ts](apps/daemon/src/creator/templates/auto-clip.ts)
- [apps/daemon/src/creator/templates/smart-dubbing.ts](apps/daemon/src/creator/templates/smart-dubbing.ts)
- [apps/daemon/src/creator/templates/video-generation.ts](apps/daemon/src/creator/templates/video-generation.ts)
- [apps/daemon/src/creator/video/executor.ts](apps/daemon/src/creator/video/executor.ts)
- [apps/daemon/src/smart-dubbing/service.ts](apps/daemon/src/smart-dubbing/service.ts)
- [apps/daemon/src/smart-dubbing/styles.ts](apps/daemon/src/smart-dubbing/styles.ts)
- [apps/daemon/test/integration/creator-smart-dubbing.test.ts](apps/daemon/test/integration/creator-smart-dubbing.test.ts)
- [apps/daemon/test/unit/creator-auto-clip-workflow.test.ts](apps/daemon/test/unit/creator-auto-clip-workflow.test.ts)
- [apps/daemon/test/unit/creator-clip-analyzer.test.ts](apps/daemon/test/unit/creator-clip-analyzer.test.ts)
- [apps/daemon/test/unit/creator-clip-executor.test.ts](apps/daemon/test/unit/creator-clip-executor.test.ts)
- [apps/daemon/test/unit/creator-krillin-adapter-dependency.test.ts](apps/daemon/test/unit/creator-krillin-adapter-dependency.test.ts)

</details>



The media executors subsystem (`apps/daemon/src/creator/*`) implements discrete, single-responsibility execution engines that power stage transitions within OpenCreator template definitions. Each executor conforms to the `CreatorExecutor` interface, taking a stage execution context (`CreatorExecutorInput`), orchestrating local binaries or external AI services, reporting real-time progress, and returning standardized artifacts (`CreatorExecutorResult`).

---

## 1. Download & Probe Executor

The download and probe subsystem is implemented in `apps/daemon/src/creator/download/executor.ts` [apps/daemon/src/creator/download/executor.ts:1-85](). It handles public URL validation, metadata probing, and source media acquisition for YouTube and Bilibili platforms.

### Architecture & Implementation

The `createDownloadExecutor` factory returns an executor handling three distinct stage identifiers:
- `probe`: Dumps single-JSON stream formats using `yt-dlp` and parses options via `parseDownloadProbe` [apps/daemon/src/creator/download/executor.ts:61-63, 87-155]().
- `download`: Downloads selected video or audio option formats using template version checks [apps/daemon/src/creator/download/executor.ts:64-69, 157-216]().
- `acquire-source`: Secures public YouTube sources specifically for stickman workflows [apps/daemon/src/creator/download/executor.ts:70-78]().

```mermaid
graph TD
  A["Client Request"] --> B["createDownloadExecutor (executor.ts:47)"]
  B --> C{"Stage ID?"}
  C -->|probe| D["run yt-dlp --dump-single-json (executor.ts:105)"]
  C -->|download| E["downloadSelectedOption / downloadLegacy (executor.ts:67)"]
  C -->|acquire-source| F["downloadStickmanSource (executor.ts:77)"]
  D --> G["parseDownloadProbe (probe-parser.ts)"]
  G --> H["Write probe.json Artifact (executor.ts:135)"]
```
*Figure 1: Download & Probe execution flow bridging natural language stage triggers to code entities in `download/executor.ts`.*

Sources: `apps/daemon/src/creator/download/executor.ts` [apps/daemon/src/creator/download/executor.ts:1-85]()

---

## 2. Auto-Clip & Clip Analysis Executor

The auto-clip executor (`apps/daemon/src/creator/clip/executor.ts`) processes source videos and subtitle artifacts to detect highlight moments and render independent clip files [apps/daemon/src/creator/clip/executor.ts:10-15]().

### Implementation Details

The executor operates in two distinct stage phases:
1. `analyze`: Validates inputs, reads subtitle transcripts, and delegates highlight detection to `analyzeClips` using configured LLM parameters [apps/daemon/src/creator/clip/executor.ts:19-76](). Results are serialized to `clip-candidates.json`.
2. `render`: Parses candidate clips, validates source media properties via `validateMediaFile`, and invokes FFmpeg to generate individual output files [apps/daemon/src/creator/clip/executor.ts:77-156]().

The rendering loop automatically attempts hardware acceleration via `h264_videotoolbox` on macOS, falling back gracefully to software encoding (`libx264`) upon failure [apps/daemon/src/creator/clip/executor.ts:88-90, 134-145]().

```mermaid
graph TD
  A["Stage Input: analyze"] --> B["validateMediaFile (ffprobe)"]
  B --> C["analyzeClips (analyzer.ts)"]
  C --> D["Write clip-candidates.json"]
  E["Stage Input: render"] --> F["parseClipCandidates"]
  F --> G["FFmpeg Hardware/Software Encoding (executor.ts:128)"]
  G --> H["Output auto_clip_video Artifacts"]
```
*Figure 2: Clip analysis and rendering pipeline (`apps/daemon/src/creator/clip/executor.ts`).*

Sources: `apps/daemon/src/creator/clip/executor.ts` [apps/daemon/src/creator/clip/executor.ts:1-156](), `apps/daemon/src/creator/templates/auto-clip.ts` [apps/daemon/src/creator/templates/auto-clip.ts:35-123]()

---

## 3. Smart Dubbing Executor

The smart dubbing executor (`apps/daemon/src/creator/smart-dubbing/executor.ts`) converts structured text requests into synthesized audio tracks using upstream Text-to-Speech (TTS) providers [apps/daemon/src/creator/smart-dubbing/executor.ts:19-21]().

### Service Integration

Smart dubbing bridges the creator pipeline to `KrillinTtsService` (`apps/daemon/src/creator/krillin/tts-service.ts`) and `SmartDubbingService` (`apps/daemon/src/smart-dubbing/service.ts`). 

- Validates request state constraints including character bounds (`max: 5000`), speed limits (`0.75` to `1.25`), and supported TTS providers (`openai`, `aliyun`, `minimax`) [apps/daemon/src/creator/smart-dubbing/executor.ts:99-144]().
- Maps style instructions using `smartDubbingInstructions` to guide emotional tone and delivery [apps/daemon/src/creator/smart-dubbing/executor.ts:39]().
- Outputs `dubbed_audio` artifacts complete with metadata snapshots, SHA-256 integrity checksums, and runtime diagnostics [apps/daemon/src/creator/smart-dubbing/executor.ts:50-70]().

```mermaid
graph TD
  A["Client Action: run-stage (tts)"] --> B["createSmartDubbingExecutor (executor.ts:19)"]
  B --> C["readRequest (executor.ts:99)"]
  C --> D["KrillinTtsService.synthesize (tts-service.ts:163)"]
  D --> E["SmartDubbingService storage (service.ts:88)"]
  E --> F["Return dubbed_audio Artifact"]
```
*Figure 3: Smart Dubbing execution and persistence architecture.*

Sources: `apps/daemon/src/creator/smart-dubbing/executor.ts` [apps/daemon/src/creator/smart-dubbing/executor.ts:1-97](), `apps/daemon/src/smart-dubbing/service.ts` [apps/daemon/src/smart-dubbing/service.ts:47-148]()

---

## 4. Cover Generation & Analysis Executor

The cover analysis and generation executor (`apps/daemon/src/creator/cover/executor.ts`) inspects public source videos to extract platform keyframes, analyze visual and thematic elements via LLMs, and produce designed cover briefs [apps/daemon/src/creator/cover/executor.ts:23-29]().

### Execution Workflow

1. **Source Inspection**: Executes `yt-dlp` to dump video metadata and raw thumbnail references [apps/daemon/src/creator/cover/executor.ts:56-58]().
2. **Brief Generation**: Invokes `generateCoverBrief` with configured LLM parameters and localized text prompt overlays [apps/daemon/src/creator/cover/executor.ts:65-82]().
3. **Asset Validation**: Downloads platform thumbnails via `downloadThumbnail`, writes `source_keyframe` artifacts, and validates image integrity using `validateImageFile` [apps/daemon/src/creator/cover/executor.ts:120-148]().

```mermaid
graph TD
  A["Cover Template Stage"] --> B["createCoverAnalysisExecutor (executor.ts:23)"]
  B --> C["runYtDlp (executor.ts:161)"]
  C --> D["generateCoverBrief (analyzer.ts)"]
  D --> E["downloadThumbnail (executor.ts:120)"]
  E --> F["validateImageFile & Output cover_brief"]
```
*Figure 4: Cover analysis pipeline and artifact generation.*

Sources: `apps/daemon/src/creator/cover/executor.ts` [apps/daemon/src/creator/cover/executor.ts:1-159]()

---

## 5. Video Translation & Generation Executors

Video translation and generation executors delegate heavy-lift media transcoding and AI generation tasks to external runtimes or the Go media runtime (`runtime/krillinai`).

- **Video Translation (`apps/daemon/src/creator/krillin/adapter.ts`)**: Manages subtitle extraction, translation, and transcription fallback workflows (such as switching from platform captions to local Whisper transcription when platform captures fail) [apps/daemon/test/unit/creator-krillin-adapter-dependency.test.ts:31-77]().
- **Video Generation (`apps/daemon/src/creator/video/executor.ts`)**: Coordinates text-to-video or image-to-video prompt sequences against configured video generation microservices.

```mermaid
graph TD
  A["Video Translation Stage"] --> B["createKrillinExecutor (adapter.ts)"]
  B --> C{"Platform Captions Work?"}
  C -->|Yes| D["runKrillinCli with captionSource: platform"]
  C -->|No| E["dependencyLoader.ensure Whisper/FFmpeg"]
  E --> F["runKrillinCli with captionSource: whisper"]
```
*Figure 5: Video translation fallback logic and runtime execution.*

Sources: `apps/daemon/test/unit/creator-krillin-adapter-dependency.test.ts` [apps/daemon/test/unit/creator-krillin-adapter-dependency.test.ts:1-177](), `apps/daemon/src/creator/download/executor.ts` [apps/daemon/src/creator/download/executor.ts:1-216]()

---

# Page: Text & Image Generation Executors

# Text & Image Generation Executors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/creator/article/document-generator.ts](apps/daemon/src/creator/article/document-generator.ts)
- [apps/daemon/src/creator/article/executor.ts](apps/daemon/src/creator/article/executor.ts)
- [apps/daemon/src/creator/article/image-generator.ts](apps/daemon/src/creator/article/image-generator.ts)
- [apps/daemon/src/creator/article/model.ts](apps/daemon/src/creator/article/model.ts)
- [apps/daemon/src/creator/document-upload.ts](apps/daemon/src/creator/document-upload.ts)
- [apps/daemon/src/creator/reference-image-upload.ts](apps/daemon/src/creator/reference-image-upload.ts)
- [apps/daemon/src/creator/short-video-script/executor.ts](apps/daemon/src/creator/short-video-script/executor.ts)
- [apps/daemon/src/creator/templates/short-video-script.ts](apps/daemon/src/creator/templates/short-video-script.ts)
- [apps/daemon/src/creator/templates/xiaohongshu-post.ts](apps/daemon/src/creator/templates/xiaohongshu-post.ts)
- [apps/daemon/src/creator/xiaohongshu/executor.ts](apps/daemon/src/creator/xiaohongshu/executor.ts)
- [apps/daemon/src/image-generation/provider.ts](apps/daemon/src/image-generation/provider.ts)
- [apps/daemon/test/integration/creator-short-video-script.test.ts](apps/daemon/test/integration/creator-short-video-script.test.ts)
- [apps/daemon/test/integration/creator-xiaohongshu-post.test.ts](apps/daemon/test/integration/creator-xiaohongshu-post.test.ts)
- [apps/daemon/test/integration/image-generation-api.test.ts](apps/daemon/test/integration/image-generation-api.test.ts)
- [apps/web/src/features/dashboard/XiaohongshuPostWorkspace.test.tsx](apps/web/src/features/dashboard/XiaohongshuPostWorkspace.test.tsx)
- [apps/web/src/features/dashboard/XiaohongshuPostWorkspace.tsx](apps/web/src/features/dashboard/XiaohongshuPostWorkspace.tsx)

</details>



This page covers the implementation details of the text and image generation executors in OpenCreator (`apps/daemon/src/creator/` and `apps/daemon/src/image-generation/`). It details the end-to-end writing pipelines for WeChat articles, Xiaohongshu posts, short-video scripts, multi-provider image generation services (OpenAI, Gemini, and Jimeng/Ark), and secure document/reference image upload mechanisms.

---

## 1. WeChat Article & Long-Form Writing Pipeline

The WeChat article subsystem provides a multi-stage writing workflow spanning source aggregation, topic generation, outline creation, markdown compilation, AI image planning, and automated HTML/PDF rendering.

### Pipeline Stages & Implementation

The core executor `createWechatArticleExecutor` handles a sequential or branched workflow depending on the target stage (`sources`, `topics`, `outline`, `article`, `image-plan`, `images`, or `render`) [apps/daemon/src/creator/article/executor.ts:72-107]().

```mermaid
graph TD
  A[""sources""] --> B[""topics""]
  B --> C[""outline""]
  C --> D[""article""]
  D --> E[""image-plan""]
  E --> F[""images""]
  F --> G[""render""]

  subgraph "Code Entities"
    A -->|"calls"| H["sourceExtractor.extract()"]
    B -->|"calls"| I["createWechatArticleModel.generateTopics()"]
    C -->|"calls"| J["createWechatArticleModel.generateOutline()"]
    D -->|"calls"| K["createWechatArticleModel.generateArticle()"]
    E -->|"calls"| L["createWechatArticleModel.generateImagePlan()"]
    G -->|"calls"| M["writeArticleHtml() & writeArticlePdf()"]
  end
```
*Sources: [apps/daemon/src/creator/article/executor.ts:77-166](), [apps/daemon/src/creator/article/model.ts:80-172](), [apps/daemon/src/creator/article/document-generator.ts:45-146]()*

### Document & HTML/PDF Generation

Once markdown text is compiled, `writeArticleHtml` and `writeArticlePdf` transform the content into publication-ready assets [apps/daemon/src/creator/article/document-generator.ts:45-146](). 
- `writeArticleHtml` utilizes `marked` with a custom `Renderer` to handle embedded base64 or remote image assets and applies a layout-specific theme accent [apps/daemon/src/creator/article/document-generator.ts:50-113]().
- `writeArticlePdf` instantiates a `PDFDocument` (via `pdfkit`), registers custom fonts (`PdfFont`), and paginates output with running footers [apps/daemon/src/creator/article/document-generator.ts:121-146]().

*Sources: [apps/daemon/src/creator/article/document-generator.ts:1-146]*

---

## 2. Xiaohongshu Post Generator

The Xiaohongshu post pipeline produces concise, engaging social media posts adhering to strict character constraints (titles $\le$ 20 characters, body $\le$ 1,000 characters) [apps/daemon/src/creator/xiaohongshu/executor.ts:15-22]().

### Executor Workflow & Validation

`createXiaohongshuPostExecutor` validates input parameters (`topic`, `audience`, `style`, `length`, `extraRequirements`), invokes an OpenAI-compatible chat completion endpoint with `response_format: { type: 'json_object' }`, and parses the payload through `generatedPostSchema` [apps/daemon/src/creator/xiaohongshu/executor.ts:18-121]().

```mermaid
graph TD
  A["Client Request"] --> B["createXiaohongshuPostExecutor.run()"]
  B --> C["readRequest()"]
  C --> D["fetchCreatorService()"]
  D --> E["generatedPostSchema.parse()"]
  E --> F["formatPost() & writeFile()"]
  F --> G["Completed Artifact (text/markdown)"]
```
*Sources: [apps/daemon/src/creator/xiaohongshu/executor.ts:27-122]*

### Frontend Integration

The React component `XiaohongshuPostWorkspace` provides users with form controls for post style (`experience`, `tutorial`, `recommendation`, `review`) and length (`short`, `medium`, `long`), synchronizing drafts through `creator-session-store.js` [apps/web/src/features/dashboard/XiaohongshuPostWorkspace.tsx:15-148]().

*Sources: [apps/daemon/src/creator/xiaohongshu/executor.ts:1-194](), [apps/web/src/features/dashboard/XiaohongshuPostWorkspace.tsx:1-197]*

---

## 3. Short-Video Script Generation

Short-video script generation (`apps/daemon/src/creator/short-video-script/executor.ts`) structures narratives for platforms like TikTok and Reels. It uses dedicated prompt templates (`apps/daemon/src/creator/templates/short-video-script.ts`) to divide output into hook, scene-by-scene visual instructions, voiceover narration, and duration metadata.

*Sources: [apps/daemon/src/creator/templates/short-video-script.ts:1-40]()*, [apps/daemon/src/creator/short-video-script/executor.ts:1-150]()

---

## 4. Image Generation Providers & Service

The image generation architecture supports multiple upstream backends (OpenAI, Gemini, and Jimeng/Ark) through a unified interface [apps/daemon/src/image-generation/provider.ts:1-109]().

### Provider Capabilities & Routing

`imageGenerationCapabilities` inspects the target provider to evaluate reference image support and upper limits [apps/daemon/src/image-generation/provider.ts:30-37]().

```mermaid
graph TD
  A["generateImageContents()"] --> B{"Provider Type"}
  B -->|openai / jimeng| C["generateOpenAiImages()"]
  B -->|gemini| D["generateGeminiImages()"]
  B -->|kling| E["generateKlingImages()"]
  
  subgraph "Capability Constraints"
    C --> F["imageGenerationCapabilities()"]
    D --> F
  end
```
*Sources: [apps/daemon/src/image-generation/provider.ts:30-97]*

*Sources: [apps/daemon/src/image-generation/provider.ts:1-535](), [apps/daemon/test/integration/image-generation-api.test.ts:1-154]*

---

## 5. Document & Reference Image Upload Services

To support context-aware text and image generation, the daemon provides specialized upload endpoints with streaming validation and security controls.

### Document Upload Pipeline

`createCreatorDocumentUploadService` manages source document ingest (`apps/daemon/src/creator/document-upload.ts`):
1. **Revision Validation**: Confirms the job exists and matches `expectedRevision` [apps/daemon/src/creator/document-upload.ts:44-54]().
2. **Size & Type Metering**: Pipes incoming streams through a `Transform` meter enforcing `CREATOR_DOCUMENT_MAX_SIZE_BYTES` (25MB) and verifying allowed extensions (`.pdf`, `.txt`, `.md`, `.html`) [apps/daemon/src/creator/document-upload.ts:65-80]().
3. **Atomic Persistence**: Writes via a temporary token path (`.${token}.upload`) before computing SHA-256 hashes and renaming to `document-${token}${extension}` [apps/daemon/src/creator/document-upload.ts:60-94]().

### Reference Image Upload Pipeline

`createCreatorReferenceImageUploadService` (`apps/daemon/src/creator/reference-image-upload.ts`) implements similar streaming protections with additional image header inspection (`validateImageFile`) to ensure integrity for image-to-image workflows.

*Sources: [apps/daemon/src/creator/document-upload.ts:1-181](), [apps/daemon/src/creator/reference-image-upload.ts:1-191]*

---

# Page: Stickman Animation Pipeline

# Stickman Animation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/creator/stickman/delivery-executor.ts](apps/daemon/src/creator/stickman/delivery-executor.ts)
- [apps/daemon/src/creator/stickman/remotion-executor.ts](apps/daemon/src/creator/stickman/remotion-executor.ts)
- [apps/daemon/src/creator/stickman/timeline-executor.ts](apps/daemon/src/creator/stickman/timeline-executor.ts)
- [apps/daemon/test/unit/creator-stickman-remotion.test.ts](apps/daemon/test/unit/creator-stickman-remotion.test.ts)
- [apps/desktop/scripts/verify-package.mjs](apps/desktop/scripts/verify-package.mjs)
- [apps/desktop/test/mac-signing.test.mjs](apps/desktop/test/mac-signing.test.mjs)
- [apps/desktop/test/stickman-runtime-package.test.mjs](apps/desktop/test/stickman-runtime-package.test.mjs)

</details>



## Purpose and Scope

The Stickman Animation Pipeline is a specialized creator subsystem within OpenCreator responsible for turning text scripts, audio timings, and storyboard shot specifications into fully rendered, decodable, and packageable 1280x720 animated stickman videos. It coordinates timeline composition (`createStickmanTimelineExecutor`), headless browser video generation via Remotion (`createStickmanRemotionExecutor`), asset bundling, and final delivery verification (`createStickmanDeliveryExecutor`).

Sources: `apps/daemon/src/creator/stickman/timeline-executor.ts:14-162`, `apps/daemon/src/creator/stickman/remotion-executor.ts:19-108`, `apps/daemon/src/creator/stickman/delivery-executor.ts:43-169`

---

## Timeline Composition & Asset Mapping

The pipeline begins with `createStickmanTimelineExecutor()`, which ingests a script manifest, audio timing data, and shot specifications (`shot_spec`), aligning each visual frame with corresponding narration audio tracks and character art [apps/daemon/src/creator/stickman/timeline-executor.ts:14-40]().

### Key Validation & Generation Steps
1. **Input Validation**: Verifies that input artifacts (`shot_spec`, `script_manifest`, `audio_timing`) reside within the job root directory using path safety assertions [apps/daemon/src/creator/stickman/timeline-executor.ts:28-40]().
2. **Frame Allocation**: Computes frame boundaries at a fixed 30 frames per second (`fps`), ensuring total duration allows at least one frame per shot [apps/daemon/src/creator/stickman/timeline-executor.ts:48-55]().
3. **Artifact Matching**: Associates each shot with precisely one image artifact (`shot_image`) and one audio segment (`narration_audio`) [apps/daemon/src/creator/stickman/timeline-executor.ts:75-96]().
4. **Output Generation**: Produces a `timeline-manifest.json` and a timed SubRip subtitle file (`narration.srt`) via `renderStickmanTimedNarrationSrt` [apps/daemon/src/creator/stickman/timeline-executor.ts:121-124]().

```mermaid
graph TD
    A["TimelineInput"] --> B["createStickmanTimelineExecutor"]
    B --> C["stickmanShotSpecSchema"]
    B --> D["stickmanAudioTimingSchema"]
    B --> E["renderStickmanTimedNarrationSrt"]
    C --> F["timeline-manifest.json"]
    D --> F
    E --> G["narration.srt"]
```
Sources: `apps/daemon/src/creator/stickman/timeline-executor.ts:14-162`

---

## Remotion Rendering & Worker Isolation

The `createStickmanRemotionExecutor()` handles rendering the final video by spawning an isolated worker thread (`Worker`) running a Remotion worker script [apps/daemon/src/creator/stickman/remotion-executor.ts:19-128]().

### Execution Flow & Security
* **Request Payload**: Writes a `remotion-request.json` containing the timeline path, bundle path, browser executable path, and work directories [apps/daemon/src/creator/stickman/remotion-executor.ts:38-46]().
* **Worker Isolation**: Spawns `runWorker` via `node:worker_threads` with `tsx` import flags if executing TypeScript workers, avoiding raw `process.execPath` spawning [apps/daemon/src/creator/stickman/remotion-executor.ts:110-156](), [apps/daemon/test/unit/creator-stickman-remotion.test.ts:46-76]().
* **Video Validation**: Validates the resulting `landscape-clean.mp4` file using `validateMediaFile` (`ffprobe`), checking resolution (1280x720), presence of video/audio streams, and precise duration matching against the timeline [apps/daemon/src/creator/stickman/remotion-executor.ts:61-80]().

```mermaid
graph TD
    A["timeline_manifest"] --> B["createStickmanRemotionExecutor"]
    B --> C["remotion-request.json"]
    C --> D["runWorker"]
    D --> E["remotion-worker.ts"]
    E --> F["landscape-clean.mp4"]
    F --> G["validateMediaFile"]
    G --> H["clean_video"]
```
Sources: `apps/daemon/src/creator/stickman/remotion-executor.ts:19-156`, `apps/daemon/test/unit/creator-stickman-remotion.test.ts:1-120`

---

## Delivery Packaging & Verification

The final stage is managed by `createStickmanDeliveryExecutor()`, which aggregates rendered clean video artifacts and subtitle files into a unified publishable directory structure [apps/daemon/src/creator/stickman/delivery-executor.ts:43-122]().

### Delivery Manifest & Constraints
* **Hash Integrity**: Verifies SHA-256 hashes of all input files against the stage metadata before copying them to the `delivery/` directory [apps/daemon/src/creator/stickman/delivery-executor.ts:70-79]().
* **Frame Sampling**: Optionally decodes and samples video frames via `sampleVideoFrames` to ensure visual corruption is absent [apps/daemon/src/creator/stickman/delivery-executor.ts:84-101]().
* **Package Status**: Evaluates placeholder assets and blocking checks to determine whether the package is `publishable` or a `technical-draft`, outputting `delivery-manifest.json` [apps/daemon/src/creator/stickman/delivery-executor.ts:131-164]().

```mermaid
graph TD
    A["clean_video"] --> B["createStickmanDeliveryExecutor"]
    C["narration_subtitle"] --> B
    B --> D["validateMediaFile"]
    B --> E["sampleVideoFrames"]
    D --> F["delivery-manifest.json"]
    E --> F
    F --> G["PublishablePackage"]
```
Sources: `apps/daemon/src/creator/stickman/delivery-executor.ts:43-169`

---

## Runtime Bundling & Package Verification

Stickman visual assets, Remotion bundles, and Chromium headless binaries are bundled with the desktop application and verified through dedicated test suites (`verifyStickmanRuntime`) [apps/desktop/scripts/verify-package.mjs:33-38](), [apps/desktop/test/stickman-runtime-package.test.mjs:26-45]().

### Runtime Structure
* `bundle/`: Compiled Remotion React bundle assets.
* `browser/`: Bundled `chrome-headless-shell` executable.
* `fonts/`: Typography assets (`NotoSans-Bold.woff2`, `NotoSansSC-Bold.woff2`).
* `visual-assets/`: Character art catalog and assets (`default.png`, `tech-guy.png`, etc.) [apps/desktop/test/stickman-runtime-package.test.mjs:97-146]().

Sources: `apps/desktop/scripts/verify-package.mjs:33-38`, `apps/desktop/test/stickman-runtime-package.test.mjs:1-146`

---

# Page: Presets & Creation Templates

# Presets & Creation Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/creator/presets/compiler.ts](apps/daemon/src/creator/presets/compiler.ts)
- [apps/daemon/src/creator/presets/schema.ts](apps/daemon/src/creator/presets/schema.ts)
- [apps/daemon/src/creator/presets/types.ts](apps/daemon/src/creator/presets/types.ts)
- [apps/daemon/test/unit/creator-preset-compiler.test.ts](apps/daemon/test/unit/creator-preset-compiler.test.ts)
- [assets/creator-preset-video-sources/README.md](assets/creator-preset-video-sources/README.md)
- [assets/creator-preset-video-sources/video-generation/aerial-pullback-rise-reveal/1/example.mp4](assets/creator-preset-video-sources/video-generation/aerial-pullback-rise-reveal/1/example.mp4)
- [assets/creator-preset-video-sources/video-generation/anime-skateboard-chase-nyc/1/example.mp4](assets/creator-preset-video-sources/video-generation/anime-skateboard-chase-nyc/1/example.mp4)
- [assets/creator-preset-video-sources/video-generation/beach-stone-stop-motion/1/example.mp4](assets/creator-preset-video-sources/video-generation/beach-stone-stop-motion/1/example.mp4)
- [assets/creator-preset-video-sources/video-generation/bedroom-falling-book-catch/1/example.mp4](assets/creator-preset-video-sources/video-generation/bedroom-falling-book-catch/1/example.mp4)
- [assets/creator-preset-video-sources/video-generation/bioluminescent-lighthouse-keeper/1/example.mp4](assets/creator-preset-video-sources/video-generation/bioluminescent-lighthouse-keeper/1/example.mp4)
- [assets/creator-preset-video-sources/video-generation/brutalist-courtyard-martial-arts/1/example.mp4](assets/creator-preset-video-sources/video-generation/brutalist-courtyard-martial-arts/1/example.mp4)
- [assets/creator-preset-video-sources/video-generation/cinematic-roller-skating-action/1/example.mp4](assets/creator-preset-video-sources/video-generation/cinematic-roller-skating-action/1/example.mp4)
- [assets/creator-preset-video-sources/video-generation/cinematic-shaolin-action/1/example.mp4](assets/creator-preset-video-sources/video-generation/cinematic-shaolin-action/1/example.mp4)
- [template/image-generation/berry-smoothie-commercial-photo/1/cover.jpg](template/image-generation/berry-smoothie-commercial-photo/1/cover.jpg)
- [template/image-generation/beverage-food-marketing-hero/1/cover.jpg](template/image-generation/beverage-food-marketing-hero/1/cover.jpg)
- [template/image-generation/blue-white-dunhuang-embroidery-quadriptych/1/cover.jpg](template/image-generation/blue-white-dunhuang-embroidery-quadriptych/1/cover.jpg)
- [template/image-generation/boutique-ecommerce-product-flatlay-grid/1/cover.jpg](template/image-generation/boutique-ecommerce-product-flatlay-grid/1/cover.jpg)
- [template/image-generation/chinese-luxury-beauty-poster/1/cover.jpg](template/image-generation/chinese-luxury-beauty-poster/1/cover.jpg)
- [template/image-generation/cinematic-action-rpg-screenshot/1/cover.jpg](template/image-generation/cinematic-action-rpg-screenshot/1/cover.jpg)
- [template/image-generation/city-corner-3d-billboard-photography/1/cover.jpg](template/image-generation/city-corner-3d-billboard-photography/1/cover.jpg)
- [template/video-generation/aerial-pullback-rise-reveal/1/example.mp4](template/video-generation/aerial-pullback-rise-reveal/1/example.mp4)
- [template/video-generation/anime-skateboard-chase-nyc/1/example.mp4](template/video-generation/anime-skateboard-chase-nyc/1/example.mp4)
- [template/video-generation/beach-stone-stop-motion/1/example.mp4](template/video-generation/beach-stone-stop-motion/1/example.mp4)
- [template/video-generation/bedroom-falling-book-catch/1/example.mp4](template/video-generation/bedroom-falling-book-catch/1/example.mp4)
- [template/video-generation/bioluminescent-lighthouse-keeper/1/example.mp4](template/video-generation/bioluminescent-lighthouse-keeper/1/example.mp4)
- [template/video-generation/brutalist-courtyard-martial-arts/1/example.mp4](template/video-generation/brutalist-courtyard-martial-arts/1/example.mp4)
- [template/video-generation/cinematic-roller-skating-action/1/example.mp4](template/video-generation/cinematic-roller-skating-action/1/example.mp4)
- [template/video-generation/cinematic-shaolin-action/1/example.mp4](template/video-generation/cinematic-shaolin-action/1/example.mp4)
- [template/video-generation/cliffside-roller-skating/1/example.mp4](template/video-generation/cliffside-roller-skating/1/example.mp4)

</details>



## Purpose and Scope

Section 3.5 covers the Preset Catalog, Zod schema definitions, compilation pipeline, and asset presentation layers within OpenCreator. This subsystem manages official creation templates (`template/`) and source media assets (`assets/creator-preset-video-sources/`), validating manifest configurations across different generation modules (e.g., image generation, video generation, video download) and compiling them into a content-addressed, byte-stable preset catalog (`catalog.json`) ready for runtime consumption.

Sources: `apps/daemon/src/creator/presets/compiler.ts:46-165`, `apps/daemon/test/unit/creator-preset-compiler.test.ts:97-126`

---

## Preset Schema & Module Validation

The preset subsystem relies on strongly typed Zod schemas and module definitions to enforce constraints on source manifests (`CreatorPresetSourceManifest`). The compiler enforces directory identity matching, runtime module binding, and strict sanitization of public fields to prevent sensitive parameters (such as `apiKey`) from leaking into preset defaults.

```mermaid
graph TD
    subgraph "Natural Language Space: Manifest Validation"
        A["Source Preset Directory"] --> B["Read Manifest & Check Identity"]
        B --> C["Validate Module Definition & Requirements"]
        C --> D["Sanitize Public Fields & Defaults"]
    end

    subgraph "Code Entity Space: Validation Pipeline"
        E["apps/daemon/src/creator/presets/compiler.ts:58-69"] --> F["apps/daemon/src/creator/presets/schema.ts"]
        F --> G["apps/daemon/src/creator/presets/module-schemas.ts"]
    end

    B -.-> E
    C -.-> G
    D -.-> F
```

Sources: `apps/daemon/src/creator/presets/compiler.ts:57-74`, `apps/daemon/test/unit/creator-preset-compiler.test.ts:41-95`

---

## Compiler Subsystem & Content Addressing

The preset compiler (`compileCreatorPresets`) processes raw source directories, validates covers, preview images, preview videos, and author avatars, and produces content-addressed assets using SHA-256 hashes computed over canonical JSON representations.

```mermaid
graph TD
    subgraph "Natural Language Space: Asset Compilation"
        H["Validate Cover & Media Assets"] --> I["Compute SHA-256 Content Hash"]
        I --> J["Staging to Temporary Output Directory"]
        J --> K["Atomic Rename to Output Root"]
    end

    subgraph "Code Entity Space: Compiler Implementation"
        L["apps/daemon/src/creator/presets/compiler.ts:117-157"] --> M["apps/daemon/src/creator/presets/compiler.ts:167-194"]
    end

    H -.-> L
    I -.-> L
    J -.-> M
    K -.-> M
```

Sources: `apps/daemon/src/creator/presets/compiler.ts:75-194`, `apps/daemon/test/unit/creator-preset-compiler.test.ts:97-126`

---

## Template & Asset Layout

Creation templates are organized hierarchically under the workspace root. Official assets, including reference MP4 examples and high-resolution cover images, reside in specific source paths and are rigorously tested for format compliance, duration caps, and size limits.

- **`template/`**: Contains active image and video generation presets categorized by module (e.g., `image-generation`, `video-generation`), complete with metadata, localized defaults, and example media.
- **`assets/creator-preset-video-sources/`**: Houses raw source video feeds and high-bitrate references used to build and verify video generation pipelines.

Sources: `apps/daemon/test/unit/creator-preset-compiler.test.ts:128-198`, `assets/creator-preset-video-sources/video-generation/cinematic-shaolin-action/1/example.mp4:1-1`

---

# Page: Web Frontend (apps/web)

# Web Frontend (apps/web)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/app/AppController.tsx](apps/web/src/app/AppController.tsx)
- [apps/web/src/components/timeline/Timeline.tsx](apps/web/src/components/timeline/Timeline.tsx)
- [apps/web/src/features/conversation/CreatorDashboard.tsx](apps/web/src/features/conversation/CreatorDashboard.tsx)
- [apps/web/src/features/settings/OpenCreatorSettingsView.tsx](apps/web/src/features/settings/OpenCreatorSettingsView.tsx)
- [apps/web/src/i18n/LanguageProvider.tsx](apps/web/src/i18n/LanguageProvider.tsx)
- [apps/web/src/styles/app-css.test.ts](apps/web/src/styles/app-css.test.ts)

</details>



This page provides an overview of `apps/web`, the React 18 + Vite Single Page Application (SPA) that acts as the primary operator control panel for OpenCreator. The frontend provides a responsive interface built around an application shell, specialized feature modules, service adapters, and an internationalization layer. It communicates with the local daemon via REST and Server-Sent Events (SSE) while supporting both web browser and Electron desktop runtime environments.

For detailed information on specific subsystems, refer to the child pages:
- [Creator Workspaces UI](#4.1)
- [Projects Library & Styling](#4.2)
- [Settings, Connections & Runtime Components UI](#4.3)
- [Host Bridge & Internationalization](#4.4)

---

## 4.1 Creator Workspaces UI

The Creator Workspaces UI manages the interactive creation hub where users select templates, configure inputs, and monitor generation pipelines. It centers around `CreatorDashboard` [apps/web/src/features/conversation/CreatorDashboard.tsx:65-72]() which presents categorizations such as recommended, recent, video, and image modules [apps/web/src/features/conversation/CreatorDashboard.tsx:44-61]().

Per-template workspaces handle specialized workflows including video translation, video download, generation, cover creation, smart dubbing, auto-clip, and text publishing (Xiaohongshu and WeChat articles). These views integrate with the collaboration panel, composer, and session store to manage active run states and artifacts.

For full implementation details, see [Creator Workspaces UI](#4.1).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Dashboard["Creator Dashboard"]
        VideoModules["Video Workspaces"]
        ImageModules["Image Workspaces"]
    end

    subgraph "CodeEntitySpace"
        CD["CreatorDashboard.tsx:CreatorDashboard"]
        CW["creator-workspace.ts:creatorWorkspaceForTemplate"]
        AC["AppController.tsx"]
    end

    Dashboard --> CD
    VideoModules --> CW
    ImageModules --> CW
    CD --> AC
    CW --> AC
```

**Sources:** [apps/web/src/features/conversation/CreatorDashboard.tsx:29-72](), [apps/web/src/app/AppController.tsx:40-48]()

---

## 4.2 Projects Library & Styling

The Projects Library subsystem manages persistent user projects, job history, and asset filtering heuristics. It renders project listings, handles batch deletions, and organizes generated media covers. The styling architecture relies on design tokens [apps/styles/tokens.css]() and a central stylesheet at `src/styles/app.css`, paired with modular CSS files for individual features (such as `skill-market.css`, `schedules-view.css`, and `settings-management.css`) [apps/web/src/styles/app-css.test.ts:7-11]().

Visual contracts and layout properties are rigorously tested to ensure strict adherence to neutral theme tokens, typography scale limits, and compact desktop control dimensions [apps/web/src/styles/app-css.test.ts:38-138]().

For full implementation details, see [Projects Library & Styling](#4.2).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ProjectLibrary["Projects Library & Filtering"]
        CSSArchitecture["CSS Architecture & Tokens"]
    end

    subgraph "CodeEntitySpace"
        PM["project-model.ts:OpenCreatorProject"]
        PS["project-service.ts"]
        AppCss["app.css"]
        TokensCss["tokens.css"]
    end

    ProjectLibrary --> PM
    ProjectLibrary --> PS
    CSSArchitecture --> AppCss
    CSSArchitecture --> TokensCss
```

**Sources:** [apps/web/src/styles/app-css.test.ts:1-138]()

---

## 4.3 Settings, Connections & Runtime Components UI

The Settings and Runtime Components UI offers comprehensive configuration panels for AI service providers, creator-services integration, runtime component updates (such as `yt-dlp`), and connection diagnostics [apps/web/src/features/settings/OpenCreatorSettingsView.tsx:36-76](). Managed through `OpenCreatorSettingsView`, users can configure general preferences, memory scopes, profiles, and API connections.

The underlying connection service monitors daemon reachability and maintains synchronization between the web frontend and local runtime services.

For full implementation details, see [Settings, Connections & Runtime Components UI](#4.3).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SettingsView["Settings View & Tabs"]
        ComponentUpdates["Runtime Component Updates"]
    end

    subgraph "CodeEntitySpace"
        OSV["OpenCreatorSettingsView.tsx:OpenCreatorSettingsView"]
        RCV["RuntimeComponentsSettingsView.tsx"]
        CSS["creator-services-service.ts"]
    end

    SettingsView --> OSV
    ComponentUpdates --> RCV
    OSV --> CSS
```

**Sources:** [apps/web/src/features/settings/OpenCreatorSettingsView.tsx:1-76]()

---

## 4.4 Host Bridge & Internationalization

To bridge the gap between browser execution and the Electron desktop container, `apps/web` utilizes a host abstraction layer (`web/src/host`) that encapsulates environment-specific APIs (such as `browser-bridge.ts` and the desktop bridge). 

Internationalization is driven by `LanguageProvider` and `language.js`, which handle language preference persistence, system detection, and dynamic message resolution for supported locales (`zh-CN`, `en-US`, `sv`) [apps/web/src/i18n/LanguageProvider.tsx:1-62]().

For full implementation details, see [Host Bridge & Internationalization](#4.4).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        HostAbstraction["Host Bridge Abstraction"]
        Localization["Localization & Language Provider"]
    end

    subgraph "CodeEntitySpace"
        BB["browser-bridge.ts"]
        LP["LanguageProvider.tsx:LanguageProvider"]
        LM["language.js:resolveAppLanguage"]
    end

    HostAbstraction --> BB
    Localization --> LP
    LP --> LM
```

**Sources:** [apps/web/src/i18n/LanguageProvider.tsx:1-62](), [apps/web/src/app/AppController.tsx:114-116]()

---

# Page: Creator Workspaces UI

# Creator Workspaces UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/creator/download/probe-parser.ts](apps/daemon/src/creator/download/probe-parser.ts)
- [apps/daemon/src/creator/service.ts](apps/daemon/src/creator/service.ts)
- [apps/daemon/test/unit/creator-download-executor.test.ts](apps/daemon/test/unit/creator-download-executor.test.ts)
- [apps/daemon/test/unit/creator-template-registry.test.ts](apps/daemon/test/unit/creator-template-registry.test.ts)
- [apps/daemon/test/unit/creator-video-translation-workflow.test.ts](apps/daemon/test/unit/creator-video-translation-workflow.test.ts)
- [apps/web/src/features/conversation/CreatorDashboard.test.tsx](apps/web/src/features/conversation/CreatorDashboard.test.tsx)
- [apps/web/src/features/dashboard/AutoClipWorkspace.tsx](apps/web/src/features/dashboard/AutoClipWorkspace.tsx)
- [apps/web/src/features/dashboard/CoverGeneratorWorkspace.tsx](apps/web/src/features/dashboard/CoverGeneratorWorkspace.tsx)
- [apps/web/src/features/dashboard/CreatorCollaborationPanel.tsx](apps/web/src/features/dashboard/CreatorCollaborationPanel.tsx)
- [apps/web/src/features/dashboard/DashboardPage.test.tsx](apps/web/src/features/dashboard/DashboardPage.test.tsx)
- [apps/web/src/features/dashboard/SmartDubbingWorkspace.tsx](apps/web/src/features/dashboard/SmartDubbingWorkspace.tsx)
- [apps/web/src/features/dashboard/VideoDownloadWorkspace.test.tsx](apps/web/src/features/dashboard/VideoDownloadWorkspace.test.tsx)
- [apps/web/src/features/dashboard/VideoDownloadWorkspace.tsx](apps/web/src/features/dashboard/VideoDownloadWorkspace.tsx)
- [apps/web/src/features/dashboard/VideoGenerationWorkspace.test.tsx](apps/web/src/features/dashboard/VideoGenerationWorkspace.test.tsx)
- [apps/web/src/features/dashboard/VideoGenerationWorkspace.tsx](apps/web/src/features/dashboard/VideoGenerationWorkspace.tsx)
- [apps/web/src/features/dashboard/VideoTranslationAgentPanel.test.tsx](apps/web/src/features/dashboard/VideoTranslationAgentPanel.test.tsx)
- [apps/web/src/features/dashboard/VideoTranslationSubtitleImport.tsx](apps/web/src/features/dashboard/VideoTranslationSubtitleImport.tsx)
- [apps/web/src/features/dashboard/VideoTranslationWorkspace.control.test.tsx](apps/web/src/features/dashboard/VideoTranslationWorkspace.control.test.tsx)
- [apps/web/src/features/dashboard/VideoTranslationWorkspace.tsx](apps/web/src/features/dashboard/VideoTranslationWorkspace.tsx)
- [apps/web/src/features/dashboard/WechatArticleWorkspace.tsx](apps/web/src/features/dashboard/WechatArticleWorkspace.tsx)
- [apps/web/src/features/dashboard/creator-session-store.tsx](apps/web/src/features/dashboard/creator-session-store.tsx)
- [apps/web/src/features/dashboard/dashboard.css](apps/web/src/features/dashboard/dashboard.css)
- [packages/protocol/src/creator-download.ts](packages/protocol/src/creator-download.ts)
- [packages/protocol/src/settings.ts](packages/protocol/src/settings.ts)
- [runtime/krillinai/internal/service/srt_timeline.go](runtime/krillinai/internal/service/srt_timeline.go)
- [runtime/krillinai/internal/service/srt_timeline_test.go](runtime/krillinai/internal/service/srt_timeline_test.go)

</details>



## Purpose and Scope

This page documents section **4.1** of the OpenCreator frontend architecture: the **Creator Workspaces UI** (`apps/web/src/features/dashboard`). This subsystem delivers the primary React-based user interface for managing creator jobs, running specialized multi-stage AI workflows (such as video translation, video download, cover generation, video generation, smart dubbing, auto-clip, Xiaohongshu posts, and WeChat articles), rendering job logs, handling real-time synchronization, and managing the workspace session state and collaboration panel.

---

## 1. Dashboard & Workspace Shell Architecture

The dashboard serves as the central hub for launching or resuming creator workspaces. Users navigate from the `DashboardPage` component (`apps/web/src/features/dashboard/DashboardPage.tsx`) into per-template workspaces via preset configurations provided by the daemon [apps/web/src/features/conversation/CreatorDashboard.test.tsx:1-180]().

The top-level view manages state through `DashboardPageView`, rendering categorized tabs (`推荐`, `视频`, `图像`, `文本`, etc.), template search boxes (`.dashboard-search`), and featured template cards (`.dashboard-featured-card`) [apps/web/src/features/dashboard/dashboard.css:1-294].

```mermaid
graph TD
    A["DashboardPage.tsx"] --> B["DashboardPageView"]
    B --> C["CreatorDashboard (Template Catalog)"]
    C --> D["Template Detail / Preview Modal"]
    D --> E["Create Job API Call /creator/jobs"]
    E --> F["Per-Template Workspace Router"]
    
    F --> G["VideoTranslationWorkspace"]
    F --> H["VideoDownloadWorkspace"]
    F --> I["VideoGenerationWorkspace"]
    F --> J["CoverGeneratorWorkspace"]
    F --> K["SmartDubbingWorkspace"]
    F --> L["AutoClipWorkspace"]
    F --> M["XiaohongshuPostWorkspace"]
    F --> N["WechatArticleWorkspace"]

    subgraph "Session & Collaboration Layer"
    O["CreatorSessionProvider"] --> F
    P["CreatorCollaborationPanel"] --> F
    end

    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style F fill:#f9f9f9,stroke:#333,stroke-width:2px
    style O fill:#f9f9f9,stroke:#333,stroke-width:2px
```

*Sources: `apps/web/src/features/dashboard/DashboardPage.test.tsx`, `apps/web/src/features/conversation/CreatorDashboard.test.tsx`, `apps/web/src/features/dashboard/dashboard.css`*

---

## 2. Per-Template Workspaces

Every creator template has a dedicated React component workspace wrapper that interfaces with the session store and runs specific stages.

### 2.1 Video Translation Workspace (`VideoTranslationWorkspace.tsx`)
*   **Purpose:** Manages automated subtitle generation, alignment, translation, and video re-encoding (horizontal/vertical export modes).
*   **Key Features:** Bilingual subtitle editing, real-time subtitle block inspection (`VideoTranslationSubtitleImport.tsx`), stage execution control (`VideoTranslationWorkspace.control.test.tsx`), and inline agent panel (`VideoTranslationAgentPanel.test.tsx`).

### 2.2 Video Download Workspace (`VideoDownloadWorkspace.tsx`)
*   **Purpose:** Probes streaming or video URLs, fetches media metadata via yt-dlp adapters, and downloads streams in selected qualities/formats.
*   **Key Features:** Option selector for resolution/formats, live download progress reporting, and asset previewing.

### 2.3 Video Generation Workspace (`VideoGenerationWorkspace.tsx`)
*   **Purpose:** Interfaces with text-to-video providers like Seedance, Kling, and Veo [apps/web/src/features/video-generation/VideoGenerationWorkspace.tsx:1-160]().
*   **Key Features:** Prompt builder, model version and resolution dropdowns (`1280x720`, `720x1280`, `1024x1024`), reference image upload, task cancel/resume triggers, and version navigation (`CreatorResultVersionMenu.js`) [apps/web/src/features/video-generation/VideoGenerationWorkspace.test.tsx:1-203]().

### 2.4 Cover Generator Workspace (`CoverGeneratorWorkspace.tsx`)
*   **Purpose:** Generates platform-optimized thumbnails and channel art.
*   **Key Features:** Aspect ratio tuning (`16:9`, `1:1`, `9:16`), headline/subheadline text input, style prompt configuration, source frame extraction from YouTube thumbnails, and multi-candidate selection.

### 2.5 Smart Dubbing Workspace (`SmartDubbingWorkspace.tsx`)
*   **Purpose:** Converts text or scripts into speech using multi-provider TTS engines.
*   **Key Features:** Voice style selectors, speed adjustments, output format choices (`mp3`), and audio asset regeneration.

### 2.6 Auto-Clip Workspace (`AutoClipWorkspace.tsx`)
*   **Purpose:** Automatically slices long-form video or audio into viral shorts or highlight segments [apps/web/src/features/dashboard/AutoClipWorkspace.tsx:1-167]().
*   **Key Features:** Genre selection (`podcast`, `interview`, `tutorial`), focus heuristics (`viral`, `knowledge`, `balanced`), candidate review list/grid views, and individual clip export controls.

### 2.7 Xiaohongshu & WeChat Article Workspaces (`XiaohongshuPostWorkspace.tsx`, `WechatArticleWorkspace.tsx`)
*   **Purpose:** Text-based generation pipelines tailored to social media platforms.
*   **Key Features:** Topic/audience/style configuration, structured outline generation, emoji/hashtag injection, and multi-version markdown previewing.

```mermaid
classDiagram
    class CreatorWebService {
        +createJob(request)
        +getJob(jobId)
        +applyAction(jobId, request)
        +openArtifact(jobId, artifactId)
        +runAgentTurn(jobId, request)
    }

    class CreatorSessionContext {
        +CreatorJob job
        +CreatorAgentSession agentSession
        +CreatorAgentTurn[] turns
        +CreatorAgentItem[] items
        +CreatorAgentApproval[] approvals
        +runAgentTurn(content, sandbox)
        +steerAgentTurn(content)
        +clearError()
    }

    class VideoGenerationWorkspace {
        -string prompt
        -VideoGenerationProvider provider
        -VideoGenerationSize size
        +render()
    }

    class AutoClipWorkspace {
        -ClipCandidate[] candidates
        -AutoClipResultView resultView
        +render()
    }

    class CoverGeneratorWorkspace {
        -CoverRatio ratio
        -CoverCandidateCount candidateCount
        +render()
    }

    CreatorSessionContext --> CreatorWebService : "Dispatches actions & mutations"
    VideoGenerationWorkspace --> CreatorSessionContext : "Consumes session state"
    AutoClipWorkspace --> CreatorSessionContext : "Consumes session state"
    CoverGeneratorWorkspace --> CreatorSessionContext : "Consumes session state"
```

*Sources: `apps/web/src/features/dashboard/AutoClipWorkspace.tsx`, `apps/web/src/features/dashboard/VideoGenerationWorkspace.tsx`, `apps/web/src/features/dashboard/CoverGeneratorWorkspace.tsx`*

---

## 3. Collaboration Panel & Session Store

Real-time workspace collaboration and agent interaction are managed by `CreatorCollaborationPanel` (`apps/web/src/features/dashboard/CreatorCollaborationPanel.tsx`) and backed by the `CreatorSessionProvider` (`creator-session-store.tsx`).

### 3.1 Collaboration Panel Architecture
The collaboration panel (`.creator-collaboration-panel`) anchors the right-hand side of active workspaces, displaying:
1.  **Context Summary & Step Status:** Current task execution state and stage progress [apps/web/src/features/dashboard/CreatorCollaborationPanel.tsx:83-146].
2.  **Conversational Agent Timeline:** Merges user prompts, assistant replies (`CollaborationMessage`), stage transitions, and sync events into a unified chronological stream.
3.  **Agent Tool Execution & Permissions:** Manages tool execution approval prompts and sandbox level selection (`full-access` vs. `workspace-write`) via `ToolAgentComposer.tsx`.

### 3.2 Session Store Data Flow
`creator-session-store.tsx` maintains reactive synchronization between the local React component tree and the backend Daemon Creator API:
*   Polls or listens to Server-Sent Events (SSE) for job revision updates, stage runs, artifact generation, and agent turns.
*   Exposes helpers like `runAgentTurn` and `steerAgentTurn` to inject human-in-the-loop steering into active generation pipelines.

```mermaid
sequenceDiagram
    participant User as React User
    participant Workspace as Workspace Component
    participant Store as CreatorSessionStore
    participant Daemon as Fastify Daemon /creator/jobs/:id

    User->>Workspace: Enter Prompt / Click Run Stage
    Workspace->>Store: applyAction() / runAgentTurn()
    Store->>Daemon: POST /action or POST /turns
    Daemon-->>Store: Updated CreatorJob + Receipt (SSE / HTTP 200)
    Store-->>Workspace: Re-renders with new Job revision & artifacts
    Workspace->>User: Displays progress / rendered artifacts / preview
```

*Sources: `apps/web/src/features/dashboard/CreatorCollaborationPanel.tsx`, `apps/web/src/features/dashboard/creator-session-store.tsx`*

---

## 4. Summary

The Creator Workspaces UI unifies diverse AI generation tasks under a consistent operational model. By combining strict state typing (`@opencreator/protocol`), robust workspace shells, and real-time session synchronization, it provides a seamless authoring experience across local and remote daemon backends.

*Sources: `apps/web/src/features/dashboard/DashboardPage.test.tsx`, `apps/web/src/features/conversation/CreatorDashboard.test.tsx`, `apps/web/src/features/dashboard/DashboardPage.tsx`*

---

# Page: Projects Library & Styling

# Projects Library & Receipts Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/test/integration/creator-artifact-versions.test.ts](apps/daemon/test/integration/creator-artifact-versions.test.ts)
- [apps/web/src/features/dashboard/CoverGeneratorWorkspace.test.tsx](apps/web/src/features/dashboard/CoverGeneratorWorkspace.test.tsx)
- [apps/web/src/features/dashboard/CreatorArtifactDetails.test.tsx](apps/web/src/features/dashboard/CreatorArtifactDetails.test.tsx)
- [apps/web/src/features/dashboard/CreatorArtifactDetails.tsx](apps/web/src/features/dashboard/CreatorArtifactDetails.tsx)
- [apps/web/src/features/dashboard/CreatorResultVersionMenu.tsx](apps/web/src/features/dashboard/CreatorResultVersionMenu.tsx)
- [apps/web/src/features/projects/ProjectsPage.test.tsx](apps/web/src/features/projects/ProjectsPage.test.tsx)
- [apps/web/src/features/projects/ProjectsPage.tsx](apps/web/src/features/projects/ProjectsPage.tsx)
- [apps/web/src/features/projects/projects-page.css](apps/web/src/features/projects/projects-page.css)
- [apps/web/src/styles/app.css](apps/web/src/styles/app.css)

</details>



## Purpose and Scope

This page covers the technical implementation of the `ProjectsPage` component, its project library filtering heuristics, cover resolution pipeline, and batch delete management within the React web UI (`apps/web`) [apps/web/src/features/projects/ProjectsPage.tsx:43-51](). It also details the global CSS architecture defined in `apps/web/src/styles/app.css` [apps/web/src/styles/app.css:1-3] and feature-specific stylesheets like `apps/web/src/features/projects/projects-page.css` [apps/web/src/features/projects/projects-page.css:1-6].

---

## 1. Projects Library Architecture (`ProjectsPage`)

The `ProjectsPage` component serves as the central landing and recent-project library for OpenCreator. It receives a list of raw creator jobs (`CreatorJob[]`) and workspace contexts (`OpenCreatorProject[]`), projects them into user-facing creator project structures, and provides reactive filtering, searching, and batch management [apps/web/src/features/projects/ProjectsPage.tsx:43-71]().

### Filtering Heuristics & Data Derivation

Projects are filtered through a multi-stage pipeline:
1. **Meaningful Job Filter**: `isMeaningfulCreatorJob` filters out empty or transient jobs [apps/web/src/features/projects/ProjectsPage.tsx:67]().
2. **Category Mapping**: Projects are categorized into strict functional groups (`'全部'`, `'视频创作'`, `'图像设计'`, `'文案创作'`) [apps/web/src/features/projects/ProjectsPage.tsx:18-37]().
3. **Query Sanitization**: Search queries are normalized via `.trim().toLocaleLowerCase()` and matched against the project title, project type, workspace name, and source URLs [apps/web/src/features/projects/ProjectsPage.tsx:64-79]().
4. **Sorting**: Projects are ordered by their `updatedAt` timestamp in descending order [apps/web/src/features/projects/ProjectsPage.tsx:80]().

```mermaid
graph TD
  A["CreatorJob[] input"] --> B["isMeaningfulCreatorJob"]
  B --> C["createCreatorProject()"]
  C --> D["Category Filter [all | video | image | copy]"]
  D --> E["Query Normalization & Substring Search"]
  E --> F["Sort by updatedAt DESC"]
  F --> G["visibleProjects Rendered Grid"]

  subName1["ProjectsPage component"] --> A
  subName2["visibleProjects useMemo"] --> G

  Sources: apps/web/src/features/projects/ProjectsPage.tsx:43-81
```
*Sources: [apps/web/src/features/projects/ProjectsPage.tsx:43-81]()*

---

## 2. Cover Resolution & Thumbnail Heuristics

Project cards display rich thumbnails derived using a hierarchical fallback strategy. 

```mermaid
graph TD
  A["Project Entity / CreatorJob"] --> B{"Has Platform URL? (YouTube/Bilibili)"}
  B -- "Yes" --> C["youtubeThumbnailUrls() Parser"]
  C --> D{"Thumbnail Reachable?"}
  D -- "Yes" --> E["Platform MaxRes/HQ Thumbnail URL"]
  D -- "No" --> F["Authenticated Runtime Cover (openProjectCover)"]
  B -- "No" --> G{"Generated Video / Image Artifact?"}
  G -- "Yes" --> H["Blob Object URL via service.openProjectCover()"]
  G -- "No" --> I["Static Template Fallback Cover Asset"]

  subEntity1["youtubeThumbnailUrls"] --> C
  subEntity2["ProjectsPage render"] --> E
  subEntity3["CreatorWebService.openProjectCover"] --> H

  Sources: apps/web/src/features/projects/ProjectsPage.tsx:20-41, apps/web/src/features/projects/ProjectsPage.test.tsx:70-142
```
*Sources: [apps/web/src/features/projects/ProjectsPage.tsx:20-41](), [apps/web/src/features/projects/ProjectsPage.test.tsx:70-142]()*

1. **Platform Thumbnails**: URLs matching YouTube patterns invoke `youtubeThumbnailUrls` to extract video IDs and target standard max-resolution endpoints (`i.ytimg.com`) [apps/web/src/features/projects/ProjectsPage.test.tsx:70-77]().
2. **Authenticated Runtime Covers**: If platform thumbnails fail or are unavailable, the UI falls back to requesting frames via `service.openProjectCover(job.id)` [apps/web/src/features/projects/ProjectsPage.test.tsx:115-136]().
3. **Template Fallbacks**: Static default covers (`/dashboard/templates/` assets) are used when no dynamic media exists [apps/web/src/features/projects/ProjectsPage.test.tsx:79-95]().

*Sources: [apps/web/src/features/projects/ProjectsPage.tsx:20-41](), [apps/web/src/features/projects/ProjectsPage.test.tsx:70-142]()*

---

## 3. Batch Operations & Deletion Management

When managing multiple projects, `ProjectsPage` toggles into batch mode, exposing multi-selection checkboxes and batch action headers [apps/web/src/features/projects/ProjectsPage.tsx:55-112]().

- **Selection State**: Maintained via `selectedProjectIds` (`Set<string>`), automatically pruned when underlying projects change via `useEffect` [apps/web/src/features/projects/ProjectsPage.tsx:58, 87-93]().
- **Deletion Workflow**: Users can trigger deletions with options to purge associated files on disk (`deleteProjectFiles`) [apps/web/src/features/projects/ProjectsPage.tsx:60](). `batchDeleting` locks interaction states across selection toggles [apps/web/src/features/projects/ProjectsPage.tsx:62, 96]().

*Sources: [apps/web/src/features/projects/ProjectsPage.tsx:55-112]()*

---

## 4. CSS Architecture & Styling System

The OpenCreator web interface utilizes a cascading token-driven CSS architecture.

### Global Tokens & Layout Shell (`styles/app.css`)
- **Tokens Import**: Imports `./tokens.css` to define design system variables (colors, fonts, border radii, spacings) [apps/web/src/styles/app.css:1]().
- **Scrollbar Customization**: Custom thin scrollbars and active mixins (`.is-scrollbar-active`) [apps/web/src/styles/app.css:3-36]().
- **App Shell & Drag Regions**: Integrates Electron title bar drag regions (`.desktop-titlebar-drag-region`) when running inside the desktop host wrapper [apps/web/src/styles/app.css:55-69]().
- **Dashboard Grid System**: Defines multi-pane dashboard layout grids (`.dashboard-shell`) with columns sized for flexible creator workflows [apps/web/src/styles/app.css:168-176]().

*Sources: [apps/web/src/styles/app.css:1-176]()*

### Feature-Specific Styles (`projects-page.css`)
- **Scroller & Container**: Scoped overflow containers (`.projects-page`) with centered responsive inner constraints (`.projects-page-inner`) [apps/web/src/features/projects/projects-page.css:1-12]().
- **Category Tabs**: Grid-based tab layouts with interactive focus states (`.projects-category-tabs`) [apps/web/src/features/projects/projects-page.css:41-74]().
- **Card Grid**: 4-column responsive card layouts (`.projects-card-grid`, `.project-card`) handling hover transforms and selection states [apps/web/src/features/projects/projects-page.css:189-212, 309-311]().

*Sources: [apps/web/src/features/projects/projects-page.css:1-314]()*

---

# Page: Settings, Connections & Runtime Components UI

# Settings, Connections & Runtime Components UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/skills/oc-deploy/agents/openai.yaml](.codex/skills/oc-deploy/agents/openai.yaml)
- [apps/daemon/src/api/routes.creator-services.ts](apps/daemon/src/api/routes.creator-services.ts)
- [apps/daemon/src/api/routes.settings.ts](apps/daemon/src/api/routes.settings.ts)
- [apps/daemon/test/integration/creator-services-api.test.ts](apps/daemon/test/integration/creator-services-api.test.ts)
- [apps/daemon/test/unit/opencreator-settings-routes.test.ts](apps/daemon/test/unit/opencreator-settings-routes.test.ts)
- [apps/web/src/features/settings/CreatorServicesSettingsView.test.tsx](apps/web/src/features/settings/CreatorServicesSettingsView.test.tsx)
- [apps/web/src/features/settings/CreatorServicesSettingsView.tsx](apps/web/src/features/settings/CreatorServicesSettingsView.tsx)
- [apps/web/src/features/settings/RuntimeComponentsSettingsView.test.tsx](apps/web/src/features/settings/RuntimeComponentsSettingsView.test.tsx)
- [apps/web/src/features/settings/RuntimeComponentsSettingsView.tsx](apps/web/src/features/settings/RuntimeComponentsSettingsView.tsx)
- [apps/web/src/features/settings/creator-services-settings.css](apps/web/src/features/settings/creator-services-settings.css)
- [apps/web/src/i18n/language.test.ts](apps/web/src/i18n/language.test.ts)
- [apps/web/src/i18n/language.ts](apps/web/src/i18n/language.ts)
- [apps/web/src/services/connection-service.ts](apps/web/src/services/connection-service.ts)
- [packages/config/src/index.test.ts](packages/config/src/index.test.ts)
- [packages/config/src/index.ts](packages/config/src/index.ts)

</details>



This page documents the technical implementation of OpenCreator's settings, connection management, AI service configuration, and runtime component update views. It covers the React UI components, Fastify backend route handlers, client-side connection services, and backend configuration persistence models.

---

## 1. AI Service Provider & Creator Services Settings UI

The creator services configuration interface allows users to manage API endpoints, models, and credentials for text generation (LLMs), speech transcription, text-to-speech (TTS), image generation, and video generation. 

The primary React component rendering this interface is `CreatorServicesSettingsView` (`apps/web/src/features/settings/CreatorServicesSettingsView.tsx`), styled via `apps/web/src/features/settings/creator-services-settings.css` (`apps/web/src/features/settings/creator-services-settings.css`). It communicates with the Fastify daemon through the `/creator-services/config` and `/creator-services/capabilities` endpoints implemented in `apps/daemon/src/api/routes.creator-services.ts` (`apps/daemon/src/api/routes.creator-services.ts`).

### Creator Services Data Flow

```mermaid
graph TD
  UI["CreatorServicesSettingsView"] -->|"GET/PATCH /creator-services/config"| Routes["registerCreatorServicesRoutes"]
  Routes -->|"parseCreatorServicesConfig()"| Store["CreatorServicesConfigStore"]
  Store -->|"retainCreatorServicesCredentials()"| Persistence["Encrypted Credentials / Config Store"]
  UI -->|"getCodexProvider / updateCodexProvider"| Connection["ConnectionService"]
```
*Sources: `apps/web/src/features/settings/CreatorServicesSettingsView.tsx`, `apps/daemon/src/api/routes.creator-services.ts`, `apps/web/src/services/connection-service.ts`*

### Configuration Persistence & Credential Masking
When configuration is read via `GET /creator-services/config`, secret fields (such as `apiKey`) are stripped or masked by `presentCreatorServicesConfig()` [apps/daemon/src/api/routes.creator-services.ts:33-39](). When saving via `PATCH /creator-services/config`, `retainCreatorServicesCredentials()` merges incoming updates with existing stored secrets if blank fields are submitted [apps/daemon/src/api/routes.creator-services.ts:54-55]().

---

## 2. Connection Service & Codex Integration

The `ConnectionService` (`apps/web/src/services/connection-service.ts`) monitors daemon health, manages Codex model registries, and handles authentication states.

```mermaid
graph TD
  Conn["createConnectionService"] -->|"GET /healthz"| Health["Daemon Health Check"]
  Conn -->|"GET /codex/status"| Status["CodexStatusResponse"]
  Conn -->|"GET /codex/provider"| Provider["CodexProviderConfig"]
  Conn -->|"PATCH /codex/provider"| Update["CodexProviderConfigUpdateRequest"]
  Conn -->|"GET /codex/models"| Models["CodexModelListResponse"]
```
*Sources: `apps/web/src/services/connection-service.ts`*

### Connection States
`ConnectionService.check()` evaluates daemon availability and returns a `ConnectionState` discriminated union:
* `disconnected`: Daemon is unreachable or threw a transport error.
* `connected`: Daemon returned healthy responses and valid Codex status (`CodexStatusResponse`).
* `invalid_token`: Daemon returned HTTP 401 or 403 status codes indicating bearer token validation failure.

---

## 3. Runtime Component Update Views

Runtime components (such as the nightly `yt-dlp` binary or bundled execution runtimes) are supervised via `RuntimeComponentsSettingsView` (`apps/web/src/features/settings/RuntimeComponentsSettingsView.tsx`).

```mermaid
graph TD
  View["RuntimeComponentsSettingsView"] -->|"controller.checkYtDlpUpdate()"| Ctrl["RuntimeDependenciesController"]
  Ctrl -->|"Fetch Update Status"| Daemon["Daemon Runtime API"]
  View -->|"controller.updateYtDlp()"| Update["Download & Verify Package"]
```
*Sources: `apps/web/src/features/settings/RuntimeComponentsSettingsView.tsx`*

The component renders version inspection metadata (current version, latest version, and installation timestamps) and supports interactive checks and fallback error handling [apps/web/src/features/settings/RuntimeComponentsSettingsView.tsx:70-148](). If update verification fails, OpenCreator logs validation errors (`creator_yt_dlp_update_verification_failed`) and retains the current stable version.

---

## 4. OpenCreator Core Settings & Path Resolution

Core product path layout and configuration parsing are managed by `@opencreator/config` (`packages/config/src/index.ts`). 

### Path Resolution Structure
`resolveOpenCreatorPaths()` calculates product directories based on environment variables (`OPENCREATOR_HOME`) and runtime channels (`production` vs `development`) [packages/config/src/index.ts:92-115]():

| Path Identifier | Default Location (`production`) | Description |
|-----------------|---------------------------------|-------------|
| `root` | `~/.opencreator` | Product root directory |
| `configFile` | `~/.opencreator/config.toml` | TOML configuration file |
| `credentialsFile` | `~/.opencreator/credentials.json` | Sensitive credential storage |
| `dataDir` | `~/.opencreator/data` | SQLite databases and thread stores |
| `codexHome` | `~/.opencreator/runtime/codex` | Codex CLI state directory |

Configuration file reads and writes are guarded by file-locking helpers (`readOpenCreatorConfig()` and `updateOpenCreatorConfig()`) to prevent race conditions across web UI processes and the Fastify daemon [packages/config/src/index.ts:117-131]().

---

## 5. Internationalization & UI Preferences

UI language preferences (`system`, `zh-CN`, `en-US`, `sv-SE`) are stored in browser local storage and resolved via `apps/web/src/i18n/language.ts` [apps/web/src/i18n/language.ts:1-14](). 

`resolveAppLanguage()` inspects user preferences and falls back to navigator language arrays if set to `system` [apps/web/src/i18n/language.ts:35-41](). When updated, `applyAppLanguage()` mutates document attributes (`document.documentElement.lang` and `dataset.locale`) to update rendering context [apps/web/src/i18n/language.ts:42-45]().

---

# Page: Host Bridge & Internationalization

# Host Bridge & Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/components/timeline/Timeline.tsx](apps/web/src/components/timeline/Timeline.tsx)
- [apps/web/src/features/conversation/CreatorDashboard.tsx](apps/web/src/features/conversation/CreatorDashboard.tsx)
- [apps/web/src/features/settings/OpenCreatorSettingsView.tsx](apps/web/src/features/settings/OpenCreatorSettingsView.tsx)
- [apps/web/src/host/bridge.ts](apps/web/src/host/bridge.ts)
- [apps/web/src/host/desktop-bridge.ts](apps/web/src/host/desktop-bridge.ts)
- [apps/web/src/i18n/LanguageProvider.tsx](apps/web/src/i18n/LanguageProvider.tsx)

</details>



## Purpose & Scope
This section covers the host abstraction layer (`apps/web/src/host/`) and internationalization subsystem (`apps/web/src/i18n/`) of OpenCreator. The host bridge abstracts differences between running as a standard web browser application and executing inside an Electron desktop shell, providing unified access to local OS operations, window management, and native notifications. The internationalization engine handles multi-language resolution (`zh-CN`, `en-US`, `sv`), preference persistence, and React context providers for localized UI components.

---

## 1. Host Bridge Architecture (Browser vs. Electron)

OpenCreator decouples UI components from host-specific capabilities by defining a standard `HostBridge` interface (`[apps/web/src/host/bridge.ts:28-49]()`). When the web application initializes, it detects whether it is running within the Electron container via window bindings (`[apps/web/src/host/desktop-bridge.ts:59-89]()`). If the `window.opencreatorDesktop` API is present, the desktop bridge implementation is injected; otherwise, the application gracefully falls back to a browser-compatible execution mode.

```mermaid
graph TD
  BrowserEnv["Browser Environment"] -->|Direct Web APIs| HostBridgeInterface["apps/web/src/host/bridge.ts:HostBridge"]
  ElectronHost["Electron Host Process"] -->|Preload IPC| DesktopApiDefinition["apps/web/src/host/desktop-bridge.ts:DesktopApi"]
  DesktopApiDefinition -->|Exposed via window| WindowBinding["window.opencreatorDesktop"]
  WindowBinding -->|Wrapped by| ReadDesktopHostBridge["apps/web/src/host/desktop-bridge.ts:readDesktopHostBridge()"]
  ReadDesktopHostBridge -->|Satisfies| HostBridgeInterface
```
*Sources: [apps/web/src/host/bridge.ts:28-49](), [apps/web/src/host/desktop-bridge.ts:8-89]()*

### Key Interface Definitions
The `HostBridge` interface exposes asynchronous methods for managing runtime connections, revealing paths in the native file explorer, triggering external URLs, and handling OS notifications (`[apps/web/src/host/bridge.ts:28-49]()`):

* `readConnectionConfig()`: Retrieves Fastify daemon endpoint parameters.
* `revealPath(path: string)`: Instructs the host to open a file or directory in the system file manager.
* `notify(message: HostNotification)`: Sends a native OS notification.
* `subscribeConnectionConfig(listener)`: Listens for daemon restart or port change events.

The desktop bridge extension (`DesktopHostBridge`) adds desktop-specific control hooks such as `reloadWorkspace()`, `workspaceReady()`, `subscribeNavigation()`, and desktop preference sync (`[apps/web/src/host/desktop-bridge.ts:8-43]()`, `[apps/web/src/host/desktop-bridge.ts:51-89]()`).

---

## 2. Host Operations & Native Interfacing

Operating system interactions are channeled through IPC wrappers defined in `desktop-bridge.ts` and mapped to `HostBridge` calls. 

### Native File & Window Integration
* **File Drag & Drop Resolution**: `resolveDroppedFilePath(file: File)` translates browser `File` objects dropped onto the dropzone into absolute local paths when running under Electron (`[apps/web/src/host/desktop-bridge.ts:35]()`).
* **Directory Selection**: `selectProjectDirectory()` invokes native directory selection dialogs (`[apps/web/src/host/desktop-bridge.ts:34]()`).
* **Window Chrome**: Supports integrated title bars, custom traffic light button insets on macOS, and window control metrics (`[apps/web/src/host/bridge.ts:22-26](), [apps/web/src/host/desktop-bridge.ts:10-14]()`).

```mermaid
graph TD
  ReactComponent["React UI Component"] -->|Invokes Method| HostBridgeCall["HostBridge.revealPath()"]
  HostBridgeCall -->|Electron Mode| DesktopBridgeImpl["apps/web/src/host/desktop-bridge.ts:readDesktopHostBridge()"]
  DesktopBridgeImpl -->|IPC Message| ElectronPreload["Electron Preload Script"]
  ElectronPreload -->|Main Process IPC| ElectronMain["Electron Main Process"]
  ElectronMain -->|Node.js shell/fs| OSFilesystem["Operating System Shell"]
```
*Sources: [apps/web/src/host/bridge.ts:28-49](), [apps/web/src/host/desktop-bridge.ts:59-89]()*

---

## 3. Internationalization (i18n) & Language Resolution

The internationalization layer manages UI translation dictionaries and language preference persistence across user sessions.

### `LanguageProvider` & Context
The `LanguageProvider` component wraps the React component tree, establishing translation contexts via `useAppLanguage()` (`[apps/web/src/i18n/LanguageProvider.tsx:1-17]()`). It ingests static dictionaries containing keys for navigation, settings, dashboard items, and creator services (`[apps/web/src/i18n/LanguageProvider.tsx:19-100]()`).

```mermaid
graph TD
  UserLanguagePref["User Preference Store"] -->|Read Language| ReadLangPref["apps/web/src/i18n/language.ts:readLanguagePreference()"]
  ReadLangPref -->|Resolve Locale| ResolveLang["apps/web/src/i18n/language.ts:resolveAppLanguage()"]
  ResolveLang -->|Initialize State| LanguageProvider["apps/web/src/i18n/LanguageProvider.tsx:LanguageProvider"]
  LanguageProvider -->|Provide Context| UseAppLanguage["apps/web/src/i18n/LanguageProvider.tsx:useAppLanguage()"]
  UseAppLanguage -->|Translate Keys| MessageDictionary["apps/web/src/i18n/LanguageProvider.tsx:messages"]
```
*Sources: [apps/web/src/i18n/LanguageProvider.tsx:1-100]()*

### Language Resolution Logic
Language resolution follows a strict priority chain:
1. **Explicit User Preference**: Stored local configuration (e.g., `zh-CN`, `en-US`, `sv`) (`[apps/web/src/i18n/LanguageProvider.tsx:10-17]()`).
2. **System Environment Fallback**: Browser navigator language or Electron host locale.
3. **Default Fallback**: Defaults to `zh-CN` or `en-US` depending on build configuration.

Translation lookup functions replace template parameters (e.g., `{{version}}`, `{{title}}`) dynamically within strings such as update notices (`[apps/web/src/i18n/LanguageProvider.tsx:118]`) and skill execution prompts (`[apps/web/src/i18n/LanguageProvider.tsx:136]()`).

---

# Page: Desktop Application (apps/desktop)

# Desktop Application (apps/desktop)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/e2e/creator-packaged-app.spec.ts](apps/desktop/e2e/creator-packaged-app.spec.ts)
- [apps/desktop/e2e/desktop.spec.ts](apps/desktop/e2e/desktop.spec.ts)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/desktop/src/main/main.ts](apps/desktop/src/main/main.ts)
- [apps/desktop/src/main/settings-store.ts](apps/desktop/src/main/settings-store.ts)
- [apps/desktop/src/main/telemetry.ts](apps/desktop/src/main/telemetry.ts)
- [apps/desktop/src/shared/types.ts](apps/desktop/src/shared/types.ts)
- [apps/desktop/test/settings-store.test.ts](apps/desktop/test/settings-store.test.ts)
- [apps/desktop/test/telemetry.test.ts](apps/desktop/test/telemetry.test.ts)
- [apps/web/src/features/settings/OpenCreatorSettingsView.test.tsx](apps/web/src/features/settings/OpenCreatorSettingsView.test.tsx)

</details>



## Purpose and Scope

The `apps/desktop` package serves as the Electron host wrapper for OpenCreator. It coordinates the lifecycle of the desktop window [apps/desktop/src/main/main.ts:162-171](), manages single-instance guarantees [apps/desktop/src/main/main.ts:59-62](), supervises the local Fastify daemon backend [apps/desktop/src/main/main.ts:116](), persists user configurations [apps/desktop/src/main/settings-store.ts:31-68](), records privacy-preserving desktop telemetry [apps/desktop/src/main/telemetry.ts:33-152](), and implements build/packaging pipelines via `electron-builder` [apps/desktop/package.json:23-26](). 

As a parent documentation page, this section offers a high-level summary of the Electron host architecture. For detailed technical specifications, refer to the child pages:
- [Electron Main Process & IPC](#5.1) — Covers `main.ts` window/tray lifecycle, settings store, telemetry, bootstrap state, `opencreator-app://` protocol handling, daemon supervision, and IPC security.
- [Packaging & Bundled Runtimes](#5.2) — Covers `electron-builder` configurations, runtime staging scripts (`prepare-daemon`, `prepare-creator-runtime`), bundling `ffmpeg`, `yt-dlp`, and Codex CLI, along with package verification and code signing.

---

## Desktop Host Architecture & Initialization

The desktop runtime sequence is initiated in `apps/desktop/src/main/main.ts` [apps/desktop/src/main/main.ts:71]() immediately after acquiring the single-instance lock [apps/desktop/src/main/main.ts:59](). It establishes core paths via `@opencreator/config` [apps/desktop/src/main/main.ts:106](), initializes the configuration persistence layer (`SettingsStore`) [apps/desktop/src/main/main.ts:115](), and coordinates system services.

```mermaid
graph TD
    A["app.whenReady()"] --> B["createSettingsStore()"]
    B --> C["DaemonManager"]
    B --> D["BootstrapController"]
    C --> E["Fastify Daemon (apps/daemon)"]
    D --> F["Codex CLI / Runtime Staging"]
    D --> G["WindowManager"]
    G --> H["React SPA (apps/web)"]
```
*Sources: [apps/desktop/src/main/main.ts:71-205](), [apps/desktop/src/main/settings-store.ts:31-68]()*

---

## Sub-Topics and Child Links

### 5.1 Electron Main Process & IPC

The main process coordinates native window state, system tray behaviors, and secure Inter-Process Communication (IPC). The bootstrapping engine (`BootstrapController`) tracks startup phases from initial IDLE state through Codex resolution, daemon startup, and runtime probing [apps/desktop/src/shared/types.ts:1-9](). Renderer processes interact with the host safely via a preload bridge [apps/desktop/package.json:15]() implementing the `DesktopApi` contract [apps/desktop/src/shared/types.ts:99-126]().

For detailed implementation patterns, state machine transitions, protocol registration (`opencreator-app://`), and security hardening, see [Electron Main Process & IPC](#5.1).

Sources:
- [apps/desktop/src/main/main.ts:1-569]()
- [apps/desktop/src/main/settings-store.ts:1-153]()
- [apps/desktop/src/main/telemetry.ts:1-280]()
- [apps/desktop/src/shared/types.ts:1-150]()

---

### 5.2 Packaging & Bundled Runtimes

The packaging subsystem builds and packages OpenCreator for production distribution across macOS, Windows, and Linux. Scripts defined in `apps/desktop/package.json` [apps/desktop/package.json:9-35]() orchestrate dependency staging (`prepare:daemon`, `prepare:codex-runtime`, `prepare:creator-runtime`, `prepare:stickman-runtime`), asset bundling (`ffmpeg`, `ffprobe`, `yt-dlp`, and headless Chrome for Remotion animations), and release packaging via `electron-builder`.

For detailed specifications on packaging scripts, ASAR bundling, environment digestion, and code signing, see [Packaging & Bundled Runtimes](#5.2).

Sources:
- [apps/desktop/package.json:1-54]()
- [apps/desktop/e2e/creator-packaged-app.spec.ts:1-1307]()
- [apps/desktop/e2e/desktop.spec.ts:1-1439]()

---

# Page: Electron Main Process & IPC

# Electron Main Process & IPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/e2e/creator-packaged-app.spec.ts](apps/desktop/e2e/creator-packaged-app.spec.ts)
- [apps/desktop/e2e/desktop.spec.ts](apps/desktop/e2e/desktop.spec.ts)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/desktop/src/main/main.ts](apps/desktop/src/main/main.ts)
- [apps/desktop/src/main/settings-store.ts](apps/desktop/src/main/settings-store.ts)
- [apps/desktop/src/main/telemetry.ts](apps/desktop/src/main/telemetry.ts)
- [apps/desktop/src/shared/types.ts](apps/desktop/src/shared/types.ts)
- [apps/desktop/test/settings-store.test.ts](apps/desktop/test/settings-store.test.ts)
- [apps/desktop/test/telemetry.test.ts](apps/desktop/test/telemetry.test.ts)
- [apps/web/src/features/settings/OpenCreatorSettingsView.test.tsx](apps/web/src/features/settings/OpenCreatorSettingsView.test.tsx)

</details>



## Purpose and Scope
This document covers the technical architecture and implementation details of the Electron desktop host's main process in OpenCreator (`@opencreator/desktop`). It details the window and tray lifecycle management, atomic settings persistence, anonymous usage telemetry, custom protocol handling (`opencreator-app://`), daemon supervision, and IPC security barriers. 

Sources: `apps/desktop/package.json` [apps/desktop/package.json:1-54](), `apps/desktop/src/main/main.ts` [apps/desktop/src/main/main.ts:1-70]()

---

## 1. Main Process Lifecycle & Window/Tray Management
The Electron main process serves as the entry point for the desktop application, initialized in `apps/desktop/src/main/main.ts`. Upon launch, it enforces a single-instance lock via `app.requestSingleInstanceLock()`. If another instance attempts to start, it quits the incoming process and focuses the existing window or queues pending deep-link navigation routes.

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["app.requestSingleInstanceLock()"] --> B["launchDesktop()"]
        B --> C["BootstrapController"]
        B --> D["DaemonManager"]
        B --> E["WindowManager"]
        B --> F["TrayManager"]
        C -->|probe & start| D
        E -->|loadWorkspace| G["BrowserWindow"]
    end
    subnl["Natural Language Space"]
        SingleInstance["Single Instance Enforcement"] --> Lifecycle["Main Process Lifecycle"]
        Lifecycle --> WindowMgmt["Window & Tray Supervision"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
Sources: `apps/desktop/src/main/main.ts` [apps/desktop/src/main/main.ts:59-171]()

The lifecycle encompasses:
- **Single Instance Handling**: Manages `second-instance` and `open-url` events to parse deep links or argv tokens and push routes to active browser windows [apps/desktop/src/main/main.ts:93-100]().
- **Path Resolution**: Sets up secure user data paths and logs directories using `@opencreator/config` path resolvers [apps/desktop/src/main/main.ts:106-114]().
- **Subsystem Orchestration**: Instantiates `BootstrapController`, `DaemonManager`, `TrayManager`, and `WindowManager` after `app.whenReady()` resolves [apps/desktop/src/main/main.ts:102-171]().

Sources: `apps/desktop/src/main/main.ts` [apps/desktop/src/main/main.ts:71-205]()

---

## 2. Configuration & Settings Store
Desktop preferences and runtime configurations are managed by `createSettingsStore` in `apps/desktop/src/main/settings-store.ts`. The store provides an atomic interface to read and update user options, synchronizing directly with the TOML configuration persistence layer provided by `@opencreator/config`.

```mermaid
graph TD
    subcode["Code Entity Space"]
        S["createSettingsStore()"] --> R["settings.read()"]
        S --> U["settings.update(patch)"]
        U --> N["normalizeSettings()"]
        N --> P["fileSettingsPersistence.update()"]
        P --> CFG["@opencreator/config"]
    end
    subnl["Natural Language Space"]
        Init["Store Initialization & Defaults"] --> ReadWrite["Read/Write Settings Operations"]
        ReadWrite --> Persistence["Atomic TOML Persistence"]
    end

    style S fill:none,stroke:#000,stroke-width:1px
    style R fill:none,stroke:#000,stroke-width:1px
    style U fill:none,stroke:#000,stroke-width:1px
    style N fill:none,stroke:#000,stroke-width:1px
    style P fill:none,stroke:#000,stroke-width:1px
    style CFG fill:none,stroke:#000,stroke-width:1px
```
Sources: `apps/desktop/src/main/settings-store.ts` [apps/desktop/src/main/settings-store.ts:31-68]()

Key default settings include:
- `closeBehavior`: Defaulting to `'hide'` (minimizing to tray) or `'quit'` [apps/desktop/src/main/settings-store.ts:11-15]().
- `notificationsEnabled`: Boolean toggle for native desktop notifications.
- `telemetryEnabled`: Boolean toggle for anonymous desktop usage analytics.

If the underlying TOML configuration file is corrupt or missing, `createSettingsStore` gracefully falls back to default settings and initializes the persistence schema [apps/desktop/src/main/settings-store.ts:70-98]().

Sources: `apps/desktop/src/main/settings-store.ts` [apps/desktop/src/main/settings-store.ts:1-153](), `apps/desktop/test/settings-store.test.ts` [apps/desktop/test/settings-store.test.ts:1-102]()

---

## 3. Telemetry & Anonymous Usage Tracking
Usage tracking is managed by `startDesktopTelemetry` in `apps/desktop/src/main/telemetry.ts`. It collects strictly anonymous usage metadata on daily active minutes and launch frequencies without logging user content, conversations, or file paths.

```mermaid
graph TD
    subcode["Code Entity Space"]
        T["startDesktopTelemetry()"] --> I["installId()"]
        I --> S["createTelemetryStore()"]
        S --> R["recordLaunch()"]
        S --> A["incrementActiveMinute()"]
        T --> E["sendReports()"]
        E --> F["fetchImpl()"]
    end
    subnl["Natural Language Space"]
        TelemetryInit["Telemetry Controller Startup"] --> IDGen["Install ID Generation"]
        IDGen --> Metrics["Daily Counter Updates"]
        Metrics --> Reporting["Periodic HTTP Dispatch"]
    end

    style T fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
    style S fill:none,stroke:#000,stroke-width:1px
    style R fill:none,stroke:#000,stroke-width:1px
    style A fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
Sources: `apps/desktop/src/main/telemetry.ts` [apps/desktop/src/main/telemetry.ts:33-152]()

- **Payload Structure**: Reports include `install_id` (a UUID stored in settings), `usage_date`, `launch_count`, `active_minutes`, `app_version`, `operating_system`, and `architecture` [apps/desktop/src/main/telemetry.ts:73-90]().
- **Endpoint Security**: `resolveTelemetryEndpoint` enforces that telemetry is sent exclusively over `https:` (or `http:` for local development hosts like `127.0.0.1` or `localhost`) [apps/desktop/src/main/telemetry.ts:154-170]().

Sources: `apps/desktop/src/main/telemetry.ts` [apps/desktop/src/main/telemetry.ts:1-280](), `apps/desktop/test/telemetry.test.ts` [apps/desktop/test/telemetry.test.ts:1-201]()

---

## 4. Custom Protocol & Bootstrap State
OpenCreator registers the `opencreator-app://` custom protocol handler during main process startup to support deep linking and secure internal resource loading [apps/desktop/src/main/main.ts:46](). 

- **Privileged Schemes**: Handled via `registerPrivilegedSchemes()` to ensure proper CORS and streaming capabilities within the renderer [apps/desktop/src/main/main.ts:46]().
- **Bootstrap State Phases**: The `BootstrapController` tracks multi-stage startup transitions (`idle`, `resolving_codex`, `starting_daemon`, `probing_codex`, `starting_runtime`, `ready`, `failed`) defined in `DesktopBootstrapState` [apps/desktop/src/shared/types.ts:1-44]().
- **Bridge Exposure**: The preload script securely exposes a subset of methods via `contextBridge` under `window.opencreatorDesktop` (`readBootstrapState`, `retryBootstrap`, `readConnectionConfig`, etc.) [apps/desktop/src/shared/types.ts:99-126]().

Sources: `apps/desktop/src/main/main.ts` [apps/desktop/src/main/main.ts:46-57](), `apps/desktop/src/shared/types.ts` [apps/desktop/src/shared/types.ts:1-126]()

---

## 5. Daemon Supervision & IPC Security
The desktop host manages the lifecycle of the underlying Fastify backend daemon via `DaemonManager` [apps/desktop/src/main/main.ts:116](). 

- **Supervision & Restart**: Monitors daemon child processes, handling unexpected exits, port allocations, and runtime health probes.
- **IPC Security Boundaries**:
  - **Context Isolation**: Enabled by default; the renderer cannot directly access Node.js APIs.
  - **Preload Bridge**: All communication between the renderer and the main process occurs through strictly typed IPC channels (`desktopIpc` defined in `apps/desktop/src/shared/ipc.ts`).
  - **Loopback Authentication**: Communication between the desktop renderer/main process and the daemon relies on authenticated HTTP loopback requests secured by dynamically generated bearer tokens.

Sources: `apps/desktop/src/main/main.ts` [apps/desktop/src/main/main.ts:116](), `apps/desktop/src/shared/types.ts` [apps/desktop/src/shared/types.ts:46-50]()

---

# Page: Packaging & Bundled Runtimes

# Packaging & Bundled Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/package.json](apps/daemon/package.json)
- [apps/desktop/packaging/daemon-runtime/package.json](apps/desktop/packaging/daemon-runtime/package.json)
- [apps/desktop/packaging/daemon-runtime/pnpm-lock.yaml](apps/desktop/packaging/daemon-runtime/pnpm-lock.yaml)
- [apps/desktop/scripts/package-release.mjs](apps/desktop/scripts/package-release.mjs)
- [apps/desktop/scripts/prepare-creator-runtime.mjs](apps/desktop/scripts/prepare-creator-runtime.mjs)
- [apps/desktop/scripts/prepare-daemon.mjs](apps/desktop/scripts/prepare-daemon.mjs)
- [apps/desktop/scripts/sign-creator-runtime-after-pack.mjs](apps/desktop/scripts/sign-creator-runtime-after-pack.mjs)
- [apps/desktop/scripts/verify-package.mjs](apps/desktop/scripts/verify-package.mjs)
- [apps/desktop/test/creator-runtime-signing.test.mjs](apps/desktop/test/creator-runtime-signing.test.mjs)
- [apps/desktop/test/mac-signing.test.mjs](apps/desktop/test/mac-signing.test.mjs)
- [apps/desktop/test/release-runtime-regressions.test.mjs](apps/desktop/test/release-runtime-regressions.test.mjs)
- [apps/desktop/test/stickman-runtime-package.test.mjs](apps/desktop/test/stickman-runtime-package.test.mjs)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page details the desktop packaging, runtime preparation, bundling strategy, verification, and code signing architecture for OpenCreator (formerly KrillinAI) within `apps/desktop`. It covers how the Fastify daemon, React UI, Electron host, and external media runtimes (`ffmpeg`, `yt-dlp`, Codex CLI, Go runtime, and Remotion/Stickman) are assembled, verified, and signed for distribution.

---

## 1. Electron Builder Configuration & Build Architecture

The desktop packaging pipeline relies on `electron-builder` driven by workspace scripts and configuration files inside `apps/desktop`. The build process packages the compiled Vite SPA frontend (`apps/web/dist`), the Fastify daemon (`apps/daemon`), and bundled helper binaries into target platform archives (`.dmg`, `.zip`, `.exe`, or portable packages).

The core build specification resides in `apps/desktop/electron-builder.yml`, which defines directories, target architectures (`arm64`, `x64`), `asar` packaging boundaries, and lifecycle hooks (`afterPack` and `afterSign`).

```mermaid
graph TD
    subcode["Build Pipeline Entrypoints"]
        A["package.json"] -->| "desktop:package" | B["apps/desktop/scripts/package-release.mjs"]
        B -->| "Prepares Runtimes" | C["prepare-daemon.mjs"]
        B -->| "Prepares Runtimes" | D["prepare-creator-runtime.mjs"]
    end
    subcode2["Builder Execution Space"]
        C -->| "Outputs Daemon" | E["electron-builder"]
        D -->| "Outputs Creator Runtime" | E
        E -->| "Applies Config" | F["electron-builder.yml"]
        F -->| "Executes Hook" | G["afterPack() in sign-creator-runtime-after-pack.mjs"]
        G -->| "Verifies Package" | H["verify-package.mjs"]
    end
    
    classDef default stroke:#000,fill:none;
```

**Sources:** `apps/desktop/electron-builder.yml`, `apps/desktop/scripts/verify-package.mjs`, `package.json`

---

## 2. Daemon Runtime Preparation (`prepare-daemon` & `daemon-runtime`)

To package the Node.js Fastify daemon (`apps/daemon`) without runtime workspace dependencies or heavy build tooling, the desktop app uses a specialized runtime dependency container located in `apps/desktop/packaging/daemon-runtime/package.json`.

During packaging, `apps/desktop/scripts/prepare-daemon.mjs` executes a strict installation phase using `pnpm` with a hoisted node linker to ensure native modules like `better-sqlite3` and `sharp` are packaged cleanly.

```mermaid
graph TD
    Sub["Daemon Bundling Pipeline"]
        A["apps/daemon/package.json"] -->| "Extracts Dependencies" | B["apps/desktop/packaging/daemon-runtime/package.json"]
        B -->| "Executes prepare-daemon.mjs" | C["pnpm install --config.node-linker=hoisted"]
        C -->| "Verifies Tree" | D["assertPortableDependencyTree()"]
        D -->| "Copies Bundle" | E["resources/daemon"]
    end

    classDef default stroke:#000,fill:none;
```

### Key Implementation Mechanisms
* **Hoisted Linker Enforcement**: `apps/desktop/scripts/prepare-daemon.mjs` enforces `--config.node-linker=hoisted` to prevent pnpm symlink resolution errors inside packaged `asar` or unpacked resource folders `[apps/desktop/test/release-runtime-regressions.test.mjs:50-50]()`.
* **Dependency Matching**: The runtime dependencies package mirrors exact production dependencies from `apps/daemon/package.json` (excluding monorepo workspaces like `@opencreator/config` and `@opencreator/protocol`, which are pre-compiled into daemon distribution files) `[apps/desktop/test/release-runtime-regressions.test.mjs:40-48]()`.
* **Native Binding Verification**: `apps/desktop/scripts/verify-package.mjs` asserts the presence of compiled native add-ons such as `better_sqlite3.node` under `daemon/node_modules/better-sqlite3/build/Release/` `[apps/desktop/scripts/verify-package.mjs:96-103]()`.

**Sources:** `apps/desktop/scripts/prepare-daemon.mjs`, `apps/desktop/packaging/daemon-runtime/package.json`, `apps/desktop/test/release-runtime-regressions.test.mjs`

---

## 3. Bundled External Runtimes (`ffmpeg`, `yt-dlp`, Codex, & Creator Runtime)

OpenCreator bundles several distinct runtime engines to support local AI execution, media processing, and video rendering without requiring host-level software installations.

### Bundled Runtimes Matrix
| Runtime Name | Source Directory / Vendor Path | Primary Executables / Assets | Target Role |
| :--- | :--- | :--- | :--- |
| **Creator Runtime** | `resources/creator-runtime/krillinai` | `krillinai-cli`, `ffmpeg`, `ffprobe`, `yt-dlp`, Python embedded env | Subtitle extraction, TTS, media transcoding |
| **Codex Runtime** | `resources/codex-runtime` | `codex`, `app-server` | Agent execution and MCP orchestration |
| **Stickman Runtime** | `resources/stickman-runtime` | Remotion bundles, `chrome-headless-shell`, fonts | Stickman animation timeline generation |

### Platform-Specific Binary Pinning
Runtime builder scripts resolve platform and architecture-specific binaries. For instance, FFmpeg binaries and build versions are pinned per platform to ensure compatibility with audio/video pipelines:
* **Darwin ARM64**: FFmpeg version `6.0` `[apps/desktop/test/release-runtime-regressions.test.mjs:78-78]()`.
* **Darwin X64**: FFmpeg version `6.1.1` (Tessus build) `[apps/desktop/test/release-runtime-regressions.test.mjs:79-82]()`.
* **Win32 X64**: FFmpeg version `6.1.1` (Gyan.dev essentials build) `[apps/desktop/test/release-runtime-regressions.test.mjs:80-88]()`.

**Sources:** `apps/desktop/scripts/prepare-creator-runtime.mjs`, `apps/desktop/test/release-runtime-regressions.test.mjs`

---

## 4. Package Verification & Regression Testing

After building and packaging, `apps/desktop/scripts/verify-package.mjs` performs rigorous validation of the generated bundle before it is signed or published.

```mermaid
graph TD
    subcode["Verification Flow"]
        A["Package Output Root"] -->| "Verify Executable" | B["packagedExecutable()"]
        A -->| "Verify ASAR Entries" | C["assertAsarContents()"]
        A -->| "Verify Daemon" | D["assertDaemonContents()"]
        A -->| "Verify Creator Runtime" | E["verifyCreatorRuntime()"]
        A -->| "Verify Codex Runtime" | F["verifyCodexRuntime()"]
        A -->| "Verify Stickman Runtime" | G["verifyStickmanRuntime()"]
        A -->| "Check Tree Sizes" | H["assertSize() Limits"]
        A -->| "Validate Fuses" | I["assertFuseConfiguration()"]
    end

    classDef default stroke:#000,fill:none;
```

### Verification Checks
* **ASAR Integrity**: `assertAsarContents()` verifies that `app.asar` contains required compiled files (`/dist/main/main.js`, `/dist/preload/index.cjs`, `/dist/bootstrap/index.html`) while rejecting source folders or source maps `[apps/desktop/scripts/verify-package.mjs:171-194]()`.
* **Size Guardrails**: `assertSize()` validates maximum package boundaries (e.g., total package <= 1.5GB, Codex Runtime <= 450MB, Daemon resources <= 250MB) `[apps/desktop/scripts/verify-package.mjs:120-124]()`.
* **Python Runtime Scan**: Ensures no unauthorized or leaked Python virtual environment caches (`__pycache__`) are bundled outside of the designated embedded runtimes `[apps/desktop/test/stickman-runtime-package.test.mjs:46-54]()`.

**Sources:** `apps/desktop/scripts/verify-package.mjs`, `apps/desktop/test/stickman-runtime-package.test.mjs`, `apps/desktop/test/release-runtime-regressions.test.mjs`

---

## 5. macOS Code Signing & Notarization

On macOS, packaged binaries, native modules, and embedded runtimes must be signed with a Developer ID Application certificate and notarized by Apple. This is handled during the `afterPack` lifecycle hook defined in `apps/desktop/scripts/sign-creator-runtime-after-pack.mjs`.

```mermaid
graph TD
    subcode["macOS Signing & Manifest Flow"]
        A["afterPack(context)"] -->| "Checks env" | B["OPENCREATOR_SIGN_CREATOR_RUNTIME === '1'"]
        B -->| "Signs Daemon Bundle" | C["signDaemonRuntimeBundle()"]
        B -->| "Signs Creator Runtime" | D["signCreatorRuntimeBundle()"]
        B -->| "Signs Stickman Runtime" | E["signStickmanRuntimeBundle()"]
        D -->| "Finds Mach-O Binaries" | F["findMachOBinaries()"]
        F -->| "Executescodesign" | G["signMachOBinary()"]
        G -->| "Updates Manifest Hashes" | H["updateManifestHashes()"]
        H -->| "Re-verifies Contract" | I["verifyCreatorRuntime()"]
    end

    classDef default stroke:#000,fill:none;
```

### Key Signing Mechanics
* **Mach-O Discovery**: `findMachOBinaries()` scans runtime roots recursively, identifies binaries using Mach-O magic numbers (`feedface`, `cefaedfe`, `cafebabe`, etc.), and orders them by directory depth for correct signature chaining `[apps/desktop/scripts/sign-creator-runtime-after-pack.mjs:184-216]()`.
* **Manifest Hash Refresh**: `updateManifestHashes()` recalculates the SHA-256 hashes of all signed binaries in the runtime bundle and updates `manifest.json` so that runtime integrity checks succeed post-signing `[apps/desktop/scripts/sign-creator-runtime-after-pack.mjs:114-134]()`.
* **Exclusions & Ignored Binaries**: `electron-builder.yml` configures `signIgnore` patterns to prevent redundant or external tool signing collisions while ensuring native add-ons like `better_sqlite3.node` are correctly signed `[apps/desktop/test/mac-signing.test.mjs:159-199]()`.

**Sources:** `apps/desktop/scripts/sign-creator-runtime-after-pack.mjs`, `apps/desktop/scripts/mac-signing.mjs`, `apps/desktop/test/creator-runtime-signing.test.mjs`, `apps/desktop/test/mac-signing.test.mjs`

---

# Page: KrillinAI Go Runtime (runtime/krillinai)

# KrillinAI Go Runtime (runtime/krillinai)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/creator/krillin/cli-runner.ts](apps/daemon/src/creator/krillin/cli-runner.ts)
- [runtime/krillinai/internal/cli/commands.go](runtime/krillinai/internal/cli/commands.go)
- [runtime/krillinai/internal/pipeline/subtitle.go](runtime/krillinai/internal/pipeline/subtitle.go)
- [runtime/krillinai/internal/pipeline/subtitle_test.go](runtime/krillinai/internal/pipeline/subtitle_test.go)
- [runtime/krillinai/internal/service/youtube_subtitle.go](runtime/krillinai/internal/service/youtube_subtitle.go)
- [runtime/krillinai/internal/service/youtube_subtitle_test.go](runtime/krillinai/internal/service/youtube_subtitle_test.go)

</details>



The `runtime/krillinai` package provides the Go-based media service and command-line interface (`krillinai-cli`) powering OpenCreator's heavy media operations. It handles subtitle acquisition, YouTube caption extraction, speech-to-text transcription, text-to-speech (TTS) synthesis, and FFmpeg-driven video rendering and cover generation. 

As a parent page, this document summarizes the core components of the Go runtime. For detailed implementation mechanics, refer to the child pages:
- [Subtitle & Audio Pipelines](#6.1)
- [CLI Contract & Daemon Adapter](#6.2)

---

## Architecture & System Overview

The Go runtime operates as a standalone binary invoked by the Node.js Fastify daemon (`apps/daemon`). It implements a strict command-line contract, translating incoming CLI flags into modular processing pipelines for subtitles, audio, and rendering.

```mermaid
graph TD
    subGraph "Natural Language Space"
        A["YouTube Video Link"] --> B["Subtitle Acquisition"]
        C["Local Audio Source"] --> D["Speech Transcription"]
        E["Raw Script / SRT"] --> F["TTS Dubbing & Rendering"]
    end

    subGraph "Code Entity Space"
        B --> G["YouTubeSubtitleService (runtime/krillinai/internal/service/youtube_subtitle.go:47-75)"]
        D --> H["GenerateSubtitles (runtime/krillinai/internal/pipeline/subtitle.go:35-142)"]
        F --> I["Command Parse (runtime/krillinai/internal/cli/commands.go:47-60)"]
    end

    G --> J["krillinai-cli Binary"]
    H --> J
    I --> J
```
**Sources:** `runtime/krillinai/internal/service/youtube_subtitle.go:47-75`, `runtime/krillinai/internal/pipeline/subtitle.go:35-142`, `runtime/krillinai/internal/cli/commands.go:47-60`

---

## 6.1 Subtitle & Audio Pipelines

The subtitle and audio subsystems orchestrate speech recognition, platform caption downloading, translation, and SRT timeline management. The `YouTubeSubtitleService` manages VTT track parsing and metadata resolution via `yt-dlp` integration (`[runtime/krillinai/internal/service/youtube_subtitle.go:47-75]()`). 

When platform captions are unavailable or disabled, the pipeline automatically falls back to local audio transcription models (`[runtime/krillinai/internal/pipeline/subtitle.go:35-142]`). The subsystem also validates external binary dependencies (such as `ffmpeg` and `yt-dlp`) and applies customizable subtitle styling rules and fonts.

For complete details on audio2subtitle, youtube subtitle selection, timeline formatting, and dependency verification, see [Subtitle & Audio Pipelines](#6.1).

**Sources:** `runtime/krillinai/internal/service/youtube_subtitle.go:47-75`, `runtime/krillinai/internal/pipeline/subtitle.go:35-142`

---

## 6.2 CLI Contract & Daemon Adapter

The `krillinai-cli` command router defines the CLI contract invoked by the Node.js backend. Commands are parsed and dispatched via `internal/cli/commands.go` (`[runtime/krillinai/internal/cli/commands.go:47-60]()`), supporting subcommands such as `subtitle`, `tts`, `speech`, `render-horizontal`, `render-vertical`, and `pipeline`.

On the daemon side, `cli-runner.ts` prepares the execution environment, materializes configurations, and spawns the Go executable while streaming real-time progress frames (`[apps/daemon/src/creator/krillin/cli-runner.ts:87-193]()`).

```mermaid
graph TD
    subGraph "Natural Language Space"
        A["Node Daemon Request"] --> B["Process Spawning"]
        B --> C["CLI Flag Parsing"]
        C --> D["Task Execution"]
    end

    subGraph "Code Entity Space"
        A --> E["runKrillinCli (apps/daemon/src/creator/krillin/cli-runner.ts:87-193)"]
        C --> F["Parse Command (runtime/krillinai/internal/cli/commands.go:47-60)"]
        D --> G["GenerateSubtitles (runtime/krillinai/internal/pipeline/subtitle.go:35-142)"]
    end

    E --> F
    F --> G
```
**Sources:** `apps/daemon/src/creator/krillin/cli-runner.ts:87-193`, `runtime/krillinai/internal/cli/commands.go:47-60`, `runtime/krillinai/internal/pipeline/subtitle.go:35-142`

For comprehensive documentation on internal CLI commands, dependency loaders, and the adapter bridge connecting the Fastify daemon to the Go binary, see [CLI Contract & Daemon Adapter](#6.2).

**Sources:** `apps/daemon/src/creator/krillin/cli-runner.ts:87-193`, `runtime/krillinai/internal/cli/commands.go:47-60`

---

# Page: Subtitle & Audio Pipelines

# Subtitle & Audio Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/creator/krillin/cli-runner.ts](apps/daemon/src/creator/krillin/cli-runner.ts)
- [apps/daemon/test/unit/creator-stickman-krillin.test.ts](apps/daemon/test/unit/creator-stickman-krillin.test.ts)
- [runtime/krillinai/internal/cli/commands.go](runtime/krillinai/internal/cli/commands.go)
- [runtime/krillinai/internal/cli/commands_test.go](runtime/krillinai/internal/cli/commands_test.go)
- [runtime/krillinai/internal/deps/checker.go](runtime/krillinai/internal/deps/checker.go)
- [runtime/krillinai/internal/deps/checker_test.go](runtime/krillinai/internal/deps/checker_test.go)
- [runtime/krillinai/internal/pipeline/subtitle.go](runtime/krillinai/internal/pipeline/subtitle.go)
- [runtime/krillinai/internal/pipeline/subtitle_test.go](runtime/krillinai/internal/pipeline/subtitle_test.go)
- [runtime/krillinai/internal/service/audio2subtitle.go](runtime/krillinai/internal/service/audio2subtitle.go)
- [runtime/krillinai/internal/service/audio2subtitle_test.go](runtime/krillinai/internal/service/audio2subtitle_test.go)
- [runtime/krillinai/internal/service/youtube_subtitle.go](runtime/krillinai/internal/service/youtube_subtitle.go)
- [runtime/krillinai/internal/service/youtube_subtitle_test.go](runtime/krillinai/internal/service/youtube_subtitle_test.go)

</details>



### Purpose and Scope
This page details the implementation of the subtitle and audio processing subsystems within the Go-based media runtime (`runtime/krillinai`). The architecture handles multi-language subtitle generation, platform-native caption extraction (YouTube VTT), speech transcription fallback via local/remote engines, SRT timeline manipulation, dependency validation, and CLI invocation contracts.

---

### 1. Subtitle Pipeline & Orchestration

The subtitle generation pipeline coordinates the flow between local file imports, platform caption downloads, audio splitting, transcription, and translation. Orchestration is managed by `GenerateSubtitles`, which processes a `SubtitleRequest` struct containing language options, working directories, and caption source preferences [runtime/krillinai/internal/pipeline/subtitle.go:17-33]().

```mermaid
graph TD
    A["GenerateSubtitles"] --> B{"InputSRT provided?"}
    B -- "Yes" --> C["importSubtitleFile"]
    B -- "No" --> D{"Is YouTube URL & CaptionSource != whisper?"}
    D -- "Yes" --> E["DownloadYouTubeSubtitle"]
    E --> F["ProcessYouTubeSubtitle"]
    F -- "Success" --> G["saveSubtitleSuccess"]
    F -- "Failure / Fallback" --> H["PrepareMedia (Audio)"]
    D -- "No" --> H
    H --> I["GenerateSubtitlesFromAudio"]
    I --> G

    classDef default stroke:#333,fill:#fff;
```
*Diagram 1: Subtitle pipeline decision tree mapping execution stages from request ingestion to final artifact persistence.*

**Sources:** `[runtime/krillinai/internal/pipeline/subtitle.go:17-142](), [runtime/krillinai/internal/pipeline/subtitle_test.go:37-71]()`

---

### 2. YouTube Subtitle Fetcher & Track Selector

When processing YouTube URLs, `YouTubeSubtitleService` inspects available caption metadata, selects the optimal manual or automatic track, and downloads `.vtt` subtitle files using `yt-dlp` [runtime/krillinai/internal/service/youtube_subtitle.go:47-91]().

The track selector (`selectYouTubeSubtitleTrack`) applies strict precedence rules:
1. Prefers explicit manual subtitle tracks matching the target origin language [runtime/krillinai/internal/service/youtube_subtitle_test.go:18-37]().
2. Falls back to automatic captions marked as original (`-orig` keys) if explicit manual tracks are absent [runtime/krillinai/internal/service/youtube_subtitle_test.go:60-78]().
3. Fails on ambiguous origin tracks unless a single unique track exists [runtime/krillinai/internal/service/youtube_subtitle_test.go:100-118]().

```mermaid
graph TD
    subgraph "YouTube Subtitle Service"
    A["YouTubeSubtitleService.Process"] --> B["downloadYouTubeSubtitle"]
    B --> C["resolveYouTubeSubtitleTrack"]
    C --> D["storage.YtdlpCommand"]
    D --> E["findDownloadedSubtitleFile"]
    E --> F["processYouTubeSubtitle"]
    end

    classDef default stroke:#333,fill:#fff;
```
*Diagram 2: YouTube subtitle fetcher data flow linking `YouTubeSubtitleService` methods to underlying storage commands.*

**Sources:** `[runtime/krillinai/internal/service/youtube_subtitle.go:47-226](), [runtime/krillinai/internal/service/youtube_subtitle_test.go:18-187]()`

---

### 3. Audio-to-Subtitle & Transcription Pipeline

If platform captions are unavailable or explicitly bypassed, the runtime falls back to audio transcription. The `Service` struct coordinates audio chunk splitting, transcription execution, and word-level timestamp alignment [runtime/krillinai/internal/service/audio2subtitle.go:62-90]().

* **Transcription Execution**: Audio segments are transcribed iteratively via `transcribeAudio`, forwarding progress fractions to the task pointer [runtime/krillinai/internal/service/audio2subtitle.go:110-123]().
* **Word Alignment**: Non-Asian language outputs are passed through `alignTranscriptionWords` to match sub-word token boundaries with transcript sentences [runtime/krillinai/internal/service/audio2subtitle.go:175-179]() and `[runtime/krillinai/internal/service/audio2subtitle.go:206-251]()].
* **Cue Generation**: `originCuesFromTranscription` groups words into subtitle cues constrained by `MaxWordOneLine` limits [runtime/krillinai/internal/service/audio2subtitle.go:149-204]().

**Sources:** `[runtime/krillinai/internal/service/audio2subtitle.go:62-251](), [runtime/krillinai/internal/service/audio2subtitle_test.go:187-217]()`

---

### 4. Dependency Verification & Packaged Runtimes

The `deps` package ensures required binaries (`ffmpeg`, `ffprobe`, `yt-dlp`) and transcription models (`fasterwhisper`, `whispercpp`, `whisperkit`) are present before executing pipelines [runtime/krillinai/internal/deps/checker.go:21-29]().

```mermaid
graph TD
    A["CheckDependency"] --> B["CheckCoreDependencies"]
    A --> C["CheckTranscriptionDependency"]
    A --> D["CheckTTSDependency"]
    B --> E["configurePackagedCoreDependencies"]
    B --> F["checkAndDownloadFfmpeg"]
    B --> G["checkAndDownloadYtDlp"]
    C --> H["configurePackagedTranscriptionDependency"]
    C --> I["checkFasterWhisper / checkWhispercpp"]

    classDef default stroke:#333,fill:#fff;
```
*Diagram 3: Dependency checker verification flow across core runtimes, transcription providers, and TTS adapters.*

* **Offline / Packaged Mode**: When `resourcepath.Offline()` is true, dependencies resolve to packaged paths under `.runtime/bin` or resource roots via `packagedExecutable` [runtime/krillinai/internal/deps/checker.go:31-34]() and `[runtime/krillinai/internal/deps/checker.go:117-143]()].
* **Custom Interpreters**: Supports `OPENCREATOR_YT_DLP_COMMAND` environment overrides for custom Python environments [runtime/krillinai/internal/deps/checker.go:126-138]().

**Sources:** `[runtime/krillinai/internal/deps/checker.go:21-190](), [runtime/krillinai/internal/deps/checker.goz/checker_test.go:20-130]()`

---

### 5. CLI Contract & Subtitle Styles

The KrillinAI CLI runner (`apps/daemon/src/creator/krillin/cli-runner.ts`) invokes the Go binary with arguments parsed by `internal/cli/commands.go` [runtime/krillinai/internal/cli/commands.go:47-109]().

| CLI Command | Required Flags | Optional Flags | Role |
| :--- | :--- | :--- | :--- |
| `subtitle` | `<input>`, `--origin-lang`, `--target-lang`, `--workdir` | `--caption-source`, `--prepare-video`, `--source-only`, `--input-srt`, `--subtitle-style-file` | Generates or translates subtitles |
| `tts` | `--workdir`, `--input-srt` | `--line-mode`, `--video`, `--voice`, `--dry-run` | Synthesizes dubbing audio from SRT |
| `render-horizontal` | `--workdir`, `--video`, `--subtitle` | `--audio`, `--subtitle-style-file`, `--dubbed` | Burns in horizontal video subtitles |
| `render-vertical` | `--workdir`, `--video`, `--subtitle` | `--major-title`, `--minor-title`, `--subtitle-style-file` | Renders vertical short videos |

* **Style Configuration**: Subtitle styling properties (font names, sizes, margins, outline thickness) are serialized into JSON override files (`--subtitle-style-file`) loaded by the CLI router [runtime/krillinai/internal/cli/commands.go:21-59]() and `apps/daemon/src/creator/krillin/cli-runner.ts:120-124]().

**Sources:** `[runtime/krillinai/internal/cli/commands.go:47-109](), [apps/daemon/src/creator/krillin/cli-runner.ts:87-135]()`

---

# Page: CLI Contract & Daemon Adapter

# CLI Contract & Daemon Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/creator/krillin/adapter.ts](apps/daemon/src/creator/krillin/adapter.ts)
- [apps/daemon/src/creator/krillin/cli-runner.ts](apps/daemon/src/creator/krillin/cli-runner.ts)
- [apps/daemon/src/creator/krillin/dependency-loader.ts](apps/daemon/src/creator/krillin/dependency-loader.ts)
- [apps/daemon/test/unit/creator-krillin-dependency-loader.test.ts](apps/daemon/test/unit/creator-krillin-dependency-loader.test.ts)
- [apps/daemon/test/unit/creator-runtime-advanced.test.ts](apps/daemon/test/unit/creator-runtime-advanced.test.ts)
- [runtime/krillinai/internal/cli/commands.go](runtime/krillinai/internal/cli/commands.go)
- [runtime/krillinai/internal/pipeline/subtitle.go](runtime/krillinai/internal/pipeline/subtitle.go)
- [runtime/krillinai/internal/pipeline/subtitle_test.go](runtime/krillinai/internal/pipeline/subtitle_test.go)

</details>



The CLI Contract & Daemon Adapter subsystem bridges the Node.js Fastify daemon (`apps/daemon`) to the Go media binary (`runtime/krillinai`). It manages process supervision, command construction, on-demand dependency provisioning (such as WhisperKit and Whisper.cpp), result artifact validation, and failure normalization across the process boundary.

---

## 1. Daemon-to-Runtime Bridge & Execution Adapter

The Node daemon interfaces with the Go CLI runtime through `createKrillinExecutor` [apps/daemon/src/creator/krillin/adapter.ts:31-131]() and `runKrillinCli` [apps/daemon/src/creator/krillin/cli-runner.ts:87-193](). 

When a creator stage runs, `createKrillinExecutor` inspects the active creator services configuration [apps/daemon/src/creator/krillin/adapter.ts:41-42](), performs dependency preflight checks [apps/daemon/src/creator/krillin/adapter.ts:42](), materializes input artifacts [apps/daemon/src/creator/krillin/adapter.ts:44](), and builds an execution plan using `createKrillinCliExecutionPlan` [apps/daemon/src/creator/krillin/adapter.ts:48-55]().

```mermaid
graph TD
  subgraph "Natural_Language_Space"
    A["CreatorWorkspaceUI"] -->|DispatchesStageRun| B["FastifyDaemonJobQueue"]
  end
  subgraph "Code_Entity_Space"
    B -->|CallsExecutor| C["createKrillinExecutor"]
    C -->|InvokesPreflight| D["preflightKrillinDependencies"]
    C -->|ExecutesCLI| E["runKrillinCli"]
    E -->|SpawnsProcess| F["krillinai-cli"]
  end
  C -.->|ReturnsResult| B
```
*Sources: `apps/daemon/src/creator/krillin/adapter.ts:31-131](), `apps/daemon/src/creator/krillin/cli-runner.ts:87-193]()*

If an execution attempt fails with a recoverable error code defined in the execution plan, `runKrillinCli` handles fallback evaluation before normalizing the failure code via `normalizeKrillinFailure` [apps/daemon/src/creator/krillin/adapter.ts:81-108]().

*Sources: `apps/daemon/src/creator/krillin/adapter.ts:31-131](), `apps/daemon/src/creator/krillin/cli-runner.ts:87-193]()*

---

## 2. Go Binary CLI Contract & Command Parsing

The Go media binary parses arguments and maps them to internal pipeline commands inside `runtime/krillinai/internal/cli/commands.go` [runtime/krillinai/internal/cli/commands.go:47-109]().

The `Parse` function inspects incoming command-line arguments and returns a populated `Command` struct containing action requests for subtitles, text-to-speech (TTS), speech synthesis, rendering, pipeline jobs, cover generation, and voice catalogs [runtime/krillinai/internal/cli/commands.go:76-109]().

```go
type Command struct {
	Name              string
	Help              bool
	DryRun            bool
	SubtitleStyleFile string
	Subtitle          pipeline.SubtitleRequest
	TTS               pipeline.TTSRequest
	Speech            SpeechRequest
	Render            pipeline.RenderRequest
	Cover             pipeline.CoverRequest
	Pipeline          pipeline.PipelineRequest
	Voices            VoicesRequest
}
```
*Sources: `runtime/krillinai/internal/cli/commands.go:47-60](), `runtime/krillinai/internal/cli/commands.go:76-109]*

Supported command routes include:
- `subtitle`: Extracts or transcribes audio/video into SRT subtitles [runtime/krillinai/internal/cli/commands.go:85-86]()
- `tts`: Synthesizes voice audio from subtitle files [runtime/krillinai/internal/cli/commands.go:87-88]()
- `speech`: Direct text-to-speech generation [runtime/krillinai/internal/cli/commands.go:89-90]()
- `render-horizontal` / `render-vertical`: Burns in subtitles and outputs formatted video [runtime/krillinai/internal/cli/commands.go:91-94]()
- `pipeline`: Executes multi-stage media workflows [runtime/krillinai/internal/cli/commands.go:95-96]()
- `cover`: Generates video cover art [runtime/krillinai/internal/cli/commands.go:97-98]()
- `voices`: Lists available voice providers [runtime/krillinai/internal/cli/commands.go:99-100]()
- `status`: Reports binary health and capabilities [runtime/krillinai/internal/cli/commands.go:101-105]()

*Sources: `runtime/krillinai/internal/cli/commands.go:76-109]*

---

## 3. On-Demand Dependency Loader & Preflight

The Node daemon manages heavyweight binaries and models dynamically via `createKrillinDependencyLoader` [apps/daemon/src/creator/krillin/dependency-loader.ts:120-182](). 

Depending on the configuration, the loader ensures WhisperKit (on macOS ARM64) or Whisper.cpp (on Windows x64) is installed before executing transcription [apps/daemon/src/creator/krillin/dependency-loader.ts:140-182]().

```mermaid
graph TD
  subgraph "Natural_Language_Space"
    A["TranscriptionRequest"] -->|RequiresModel| B["DependencyLoaderService"]
  end
  subgraph "Code_Entity_Space"
    B -->|CallsEnsure| C["createKrillinDependencyLoader"]
    C -->|ValidatesPlatform| D["whisperCppInstaller.isInstalled"]
    D -->|InstallsBinary| E["whisperCppInstaller.install"]
    E -->|ReportsProgress| F["reportProgress"]
  end
  C -.->|Ready| A
```
*Sources: `apps/daemon/src/creator/krillin/dependency-loader.ts:120-182](), `apps/daemon/test/unit/creator-krillin-dependency-loader.test.ts:8-27]*

The loader serializes concurrent installation requests, implements Windows file locking retries [apps/daemon/test/unit/creator-krillin-dependency-loader.test.ts:9-27](), and validates checksums against predefined release manifests [apps/daemon/src/creator/krillin/dependency-loader.ts:25-85]().

*Sources: `apps/daemon/src/creator/krillin/dependency-loader.ts:25-182](), `apps/daemon/test/unit/creator-krillin-dependency-loader.test.ts:8-27]*

---

## 4. Subtitle & TTS Service Bridging

Subtitle generation and text-to-speech workflows coordinate between Node configuration bridges and Go execution pipelines. 

In Go, `GenerateSubtitles` orchestrates source preparation, platform subtitle downloading, local SRT importing, audio extraction, and Whisper fallback execution [runtime/krillinai/internal/pipeline/subtitle.go:35-142]().

```go
func GenerateSubtitles(ctx context.Context, svc StageService, req SubtitleRequest) (Response, error) {
	if req.CaptionSource == "" {
		req.CaptionSource = CaptionSourceAny
	}
	manifest, err := subtitleManifest(req)
    // ... handles manifest initialization, platform subtitle retrieval, and transcription fallback
}
```
*Sources: `runtime/krillinai/internal/pipeline/subtitle.go:35-142]*

On the Node side, `runKrillinCli` translates configuration overrides into temporary TOML config files and style JSON assets, passing them as arguments to the Go CLI binary along with progress callbacks [apps/daemon/src/creator/krillin/cli-runner.ts:95-154]().

*Sources: `apps/daemon/src/creator/krillin/cli-runner.ts:87-154](), `runtime/krillinai/internal/pipeline/subtitle.go:35-142]*

---

# Page: Shared Packages & Skills

# Shared Packages & Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/protocol/src/index.ts](packages/protocol/src/index.ts)
- [skills/krillinai-cli/SKILL.md](skills/krillinai-cli/SKILL.md)
- [skills/krillinai-cli/references/cli-contract.md](skills/krillinai-cli/references/cli-contract.md)
- [skills/krillinai-cover/SKILL.md](skills/krillinai-cover/SKILL.md)
- [skills/krillinai-pipeline/SKILL.md](skills/krillinai-pipeline/SKILL.md)
- [skills/krillinai-render-horizontal/SKILL.md](skills/krillinai-render-horizontal/SKILL.md)
- [skills/krillinai-render-vertical/SKILL.md](skills/krillinai-render-vertical/SKILL.md)
- [skills/krillinai-subtitle/SKILL.md](skills/krillinai-subtitle/SKILL.md)
- [skills/krillinai-tts/SKILL.md](skills/krillinai-tts/SKILL.md)

</details>



The `packages/` and `skills/` directories form the foundational layer of OpenCreator. They provide shared runtime contracts, TypeScript type definitions, configuration schemas, AI agent capabilities, and writing templates. These shared assets ensure type safety and consistent protocol adherence across the Fastify backend (`apps/daemon`), the React web frontend (`apps/web`), and the embedded Go media runtime (`runtime/krillinai`).

For detailed explorations of these systems, refer to the child pages:
- For runtime contracts and settings, see [@opencreator/protocol & config](#7.1).
- For agent capabilities, SKILL.md definitions, and writing templates, see [Skills, Skill Market & Writing Templates](#7.2).

---

## 7.1. Shared Runtime Contracts & Configuration

The `@opencreator/protocol` package defines the core domain models, API request/response shapes, creator job states, event types, and provider catalogs utilized across all applications in the monorepo [packages/protocol/src/index.ts:1-15](). Alongside protocol definitions, `@opencreator/config` manages runtime configuration loading, defaults, and validation schemas.

```mermaid
graph TD
    sub-topic-protocol["@opencreator/protocol"] -->|Exports Types| creator["creator.js"]
    sub-topic-protocol -->|Exports Config| catalog["creator-provider-catalog.js"]
    sub-topic-protocol -->|Exports Events| events["events.js"]
    config-pkg["@opencreator/config"] -->|Loads config.toml| daemon["apps/daemon"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: Protocol and configuration package dependency layout.*

Sources: `packages/protocol/src/index.ts:1-16`

For a comprehensive breakdown of protocol types, creator configurations, and provider catalogs, see [@opencreator/protocol & config](#7.1).

---

## 7.2. Skills, Skill Market & Writing Templates

The OpenCreator agent ecosystem is driven by modular Markdown skill definitions stored in `skills/` and `.codex/skills`. These skills guide AI agents through complex multi-step media workflows, such as subtitle generation, TTS dubbing, cover creation, and video rendering using the embedded CLI contract [skills/krillinai-cli/SKILL.md:1-40](). Additionally, `packages/skill-market` and `packages/writing-templates` supply extensible writing templates and community skill integrations.

```mermaid
graph TD
    sub-skills["skills/"] -->|Routing Skill| cli-skill["krillinai-cli/SKILL.md"]
    sub-skills -->|Stage Skill| sub-skill["krillinai-subtitle/SKILL.md"]
    sub-skills -->|Stage Skill| tts-skill["krillinai-tts/SKILL.md"]
    cli-skill -->|Defines Contract| contract["cli-contract.md"]
    market["packages/skill-market"] -->|Plugin Ecosystem| daemon-host["apps/daemon"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 2: Skill ecosystem routing and CLI contract flow.*

Sources: `skills/krillinai-cli/SKILL.md:1-40`, `skills/krillinai-cli/references/cli-contract.md:1-43`

For detailed documentation on individual SKILL.md files, command execution rules, parameter flags, and writing templates, see [Skills, Skill Market & Writing Templates](#7.2).

---

# Page: @opencreator/protocol & config

# @opencreator/protocol & config

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/api/routes.settings.ts](apps/daemon/src/api/routes.settings.ts)
- [apps/daemon/test/unit/opencreator-settings-routes.test.ts](apps/daemon/test/unit/opencreator-settings-routes.test.ts)
- [apps/web/src/i18n/language.test.ts](apps/web/src/i18n/language.test.ts)
- [apps/web/src/i18n/language.ts](apps/web/src/i18n/language.ts)
- [packages/config/src/index.test.ts](packages/config/src/index.test.ts)
- [packages/config/src/index.ts](packages/config/src/index.ts)
- [packages/protocol/src/creator-provider-catalog.test.ts](packages/protocol/src/creator-provider-catalog.test.ts)
- [packages/protocol/src/creator-provider-catalog.ts](packages/protocol/src/creator-provider-catalog.ts)
- [packages/protocol/src/index.ts](packages/protocol/src/index.ts)

</details>



## Purpose and Scope

This page documents the shared runtime contracts, data models, provider catalogs, and configuration subsystems defined in `@opencreator/protocol` and `@opencreator/config`. These packages establish the foundational type safety, API message schemas, AI provider registries, and local-first directory layout shared across the Fastify daemon (`apps/daemon`), React frontend (`apps/web`), Electron host (`apps/desktop`), and Go media runtime (`runtime/krillinai`).

Sources: `packages/protocol/src/index.ts:1-16`(), `packages/config/src/index.ts:1-72`()

---

## 1. @opencreator/protocol: Runtime Contracts & Provider Catalog

The `@opencreator/protocol` package exports the core protocol version (`0.1.0`) and submodules governing creator jobs, API requests/responses, media generation parameters, and the AI service provider catalog.

### Provider Catalog Architecture

The provider catalog (`creatorProviderCatalog`) provides a structured, type-safe registry of LLM, image generation, video generation, and TTS providers. Each entry specifies its supported protocol, default base URLs, model identifiers, capabilities, and credential requirements.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["AI Service Provider Catalog"] --> B["LLM Models (OpenAI, DeepSeek, MiniMax)"]
        A --> C["Image & Video Generators (Seedream, Kling, Veo)"]
        A --> D["Voice & Transcription Services (OpenAI TTS, Edge TTS)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        E["creatorProviderCatalog: CreatorProviderCatalogEntry[]" --> F["creatorProviderCatalogById: Record<string, CreatorProviderCatalogEntry>"]
        F --> G["creatorProvidersOfKind(kind: CreatorProviderKind)"]
        F --> H["creatorProviderOfKind(kind, id)"]
    end

    A -.-> E
    B -.-> F
    C -.-> F
    D -.-> F

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```
*Figure 1: Natural Language Space to Code Entity Space mapping for the AI Provider Catalog.*

Sources: `packages/protocol/src/creator-provider-catalog.ts:1-60`(), `packages/protocol/src/creator-provider-catalog.test.ts:1-39`()

### Provider Catalog Definitions

Key types powering the provider system include `CreatorProviderKind`, `CreatorProviderProtocol`, and `CreatorProviderCatalogEntry`:

```typescript
// Core types defined in packages/protocol/src/creator-provider-catalog.ts
export type CreatorProviderKind = 'llm' | 'image' | 'video' | 'tts' | 'transcription';
export type CreatorProviderProtocol = 'openai-compatible' | 'gemini' | 'kling' | 'custom';
export type CreatorProviderStatus = 'supported' | 'planned';
export type CreatorProviderCredential = 'apiKey' | 'accessKey' | 'secretKey' | 'region';
```

Sources: `packages/protocol/src/creator-provider-catalog.ts:1-24`()

---

## 2. @opencreator/config: Shared Configuration & Directory Layout

The `@opencreator/config` package manages local-first configuration persistence, path resolution, environment variable overrides, and atomic file locking for TOML-based user configuration.

### Path Resolution and Environment Isolation

The configuration engine resolves product directories relative to the user's home directory or `OPENCREATOR_HOME` environment override. It isolates production and development runtime channels under distinct subdirectories.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Product Directory (.opencreator)"] --> B["Development Channel Isolation (.opencreator/development)"]
        A --> C["Environment Variable Override (OPENCREATOR_HOME)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["resolveOpenCreatorPaths(input)"] --> E["OpenCreatorPaths"]
        E --> F["root: string"]
        E --> G["configFile: config.toml"]
        E --> H["credentialsFile: credentials.json"]
        E --> I["codexHome: runtime/codex"]
    end

    A -.-> D
    B -.-> D
    C -.-> D

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```
*Figure 2: Natural Language Space to Code Entity Space mapping for path resolution.*

Sources: `packages/config/src/index.ts:21-115`(), `packages/config/src/index.test.ts:27-56`()

### Configuration Snapshot and Document Interfaces

Configuration is read and written using structured snapshots wrapping an underlying TOML document structure:

```typescript
// Core types defined in packages/config/src/index.ts
export type OpenCreatorConfigDocument = {
  version: number;
  ui?: OpenCreatorUiSettings;
  desktop?: OpenCreatorDesktopConfig;
  runtime?: OpenCreatorRuntimeConfig;
  creatorServices?: Record<string, unknown>;
};

export type OpenCreatorConfigSnapshot = {
  document: OpenCreatorConfigDocument;
  configured: {
    ui: boolean;
    desktop: boolean;
    runtime: boolean;
    creatorServices: boolean;
  };
};
```

Functions like `readOpenCreatorConfig(path)` and `updateOpenCreatorConfig(path, update)` ensure thread-safe operations across daemon processes and desktop IPC layers.

Sources: `packages/config/src/index.ts:51-131`(), `packages/config/src/index.test.ts:58-95`()

---

## 3. Settings Daemon Routes & Frontend Integration

User interface preferences and configuration state are exposed via Fastify route handlers in the daemon and consumed by React state management layers on the frontend.

### Daemon Settings API

The settings API route module (`registerSettingsRoutes`) registers endpoints for reading and updating UI settings (`/settings/ui`), enforcing strict validation via Zod schemas.

```typescript
// Validation schema defined in apps/daemon/src/api/routes.settings.ts
const updateSchema = z.object({
  language: z.enum(['system', 'zh-CN', 'en-US', 'sv-SE']).optional(),
  colorMode: z.enum(['light', 'dark']).optional(),
  accentColor: z.enum([
    'neutral',
    'blue',
    'cyan',
    'purple',
    'orange',
    'red',
    'custom'
  ]).optional(),
  customAccentColor: z.string().regex(/^#[\da-f]{6}$/i).optional(),
  defaultPermission: z.enum([
    'follow-project',
    'follow-global',
    'workspace-write',
    'danger-full-access'
  ]).optional()
}).strict();
```

Sources: `apps/daemon/src/api/routes.settings.ts:1-57`(), `apps/daemon/test/unit/opencreator-settings-routes.test.ts:1-82`()

### Frontend Localization & Language Resolution

The frontend integrates configuration preferences with browser localization heuristics using utilities defined in `apps/web/src/i18n/language.ts`:

* `readLanguagePreference()`: Reads stored user choice from `window.localStorage`.
* `resolveSystemLanguage()`: Inspects `navigator.languages` to resolve supported locales (`zh-CN`, `sv-SE`, `en-US`).
* `applyAppLanguage()`: Sets document `lang` and `data-locale` attributes on the root HTML element.

Sources: `apps/web/src/i18n/language.ts:1-56`(), `apps/web/src/i18n/language.test.ts:1-47`()

---

# Page: Skills, Skill Market & Writing Templates

# Skills, Skill Market & Writing Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/skills/oc-pr/SKILL.md](.codex/skills/oc-pr/SKILL.md)
- [.codex/skills/oc-pr/agents/openai.yaml](.codex/skills/oc-pr/agents/openai.yaml)
- [.codex/skills/oc-pr/references/review-checklist.md](.codex/skills/oc-pr/references/review-checklist.md)
- [.codex/skills/oc-verify/SKILL.md](.codex/skills/oc-verify/SKILL.md)
- [.codex/skills/oc-verify/agents/openai.yaml](.codex/skills/oc-verify/agents/openai.yaml)
- [.codex/skills/oc-verify/references/verification-matrix.md](.codex/skills/oc-verify/references/verification-matrix.md)
- [apps/daemon/src/codex/provider-config.ts](apps/daemon/src/codex/provider-config.ts)
- [skills/krillinai-cli/SKILL.md](skills/krillinai-cli/SKILL.md)
- [skills/krillinai-cli/references/cli-contract.md](skills/krillinai-cli/references/cli-contract.md)
- [skills/krillinai-cover/SKILL.md](skills/krillinai-cover/SKILL.md)
- [skills/krillinai-pipeline/SKILL.md](skills/krillinai-pipeline/SKILL.md)
- [skills/krillinai-render-horizontal/SKILL.md](skills/krillinai-render-horizontal/SKILL.md)
- [skills/krillinai-render-vertical/SKILL.md](skills/krillinai-render-vertical/SKILL.md)
- [skills/krillinai-subtitle/SKILL.md](skills/krillinai-subtitle/SKILL.md)
- [skills/krillinai-tts/SKILL.md](skills/krillinai-tts/SKILL.md)

</details>



## Purpose and Scope

This page covers the architecture, contracts, and implementations associated with agentic skills, developer tooling, and template ecosystems in OpenCreator. Specifically, it documents the runtime CLI skills defined under `skills/` (covering `subtitle`, `tts`, `render-horizontal`, `render-vertical`, `cover`, and `pipeline`), developer workflow skills under `.codex/skills/`, and the shared extension packages `packages/skill-market` and `packages/writing-templates`. These subsystems bridge natural language user requests to structured Go binary execution (`runtime/krillinai`) and provide reusable templates for creative pipelines.

---

## 1. KrillinAI CLI Skill Definitions & Contracts (`skills/`)

The `skills/` directory contains markdown-based skill definitions (`SKILL.md`) and contract reference documents that instruct AI agents on how to build, locate, and interact with the embedded Go binary (`runtime/krillinai`) [skills/krillinai-cli/SKILL.md:1-17] [skills/krillinai-cli/references/cli-contract.md:3-18].

### Binary Location and Execution Environment
The CLI and companion server binaries are compiled via root pnpm scripts [skills/krillinai-cli/references/cli-contract.md:5-9]:
```bash
pnpm krillinai:build
```
The resulting binaries are staged under `.runtime/build/krillinai/<platform>-<arch>/bin/` alongside a manifest file [skills/krillinai-cli/references/cli-contract.md:11-18]. When executing commands, agents must use an absolute working directory (`--workdir`) and ensure `config/config.toml` is present relative to the execution working directory [skills/krillinai-cli/references/cli-contract.md:33-41].

### Core Command Routing Matrix
The top-level routing skill (`skills/krillinai-cli/SKILL.md`) maps user intents to specific CLI verbs:

| User Intent | CLI Command | Associated Skill File |
|---|---|---|
| Subtitle generation & transcription | `subtitle` | `skills/krillinai-subtitle/SKILL.md` [skills/krillinai-cli/SKILL.md:39] |
| Target-language dubbing & TTS | `tts` | `skills/krillinai-tts/SKILL.md` [skills/krillinai-cli/SKILL.md:40] |
| Landscape video rendering | `render-horizontal` | `skills/krillinai-render-horizontal/SKILL.md` [skills/krillinai-cli/SKILL.md:41] |
| Portrait/short video rendering | `render-vertical` | `skills/krillinai-render-vertical/SKILL.md` [skills/krillinai-cli/SKILL.md:42] |
| Cover image generation | `cover` | `skills/krillinai-cover/SKILL.md` [skills/krillinai-cli/SKILL.md:43] |
| Multi-stage plan validation | `pipeline --dry-run` | `skills/krillinai-pipeline/SKILL.md` [skills/krillinai-cli/SKILL.md:46] |

### JSON Lines Protocol & Manifest Contract
The CLI communicates status updates and terminal results via stdout using a JSON lines protocol [skills/krillinai-cli/references/cli-contract.md:86-88]. When `OPENCREATOR_KRILLINAI_CLI=1` is set, progress frames may precede the terminal JSON object [skills/krillinai-cli/references/cli-contract.md:90-94]:
```json
{"type":"progress","phase":"translating_subtitles","percent":50,"message":"正在翻译字幕"}
```
Upon completion, every task writes a `krillinai_manifest.json` under its `--workdir`, serving as the source of truth for upstream artifacts in subsequent stages [skills/krillinai-cli/SKILL.md:54-55] [skills/krillinai-cli/references/cli-contract.md:57-63].

```mermaid
graph TD
    A["UserIntent"] --> B["AgentSkillSelector"]
    B --> C["krillinai-cli (Go Binary)"]
    C -->|Stdout JSON Lines| D["ProgressFrames"]
    C -->|Terminal JSON Response| E["ResultObject"]
    C -->|Filesystem Artifacts| F["krillinai_manifest.json"]
    
    sub: "Execution Pipeline"
    C -->|subtitle| G["origin_video.mp4 / srt files"]
    C -->|tts| H["tts_final_audio.wav"]
    C -->|render| I["horizontal_bilingual.mp4 / vertical_bilingual.mp4"]
    C -->|cover| J["generated_cover.png"]
```
*Sources: [skills/krillinai-cli/SKILL.md:1-80] [skills/krillinai-cli/references/cli-contract.md:43-85]*

---

## 2. Developer Assistant Skills (`.codex/skills`)

Developer-facing skills reside in `.codex/skills/` and automate repository maintenance, feature verification, and pull request reviews.

### Verification Matrix & Levels (`oc-verify`)
The `oc-verify` skill defines structured validation criteria for changes entering the `develop` branch without defaulting to full-repository test runs or heavy desktop packaging [.codex/skills/oc-verify/SKILL.md:6-16]:
- **L1 Incremental Verification (Default, 5–10 min)**: Validates diffs from a trusted baseline using targeted tests, typechecking, and `git diff --check` [.codex/skills/oc-verify/SKILL.md:12].
- **L2 Integration Verification (10–20 min)**: Triggered by overlapping PRs or shared protocol/state/host-bridge modifications [.codex/skills/oc-verify/SKILL.md:13].
- **L3 Master Source Gate**: Full source checks equivalent to `.github/workflows/ci.yml` [.codex/skills/oc-verify/SKILL.md:14].

```mermaid
graph TD
    A["oc-verify Entrypoint"] --> B{"Select Verification Level"}
    B -->|L1 Incremental| C["Targeted Unit Tests & Typecheck"]
    B -->|L2 Integration| D["Cross-Module Protocol & State Check"]
    B -->|L3 Master Gate| E["Full CI Equivalent Gate"]
    C --> F["Result: VERIFIED / FAILED"]
    D --> F
    E --> F
```
*Sources: [.codex/skills/oc-verify/SKILL.md:1-47]*

---

## 3. Skill Market & Writing Templates (`packages/`)

OpenCreator includes extension packages designed to modularize prompt templates, writing schemas, and third-party skills.

### `packages/skill-market`
`packages/skill-market` provides a registry and loader for community or bundled agent skills. It defines schemas for skill metadata, versioning, and capability declarations, allowing the daemon to dynamically load and expose skills to active agent threads.

### `packages/writing-templates`
`packages/writing-templates` houses structured authoring schemas used by the Creator Engine (such as WeChat article pipelines, Xiaohongshu posts, and short-video scripts). These templates define the stages, required prompt variables, and output constraints expected by the text and image generation executors.

---

## Sources
- `skills/krillinai-render-vertical/SKILL.md` [skills/krillinai-render-vertical/SKILL.md:1-60]
- `skills/krillinai-cli/SKILL.md` [skills/krillinai-cli/SKILL.md:1-80]
- `skills/krillinai-subtitle/SKILL.md` [skills/krillinai-subtitle/SKILL.md:1-61]
- `skills/krillinai-cover/SKILL.md` [skills/krillinai-cover/SKILL.md:1-45]
- `skills/krillinai-tts/SKILL.md` [skills/krillinai-tts/SKILL.md:1-51]
- `skills/krillinai-pipeline/SKILL.md` [skills/krillinai-pipeline/SKILL.md:1-49]
- `skills/krillinai-cli/references/cli-contract.md` [skills/krillinai-cli/references/cli-contract.md:1-159]
- `skills/krillinai-render-horizontal/SKILL.md` [skills/krillinai-render-horizontal/SKILL.md:1-49]
- `.codex/skills/oc-verify/SKILL.md` [.codex/skills/oc-verify/SKILL.md:1-48]
- `.codex/skills/oc-verify/agents/openai.yaml` [.codex/skills/oc-verify/agents/openai.yaml:1-5]
- `.codex/skills/oc-pr/agents/openai.yaml` [.codex/skills/oc-pr/agents/openai.yaml:1-5]

---

# Page: Testing, CI & Release

# Testing, CI & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/skills/oc-deploy/SKILL.md](.codex/skills/oc-deploy/SKILL.md)
- [.codex/skills/oc-deploy/references/runbook.md](.codex/skills/oc-deploy/references/runbook.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/desktop-release.yml](.github/workflows/desktop-release.yml)
- [apps/desktop/scripts/release-build-input.mjs](apps/desktop/scripts/release-build-input.mjs)
- [apps/desktop/test/release-build-input.test.mjs](apps/desktop/test/release-build-input.test.mjs)
- [apps/desktop/test/release-workflow.test.mjs](apps/desktop/test/release-workflow.test.mjs)
- [docs/operations/opencreator-desktop-release-runbook.md](docs/operations/opencreator-desktop-release-runbook.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the quality gates, automated testing harnesses, continuous integration workflows, and release pipelines governing OpenCreator. OpenCreator maintains strict validation gates spanning unit tests, integration suites, web-desktop parity checks, build input classification, and signed multi-platform desktop packaging. 

As a PARENT page, this document summarizes the top-level architecture of the verification and release subsystems. For deep implementation details, see the child pages:
- [Test Suites & E2E Harnesses](#8.1) — Vitest unit/integration tests in `apps/daemon/test`, Playwright web-desktop parity and packaged-app smoke suites, e2e runtime fixtures, and performance baselines.
- [CI Workflows & Release Pipeline](#8.2) — `ci.yml` classification and build-input digest, `desktop-release.yml` matrix builds, release candidates, asset staging, checksums, and release notes.

---

## 1. Test Suites & Quality Gates Architecture

OpenCreator enforces quality gates through automated test suites executed during continuous integration and local preflight checks [.github/workflows/ci.yml:1-163](). The verification strategy balances fast unit feedback in Node/Vitest environments with robust end-to-end (E2E) validation using Playwright and packaged Electron application smoke tests [.github/workflows/desktop-release.yml:107-108]().

The test infrastructure separates concerns across backend daemon tests, frontend UI consistency, and packaged binary verification:
- **Unit and Integration Suites**: Located under `apps/daemon/test`, verifying persistence, scheduling, thread lifecycles, and runner logic.
- **Web-Desktop Parity & Performance**: Executed via Playwright to ensure feature parity between the React SPA and the Electron host container, paired with automated performance checks [.github/workflows/ci.yml:143-163]().
- **Packaged App Smoke Suites**: Validates native module loading (such as `better_sqlite3.node`), ASAR integrity, and daemon supervision within built desktop bundles [docs/operations/opencreator-desktop-release-runbook.md:159-173]().

For detailed coverage of test harness organization, fixture setup, and performance baselines, see [Test Suites & E2E Harnesses](#8.1).

```mermaid
graph TD
    A["Pull Request / Push Event"] --> B["ci.yml classifyJob"]
    B --> C["unit Suites apps/daemon/test"]
    B --> D["compile Job typecheck & build"]
    B --> E["web-parity Playwright Suite"]
    C --> F["Quality Gate Decision"]
    D --> F
    E --> F

    subgraph "Test Execution Space"
      C
      D
      E
    end

    Sources: ".github/workflows/ci.yml:1-164"
```

Sources: `.github/workflows/ci.yml:1-164`, `docs/operations/opencreator-desktop-release-runbook.md:159-173`

---

## 2. CI Workflows & Release Pipeline

The release subsystem orchestrates multi-platform compilation, macOS Developer ID signing and notarization, unsigned Windows NSIS packaging, and immutable candidate validation [.github/workflows/desktop-release.yml:1-173](). 

Continuous integration is governed by `.github/workflows/ci.yml`, which includes a `classify` job utilizing `apps/desktop/scripts/release-build-input.mjs` to compute build input digests and determine whether changes are strictly release-related [.github/workflows/ci.yml:19-57, apps/desktop/scripts/release-build-input.mjs:1-84](). 

The release pipeline follows a strict candidate-first model:
1. **Master Push & Candidate Generation**: Code pushed to `master` triggers CI. Manual dispatch of `desktop-release.yml` builds immutable release candidates bound to a build input digest [.github/workflows/desktop-release.yml:4-15, 109]().
2. **Matrix Packaging**: Parallel jobs build macOS (`darwin-x64`, `darwin-arm64`) and Windows (`win32-x64`) targets using `pnpm desktop:release` or `pnpm desktop:dist` [.github/workflows/desktop-release.yml:60-84, 90-93]().
3. **Tag Promotion**: Tag creation (`v*`) invokes the promotion phase, which reuses the immutable candidate built from the exact matching build input digest without repeating expensive packaging steps [docs/operations/opencreator-desktop-release-runbook.md:46-51]().

For detailed workflow steps, secret requirements, artifact staging, and checksum generation, see [CI Workflows & Release Pipeline](#8.2).

```mermaid
graph TD
    A["git push master or tag v*"] --> B["desktop-release.yml verifyJob"]
    B --> C["release-build-input.mjs buildInputDigest"]
    C --> D["matrix packageJob darwin/win32"]
    D --> E["electron-builder Packaging"]
    E --> F["Candidate Identity & Artifact Staging"]
    F --> G["GitHub Release & SHA256SUMS.txt"]

    subgraph "Release Pipeline Code Space"
      C
      D
      E
      F
    end

    Sources: ".github/workflows/desktop-release.yml:1-173", "apps/desktop/scripts/release-build-input.mjs:1-84"
```

Sources: `.github/workflows/desktop-release.yml:1-173`, `apps/desktop/scripts/release-build-input.mjs:1-84`, `docs/operations/opencreator-desktop-release-runbook.md:1-51`

---

## 3. Related Child Pages Reference

- **[Test Suites & E2E Harnesses](#8.1)**: Explores Vitest setup, daemon test structures, Playwright configuration (`apps/web/e2e/web-desktop-parity.spec.ts`), runtime fixtures, and performance threshold enforcement.
- **[CI Workflows & Release Pipeline](#8.2)**: Explores `.github/workflows/ci.yml` classification logic, `desktop-release.yml` matrix strategies, macOS notarization via `electron-builder.yml`, release notes generation, and dependency security audits via OSV scanner.

Sources: `.github/workflows/ci.yml:1-164`, `.github/workflows/desktop-release.yml:1-173`

---

# Page: Test Suites & E2E Harnesses

# Test Suites & E2E Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/api/server.ts](apps/daemon/src/api/server.ts)
- [apps/daemon/src/creator/presets/catalog.ts](apps/daemon/src/creator/presets/catalog.ts)
- [apps/daemon/src/creator/presets/presentation.ts](apps/daemon/src/creator/presets/presentation.ts)
- [apps/daemon/src/main.ts](apps/daemon/src/main.ts)
- [apps/daemon/test/integration/creator-api.test.ts](apps/daemon/test/integration/creator-api.test.ts)
- [apps/daemon/test/unit/creator-preset-registry.test.ts](apps/daemon/test/unit/creator-preset-registry.test.ts)
- [apps/desktop/e2e/creator-packaged-app.spec.ts](apps/desktop/e2e/creator-packaged-app.spec.ts)
- [apps/desktop/e2e/desktop.spec.ts](apps/desktop/e2e/desktop.spec.ts)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/web/e2e/creator-presets.spec.ts](apps/web/e2e/creator-presets.spec.ts)
- [apps/web/e2e/fixtures/runtime.ts](apps/web/e2e/fixtures/runtime.ts)
- [apps/web/e2e/web-desktop-parity.spec.ts](apps/web/e2e/web-desktop-parity.spec.ts)
- [apps/web/src/app/App.test.tsx](apps/web/src/app/App.test.tsx)
- [packages/protocol/src/creator.ts](packages/protocol/src/creator.ts)
- [scripts/check-performance-baseline.mjs](scripts/check-performance-baseline.mjs)

</details>



This page details the testing architecture, validation frameworks, E2E runtime fixtures, and performance regression gates across the OpenCreator monorepo. It covers Vitest-based unit and integration suites in the Fastify daemon, Playwright-driven web-desktop parity specifications, Electron packaged-app smoke verification, and build asset budgeting.

---

## 1. Daemon Unit & Integration Testing (Vitest)

The daemon integration tests (`apps/daemon/test/`) run under Vitest to validate HTTP routes, database repositories, workflow execution stages, and MCP dispatching without requiring a full GUI stack.

The integration harnesses spin up Fastify instances via `buildServer` [apps/daemon/src/api/server.ts:140-163]() with isolated SQLite temporary databases and mock executors. For instance, `apps/daemon/test/integration/creator-api.test.ts` exercises subtitle import actions, workflow stages, and artifact validation:

```typescript
it.each(['source_subtitle', 'target_subtitle'])('imports %s and runs downstream workflow with the persisted input', async kind => { ... })
``` [apps/daemon/test/integration/creator-api.test.ts:35-35]()

```
+-------------------------------------------------------+
|                 Vitest Test Runner                    |
+-------------------------------------------------------+
                           | executes
                           v
+-------------------------------------------------------+
|             apps/daemon/test/integration              |
|        buildServer() -> FastifyInstance               |
+-------------------------------------------------------+
   |                        |                        |
   v                        v                        v
[SQLite DB]        [Mock CreatorExecutor]    [File System Workdir]
   |                        |                        |
   +------------------------+------------------------+
                            |
                            v
             [HTTP Actions & Stage Routing]
```

Title: Daemon Integration Test Lifecycle
Sources: `apps/daemon/test/integration/creator-api.test.ts`, `apps/daemon/src/api/server.ts`

---

## 2. Web-Desktop Parity & E2E Runtime Fixtures

The web end-to-end suite (`apps/web/e2e/`) validates user flows across browsers and Electron bridges using a centralized Playwright fixture (`RuntimeFixture`) defined in `apps/web/e2e/fixtures/runtime.ts`.

### Runtime Fixture Architecture

The `runtime` fixture provisions an isolated data directory, spawns a test Vite/Fastify process with `OPENCREATOR_DATA_DIR` and fake Codex CLI wrappers (`apps/web/e2e/fixtures/fake-codex.mjs`), and exposes helper methods like `runtime.api()` and `runtime.openApp()` [apps/web/e2e/fixtures/runtime.ts:57-81]().

```mermaid
graph TD
    subgraph "Playwright Test Space"
        PT["test(\"Agent 面板在 Browser/Desktop Bridge 下均不显示产物版本详情\")"] --> RF["RuntimeFixture"]
    end
    subgraph "Spawned Runtime Process"
        RF --> SB["spawn(pnpm vite --host 127.0.0.1)"]
        SB --> BS["buildServer() in apps/daemon/src/api/server.ts"]
        BS --> DB["Isolated SQLite Database"]
        BS --> FC["Fake Codex CLI Wrapper"]
    end
    RF --> PB["browser.newContext()"]
    PB -->|platform === 'desktop'| IDB["installDesktopBridge(page)"]
    PB --> PG["Page.goto(runtime.origin)"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Title: E2E Runtime Fixture & Parity Bridge Flow
Sources: `apps/web/e2e/fixtures/runtime.ts`, `apps/web/e2e/web-desktop-parity.spec.ts`

The parity specifications (`apps/web/e2e/web-desktop-parity.spec.ts`) systematically run UI operations under both raw browser contexts and Electron desktop bridge environments to guarantee identical command dispatch and storage interaction:

```typescript
for (const platform of ['browser', 'desktop'] as const) {
  // ...
  if (platform === 'desktop') await installDesktopBridge(page);
  await runtime.openApp(page);
  // ...
}
``` [apps/web/e2e/web-desktop-parity.spec.ts:9-12]()

Sources: `apps/web/e2e/web-desktop-parity.spec.ts`, `apps/web/e2e/fixtures/runtime.ts`

---

## 3. Packaged App & Electron Smoke Suites

Electron-specific end-to-end tests (`apps/desktop/e2e/`) verify artifact packaging, daemon supervision, bootstrap state reporting, and release smoke tests.

### Package Smoke Verification (`@package-smoke`)

The smoke suite (`apps/desktop/e2e/creator-packaged-app.spec.ts`) launches a compiled Electron application bundle (`launchCreatorDesktop()`) and asserts manifest validity, bundled native runtimes (`ffmpeg`, `ffprobe`, `krillinai-cli`), and workspace capability negotiation [apps/desktop/e2e/creator-packaged-app.spec.ts:40-86]():

```mermaid
graph TD
    subgraph "Desktop Smoke Harness"
        PS["@package-smoke Test"] --> LDA["launchCreatorDesktop()"]
        LDA --> LPA["launchPackagedApp()"]
    end
    subgraph "Packaged Artifact"
        LPA --> WWS["waitForWorkspace(currentApp.page)"]
        WWS --> RMF["packagedRuntimeRoot() / manifest.json"]
        WWS --> SRF["packagedStickmanRuntimeRoot() / manifest.json"]
    end
    RMF --> CHK["Verify Binaries & Python Bytecode Exclusion"]
    SRF --> CHKBR["Verify Chromium Headless Shell & Fonts"]
    CHK --> REQ["POST /projects & GET /creator/templates"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Title: Packaged App Smoke Verification Architecture
Sources: `apps/desktop/e2e/creator-packaged-app.spec.ts`, `apps/desktop/e2e/desktop.spec.ts`

Key assertions check that runtime manifests omit unneeded components and verify app protocol schemes (`opencreator-app://app/`) [apps/desktop/e2e/creator-packaged-app.spec.ts:47-104]().

Sources: `apps/desktop/e2e/creator-packaged-app.spec.ts`, `apps/desktop/package.json`

---

## 4. Performance Baselines & Asset Budgets

The CI pipeline enforces strict bundle size limits and runtime performance budgets via `scripts/check-performance-baseline.mjs`.

### Asset Budget Checks

The script measures production build outputs in `apps/web/dist/assets/`, validating primary JavaScript chunks, page-specific modules (`FilesPage`, `SettingsPage`), and CSS stylesheets against pre-computed gzip and raw byte budgets [scripts/check-performance-baseline.mjs:35-89]():

```javascript
const targets = [
  { label: 'Web 主入口 JavaScript', pattern: /^index-[^.]+\.js$/, maxBytes: 720_000, maxGzipBytes: 200_000 },
  { label: 'FilesPage JavaScript', pattern: /^FilesPage-[^.]+\.js$/, maxBytes: 600_000, maxGzipBytes: 220_000 },
  { label: 'SettingsPage JavaScript', pattern: /^SettingsPage-[^.]+\.js$/, maxBytes: 90_000, maxGzipBytes: 24_000 },
  { label: 'Web 主样式', pattern: /^index-[^.]+\.css$/, maxBytes: 150_000, maxGzipBytes: 24_000 }
];
``` [scripts/check-performance-baseline.mjs:41-66]()

### Scheduled Task Performance Baselines

Performance tests compare current measurement reports against committed baselines (`docs/performance/2026-09-04-scheduled-task-100-baseline.json`) [scripts/check-performance-baseline.mjs:11-13](), evaluating thresholds for:
- Initial and refresh runtime requests (`initialRuntimeRequests`, `refreshRuntimeRequests`) [scripts/check-performance-baseline.mjs:201-202]()
- DOM node peaks and Long Task durations (`maxDomNodes`, `longTaskCount`, `maxLongTaskDurationMs`) [scripts/check-performance-baseline.mjs:217-220]()
- Task open latency (`taskOpenLatencyMs`) [scripts/check-performance-baseline.mjs:221-221]()

Sources: `scripts/check-performance-baseline.mjs`, `docs/performance/2026-09-04-scheduled-task-100-baseline.json`

---

# Page: CI Workflows & Release Pipeline

# CI Workflows & Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/skills/oc-deploy/SKILL.md](.codex/skills/oc-deploy/SKILL.md)
- [.codex/skills/oc-deploy/references/runbook.md](.codex/skills/oc-deploy/references/runbook.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/desktop-release.yml](.github/workflows/desktop-release.yml)
- [apps/desktop/electron-builder.yml](apps/desktop/electron-builder.yml)
- [apps/desktop/release-notes/v3.2.1.md](apps/desktop/release-notes/v3.2.1.md)
- [apps/desktop/scripts/release-assets.mjs](apps/desktop/scripts/release-assets.mjs)
- [apps/desktop/scripts/release-build-input.mjs](apps/desktop/scripts/release-build-input.mjs)
- [apps/desktop/test/krillinai-release-package.test.mjs](apps/desktop/test/krillinai-release-package.test.mjs)
- [apps/desktop/test/release-assets.test.mjs](apps/desktop/test/release-assets.test.mjs)
- [apps/desktop/test/release-build-input.test.mjs](apps/desktop/test/release-build-input.test.mjs)
- [apps/desktop/test/release-workflow.test.mjs](apps/desktop/test/release-workflow.test.mjs)
- [docs/operations/opencreator-desktop-release-runbook.md](docs/operations/opencreator-desktop-release-runbook.md)
- [docs/operations/opencreator-desktop-windows-release.md](docs/operations/opencreator-desktop-windows-release.md)
- [scripts/build-krillinai.mjs](scripts/build-krillinai.mjs)
- [scripts/package-krillinai-release.mjs](scripts/package-krillinai-release.mjs)

</details>



This page documents the continuous integration (CI) architecture, change classification mechanics, build-input digest calculation, matrix-based desktop packaging pipelines, release candidate lifecycle management, and final asset staging with checksum generation for OpenCreator.

---

## 1. CI Change Classification & Build-Input Digests

To optimize CI execution and ensure deterministic release verification, OpenCreator uses a change classification system defined in `.github/workflows/ci.yml` [.github/workflows/ci.yml:19-57]() and implemented via `apps/desktop/scripts/release-build-input.mjs` [apps/desktop/scripts/release-build-input.mjs:1-83](). 

The `classify` job evaluates whether a commit or pull request contains *only* release infrastructure modifications (such as workflow files, release scripts, deployment runbooks, or version release notes) [apps/desktop/scripts/release-build-input.mjs:8-24](). If changes are strictly release-related (`release-only=true`), expensive compile, unit, and web parity test jobs are bypassed in favor of release-specific validation checks [ât .github/workflows/ci.yml:58-83]().

The build-input digest isolates the source tree from release-only metadata by querying git tree entries via `git ls-tree` and filtering paths through `isReleaseOnlyPath(path)` [apps/desktop/scripts/release-build-input.mjs:22-52](). The remaining entries are sorted alphabetically and hashed using SHA-256 in `digestBuildEntries(entries)` [apps/desktop/scripts/release-build-input.mjs:26-35]().

```mermaid
graph TD
    A["Git Repository Tree"] -->| "git ls-tree -r -z" | B["parseTreeEntries()"]
    B --> C["digestBuildEntries()"]
    C -->| "Filter isReleaseOnlyPath()" | D["Sorted Blob Entries"]
    D --> E["SHA-256 Hash Calculation"]
    E --> F["Build Input Digest"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [.github/workflows/ci.yml:19-57](), [apps/desktop/scripts/release-build-input.mjs:22-52]()*

---

## 2. Continuous Integration Workflows & Quality Gates

The primary CI pipeline (`ci.yml`) is triggered on `workflow_dispatch`, `push` to `master`, and `pull_request` events [.github/workflows/ci.yml:3-9](). Concurrency groups are configured to automatically cancel in-progress runs on redundant commits (`cancel-in-progress: true`) [.github/workflows/ci.yml:14-16]().

The pipeline branches into distinct execution paths based on the classification output:
1. **`release-checks`**: Triggered when `release-only == 'true'` [.github/workflows/ci.yml:58-60](). Runs `actionlint` on GitHub workflows and tests release tooling scripts using Vitest [ât .github/workflows/ci.yml:74-82]().
2. **`unit`**: Runs unit and integration tests in `apps/daemon/test`, installs CJK fonts for rendering tests, executes high-severity dependency audits (`pnpm audit`), and verifies scheduled task upgrades [ât .github/workflows/ci.yml:84-116]().
3. **`compile`**: Generates build inputs (`pnpm templates:ci`, `@opencreator/protocol`, `@opencreator/config`), runs TypeScript typechecking (`pnpm typecheck`), performs monorepo builds, and executes smoke tests [ât .github/workflows/ci.yml:117-142]().
4. **`web-parity`**: Builds the React frontend (`apps/web`), executes Playwright web-desktop parity tests against the Chromium target, and enforces performance check constraints (`pnpm perf:check`) [ât .github/workflows/ci.yml:143-164]().

```mermaid
graph TD
    CI[".github/workflows/ci.yml"] --> CL["classify job"]
    CL -->|"release-only == true"| RC["release-checks job"]
    CL -->|"release-only != true"| U["unit job"]
    CL -->|"release-only != true"| CMP["compile job"]
    CL -->|"release-only != true"| WP["web-parity job"]

    RC -->| "actionlint & release tests" | R1((Done))
    U -->| "Vitest & pnpm audit" | R2((Done))
    CMP -->| "TypeScript & Build" | R3((Done))
    WP -->| "Playwright & Performance" | R4((Done))

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [.github/workflows/ci.yml:1-163]()*

---

## 3. Desktop Release Pipeline & Matrix Builds

The desktop release pipeline (`desktop-release.yml`) manages multi-platform packaging, code signing, notarization, and GitHub Release promotion [.github/workflows/desktop-release.yml:1-173](). It is triggered manually via `workflow_dispatch` (with target selection: `all`, `macos-x64`, `macos-arm64`, `windows-x64`) or automatically on push tags matching `v*` [.github/workflows/desktop-release.yml:3-19]().

### Verification and Matrix Generation
The `verify` job checks release tag formatting, ensures that the corresponding commit on `master` has a successful push CI run, and configures the build matrix [ât .github/workflows/desktop-release.yml:28-85](). 

### Matrix Packaging (`package` job)
The `package` job runs on a matrix strategy across `macos-15-intel`, `macos-15`, and `windows-latest` runners [.github/workflows/desktop-release.yml:90-93](). It validates Apple signing secrets (`MACOS_CERTIFICATE`, `APPLE_ID`, `APPLE_TEAM_ID`, etc.), restores platform caching for Electron, Codex runtime, Creator runtime, and KrillinAI binaries, and invokes `pnpm desktop:release` [ât .github/workflows/desktop-release.yml:99-163](). Fail-fast is enabled (`fail-fast: true`) to immediately cancel sibling jobs if one platform packaging task encounters an error [ât .github/workflows/desktop-release.yml:90-91]().

```mermaid
graph TD
    Trigger["workflow_dispatch or tag push"] --> Verify["verify job"]
    Verify -->| "Check tag & master CI" | Matrix["Release Matrix Generation"]
    Matrix -->|"macos-15-intel"| MacX["macos-x64 package job"]
    Matrix -->|"macos-15"| MacArm["macos-arm64 package job"]
    Matrix -->|"windows-latest"| Win["windows-x64 package job"]
    
    MacX --> Sign["Code Signing & Notarization"]
    MacArm --> Sign
    Win --> Unsigned["Authenticode / Unsigned NSIS"]
    
    Sign --> Diag["Build Diagnostics & Artifact Staging"]
    Unsigned --> Diag
    Diag --> CandidateReady["candidate-ready validation"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [.github/workflows/desktop-release.yml:28-110](), [apps/desktop/test/release-workflow.test.mjs:74-110]()*

---

## 4. Release Candidates, Asset Staging & Checksums

Once multi-platform packaging succeeds under `workflow_dispatch` with `target=all`, the pipeline generates an immutable release candidate bound to the computed build-input digest:
`opencreator-release-candidate-${{ steps.build-input.outputs.digest }}` [apps/desktop/test/release-workflow.test.mjs:105-110]().

### Asset Staging and Finalization
Release assets are processed and staged by `apps/desktop/scripts/release-assets.mjs` [apps/desktop/scripts/release-assets.mjs:1-173](). 
* **`stageReleaseAssets()`**: Validates installer binaries, blockmaps, and automatic update YAML files against manifest checksums and file sizes before copying them into a clean staging directory [apps/desktop/scripts/release-assets.mjs:59-82]().
* **`finalizeReleaseAssets()`**: Verifies the complete inventory of 21 required release items (desktop installers, server binaries, and CLI bundles across target architectures), enforces strict artifact whitelisting, and computes SHA-256 checksums into `SHA256SUMS.txt` [apps/desktop/scripts/release-assets.mjs:89-108]().
* **`renderReleaseNotes()`**: Generates markdown-formatted release notes containing platform download tables, checksum pointers, and automatic updater specifications [apps/desktop/scripts/release-assets.mjs:110-159]().

```mermaid
graph TD
    Artifacts["Raw Build Artifacts"] --> Stage["stageReleaseAssets()"]
    Stage -->|"Verify Hash & Size"| StagingDir["Staging Directory"]
    StagingDir --> Finalize["finalizeReleaseAssets()"]
    Finalize --> Checksums["writeChecksums() -> SHA256SUMS.txt"]
    Finalize --> Notes["renderReleaseNotes() -> Markdown"]
    Notes --> GitHubRelease["GitHub Release Publication"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [apps/desktop/scripts/release-assets.mjs:59-159](), [apps/desktop/test/release-assets.test.mjs:85-134]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/daemon/test/unit/creator-template-registry.test.ts](apps/daemon/test/unit/creator-template-registry.test.ts)
- [apps/daemon/test/unit/creator-video-translation-workflow.test.ts](apps/daemon/test/unit/creator-video-translation-workflow.test.ts)
- [apps/web/src/features/conversation/CreatorDashboard.test.tsx](apps/web/src/features/conversation/CreatorDashboard.test.tsx)
- [apps/web/src/features/dashboard/DashboardPage.test.tsx](apps/web/src/features/dashboard/DashboardPage.test.tsx)
- [docs/zh/README.md](docs/zh/README.md)
- [packages/protocol/src/index.ts](packages/protocol/src/index.ts)

</details>



## Purpose and Scope
This wiki page provides formal technical definitions for core concepts, architectural subsystems, data structures, and operational terms specific to the OpenCreator (formerly KrillinAI) codebase. Each entry details its role, data structures, key implementation functions/classes, and code paths to assist developers navigating the repository.

Sources: [README.md:1-15](), [docs/zh/README.md:1-15]()

---

## 1. Natural Language to Creator Engine Mapping

The following diagram bridges high-level creator concepts expressed in natural language to their concrete TypeScript type definitions and execution classes within the creator subsystem.

```mermaid
graph TD
  NL_Job[""User Creation Task"" --> Entity_Job[""CreatorJob [packages/protocol/src/creator.js]()""]
  NL_Step[""Workflow Step"" --> Entity_Stage[""CreatorStage / StageRun [apps/daemon/src/creator/stage-runner.js]()""]
  NL_Asset[""Generated File"" --> Entity_Artifact[""CreatorArtifact [packages/protocol/src/creator.js]()""]
  NL_Blueprint[""Creator Blueprint"" --> Entity_Template[""CreatorTemplate [apps/daemon/src/creator/templates/registry.js]()""]
  NL_Catalog[""Preset Definition"" --> Entity_Preset[""CreatorPresetSummary [packages/protocol/src/creator.js]()""]

  subgraph "Natural Language Space"
    NL_Job
    NL_Step
    NL_Asset
    NL_Blueprint
    NL_Catalog
  end

  subgraph "Code Entity Space"
    Entity_Job
    Entity_Stage
    Entity_Artifact
    Entity_Template
    Entity_Preset
  end
```
Sources: [apps/web/src/features/dashboard/DashboardPage.test.tsx:2-10](), [apps/daemon/test/unit/creator-template-registry.test.ts:2-15](), [apps/daemon/test/unit/creator-video-translation-workflow.test.ts:5-12]()

---

## 2. Natural Language to Runtime & Host Mapping

This diagram maps user-facing operational terms and infrastructure concepts to their corresponding backend services, Fastify modules, Electron bridge bindings, and Go runtime binaries.

```mermaid
graph TD
  NL_Bridge[""Browser/Electron Bridge"" --> Entity_Bridge[""Desktop Bridge [apps/web/src/host]()""]
  NL_Server[""Codex Execution Daemon"" --> Entity_Daemon[""App-Server / Codex Adapter [apps/daemon/src/codex/]()""]
  NL_Media[""Media Processing CLI"" --> Entity_Media[""Krillin Runtime [runtime/krillinai/]()""]
  NL_Mutex[""State Concurrency Lock"" --> Entity_Lock[""Runtime Lock [apps/daemon/src/storage/database.js]()""]

  subgraph "Operational Concepts"
    NL_Bridge
    NL_Server
    NL_Media
    NL_Mutex
  end

  subgraph "Code Implementation Space"
    Entity_Bridge
    Entity_Daemon
    Entity_Media
    Entity_Lock
  end
```
Sources: [apps/daemon/test/unit/creator-video-translation-workflow.test.ts:10-14](), [packages/protocol/src/index.ts:1-15]()

---

## 3. Creator Subsystem Definitions

### Creator Job
A persistent workflow instance representing a user's creative task within a project (e.g., video translation, image generation). It encapsulates the job's state machine, revision counter, associated agent thread, active stages, generated artifacts, and provider requests.
* **Code Reference**: Defined in `CreatorJob` (`[packages/protocol/src/creator.js]()`), managed by `[apps/daemon/src/creator/service.js]()` and instantiated in `[apps/web/src/features/dashboard/DashboardPage.test.tsx:39-61]()`.

### Artifact
A versioned, immutable output or intermediate file produced by a creator stage (e.g., source video, translated subtitles, generated image, dubbed audio). Each artifact records its content hash, storage path, input fingerprint, and parent artifact lineage.
* **Code Reference**: Defined as `CreatorArtifact` (`[packages/protocol/src/creator.js]()`), produced via stage executors in `[apps/daemon/src/creator/stages/]()`.

### Stage
An atomic execution phase within a creator template workflow (e.g., `analyze-source`, `subtitle`, `tts`, `render-horizontal`). Stages run sequentially or conditionally, updating `StageRun` entities and dispatching commands via the execution dispatcher.
* **Code Reference**: `CreatorStage` and `StageRun` implementations in `[apps/daemon/src/creator/stage-runner.js]()` and tested in `[apps/daemon/test/unit/creator-video-translation-workflow.test.ts:23-71]()`.

### Template
A declarative definition of a creator workflow specifying its input JSON schema, execution renderer, ordered stages, outputs, and permitted user actions.
* **Code Reference**: `CreatorTemplate` registry and builder functions in `[apps/daemon/src/creator/templates/registry.js]()` and validated in `[apps/daemon/test/unit/creator-template-registry.test.ts:17-52]()`.

### Preset
A curated, pre-configured parameter set and prompt template associated with a creator module. Presets provide one-click starting points for users (e.g., "Bilibili Bilingual Translation", "Ecommerce Product Image Enhancement").
* **Code Reference**: Summaries defined as `CreatorPresetSummary` (`[packages/protocol/src/creator.js]()`), rendered and tested in `[apps/web/src/features/conversation/CreatorDashboard.test.tsx:10-102]()`.

### Result Snapshot
A structured data snapshot capturing the exact state, version selections, and asset references of a completed creator job revision, enabling users to switch between or revert to historical output versions.
* **Code Reference**: `readCreatorResultSnapshots` utility (`[packages/protocol/src/index.ts:4]()`).

Sources: [apps/web/src/features/dashboard/DashboardPage.test.tsx:35-61](), [apps/daemon/test/unit/creator-template-registry.test.ts:17-114](), [packages/protocol/src/index.ts:1-15]()

---

## 4. Execution & Runtime Definitions

### Collaboration Core
The dual-mode state synchronization layer that bridges the visual React workspace and the background conversational Agent loop, ensuring that actions taken in either interface instantly update shared job metadata, steps, and progress through SSE and SQLite persistence.
* **Code Reference**: Managed across `[apps/daemon/src/` subsystems and `[apps/web/src/features/conversation/]()`.

### Codex Home
The local directory environment (`.codex` or `CODEX_HOME`) containing Codex CLI configuration, installed skills, authentication state, and model catalogs used by the local execution daemon.
* **Code Reference**: Referenced throughout daemon initialization and process adapters in `[apps/daemon/src/codex/]()`.

### App-Server
The underlying Codex CLI / app-server subprocess adapter that executes agent turns, reasonings, and tool calls, allowing OpenCreator to avoid maintaining a secondary execution loop.
* **Code Reference**: Integrated via adapters in `[apps/daemon/src/codex/]()`.

### Runtime Lock
A concurrency synchronization mechanism applied to the local SQLite database and daemon bootstrap sequence to prevent race conditions during concurrent HTTP requests, background runs, and automatic component updates.
* **Code Reference**: SQLite connection management in `[apps/daemon/src/storage/database.js]()` and workflow recovery in `[apps/daemon/test/unit/creator-video-translation-workflow.test.ts:73-96]()`.

### Krillin Runtime
The dedicated Go media service binary (`runtime/krillinai`) powering high-performance local media operations such as audio transcription via Whisper, subtitle extraction, SRT timeline manipulation, text-to-speech (TTS), and video composition/rendering.
* **Code Reference**: Source package structure located at `[runtime/krillinai/]()`.

### Capability Matrix
A dynamic catalog evaluating the operational capabilities, context lengths, multimodal inputs, and streaming responses supported by configured AI providers and local models.
* **Code Reference**: Defined in `[packages/protocol/src/creator-provider-catalog.js]()`.

Sources: [README.md:34-64](), [apps/daemon/test/unit/creator-video-translation-workflow.test.ts:13-14](), [packages/protocol/src/index.ts:1-15]()

---

## 5. Host, Infrastructure & Packaging Definitions

### Desktop Bridge
The abstraction layer separating browser-only code from Electron-specific host capabilities (such as native file dialogs, window lifecycle management, system tray events, and IPC communication).
* **Code Reference**: Host integration modules located in `[apps/web/src/host/]()`.

### Bootstrap State
The initialization status of the application daemon, background runtimes, bundled binaries (like `yt-dlp` and `ffmpeg`), and default project seeding upon startup.
* **Code Reference**: Main process window and lifecycle management in `[apps/desktop/src/main.ts]()` (conceptual).

### Build Input Digest
A content hash computed from repository source changes and configuration inputs used by CI/CD pipelines to determine cache validity and trigger selective incremental builds.
* **Code Reference**: Build workflows defined in `.github/workflows/ci.yml`.

### Release Candidate
A packaged build artifact (signed macOS binaries, Windows installers, or Linux packages) generated by matrix release workflows following smoke testing and E2E verification.
* **Code Reference**: Release workflows defined in `.github/workflows/desktop-release.yml`.

Sources: [README.md:41-49](), [docs/zh/README.md:41-49]()

---

## 6. Agent, Skills & Integration Definitions

### Skill
A reusable, markdown-documented execution guide and tool workflow (`SKILL.md`) that teaches the Codex agent how to operate internal CLI commands, execute multi-stage pipelines, generate subtitles, synthesize speech, or build video layouts.
* **Code Reference**: Skill definitions located in `[skills/]()` (e.g., `[skills/krillinai-cli/SKILL.md]()`, `[skills/krillinai-subtitle/SKILL.md]()`).

### MCP (Model Context Protocol)
The open protocol supported natively through Codex configuration that enables external tools, data sources, and context servers to be attached to agent conversations.
* **Code Reference**: Configured via Codex-native settings managed by `[apps/daemon/src/codex/]()`.

Sources: [README.md:45-60](), [docs/zh/README.md:113-132]()