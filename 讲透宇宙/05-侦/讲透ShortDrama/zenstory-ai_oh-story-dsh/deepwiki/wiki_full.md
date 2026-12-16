# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.md
- README_EN.md
- docs/ARCHITECTURE.md
- package.json

</details>



`@oh-story/dsh` is a Cordis plugin for DeepSeek Harness (DSH) that embeds novel, short-drama, interactive game, and video-recap creative workbenches directly into DSH chat sessions [README.md:15-16](), [docs/ARCHITECTURE.md:1-3](). It bridges specialized creative writing pipelines and production runtimes with the core harness infrastructure of DSH [README.md:15]().

Sources: [README.md:15-16](), [docs/ARCHITECTURE.md:1-3]()

---

## High-Level Topology

The system is organized into a monorepo containing server-side Host contributions, client-side Browser workbenches, and pinned upstream knowledge assets [docs/ARCHITECTURE.md:3-4](). 

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        H1["Host Entry (Server-side Plugin)"]
        B1["Browser Entry (Creative Workbenches)"]
        K1["Pinned Knowledge Assets"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        H2["packages/dsh-plugin/src/ (Cordis Context & Routes)"]
        B2["packages/dsh-plugin/src/browser/ (shell.overlay & Workbenches)"]
        K2["packages/knowledge/ (Skills, Manifests & Parity)"]
    end

    H1 --> H2
    B1 --> B2
    K1 --> K2
```
*Figure 1: Topology bridging natural language domains to code entities.*

Sources: [docs/ARCHITECTURE.md:3-4](), [package.json:1-52]()

---

## Ownership Boundary

DSH and `@oh-story/dsh` maintain a strict ownership boundary. DSH retains authority over durable storage, conversation loops, model selection, tool execution, and approval workflows, while the plugin contributes domain-specific skills, project contracts, and workspace UI workbenches [docs/ARCHITECTURE.md:5-17]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        DSH_Core["DSH Harness Core"]
        Plugin_Layer["Oh Story Plugin Layer"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        DSH_Code["SessionStore, AgentLoop, ToolDispatcher, ApprovalGate"]
        Plugin_Code["shell.overlay, SkillProviders, ProjectContracts"]
    end

    DSH_Core --> DSH_Code
    Plugin_Layer --> Plugin_Code
```
*Figure 2: Ownership boundary mapping DSH runtime components to plugin UI seats.*

Sources: [docs/ARCHITECTURE.md:5-17]()

---

## Child Pages

For detailed technical specifications, explore the child pages:
- **1.1. Getting Started and Repository Layout**: Monorepo layout, prerequisites, environment setup, and key execution scripts. For details, see [Getting Started and Repository Layout](#1.1).
- **1.2. Ownership Boundary and Design Principles**: Detailed breakdown of DSH vs. plugin responsibilities, fail-closed validation, and single source of truth Markdown design. For details, see [Ownership Boundary and Design Principles](#1.2).
- **1.3. Demos and Screenshots**: Workbench demo assets, generation scripts, and fixture mocks. For details, see [Demos and Screenshots](#1.3).

Sources: [package.json:1-52](), [docs/ARCHITECTURE.md:5-17]()

---

# Page: Getting Started and Repository Layout

# Getting Started and Repository Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .gitattributes
- .gitignore
- .npmrc
- CONTRIBUTING.md
- package.json

</details>



## Purpose and Scope

This document details the monorepo layout, environment prerequisites, configuration steps, and script execution pipeline for `oh-story-dsh` (`@oh-story/dsh`). It outlines how the repository is structured across core packages (`packages/dsh-plugin`, `packages/knowledge`), utility scripts (`scripts/`), and documentation (`docs/`), providing developers with the foundational workflows required to install, build, configure, and verify the codebase.

Sources: [`CONTRIBUTING.md:1-70`](), [`package.json:1-52`]()

---

## Monorepo Layout and Architecture

The `oh-story-dsh` repository is organized as a pnpm workspace monorepo. The layout cleanly separates the DSH Cordis plugin runtime package, the pinned upstream knowledge assets, verification scripts, and release documentation.

```
oh-story-dsh/
├── packages/
│   ├── dsh-plugin/         # Cordis plugin runtime (Host & Browser entries)
│   └── knowledge/          # Pinned upstream skill suites & asset manifests
├── scripts/                # Verification, demo rendering, and asset sync utilities
├── docs/                   # Architectural guides, validation specs, and imagery
├── package.json            # Workspace root configuration and unified scripts
└── .env.example            # Environment variable template
```

The monorepo maps conceptual creative workbenches and upstream assets to concrete code entities and package directories. The diagram below bridges the natural language concepts of the workspace to their exact code entity paths and automation scripts.

```mermaid
graph TD
    Root["Root Workspace (oh-story-dsh)"] --> DshPlugin["packages/dsh-plugin"]
    Root --> Knowledge["packages/knowledge"]
    Root --> Scripts["scripts/"]
    Root --> Docs["docs/"]

    DshPlugin --> HostEntry["Host Entry & Cordis Registrations"]
    DshPlugin --> BrowserEntry["Browser Entry & Workbenches"]

    Knowledge --> StoryAssets["oh-story/ (Novel Workbenches)"]
    Knowledge --> DramaAssets["drama/ (Short Drama Production)"]
    Knowledge --> GameAssets["novel-to-game/ (Game Studio)"]
    Knowledge --> VideoAssets["video-recap/ (Video Studio)"]

    Scripts --> SyncScripts["sync-*.ts (Asset Syncing)"]
    Scripts --> CheckScripts["check-*.ts (Parity & Boundary Checks)"]
    Scripts --> TestScripts["native-dsh-*.ts (DSH Smoke & Real Tests)"]
    Scripts --> DemoScripts["render-workbench-demo.ts"]
```

Sources: [`CONTRIBUTING.md:34-47`](), [`package.json:1-52`]()

---

## Prerequisites and Installation

Building and contributing to `oh-story-dsh` requires specific runtime environments, package managers, and binary tools configured on the host machine.

### Environment Prerequisites
* **Node.js**: Version `24.0.0` or higher (`engines.node` enforcement) [`package.json:9-11]()`.
* **pnpm**: Version `11.7.0` (`packageManager` specification) [`package.json:8-8]()`.
* **Python 3**: Required for upstream drama skill validation and self-checks. The interpreter path can be customized via `DRAMA_PYTHON` [`CONTRIBUTING.md:7-7]()`.
* **Google Chrome**: Required exclusively for native DSH Web end-to-end integration tests (`@playwright/test`) [`CONTRIBUTING.md:8-8](), [`package.json:43-43]()`.

### Installation
To install workspace dependencies with strict lockfile enforcement:

```bash
pnpm install --frozen-lockfile
```

Sources: [`CONTRIBUTING.md:3-12`](), [`package.json:8-11`]()

---

## Environment Configuration

The runtime relies on environment variables for API authentication when interacting with large language models during test suites or demo generation. 

1. Copy the environment template file to create a local configuration:
   ```bash
   cp .env.example .env.local
   ```
2. Populate the required `DEEPSEEK_API_KEY` in `.env.local` [`pkg: .env.example:1-3]()`:
   ```env
   DEEPSEEK_API_KEY=your_actual_api_key_here
   ```

*Security Note*: Never commit `.env` or `.env.local` files to version control. For CI/CD or automated pipelines, keys can also be supplied dynamically via credential files (e.g., `DEEPSEEK_API_KEY_FILE=/path/to/key`) [`CONTRIBUTING.md:1-2, 28-32`]()`.

Sources: [`.env.example:1-3`](), [`CONTRIBUTING.md:1-32`]()

---

## Key pnpm Scripts and Verification Pipeline

The root `package.json` defines a tiered verification and build script suite. These scripts enforce code quality, static typing, asset integrity, and DSH boundary constraints.

```mermaid
graph TD
    UserCmd["pnpm verify"] --> Lint["pnpm lint"]
    UserCmd --> TypeCheck["pnpm typecheck"]
    UserCmd --> AssetsCheck["pnpm assets:check"]
    UserCmd --> Boundary["pnpm dsh:boundary"]
    UserCmd --> UnitTests["pnpm test:unit"]
    UserCmd --> Build["pnpm build"]

    ReleaseCmd["pnpm verify:release"] --> Verify["pnpm verify"]
    ReleaseCmd --> DshSmoke["pnpm test:dsh (Playwright Smoke)"]

    RealCmd["pnpm test:dsh:real"] --> RealProvider["scripts/native-dsh-real.ts"]
```

### Script Reference Table

| Script Command | Target / Implementation | Description |
| :--- | :--- | :--- |
| `pnpm dev` / `build:dsh-plugin` | `packages/dsh-plugin` [`package.json:13-14]()` | Compiles the DSH plugin bundle. |
| `pnpm verify` | Root aggregate [`package.json:36-36]()` | Runs linting, typechecking, upstream parity, boundary checks, unit tests, and workspace build. |
| `pnpm verify:release` | Release gate [`package.json:38-38]()` | Executes full verification followed by native DSH Web Playwright smoke integration tests. |
| `pnpm test:contract` | Workspace-wide [`package.json:20-20]()` | Validates cross-scope services using real Cordis Context/Fiber bindings. |
| `pnpm test:dsh` | `scripts/native-dsh-smoke.ts` [`package.json:21-22]()` | Packs and installs the plugin into an isolated DSH Web instance, validating sessions, skills, roles, and UI. |
| `pnpm test:dsh:real` | `scripts/native-dsh-real.ts` [`package.json:23-23]()` | Runs live provider compatibility observation using `DEEPSEEK_API_KEY` [`CONTRIBUTING.md:25-30]()`. |
| `pnpm assets:check` | `scripts/check-*-parity.ts` [`package.json:34-34]()` | Asserts hash integrity across upstream knowledge asset manifests. |
| `pnpm dsh:boundary` | `scripts/check-dsh-boundary.ts` [`package.json:35-35]()` | Enforces ownership boundaries between DSH core and plugin packages. |

Sources: [`CONTRIBUTING.md:14-32`](), [`package.json:12-40`]()

---

# Page: Ownership Boundary and Design Principles

# Ownership Boundary and Design Principles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.md
- docs/ARCHITECTURE.md

</details>



## Purpose and Scope
This page defines the structural and architectural boundaries between **DeepSeek Harness (DSH)** and the `@oh-story/dsh` Cordis plugin. It outlines the distribution of responsibilities across the Host and Browser surfaces, details core architectural doctrines (such as **creator-first Markdown as the single source of truth**, **no sidecar runtime**, and **fail-closed validation**), and establishes how natural language creative intent maps to code entities within the codebase.

Sources: `docs/ARCHITECTURE.md:1-53` [docs/ARCHITECTURE.md]()

---

## 1. Ownership Boundary: DSH vs. `@oh-story/dsh` Plugin

The system architecture cleanly separates infrastructure, session orchestration, and agent execution—owned entirely by DSH—from creative domain models, specialist personas, skill suites, and workbench interfaces—contributed by the plugin.

### Surface Ownership Matrix

| Surface / Domain | Owner | Code / Architectural Reference |
| --- | --- | --- |
| Workspace, Session, and Durable History | DeepSeek Harness | `docs/ARCHITECTURE.md:9-9` [docs/ARCHITECTURE.md]() |
| Agent Loop, Provider, Model, and Credentials | DeepSeek Harness | `docs/ARCHITECTURE.md:10-10` [docs/ARCHITECTURE.md]() |
| Presets, Sandboxes, Tools, Permissions, and Approvals | DeepSeek Harness | `docs/ARCHITECTURE.md:11-11` [docs/ARCHITECTURE.md]() |
| Chat, Trajectory, Todo, and Composer UI | DeepSeek Harness | `docs/ARCHITECTURE.md:12-12` [docs/ARCHITECTURE.md]() |
| Novel Craft and Specialist Personas | Pinned Oh Story Skills & Roles | `docs/ARCHITECTURE.md:13-13` [docs/ARCHITECTURE.md]() |
| Short-Drama Workflow & Project Contracts | Pinned Drama Skills | `docs/ARCHITECTURE.md:14-14` [docs/ARCHITECTURE.md]() |
| Interactive-Game Workflow & Artifact Contracts | Pinned NovelToGame Skills | `docs/ARCHITECTURE.md:15-15` [docs/ARCHITECTURE.md]() |
| Video-Recap Workflow & Artifact Contracts | Pinned Video-Recap Skills | `docs/ARCHITECTURE.md:16-16` [docs/ARCHITECTURE.md]() |
| Creative File Tree, Editor, Production Projection, Game/Video Previews | `@oh-story/dsh` Browser Contribution | `docs/ARCHITECTURE.md:17-17` [docs/ARCHITECTURE.md]() |

Sources: `docs/ARCHITECTURE.md:5-18` [docs/ARCHITECTURE.md]()

### Natural Language Space to Code Entity Space: Ownership Topology

The following diagram maps the high-level conceptual surfaces (Natural Language Space) to their concrete implementation classes and runtime modules (Code Entity Space) within the DSH and Cordis plugin architecture.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        DSHCore["DSH Session & Agent Core"]
        CreativeDomain["Domain Craft & Workbenches"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CordisHost["Cordis Context Host Entry"]
        BrowserShell["Browser shell.overlay Workbench"]
        WorkspaceRoutes["Session-Scoped File Routes"]
        SkillProviders["Pinned Skill Suites"]
    end

    DSHCore --> CordisHost
    DSHCore --> WorkspaceRoutes
    CreativeDomain --> BrowserShell
    CreativeDomain --> SkillProviders

    subgraph Details ["Key Components"]
        CordisHost -->|Registers| SkillProviders
        CordisHost -->|Serves| WorkspaceRoutes
        BrowserShell -->|Renders| WorkspaceRoutes
    end
```

Sources: `docs/ARCHITECTURE.md:19-40` [docs/ARCHITECTURE.md]()

---

## 2. Creator-First Markdown as the Single Source of Truth

A foundational design principle of `@oh-story/dsh` is that **Markdown documents written and edited by creators and agents form the sole source of truth**. 

### Architectural Implications
- **No Secondary Project Database**: There is no SQLite database, MongoDB instance, or separate key-value store managing project state. All assets, scripts, storyboards, and prompts reside directly in the workspace file hierarchy [docs/ARCHITECTURE.md:33-33]().
- **Short-Drama Five-Document Contract**: For short-drama projects, episodes maintain up to five creator-first Markdown documents (`剧本.md`, `视觉设定.md`, `分镜.md`, `图片提示词.md`, `视频提示词.md`). Empty documents or nominal intermediate states are never artificially backfilled [docs/ARCHITECTURE.md:33-33]().
- **Assembly Downstream**: Downstream deliverables (such as `剪辑单.md` for editing decisions) record which frames of existing footage enter the cut, but do not replace the core creative documents as truth [docs/ARCHITECTURE.md:33-33]().

```mermaid
graph LR
    subgraph CreatorSpace ["Creator / Agent Space"]
        MarkdownFiles["Markdown Files (剧本.md, 分镜.md, etc.)"]
    end

    subgraph RuntimeProjection ["Runtime Projection"]
        Parser["Parser & Document Projection"]
        BrowserUI["Browser Production Workbench"]
    end

    subgraph Downstream ["Downstream Execution"]
        EditDoc["剪辑单.md (Editing Decisions)"]
        ProductionTool["short-drama-produce / edit"]
    end

    MarkdownFiles -->|Read & Parse| Parser
    Parser -->|Render State| BrowserUI
    MarkdownFiles -->|Reference| EditDoc
    EditDoc -->|Feed Execution| ProductionTool
```

Sources: `docs/ARCHITECTURE.md:33-34` [docs/ARCHITECTURE.md](), `CHANGELOG.md:18-20` [CHANGELOG.md]()

---

## 3. No Sidecar Runtime Architecture

The plugin strictly avoids running background daemons, sidecar HTTP servers, or external microservices. 

### Execution Model
- **Cordis Integration**: All server-side logic is registered directly into the DeepSeek Harness Cordis context as skill providers, tool hooks, and HTTP route handlers [docs/ARCHITECTURE.md:21-31]().
- **Direct Agent Filesystem Usage**: Prose guards, preview handlers, and file routers resolve against the live Agent's DSH `FileSystem`. Their operational view matches native tool execution under local, sandboxed, and remote providers [docs/ARCHITECTURE.md:37-37]().
- **Process-Only API Keys**: Credentials for third-party media generation (such as OpenAI, Volcengine/Seedance, and MiniMax) remain strictly in host process environment variables and are never stored in project files or exposed through UI inspection surfaces [README.md:111-126]().

Sources: `docs/ARCHITECTURE.md:21-38` [docs/ARCHITECTURE.md](), `README.md:111-126` [README.md]()

---

## 4. Fail-Closed Validation and Trust Boundaries

Security and stability are enforced through strict, fail-closed validation checks across routes, file resolution, and tool execution.

### Key Security & Validation Mechanisms
- **Path Escape Rejection**: The bundled reference reader and file routes enforce rigorous path canonicalization. Any attempt to traverse outside permitted directories (e.g., escaping `packages/knowledge` or workspace roots) is rejected immediately [docs/ARCHITECTURE.md:35-37]().
- **Shadowing Protection**: Scoped tools verify that same-name plugins or tools do not shadow core reference readers, failing closed if ambiguity occurs [docs/ARCHITECTURE.md:35-35]().
- **Trust Boundaries**: File and media routes apply identical Host, Origin, and Fetch Metadata trust boundaries as DSH's native browser APIs. Explicit non-loopback authorities must be declared via `trustedHosts` [docs/ARCHITECTURE.md:37-37]().
- **Size and Range Limits**: Media preview routes enforce read-only access, extension allowlists, HTTP byte-range streaming with fallback caps, and RFC 9110 compliant range parsing [docs/ARCHITECTURE.md:37-37]().

Sources: `docs/ARCHITECTURE.md:35-37` [docs/ARCHITECTURE.md]()

---

# Page: Demos and Screenshots

# Demos and Screenshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/images/drama-workbench-demo.gif
- docs/images/game-studio-compact.png
- docs/images/game-studio-jin-ping-mei.png
- docs/images/game-workbench-demo.gif
- docs/images/story-workbench-demo.gif
- docs/images/video-workbench-demo.gif

</details>



## Purpose and Scope

This page details the visual documentation assets (`docs/images/*.gif` and `docs/images/*.png`) used across the repository's README files [README.md:32-60](). It covers the inventory of creative workbench demonstrations, their integration into the primary documentation, and the technical mechanisms behind their generation—including automated rendering scripts (`render-workbench-demo.ts`), workspace demo fixtures, and the `OH_STORY_DEMO_MOCK` state harness.

---

## Visual Asset Inventory and README Integration

The repository maintains high-fidelity animated GIFs and static screenshots to illustrate the four creative workbenches embedded in DeepSeek Harness (DSH) sessions [README.md:9-16](). These assets are referenced directly within `README.md` to provide immediate visual context for creators before installation [README.md:32-60]().

| Workbench | Asset Path | Description | README Section |
| --- | --- | --- | --- |
| **Story Workbench** | `docs/images/story-workbench-demo.gif` | Three-column layout (File tree, Editor, Chat) showing long-form and short-form authoring workflows [README.md:32-37]() | [README.md:32-37]() |
| **Short Drama Workbench** | `docs/images/drama-workbench-demo.gif` | Five-document projection view (`剧本.md`, `视觉设定.md`, `分镜.md`, etc.), timeline cards, and media production intents [README.md:38-43]() | [README.md:38-43]() |
| **Game Studio** | `docs/images/game-workbench-demo.gif` <br> `docs/images/game-studio-compact.png` <br> `docs/images/game-studio-jin-ping-mei.png` | Two-column layout with real-time interactive game preview iframe and DSH Chat [README.md:44-50]() | [README.md:44-50]() |
| **Video Studio** | `docs/images/video-workbench-demo.gif` | Video player with artifact panels, HTTP Range streaming preview, and recap orchestration [README.md:51-60]() | [README.md:51-60]() |

Sources: `README.md` [README.md:1-139]()

---

## Demo Generation Pipeline and Mock Architecture

To ensure consistency and avoid flaky external API calls during documentation builds, workbench demonstrations are produced using a deterministic rendering harness.

### Key Components

1. **Demo Fixtures**: Pre-populated workspace directories containing sample novels, short-drama markdown structures (`剧集/<EP>/`), interactive game adaptation files (`game-adaptations/<project>/`), and video recap structures (`video-recaps/<project>/`) [README.md:42-54]().
2. **`OH_STORY_DEMO_MOCK`**: A specialized test/demo state configuration that intercepts backend adapter calls, bypasses live LLM roundtrips, and returns stubbed media generation outputs (such as pre-rendered test card images and mock video timelines).
3. **`render-workbench-demo.ts`**: The automation script responsible for bootstrapping a headless browser context, loading the DSH web workbench with `OH_STORY_DEMO_MOCK` enabled, executing predefined user interaction sequences (such as file selection, tab switching, and intent triggering), and capturing screenshot frames or animated GIFs into `docs/images/`.

Sources: `README.md` [README.md:32-72]()

---

## Architecture and Data Flow

The following diagrams bridge the natural language documentation requirements and user-facing demo views with the underlying code entities and generation scripts.

### Diagram: Natural Language Demonstration to Code Entity Mapping

```mermaid
graph TD
    UserReq[""Natural Language Demo Request""] --> Readme[""README.md Asset References""]
    Readme --> StoryGIF[""docs/images/story-workbench-demo.gif""]
    Readme --> DramaGIF[""docs/images/drama-workbench-demo.gif""]
    Readme --> GameGIF[""docs/images/game-workbench-demo.gif""]
    Readme --> VideoGIF[""docs/images/video-workbench-demo.gif""]

    subCode[""Code Entity Space""]
    subCode --> RenderScript[""scripts/render-workbench-demo.ts""]
    subCode --> MockState[""OH_STORY_DEMO_MOCK Harness""]
    subCode --> Fixtures[""Workspace Demo Fixtures""]

    RenderScript --> MockState
    MockState --> Fixtures
    Fixtures --> StoryGIF
    Fixtures --> DramaGIF
```

Sources: `README.md` [README.md:32-60]()

### Diagram: Demo Capture Pipeline Data Flow

```mermaid
sequenceDiagram
    participant Script as "scripts/render-workbench-demo.ts"
    participant Mock as "OH_STORY_DEMO_MOCK"
    participant Browser as "Headless Browser / Playwright"
    participant Disk as "docs/images/ Output Directory"

    Script->>Mock: "Initialize mock context & fixtures"
    Mock--->Script: "Stubbed state ready"
    Script->>Browser: "Launch web view at /?token=demo"
    Browser->>Mock: "Fetch workspace files & project state"
    Mock--->Browser: "Return deterministic fixture data"
    Browser->>Script: "Record viewport frames during interaction sequence"
    Script->>Disk: "Compile frames to GIF/PNG assets"
```

Sources: `README.md` [README.md:83-134]()

---

# Page: Host Entry (Server-side Plugin)

# Host Entry (Server-side Plugin)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/ARCHITECTURE.md
- packages/dsh-plugin/cordis.patch.yml
- packages/dsh-plugin/package.json
- packages/dsh-plugin/src/index.ts

</details>



The server-side Host plugin for `@oh-story/dsh` integrates into DeepSeek Harness (DSH) through the Cordis framework context. It registers nine distinct domain contributions that bridge creative writing suites, interactive production tools, asset security, and workspace routing into the core DSH architecture.

The entry point of the host plugin is defined in `packages/dsh-plugin/src/index.ts`, where the main `apply` function configures and registers all skill providers, tools, native lifecycle hooks, and HTTP workspace routes [packages/dsh-plugin/src/index.ts:41-56]().

```mermaid
graph TD
    A["Cordis Context"] --> B["createOhStorySkillProvider"]
    A --> C["createDramaSkillProvider"]
    A --> D["createNovelToGameSkillProvider"]
    A --> E["createVideoRecapSkillProvider"]
    A --> F["registerOhStoryRoleTool"]
    A --> G["registerOhStoryProductionTool"]
    A --> H["registerOhStoryHooks"]
    A --> I["registerWorkspaceRoute"]
    
    B --> J["Skill & Role Subsystems (#2.1)"]
    C --> J
    D --> J
    E --> J
    F --> J
    
    G --> K["Production & Hooks (#2.2)"]
    H --> K
    
    I --> L["Workspace Routes & Trust (#2.3)"]
    I --> M["Project Models (#2.4)"]
```
*Sources: [packages/dsh-plugin/src/index.ts:41-56](), [docs/ARCHITECTURE.md:21-38]()*

---

## Overview of Host Contributions

The nine contributions registered in the Cordis context span four primary functional domains, separating craft definitions, execution guards, and resource routing:

| Contribution Index | Domain / Component | Code Entity & Registration Function |
| --- | --- | --- |
| 1–4 | Skill Providers | `createOhStorySkillProvider()`, `createDramaSkillProvider()`, `createNovelToGameSkillProvider()`, `createVideoRecapSkillProvider()` [packages/dsh-plugin/src/index.ts:44-47]() |
| 5 | Role Tooling | `registerOhStoryRoleTool(context)` [packages/dsh-plugin/src/index.ts:50]() |
| 6 | Reference Reader | `bundledReferenceGuard` / `createOhStoryReferenceTool` [packages/dsh-plugin/src/index.ts:21]() |
| 7 | Production Intent Tool | `registerOhStoryProductionTool(context)` [packages/dsh-plugin/src/index.ts:49]() |
| 8 | Native Lifecycle Hooks | `registerOhStoryHooks(context)` [packages/dsh-plugin/src/index.ts:48]() |
| 9 | Workspace & Media Routes | `registerWorkspaceRoute(context, ...)` [packages/dsh-plugin/src/index.ts:51]() |

*Sources: [packages/dsh-plugin/src/index.ts:44-51](), [docs/ARCHITECTURE.md:21-31]()*

---

## 2.1. Skill and Role Providers

The plugin exposes pinned upstream skill packages covering novel writing (`oh-story`), short-drama production (`short-drama`), novel-to-game adaptations (`novel-to-game`), and video recaps (`video-recap`) [docs/ARCHITECTURE.md:23-26](). At load time, each skill provider prepends a lightweight DSH bridge that adapts upstream platforms to the current session, tools, and UI contexts without modifying raw instructional text [docs/ARCHITECTURE.md:33](). 

Role spawning is managed via `oh_story_role`, which interacts with DSH's native spawn providers while binding subagents to the caller's visible toolset [docs/ARCHITECTURE.md:27](). Shared craft references are safely exposed via the read-only `oh_story_bundled_reference` tool, which enforces strict path containment and protects against tool-shadowing exploits [docs/ARCHITECTURE.md:28,35]().

For deep technical details on asset injection, role spawning policies, and reference path validations, see [Skill and Role Providers](#2.1).

*Sources: [docs/ARCHITECTURE.md:23-36](), [packages/dsh-plugin/src/index.ts:44-47]()*

---

## 2.2. Production Intent Tool and Native Hooks

To manage creative execution securely, the plugin registers the side-effect-free `oh_story_production` UI-intent tool [docs/ARCHITECTURE.md:29](). This tool handles semantic production focus and explicit sequence ordering without mutating layout state directly. Concurrently, `tools/pre-execute` and `tools/post-execute` hooks enforce outline validation and tracking checks during agent turns [docs/ARCHITECTURE.md:30]().

Host environment preflight routines check for Python and `ffmpeg` availability [docs/ARCHITECTURE.md:33], ensuring downstream media renderers (such as drama assembly and zero-dependency subtitle pipelines) have valid execution contexts before job state machine transitions occur.

For implementation specifics regarding job state machines, drama media adapters, and execution guards, see [Production Intent Tool and Native Hooks](#2.2).

*Sources: [docs/ARCHITECTURE.md:29-33](), [packages/dsh-plugin/src/index.ts:48-49]()*

---

## 2.3. Workspace Routes, Media Streaming and Trust Boundary

The server exposes session-scoped creative file routes via `registerWorkspaceRoute`, handling Markdown, text, JSON, and JSONL formats alongside atomic `replaceIfVersion` writes [docs/ARCHITECTURE.md:31,37](). Media assets benefit from extension-allowlisted HTTP byte-range streaming for files located inside the host-visible workspace root, falling back to DSH bounded byte APIs otherwise [docs/ARCHITECTURE.md:37]().

Game and video preview content routes apply strict Content Security Policies (CSP) and iframe origin swapping (translating loopback addresses) to isolate generated scripts from the primary DSH application origin [docs/ARCHITECTURE.md:37-39](). All requests are vetted against a robust Host, Origin, and Fetch-Metadata trust boundary configurable via `trustedHosts` [docs/ARCHITECTURE.md:37].

For detailed routing logic, byte-range handling, and security boundary assertions, see [Workspace Routes, Media Streaming and Trust Boundary](#2.3).

*Sources: [docs/ARCHITECTURE.md:31,37-39](), [packages/dsh-plugin/src/index.ts:51]()*

---

## 2.4. Game and Video Project Models

The host provides dedicated discovery and verification mechanisms for complex creative projects. For game adaptations, it validates project structures under `game-adaptations/<project>`, checking build artifacts (`build/app/index.html`) and enforcing a six-check QA compliance protocol governed by `qa/verification.json` [docs/ARCHITECTURE.md:33]. Digest bindings (`PINNED`, `UNBOUND`, or `STALE`) track asset state consistency [docs/ARCHITECTURE.md:33].

For video recaps, the host scans `video-recaps/<project>` workspaces, leveraging upstream work directories (`work/`) and preserving upstream manifests, phases, and timelines without introducing a secondary agent runtime or project database [docs/ARCHITECTURE.md:33].

For complete specifications on project validation, QA schemas, and digest binding rules, see [Game and Video Project Models](#2.4).

*Sources: [docs/ARCHITECTURE.md:33]*

---

# Page: Skill and Role Providers

# Skill and Role Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dsh-plugin/src/reference-tool.ts
- packages/dsh-plugin/src/role-provider.ts
- packages/dsh-plugin/src/role-tool.ts
- packages/dsh-plugin/src/skill-provider.ts
- packages/dsh-plugin/tests/role-provider.test.ts
- packages/dsh-plugin/tests/role-tool-context.contract.test.ts
- packages/dsh-plugin/tests/role-tool.test.ts
- packages/dsh-plugin/tests/skill-provider.test.ts

</details>



## Purpose and Scope
This page details how the `@oh-story/dsh` Cordis plugin exposes pinned creative Skills (`oh-story`, `short-drama`, `novel-to-game`, `video-recap`), injects operational DSH integration bridges at load time, spawns specialist Roles via the `oh_story_role` tool, and restricts reference lookups using `oh_story_bundled_reference`. 

---

## 1. Pinned Skill Exposition and DSH Integration Bridges

The plugin registers four skill providers corresponding to the upstream capability suites located in the `packages/knowledge` directory:
- `oh-story` via `createOhStorySkillProvider()` [packages/dsh-plugin/src/skill-provider.ts:12]()
- `short-drama` via `createDramaSkillProvider()` [packages/dsh-plugin/src/skill-provider.ts:13]()
- `novel-to-game` via `createNovelToGameSkillProvider()` [packages/dsh-plugin/src/skill-provider.ts:14]()
- `video-recap` via `createVideoRecapSkillProvider()` [packages/dsh-plugin/src/video-adapters.ts] (implied)

When an agent loads a skill candidate, the provider injects a hard operational guard (`DSH_SKILL_BRIDGE` or `DSH_DRAMA_BRIDGE`) into the skill text [packages/dsh-plugin/src/skill-provider.ts:16-52](). This boundary instructs the agent that DSH manages the workspace, execution loop, permissions, and UI, explicitly forbidding the spawning of external background servers, parallel Web UIs, or legacy agent deployment paths (such as `.claude/agents` or `.codex/agents`).

### Diagram: Skill Provider Loading and Bridge Injection (Code Entity Space)

```mermaid
graph TD
    subgraph "Skill Provider Module"
        A["createOhStorySkillProvider()"] --> B["parseBundledSkill()"]
        C["createDramaSkillProvider()"] --> B
        B --> D["renderSkillContent()"]
    end
    
    subgraph "Bridge Integration"
        D --> E["DSH_SKILL_BRIDGE"]
        D --> F["DSH_DRAMA_BRIDGE"]
        E --> G["Exposed Skill Definition"]
        F --> G
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Sources: [packages/dsh-plugin/src/skill-provider.ts:1-318](), [packages/dsh-plugin/tests/skill-provider.test.ts:1-195]()*

---

## 2. Specialist Role Spawning via `oh_story_role`

The plugin bundles seven upstream Oh Story specialist Roles defined as Markdown documents in `knowledge/oh-story/roles` [packages/dsh-plugin/src/role-provider.ts:5-13]():
1. `chapter-extractor`
2. `character-designer`
3. `consistency-checker`
4. `narrative-writer`
5. `story-architect`
6. `story-explorer`
7. `story-researcher`

### Role Execution Modes
Roles can be loaded in two distinct execution modes via `loadBundledRole()` [packages/dsh-plugin/src/role-provider.ts:30-34]():
- `"tool-free"`: Used for review-only contexts where the caller supplies inputs directly in the prompt and tool execution is disabled [packages/dsh-plugin/src/role-provider.ts:37-42]().
- `"native-tools"`: Configures the persona to operate as a native DSH specialist with constrained tool access and access to bundled references [packages/dsh-plugin/src/role-provider.ts:43-49]().

### Tool Implementation and Least-Privilege Filtering
The `oh_story_role` tool (`OH_STORY_ROLE_TOOL_NAME`) allows an active DSH Agent to spawn a focused child subagent [packages/dsh-plugin/src/role-tool.ts:13-34](). Each role has a strict least-privilege tool filter defined in `roleToolFilter()` [packages/dsh-plugin/src/role-tool.ts:16-28](). For example, `story-explorer` is limited to `["read", "glob", "grep"]` [packages/dsh-plugin/src/role-tool.ts:22](), while `narrative-writer` includes reference reading and modification tools [packages/dsh-plugin/src/role-tool.ts:20]().

### Diagram: Subagent Spawning and Role Execution Flow (Code Entity Space)

```mermaid
graph TD
    subgraph "Role Tool Layer"
        A["createOhStoryRoleTool()"] --> B["loadBundledRole(role, root, 'native-tools')"]
        B --> C["roleToolFilter(role)"]
    end

    subgraph "Execution & Subagent Runtime"
        C --> D["ToolDefinition.execute()"]
        D --> E["subagents.start('spawn', options)"]
        E --> F["run.result"]
        F --> G["run.dispose()"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Sources: [packages/dsh-plugin/src/role-tool.ts:1-115](), [packages/dsh-plugin/src/role-provider.ts:1-56]()*

---

## 3. Bundled Reference Reading via `oh_story_bundled_reference`

Specialist Roles frequently require domain reference guides located under `story-setup/references/agent-references/`. The plugin exposes an isolated reference tool (`OH_STORY_REFERENCE_TOOL_NAME`, `"oh_story_bundled_reference"`) via `createOhStoryReferenceTool()` [packages/dsh-plugin/src/reference-tool.ts:6-46]().

### Security and Validation
- **Path Confinement**: `bundledReferences()` validates that every markdown reference remains strictly inside the package root, rejecting path traversal attempts (`..` or absolute escapes) [packages/dsh-plugin/src/reference-tool.ts:23-42]().
- **Tool Guard**: `bundledReferenceGuard()` denies execution if the reference tool definition has been shadowed within the agent scope [packages/dsh-plugin/src/reference-tool.ts:86-94]().

```typescript
export function bundledReferenceGuard(
  definition: ToolDefinition,
  tools: Pick<ToolRuntime, "get">
): ToolGuard {
  return (execution) => execution.name === OH_STORY_REFERENCE_TOOL_NAME
    && tools.get(OH_STORY_REFERENCE_TOOL_NAME, execution.agent) !== definition
    ? "The pinned Oh Story reference tool was shadowed in this Agent scope."
    : undefined;
}
```
*[packages/dsh-plugin/src/reference-tool.ts:86-94]*

Sources: [packages/dsh-plugin/src/reference-tool.ts:1-94](), [packages/dsh-plugin/tests/role-tool.test.ts:1-156]()

---

# Page: Production Intent Tool and Native Hooks

# Production Intent Tool and Native Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dsh-plugin/src/drama-adapters.ts
- packages/dsh-plugin/src/host-python.ts
- packages/dsh-plugin/src/native-hooks.ts
- packages/dsh-plugin/src/production-intent.ts
- packages/dsh-plugin/src/production-tool.ts
- packages/dsh-plugin/tests/drama-adapters.test.ts
- packages/dsh-plugin/tests/native-hooks.test.ts
- packages/dsh-plugin/tests/production-tool.test.ts

</details>



## Purpose and Scope
This page details the implementation of the side-effect-free `oh_story_production` UI-intent tool [packages/dsh-plugin/src/production-tool.ts:19-52](), job registration and confirmation contracts [packages/dsh-plugin/src/production-intent.ts:17-27](), drama media adapters [packages/dsh-plugin/src/drama-adapters.ts:49-86](), host environment preflight for Python 3.10+ [packages/dsh-plugin/src/host-python.ts:15-22](), and the native tool pre-execute and post-execute guards for prose mutations [packages/dsh-plugin/src/native-hooks.ts:124-145](). 

Sources: [packages/dsh-plugin/src/production-tool.ts:19-52](), [packages/dsh-plugin/src/production-intent.ts:17-27](), [packages/dsh-plugin/src/drama-adapters.ts:49-86](), [packages/dsh-plugin/src/host-python.ts:15-22](), [packages/dsh-plugin/src/native-hooks.ts:124-145]()

---

## 1. The `oh_story_production` UI-Intent Tool
The `oh_story_production` tool bridges agent logic with the frontend workbench projection without directly mutating files or generating paid media. It is registered via `registerOhStoryProductionTool` [packages/dsh-plugin/src/production-tool.ts:54-56]() and uses `validateProductionIntent` to verify arguments [packages/dsh-plugin/src/production-intent.ts:37-74]().

Supported actions include `open_section`, `focus_target`, `set_sequence`, and `track_job` [packages/dsh-plugin/src/production-intent.ts:3-8](). Each action enforces strict parameter validation, such as checking that the episode matches the canonical `剧集/EP\d{3,}$` form [packages/dsh-plugin/src/production-intent.ts:37-41]() and ensuring `shotIds` consist of valid `SHOT-*` identifiers [packages/dsh-plugin/src/production-intent.ts:52-54]().

```mermaid
graph TD
    A["AgentToolCall"] --> B["validateProductionIntent"]
    B --> C{"Action Type"}
    C -->|"open_section"| D["SectionValidation"]
    C -->|"focus_target"| E["TargetIdValidation"]
    C -->|"set_sequence"| F["ShotIdsValidation"]
    C -->|"track_job"| G["JobIdAndKindValidation"]
    D --> H["createOhStoryProductionTool"]
    E --> H
    F --> H
    G --> H
    H --> I["ToolExecutionResult"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for `oh_story_production` execution and validation.*

Sources: [packages/dsh-plugin/src/production-intent.ts:3-74](), [packages/dsh-plugin/src/production-tool.ts:19-56]()

---

## 2. Job Registration and Confirmation Contract
When tracking asynchronous media generation jobs, `track_job` re-registers jobs the workbench or agent is executing [packages/dsh-plugin/src/production-intent.ts:57-73](). The tool definition marks `isConcurrencySafe` as true [packages/dsh-plugin/src/production-tool.ts:46]() and returns a status payload rendered by `render` [packages/dsh-plugin/src/production-tool.ts:34-45](). 

Crucially, the tool acts strictly as a projection mechanism: it logs intents and updates the UI task board without operating as creator financial authorization or triggering side-effects on local assets [packages/dsh-plugin/src/production-tool.ts:22]().

Sources: [packages/dsh-plugin/src/production-intent.ts:57-73](), [packages/dsh-plugin/src/production-tool.ts:22-46]()

---

## 3. Drama Media Adapters
Drama skills require external provider adapters (image, video, music) executed via `production_tool.py run --adapter-config` [packages/dsh-plugin/src/drama-adapters.ts:7-9](). The plugin bundles specifications for `gpt-image-2`, `seedance`, `minimax-h3`, and `minimax-music` [packages/dsh-plugin/src/drama-adapters.ts:49-86]().

To protect credentials, `ensureDramaAdapterConfig` writes a credential-free configuration JSON file to a private directory (`0o700` permissions, file mode `0o600`), keyed by the skill root and process UID [packages/dsh-plugin/src/drama-adapters.ts:98-152](). Creators may override this by setting `OH_STORY_DRAMA_ADAPTER_CONFIG` [packages/dsh-plugin/src/drama-adapters.ts:44-45]().

Sources: [packages/dsh-plugin/src/drama-adapters.ts:7-152]()

---

## 4. Host Environment Preflight
The host runtime evaluates available Python interpreters via `hostPython` to ensure compatibility with upstream scripts requiring Python 3.10+ [packages/dsh-plugin/src/host-python.ts:15-39](). 

The preflight probe executes `python3` or `python` with `--version`, parsing the output string through `pythonVersion` to verify major/minor floor requirements before passing the selected binary path into adapter command arguments [packages/dsh-plugin/src/host-python.ts:16-39]().

```mermaid
graph TD
    A["HostEnvironment"] --> B["hostPython"]
    B --> C["python3 --version"]
    B --> D["python --version"]
    C --> E["pythonVersion"]
    D --> E
    E --> F{"Version >= 3.10?"}
    F -->|Yes| G["SelectedInterpreter"]
    F -->|No| H["FallbackInterpreter"]
```
*Figure 2: Natural Language Space to Code Entity Space mapping for Python interpreter discovery and validation.*

Sources: [packages/dsh-plugin/src/host-python.ts:1-39]()

---

## 5. Tools Pre-Execute and Post-Execute Guards
Prose mutations under the `正文/` directory are governed by native DSH hooks registered via `registerOhStoryHooks` [packages/dsh-plugin/src/native-hooks.ts:124-145](). 

- **`tools/pre-execute`**: `decideStoryMutation` intercepts write tools (`write`, `edit`, `str_replace_editor`), detects mutations under `正文/`, and calls `validateStoryMutation` [packages/dsh-plugin/src/native-hooks.ts:36-118](). If a long-form project lacks tracking state or the corresponding outline chapter (`大纲/细纲_第XXX章*.md`), the mutation is denied with a descriptive error message [packages/dsh-plugin/src/native-hooks.ts:87-105]().
- **`tools/post-execute`**: After a successful file write mutation, an additional context message is injected into the agent loop reminding it to update `_tracking-state.json` and derived tracking views [packages/dsh-plugin/src/native-hooks.ts:127-144]().

Sources: [packages/dsh-plugin/src/native-hooks.ts:1-145]()

---

# Page: Workspace Routes, Media Streaming and Trust Boundary

# Workspace Routes, Neia Streaming and Trust Boundary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- SECURITY.md
- packages/dsh-plugin/src/workspace-request-trust.ts
- packages/dsh-plugin/src/workspace-route.ts
- packages/dsh-plugin/tests/game-preview-boundary.test.ts
- packages/dsh-plugin/tests/workspace-media.test.ts
- packages/dsh-plugin/tests/workspace-request-trust.test.ts

</details>



## Purpose and Scope

This page documents the host-side workspace routing subsystem implemented in `packages/dsh-plugin/src/workspace-route.ts` and `packages/dsh-plugin/src/workspace-request-trust.ts`. It covers session-scoped creative file reads and atomic `replaceIfVersion` writes, media byte-range streaming with strict allowlists, game/video preview content routes protected by Content Security Policy (CSP) with iframe origin swapping, and the multi-layered Host/Origin/Fetch-Metadata trust boundary guarded by `trustedHosts`.

---

## 1. Host/Origin/Fetch-Metadata Trust Boundary and `trustedHosts`

The plugin registers a session-scoped HTTP surface under `/oh-story` on DeepSeek Harness's (DSH) existing web server. Because this route sits inside a privileged local runtime, it is defended in depth by `isTrustedWorkspaceRequest` and `isTrustedPreviewNavigation` within `packages/dsh-plugin/src/workspace-request-trust.ts`.

```mermaid
graph TD
    Req["Incoming HTTP Request"] --> HostCheck["parseAuthority(host) [packages/dsh-plugin/src/workspace-request-trust.ts:58]"]
    HostCheck --> Loopback["isLoopbackHostname() or isTrustedAuthority() [packages/dsh-plugin/src/workspace-request-trust.ts:60]"]
    Loopback -->|Fail| Reject1["Reject Request"]
    Loopback -->|Pass| FetchSite["header(headers, sec-fetch-site) [packages/dsh-plugin/src/workspace-request-trust.ts:61]"]
    FetchSite -->|cross-site| Reject2["Reject Request"]
    FetchSite -->|same-origin/none| OriginCheck["header(headers, origin) [packages/dsh-plugin/src/workspace-request-trust.ts:62]"]
    OriginCheck -->|Matches Host| Accept["Accept Workspace Request"]
    OriginCheck -->|Mismatch| Reject3["Reject Request"]
```
*Sources: `packages/dsh-plugin/src/workspace-request-trust.ts:52-66`, `SECURITY.md:17-41`*

### Authority Validation & `assertTrustedWorkspaceAuthority`
To prevent DNS rebinding attacks and restrict remote access, non-loopback deployments must explicitly declare authorized hosts via the `trustedHosts` configuration parameter. Malformed entries fail immediately at plugin load via `assertTrustedWorkspaceAuthority` rather than silently widening access [packages/dsh-plugin/src/workspace-request-trust.ts:41-46], [SECURITY.md:26-31].

| Function / Entity | File Path | Role |
| :--- | :--- | :--- |
| `isTrustedWorkspaceRequest` | `packages/dsh-plugin/src/workspace-request-trust.ts:52` | Validates `Host`, `Origin`, and `sec-fetch-site` headers against loopback or `trustedHosts`. |
| `assertTrustedWorkspaceAuthority` | `packages/dsh-plugin/src/workspace-request-trust.ts:42` | Fails plugin initialization if a `trustedHosts` string is not a valid bare host[:port] authority. |
| `isTrustedPreviewNavigation` | `packages/dsh-plugin/src/workspace-request-trust.ts:73` | Permits generated-game document iframe navigations across loopback aliases (e.g. `127.0.0.1` $\leftrightarrow$ `localhost`). |

*Sources: `packages/dsh-plugin/src/workspace-request-trust.ts:42-86`, `SECURITY.md:26-31`*

---

## 2. Session-Scoped Creative File Routes and Concurrency Control

Workspace file access is strictly bound to the active DSH `sessionId` and scoped to designated creative directories. Child agent sessions are denied editor routes [SECURITY.md:32-33].

```mermaid
graph TD
    Client["Browser Client"] -->|GET/PUT /oh-story/workspace| Route["workspace-route.ts [packages/dsh-plugin/src/workspace-route.ts:1]"]
    Route --> Session["Resolve DSH sessionId working directory"]
    Session --> Containment["Path Containment Check (lstat, symlink resolution)"]
    Containment -->|Valid| Operation{Operation Type}
    Operation -->|Read| ReadFs["Read File & Compute Version FsVersion"]
    Operation -->|Write| WriteFs["Atomic replaceIfVersion via Temporary File"]
    Containment -->|Traversal/Invalid| Err["Throw WorkspaceHttpError(403/404)"]
```
*Sources: `packages/dsh-plugin/src/workspace-route.ts:1-100`, `SECURITY.md:32-40`*

### Path Containment and Editable Extensions
Every path segment is evaluated using `lstat`. Symbolic links are fully resolved and re-checked for containment at each level and on the target. Access is constrained to defined root directories (`STORY_DIRECTORIES`, `DRAMA_DIRECTORIES`, `GAME_DIRECTORY`, `VIDEO_DIRECTORY`) with strict extension allowlists (`EDITABLE_EXTENSIONS`, `GAME_EDITABLE_EXTENSIONS`, `VIDEO_EDITABLE_EXTENSIONS`) [packages/dsh-plugin/src/workspace-route.ts:20-29], [SECURITY.md:34-37].

*Sources: `packages/dsh-plugin/src/workspace-route.ts:20-42`, `SECURITY.md:32-41`*

---

## 3. Media Byte-Range Streaming and Allowlists

Media files (images, audio, video) can be previewed directly through the workspace server subject to strict path assertions and size caps (`MEDIA_MAX_BYTES` = 256 MB) [packages/dsh-plugin/src/workspace-route.ts:30-35].

```mermaid
graph LR
    MediaReq["Media Request /oh-story/media/..."] --> CheckPath["assertCreativePath(path, media) [packages/dsh-plugin/tests/workspace-media.test.ts:2]"]
    CheckPath --> Mime["mediaMimeTypeForPath() [packages/dsh-plugin/tests/workspace-media.test.ts:2]"]
    Mime --> Range["parseByteRange(header, fileSize) [packages/dsh-plugin/tests/workspace-media.test.ts:2]"]
    Range --> Stream["createReadStream() with partial content 206 / 200"]
```
*Sources: `packages/dsh-plugin/src/workspace-route.ts:30-35`, `packages/dsh-plugin/tests/workspace-media.test.ts:1-45`*

### Byte-Range Semantics
The `parseByteRange` function parses HTTP `Range` headers (e.g., `bytes=100-199`, `bytes=900-`, `bytes=-100`) without buffering entire files in memory. In accordance with RFC 9110, unparseable or unsupported range formats are ignored rather than incorrectly triggering `416 Range Not Satisfiable` responses [packages/dsh-plugin/tests/workspace-media.test.ts:27-44].

*Sources: `packages/dsh-plugin/tests/workspace-media.test.ts:1-45`*

---

## 4. Game and Video Preview Content Routes with CSP

Game studios and video preview surfaces render inside sandboxed iframes. To prevent XSS and cross-site scripting vulnerabilities, the server injects a strict Content Security Policy (CSP) via `previewContentSecurityPolicy` [packages/dsh-plugin/tests/game-preview-boundary.test.ts:1-24].

```mermaid
graph TD
    PreviewReq["Iframe Preview Request"] --> CSP["previewContentSecurityPolicy(assetsUrl) [packages/dsh-plugin/tests/game-preview-boundary.test.ts:2]"]
    CSP --> Directives["Default: 'none', Sandbox: allow-scripts, Connect-src: assetsUrl"]
    Directives --> Iframe["Safely Rendered in Sandboxed Iframe"]
```
*Sources: `packages/dsh-plugin/tests/game-preview-boundary.test.ts:1-24`*

### Security Policy Enforcement
The CSP enforces the following restrictions on all preview assets (including scripted `.svg` files and dynamic outputs):
- `sandbox allow-scripts`: Restricts capabilities while allowing necessary script execution.
- `default-src 'none'`: Blocks all unlisted resource loads by default.
- `connect-src <assetsUrl>`: Confines network operations strictly to the designated preview asset prefix, preventing exfiltration or unauthorized calls to `/oh-story/workspace` or `/oh-story/file` [packages/dsh-plugin/tests/game-preview-boundary.test.ts:7-23].

*Sources: `packages/dsh-plugin/tests/game-preview-boundary.test.ts:1-24`, `packages/dsh-plugin/src/workspace-route.ts:18`*

---

# Page: Game and Video Project Models

# Game and Video Project Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dsh-plugin/src/game-verification.ts
- packages/dsh-plugin/src/video-project.ts
- packages/dsh-plugin/tests/game-verification.test.ts
- packages/dsh-plugin/tests/video-project.test.ts

</details>



## Purpose and Scope
This page details the host-side project models and verification subsystems implemented in `oh-story-dsh` for creative workbenches. Specifically, it covers the workspace discovery, verification freshness tracking for novel-to-game adaptations (featuring the six-check QA digest binding model), and the structural project projection, phase management, and filtering pipelines for video-recaps projects.

Sources:
- `packages/dsh-plugin/src/game-verification.ts:1-47`
- `packages/dsh-plugin/src/video-project.ts:1-160`

---

## Game-Adaptations Verification and Digest Binding

Novel-to-game adaptations require robust verification because upstream QA schemas do not contain build digests by default. To prevent false assumptions that an imported PASS belongs to the current build, `oh-story-dsh` implements a workspace verification tracker [packages/dsh-plugin/src/game-verification.ts:20-46] that binds QA runs to observed previews.

### Verification Freshness States
The verification subsystem defines four distinct states via `GameVerificationBinding` [packages/dsh-plugin/src/game-verification.ts:1]:
- `UNBOUND`: No verification revision has been established or recorded for the workspace.
- `CURRENT`: The verification revision matches the observation and is correctly bound to the current preview version.
- `STALE`: A previously verified preview version has changed without a corresponding QA rewrite, rendering the verification out of date.
- `PINNED`: A fixed verification lock state (conceptually maintained by manual or policy constraints).

### Implementation of `WorkspaceVerificationTracker`
The `WorkspaceVerificationTracker` class [packages/dsh-plugin/src/game-verification.ts:20-46] maintains an internal map of observations keyed by session or workspace identifiers. The `observe` function [packages/dsh-plugin/src/game-verification.ts:23-38] evaluates state transitions:

```typescript
// Conceptual signature from packages/dsh-plugin/src/game-verification.ts
observe(key: string, verificationRevision: string | undefined, previewVersion: string): GameVerificationFreshness
```

When a QA rewrite occurs, the tracker binds the run to the preview visible at that exact observation. If subsequent preview versions shift without a new verification revision, the binding transitions to `STALE`.

Sources:
- `packages/dsh-plugin/src/game-verification.ts:1-47`
- `packages/dsh-plugin/tests/game-verification.test.ts:1-27`

---

### Diagram: Game Verification State Machine

```mermaid
graph TD
  Start["Incoming Observation"] --> CheckPrevious{"Has previous observation?"}
  CheckPrevious -- "No" --> Unbound["Return UNBOUND"]
  CheckPrevious -- "Yes" --> RevChanged{"Verification Revision changed?"}
  RevChanged -- "Yes" --> HasRev{"revision !== undefined?"}
  HasRev -- "True" --> Current1["Return CURRENT & bound"]
  HasRev -- "False" --> Unbound1["Return UNBOUND"]
  RevChanged -- "No" --> CheckBound{"Was previous bound?"}
  CheckBound -- "False" --> Unbound2["Return UNBOUND"]
  CheckBound -- "True" --> VersionMatch{"previewVersion === previous.previewVersion?"}
  VersionMatch -- "True" --> Current2["Return CURRENT"]
  VersionMatch -- "False" --> Stale["Return STALE"]

  classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources:
- `packages/dsh-plugin/src/game-verification.ts:20-38`

---

## Video-Recaps Projects and Workspaces

Video-recap workbenches rely on manifest-driven parsing, structured directory isolation, and aggressive pruning of high-volume working assets (such as frames or audio segments) to keep the host studio responsive and lightweight.

### Directory Structure and Pruning
Video projects reside within the `video-recaps/` root directory (`VIDEO_DIRECTORY`) [packages/dsh-plugin/src/video-project.ts:3]. To prevent workspace clutter and performance degradation, intermediate processing directories are skipped by `skipVideoDirectory` [packages/dsh-plugin/src/video-project.ts:92-95]:
- `frames`
- `tts_segments`
- `asr_chunks`
- `chunks`
- `cache`
- `tmp`
- `.subtitle_measure`

Additionally, visibility rules enforced by `visibleVideoPath` [packages/dsh-plugin/src/video-project.ts:97-108] ensure that only authoritative text artifacts, source assets under `sources/`, outputs under `outputs/`, or explicitly recognized files like `edited_source.mp4` are exposed to the workspace tree and UI layers.

### Project Summarization
The `summarizeVideoProject` function [packages/dsh-plugin/src/video-project.ts:134-160] aggregates project metadata, run manifests (`recap_run_manifest.json`), and assembly outputs to construct a unified `VideoProjectSummary` [packages/dsh-plugin/src/video-project.ts:29-39]. It determines project state (`not-started`, `working`, `waiting`, `ready`), current stage labels, preview assets (`source`, `edited`, `final`), and next expected artifacts.

Sources:
- `packages/dsh-plugin/src/video-project.ts:1-165`
- `packages/dsh-plugin/tests/video-project.test.ts:1-53`

---

### Diagram: Video Recap Project Discovery and Summarization Pipeline

```mermaid
graph TD
  WorkspaceScan["Workspace File Scan"] --> RootCheck["videoProjectRoot()"]
  RootCheck --> ValidRoot{"Valid 1-level project root?"}
  ValidRoot -- "No" --> Ignore["Ignore file"]
  ValidRoot -- "Yes" --> SkipCheck["skipVideoDirectory()"]
  SkipCheck -- "True" --> Prune["Skip working assets (frames/tts)"]
  SkipCheck -- "False" --> VisibleCheck["visibleVideoPath()"]
  VisibleCheck -- "False" --> FilterOut["Exclude from Studio view"]
  VisibleCheck -- "True" --> Summarize["summarizeVideoProject()"]
  Summarize --> BuildSummary["Construct VideoProjectSummary"]
  BuildSummary --> StateEval["Determine state: waiting / ready / working"]

  classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources:
- `packages/dsh-plugin/src/video-project.ts:85-160`

---

## Summary of Core Code Entities

| Natural Language Concept | Code Entity Symbol / Function | File Location | Role |
|---|---|---|---|
| Game Verification Binding | `GameVerificationBinding` | `packages/dsh-plugin/src/game-verification.ts:1` | Type union defining `CURRENT`, `PINNED`, `STALE`, `UNBOUND` |
| QA Freshness Tracker | `WorkspaceVerificationTracker` | `packages/dsh-plugin/src/game-verification.ts:20` | Tracks observations and detects preview version drift against QA revisions |
| Video Directory Constant | `VIDEO_DIRECTORY` | `packages/dsh-plugin/src/video-project.ts:3` | Defines the top-level workspace folder (`video-recaps`) |
| Video Path Visibility | `visibleVideoPath()` | `packages/dsh-plugin/src/video-project.ts:97` | Filters out high-volume working files while keeping core manifests and outputs visible |
| Video Project Summary | `summarizeVideoProject()` | `packages/dsh-plugin/src/video-project.ts:134` | Computes project state, milestones, and preview assets from workspace files |

Sources:
- `packages/dsh-plugin/src/game-verification.ts:1-46`
- `packages/dsh-plugin/src/video-project.ts:1-160`

---

# Page: Browser Entry (Creative Workbenches)

# Browser Entry (Creative Workbenches)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/ARCHITECTURE.md
- packages/dsh-plugin/src/client/index.tsx
- packages/dsh-plugin/src/client/plugin.css
- packages/dsh-plugin/src/client/raw.d.ts
- packages/dsh-plugin/src/client/workbench-ui.ts

</details>



## Purpose and Scope

The Browser Entry component provides the client-side creative workbenches for the `@oh-story/dsh` Cordis plugin [docs/ARCHITECTURE.md:41-47](). It leverages DeepSeek Harness (DSH) client extension slots (`shell.overlay` and `tool.call.toolview`) to render interactive multi-column writing, game production, and video recap surfaces directly within the chat session UI [docs/ARCHITECTURE.md:43-49](). 

This page serves as a high-level overview of the browser architecture, state management, and the four integrated workbenches. For deeper implementation details, refer to the linked child pages.

```mermaid
graph TD
  A["Client Module oh-story"] -->|injects slots| B["DSH Client UI Framework"]
  B -->|registers overlay| C["shell.overlay oh-story.workspace"]
  B -->|registers toolview| D["tool.call.toolview oh_story_role"]
  C --> E["packages/dsh-plugin/src/client/index.tsx"]
  E --> F["workbench-presence.js"]
  E --> G["file-tree.js"]
  E --> H["drama-production-view.js"]
  E --> I["video-studio.js"]
```
Sources: `docs/ARCHITECTURE.md:41-49`, `packages/dsh-plugin/src/client/index.tsx:1-66`

---

## 3.1 Layout Takeover and Workbench Presence

The browser entry does not unconditionally take over the DSH conversation layout. It evaluates whether the current session's workspace contains active creative assets (such as creative files, game projects, or video projects) via `hasCreativeProject()` [packages/dsh-plugin/src/client/index.tsx:49-55](). If no creative work is detected, the plugin remains dormant and DSH renders its standard interface [docs/ARCHITECTURE.md:50-51]().

Creators can override workspace detection or toggle between collapsed and expanded modes using the floating launcher [packages/dsh-plugin/src/client/plugin.css:25-48](). Preferences are persisted per workspace in browser storage (`workbenchPreferenceStorage`) [packages/dsh-plugin/src/client/index.tsx:48-55](). When active, the bridge portals its workbench into the stable `conversation.session` layout seam, transforming the scroll host into a multi-column writing surface or focused studio [docs/ARCHITECTURE.md:52-53]().

For detailed implementation, see [Layout Takeover and Workbench Presence](#3.1).

Sources: `docs/ARCHITECTURE.md:41-53`, `packages/dsh-plugin/src/client/index.tsx:48-55`, `packages/dsh-plugin/src/client/plugin.css:21-48`

---

## 3.2 File Tree, Activity Following and Previews

The workspace file tree is constructed dynamically via `buildFileTree()` [packages/dsh-plugin/src/client/index.tsx:25]() to map project files and directories. The browser entry monitors agent activity streams (`fileMutations`, `latestSettledMutation`, `mutatingCallIds`) to follow file edits made during agent execution [packages/dsh-plugin/src/client/index.tsx:14-24]().

Selected files are rendered through specialized preview components, including `MarkdownPreview` and `JsonlPreview` [packages/dsh-plugin/src/client/index.tsx:26-27](), providing syntax-highlighted views and real-time buffer synchronization against disk state.

For detailed implementation, see [File Tree, Activity Following and Previews](#3.2).

Sources: `packages/dsh-plugin/src/client/index.tsx:14-28`

---

## 3.3 Drama Production Workbench

The drama production workbench provides a specialized projection and production interface for short-drama projects (`short-drama/v1`) [packages/dsh-plugin/src/client/index.tsx:28-35](). It parses creator-first Markdown documents into disposable data structures (`parseEpisodeProduction`) and renders interactive production cards, asset selectors, and timeline tools via `DramaProductionView` [packages/dsh-plugin/src/client/index.tsx:33-36]().

Production intents are dispatched through the official `ConversationController` using the side-effect-free `oh_story_production` tool [packages/dsh-plugin/src/client/index.tsx:37-46](), managing job states (`awaiting_confirmation` to `running`) and queue cancellation.

For detailed implementation, see [Drama Production Workbench](#3.3), which includes:
- [short-drama/v1 Document Projection](#3.3.1)
- [Production Intents, Prompts and Runtime](#3.3.2)

```mermaid
graph TD
  subgraph "Client State Management"
    S["createWorkbenchStore() index.tsx"] -->|manages buffers| B["FileBuffer records"]
    S -->|manages jobs| J["ProductionJob states"]
    S -->|manages workbench mode| W["WorkbenchMode story/game/video"]
  end
  subgraph "Workbench UI Seams"
    W -->|story mode| T["Three-Column Layout plugin.css"]
    W -->|game mode| G["Game Studio plugin.css"]
    W -->|video mode| V["Video Studio plugin.css"]
  end
```
Sources: `packages/dsh-plugin/src/client/index.tsx:114-168`, `packages/dsh-plugin/src/client/plugin.css:52-109`

---

## 3.4 Game Studio and Video Studio

For interactive games and video recaps, the browser entry switches to a focused two-column surface [docs/ARCHITECTURE.md:52-53](). The left region hosts the dedicated studio interface (`VideoStudio` [packages/dsh-plugin/src/client/index.tsx:47]() or game preview iframe), while the right region maintains the official DSH chat session, composer, and tool execution streams.

Previews communicate with host routes via session-scoped endpoints (`endpoint()`) [packages/dsh-plugin/src/client/workbench-ui.ts:23-28](), utilizing digest fingerprinting, explicit version loading, and artifact panels.

For detailed implementation, see [Game Studio and Video Studio](#3.4).

Sources: `docs/ARCHITECTURE.md:52-53`, `packages/dsh-plugin/src/client/index.tsx:47`, `packages/dsh-plugin/src/client/workbench-ui.ts:23-28`

---

# Page: Layout Takeover and Workbench Presence

# Layout Takeover and Workbench Presence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dsh-plugin/src/client/workbench-presence.ts
- packages/dsh-plugin/src/client/workbench-ui.ts
- packages/dsh-plugin/tests/workbench-presence.test.ts

</details>



## Purpose and Scope

DeepSeek Harness (DSH) is a general-purpose agent harness where a single installed plugin must not arbitrarily transform every chat session into a dedicated writing or creative surface. This document details the technical implementation of **layout takeover and workbench presence** in the `@oh-story/dsh` plugin (`packages/dsh-plugin/src/client/workbench-presence.ts` [packages/dsh-plugin/src/client/workbench-presence.ts:1-58]()). It covers how the plugin automatically inspects workspace content to decide whether to claim conversation layout space, how creator layout overrides are persisted per workspace using isolated storage fallbacks, launcher fallback behaviors, and tab/keyboard navigation utilities.

---

## Creative Project Detection and Workspace Model

To determine whether a workspace warrants claiming the DSH conversation layout, the client evaluates a `WorkbenchWorkspace` structure containing files, games, and video projects [packages/dsh-plugin/src/client/workbench-presence.ts:10-14](). 

The core function `hasCreativeProject` analyzes the workspace payload [packages/dsh-plugin/src/client/workbench-presence.ts:22-27]():
- **Files**: Any presence of user creative files (e.g., chapters under `正文/`) marks the workspace as creative [packages/dsh-plugin/tests/workbench-presence.test.ts:33]().
- **Videos**: Any registered video recap project triggers layout takeover [packages/dsh-plugin/tests/workbench-presence.test.ts:35]().
- **Games**: Games sourced explicitly from the workspace (`source: "workspace"`) trigger takeover, whereas bundled example games (`source: "example"`) do **not** mark a workspace as a creative project, preventing sample projects from hijacking standard chat sessions [packages/dsh-plugin/tests/workbench-presence.test.ts:28-30]().

If the workspace parameter is `undefined`, `hasCreativeProject` safely returns `false` [packages/dsh-plugin/src/client/workbench-presence.ts:22-25]().

```mermaid
graph TD
  Start["Incoming Workspace Evaluation"] --> CheckUndef{"workspace === undefined?"}
  CheckUndef -- Yes --> ReturnFalse["Return false"]
  CheckUndef -- No --> CheckFiles{"files.length > 0?"}
  CheckFiles -- Yes --> ReturnTrue["Return true (Creative Workspace)"]
  CheckFiles -- No --> CheckVideos{"videos.length > 0?"}
  CheckVideos -- Yes --> ReturnTrue
  CheckVideos -- No --> CheckGames["games.some(source === 'workspace')"]
  CheckGames --> Result["Return Boolean Result"]

  style Start fill:none,stroke:#000,stroke-width:2px
  style ReturnTrue fill:none,stroke:#000,stroke-width:2px
  style ReturnFalse fill:none,stroke:#000,stroke-width:2px
```

*Sources: [packages/dsh-plugin/src/client/workbench-presence.ts:10-27](), [packages/dsh-plugin/tests/workbench-presence.test.ts:23-37]()*

---

## Creator Override and Persistence Strategy

While automatic detection handles unconfigured workspaces, creators can explicitly toggle the workbench open or closed. An explicit creator choice always supersedes automatic content detection [packages/dsh-plugin/src/client/workbench-presence.ts:29-32]().

### Preference Resolution Logic
The function `resolveWorkbenchOpen` computes the final visibility state [packages/dsh-plugin/src/client/workbench-presence.ts:30-32]():
- If `preference` is `undefined`, visibility falls back to the boolean result of `creativeProject` [packages/dsh-plugin/src/client/workbench-presence.ts:31]().
- If `preference` is `"open"`, visibility evaluates to `true` regardless of project contents [packages/dsh-plugin/src/client/workbench-presence.ts:31]().
- If `preference` is `"closed"`, visibility evaluates to `false` even if creative files exist [packages/dsh-plugin/src/client/workbench-presence.ts:31]().

### Storage and Isolation
Preferences are isolated per workspace path (`cwd`) via `workbenchPreferenceKey(cwd)` [packages/dsh-plugin/src/client/workbench-presence.ts:34-36]():
```ts
export function workbenchPreferenceKey(cwd: string): string {
  return `oh-story.workbench.${cwd}`;
}
```

Because DSH session stores are ephemeral, preferences are persisted to browser storage conforming to the `WorkbenchPreferenceStorage` interface [packages/dsh-plugin/src/client/workbench-presence.ts:16-19,38](). The helper `workbenchPreferenceStorage()` safely acquires `globalThis.localStorage` with a fallback try/catch block protecting against restricted private browsing windows or blocked site data [packages/dsh-plugin/src/client/workbench-presence.ts:48-58]().

```mermaid
sequenceDiagram
  participant UI as "Workbench UI Component"
  participant Storage as "workbenchPreferenceStorage()"
  participant Store as "LocalStorage / Memory"

  UI->>Storage: readWorkbenchPreference(storage, cwd)
  Storage->>Store: getItem("oh-story.workbench." + cwd)
  Store-->>Storage: "open" | "closed" | null
  Storage-->>UI: WorkbenchPreference | undefined
  Note over UI,Store: Explicit choice overrides automatic workspace detection
  UI->>Storage: writeWorkbenchPreference(storage, cwd, "closed")
  Storage->>Store: setItem("oh-story.workbench." + cwd, "closed")
```

*Sources: [packages/dsh-plugin/src/client/workbench-presence.ts:16-58](), [packages/dsh-plugin/tests/workbench-presence.test.ts:51-74]()*

---

## UI Integration and Tab Navigation Helpers

Client-side layout components utilize shared UI utilities defined in `packages/dsh-plugin/src/client/workbench-ui.ts` [packages/dsh-plugin/src/client/workbench-ui.ts:1-28]() to maintain accessible keyboard navigation and endpoint generation.

### Roving Focus Contract (`handleTabKey`)
Every workbench tablist implements accessibility navigation via `handleTabKey`, supporting `Home`, `End`, `ArrowRight`, and `ArrowLeft` keys to cycle through tab selections while updating focus states dynamically [packages/dsh-plugin/src/client/workbench-ui.ts:3-21]().

### Session Endpoint Resolution (`endpoint`)
To communicate with host workspace routes, the `endpoint` helper constructs fully scoped URLs incorporating the current `sessionId` and optional file paths [packages/dsh-plugin/src/client/workbench-ui.ts:23-28]():
```ts
export function endpoint(path: string, sessionId: string, file?: string): string {
  const url = new URL(`/oh-story/${path}`, globalThis.location.origin);
  url.searchParams.set("sessionId", sessionId);
  if (file !== undefined) url.searchParams.set("path", file);
  return url.toString();
}
```

*Sources: [packages/dsh-plugin/src/client/workbench-ui.ts:1-28]*

---

# Page: File Tree, Activity Following and Previews

# File Tree, Activity Following and Previews

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dsh-plugin/src/client/file-activity.ts
- packages/dsh-plugin/src/client/file-tree.ts
- packages/dsh-plugin/src/client/jsonl-preview.tsx
- packages/dsh-plugin/src/client/markdown-preview.tsx
- packages/dsh-plugin/tests/file-activity.test.ts
- packages/dsh-plugin/tests/file-tree.test.ts
- packages/dsh-plugin/tests/jsonl-preview.test.tsx
- packages/dsh-plugin/tests/markdown-preview.test.tsx

</details>



## Purpose and Scope
This page documents the workspace file tree construction, real-time agent file-activity tracking from DSH chat timelines and running tool calls, and the custom Markdown and JSONL preview renderers implemented in `@oh-story/dsh`. These components form the interactive foundation of the creative workbenches, allowing creators to inspect their project structure, follow AI mutations live as they stream from the agent, and review structured documents without leaving the chat interface.

---

## 1. Workspace File Tree Construction & Selection
The file tree system ingests flat file paths and byte sizes from the workspace and organizes them into a hierarchical, sorted tree structure. It supports arbitrarily deep project directories, group-level configuration files (such as `short-drama.json`), and internationalized sorting via `zh-Hans-CN` with numeric collation.

### Implementation & Key Functions
* `buildFileTree(files: readonly FileTreeInput[], group: string)`: Constructs the tree root from a designated group prefix, parses slash-separated segments, builds intermediate directory maps, and freezes the resulting tree structure [packages/dsh-plugin/src/client/file-tree.ts:50-67]().
* `compareNames()`: Compares directory and file node names using `localeCompare` with `zh-Hans-CN` and numeric options to ensure natural ordering (e.g., `EP001`, `EP002`, `EP010`) [packages/dsh-plugin/src/client/file-tree.ts:34-36]().

```mermaid
graph TD
  A["Flat File Inputs (FileTreeInput[])"] -->| "buildFileTree()" | B["Root Directory Node"]
  B --> C["Directory Map Processing"]
  C --> D["zh-Hans-CN Numeric Sorting (compareNames)"]
  D --> E["Frozen FileTreeNode[] (File | Directory)"]

  classDef default stroke:#000,fill:none;
```
*Sources: [packages/dsh-plugin/src/client/file-tree.ts:1-67](), [packages/dsh-plugin/tests/file-tree.test.ts:1-44]()*

---

## 2. Agent File-Activity Following
To provide immediate visual feedback while the AI agent writes or edits workspace files, `@oh-story/dsh` inspects the active chat timeline, streaming assistant steps, and running tool calls (`write`, `edit`, `str_replace_editor`, `run_code`, etc.).

### Streaming JSON Prefixes and Mutation Parsing
When an agent streams tool call arguments, the payload is often incomplete JSON. The client uses specialized regex parsers to extract string fields mid-stream:
* `streamingAssistant(timeline)`: Scans reverse-ordered turns and steps to locate the latest running `AssistantChatData` step, including hidden tool-only steps [packages/dsh-plugin/src/client/file-activity.ts:53-63]().
* `jsonStringPrefix(raw, key)`: Decodes JSON string values (handling Unicode escapes like `\uXXXX` and standard escape sequences) even while the model is still streaming its closing quote [packages/dsh-plugin/src/client/file-activity.ts:80-103]().
* `fileMutations(runningCalls, partial)`: Walks active tool calls and nested sub-calls (such as those within Code Mode `run_code` blocks) to aggregate all active `FileMutationActivity` records in official dispatch order [packages/dsh-plugin/src/client/file-activity.ts:181-186]().

```mermaid
graph TD
  A["ConversationTimelineSnapshot"] -->| "streamingAssistant()" | B["PartialAssistant (running)"]
  B --> C["fileMutations()"]
  C -->| "Inspects runningCalls & subCalls" | D["jsonStringPrefix()"]
  D --> E["FileMutationActivity[] (streaming | running)"]

  classDef default stroke:#000,fill:none;
```
*Sources: [packages/dsh-plugin/src/client/file-activity.ts:50-186](), [packages/dsh-plugin/tests/file-activity.test.ts:16-112]()*

---

## 3. Markdown and JSONL Preview Renderers
The preview renderers provide secure, high-performance rendering of project documentation, screenplays, and structured data logs (`.jsonl`).

### Markdown Block Parser
`parseMarkdownBlocks(markdown)` tokenizes raw Markdown strings into structured blocks [packages/dsh-plugin/src/client/markdown-preview.tsx:80-161]():
* Code fences (` ``` ` / ` ~~~ `) with optional language specifiers [packages/dsh-plugin/src/client/markdown-preview.tsx:87-97]().
* Headings (`#` through `######`) [packages/dsh-plugin/src/client/markdown-preview.tsx:100-105]().
* Tables with alignment extraction (`:---`, `---:`, `:---:`) [packages/dsh-plugin/src/client/markdown-preview.tsx:58-67, 108-119]().
* Blockquotes and task lists (`- [x]`, `- [ ]`) [packages/dsh-plugin/src/client/markdown-preview.tsx:121-148]().
* Inline formatting (`code`, `**bold**`, `~~strike~~`, `*italic*`, and safe HTTP links) while rendering raw HTML inert [packages/dsh-plugin/src/client/markdown-preview.tsx:3-24]().

### JSONL Record Inspector
`parseJsonl(content)` parses line-delimited JSON files into typed record objects [packages/dsh-plugin/src/client/jsonl-preview.tsx:41-59]():
* Extracts display titles using priority fallback keys (`display_name`, `title`, `name`, `shot_id`, etc.) [packages/dsh-plugin/src/client/jsonl-preview.tsx:1-4]().
* Detects record types (`record_type`, `type`, `kind`) and acceptance statuses (`creator_acceptance.status`) [packages/dsh-plugin/src/client/jsonl-preview.tsx:28-39]().
* Gracefully isolates malformed lines without discarding valid neighboring records, exposing line-level error alerts [packages/dsh-plugin/src/client/jsonl-preview.tsx:49-56]().

```mermaid
graph TD
  A["Raw Workspace Content"] --> B{"File Type?"}
  B -->| ".md" | C["parseMarkdownBlocks()"]
  C --> D["MarkdownPreview Component"]
  B -->| ".jsonl" | E["parseJsonl()"]
  E --> F["JsonlPreview Component"]

  classDef default stroke:#000,fill:none;
```
*Sources: [packages/dsh-plugin/src/client/jsonl-preview.tsx:1-93](), [packages/dsh-plugin/src/client/markdown-preview.tsx:1-161](), [packages/dsh-plugin/tests/jsonl-preview.test.tsx:1-38](), [packages/dsh-plugin/tests/markdown-preview.test.tsx:1-44]()*

---

# Page: Drama Production Workbench

# Drama Production Workbench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dsh-plugin/src/client/drama-production-view.tsx
- packages/dsh-plugin/src/client/drama-production.ts

</details>



The Drama Production Workbench provides a comprehensive surface for projecting and producing short dramas within the DeepSeek Harness (DSH) environment. It serves as the central hub for creators to visualize their drama projects, manage assets, and initiate production tasks. This page offers a high-level overview of its capabilities, with detailed explanations provided in its child pages.

The workbench integrates the creator-first Markdown documents into a disposable projection, allowing for visual identification of elements, management of shot and asset cards, and diagnostics for potential issues. It also facilitates the injection of production requests through the official `ConversationController` [packages/dsh-plugin/src/client/drama-production-view.tsx:32-32](), managing the job state machine and prompt construction.

For detailed information on how the Markdown documents are parsed and projected, see [short-drama/v1 Document Projection](#3.3.1). For specifics on initiating and managing production tasks, refer to [Production Intents, Prompts and Runtime](#3.3.2).

## Production Projection Overview

The Drama Production Workbench begins by taking a set of creator-first Markdown documents and transforming them into a structured, interactive projection. This projection is the visual representation of the drama, allowing creators to see their shots, assets, and overall sequence. The core data structure for this projection is `DramaEpisodeProduction` [packages/dsh-plugin/src/client/drama-production.ts:75-85](), which encapsulates all the parsed information.

This process involves:
*   **Parsing Documents**: Five key Markdown documents (`剧本.md`, `视觉设定.md`, `分镜.md`, `图片提示词.md`, `视频提示词.md`) are parsed to extract drama elements like shots, assets, and motion prompts [packages/dsh-plugin/src/client/drama-production.ts:93-155]().
*   **Visual IDs and Cards**: Each extracted element, such as a `DramaShot` [packages/dsh-plugin/src/client/drama-production.ts:22-38]() or `DramaAsset` [packages/dsh-plugin/src/client/drama-production.ts:40-50](), is assigned a unique ID and represented as a visual card within the workbench.
*   **Diagnostics**: The projection includes diagnostics to identify issues like duplicate IDs, unresolved references, or protocol violations [packages/dsh-plugin/src/client/drama-production.ts:6-14]().
*   **Cross-Document Navigation**: The workbench enables seamless navigation between related elements across different Markdown documents.
*   **Media Library Indexing**: Assets and shots are indexed to facilitate their use in the production process.

For a deeper dive into the parsing and projection mechanisms, including the structure of the `DramaEpisodeProduction` object and the diagnostic process, see [short-drama/v1 Document Projection](#3.3.1).

### Drama Production Data Flow

The following diagram illustrates the high-level data flow from creator-first Markdown documents to the `DramaEpisodeProduction` projection.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["剧本.md (Screenplay)"]
        B["视觉设定.md (Visual Settings)"]
        C["分镜.md (Storyboard)"]
        D["图片提示词.md (Image Prompts)"]
        E["视频提示词.md (Video Prompts)"]
    end

    subgraph "Code Entity Space"
        F[parseEpisodeProduction()]
        G[DramaEpisodeProduction]
        H[DramaShot]
        I[DramaAsset]
        J[DramaMotionPrompt]
        K[DramaVisualAsset]
        L[DramaProductionDiagnostic]
    end

    A -- "Input" --> F
    B -- "Input" --> F
    C -- "Input" --> F
    D -- "Input" --> F
    E -- "Input" --> F

    F -- "Generates" --> G
    G -- "Contains" --> H
    G -- "Contains" --> I
    G -- "Contains" --> J
    G -- "Contains" --> K
    G -- "Contains" --> L
```
Sources:
- [packages/dsh-plugin/src/client/drama-production.ts:93-155]()
- [packages/dsh-plugin/src/client/drama-production.ts:75-85]()
- [packages/dsh-plugin/src/client/drama-production.ts:22-38]()
- [packages/dsh-plugin/src/client/drama-production.ts:40-50]()
- [packages/dsh-plugin/src/client/drama-production.ts:6-14]()

## Production Runtime and Intents

The Drama Production Workbench facilitates the actual generation of media assets (images, videos, music) by integrating with the DSH `ConversationController`. This involves a structured process for submitting production requests and managing their lifecycle.

Key aspects of the production runtime include:
*   **Production Intents**: Users can initiate production tasks through the `oh_story_production` UI-intent tool. These requests are initially "prepare-only" [packages/dsh-plugin/src/client/drama-production-view.tsx:32-32](), allowing for review before full dispatch.
*   **Job State Machine**: Production requests transition through various states, such as `awaiting_confirmation`, `running`, and `dispatched_unknown` [packages/dsh-plugin/src/client/drama-production-view.tsx:40-40](). The workbench provides a visual representation of these states.
*   **Queue and Cancellation**: Production jobs are managed within a queue, allowing for monitoring and cancellation of pending or running tasks.
*   **Prompt Construction**: The system constructs detailed prompts for the underlying media generation APIs based on the parsed drama elements and user inputs [packages/dsh-plugin/src/client/production-prompts.js:1-1]().
*   **Host Environment Preflight**: Before production, the workbench checks the host environment for necessary dependencies like Python and `ffmpeg`, and verifies the configuration of media adapters [packages/dsh-plugin/src/client/drama-production-view.tsx:46-88]().

For a detailed explanation of how production requests are handled, the job state machine, and prompt construction, see [Production Intents, Prompts and Runtime](#3.3.2).

### Production Environment Check

The `ProductionEnvironment` component [packages/dsh-plugin/src/client/drama-production-view.tsx:60-88]() in the workbench performs a preflight check of the host environment to ensure that all necessary tools and configurations are in place for media generation. This includes verifying Python installation, adapter configurations, and the presence of required environment variables for various media APIs.

```mermaid
graph TD
    A[ProductionEnvironment Component] --> B{Fetch /oh-story/drama-preflight};
    B -- "Success" --> C{Parse DramaPreflight};
    B -- "Failure" --> D[Display "环境检查失败"];
    C --> E{Check Python Status};
    C --> F{Check Adapter Configurations};
    C --> G{Check Adapter Missing Variables};
    E -- "ok: true" --> H[Display "Python OK"];
    E -- "ok: false" --> I[Display "Python Missing"];
    F -- "configured: true" --> J[Display "Adapter Configured"];
    F -- "configured: false" --> K[Display "Adapter Missing Config"];
    G -- "missing: []" --> J;
    G -- "missing: [...]" --> K;
    H & I & J & K --> L[Render Production Environment Status];
```
Sources:
- [packages/dsh-plugin/src/client/drama-production-view.tsx:60-88]()
- [packages/dsh-plugin/src/client/drama-production-view.tsx:46-51]()

---

# Page: short-drama/v1 Document Projection

# short-drama/v1 Document Projection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dsh-plugin/src/client/drama-production-view.tsx
- packages/dsh-plugin/src/client/drama-production.ts
- packages/dsh-plugin/tests/drama-production.test.ts

</details>



This page details the process of parsing the five creator-first Markdown documents into a disposable projection for the short-drama production workbench. This projection includes visual IDs, shot and asset cards, diagnostics for duplicate or unresolved IDs, cross-document navigation, and media library indexing. The projection is designed to be a read-only, in-memory representation of the creative work, enabling the workbench UI to display and interact with the drama's elements without modifying the source Markdown files directly.

## Creator-First Markdown Documents

The short-drama production workflow is centered around five specific Markdown documents, which serve as the single source of truth for the creative work. These documents are identified by their filenames within an episode directory [packages/dsh-plugin/src/client/drama-production.ts:93-93]():
*   `剧本.md` (Screenplay)
*   `视觉设定.md` (Visual Settings)
*   `分镜.md` (Storyboard)
*   `图片提示词.md` (Image Prompts)
*   `视频提示词.md` (Video Prompts)

The function `isCreatorDocumentPath` [packages/dsh-plugin/src/client/drama-production.ts:101-104]() checks if a given file path corresponds to one of these creator documents within an episode directory. The `creatorDocumentPaths` function [packages/dsh-plugin/src/client/drama-production.ts:107-112]() filters a list of files to return only the creator documents for a specific episode, maintaining a canonical order.

Sources:
* packages/dsh-plugin/src/client/drama-production.ts

## Document Parsing and Projection

The core of the document projection is handled by the `parseEpisodeProduction` function [packages/dsh-plugin/src/client/drama-production.ts:114-155](). This function takes a map of document paths to their content and the episode directory, then parses each relevant Markdown file into structured data.

### Data Structures

The parsed data is encapsulated in the `DramaEpisodeProduction` interface [packages/dsh-plugin/src/client/drama-production.ts:75-85](), which includes:
*   `protocolVersion`: A string indicating the version of the drama production protocol (`"short-drama/v1"`).
*   `episodeDirectory`: The base directory for the episode.
*   `shots`: An array of `DramaShot` objects, representing individual shots from `分镜.md`.
*   `assets`: An array of `DramaAsset` objects, representing image prompts from `图片提示词.md`.
*   `visualAssets`: An array of `DramaVisualAsset` objects, representing visual settings from `视觉设定.md`.
*   `motions`: An array of `DramaMotionPrompt` objects, representing video prompts from `视频提示词.md`.
*   `targets`: A `ReadonlyMap<string, DramaDocumentTarget>` that maps unique IDs (for shots, assets, motions, and screenplay scenes) to their location within the source documents, enabling cross-document navigation.
*   `documentPaths`: An array of paths to the parsed creator documents.
*   `diagnostics`: An array of `DramaProductionDiagnostic` objects, reporting any parsing errors or inconsistencies.

#### DramaShot
Represents a single shot defined in `分镜.md` [packages/dsh-plugin/src/client/drama-production.ts:22-38](). Key fields include:
*   `id`: Unique identifier (e.g., "SHOT-EP001-001").
*   `title`: Shot title.
*   `path`, `offset`: Location in the source document.
*   `source`: Reference to screenplay scene IDs (e.g., "EP001-SC001").
*   `sceneIds`: Parsed scene IDs from the `source` field.
*   `durationSeconds`, `purpose`, `shotSpec`, `start`, `end`: Shot details.
*   `references`: IDs of referenced image prompts (e.g., "IMG-JIANGCHEN-SHEET").
*   `keyframePrompt`: Text for keyframe generation.
*   `motion`: Linked `DramaMotionPrompt` if available.

#### DramaAsset
Represents an image prompt defined in `图片提示词.md` [packages/dsh-plugin/src/client/drama-production.ts:40-50](). Key fields include:
*   `id`: Unique identifier (e.g., "IMG-JIANGCHEN-SHEET").
*   `title`: Asset title.
*   `kind`: Type of asset (`character`, `scene`, `prop`, `state`, `unknown`).
*   `path`, `offset`: Location in the source document.
*   `purpose`, `reference`, `prompt`, `description`: Asset details.

#### DramaMotionPrompt
Represents a video prompt defined in `视频提示词.md` [packages/dsh-plugin/src/client/drama-production.ts:52-62](). Key fields include:
*   `id`: Unique identifier (e.g., "MOTION-EP001-001").
*   `title`: Motion title.
*   `path`, `offset`: Location in the source document.
*   `shotId`: ID of the shot this motion prompt is associated with.
*   `durationSeconds`, `startFrame`, `end`, `prompt`: Motion details.

#### DramaVisualAsset
Represents a visual setting defined in `视觉设定.md` [packages/dsh-plugin/src/client/drama-production.ts:64-73](). Key fields include:
*   `id`: Unique identifier (e.g., "VISUAL-CHAR-JIANGCHEN").
*   `title`: Visual asset title.
*   `kind`: Type of asset (`character`, `scene`, `prop`, `state`, `unknown`).
*   `path`, `offset`: Location in the source document.
*   `description`: Description of the visual asset.
*   `stableId`: Boolean indicating if the ID is explicitly declared or generated.
*   `declaredId`: The explicitly declared ID, if any.

#### DramaDocumentTarget
A simple structure to point to a specific location within a document [packages/dsh-plugin/src/client/drama-production.ts:16-20](). Used for cross-document navigation.

#### DramaProductionDiagnostic
Records issues found during parsing [packages/dsh-plugin/src/client/drama-production.ts:6-14](). Includes `severity` (`error` or `warning`), `code` (e.g., `duplicate_id`, `malformed_heading`), `path`, `offset`, `line`, `targetId`, and `message`.

### Parsing Functions

The `parseEpisodeProduction` function orchestrates calls to specific parsers for each document type:
*   `parseStoryboard(path, content)` [packages/dsh-plugin/src/client/drama-production.ts:158-180]() for `分镜.md`.
*   `parseImagePrompts(path, content)` [packages/dsh-plugin/src/client/drama-production.ts:120-120]() (implicitly called, not shown in provided snippet, but inferred from `assets` assignment).
*   `parseVideoPrompts(path, content)` [packages/dsh-plugin/src/client/drama-production.ts:121-121]() (implicitly called, not shown in provided snippet, but inferred from `motions` assignment).
*   `parseVisualAssets(path, content)` [packages/dsh-plugin/src/client/drama-production.ts:122-122]() (implicitly called, not shown in provided snippet, but inferred from `visualAssets` assignment).

These parsing functions typically extract information from Markdown headings and bulleted lists within sections. For example, `parseStoryboard` [packages/dsh-plugin/src/client/drama-production.ts:158-180]() identifies shots by level-two headings (`##`) that match the pattern `SHOT-[A-Z0-9-]+`. It then extracts fields like `来源` (source), `时长` (duration), and `图片提示词项` (image prompt references) from bullet points in the section body.

### Cross-Document References and Navigation

A crucial aspect of the projection is establishing relationships between different documents.
*   **Shot-to-Motion Linking**: `parseEpisodeProduction` [packages/dsh-plugin/src/client/drama-production.ts:123-123]() links `DramaMotionPrompt` objects to their corresponding `DramaShot` objects using the `shotId` field.
*   **Shot-to-Asset References**: `DramaShot` objects contain a `references` array [packages/dsh-plugin/src/client/drama-production.ts:35-35]() that lists IDs of `DramaAsset` objects.
*   **Shot-to-Screenplay Scenes**: The `source` field in `DramaShot` [packages/dsh-plugin/src/client/drama-production.ts:27-27]() refers to scene IDs in `剧本.md`. The `sourceSceneIds` function [packages/dsh-plugin/src/client/drama-production.ts:171-171]() (not shown, but inferred from usage) extracts these IDs, even from complex strings with quotes and list separators [packages/dsh-plugin/tests/drama-production.test.ts:177-180]().
*   **`targets` Map**: The `targets` map [packages/dsh-plugin/src/client/drama-production.ts:125-135]() is populated with `DramaDocumentTarget` entries for all parsed shots, assets, motions, visual assets, and screenplay scenes. This map allows the UI to quickly navigate to the source Markdown for any identified element.

### Diagnostics

The `validateProductionProtocol` function [packages/dsh-plugin/src/client/drama-production.ts:137-144]() (not shown, but inferred from usage) is called to identify and report issues within the parsed production data. These diagnostics are crucial for providing feedback to the creator about malformed entries, duplicate IDs, or unresolved references. Examples of diagnostics include:
*   `duplicate_id`: An ID is used more than once.
*   `malformed_heading`: A heading does not conform to the expected ID pattern.
*   `unknown_reference`: A referenced ID (e.g., an image prompt ID in a shot) does not exist.
*   `unknown_source`: A screenplay scene ID referenced by a shot does not exist.
*   `motion_without_shot`: A video prompt is defined without a corresponding shot.
*   `generated_visual_id`: A visual asset ID was generated because it was missing or invalid.
*   `invalid_visual_id`: A declared visual asset ID does not conform to the expected pattern [packages/dsh-plugin/tests/drama-production.test.ts:162-169]().

These diagnostics are collected in the `diagnostics` array of `DramaEpisodeProduction` [packages/dsh-plugin/src/client/drama-production.ts:84-84]() and are used by the UI to highlight problems [packages/dsh-plugin/src/client/drama-production-view.tsx:106-106]().

### Example Projection

```typescript
// From packages/dsh-plugin/tests/drama-production.test.ts
const production = parseEpisodeProduction({
  [`${episode}/剧本.md`]: "## EP001-SC001 内 · 门外 · 夜\n江辰：我回来了。",
  [`${episode}/分镜.md`]: storyboard, // Content from test fixture
  [`${episode}/图片提示词.md`]: imagePrompts, // Content from test fixture
  [`${episode}/视频提示词.md`]: videoPrompts, // Content from test fixture
  [`${episode}/视觉设定.md`]: "## 人物 · 江辰\n- ID：VISUAL-CHAR-JIANGCHEN\n- 识别锚点：左眉尾旧疤。"
}, episode);

// Example assertions from tests:
expect(production.shots).toHaveLength(1);
expect(production.shots[0]?.motion?.id).toBe("MOTION-EP001-001");
expect(production.targets.get("EP001-SC001")?.path).toBe(`${episode}/剧本.md`);
expect(production.targets.get("IMG-JIANGCHEN-SHEET")?.path).toBe(`${episode}/图片提示词.md`);
expect(production.visualAssets[0]).toMatchObject({ title: "江辰", kind: "character" });
expect(production.protocolVersion).toBe("short-drama/v1");
expect(production.diagnostics).toEqual([]);
```

Sources:
* packages/dsh-plugin/src/client/drama-production.ts
* packages/dsh-plugin/src/client/drama-production-view.tsx
* packages/dsh-plugin/tests/drama-production.test.ts

## Document Projection Data Flow

The following diagram illustrates the data flow from the raw Markdown documents to the `DramaEpisodeProduction` projection.

```mermaid
graph TD
    subgraph "Creator-First Markdown Documents"
        A["剧本.md"]
        B["视觉设定.md"]
        C["分镜.md"]
        D["图片提示词.md"]
        E["视频提示词.md"]
    end

    subgraph "Parsing Functions (packages/dsh-plugin/src/client/drama-production.ts)"
        P1["parseStoryboard()"]
        P2["parseVisualAssets()"]
        P3["parseImagePrompts()"]
        P4["parseVideoPrompts()"]
        P5["sectionTarget()"]
    end

    subgraph "Projection Logic (packages/dsh-plugin/src/client/drama-production.ts)"
        PE["parseEpisodeProduction()"]
        VL["validateProductionProtocol()"]
    end

    subgraph "Projected Data Structures"
        DS1["DramaShot[]"]
        DS2["DramaAsset[]"]
        DS3["DramaVisualAsset[]"]
        DS4["DramaMotionPrompt[]"]
        DS5["DramaDocumentTarget Map"]
        DS6["DramaProductionDiagnostic[]"]
        DEP["DramaEpisodeProduction"]
    end

    A -- Content --> PE
    B -- Content --> PE
    C -- Content --> PE
    D -- Content --> PE
    E -- Content --> PE

    PE -- Calls --> P1
    PE -- Calls --> P2
    PE -- Calls --> P3
    PE -- Calls --> P4
    PE -- Calls --> P5

    P1 -- Extracts --> DS1
    P2 -- Extracts --> DS3
    P3 -- Extracts --> DS2
    P4 -- Extracts --> DS4
    P5 -- Extracts --> DS5

    DS1 -- Links (shotId) --> DS4
    DS1 -- References (references) --> DS2
    DS1 -- References (source) --> A
    DS1, DS2, DS3, DS4, A -- Populates --> DS5

    PE -- Aggregates --> DS1, DS2, DS3, DS4, DS5
    PE -- Calls --> VL
    VL -- Generates --> DS6

    DS1, DS2, DS3, DS4, DS5, DS6 -- Assembles --> DEP
```
Title: Document Projection Data Flow
Sources:
* packages/dsh-plugin/src/client/drama-production.ts
* packages/dsh-plugin/tests/drama-production.test.ts

## Workbench Integration

The `DramaProductionView` component [packages/dsh-plugin/src/client/drama-production-view.tsx:104-104]() receives the `DramaEpisodeProduction` object as a prop named `production` [packages/dsh-plugin/src/client/drama-production-view.tsx:9-9](). This projected data is then used to render various sections of the workbench, such as:
*   **Shots**: Displaying `DramaShot` cards.
*   **Assets**: Displaying `DramaAsset` and `DramaVisualAsset` cards.
*   **Diagnostics**: Highlighting errors and warnings from `DramaProductionDiagnostic` objects.
*   **Navigation**: Enabling jumps to specific sections in the source Markdown files using the `targets` map and `onNavigate` callback [packages/dsh-plugin/src/client/drama-production-view.tsx:24-24]().

The projection is designed to be disposable, meaning it's re-generated whenever the underlying Markdown documents change, ensuring the workbench always reflects the latest creative input without becoming a secondary source of truth.

Sources:
* packages/dsh-plugin/src/client/drama-production-view.tsx

---

# Page: Production Intents, Prompts and Runtime

# Production Intents, Prompts and Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dsh-plugin/src/client/production-intents.ts
- packages/dsh-plugin/src/client/production-prompts.ts
- packages/dsh-plugin/src/client/production-runtime.ts
- packages/dsh-plugin/tests/production-prompts.test.ts
- packages/dsh-plugin/tests/production-runtime.test.ts

</details>



This page details the process of initiating production tasks for short dramas within the DSH environment. It covers how "prepare-only" `/short-drama-produce` requests are injected via the `ConversationController`, the lifecycle of a production job through its state machine (`awaiting_confirmation` -> `running` -> `dispatched_unknown`), the integration with DSH's queue and cancellation mechanisms, and the construction of prompts for various production types.

## Production Intent Injection

The plugin leverages DSH's `ConversationController` to inject production intents. These intents are represented by `ToolCallBlock` objects within the chat snapshot. The `settledProductionIntents` function [packages/dsh-plugin/src/client/production-intents.ts:31-40]() is responsible for replaying durable successful Agent UI intents in the official DSH Chat order. It iterates through the `chat.order` and `chat.nodes` to find `tool-call` nodes, specifically those related to the `OH_STORY_PRODUCTION_TOOL_NAME` [packages/dsh-plugin/src/production-intent.ts:4-7]().

Each `ToolCallBlock` is parsed by `parsedIntent` [packages/dsh-plugin/src/client/production-intents.ts:14-22]() to extract `ProductionIntentArgs` after validating the tool call and its arguments. This ensures that only valid production intents are processed.

```mermaid
graph TD
    A[DSH ChatSnapshot] --> B{Iterate chat.order};
    B --> C{Get node from chat.nodes};
    C -- node.kind == "tool-call" --> D{Extract root ToolCallBlock};
    D -- root exists --> E{Visit ToolCallBlock recursively};
    E --> F{Parse ToolCallBlock for ProductionIntent};
    F -- Valid Intent --> G[Add to SettledProductionIntent list];
    F -- Invalid Intent --> H[Skip];
    G --> E;
    E --> I[Return SettledProductionIntent[]];

    subgraph "packages/dsh-plugin/src/client/production-intents.ts"
        B -- "chat.order" --> C;
        C -- "chat.nodes" --> D;
        D -- "root" --> E;
        E -- "visit()" --> F;
        F -- "parsedIntent()" --> G;
        G -- "output" --> I;
    end
```
**Diagram: Production Intent Extraction from DSH Chat Snapshot**
Sources:
- [packages/dsh-plugin/src/client/production-intents.ts:14-22]()
- [packages/dsh-plugin/src/client/production-intents.ts:31-40]()
- [packages/dsh-plugin/src/production-intent.ts:4-7]()

## Job State Machine and Reconciliation

Production jobs within the plugin follow a defined state machine, managed by the `ProductionJob` interface [packages/dsh-plugin/src/client/production-runtime.ts:13-31](). The key statuses are:
- `awaiting_confirmation`: The job has been proposed but not yet confirmed by the user.
- `pending`: The job is waiting to be dispatched to the DSH queue.
- `running`: The job is actively being processed by DSH.
- `dispatched_unknown`: The job has been dispatched, but its exact status in the DSH queue is unknown.
- `succeeded`: The job completed successfully.
- `failed`: The job encountered an error and failed.
- `canceled`: The job was explicitly canceled by the user.

The `createPendingJob` function [packages/dsh-plugin/src/client/production-runtime.ts:48-68]() initializes a new job with a `pending` status.

The `reconcileProductionJobs` function [packages/dsh-plugin/src/client/production-runtime.ts:161-254]() is crucial for synchronizing the plugin's internal job state with the actual DSH Queue and workspace outputs. It takes into account the current list of jobs, the DSH queue entries, whether the DSH session is running, and the available media versions in the workspace. This reconciliation process updates job statuses based on external events, such as a job appearing in the DSH queue or new media outputs being generated.

A specific check, `compositionInFlight` [packages/dsh-plugin/src/client/production-runtime.ts:108-116](), prevents multiple composition jobs from being dispatched simultaneously, as they all target the same output path and could lead to race conditions or incorrect state.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> AwaitingConfirmation: User initiates production
    AwaitingConfirmation --> Pending: User confirms
    Pending --> Running: DSH dispatches job
    Running --> DispatchedUnknown: Job dispatched, status unknown
    Running --> Succeeded: Job completes successfully
    Running --> Failed: Job encounters error
    Running --> Canceled: User cancels job
    DispatchedUnknown --> Succeeded: DSH reports success
    DispatchedUnknown --> Failed: DSH reports failure
    DispatchedUnknown --> Canceled: DSH reports cancellation
    Succeeded --> [*]
    Failed --> [*]
    Canceled --> [*]

    state "Reconciliation Loop" as Reconciliation {
        direction LR
        Reconciliation_Start --> CheckQueue: Periodically
        CheckQueue --> UpdateJobStatus: Based on DSH Queue
        UpdateJobStatus --> CheckWorkspaceOutputs: Based on new media
        CheckWorkspaceOutputs --> UpdateJobStatus: Update job output
        UpdateJobStatus --> Reconciliation_End
    }

    AwaitingConfirmation --> Reconciliation
    Pending --> Reconciliation
    Running --> Reconciliation
    DispatchedUnknown --> Reconciliation
```
**Diagram: Production Job State Machine and Reconciliation**
Sources:
- [packages/dsh-plugin/src/client/production-runtime.ts:13-31]()
- [packages/dsh-plugin/src/client/production-runtime.ts:48-68]()
- [packages/dsh-plugin/src/client/production-runtime.ts:108-116]()
- [packages/dsh-plugin/src/client/production-runtime.ts:161-254]()

## Queue and Cancellation Integration

The plugin integrates with the DSH queue to track the status of dispatched jobs. The `queuedItemForJob` function [packages/dsh-plugin/src/client/production-runtime.ts:139-146]() identifies if a specific job is present in the DSH queue by matching its ID within the `preview` text of queue entries. This is crucial because the prompts explicitly include the job ID, allowing for reliable tracking.

The `activeProductionJobId` function [packages/dsh-plugin/src/client/production-runtime.ts:148-158]() determines if there's an active job that is not yet reflected in the DSH queue, indicating it's either `awaiting_confirmation`, `pending`, or `running` but not yet fully processed by DSH's external queue.

Cancellation is handled by updating the job's status to `canceled`. The reconciliation logic ensures that once a job is marked as `canceled` or `failed`, it cannot be revived by subsequent output changes [packages/dsh-plugin/tests/production-runtime.test.ts:65-87]().

## Prompt Construction

The plugin constructs specific prompts for different production intents, which are then sent to the DSH `ConversationController`. These prompts are carefully crafted to instruct the DSH agent to perform "prepare-only" actions, avoiding immediate confirmation or execution of the underlying provider. This allows the user to review the proposed production plan before committing.

Three main prompt types are generated:

1.  **`nativeProductionPrompt`** [packages/dsh-plugin/src/client/production-prompts.ts:6-31](): Used for single-item production tasks (e.g., generating a single image or video shot). It specifies the job ID, type, suggested adapter, target ID, creative document directory, reference materials, and output directory. Crucially, it includes instructions to "只准备当前单项生产任务，不运行 Provider" (only prepare the current single production task, do not run the Provider) and "不得 confirm 或 run" (must not confirm or run).

    ```
    /short-drama-produce

    只准备当前单项生产任务，不运行 Provider。
    - 任务 ID：${job.id}
    - 任务类型：${job.kind === "image" ? "图片/关键帧" : "镜头视频"}
    - 建议 adapter 契约：${job.kind === "image" ? "gpt-image-2" : "seedance"}（实际配置与模型以当前 DSH 运行环境为准）
    - 投产对象：${job.targetId}
    - 创作文档目录：${production.episodeDirectory}
    - 参考素材：
    ${referenceText}
    - 输出目录：${production.episodeDirectory}/制作成果/${job.targetId}
    - 输出文件名必须同时包含投产对象 ID 与任务 ID ${job.id}，以便 DSH 工作台关联版本。

    待预检提示词：
    ${job.prompt}

    按 short-drama-produce 的硬闸门建立临时 job 并执行 prepare，在 Chat 中完整展示 adapter、模型/profile、数量、参数、references、outputs 与 overwrite。此按钮只表达“准备预览”，不构成看到预览后的生产确认；不得 confirm 或 run。用户在后续消息明确确认这份预览后，才可调用 oh_story_production track_job 登记同一个任务 ID，并运行 Provider。只使用当前 DSH Preset 可见的工具；所有文件、网络、生成和命令操作继续遵守 DSH 权限与审批。
    ```

2.  **`nativeBatchPrompt`** [packages/dsh-plugin/src/client/production-prompts.ts:33-51](): Used for batch production tasks. Similar to single production, but emphasizes batch ID and output correlation. It also includes the "prepare-only" and "no confirm/run" directives.

    ```
    /short-drama-produce

    只准备当前批量生产任务，不运行 Provider。
    - 批次任务 ID：${job.id}
    - 任务类型：${job.kind === "image" ? "批量关键帧" : "批量镜头视频"}
    - 建议 adapter 契约：${job.kind === "image" ? "gpt-image-2" : "seedance"}（实际配置与模型以当前 DSH 运行环境为准）
    - 创作文档目录：${production.episodeDirectory}
    - 输出根目录：${production.episodeDirectory}/制作成果
    - 每个输出文件名必须包含对应镜头 ID 与批次任务 ID ${job.id}。

    ${candidates.map((item) => `## ${item.id}\n${item.prompt}`).join("\n\n")}

    把数量、逐项输出和成本边界完整展示给创作者。此按钮只表达“准备预览”，不构成看到预览后的生产确认；不得 confirm 或 run。用户在后续消息明确确认这份预览后，才可调用 oh_story_production track_job 登记同一个批次任务 ID，并运行 Provider。只使用当前 DSH Preset 可见的工具；所有文件、网络、生成和命令操作继续遵守 DSH 权限与审批。
    ```

3.  **`nativeCompositionPrompt`** [packages/dsh-plugin/src/client/production-prompts.ts:53-69](): Used for composition tasks (assembling a final video). This prompt is different as it instructs the agent to "执行创作者已明确确认的成片装配任务" (execute the composition task explicitly confirmed by the creator), implying that this action is intended to be run directly after user confirmation. It specifies the ordered paths for composition and the output location.

    ```
    /short-drama-edit

    执行创作者已明确确认的成片装配任务。
    - 任务 ID：${job.id}
    - 剧集：${production.episodeDirectory}
    - 创作者在成片视图排定的镜序，不得自行换序：
    ${orderedPaths.map((path, index) => `${String(index + 1)}. ${path}`).join("\n")}
    - 剪辑单：${production.episodeDirectory}/剪辑单.md
    - 输出：${production.episodeDirectory}/制作成果/成片/

    先写剪辑单再渲染。逐段看完素材后写下真实的入出点、取舍理由、声音处理与字幕，不要按镜序凭空填时间；字幕逐字取自剧本.md。剪辑单落盘后依次运行 edit_tool.py 的 check 与 render，check 报出的问题先改文档再重跑。缺失或不可用的素材写进「未采用镜头」并说明属于哪一类，不要退回去生成新素材，也不要改动剧本、分镜或视频提示词的语义。字幕默认走零依赖的 ffmpeg 路线；改用 Remotion 需要先安装 Node 依赖并逐帧过无头浏览器，只有创作者明确同意这次安装时才走。ffmpeg 与 ffprobe 通过当前 DSH 执行环境调用，不可用时如实报出来，不要把「没测」写成「通过」。所有命令和写入继续遵守 DSH 权限与审批，不得伪造成功。
    ```

These prompts ensure that the DSH agent understands the specific intent and constraints of each production task, especially the "prepare-only" nature of initial requests. The `authorityBoundary` constant [packages/dsh-plugin/src/client/production-prompts.ts:4]() is appended to all prompts to reinforce DSH's security and permission model.

```mermaid
graph TD
    A[User Action: Produce Single Shot] --> B{nativeProductionPrompt()};
    A[User Action: Produce Batch Shots] --> C{nativeBatchPrompt()};
    A[User Action: Compose Episode] --> D{nativeCompositionPrompt()};

    B --> E[Construct /short-drama-produce prompt];
    C --> E;
    D --> F[Construct /short-drama-edit prompt];

    E -- "Prepare-only, no run/confirm" --> G[DSH ConversationController];
    F -- "Execute confirmed task" --> G;

    G --> H[DSH Agent];
    H --> I[DSH Queue];
    I --> J[Production Job State Machine];

    subgraph "packages/dsh-plugin/src/client/production-prompts.ts"
        B -- "nativeProductionPrompt" --> E;
        C -- "nativeBatchPrompt" --> E;
        D -- "nativeCompositionPrompt" --> F;
    end
    subgraph "packages/dsh-plugin/src/client/production-runtime.ts"
        J -- "reconcileProductionJobs" --> I;
    end
```
**Diagram: Prompt Construction and DSH Interaction Flow**
Sources:
- [packages/dsh-plugin/src/client/production-prompts.ts:4]()
- [packages/dsh-plugin/src/client/production-prompts.ts:6-31]()
- [packages/dsh-plugin/src/client/production-prompts.ts:33-51]()
- [packages/dsh-plugin/src/client/production-prompts.ts:53-69]()
- [packages/dsh-plugin/tests/production-prompts.test.ts:11-33]()
- [packages/dsh-plugin/tests/production-prompts.test.ts:35-54]()

---

# Page: Game Studio and Video Studio

# Game Studio and Video Studio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dsh-plugin/src/client/index.tsx
- packages/dsh-plugin/src/client/video-studio.tsx
- packages/dsh-plugin/src/game-verification.ts
- packages/dsh-plugin/tests/game-preview-boundary.test.ts

</details>



This page details the implementation of the Game Studio and Video Studio workbenches, which provide two-column preview surfaces within the DSH client. The Game Studio features an iframe-based game preview with digest fingerprinting and explicit version loading, while the Video Studio offers a video player, an artifact panel, and runtime preflight checks.

## Game Studio

The Game Studio provides a preview environment for interactive game projects. It leverages an `<iframe>` to embed the game, ensuring a strong security boundary.

### Game Project Model

Game projects are represented by the `GameProject` interface [packages/dsh-plugin/src/client/index.tsx:84-92](). This interface includes:
- `id`: A unique identifier for the project.
- `root`: The root directory of the game project within the workspace.
- `title`: The display title of the game.
- `source`: Indicates if the game is from the workspace or an example.
- `previewReady`: A boolean indicating if a preview is available.
- `previewUrl`: The URL to load the game preview.
- `previewVersion`: A digest fingerprint of the game's content, used for versioning and cache busting.

The host-side discovery and verification of game adaptation projects involve a "six-check QA" process and digest binding states (`PINNED`, `UNBOUND`, `STALE`) [packages/dsh-plugin/src/game-verification.ts:1-46](). This ensures the integrity and freshness of the game preview.

### Preview Rendering and Security

The game preview is rendered within an `<iframe>` element. The `previewUrl` for the iframe is constructed to point to a specific host route that serves the game assets. This route is secured with a strict Content Security Policy (CSP) to prevent unauthorized access and script execution.

#### Content Security Policy (CSP)

The `previewContentSecurityPolicy` function [packages/dsh-plugin/tests/game-preview-boundary.test.ts:8-24]() generates a CSP that:
- Confines all preview responses, not just HTML documents, with `sandbox allow-scripts`.
- Sets `default-src 'none'` to block all resources by default.
- Explicitly allows connections to the game assets URL using `connect-src ${assets}`.
- Disables object embedding with `object-src 'none'`.
- Prevents base URL manipulation with `base-uri 'none'`.

This strict CSP ensures that the embedded game cannot interact with the parent DSH application or access external resources beyond its designated assets.

#### Digest Fingerprinting and Version Loading

The `previewVersion` field in `GameProject` [packages/dsh-plugin/src/client/index.tsx:91]() is crucial for ensuring that the preview reflects the latest state of the game project. When the `previewVersion` changes, the iframe's `src` attribute is updated, forcing the browser to reload the game with the new content. This mechanism, combined with the `WorkspaceVerificationTracker` [packages/dsh-plugin/src/game-verification.ts:20-46](), allows the system to track the freshness of the game preview relative to its verified state.

The `WorkspaceVerificationTracker` observes the `verificationRevision` (from QA) and the `previewVersion` (from the current build) to determine the binding state:
- `UNBOUND`: No verification revision or initial observation.
- `CURRENT`: The current preview version matches the verified revision.
- `STALE`: The preview version has changed since the last verification.

This tracking helps creators understand if their preview is up-to-date with the last verified state.

### Game Project Root Validation

The `gameRoot` function [packages/dsh-plugin/tests/game-preview-boundary.test.ts:28-46]() validates the root path of game projects. It accepts valid creator project names while rejecting paths that attempt traversal, nesting, or hidden entries. This prevents malicious path manipulation and ensures that game projects are located in expected directories.

```mermaid
graph TD
    subgraph "DSH Client (Browser)"
        WorkbenchUI[("Workbench UI")]
        GameStudio[("Game Studio Component")]
        GameIframe[("Game Preview iframe")]
    end

    subgraph "DSH Host (Server)"
        GameProjectModel[("GameProject Model")]
        WorkspaceRoute[("Workspace Route /oh-story/game-preview")]
        GameVerificationTracker[("WorkspaceVerificationTracker")]
        CSPGenerator[("Content Security Policy Generator")]
    end

    GameStudio -->|Renders| GameIframe
    GameIframe -->|Requests game assets via src| WorkspaceRoute
    WorkspaceRoute -->|Retrieves GameProject data| GameProjectModel
    GameProjectModel -->|Provides previewUrl, previewVersion| WorkspaceRoute
    WorkspaceRoute -->|Applies CSP| CSPGenerator
    CSPGenerator -->|Returns CSP headers| GameIframe
    GameProjectModel -->|Updates verification state| GameVerificationTracker
    GameVerificationTracker -->|Provides binding status (CURRENT, STALE, UNBOUND)| GameStudio
    GameStudio -->|Displays status to user| WorkbenchUI

    style GameIframe fill:#f9f,stroke:#333,stroke-width:2px
    style WorkspaceRoute fill:#ccf,stroke:#333,stroke-width:2px
    style GameVerificationTracker fill:#cfc,stroke:#333,stroke-width:2px
    style CSPGenerator fill:#fcc,stroke:#333,stroke-width:2px
```
**Diagram: Game Studio Data Flow**
Sources:
- [packages/dsh-plugin/src/client/index.tsx:84-92]()
- [packages/dsh-plugin/src/game-verification.ts:1-46]()
- [packages/dsh-plugin/tests/game-preview-boundary.test.ts:8-24]()
- [packages/dsh-plugin/tests/game-preview-boundary.test.ts:28-46]()

## Video Studio

The Video Studio provides a dedicated interface for previewing and managing video recap projects. It features a video player and an artifact panel, along with preflight checks for the host environment.

### Video Project Model

Video projects are defined by the `VideoProject` interface [packages/dsh-plugin/src/client/video-studio.tsx:21-31]():
- `id`: Unique identifier.
- `root`: Root directory of the video project.
- `title`: Display title.
- `state`: Current production state (`not-started`, `working`, `waiting`, `ready`).
- `stage`, `stageLabel`: Current production stage and its human-readable label.
- `nextArtifact`: Path to the next expected artifact.
- `previews`: An array of `VideoPreviewAsset` [packages/dsh-plugin/src/client/video-studio.tsx:5-12]() objects, representing different versions of the video (source, edited, final).
- `artifacts`: An array of `VideoArtifactSummary` [packages/dsh-plugin/src/client/video-studio.tsx:14-19]() objects, detailing various production outputs like plans, scripts, subtitles, and quality reports.

The `preferredPreview` function [packages/dsh-plugin/src/client/video-studio.tsx:41-45]() determines the most relevant video asset to display, prioritizing `final`, then `edited`, then `source`. Similarly, `preferredArtifact` [packages/dsh-plugin/src/client/video-studio.tsx:62-67]() selects the most important artifact for display.

### Video Player (`VideoPreview` Component)

The `VideoPreview` component [packages/dsh-plugin/src/client/video-studio.tsx:73-137]() handles the display of video assets.
- **Dynamic Loading**: It allows switching between different preview roles (source, edited, final) using tabs.
- **Version Control**: The `revision` state [packages/dsh-plugin/src/client/video-studio.tsx:79]() is incremented to force a reload of the video player when a new version is available or explicitly requested.
- **Runtime State Display**: It shows the current status of the video, including loading, ready, error, and agent activity (`Agent 正在更新项目 · 当前播放保持不变` [packages/dsh-plugin/src/client/video-studio.tsx:97]()).
- **Media URL Construction**: The video `src` is constructed using `endpoint("media", sessionId, loaded.path)` [packages/dsh-plugin/src/client/video-studio.tsx:100](), ensuring proper authentication and access to the media file. The `version` and `reload` parameters are appended to the URL for cache busting and explicit version loading.
- **Actions**: Provides buttons for reloading the video, entering fullscreen, and opening the video in a new window.

### Artifact Panel (`VideoArtifacts` Component)

The `VideoArtifacts` component [packages/dsh-plugin/src/client/video-studio.tsx:139-260]() displays a list of generated artifacts for the video project.
- **Artifact Selection**: Users can select an artifact from a list, and its content (if text-based) is fetched and displayed.
- **Preflight Checks**: Before displaying artifacts or allowing certain operations, the component performs `VideoPreflight` [packages/dsh-plugin/src/client/video-studio.tsx:34-39]() checks. This includes verifying the presence and functionality of:
    - Python (`python: { ok: boolean; version?: string }`)
    - FFmpeg (`ffmpeg: { ok: boolean; subtitles: boolean }`)
    - FFprobe (`ffprobe: { ok: boolean }`)
    - Credentials for external services (`credentials: { mimo: boolean; fish: boolean; ttsProvider: string }`)
- **Content Display**: For text-based artifacts (like JSON or Markdown), the content is fetched via `endpoint("file", sessionId, selected)` [packages/dsh-plugin/src/client/video-studio.tsx:149]() and displayed.

```mermaid
graph TD
    subgraph "DSH Client (Browser)"
        VideoStudioComponent[("VideoStudio Component")]
        VideoPreviewComponent[("VideoPreview Component")]
        VideoArtifactsComponent[("VideoArtifacts Component")]
        VideoPlayer[("HTML <video> element")]
        ArtifactContentDisplay[("Artifact Content Display")]
    end

    subgraph "DSH Host (Server)"
        VideoProjectModel[("VideoProject Model")]
        MediaEndpoint[("Media Endpoint /oh-story/media")]
        FileEndpoint[("File Endpoint /oh-story/file")]
        HostPreflight[("Host Preflight Checks")]
    end

    VideoStudioComponent -->|Manages state| VideoPreviewComponent
    VideoStudioComponent -->|Manages state| VideoArtifactsComponent

    VideoPreviewComponent -->|Gets project data| VideoProjectModel
    VideoPreviewComponent -->|Constructs media URL| MediaEndpoint
    MediaEndpoint -->|Serves video bytes| VideoPlayer
    VideoPlayer -->|onLoadedMetadata, onError| VideoPreviewComponent[Update state]

    VideoArtifactsComponent -->|Gets project data| VideoProjectModel
    VideoArtifactsComponent -->|Requests artifact content| FileEndpoint
    FileEndpoint -->|Serves artifact content| ArtifactContentDisplay
    VideoArtifactsComponent -->|Requests preflight status| HostPreflight
    HostPreflight -->|Returns Python, FFmpeg, FFprobe, Credentials status| VideoArtifactsComponent[Display preflight status]

    style VideoPlayer fill:#f9f,stroke:#333,stroke-width:2px
    style MediaEndpoint fill:#ccf,stroke:#333,stroke-width:2px
    style FileEndpoint fill:#ccf,stroke:#333,stroke-width:2px
    style HostPreflight fill:#cfc,stroke:#333,stroke-width:2px
```
**Diagram: Video Studio Data Flow**
Sources:
- [packages/dsh-plugin/src/client/video-studio.tsx:21-31]()
- [packages/dsh-plugin/src/client/video-studio.tsx:5-12]()
- [packages/dsh-plugin/src/client/video-studio.tsx:14-19]()
- [packages/dsh-plugin/src/client/video-studio.tsx:41-45]()
- [packages/dsh-plugin/src/client/video-studio.tsx:62-67]()
- [packages/dsh-plugin/src/client/video-studio.tsx:73-137]()
- [packages/dsh-plugin/src/client/video-studio.tsx:100]()
- [packages/dsh-plugin/src/client/video-studio.tsx:139-260]()
- [packages/dsh-plugin/src/client/video-studio.tsx:34-39]()
- [packages/dsh-plugin/src/client/video-studio.tsx:149]()

---

# Page: Pinned Knowledge Assets

# Pinned Knowledge Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CONTRIBUTING.md
- packages/knowledge/drama/LICENSE.upstream
- packages/knowledge/drama/manifest.json

</details>



This page provides a high-level overview of the pinned knowledge assets within the `packages/knowledge` directory. These assets represent the core skill suites that empower the `oh-story-dsh` plugin, enabling it to offer specialized creative workbenches. We will cover the four main upstream skill suites, their manifests, the hash verification process, and the synchronization workflow. For detailed information on each topic, please refer to the linked child pages.

The `packages/knowledge` directory [packages/knowledge/drama/LICENSE.upstream:1-21]() contains four distinct skill suites: `oh-story`, `drama`, `novel-to-game`, and `video-recap`. These are not developed directly within this repository but are "pinned" from upstream sources. This pinning ensures that the plugin operates with a known, stable set of skills, while also providing a mechanism to track and update them.

## Upstream Skill Suites

The `oh-story-dsh` plugin integrates with four primary upstream skill suites, each residing in its own subdirectory within `packages/knowledge`. These suites provide the foundational knowledge and capabilities for the various creative workbenches offered by the plugin.

*   **`oh-story`**: This suite underpins the general "Oh Story" creative workbench.
*   **`drama`**: This suite, located at `packages/knowledge/drama` [packages/knowledge/drama/LICENSE.upstream:1-21](), provides the skills necessary for the short-drama production workbench. An example of its manifest can be seen in `packages/knowledge/drama/manifest.json` [packages/knowledge/drama/manifest.json:1-183]().
*   **`novel-to-game`**: This suite supports the "Novel to Game" adaptation process.
*   **`video-recap`**: This suite enables the video recap and editing functionalities.

Each of these directories contains the skill definitions, agent configurations, and reference documents that the plugin utilizes.

Sources:
- [packages/knowledge/drama/LICENSE.upstream:1-21]()
- [packages/knowledge/drama/manifest.json:1-183]()

## Asset Manifests and Hash Verification

Each pinned knowledge asset suite includes a `manifest.json` file, such as `packages/knowledge/drama/manifest.json` [packages/knowledge/drama/manifest.json:1-183](). This manifest serves as a critical component for managing and verifying the integrity of the pinned assets. It records metadata about the upstream repository, the specific commit hash from which the assets were pulled, and a list of all included files along with their SHA256 hashes and byte sizes.

The `manifest.json` ensures that the local copies of the knowledge assets are exactly what is expected from the upstream source. The `sha256` hashes for each file are used to detect any unauthorized or accidental modifications to the pinned assets. This mechanism is crucial for maintaining the reliability and security of the plugin's knowledge base.

For details on how these manifests are used for integrity checks and synchronization, see [Asset Manifests, Sync and Parity Checks](#4.1).

Sources:
- [packages/knowledge/drama/manifest.json:1-183]()

## Synchronization Workflow and Parity Checks

The process of updating and verifying the pinned knowledge assets involves a specific synchronization workflow. This workflow is designed to pull the latest versions of the assets from their respective upstream repositories and then verify their integrity against the `manifest.json`.

The `CONTRIBUTING.md` [CONTRIBUTING.md:40-47]() outlines the commands used for local synchronization:
*   `pnpm assets:sync:story`
*   `pnpm assets:sync:drama`
*   `pnpm assets:sync:video`
*   `pnpm assets:check`

These commands facilitate pulling from adjacent upstream checkouts and then performing hash integrity checks. It is explicitly stated that "同步提交必须连同 manifest 更新一起评审。不要手工修改固定资产后绕过哈希校验。" (Synchronization commits must be reviewed along with manifest updates. Do not manually modify pinned assets to bypass hash verification.) [CONTRIBUTING.md:48-49](). This emphasizes the importance of maintaining parity with upstream and ensuring that any changes are properly reflected in the manifests.

For a comprehensive understanding of the synchronization process, including how parity checks guard against upstream drift, refer to [Asset Manifests, Sync and Parity Checks](#4.1).

Sources:
- [CONTRIBUTING.md:40-49]()

## Bridging Natural Language Space to Code Entity Space

The following diagram illustrates how the conceptual "Pinned Knowledge Assets" translate into concrete code entities within the `oh-story-dsh` codebase. It highlights the relationship between the high-level skill suites and their physical location and verification mechanisms.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Pinned Knowledge Assets"]
        B["Upstream Skill Suites"]
        C["Manifests & Verification"]
        D["Synchronization Workflow"]
    end

    subgraph "Code Entity Space"
        E["packages/knowledge"]
        F["packages/knowledge/oh-story"]
        G["packages/knowledge/drama"]
        H["packages/knowledge/novel-to-game"]
        I["packages/knowledge/video-recap"]
        J["manifest.json"]
        K["SHA256 Hashes"]
        L["pnpm assets:sync:*"]
        M["pnpm assets:check"]
        N["CONTRIBUTING.md"]
    end

    A --> B
    A --> C
    A --> D

    B --> F
    B --> G
    B --> H
    B --> I

    E --> F
    E --> G
    E --> H
    E --> I

    F --> J
    G --> J
    H --> J
    I --> J

    J --> K
    C --> J
    C --> K

    D --> L
    D --> M
    D --> N

    L --> F
    L --> G
    L --> H
    L --> I

    M --> J
    M --> K
```
Title: "Pinned Knowledge Assets: Natural Language to Code Entity Mapping"
Sources:
- [packages/knowledge/drama/manifest.json:1-183]()
- [CONTRIBUTING.md:40-47]()

## Case Study: `short-drama-assets` Skill Anatomy

To provide a concrete example of a pinned knowledge asset, the `short-drama-assets` skill within the `drama` suite serves as an excellent case study. This skill includes various components that are typical of a well-defined knowledge asset.

The `manifest.json` for `drama` [packages/knowledge/drama/manifest.json:1-183]() lists numerous files under `skills/short-drama-assets/`, including:
*   `SKILL.md`: The primary documentation for the skill [packages/knowledge/drama/manifest.json:28-31]().
*   `agents/openai.yaml`: Agent configurations [packages/knowledge/drama/manifest.json:32-34]().
*   `assets/*.jsonl`: Example JSONL assets like `character-look.example.jsonl` [packages/knowledge/drama/manifest.json:38-40]() and `continuity.example.jsonl` [packages/knowledge/drama/manifest.json:41-43]().
*   `references/*.md`: Reference documents such as `identity-vs-variant.md` [packages/knowledge/drama/manifest.json:98-100]() and `stage-contract.md` [packages/knowledge/drama/manifest.json:118-121]().

These files collectively define the capabilities and knowledge base for the `short-drama-assets` skill. Understanding their structure and purpose is key to working with the drama production workbench.

For an in-depth exploration of the `short-drama-assets` skill, including its `SKILL.md`, agent configurations, example JSONL assets, and the various reference documents (identity vs variant, continuity lock/delta, stage contract, occurrence extraction), please see [short-drama-assets Skill Anatomy](#4.2).

Sources:
- [packages/knowledge/drama/manifest.json:1-183]()

## Workflow Diagram: Syncing and Checking Pinned Assets

The following diagram illustrates the typical workflow for synchronizing and verifying pinned knowledge assets, as described in the `CONTRIBUTING.md` [CONTRIBUTING.md:40-47]().

```mermaid
graph TD
    A["Developer Action: Update Upstream Checkout"] --> B["OH_STORY_UPSTREAM_DIR=/path/to/oh-story-claudecode"]
    B --> C["DRAMA_SKILLS_UPSTREAM_DIR=/path/to/drama-skills"]
    C --> D["VIDEO_RECAP_UPSTREAM_DIR=/path/to/video-recap-skills"]

    D --> E["pnpm assets:sync:story"]
    D --> F["pnpm assets:sync:drama"]
    D --> G["pnpm assets:sync:video"]

    E --> H["Update packages/knowledge/oh-story"]
    F --> I["Update packages/knowledge/drama"]
    G --> J["Update packages/knowledge/video-recap"]

    H --> K["Update manifest.json (oh-story)"]
    I --> L["Update manifest.json (drama)"]
    J --> M["Update manifest.json (video-recap)"]

    K --> N["pnpm assets:check"]
    L --> N
    M --> N

    N --> O{"Manifests & Hashes Match?"}
    O -- "Yes" --> P["Assets are Synchronized and Verified"]
    O -- "No" --> Q["Error: Hash Mismatch / Manual Modification Detected"]

    P --> R["Commit Changes (including manifest updates)"]
    Q --> S["Investigate and Resolve Discrepancy"]
```
Title: "Pinned Knowledge Assets Synchronization and Verification Workflow"
Sources:
- [CONTRIBUTING.md:40-49]()

---

# Page: Asset Manifests, Sync and Parity Checks

# Asset Manifests, Sync and Parity Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CONTRIBUTING.md
- docs/VALIDATION.md
- packages/knowledge/drama/manifest.json

</details>



This page details the management of pinned knowledge assets within the `oh-story-dsh` plugin. It covers how these assets are synchronized from upstream repositories, how their integrity is verified using `manifest.json` files and SHA256 hashes, and the scripts that perform parity checks to guard against unintended drift from upstream sources. The primary goal is to ensure that the plugin's bundled knowledge assets are consistent, verifiable, and up-to-date with their respective upstream projects.

## Asset Synchronization from Upstream Checkouts

The `oh-story-dsh` plugin bundles several knowledge asset sets, each originating from a separate upstream repository. These include:
*   Oh Story: `packages/knowledge/oh-story`
*   Drama Skills: `packages/knowledge/drama`
*   Video Recap Skills: `packages/knowledge/video-recap`

To synchronize these assets, developers use specific `pnpm` scripts that pull from adjacent upstream checkouts. These scripts require environment variables to specify the path to the upstream repository.

The synchronization commands are:
*   `OH_STORY_UPSTREAM_DIR=/path/to/oh-story-claudecode pnpm assets:sync:story` [CONTRIBUTING.md:42-42]()
*   `DRAMA_SKILLS_UPSTREAM_DIR=/path/to/drama-skills pnpm assets:sync:drama` [CONTRIBUTING.md:43-43]()
*   `VIDEO_RECAP_UPSTREAM_DIR=/path/to/video-recap-skills pnpm assets:sync:video` [CONTRIBUTING.md:44-44]()

After synchronization, it is crucial to run `pnpm assets:check` to verify the integrity of the newly synced assets [CONTRIBUTING.md:45-45](). Any synchronization commit must include an update to the corresponding `manifest.json` file and undergo review [CONTRIBUTING.md:46-46](). Manual modification of pinned assets without hash verification is strictly prohibited [CONTRIBUTING.md:46-47]().

### Asset Synchronization Workflow

The following diagram illustrates the asset synchronization process:

```mermaid
graph TD
    A[Upstream Repository Checkout] --> B{pnpm assets:sync:*}
    B -- OH_STORY_UPSTREAM_DIR --> C[packages/knowledge/oh-story]
    B -- DRAMA_SKILLS_UPSTREAM_DIR --> D[packages/knowledge/drama]
    B -- VIDEO_RECAP_UPSTREAM_DIR --> E[packages/knowledge/video-recap]
    C --> F[manifest.json update]
    D --> F
    E --> F
    F --> G{pnpm assets:check}
    G -- "Hash integrity verified" --> H[Commit and Review]
    G -- "Hash mismatch" --> I[Error: Manual modification detected or sync failed]
```
**Diagram: Asset Synchronization Workflow**

Sources:
*   [CONTRIBUTING.md:40-47]()

## Manifest.json Hash Integrity (assets:check)

Each knowledge asset package (e.g., `packages/knowledge/drama`) contains a `manifest.json` file. This file serves as a critical component for ensuring the integrity and consistency of the bundled assets.

A `manifest.json` file typically includes:
*   `schemaVersion`: The version of the manifest schema.
*   `upstream`: Information about the upstream repository, including its URL and the specific `commit` hash from which the assets were synchronized [packages/knowledge/drama/manifest.json:3-5](). This links the bundled assets directly to a specific point in the upstream project's history.
*   `generatedAt`: A timestamp indicating when the manifest was generated [packages/knowledge/drama/manifest.json:7-7]().
*   `skills`: A list of skill identifiers included in the package [packages/knowledge/drama/manifest.json:8-20]().
*   `files`: A detailed list of all bundled files, each entry containing:
    *   `path`: The relative path of the file within the package [packages/knowledge/drama/manifest.json:23-23]().
    *   `sha256`: The SHA256 hash of the file's content [packages/knowledge/drama/manifest.json:24-24]().
    *   `bytes`: The size of the file in bytes [packages/knowledge/drama/manifest.json:25-25]().

The `pnpm assets:check` command is responsible for verifying that the SHA256 hashes of all files listed in the `manifest.json` match their actual content. This check is a crucial part of the `pnpm verify` quality gate [docs/VALIDATION.md:9-9](), ensuring that no unauthorized or accidental modifications have occurred to the pinned assets.

### Manifest Structure Example

```json
// packages/knowledge/drama/manifest.json
{
  "schemaVersion": 1,
  "upstream": {
    "repository": "https://github.com/zenstory-ai/drama-skills.git",
    "commit": "bc96c5eb9c91cccd1c613c2b34645c35f1989a28"
  },
  "generatedAt": "2026-09-10T13:26:14.809Z",
  "skills": [
    "short-drama",
    // ... other skills
  ],
  "files": [
    {
      "path": "LICENSE.upstream",
      "sha256": "840bdb5ba503ca4397f5a6049e6e8da182330f83bb70006d5656d7dd00674e9b",
      "bytes": 1082
    },
    {
      "path": "skills/short-drama-assets/SKILL.md",
      "sha256": "a8d3a4568b98ce256b8340bea221bb03f2cd8839f80485e46fae5a164c7bd737",
      "bytes": 5321
    }
    // ... other files
  ]
}
```
**Code Snippet: Example `manifest.json` structure**

Sources:
*   [packages/knowledge/drama/manifest.json:1-183]()
*   [CONTRIBUTING.md:45-45]()
*   [docs/VALIDATION.md:9-9]()

## Parity Checks and Guarding Upstream Drift

Beyond simple hash verification, the system employs "parity checks" to ensure that the bundled assets remain consistent with the upstream projects and to guard against unintended drift. These checks are integrated into the overall validation process.

The `pnpm verify` command, which is part of the deterministic quality gate, includes checks for "pinned asset hashes/catalogs" [docs/VALIDATION.md:9-9](). This ensures that the `manifest.json` accurately reflects the state of the bundled files.

Specific parity checks mentioned in the validation documentation include:
*   **Upstream integrity**: "Four knowledge manifests verify pinned commits, catalogs, every bundled file hash, portable-source exclusions, the Drama creator-first contract and its 0.7 assembly stage; all 11 bundled Drama selftests run without bytecode writes, the five demo documents verify recorded fixture hashes, NovelToGame parity covers the playable `jin-ping-mei` build, its six-check PASS record and authoring-material exclusions, and video-recap parity requires the complete six-Skill pipeline plus its orchestrator/inspect entry points" [docs/VALIDATION.md:25-28]().

This comprehensive set of checks ensures that:
1.  The `manifest.json` files correctly reference the upstream commit.
2.  All bundled files match their recorded hashes.
3.  Specific upstream contracts (like the Drama creator-first contract) are met.
4.  Self-tests from upstream projects (e.g., Drama selftests) can run successfully within the bundled context.
5.  Complex upstream projects (like NovelToGame and video-recap) maintain their expected functionality and structure.

If an upstream project undergoes a breaking change, the Pull Request must not only update the manifest but also address migration boundaries for old projects, and update the DSH bridge, demo fixtures, native browser tests, and real provider fixtures [CONTRIBUTING.md:48-51](). This proactive approach prevents silent drift and ensures compatibility.

### Parity Check Flow

```mermaid
graph TD
    A[Upstream Repository] --> B[Specific Commit Hash]
    B --> C[Asset Files]
    C --> D[Generate manifest.json]
    D -- "Includes file paths, SHA256, bytes" --> E[packages/knowledge/<skill>/manifest.json]
    E --> F{pnpm assets:check}
    F -- "Reads manifest.json" --> G[Recalculate SHA256 for bundled files]
    G -- "Compare hashes" --> H{Hashes Match?}
    H -- "Yes" --> I[Parity OK]
    H -- "No" --> J[Error: Asset Drift Detected]
    I --> K{Additional Parity Checks}
    K -- "e.g., Drama selftests, NovelToGame build, Video-recap pipeline" --> L{All Checks Pass?}
    L -- "Yes" --> M[Full Upstream Integrity Verified]
    L -- "No" --> N[Error: Functional Drift Detected]
```
**Diagram: Asset Parity Check Flow**

Sources:
*   [CONTRIBUTING.md:48-51]()
*   [docs/VALIDATION.md:9-9]()
*   [docs/VALIDATION.md:25-28]()

---

# Page: short-drama-assets Skill Anatomy

# short-drama-assets Skill Anatomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/knowledge/drama/skills/short-drama-assets/SKILL.md
- packages/knowledge/drama/skills/short-drama-assets/agents/openai.yaml
- packages/knowledge/drama/skills/short-drama-assets/assets/character-look.example.jsonl
- packages/knowledge/drama/skills/short-drama-assets/assets/continuity.example.jsonl
- packages/knowledge/drama/skills/short-drama-assets/assets/decisions.example.jsonl
- packages/knowledge/drama/skills/short-drama-assets/assets/location-view.example.jsonl
- packages/knowledge/drama/skills/short-drama-assets/assets/occurrences.example.jsonl
- packages/knowledge/drama/skills/short-drama-assets/assets/prop-state.example.jsonl
- packages/knowledge/drama/skills/short-drama-assets/examples/minimal/characters.jsonl
- packages/knowledge/drama/skills/short-drama-assets/examples/minimal/looks.jsonl
- packages/knowledge/drama/skills/short-drama-assets/references/asset-review-checklist.md
- packages/knowledge/drama/skills/short-drama-assets/references/character-and-look.md
- packages/knowledge/drama/skills/short-drama-assets/references/continuity-delta.md
- packages/knowledge/drama/skills/short-drama-assets/references/continuity-lock.md
- packages/knowledge/drama/skills/short-drama-assets/references/identity-vs-variant.md
- packages/knowledge/drama/skills/short-drama-assets/references/location-and-view.md
- packages/knowledge/drama/skills/short-drama-assets/references/occurrence-extraction.md
- packages/knowledge/drama/skills/short-drama-assets/references/prop-and-state.md
- packages/knowledge/drama/skills/short-drama-assets/references/stage-contract.md

</details>



This page provides a detailed case study of the `short-drama-assets` skill, which is a core component of the `oh-story-dsh` plugin for DeepSeek Harness. We will examine its definition, agent configurations, the structure of its example JSONL assets, and the underlying reference documents that guide its operation. The purpose is to illustrate how this skill facilitates the extraction and management of visual assets for short dramas, bridging the gap between natural language scripts and structured, reusable visual facts.

## Skill Definition and Purpose

The `short-drama-assets` skill is designed to extract visual facts from short drama scripts, such as characters, looks, locations, props, and cross-scene continuity. Its primary goal is to transform script text into reusable and consistent visual data, which is then recorded in a structured format for creators. The skill explicitly avoids generating image prompts or media directly, focusing instead on the foundational asset definition.

The skill's description highlights its use cases: "从短剧剧本拆出人物/造型、地点/视图、道具/状态和跨场连续性，写成创作者可读的视觉设定。用户说“拆角色/场景/道具”“做资产设定”“判断复用还是新变体”“更新造型/道具状态”，或拿现成剧本直接做视觉资产准备时使用；不写图片提示词，不生成媒体。" [packages/knowledge/drama/skills/short-drama-assets/SKILL.md:2-4]()

Key principles of the skill include:
*   **Reusability**: Avoid creating new assets for every appearance; prioritize reuse and variants.
*   **Creator-readable**: Output visual settings in a format understandable by creators.
*   **Fact-focused**: Concentrate on visible facts and their changes, not script semantics or camera movements.
*   **Continuity**: Manage cross-scene continuity locks and deltas.

Sources:
*   [packages/knowledge/drama/skills/short-drama-assets/SKILL.md:2-10]()

## Agent Configuration

The `short-drama-assets` skill is exposed to the DSH agent through a YAML configuration file. This file defines the skill's display name, a short description, and a default prompt that guides the agent's interaction.

```yaml
interface:
  display_name: "短剧资产拆解"
  short_description: "从剧本拆解角色场景道具、身份变体、状态变化与跨场连续性"
  default_prompt: "使用 $short-drama-assets 从已接受剧本拆解并核对角色、场景、道具、变体和连续性。"
```
The `display_name` and `short_description` provide user-friendly labels for the skill within the DSH interface. The `default_prompt` offers a starting point for users to invoke the skill, instructing it to "use $short-drama-assets to decompose and verify characters, scenes, props, variants, and continuity from the accepted script." [packages/knowledge/drama/skills/short-drama-assets/agents/openai.yaml:2-4]()

Sources:
*   [packages/knowledge/drama/skills/short-drama-assets/agents/openai.yaml:1-4]()

## Example JSONL Assets

The `short-drama-assets` skill produces and consumes various JSONL (JSON Lines) files, which represent structured visual facts. These files are organized into different categories, such as `characters.jsonl`, `looks.jsonl`, `locations.jsonl`, `location-views.jsonl`, `props.jsonl`, `prop-states.jsonl`, `occurrences.jsonl`, `decisions.jsonl`, and `continuity.jsonl`. Each line in these files is a self-contained JSON object representing a record.

### Character and Look Assets

Character and Look assets define the identity and appearance of characters.
*   **Character**: Represents the persistent identity of a character, including `identity_anchors` (e.g., "窄长脸", "左眉尾短缺口") and `persistent_performance_facts`. It also includes `not_identity` elements that are temporary and should not be used for identification. [packages/knowledge/drama/skills/short-drama-assets/assets/character-look.example.jsonl:2]()
*   **Look**: Describes a specific appearance of a character at a given time, referencing a base character and detailing `differences` in wardrobe, styling, injuries, etc. It specifies a `validity` period (`from` and `until`). [packages/knowledge/drama/skills/short-drama-assets/assets/character-look.example.jsonl:3]()

The separation of Character and Look allows for reusing character identity while accommodating changes in appearance due to events like costume changes or injuries [packages/knowledge/drama/skills/short-drama-assets/references/character-and-look.md:15-19]().

Example `character` record:
```json
{"example_only":true,"destination":"设定集/characters.jsonl","schema_version":"1.0.0-draft","record_type":"character","character_id":"CHAR-GUHE","display_name":"顾禾","aliases":["小顾"],"identity_anchors":["窄长脸","左眉尾短缺口","自然卷黑发","肩背略前倾"],"persistent_performance_facts":["说话前常先观察对方手里的物件"],"voice_direction":{...},"not_identity":["本集橙色雨衣","右肩湿痕","瞬时低头"],"source_refs":[{"src":"screenplay-index","record_id":"BLK-EP003-SC004-A01"}],"creator_acceptance":{"status":"accepted","decision_ref":{"src":"cd-char-001","record_id":"CD-CHAR-001"}}}
```
[packages/knowledge/drama/skills/short-drama-assets/assets/character-look.example.jsonl:2]()

Example `look` record:
```json
{"example_only":true,"destination":"设定集/looks.jsonl","schema_version":"1.0.0-draft","record_type":"look","look_id":"LOOK-GUHE-RAIN","character_ref":{"src":"characters","record_id":"CHAR-GUHE"},"base_look_id":"LOOK-GUHE-WORK","differences":{"wardrobe_layers":["工作装外加橙色旧雨衣"],"hair_styling":["低束，兜帽放下"],"makeup":[],"injury":[],"weathering":[]},"cause_ref":{"src":"screenplay-index","record_id":"BLK-EP003-SC004-A01"},"validity":{"from":"EP003/SC004/BLK-EP003-SC004-A01","until":"EP003/SC006/BLK-EP003-SC006-A03"},"creator_acceptance":{"status":"accepted","decision_ref":{"src":"cd-look-001","record_id":"CD-LOOK-001"}}}
```
[packages/knowledge/drama/skills/short-drama-assets/assets/character-look.example.jsonl:3]()

Sources:
*   [packages/knowledge/drama/skills/short-drama-assets/assets/character-look.example.jsonl:1-3]()
*   [packages/knowledge/drama/skills/short-drama-assets/references/character-and-look.md:15-19]()

### Location and View Assets

Location and View assets define the physical spaces and specific perspectives within them.
*   **Location**: Describes the persistent spatial identity of a place, including `spatial_identity` (shape, zones, entrances, fixed anchors) and `not_identity` elements that are temporary. [packages/knowledge/drama/skills/short-drama-assets/assets/location-view.example.jsonl:2]()
*   **Location View**: Represents a specific visual perspective or state of a location, referencing a base location and detailing `state_differences` like time, weather, or lighting. It also includes an `orientation` describing the viewpoint. [packages/knowledge/drama/skills/short-drama-assets/assets/location-view.example.jsonl:3]()

Example `location` record:
```json
{"example_only":true,"destination":"设定集/locations.jsonl","schema_version":"1.0.0-draft","record_type":"location","location_id":"LOC-FERRY-OFFICE","display_name":"旧渡站值班室","spatial_identity":{"shape":"狭长室内","zones":["柜台内工作区","柜台外等候区"],"entrances":[{"id":"north_door","connects_to":"LOC-FERRY-HALL"}],"fixed_anchors":["东侧河窗","西侧整面旧柜台","柜台后墙配电箱"],"materials":["磨损木柜台","灰白粉刷墙","旧金属窗框"]},"not_identity":["夜间","停电","顾禾站在北门","低机位"],"source_refs":[{"src":"screenplay-index","record_id":"BLK-EP003-SC004-H01"}],"creator_acceptance":{"status":"accepted","decision_ref":{"src":"cd-loc-001","record_id":"CD-LOC-001"}}}
```
[packages/knowledge/drama/skills/short-drama-assets/assets/location-view.example.jsonl:2]()

Example `location_view` record:
```json
{"example_only":true,"destination":"设定集/location-views.jsonl","schema_version":"1.0.0-draft","record_type":"location_view","view_id":"VIEW-FERRY-OFFICE-NORTH-BLACKOUT","location_ref":{"src":"locations","record_id":"LOC-FERRY-OFFICE"},"base_view_id":"VIEW-FERRY-OFFICE-NORTH-NIGHT","orientation":{"from_zone":"柜台内工作区","toward":"北门","visible_fixed_anchors":["北门","东侧河窗","柜台后墙配电箱"]},"state_differences":{"dressing":[],"time":"night","weather":"heavy_rain_outside","light":["顶灯熄灭","河窗冷光保留"]},"cause_ref":{"src":"screenplay-index","record_id":"BLK-EP003-SC004-A04"},"validity":{"from":"EP003/SC004/BLK-EP003-SC004-A04","until":"open_ended"},"creator_acceptance":{"status":"accepted","decision_ref":{"src":"cd-view-001","record_id":"CD-VIEW-001"}}}
```
[packages/knowledge/drama/skills/short-drama-assets/assets/location-view.example.jsonl:3]()

Sources:
*   [packages/knowledge/drama/skills/short-drama-assets/assets/location-view.example.jsonl:1-3]()

### Prop and Prop State Assets

Prop and Prop State assets define objects and their conditions.
*   **Prop**: Describes the persistent identity of a prop, including `identity_anchors` (scale, form, materials, function, permanent marks) and `text_policy` for any readable text on the prop. [packages/knowledge/drama/skills/short-drama-assets/assets/prop-state.example.jsonl:2]()
*   **Prop State**: Represents a specific condition or state of a prop, referencing a base prop and detailing `condition` (open/closed, damage), `custody` (owner, holder, hand, location), `contents`, and `text_visibility`. [packages/knowledge/drama/skills/short-drama-assets/assets/prop-state.example.jsonl:3]()

Example `prop` record:
```json
{"example_only":true,"destination":"设定集/props.jsonl","schema_version":"1.0.0-draft","record_type":"prop","prop_id":"PROP-TIN-CASE","display_name":"黑铁皮匣","identity_anchors":{"scale":"手掌至小臂长度的扁长匣","form":"铰链盖，长方体，右前角凹陷","materials":["黑色旧铁皮"],"function":"保存渡站号牌","permanent_marks":["右前角永久凹陷"]},"text_policy":{"mode":"exact_readable","text":"潮位 7","placement":"匣盖内侧","source_ref":{"src":"screenplay-index","record_id":"BLK-EP003-SC004-A03"}},"source_refs":[{"src":"screenplay-index","record_id":"BLK-EP003-SC004-A02"}],"creator_acceptance":{"status":"accepted","decision_ref":{"src":"cd-prop-001","record_id":"CD-PROP-001"}}}
```
[packages/knowledge/drama/skills/short-drama-assets/assets/prop-state.example.jsonl:2]()

Example `prop_state` record:
```json
{"example_only":true,"destination":"设定集/prop-states.jsonl","schema_version":"1.0.0-draft","record_type":"prop_state","state_id":"PSTATE-TIN-CLOSED-BADGE-IN","prop_ref":{"src":"props","record_id":"PROP-TIN-CASE"},"condition":{"open":"closed","damage":"right_front_dent_only","powered":"not_applicable"},"custody":{"owner":"CHAR-GUHE","holder":"CHAR-GUHE","hand":null,"location":"under_ferry_office_counter"},"contents":["PROP-CERAMIC-BADGE-017"],"text_visibility":"hidden_while_closed","validity":{"from":"EP003/SC004/start","until":"EP003/SC004/BLK-EP003-SC004-A03"},"cause_ref":{"src":"screenplay-index","record_id":"BLK-EP003-SC004-A02"},"creator_acceptance":{"status":"accepted","decision_ref":{"src":"cd-pstate-001","record_id":"CD-PSTATE-001"}}}
```
[packages/knowledge/drama/skills/short-drama-assets/assets/prop-state.example.jsonl:3]()

Sources:
*   [packages/knowledge/drama/skills/short-drama-assets/assets/prop-state.example.jsonl:1-3]()

### Occurrence Extraction

`occurrences.jsonl` records every instance of a visual asset (character, location, prop) mentioned or implied in the script. Each `occurrence` includes:
*   `occurrence_id`: Unique identifier for the occurrence.
*   `asset_kind`: Type of asset (character, location, prop).
*   `surface_form`: The text from the script that refers to the asset.
*   `presence`: Whether the asset is `on_screen`.
*   `source_ref`: Reference to the script block where it appears.
*   `extracted_projection`: Visible facts and explicit state derived from the script.
*   `story_function`: The role of the asset in the narrative.
*   `production_disposition`: Indicates what production action is required (e.g., `visual_asset_required`, `identity_resolution_required`).
*   `proposed_binding`: A suggested link to an existing asset or variant.
*   `reconciliation`: Status of the occurrence (e.g., `proposed`, `unresolved`).

Example `occurrence` record:
```json
{"example_only":true,"schema_version":"1.0.0-draft","occurrence_id":"OCC-EP003-SC004-001","episode_id":"EP003","scene_id":"SC004","asset_kind":"character","surface_form":"顾禾","presence":"on_screen","source_ref":{"src":"screenplay-index","record_id":"BLK-EP003-SC004-A01"},"source_blocks":["BLK-EP003-SC004-A01"],"extracted_projection":{"role":"derived_projection","visible_facts":["外穿橙色旧雨衣","兜帽放下"],"explicit_state":{"look_hint":"rain_shell","wetness":"dry_at_entry"}},"story_function":["enters_location","carries_case"],"production_disposition":"visual_asset_required","proposed_binding":{"character_id":"CHAR-GUHE","look_id":"LOOK-GUHE-RAIN"},"reconciliation":{"role":"derived_annotation","decision_locator":{"owner":"short-drama-assets","artifact":"剧集/EP003/assets/decisions.jsonl","selector":{"occurrence_id":"OCC-EP003-SC004-001"},"status":"future_until_decision_exists"},"status":"proposed"},"continuity_delta_ref":null,"destination":"剧集/EP003/assets/occurrences.jsonl"}
```
[packages/knowledge/drama/skills/short-drama-assets/assets/occurrences.example.jsonl:2]()

Sources:
*   [packages/knowledge/drama/skills/short-drama-assets/assets/occurrences.example.jsonl:1-5]()
*   [packages/knowledge/drama/skills/short-drama-assets/references/occurrence-extraction.md]()

### Decisions

`decisions.jsonl` records the choices made regarding each `occurrence`, determining whether an asset is new, a variant, reused, or unresolved. Each `decision` includes:
*   `decision_id`: Unique identifier for the decision.
*   `occurrence_refs`: References to the occurrences this decision addresses.
*   `decision_kind`: Type of decision (`new_variant`, `reuse`, `new_asset`, `unresolved`).
*   `asset_kind`: Type of asset.
*   `proposed_binding`: The resulting binding to an asset or variant.
*   `persistent_evidence`: Reasons for the decision.
*   `differences`: Specific changes if it's a variant.
*   `cause_ref`: Reference to the script block causing the decision.
*   `validity`: The period for which the decision is valid.
*   `rationale`: Explanation for the decision.
*   `creator_acceptance`: Status of creator acceptance.
*   `downstream_impact`: What downstream processes are affected.

Example `decision` record for a new variant:
```json
{"example_only":true,"schema_version":"1.0.0-draft","decision_id":"DEC-OCC-001","occurrence_refs":[{"src":"occurrences","record_id":"OCC-EP003-SC004-001","authority":"candidate"}],"decision_kind":"new_variant","asset_kind":"character","proposed_binding":{"identity_id":"CHAR-GUHE","variant_id":"LOOK-GUHE-RAIN"},"base_ref":{"src":"characters","record_id":"CHAR-GUHE"},"persistent_evidence":["剧本沿用顾禾的身份和关系","已有永久识别锚点未改变"],"differences":["在工作装外加橙色旧雨衣","兜帽放下"],"cause_ref":{"src":"screenplay-index","record_id":"BLK-EP003-SC004-A01"},"validity":{"from":"EP003/SC004/BLK-EP003-SC004-A01","until":"EP003/SC006/BLK-EP003-SC006-A03"},"rationale":"人物持续身份不变；跨场服装需要精确绑定","creator_acceptance":{"status":"proposed","decision_ref":null},"downstream_impact":["character_image_prompt","affected_storyboard_bindings"],"destination":"剧集/EP003/assets/decisions.jsonl"}
```
[packages/knowledge/drama/skills/short-drama-assets/assets/decisions.example.jsonl:2]()

Example `decision` record for an unresolved occurrence:
```json
{"example_only":true,"schema_version":"1.0.0-draft","decision_id":"DEC-OCC-004","occurrence_refs":[{"src":"occurrences","record_id":"OCC-EP003-SC004-004","authority":"candidate"}],"decision_kind":"unresolved","asset_kind":"character","proposed_binding":null,"candidate_bindings":[{"identity_id":"CHAR-GUHE","support":"此前顾禾靠近北门","conflict":"最近动作主语已切换"},{"identity_id":"CHAR-WEISHU","support":"最近一句台词属于魏叔","conflict":"未写他走向北门"}],"persistent_evidence":[],"differences":[],"cause_ref":null,"validity":null,"rationale":"代词没有唯一先行项；不得以距离或最近姓名猜测","creator_question":"从北门离开的‘她’具体是谁？若为新人物，请补可识别称谓。","creator_acceptance":{"status":"pending_choice","decision_ref":null},"downstream_impact":["blocks_character_binding","blocks_dependent_storyboard"],"destination":"剧集/EP003/assets/decisions.jsonl"}
```
[packages/knowledge/drama/skills/short-drama-assets/assets/decisions.example.jsonl:5]()

Sources:
*   [packages/knowledge/drama/skills/short-drama-assets/assets/decisions.example.jsonl:1-5]()

### Continuity Deltas

`continuity.jsonl` records changes in asset states over time, crucial for maintaining visual consistency across scenes. Each `delta` includes:
*   `delta_id`: Unique identifier for the delta.
*   `episode_id`, `scene_id`: Context of the change.
*   `subject_ref`: Reference to the asset whose state is changing.
*   `state_field`: The specific field of the asset's state that changes.
*   `before`, `after`: The state before and after the change.
*   `cause_ref`: Reference to the script block causing the change.
*   `effective_range`: The period for which the delta is active.
*   `reconciliation`: How the delta should be reconciled with subsequent states.
*   `affected_binding_refs`, `affected_binding_locators`: Downstream assets or storyboards affected by this delta.

Example `delta` record for a prop's condition change:
```json
{"example_only":true,"schema_version":"1.0.0-draft","delta_id":"DELTA-TIN-OPEN","episode_id":"EP003","scene_id":"SC004","subject_ref":{"src":"props","record_id":"PROP-TIN-CASE"},"state_field":"condition.open","before":{"value":"closed","state_ref":{"src":"prop-states","record_id":"PSTATE-TIN-CLOSED-BADGE-IN"}},"after":{"value":"open","proposed_state_id":"PSTATE-TIN-OPEN-EMPTY"},"cause_ref":{"src":"screenplay-index","record_id":"BLK-EP003-SC004-A03"},"effective_range":{"from":"EP003/SC004/BLK-EP003-SC004-A03","until":"open_ended"},"reconciliation":{"next_linked_start":"EP003/SC005/start","status":"must_match_or_revise"},"creator_acceptance":{"status":"proposed","decision_ref":null},"affected_binding_refs":[{"src":"props","record_id":"PROP-TIN-CASE"}],"affected_binding_locators":[{"owner":"short-drama-storyboard","artifact":"剧集/EP003/storyboard/shots.jsonl","selector":{"asset_or_variant_ids":["PROP-TIN-CASE","PROP-CERAMIC-BADGE-017"]},"status":"future_until_shots_exist"}],"destination":"剧集/EP003/assets/continuity.jsonl"}
```
[packages/knowledge/drama/skills/short-drama-assets/assets/continuity.example.jsonl:2]()

Sources:
*   [packages/knowledge/drama/skills/short-drama-assets/assets/continuity.example.jsonl:1-4]()
*   [packages/knowledge/drama/skills/short-drama-assets/references/continuity-delta.md]()

## Reference Documents

The `short-drama-assets` skill relies on a set of reference Markdown documents to guide its logic and ensure consistency in asset extraction. These documents define key concepts and rules for handling visual facts.

### Identity vs. Variant

The `identity-vs-variant.md` document (not fully provided, but referenced in `SKILL.md`) is crucial for distinguishing between a fundamental identity and its temporary variations. The `SKILL.md` itself outlines this distinction:
*   **身份 (Identity)**: "换一个就不再是同一个人、地或物" (If changed, it's no longer the same person, place, or object).
*   **变体 (Variant)**: "身份不变，但服装、伤势、时段、天气、开合或持有状态改变" (Identity remains, but clothing, injuries, time of day, weather, open/closed state, or possession changes).
*   **镜头瞬态 (Shot Transient)**: "姿势、视线、左右手、站位和相机角度，由分镜拥有" (Posture, gaze, left/right hand, stance, and camera angle, owned by the storyboard).
*   **故事语义 (Story Semantics)**: "知识、目标、关系和情绪由写作/开发拥有，只引用可见后果" (Knowledge, goals, relationships, and emotions owned by writing/development, only visible consequences are referenced).

This distinction is fundamental to preventing "asset explosion" where every minor change leads to a new asset. For example, a character's identity remains the same even if they change clothes; the new clothes constitute a "look" variant.

Sources:
*   [packages/knowledge/drama/skills/short-drama-assets/SKILL.md:20-25]()
*   [packages/knowledge/drama/skills/short-drama-assets/references/identity-vs-variant.md]()

### Continuity Lock and Delta

The skill uses `continuity-lock.md` and `continuity-delta.md` (not fully provided, but referenced) to manage visual consistency.
*   **Continuity Lock**: "给跨镜出现且观众看得出不一致的可见事实写一条连续性锁，其余保持识别锚点即可。" [packages/knowledge/drama/skills/short-drama-assets/SKILL.md:35-36]() This ensures that critical visual facts that should remain consistent across shots are explicitly locked.
*   **Continuity Delta**: Records specific changes in an asset's state over time, such as a prop being opened or a character's injury status changing. These deltas are crucial for tracking how visual facts evolve throughout the narrative. The `continuity.example.jsonl` demonstrates how deltas are recorded, including `before` and `after` states, `cause_ref`, and `effective_range`. [packages/knowledge/drama/skills/short-drama-assets/assets/continuity.example.jsonl:2-4]()

Sources:
*   [packages/knowledge/drama/skills/short-drama-assets/SKILL.md:35-36]()
*   [packages/knowledge/drama/skills/short-drama-assets/references/continuity-delta.md]()
*   [packages/knowledge/drama/skills/short-drama-assets/references/continuity-lock.md]()
*   [packages/knowledge/drama/skills/short-drama-assets/assets/continuity.example.jsonl:2-4]()

### Stage Contract

The `stage-contract.md` document (not fully provided, but referenced) likely defines the boundaries and rules for different stages of the production pipeline. This helps in understanding what information is expected at each stage and how assets flow between them. The `SKILL.md` mentions "阶段边界与规则分级：阶段契约" [packages/knowledge/drama/skills/short-drama-assets/SKILL.md:57](), indicating its role in defining the scope and responsibilities of the asset extraction phase.

Sources:
*   [packages/knowledge/drama/skills/short-drama-assets/SKILL.md:57]()
*   [packages/knowledge/drama/skills/short-drama-assets/references/stage-contract.md]()

### Occurrence Extraction

The `occurrence-extraction.md` document (not fully provided, but referenced) provides guidelines on how to identify and extract asset occurrences from the script. The `SKILL.md` refers to it as "从剧本找真正的资产出现证据：出现提取" [packages/knowledge/drama/skills/short-drama-assets/SKILL.md:58](). This document would detail the heuristics and rules for parsing script text to find mentions of characters, locations, and props, and to infer their visual properties and states. The `occurrences.example.jsonl` file provides concrete examples of how these occurrences are structured, including `surface_form`, `extracted_projection`, and `production_disposition`. [packages/knowledge/drama/skills/short-drama-assets/assets/occurrences.example.jsonl:2-5]()

Sources:
*   [packages/knowledge/drama/skills/short-drama-assets/SKILL.md:58]()
*   [packages/knowledge/drama/skills/short-drama-assets/references/occurrence-extraction.md]()
*   [packages/knowledge/drama/skills/short-drama-assets/assets/occurrences.example.jsonl:2-5]()

### Other Reference Documents

The `SKILL.md` also references other important documents:
*   **Character and Look**: `character-and-look.md` provides detailed guidance on defining characters and their looks, including how to handle `画面代称` (screen names) for cross-language consistency. [packages/knowledge/drama/skills/short-drama-assets/references/character-and-look.md:22-38]()
*   **Location and View**: `location-and-view.md` (not fully provided) focuses on defining locations and their various views.
*   **Prop and State**: `prop-and-state.md` (not fully provided) details how to define props and their states.
*   **Asset Review Checklist**: `asset-review-checklist.md` provides a comprehensive checklist for reviewing extracted assets, covering mechanical checks, semantic reviews, craft defaults, and creator confirmation. [packages/knowledge/drama/skills/short-drama-assets/references/asset-review-checklist.md:1-82]()

Sources:
*   [packages/knowledge/drama/skills/short-drama-assets/SKILL.md:59-67]()
*   [packages/knowledge/drama/skills/short-drama-assets/references/character-and-look.md:22-38]()
*   [packages/knowledge/drama/skills/short-drama-assets/references/asset-review-checklist.md:1-82]()

## Data Flow and Relationships

The following diagram illustrates the conceptual data flow and relationships between the natural language script, the `short-drama-assets` skill, and the structured JSONL assets.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Script["剧本.md (Script)"]
    end

    subgraph "Code Entity Space"
        SKILL_MD["SKILL.md (short-drama-assets)"]
        AGENT_CONFIG["agents/openai.yaml"]
        REF_IDENTITY["references/identity-vs-variant.md"]
        REF_OCCURRENCE["references/occurrence-extraction.md"]
        REF_CONTINUITY_LOCK["references/continuity-lock.md"]
        REF_CONTINUITY_DELTA["references/continuity-delta.md"]
        REF_STAGE_CONTRACT["references/stage-contract.md"]
        REF_CHAR_LOOK["references/character-and-look.md"]
        REF_LOC_VIEW["references/location-and-view.md"]
        REF_PROP_STATE["references/prop-and-state.md"]
        REF_ASSET_REVIEW["references/asset-review-checklist.md"]

        JSONL_OCCURRENCES["assets/occurrences.jsonl"]
        JSONL_DECISIONS["assets/decisions.jsonl"]
        JSONL_CHARACTERS["设定集/characters.jsonl"]
        JSONL_LOOKS["设定集/looks.jsonl"]
        JSONL_LOCATIONS["设定集/locations.jsonl"]
        JSONL_LOCATION_VIEWS["设定集/location-views.jsonl"]
        JSONL_PROPS["设定集/props.jsonl"]
        JSONL_PROP_STATES["设定集/prop-states.jsonl"]
        JSONL_CONTINUITY["剧集/<EP>/assets/continuity.jsonl"]
    end

    NL_Script -- "Input Script Text" --> SKILL_MD
    SKILL_MD -- "Defines Skill Logic" --> AGENT_CONFIG
    AGENT_CONFIG -- "Invokes Skill" --> SKILL_MD

    SKILL_MD -- "Guides Extraction" --> REF_IDENTITY
    SKILL_MD -- "Guides Extraction" --> REF_OCCURRENCE
    SKILL_MD -- "Guides Extraction" --> REF_CONTINUITY_LOCK
    SKILL_MD -- "Guides Extraction" --> REF_CONTINUITY_DELTA
    SKILL_MD -- "Guides Extraction" --> REF_STAGE_CONTRACT
    SKILL_MD -- "Guides Extraction" --> REF_CHAR_LOOK
    SKILL_MD -- "Guides Extraction" --> REF_LOC_VIEW
    SKILL_MD -- "Guides Extraction" --> REF_PROP_STATE
    SKILL_MD -- "Guides Extraction" --> REF_ASSET_REVIEW

    SKILL_MD -- "Extracts Occurrences" --> JSONL_OCCURRENCES
    JSONL_OCCURRENCES -- "Proposes Bindings" --> JSONL_DECISIONS
    JSONL_DECISIONS -- "Creates/Updates" --> JSONL_CHARACTERS
    JSONL_DECISIONS -- "Creates/Updates" --> JSONL_LOOKS
    JSONL_DECISIONS -- "Creates/Updates" --> JSONL_LOCATIONS
    JSONL_DECISIONS -- "Creates/Updates" --> JSONL_LOCATION_VIEWS
    JSONL_DECISIONS -- "Creates/Updates" --> JSONL_PROPS
    JSONL_DECISIONS -- "Creates/Updates" --> JSONL_PROP_STATES
    JSONL_DECISIONS -- "Generates Deltas" --> JSONL_CONTINUITY

    JSONL_CHARACTERS -- "Referenced by" --> JSONL_LOOKS
    JSONL_LOCATIONS -- "Referenced by" --> JSONL_LOCATION_VIEWS
    JSONL_PROPS -- "Referenced by" --> JSONL_PROP_STATES
    JSONL_OCCURRENCES -- "References" --> NL_Script
    JSONL_DECISIONS -- "References" --> JSONL_OCCURRENCES
    JSONL_CONTINUITY -- "References" --> JSONL_PROPS
    JSONL_CONTINUITY -- "References" --> JSONL_LOCATIONS
```
Diagram: `short-drama-assets` Skill Data Flow

This diagram illustrates how the `short-drama-assets` skill, defined by `SKILL.md` and configured via `agents/openai.yaml`, processes a natural language script (`剧本.md`). It leverages various reference documents (e.g., `identity-vs-variant.md`, `occurrence-extraction.md`) to guide the extraction process. The output is a set of structured JSONL files, including `occurrences.jsonl`, `decisions.jsonl`, and the final asset definitions (`characters.jsonl`, `looks.jsonl`, `locations.jsonl`, `location-views.jsonl`, `props.jsonl`, `prop-states.jsonl`, `continuity.jsonl`). These JSONL files are interconnected, with decisions referencing occurrences, and looks/views/states referencing their base identities.

Sources:
*   [packages/knowledge/drama/skills/short-drama-assets/SKILL.md:1-76]()
*   [packages/knowledge/drama/skills/short-drama-assets/agents/openai.yaml:1-4]()
*   [packages/knowledge/drama/skills/short-drama-assets/assets/character-look.example.jsonl:1-3]()
*   [packages/knowledge/drama/skills/short-drama-assets/assets/continuity.example.jsonl:1-4]()
*   [packages/knowledge/drama/skills/short-drama-assets/assets/decisions.example.jsonl:1-5]()
*   [packages/knowledge/drama/skills/short-drama-assets/assets/location-view.example.jsonl:1-3]()
*   [packages/knowledge/drama/skills/short-drama-assets/assets/occurrences.example.jsonl:1-5]()
*   [packages/knowledge/drama/skills/short-drama-assets/assets/prop-state.example.jsonl:1-3]()
*   [packages/knowledge/drama/skills/short-drama-assets/references/asset-review-checklist.md:1-82]()
*   [packages/knowledge/drama/skills/short-drama-assets/references/character-and-look.md:1-180]()
*   [packages/knowledge/drama/skills/short-drama-assets/references/continuity-delta.md]()
*   [packages/knowledge/drama/skills/short-drama-assets/references/continuity-lock.md]()
*   [packages/knowledge/drama/skills/short-drama-assets/references/identity-vs-variant.md]()
*   [packages/knowledge/drama/skills/short-drama-assets/references/location-and-view.md]()
*   [packages/knowledge/drama/skills/short-drama-assets/references/occurrence-extraction.md]()
*   [packages/knowledge/drama/skills/short-drama-assets/references/prop-and-state.md]()
*   [packages/knowledge/drama/skills/short-drama-assets/references/stage-contract.md]()

## Skill Workflow

The `short-drama-assets` skill follows a structured workflow to process script input and generate visual assets.

```mermaid
graph TD
    A[User provides script and invokes $short-drama-assets] --> B{Read Current Script & Visual Direction};
    B --> C{Identify Entities, Descriptions, State Changes, Ambiguous References};
    C --> D{Propose Action for Each Entity: New, Reuse, Variant, Unresolved};
    D -- "Guided by" --> REF_IDENTITY_VS_VARIANT["references/identity-vs-variant.md"];
    D -- "Guided by" --> REF_OCCURRENCE_EXTRACTION["references/occurrence-extraction.md"];
    D -- "Guided by" --> REF_CHAR_LOOK["references/character-and-look.md"];
    D -- "Guided by" --> REF_LOC_VIEW["references/location-and-view.md"];
    D -- "Guided by" --> REF_PROP_STATE["references/prop-and-state.md"];

    D --> E{Write Minimal Identifiable Settings: Anchors, States, Causes};
    E --> F{Check Continuity: Looks/Injuries, Props/Ownership, Location/Time/Weather, Outgoing};
    F -- "Guided by" --> REF_CONTINUITY_LOCK["references/continuity-lock.md"];
    F -- "Guided by" --> REF_CONTINUITY_DELTA["references/continuity-delta.md"];

    F --> G{Add "画面代称" (Screen Name) for non-Chinese prompts};
    G --> H{Generate JSONL Assets: occurrences, decisions, characters, looks, locations, views, props, states, continuity};
    H --> I{Report Key Identity Decisions & Unresolved References};
    I --> J[Skill Completion];

    subgraph "Reference Documents"
        REF_IDENTITY_VS_VARIANT
        REF_OCCURRENCE_EXTRACTION
        REF_CHAR_LOOK
        REF_LOC_VIEW
        REF_PROP_STATE
        REF_CONTINUITY_LOCK
        REF_CONTINUITY_DELTA
    end
```
Diagram: `short-drama-assets` Skill Workflow

The workflow begins with the user invoking the skill with a script. The skill then reads the script and existing visual directions. It proceeds to identify entities, their descriptions, state changes, and any ambiguous references. For each identified entity, it proposes an action (new asset, reuse, variant, or unresolved), guided by reference documents like `identity-vs-variant.md` and `occurrence-extraction.md`. Minimal identifiable settings are then written, followed by continuity checks, guided by `continuity-lock.md` and `continuity-delta.md`. If necessary, screen names are added for non-Chinese prompts. Finally, the skill generates the various JSONL asset files and reports key decisions and unresolved items to the user.

Sources:
*   [packages/knowledge/drama/skills/short-drama-assets/SKILL.md:29-37]()
*   [packages/knowledge/drama/skills/short-drama-assets/SKILL.md:54-67]()

---

# Page: Build, Verification and Release

# Build, Verification and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/VALIDATION.md
- eslint.config.js
- package.json
- packages/dsh-plugin/tsconfig.build.json
- packages/dsh-plugin/tsconfig.json

</details>



This page provides a high-level overview of the build, verification, and release pipeline for the `@oh-story/dsh` plugin. It covers the TypeScript build process, linting, a tiered testing strategy, continuous integration (CI) workflows, and the final packaging and publishing steps. Each section below offers a brief introduction and links to dedicated child pages for in-depth technical details.

## Build and Linting

The codebase uses TypeScript for type safety and ESLint for code quality. The build process primarily focuses on compiling TypeScript files and ensuring code adheres to defined standards.

The `pnpm build` command orchestrates the build for all packages in the monorepo, while `pnpm build:dsh-plugin` specifically targets the `@oh-story/dsh` plugin [package.json:14-14](). TypeScript compilation for the plugin generates declaration files in `lib/types` [packages/dsh-plugin/tsconfig.build.json:4-9](). Linting is performed using `eslint . --max-warnings=0` [package.json:17-17], configured to ignore generated output, node modules, and vendored knowledge assets [eslint.config.js:8-18]().

Sources:
* [package.json:14-17]()
* [packages/dsh-plugin/tsconfig.build.json:4-9]()
* [eslint.config.js:8-18]()

## Verification Tiers and Test Suites

The project employs a comprehensive, tiered testing strategy to ensure correctness, reliability, and portability across different environments. This approach ranges from deterministic quality gates to real-world provider observations.

The primary entry point for developers is `pnpm test:contract` [package.json:20-20], which focuses on Cordis Context contracts [docs/VALIDATION.md:10-10](). The full quality gate, `pnpm verify` [package.json:36-36], includes ESLint, TypeScript checks, asset hash verification, DSH boundary audits, unit/component tests, and Host/Browser builds [docs/VALIDATION.md:9-9](). For details on each tier and the specific test suites, see [Verification Tiers and Test Suites](#5.1).

Sources:
* [package.json:20-20]()
* [package.json:36-36]()
* [docs/VALIDATION.md:9-10]()

## CI Workflows

Continuous Integration (CI) workflows are implemented using GitHub Actions to automate the verification process. These workflows ensure code quality, test portability, and validate integration with the DeepSeek Harness (DSH) environment.

The CI pipeline includes a deterministic quality gate for every pull request, a portability matrix to test behavior on macOS and Windows, and integration tests with a packaged DSH Web instance [docs/VALIDATION.md:9-12](). A separate, credential-gated workflow performs compatibility observations with real DeepSeek providers, which is intentionally excluded from pull request CI due to its non-deterministic nature [docs/VALIDATION.md:13-16](). For a detailed breakdown of each workflow and its outcomes, see [CI Workflows](#5.2).

Sources:
* [docs/VALIDATION.md:9-16]()

## Packaging and Release Pipeline

The packaging and release pipeline automates the process of creating a distributable package, ensuring version consistency, generating checksums, and publishing to npm and GitHub Releases.

The `pnpm pack:release` command [package.json:39-39] is responsible for creating the npm tarball for the `@oh-story/dsh` plugin, placing it in the `release` directory. This process is preceded by `pnpm verify:release` [package.json:38-38], which includes all deterministic checks and packaged DSH integration tests [docs/VALIDATION.md:14-14](). The release process also involves generating SHA256SUMs, creating GitHub Release assets, and publishing to npm with provenance. For a comprehensive guide to the packaging steps, versioning, and licensing, see [Packaging and Release Pipeline](#5.3).

Sources:
* [package.json:38-39]()
* [docs/VALIDATION.md:14-14]()

### Release Pipeline Overview

```mermaid
graph TD
    A[Developer Push/PR] --> B{GitHub Actions CI};

    subgraph Quality Gate
        B --> C[pnpm lint];
        B --> D[pnpm typecheck];
        B --> E[pnpm assets:check];
        B --> F[pnpm dsh:boundary];
        B --> G[pnpm test:unit];
        B --> H[pnpm build];
        C & D & E & F & G & H --> I[pnpm verify];
    end

    subgraph Portability Matrix
        I --> J[pnpm verify:portable];
    end

    subgraph Packaged DSH Integration
        J --> K[pnpm test:dsh];
    end

    subgraph Release Candidate
        K --> L[pnpm verify:release];
    end

    subgraph Real Provider Observation
        L -- Manual Trigger / Credential-gated --> M[pnpm test:dsh:real];
        M -- Outcome States --> N[Observation Report];
    end

    L --> O[pnpm pack:release];
    O --> P[Tag/Version Consistency Check];
    P --> Q[Generate SHA256SUMS];
    Q --> R[GitHub Release Assets];
    R --> S[npm publish with provenance];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#ace,stroke:#333,stroke-width:2px;
    style I fill:#ace,stroke:#333,stroke-width:2px;
    style J fill:#ace,stroke:#333,stroke-width:2px;
    style K fill:#ace,stroke:#333,stroke-width:2px;
    style L fill:#ace,stroke:#333,stroke-width:2px;
    style M fill:#ace,stroke:#333,stroke-width:2px;
    style O fill:#ace,stroke:#333,stroke-width:2px;
    style S fill:#ace,stroke:#333,stroke-width:2px;
```
Title: "Build, Verification, and Release Pipeline"
Sources:
* [package.json:17-39]()
* [docs/VALIDATION.md:9-16]()

### Verification Tiers

```mermaid
graph TD
    A[pnpm verify] --> B["ESLint"];
    A --> C["TypeScript"];
    A --> D["Pinned Asset Hashes/Catalogs"];
    A --> E["DSH Boundary Audit"];
    A --> F["Unit/Component Tests"];
    A --> G["Host/Browser Build"];

    H[pnpm test:contract] --> I["Cordis Context Contracts"];

    J[pnpm verify:portable] --> K["Type, Asset, Unit, Build Behavior (macOS/Windows)"];

    L[pnpm test:dsh] --> M["Build Correctness"];
    L --> N["npm Tarball"];
    L --> O["Profile Installation"];
    L --> P["Official DSH Web Startup"];
    L --> Q["Session APIs"];
    L --> R["Skill Catalog"];
    L --> S["Workspace Routes"];
    L --> T["Role Execution"];
    L --> U["Chrome UI"];

    V[pnpm test:dsh:real] --> W["Paid Provider Compatibility Observation"];
    V --> X["DeepSeek Model"];
    V --> Y["Durable Agent Completion"];
    V --> Z["Oh Story Role Calls"];
    V --> AA["Fiction Review"];
    V --> BB["Short-Drama Review"];
    V --> CC["Read-Only Project Digest"];
    V --> DD["Credential Redaction"];

    E -- "check-dsh-boundary.ts" --> E_CODE["scripts/check-dsh-boundary.ts"];
    D -- "check-upstream-parity.ts" --> D_CODE["scripts/check-upstream-parity.ts"];
    D -- "check-drama-parity.ts" --> D_CODE_2["scripts/check-drama-parity.ts"];
    D -- "check-novel-to-game-parity.ts" --> D_CODE_3["scripts/check-novel-to-game-parity.ts"];
    D -- "check-video-recap-parity.ts" --> D_CODE_4["scripts/check-video-recap-parity.ts"];
    U -- "native-dsh-smoke.ts" --> U_CODE["scripts/native-dsh-smoke.ts"];
    DD -- "native-dsh-real.ts" --> DD_CODE["scripts/native-dsh-real.ts"];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
    style J fill:#ace,stroke:#333,stroke-width:2px;
    style L fill:#ace,stroke:#333,stroke-width:2px;
    style V fill:#ace,stroke:#333,stroke-width:2px;
```
Title: "Verification Tiers and Associated Commands"
Sources:
* [docs/VALIDATION.md:7-15]()
* [package.json:30-34]()
* [package.json:21-23]()

---

# Page: Verification Tiers and Test Suites

# Verification Tiers and Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CONTRIBUTING.md
- docs/VALIDATION.md
- packages/dsh-plugin/tests/production-tool.test.ts
- packages/dsh-plugin/tests/role-tool-context.contract.test.ts
- packages/dsh-plugin/tests/workspace-media.test.ts

</details>



This page details the verification strategy for the `@oh-story/dsh` plugin, outlining the different testing tiers and test suites used to ensure its correctness, reliability, and compatibility. The testing approach is layered, ranging from fast, deterministic static checks and unit tests to comprehensive integration tests with the DeepSeek Harness (DSH) Web application, including real-world provider compatibility observations.

## Verification Tiers

The verification process is structured into several tiers, each with a specific purpose and level of external dependency. These tiers are executed via `pnpm` scripts, providing a clear and consistent way to run tests.

### `pnpm verify`

This is the foundational tier, encompassing static analysis, type checking, asset integrity validation, boundary audits, unit/component tests, and the Host/Browser build process [CONTRIBUTING.md:19-19](). It serves as the primary quality gate for all pull requests.

**Coverage:**
*   **ESLint and TypeScript:** Ensures code quality and type safety.
*   **Pinned Asset Hashes/Catalogs:** Verifies the integrity of knowledge assets by checking their hashes against manifests [docs/VALIDATION.md:25-26]().
*   **DSH Boundary Audit:** Confirms that all DSH imports are confined within the `@oh-story/dsh` package [docs/VALIDATION.md:27-27]().
*   **Unit/Component Tests:** Covers individual components and functions, such as:
    *   Production intent tool validation and replay logic [packages/dsh-plugin/tests/production-tool.test.ts:8-24](), [packages/dsh-plugin/tests/production-tool.test.ts:26-39](), [packages/dsh-plugin/tests/production-tool.test.ts:41-63]().
    *   Workspace media boundary checks, including path traversal rejection and media type validation [packages/dsh-plugin/tests/workspace-media.test.ts:5-12](), [packages/dsh-plugin/tests/workspace-media.test.ts:14-25]().
    *   Byte range parsing for media streaming [packages/dsh-plugin/tests/workspace-media.test.ts:27-33](), [packages/dsh-plugin/tests/workspace-media.test.ts:35-44]().
    *   Markdown and JSONL rendering [docs/VALIDATION.md:30-31]().
    *   Conversation ownership logic [docs/VALIDATION.md:33-34]().
    *   Short-drama production logic, including document parsing, prompt authority, job states, and sequence logic [docs/VALIDATION.md:36-37]().
    *   Media adapter configuration and presence reporting [docs/VALIDATION.md:40-40]().
*   **Host/Browser Build:** Verifies that the plugin builds correctly for both server-side (Host) and client-side (Browser) environments.

Sources:
* `CONTRIBUTING.md:19-19`
* `docs/VALIDATION.md:25-27`
* `docs/VALIDATION.md:30-31`
* `docs/VALIDATION.md:33-34`
* `docs/VALIDATION.md:36-37`
* `docs/VALIDATION.md:40-40`
* `packages/dsh-plugin/tests/production-tool.test.ts:8-24`
* `packages/dsh-plugin/tests/production-tool.test.ts:26-39`
* `packages/dsh-plugin/tests/production-tool.test.ts:41-63`
* `packages/dsh-plugin/tests/workspace-media.test.ts:5-12`
* `packages/dsh-plugin/tests/workspace-media.test.ts:14-25`
* `packages/dsh-plugin/tests/workspace-media.test.ts:27-33`
* `packages/dsh-plugin/tests/workspace-media.test.ts:35-44`

### `pnpm test:contract`

This tier focuses on verifying the cross-scope service contracts using a real Cordis Context/Fiber [CONTRIBUTING.md:20-20](). It ensures that the plugin correctly interacts with the Cordis framework, particularly for services like `tools` and `subagents`. While it uses a real Cordis environment, leaf runtimes (e.g., actual agent execution) are faked to maintain determinism [docs/VALIDATION.md:10-10]().

**Coverage:**
*   **Cordis Context/Fiber Topology:** Validates the `provide`/`inject` mechanisms for service access.
*   **`oh_story_role` Tool:** Tests the registration and execution of the `oh_story_role` tool, ensuring it correctly interacts with the `subagents` runtime [packages/dsh-plugin/tests/role-tool-context.contract.test.ts:98-145]().
    *   Verifies that the plugin runtime is used when the Agent Fiber does not explicitly inject `subagents` [packages/dsh-plugin/tests/role-tool-context.contract.test.ts:99-119]().
    *   Confirms that the runtime is resolved via `Context.get()` when a standalone tool has no captured runtime [packages/dsh-plugin/tests/role-tool-context.contract.test.ts:121-133]().
    *   Ensures proper error handling when no subagent runtime exists [packages/dsh-plugin/tests/role-tool-context.contract.test.ts:135-145]().

Sources:
* `CONTRIBUTING.md:20-20`
* `docs/VALIDATION.md:10-10`
* `packages/dsh-plugin/tests/role-tool-context.contract.test.ts:98-145`
* `packages/dsh-plugin/tests/role-tool-context.contract.test.ts:99-119`
* `packages/dsh-plugin/tests/role-tool-context.contract.test.ts:121-133`
* `packages/dsh-plugin/tests/role-tool-context.contract.test.ts:135-145`

### `pnpm test:dsh`

This is a critical integration test that involves packaging the plugin and installing it into an isolated, official DSH Web environment [CONTRIBUTING.md:21-21](). It's a deterministic correctness gate that verifies the plugin's behavior within the full DSH application, including UI interactions via Chrome.

**Coverage:**
*   **Build and npm tarball:** Ensures the plugin can be successfully built and packaged into a distributable tarball.
*   **Profile Installation:** Verifies the plugin can be installed into a DSH profile.
*   **Official DSH Web Startup:** Confirms DSH Web starts correctly with the plugin installed.
*   **Session APIs:** Tests interactions with DSH Session APIs.
*   **Skill Catalog:** Verifies that the plugin's skills are correctly exposed in the DSH skill catalog [docs/VALIDATION.md:24-24]().
*   **Workspace Routes:** Checks the functionality of workspace routes, including session-scoped reads, media byte ranges, and atomic writes [docs/VALIDATION.md:28-28]().
*   **Role Execution:** Validates the execution of child-Agent Role invocations [docs/VALIDATION.md:42-42]().
*   **Chrome UI:** Performs smoke tests on the DSH UI, including:
    *   Three-column layout geometry and minimum usable widths [docs/VALIDATION.md:32-32]().
    *   Workbench switching (e.g., between novel and short-drama) and document type handling [docs/VALIDATION.md:35-35]().
    *   Game Studio functionality, including iframe input, explicit version loading, and state preservation [docs/VALIDATION.md:38-38]().
    *   Video Studio functionality, including project-root validation and artifact handling [docs/VALIDATION.md:39-39]().
    *   Compact Game Studio layout and interaction [docs/VALIDATION.md:38-38]().
    *   Short-drama production UI, including episode switching, task isolation, media search, concurrent job submission, and composition backfill [docs/VALIDATION.md:36-37]().
    *   Agent production operability, ensuring the `oh_story_production` tool is called and the UI focuses on the target [docs/VALIDATION.md:41-41]().

Sources:
* `CONTRIBUTING.md:21-21`
* `docs/VALIDATION.md:24-24`
* `docs/VALIDATION.md:28-28`
* `docs/VALIDATION.md:32-32`
* `docs/VALIDATION.md:35-35`
* `docs/VALIDATION.md:36-37`
* `docs/VALIDATION.md:38-38`
* `docs/VALIDATION.md:39-39`
* `docs/VALIDATION.md:41-41`
* `docs/VALIDATION.md:42-42`

### `pnpm test:dsh:real`

This tier is for observing compatibility with real DeepSeek models and providers [CONTRIBUTING.md:28-30](). It is intentionally excluded from regular Pull Request CI due to its non-deterministic nature (model, provider, and network fluctuations) [docs/VALIDATION.md:16-17](). It requires a `DEEPSEEK_API_KEY` and is primarily used for manual compatibility observation before releases.

**Coverage:**
*   **Paid Provider Compatibility:** Tests interactions with the official DeepSeek model.
*   **Durable Agent Completion:** Verifies the agent's ability to complete tasks reliably.
*   **Oh Story Role Calls:** Checks the functionality of `oh_story_role` with real agent execution.
*   **Fiction/Short-drama Review:** Observes the agent's ability to review creative content.
*   **Read-only Project Digest:** Verifies the reading of project digests.
*   **Credential Redaction:** Ensures API keys are not exposed in logs.

Sources:
* `CONTRIBUTING.md:28-30`
* `docs/VALIDATION.md:16-17`

### `pnpm verify:release`

This is the release candidate gate, combining `pnpm verify` with `pnpm test:dsh` [CONTRIBUTING.md:22-22](). It ensures that all deterministic quality checks and packaged DSH integration tests pass before a tarball is created for release.

Sources:
* `CONTRIBUTING.md:22-22`

### `pnpm verify:portable`

This command is used in CI to verify type, asset, unit, and build behavior on macOS and Windows, ensuring cross-platform compatibility [docs/VALIDATION.md:11-11]().

Sources:
* `docs/VALIDATION.md:11-11`

## Test Suites and Implementation Details

The testing framework primarily uses `vitest` for unit and component tests. Integration tests with DSH Web leverage Playwright for browser automation.

### Unit Tests in `packages/dsh-plugin/tests`

This directory contains a variety of unit and component tests that cover specific functionalities of the plugin.

**Example: `production-tool.test.ts`**
This file tests the `oh_story_production` tool, which handles production intents within the short-drama workbench.
*   `validateProductionIntent()`: Ensures that production intents (e.g., `focus_target`, `set_sequence`) are correctly validated, rejecting invalid or malformed inputs [packages/dsh-plugin/tests/production-tool.test.ts:8-24]().
*   `createOhStoryProductionTool()`: Verifies that the tool can be created and its `execute` method returns a canonical projection result without side effects on media or files [packages/dsh-plugin/tests/production-tool.test.ts:26-39]().
*   `settledProductionIntents()`: Tests the replay logic for durable successful DSH tool calls from the chat snapshot, ensuring only valid and successful intents are processed [packages/dsh-plugin/tests/production-tool.test.ts:41-63]().

**Example: `workspace-media.test.ts`**
This file focuses on the security and boundary checks for workspace media.
*   `assertCreativePath()`: Ensures that only previewable media within creator-owned workspace roots are allowed, rejecting traversal attempts, external roots, and executable files [packages/dsh-plugin/tests/workspace-media.test.ts:5-12](), [packages/dsh-plugin/tests/workspace-media.test.ts:14-25]().
*   `mediaMimeTypeForPath()`: Determines the correct MIME type for a given media path [packages/dsh-plugin/tests/workspace-media.test.ts:8-11](), [packages/dsh-plugin/tests/workspace-media.test.ts:24-24]().
*   `parseByteRange()`: Parses HTTP `Range` headers for media streaming, handling various valid and invalid byte range formats [packages/dsh-plugin/tests/workspace-media.test.ts:27-33](), [packages/dsh-plugin/tests/workspace-media.test.ts:35-44]().

Sources:
* `packages/dsh-plugin/tests/production-tool.test.ts:8-24`
* `packages/dsh-plugin/tests/production-tool.test.ts:26-39`
* `packages/dsh-plugin/tests/production-tool.test.ts:41-63`
* `packages/dsh-plugin/tests/workspace-media.test.ts:5-12`
* `packages/dsh-plugin/tests/workspace-media.test.ts:8-11`
* `packages/dsh-plugin/tests/workspace-media.test.ts:14-25`
* `packages/dsh-plugin/tests/workspace-media.test.ts:24-24`
* `packages/dsh-plugin/tests/workspace-media.test.ts:27-33`
* `packages/dsh-plugin/tests/workspace-media.test.ts:35-44`

### Cordis Contract Tests

These tests, typically found in `*.contract.test.ts` files, verify the interaction patterns with the Cordis framework. They are crucial for ensuring that the plugin's services and tools integrate correctly into the DSH ecosystem.

**Example: `role-tool-context.contract.test.ts`**
This file specifically tests the `oh_story_role` tool's interaction with the Cordis Context.
*   `createRoleContextTopology()`: A helper function to set up a mock Cordis environment with `tools` and `subagents` providers [packages/dsh-plugin/tests/role-tool-context.contract.test.ts:28-73]().
*   `registerOhStoryRoleTool()`: The function responsible for registering the `oh_story_role` tool within the Cordis context [packages/dsh-plugin/tests/role-tool-context.contract.test.ts:107-107]().
*   The tests verify scenarios where `subagents` are explicitly injected, implicitly resolved via `Context.get()`, or entirely missing, ensuring robust error handling and correct runtime resolution [packages/dsh-plugin/tests/role-tool-context.contract.test.ts:99-145]().

Sources:
* `packages/dsh-plugin/tests/role-tool-context.contract.test.ts:28-73`
* `packages/dsh-plugin/tests/role-tool-context.contract.test.ts:99-145`
* `packages/dsh-plugin/tests/role-tool-context.contract.test.ts:107-107`

### Packaged DSH Web Smoke via Playwright

The `pnpm test:dsh` command orchestrates a comprehensive integration test using Playwright. This involves:
1.  Building the plugin into a `.tgz` tarball.
2.  Installing this tarball into a temporary, isolated DSH Web instance.
3.  Launching a Chrome browser controlled by Playwright.
4.  Navigating through the DSH Web UI and interacting with the plugin's features.

This approach allows for end-to-end verification of the plugin's functionality within a realistic DSH environment, covering UI layout, skill catalog presence, workspace safety, and interactive workbench features.

### Boundary and Portability Checks

*   **Boundary Checks:** These are primarily covered by unit tests (e.g., `workspace-media.test.ts`) and the `pnpm verify` step, ensuring that the plugin adheres to its defined ownership boundaries and does not access unauthorized resources or perform unsafe operations [docs/VALIDATION.md:27-27](), [docs/VALIDATION.md:28-28]().
*   **Portability Checks:** The `pnpm verify:portable` command specifically addresses cross-platform compatibility, running essential checks on macOS and Windows to ensure consistent behavior across different operating systems [docs/VALIDATION.md:11-11]().

Sources:
* `docs/VALIDATION.md:11-11`
* `docs/VALIDATION.md:27-27`
* `docs/VALIDATION.md:28-28`

## Verification Flow

The following diagram illustrates the typical verification flow, from local development to release.

```mermaid
graph TD
    subgraph "Developer Workflow"
        A[Code Changes] --> B{pnpm verify};
        B -- "Passes" --> C{pnpm test:contract};
        C -- "Passes" --> D[Local Development Complete];
    end

    subgraph "CI Workflow"
        D --> E[CI / Quality gate (pnpm verify)];
        E -- "Passes" --> F[CI / Portability (pnpm verify:portable)];
        F -- "Passes" --> G[CI / Packaged DSH Web integration (pnpm test:dsh)];
        G -- "Passes" --> H[Release Candidate];
    end

    subgraph "Release Workflow"
        H --> I{pnpm verify:release};
        I -- "Passes" --> J[Manual pnpm test:dsh:real (Optional)];
        J -- "Observed" --> K[Release];
    end

    subgraph "Optional Observation"
        L[Manual pnpm test:dsh:real]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: Verification Workflow**

Sources:
* `CONTRIBUTING.md:19-23`
* `docs/VALIDATION.md:7-14`

## Code Entity to Verification Tier Mapping

This diagram illustrates which code entities are primarily verified by each testing tier.

```mermaid
graph TD
    subgraph "Code Entities"
        A["packages/dsh-plugin/src/production-tool.ts"]
        B["packages/dsh-plugin/src/role-tool.ts"]
        C["packages/dsh-plugin/src/workspace-route.ts"]
        D["packages/dsh-plugin/src/client/**"]
        E["packages/dsh-plugin/src/host/**"]
        F["packages/knowledge/**"]
        G["Cordis Context/Fiber"]
        H["DSH Web Application"]
        I["DeepSeek AI Model (Real Provider)"]
    end

    subgraph "Verification Tiers"
        V1["pnpm verify"]
        V2["pnpm test:contract"]
        V3["pnpm test:dsh"]
        V4["pnpm test:dsh:real"]
    end

    V1 --> A;
    V1 --> C;
    V1 --> D;
    V1 --> E;
    V1 --> F;
    V1 --> G;
    V2 --> B;
    V2 --> G;
    V3 --> A;
    V3 --> B;
    V3 --> C;
    V3 --> D;
    V3 --> E;
    V3 --> F;
    V3 --> H;
    V4 --> B;
    V4 --> I;
    V4 --> H;
```
**Diagram: Code Entity to Verification Tier Mapping**

Sources:
* `CONTRIBUTING.md:19-30`
* `docs/VALIDATION.md:7-14`
* `packages/dsh-plugin/src/production-tool.ts`
* `packages/dsh-plugin/src/role-tool.ts`
* `packages/dsh-plugin/src/workspace-route.ts`
* `packages/dsh-plugin/src/client/`
* `packages/dsh-plugin/src/host/`
* `packages/knowledge/`

---

# Page: CI Workflows

# 5.2. CI Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .github/workflows/ci.yml
- .github/workflows/real-provider.yml

</details>



This page details the Continuous Integration (CI) workflows implemented using GitHub Actions for the `oh-story-dsh` codebase. These workflows ensure code quality, verify portability across different operating systems, integrate with the packaged DeepSeek Harness (DSH) Web application, and provide a credential-gated observation of the plugin's compatibility with the real DeepSeek API.

## Quality Gate

The `quality` job in the main CI workflow (`ci.yml`) acts as a quality gate for all pushes to `main` and pull requests. It runs on `ubuntu-latest` and executes the `pnpm verify` script. This script encompasses various checks including linting, TypeScript compilation, and unit tests, ensuring the codebase adheres to defined quality standards before further integration or deployment.

```mermaid
graph TD
    A[Push to main / Pull Request] --> B{Quality Gate Job};
    B -- "runs-on: ubuntu-latest" --> C[Checkout Code];
    C --> D[Setup pnpm];
    D --> E[Setup Node.js 24];
    E --> F[pnpm install --frozen-lockfile];
    F --> G[pnpm verify];
    G -- "Success" --> H[Quality Gate Passed];
    G -- "Failure" --> I[Quality Gate Failed];
```
Sources: [.github/workflows/ci.yml:1-34]()

## Portability Matrix

The `portability` job in `ci.yml` verifies the plugin's compatibility across different operating systems. It uses a GitHub Actions matrix strategy to run the `pnpm verify:portable` script on `macos-latest` and `windows-latest`. This ensures that platform-specific issues are caught early, maintaining the plugin's cross-platform functionality. The `fail-fast` option is set to `false` to allow all matrix jobs to complete, providing a comprehensive view of portability issues.

```mermaid
graph TD
    A[Push to main / Pull Request] --> B{Portability Job};
    B -- "Strategy: matrix" --> C1[Run on macOS-latest];
    B -- "Strategy: matrix" --> C2[Run on Windows-latest];

    C1 --> D1[Checkout Code];
    D1 --> E1[Setup pnpm];
    E1 --> F1[Setup Node.js 24];
    F1 --> G1[pnpm install --frozen-lockfile];
    G1 --> H1[pnpm verify:portable];

    C2 --> D2[Checkout Code];
    D2 --> E2[Setup pnpm];
    E2 --> F2[Setup Node.js 24];
    F2 --> G2[pnpm install --frozen-lockfile];
    G2 --> H2[pnpm verify:portable];

    H1 -- "Success" --> I1[macOS Portable];
    H2 -- "Success" --> I2[Windows Portable];
    H1 -- "Failure" --> J1[macOS Failed];
    H2 -- "Failure" --> J2[Windows Failed];
```
Sources: [.github/workflows/ci.yml:36-54]()

## Packaged DSH Web Integration

The `native-dsh` job in `ci.yml` performs an integration test with the packaged DSH Web application. This job depends on the `quality` job succeeding. It runs on `ubuntu-latest` and executes `pnpm test:dsh`. This test suite likely involves Playwright to automate interactions with a locally installed DSH Web instance, ensuring the plugin functions correctly within its target environment. It explicitly installs Chrome using `pnpm exec playwright install --with-deps chrome` to support these tests.

```mermaid
graph TD
    A[Quality Gate Passed] --> B{Packaged DSH Web Integration Job};
    B -- "runs-on: ubuntu-latest" --> C[Checkout Code];
    C --> D[Setup pnpm];
    D --> E[Setup Node.js 24];
    E --> F[pnpm install --frozen-lockfile];
    F --> G[Install Chrome for Playwright];
    G --> H[pnpm test:dsh];
    H -- "Success" --> I[DSH Web Integration Passed];
    H -- "Failure" --> J[DSH Web Integration Failed];
```
Sources: [.github/workflows/ci.yml:56-72]()

## Credential-Gated Real Provider Observation Workflow

The `real-provider.yml` workflow is a separate, manually triggered workflow (`workflow_dispatch`) designed to observe the plugin's compatibility with the official DeepSeek API. This workflow is gated by the presence of the `DEEPSEEK_API_KEY` secret.

### Credential Preflight

The `credential-preflight` job checks for the availability of the `DEEPSEEK_API_KEY` secret. It sets an output `available` to `true` or `false` based on whether the key is configured. This output determines if the subsequent `deepseek` job will run.

```mermaid
graph TD
    A[Workflow Dispatch Trigger] --> B{Credential Preflight Job};
    B -- "runs-on: ubuntu-latest" --> C[Check DEEPSEEK_API_KEY Secret];
    C -- "DEEPSEEK_API_KEY exists" --> D[Output: available=true];
    C -- "DEEPSEEK_API_KEY missing" --> E[Output: available=false];
```
Sources: [.github/workflows/real-provider.yml:13-32]()

### Official DeepSeek End-to-End Test

The `deepseek` job runs only if `credential-preflight.outputs.available` is `true`. It sets the `DEEPSEEK_API_KEY` environment variable from the GitHub secret and executes `pnpm test:dsh:real`. This script performs end-to-end tests against the actual DeepSeek API, providing a real-world compatibility observation.

```mermaid
graph TD
    A[Credential Preflight Output: available=true] --> B{Official DeepSeek End-to-End Job};
    B -- "runs-on: ubuntu-latest" --> C[Checkout Code];
    C --> D[Setup pnpm];
    D --> E[Setup Node.js 24];
    E --> F[pnpm install --frozen-lockfile];
    F --> G[Set DEEPSEEK_API_KEY];
    G --> H[pnpm test:dsh:real];
    H -- "Success" --> I[Real Provider Test Passed];
    H -- "Failure" --> J[Real Provider Test Failed];
```
Sources: [.github/workflows/real-provider.yml:34-53]()

### Real-Provider Outcome States

The `summary` job, which always runs (`if: ${{ always() }}`), reports the outcome of the `real-provider` workflow. It consolidates the results from `credential-preflight` and `deepseek` jobs into a clear outcome state, which is then written to `GITHUB_STEP_SUMMARY`. The possible outcome states are:

*   `PREFLIGHT_FAILED`: The `credential-preflight` job itself failed.
*   `SKIPPED_NO_CREDENTIAL`: The `DEEPSEEK_API_KEY` was not configured, so the `deepseek` job was skipped.
*   `EXECUTED_AND_PASSED`: The `deepseek` job ran and passed successfully.
*   `EXECUTED_AND_FAILED`: The `deepseek` job ran and failed.
*   `PROVIDER_JOB_NOT_COMPLETED`: The `deepseek` job was skipped or cancelled after the credential preflight.

The workflow explicitly fails if the outcome is not `EXECUTED_AND_PASSED`, emphasizing that only a successful execution against the real provider is considered a passing compatibility result.

```mermaid
graph TD
    A[Credential Preflight Result] --> B{Summary Job};
    C[DeepSeek E2E Result] --> B;

    B -- "Always runs" --> D[Report Execution Outcome];

    D -- "Preflight Failed" --> E[Outcome: PREFLIGHT_FAILED];
    D -- "Credential Not Available" --> F[Outcome: SKIPPED_NO_CREDENTIAL];
    D -- "DeepSeek Job Success" --> G[Outcome: EXECUTED_AND_PASSED];
    D -- "DeepSeek Job Failure" --> H[Outcome: EXECUTED_AND_FAILED];
    D -- "DeepSeek Job Not Completed" --> I[Outcome: PROVIDER_JOB_NOT_COMPLETED];

    G -- "Success" --> J[Workflow Passed];
    E,F,H,I -- "Failure" --> K[Workflow Failed];
```
Sources: [.github/workflows/real-provider.yml:55-98]()
Sources: [.env.example:1-2]()

---

# Page: Packaging and Release Pipeline

# Packaging and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/release.yml
- LICENSE
- docs/RELEASING.md
- packages/dsh-plugin/LICENSE
- packages/dsh-plugin/README.md
- packages/dsh-plugin/package.json

</details>



This page details the packaging and release process for the `@oh-story/dsh` plugin, covering the build steps, version consistency checks, artifact generation, and publication to both GitHub Releases and npm. The goal is to ensure a consistent, verifiable, and reproducible release of the plugin.

## Build Process

The build process for the `@oh-story/dsh` plugin is orchestrated by a `pnpm build` script defined in `packages/dsh-plugin/package.json`. This script first executes a custom TypeScript build script, `build-dsh-plugin.ts`, and then runs the TypeScript compiler for type checking and declaration generation.

The `build-dsh-plugin.ts` script is responsible for compiling the plugin's source code. Following this, `tsc -p tsconfig.build.json` compiles the TypeScript files and generates type declarations, ensuring that the plugin is correctly typed and ready for consumption.

```json
// packages/dsh-plugin/package.json
{
  "scripts": {
    "build": "tsx ../../scripts/build-dsh-plugin.ts && tsc -p tsconfig.build.json",
    "prepack": "pnpm build",
    // ...
  }
}
```
[packages/dsh-plugin/package.json:70-76]()

The `prepack` script ensures that the `build` command is always run before the package is packed, guaranteeing that any tarball created contains the latest compiled code.

Sources:
- `packages/dsh-plugin/package.json`

## Release Workflow

The release workflow is automated via a GitHub Actions workflow defined in `.github/workflows/release.yml`. This workflow is triggered on pushes to tags matching `v*` (e.g., `v0.1.9`) or manually via `workflow_dispatch`.
[.github/workflows/release.yml:3-6]()

### Release Trigger and Permissions

The workflow is configured to run on `push` events to tags starting with `v` and also allows manual triggering. It requires `contents: write` permission to create GitHub Releases and `id-token: write` for npm provenance.
[.github/workflows/release.yml:3-15]()

### Verification and Packaging

Before packaging, the workflow performs a comprehensive verification suite by running `pnpm verify:release`.
[.github/workflows/release.yml:34]() This step ensures that all tests pass and the codebase meets quality standards.

After verification, the `pnpm pack:release` command is executed.
[.github/workflows/release.yml:35]() This command is responsible for creating the distributable tarball of the plugin. The `prepack` script in `packages/dsh-plugin/package.json` ensures that the `build` command runs before `pack:release`.
[packages/dsh-plugin/package.json:72]()

### Tag and Version Consistency Check

A critical step in the release pipeline is to ensure that the Git tag used for the release matches the version specified in the `package.json` of the `@oh-story/dsh` plugin. This check prevents accidental releases with mismatched versions.

The workflow extracts the Git tag name (e.g., `v0.1.9`) and the package version from `packages/dsh-plugin/package.json`. It then compares them, ensuring that the tag (without the 'v' prefix) is identical to the package version. If they do not match, the workflow fails.
[.github/workflows/release.yml:36-45]()

```bash
# .github/workflows/release.yml
PACKAGE_VERSION="$(node -p "require('./packages/dsh-plugin/package.json').version")"
test "$RELEASE_TAG" = "v$PACKAGE_VERSION" || {
  echo "Tag $RELEASE_TAG does not match @oh-story/dsh@$PACKAGE_VERSION" >&2
  exit 1
}
```
[.github/workflows/release.yml:41-45]()

### SHA256SUMS Generation

To provide integrity verification for the released artifacts, SHA256 checksums are generated for all `.tgz` files within the `release` directory. These checksums are stored in a `SHA256SUMS` file.
[.github/workflows/release.yml:46-47]()

```bash
# .github/workflows/release.yml
cd release && sha256sum *.tgz > SHA256SUMS
```
[.github/workflows/release.yml:47]()

### GitHub Release Assets

The generated `.tgz` tarball and the `SHA256SUMS` file are uploaded as assets to a GitHub Release. The workflow checks if a release for the current tag already exists. If it does, it updates the existing release by clobbering the assets; otherwise, it creates a new release with generated notes and the specified title.
[.github/workflows/release.yml:55-67]()

```bash
# .github/workflows/release.yml
if gh release view "$GITHUB_REF_NAME" >/dev/null 2>&1; then
  gh release upload "$GITHUB_REF_NAME" release/*.tgz release/SHA256SUMS --clobber
else
  gh release create "$GITHUB_REF_NAME" release/*.tgz release/SHA256SUMS \
    --verify-tag \
    --generate-notes \
    --title "oh-story-dsh $GITHUB_REF_NAME"
fi
```
[.github/workflows/release.yml:60-67]()

### npm Publish with Provenance

The final step is to publish the package to the npm registry. This step is conditional on the workflow being triggered by a tag. The workflow first checks if the specific version of `@oh-story/dsh` is already published on npm. If not, it publishes the `.tgz` file from the `release` directory using `npm publish`. The `--access public` flag ensures the package is publicly available, and `--provenance` enables npm's Trusted Publishing feature, which provides verifiable information about how the package was built and published.
[.github/workflows/release.yml:68-78]()

```bash
# .github/workflows/release.yml
PACKAGE_VERSION="$(node -p "require('./packages/dsh-plugin/package.json').version")"
if npm view "@oh-story/dsh@$PACKAGE_VERSION" version >/dev/null 2>&1; then
  echo "@oh-story/dsh@$PACKAGE_VERSION is already published"
else
  npm publish "./release/oh-story-dsh-$PACKAGE_VERSION.tgz" --access public --provenance
fi
```
[.github/workflows/release.yml:73-78]()

The `NPM_TOKEN` secret is used for authentication during publishing. For enhanced security, the project recommends configuring npm Trusted Publishing, which allows the `NPM_TOKEN` to be removed after initial setup.
[docs/RELEASING.md:7-20]()

### Release Process Flow

```mermaid
graph TD
    A[Push v<version> Tag or Manual Trigger] --> B{GitHub Actions Workflow: release.yml};
    B --> C[Checkout Repository];
    C --> D[Install pnpm and Node.js 24];
    D --> E[pnpm install --frozen-lockfile];
    E --> F[Install Chrome for DSH Web Smoke Test];
    F --> G[Run pnpm verify:release];
    G -- Success --> H[Run pnpm pack:release];
    H --> I{Verify Tag Matches Package Version};
    I -- Match --> J[Generate SHA256SUMS];
    J --> K[Upload Artifacts (tarball, SHA256SUMS)];
    K --> L{Create or Update GitHub Release};
    L -- Success --> M{Publish npm Package with Provenance};
    M -- Success --> N[Release Complete];
    I -- Mismatch --> O[Fail Workflow];
    G -- Failure --> O;
    M -- Already Published --> N;
```
**Diagram: Release Workflow**

Sources:
- `.github/workflows/release.yml`
- `docs/RELEASING.md`
- `packages/dsh-plugin/package.json`

## Licensing of the Published Package

The `@oh-story/dsh` plugin is distributed under the MIT License. This is explicitly stated in the `LICENSE` file at the root of the repository
[LICENSE:1-21]() and within the `packages/dsh-plugin` directory.
[packages/dsh-plugin/LICENSE:1-21]() The `package.json` also specifies `"license": "MIT"`.
[packages/dsh-plugin/package.json:77]()

The MIT License is a permissive free software license, meaning users are free to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the software, provided that the original copyright notice and permission notice are included in all copies or substantial portions of the software.

Sources:
- `LICENSE`
- `packages/dsh-plugin/LICENSE`
- `packages/dsh-plugin/package.json`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- CONTRIBUTING.md
- docs/ARCHITECTURE.md
- docs/VALIDATION.md
- packages/dsh-plugin/src/index.ts

</details>



This page defines terms specific to the `@oh-story/dsh` codebase, providing explanations, implementation details, and references to relevant code sections.

## DSH (DeepSeek Harness)

DSH refers to the DeepSeek Harness, the underlying platform into which the `@oh-story/dsh` plugin is loaded. It provides core functionalities such as managing workspaces, sessions, agent loops, models, tools, approvals, and conversation history. The plugin extends DSH's capabilities by embedding creative workbenches.
[docs/ARCHITECTURE.md:7-12]()

## Cordis Context/Fiber

Cordis is the dependency injection framework used by DSH.
*   **Context**: Represents the current execution environment within Cordis. Plugins register their contributions (like skill providers, tools, and routes) into this context.
    [packages/dsh-plugin/src/index.ts:1]()
*   **Fiber**: Refers to the mechanism Cordis uses for managing cross-scope service access and the topology of services. `pnpm test:contract` specifically validates these contracts.
    [docs/VALIDATION.md:10-11]()

## Host Entry / Browser Entry

These terms describe the two main components of the `@oh-story/dsh` plugin, corresponding to where their code executes:

*   **Host Entry**: Code that runs on the server-side (the DSH host). It registers various contributions into the Cordis context, such as skill providers, tools, native hooks, and workspace routes.
    [docs/ARCHITECTURE.md:20-40]()
    [packages/dsh-plugin/src/index.ts:41-56]()
*   **Browser Entry**: Code that runs client-side in the user's web browser. It contributes UI elements like the creative workbenches, which are integrated into the DSH conversation interface.
    [docs/ARCHITECTURE.md:41-53]()

## `shell.overlay`

`shell.overlay` is an official DSH extension slot used by the Browser entry of the plugin. It declares the "creative workbench seat," which is the three-column layout for novel/short-drama or two-column layout for game/video, that takes over the DSH conversation UI when creative work is detected.
[docs/ARCHITECTURE.md:47-48]()

## Creator-first Markdown

This refers to the design principle where creative content is authored directly in Markdown files, which serve as the single source of truth for the project. The plugin's workbenches parse and project these Markdown documents. For short-drama, this includes up to five Markdown documents.
[docs/ARCHITECTURE.md:33]()

## `剪辑单.md`

`剪辑单.md` (Jian Ji Dan.md, or "Editing List.md") is a specific Markdown document introduced in Drama Skills 0.7.0. It records which frames of existing footage should be included in the final cut of a short drama. It is *not* considered a sixth creative truth; instead, it records assembly instructions based on the existing five creator-first Markdown documents.
[CHANGELOG.md:18]()
[docs/ARCHITECTURE.md:33]()

## Reference Gate

The "Reference Gate" refers to the mechanism by which the `oh-story` skill suite selectively loads references based on the current phase of a project. This allows for "de-flavoring" (去味) by only executing specific gates.
[CHANGELOG.md:25]()

## Adapter Config

The Adapter Config is a configuration file that specifies the settings for media generation APIs (e.g., GPT Image 2, Seedance, MiniMax H3, MiniMax Music) used in short-drama production. The plugin registers a default, credential-free adapter configuration in a temporary, user-readable directory. This config includes required environment variables for each adapter, which are then passed to the `short-drama-produce` DSH overlay.
[CHANGELOG.md:53-54]()

## Job States (`awaiting_confirmation`, `dispatched_unknown`)

These are states within the job state machine for production tasks, particularly in short-drama.

*   **`awaiting_confirmation`**: A state where a production job has been requested but is pending user confirmation, typically due to cost implications.
    [packages/dsh-plugin/src/browser/workbench/short-drama/production/production-intents.ts:100-100]()
*   **`dispatched_unknown`**: A state indicating that a production job has been dispatched to an external provider, but its final outcome is not yet known or directly observable by the plugin. The plugin handles reconciliation for these jobs.
    [docs/VALIDATION.md:39]()

## QA States (`PINNED`/`UNBOUND`/`STALE`)

These states are related to the quality assurance (QA) process for game adaptations, specifically concerning the digest binding of project assets.

*   **`PINNED`**: The project's digest (a hash or identifier) is bound to a known, verified state.
*   **`UNBOUND`**: The project's digest is not bound to any known state, possibly indicating a new or unverified project.
*   **`STALE`**: The project's digest is bound to a state that is no longer current or has been modified, suggesting the need for re-verification.
    [packages/dsh-plugin/src/host/game-project.ts:100-100]()

## Workbench Presence

Workbench presence refers to how the plugin determines whether to activate and display its creative workbenches. The plugin only claims the conversation layout if the current workspace contains actual creative work (novel, short-drama, game, or video projects). If no creative work is detected, the DSH native layout is preserved. Users can also explicitly override this behavior.
[CHANGELOG.md:46]()
[docs/ARCHITECTURE.md:50-51]()

## Projection

In the context of the short-drama workbench, "projection" refers to the process of parsing the five creator-first Markdown documents and transforming them into a disposable, structured data model. This model includes visual IDs, shot/asset cards, diagnostics for issues like duplicate or unresolved IDs, and supports cross-document navigation and media library indexing.
[docs/ARCHITECTURE.md:17]()
[docs/VALIDATION.md:39]()

## `trustedHosts`

`trustedHosts` is a configuration option for the plugin that specifies a list of hostnames considered trustworthy for media streaming and content serving. This is part of the Host, Origin, and Fetch Metadata trust boundary, ensuring that only approved sources can serve content.
[packages/dsh-plugin/src/index.ts:33]()
[docs/ARCHITECTURE.md:37]()

## Manifest Parity

Manifest parity refers to the integrity check performed on the pinned knowledge assets. Each knowledge package (Oh Story, Drama Skills, NovelToGame, video-recap-skills) includes a `manifest.json` file that lists all bundled files and their SHA256 hashes. "Manifest parity" means that the hashes of the actual files match those recorded in the manifest, ensuring that the assets have not been tampered with or drifted from their upstream sources. The `pnpm assets:check` command verifies this.
[CONTRIBUTING.md:49-50]()
[docs/VALIDATION.md:25]()

## Real Provider Outcomes

These are the possible outcomes observed during the "Real Provider" CI workflow, which tests compatibility with the official DeepSeek model using actual API calls. This workflow is separate from deterministic tests due to its reliance on external services.

*   **`EXECUTED_AND_PASSED`**: The real provider test ran successfully.
*   **`EXECUTED_AND_FAILED`**: The real provider test ran but failed.
*   **`SKIPPED_NO_CREDENTIAL`**: The test was skipped because API credentials (e.g., `DEEPSEEK_API_KEY`) were not configured.
*   **`PREFLIGHT_FAILED`**: Initial checks before running the test failed.
*   **`PROVIDER_JOB_NOT_COMPLETED`**: The provider job was initiated but did not complete.

Only `EXECUTED_AND_PASSED` indicates a successful compatibility observation.
[CONTRIBUTING.md:57-58]()
[docs/VALIDATION.md:13]()

---

### Diagram: Host Entry Contributions

```mermaid
graph TD
    subgraph "DSH Host (Cordis Context)"
        A[oh-story Skill Provider] --> C(skills.registerProvider)
        B[short-drama Skill Provider] --> C
        D[novel-to-game Skill Provider] --> C
        E[video-recap Skill Provider] --> C
        F[oh_story_role Tool] --> G(tools.registerTool)
        H[oh_story_production Tool] --> G
        I[Native Hooks] --> J(registerOhStoryHooks)
        K[Workspace Route] --> L(webServer.registerRoute)
        M[dramaAdapterConfig] --> N(ensureDramaAdapterConfig)
    end

    C -- "packages/dsh-plugin/src/skill-provider.ts" --> P[Skill Providers]
    G -- "packages/dsh-plugin/src/role-tool.ts" --> Q[Role Tooling]
    G -- "packages/dsh-plugin/src/production-tool.ts" --> R[Production Intent Tool]
    J -- "packages/dsh-plugin/src/native-hooks.ts" --> S[Native Hooks]
    L -- "packages/dsh-plugin/src/workspace-route.ts" --> T[Workspace Routes]
    N -- "packages/dsh-plugin/src/drama-adapters.ts" --> U[Drama Adapter Config]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#eee,stroke:#333,stroke-width:1px
    style G fill:#eee,stroke:#333,stroke-width:1px
    style J fill:#eee,stroke:#333,stroke-width:1px
    style L fill:#eee,stroke:#333,stroke-width:1px
    style N fill:#eee,stroke:#333,stroke-width:1px
```
Sources:
[packages/dsh-plugin/src/index.ts:41-56]()
[docs/ARCHITECTURE.md:20-31]()

---

### Diagram: Browser Entry and Workbench Activation

```mermaid
graph TD
    subgraph "DSH Browser UI"
        A[User Interaction] --> B{Workspace Contains Creative Work?}
        B -- "Yes" --> C[shell.overlay]
        B -- "No" --> D[DSH Native Layout]
        C --> E[Creative Workbenches]
        E -- "Novel/Short-drama" --> F[Three-Column Layout]
        E -- "Game/Video" --> G[Two-Column Layout]
        F --> H[File Tree]
        F --> I[Editor]
        F --> J[DSH Chat]
        G --> K[Preview Surface]
        G --> J
        L[Creator Override] --> B
        M[tool.call.toolview] --> N[oh_story_role Invocation View]
    end

    subgraph "Plugin Logic"
        O[detectCreativeProject]
        P[getWorkbenchPreference]
    end

    B -- "packages/dsh-plugin/src/browser/workbench/workbench-presence.ts" --> O
    B -- "packages/dsh-plugin/src/browser/workbench/workbench-presence.ts" --> P
    C -- "packages/dsh-plugin/src/browser/index.ts" --> Q[Browser Entry Point]
    M -- "packages/dsh-plugin/src/browser/tool-view.ts" --> Q

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#eee,stroke:#333,stroke-width:1px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style N fill:#fff,stroke:#333,stroke-width:2px
    style O fill:#eee,stroke:#333,stroke-width:1px
    style P fill:#eee,stroke:#333,stroke-width:1px
    style Q fill:#eee,stroke:#333,stroke-width:1px
```
Sources:
[docs/ARCHITECTURE.md:46-53]()
[CHANGELOG.md:46]()