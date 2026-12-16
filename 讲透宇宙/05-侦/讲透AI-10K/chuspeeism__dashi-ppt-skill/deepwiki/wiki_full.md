# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [skills/dashi-ppt/README.md](skills/dashi-ppt/README.md)
- [skills/dashi-ppt/SKILL.md](skills/dashi-ppt/SKILL.md)

</details>



`dashi-ppt-skill` is a professional-grade AI agent skill designed to transform natural language requirements and raw documents into structured, visually consistent, and fully editable presentation decks. Unlike traditional "AI PPT" tools that generate static images or flat files, this skill produces a **Live HTML Deck** that functions as a browser-based editor, which can then be exported into native, editable **PPTX** or **PDF** formats.

The system is built on a "Layout + Prop" philosophy: agents do not write free-form HTML. Instead, they select from over 1,000 pre-designed layouts across 12 visual themes and populate them with content via a strictly validated JSON "Goal" specification.

### System Concept: Natural Language to Presentation
The following diagram illustrates how user intent is translated into code entities and physical files.

**Flow: Intent to Entity**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt / Document"]
        Agent["AI Agent (Claude/Codex/Doubao)"]
    end

    subgraph "Code Entity Space"
        GoalSpec["goal.json [Goal Specification]"]
        LayoutQuery["layout:query [Layout Selection]"]
        InspectLayout["inspect:layout [Prop Contract]"]
        RenderEngine["render-goal-deck.jsx [SSR Engine]"]
    end

    subgraph "Physical Output"
        HTML["index.html [Interactive Editor]"]
        PPTX["deck.pptx [Editable PowerPoint]"]
    end

    User -->|Desires| Agent
    Agent -->|Calls| LayoutQuery
    LayoutQuery -->|Returns Candidates| Agent
    Agent -->|Checks| InspectLayout
    Agent -->|Writes| GoalSpec
    GoalSpec -->|Input to| RenderEngine
    RenderEngine -->|Generates| HTML
    HTML -->|Export Pipeline| PPTX
```
Sources: [skills/dashi-ppt/SKILL.md:8-9](), [skills/dashi-ppt/SKILL.md:42-45](), [skills/dashi-ppt/SKILL.md:75-78]()

---

### Key Concepts

| Concept | Description |
|:---|:---|
| **Theme Pack** | One of 12 visual systems (e.g., `theme01` Neumorphism, `theme05` Chart-heavy). Each has its own unique React components and design language. |
| **Layout** | A specific slide template (e.g., `theme02_page015`) with defined "slots" for text, arrays, or media. |
| **Goal Spec** | The `goal.json` file. It is the single source of truth defining the deck's metadata and the `props` for every slide. |
| **Prop Contract** | A schema derived from a layout's `defaultProps` that tells the agent exactly which fields (and character limits) it can write to. |
| **Double-Loop Workflow** | The process where an agent generates a deck, the user edits it in the browser, and the agent can then "read back" those changes to continue refining. |

Sources: [skills/dashi-ppt/SKILL.md:58-73](), [skills/dashi-ppt/SKILL.md:86-93](), [README.md:75-80]()

---

### End-to-End Execution Flow

The skill operates through a structured pipeline that ensures technical validity before rendering.

**Technical Pipeline Diagram**
```mermaid
sequenceDiagram
    participant A as AI Agent
    participant CLI as CLI Tools (Node.js)
    participant FS as File System
    participant SRV as Preview Server

    A->>CLI: media:stage (Process local images/videos)
    CLI-->>FS: Write .stage-media-manifest.json
    A->>CLI: layout:query (Find suitable slide templates)
    A->>CLI: inspect:layout (Get field character limits/budgets)
    A->>FS: Save goal.json (The Deck Plan)
    A->>CLI: render_goal_deck.sh/ps1
    CLI->>FS: Generate index.html & assets/
    CLI->>SRV: Start serve-preview-https.mjs
    SRV-->>A: Return http://127.0.0.1:port
```
Sources: [skills/dashi-ppt/SKILL.md:101-107](), [skills/dashi-ppt/SKILL.md:33-34](), [README.md:164-170]()

---

### Subsystems and Navigation

#### [Getting Started & Installation](#1.1)
Covers environment requirements (Node.js 20+), the `npx dashi-ppt-skill` installer, and how to set up the skill for specific agents like Claude Code or Doubao.
*   **Key Files:** `npm-dist/install.mjs`, `package.json`.

#### [Agent Integration & Skill Interface](#1.2)
Details the communication protocol between the AI and the codebase, including the `SKILL.md` instructions and the `goal:scaffold` workflow for handling large decks (30+ pages).
*   **Key Files:** `skills/dashi-ppt/SKILL.md`, `skills/dashi-ppt/README.md`.

#### [Core Architecture](#2)
A deep dive into the rendering pipeline, the local preview server, and the export engine that converts React-rendered HTML into native PPTX shapes.
*   **Key Files:** `project/scripts/render-goal-deck.jsx`, `project/scripts/serve-preview-https.mjs`, `project/scripts/export-pptx.mjs`.

#### [Theme System](#3)
Explains the layout registry, how themes are bundled using `esbuild`, and the logic behind the `layout:query` mechanism.
*   **Key Files:** `project/src/theme-pack-manifest.js`, `project/scripts/layout-query.mjs`.

#### [Prop Contracts & Validation](#4)
Technical specifications on how the system prevents agents from "breaking" layouts by enforcing character budgets and HTML tag whitelists.
*   **Key Files:** `project/scripts/prop-contract-core.mjs`, `project/scripts/validate-goal-spec.mjs`.

#### [Media Handling](#5)
How the skill manages assets, including image downscaling via `sips`, video poster extraction via `ffmpeg`, and integration with image-generation subagents.
*   **Key Files:** `project/scripts/stage-media.mjs`, `project/scripts/media-slots.mjs`.

#### [Distribution & Publishing](#6)
The internals of the NPM publishing pipeline and the logic used to ensure cross-platform compatibility.
*   **Key Files:** `scripts/publish-npm-skill.mjs`.

---
Sources: [README.md:57-58](), [README.md:88-97](), [skills/dashi-ppt/SKILL.md:11-21](), [skills/dashi-ppt/SKILL.md:78-80]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [npm-dist/README.md](npm-dist/README.md)
- [npm-dist/install.mjs](npm-dist/install.mjs)
- [npm-dist/publish-npm-skill.mjs](npm-dist/publish-npm-skill.mjs)

</details>



This page provides technical details on the installation and initialization process of the `dashi-ppt-skill`. It covers the automated installer's behavior, environment configuration for various AI agents, and the internal logic for dependency management.

## Installation via NPX

The primary installation method is via the `dashi-ppt-skill` npm package. This package acts as an installer that bridges the gap between the npm registry and the local environment of AI agents like Claude Code or Codex.

### Standard Installation
The installer automatically detects common agent skill directories and performs an atomic installation or update [npm-dist/install.mjs:4-6]().

```bash
# International / Default
npx dashi-ppt-skill@latest

# China Region (Optimized via npmmirror)
npx --registry=https://registry.npmmirror.com dashi-ppt-skill@latest
```

### Advanced Flags
- `--dir <path>`: Overrides automatic detection to target a specific directory [npm-dist/install.mjs:27-28]().
- `--list`: Displays all detected candidate directories without performing an installation [npm-dist/install.mjs:33]().

### Automated Detection Logic
The installer probes the following paths for agent configurations [npm-dist/install.mjs:36-41]():
1. `~/.agents/skills`
2. `~/.claude/skills`
3. `~/.codex/skills`
4. `~/.config/agents/skills`

Sources: [npm-dist/install.mjs:4-41](), [README.md:41-55]()

## Installation Lifecycle & Atomic Updates

The installer is designed for idempotency and safety, ensuring that the skill is never left in a partially installed state.

### Atomic Replacement Workflow
To prevent corruption during updates, the installer uses a "Staging and Rename" strategy [npm-dist/install.mjs:89-93]():
1. **Cleanup**: Removes any previous `.dashi-ppt-staging-*` or `.dashi-ppt-old-*` directories [npm-dist/install.mjs:95-99]().
2. **Stage**: Copies the new skill content into a temporary staging directory [npm-dist/install.mjs:106]().
3. **Migrate**: If an existing installation is found, it moves the `node_modules` from the old version to the new version to avoid redundant downloads [npm-dist/install.mjs:114-116]().
4. **Swap**: Renames the active directory to a "retired" name and promotes the staging directory to the active name [npm-dist/install.mjs:112-113]().
5. **Finalize**: Deletes the retired directory [npm-dist/install.mjs:125]().

### Dependency Sentinel Logic
The skill uses a sentinel file to trigger lazy dependency installation. If `package-lock.json` has changed between versions, the installer deletes `node_modules/.package-lock.json` in the destination [npm-dist/install.mjs:117-120](). This forces the rendering script to run `npm install` during the first execution [npm-dist/install.mjs:13-14]().

**Installation Flow Diagram**
```mermaid
graph TD
    A["npx dashi-ppt-skill"] --> B["detectSkillRoots()"]
    B --> C["resolveNpmrc()"]
    C --> D["installInto(targetRoot)"]
    D --> E["Create staging dir"]
    E --> F["Copy skill/ to staging"]
    F --> G["Compare package-lock.json"]
    G -- "Changed" --> H["Remove .package-lock.json sentinel"]
    G -- "Unchanged" --> I["Keep node_modules"]
    H --> J["Atomic renameSync()"]
    I --> J
    J --> K["Cleanup retired dirs"]
```
Sources: [npm-dist/install.mjs:89-125](), [npm-dist/install.mjs:13-14]()

## Agent Environment Configuration

The skill supports multiple agent platforms by providing a standard interface through `SKILL.md` and `marketplace.json`.

| Platform | Configuration Requirement | Support Status |
| :--- | :--- | :--- |
| **Claude Code** | Automatic via `~/.claude/skills` | Supported |
| **Codex** | Automatic via `~/.codex/skills` | Supported |
| **Doubao** | Requires "Office Mode" (办公模式) | Supported |
| **Marvis / Workbuddy** | Point to `SKILL.md` in any directory | Supported |
| **Cursor** | Requires file read/write and shell access | Supported |

### Environment Variables
- `DASHI_PPT_SKILL_ROOT`: Used by the publish and sync scripts to override the source directory [npm-dist/publish-npm-skill.mjs:38]().
- `npm_config_registry`: Detected by the installer to lock the `.npmrc` to a specific mirror (e.g., npmmirror) [npm-dist/install.mjs:48-50]().

Sources: [README.md:90-97](), [npm-dist/install.mjs:48-50](), [npm-dist/publish-npm-skill.mjs:38]()

## Directory Layout

Once installed, the skill tree follows a specific structure required for the rendering and export pipelines.

```text
dashi-ppt/
├── SKILL.md              # Entry point for AI agents
├── project/              # Core logic and rendering engine
│   ├── package.json      # Metadata and dependencies
│   ├── .npmrc            # Registry configuration (generated)
│   ├── src/              # React components and business logic
│   └── node_modules/     # Installed dependencies (persisted across updates)
├── assets/               # Static assets and theme resources
└── scripts/              # Shell and PowerShell entry points
    ├── render_goal_deck.sh
    └── render_goal_deck.ps1
```

Sources: [npm-dist/publish-npm-skill.mjs:51-56](), [npm-dist/install.mjs:21-22]()

## First-Run Dependency Setup

The skill avoids shipping a heavy `node_modules` folder in the npm package. Instead, it relies on a local setup phase.

1. **Registry Detection**: The installer writes a `.npmrc` file. If it detects it was installed via npmmirror, it adds a `# dashi-registry-probed` marker to lock the registry [npm-dist/install.mjs:64-70]().
2. **Lazy Install**: When the agent first calls the skill, the rendering scripts check for the presence of the `.package-lock.json` sentinel. If missing, they execute `npm install` before proceeding with deck generation.
3. **Runtime Requirements**: The system requires **Node.js 20+** and a local installation of **Chrome/Chromium/Edge** for PPTX/PDF export capabilities [README.md:57]().

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["'Install the skill'"]
        NL2["'Update the skill'"]
        NL3["'Use npmmirror'"]
    end

    subgraph "Code Entity Space"
        CE1["install.mjs"]
        CE2["resolveNpmrc()"]
        CE3["PROBED_MARK"]
        CE4["installInto()"]
        CE5[".package-lock.json sentinel"]
    end

    NL1 --> CE1
    NL2 --> CE4
    NL2 --> CE5
    NL3 --> CE2
    CE2 --> CE3
```

Sources: [npm-dist/install.mjs:64-70](), [README.md:57]()

---

# Page: Agent Integration & Skill Interface

# Agent Integration & Skill Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [npm-dist/publish-npm-skill.mjs](npm-dist/publish-npm-skill.mjs)
- [skills/dashi-ppt/README.md](skills/dashi-ppt/README.md)
- [skills/dashi-ppt/SKILL.md](skills/dashi-ppt/SKILL.md)

</details>



The **dashi-ppt-skill** is designed as a headless, AI-native presentation generator. It interfaces with AI agents (such as Claude Code, Codex, or Doubao) through a structured contract defined in `SKILL.md` and a "Double-Loop" workflow. The skill translates high-level natural language goals into a precise `goal.json` specification, which drives the React-based rendering engine.

## Agent Interface Definitions

The skill provides multiple integration manifests to support different agent ecosystems.

### 1. SKILL.md (Agent System Prompt)
The `SKILL.md` file serves as the primary "instruction manual" for the agent. It defines the operational constraints, CLI tool usage, and the logic for deck composition. Key instructions include:
*   **Version Management**: Agents must run `node <skill-root>/scripts/check_latest_version.mjs` before final replies [skills/dashi-ppt/SKILL.md:15-21]().
*   **Path Resolution**: The skill root is dynamically determined based on the location of `SKILL.md` [skills/dashi-ppt/SKILL.md:23-25]().
*   **Rendering Scripts**: macOS/Linux uses `render_goal_deck.sh`, while Windows uses `render_goal_deck.ps1` [skills/dashi-ppt/SKILL.md:31-34]().

### 2. Marketplace Manifest
For plugin-based environments (like the Claude Marketplace), the `.claude-plugin/marketplace.json` file defines the skill's identity and entry points [/.claude-plugin/marketplace.json:1-21]().

### 3. NPM Distribution
The skill is packaged as an NPM module `dashi-ppt-skill`. The `publish-npm-skill.mjs` script handles the assembly of the skill tree, including the `project/`, `assets/`, and `scripts/` directories, ensuring the package is idempotent by checking the existing registry version [npm-dist/publish-npm-skill.mjs:50-65]().

**Sources:** [skills/dashi-ppt/SKILL.md:1-40](), [/.claude-plugin/marketplace.json:1-21](), [npm-dist/publish-npm-skill.mjs:49-89]()

---

## The Double-Loop Workflow

The interaction between the user, the agent, and the skill follows a "Double-Loop" pattern: the **Inner Loop** (Agent-to-Skill CLI) and the **Outer Loop** (Agent-to-User Interaction).

### Workflow Diagram: Natural Language to Code Entity

This diagram illustrates how natural language intents are mapped to specific codebase scripts and entities.

"Natural Language to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        UI["'Make a 10-page AI report in theme02'"]
        MI["'Use these local images'"]
    end

    subgraph "Inner Loop (Agent CLI Operations)"
        LQ["layout:query (layout-query.mjs)"]
        MS["media:stage (stage-media.mjs)"]
        GS["goal:scaffold (goal-scaffold.mjs)"]
        PS["props:safe (write-safe-props.mjs)"]
    end

    subgraph "Code Entity Space (Data Structures)"
        GJ["goal.json (Goal Spec)"]
        LC["layout-manifest.json (Registry)"]
        SM[".stage-media-manifest.json"]
    end

    UI --> GS
    GS --> LQ
    LQ --> LC
    MI --> MS
    MS --> SM
    PS --> GJ
    GS --> GJ
```
**Sources:** [skills/dashi-ppt/SKILL.md:75-78](), [skills/dashi-ppt/SKILL.md:105-106](), [npm-dist/publish-npm-skill.mjs:19-35]()

---

## Interaction Protocols

### Style Selection & Theme Constraints
The agent is prohibited from auto-selecting a theme unless the user gives an explicit "delegate" command [skills/dashi-ppt/SKILL.md:53-54]().
*   **Visual Aid**: The agent must display `<skill-root>/assets/skill/theme-style-grid.png` to the user for selection [skills/dashi-ppt/SKILL.md:51]().
*   **Theme Catalog**: Includes 12 themes (e.g., `theme01` Neo-morphism, `theme02` Glow Purple-Green) [skills/dashi-ppt/README.md:38-49]().

### The `goal.json` Contract
The `goal.json` is the source of truth for the generator. It contains:
1.  **Metadata**: `title`, `goal`, `audience`, `language` [skills/dashi-ppt/SKILL.md:111-112]().
2.  **Slides Array**: Each item must have a unique `layout` (derived from `layout:query`) and a `props` object [skills/dashi-ppt/SKILL.md:85-87]().
3.  **Prop Safety**: All content must pass through `props:safe` to ensure HTML tags are limited to `<b>`, `<em>`, and `<br>` [skills/dashi-ppt/SKILL.md:76-80]().

### Media Staging
When users provide local files, the agent calls `media:stage`.
*   **Processing**: Raster images are downscaled and AVIF files are converted for browser compatibility [skills/dashi-ppt/SKILL.md:105]().
*   **Referencing**: The `goal.json` must only use relative paths (e.g., `ppt/assets/...`) returned by the staging tool [skills/dashi-ppt/SKILL.md:103]().

---

## System Integration Flow

This diagram tracks the data flow from the initial user prompt through the various skill components to the final output.

"Skill Integration Data Flow"
```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant CLI as "Skill CLI (scripts/)"
    participant Project as "React Project (project/)"
    participant Export as "Export Engine"

    User->>Agent: "Create a PPT about AI trends"
    Agent->>CLI: node layout-query.mjs --theme theme02
    CLI-->>Agent: Returns candidate layouts
    Agent->>CLI: node goal-scaffold.mjs
    CLI-->>Agent: Returns goal.json + fill-plan.json
    Agent->>Agent: Populate props based on fill-plan
    Agent->>CLI: node render_goal_deck.sh --goal goal.json
    CLI->>Project: Vite Build / SSR
    Project-->>CLI: index.html + assets/
    CLI-->>Agent: Local Preview URL (http://127.0.0.1:port)
    Agent->>User: "PPT Ready. View here: [URL]"
    User->>Agent: "Export to PPTX"
    Agent->>Export: /api/export-editable-pptx
    Export-->>User: Download output.pptx
```

**Sources:** [skills/dashi-ppt/SKILL.md:75-78](), [skills/dashi-ppt/SKILL.md:96-98](), [skills/dashi-ppt/SKILL.md:109-115](), [npm-dist/publish-npm-skill.mjs:51-56]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dashi-ppt/SKILL.md](skills/dashi-ppt/SKILL.md)
- [skills/dashi-ppt/project/package-lock.json](skills/dashi-ppt/project/package-lock.json)
- [skills/dashi-ppt/project/package.json](skills/dashi-ppt/project/package.json)

</details>



The Dashi PPT system is a template-driven deck orchestrator designed to bridge natural language requirements with structured slide generation. It operates as a local project generator that transforms a high-level `goal.json` specification into a portable, interactive HTML presentation, which can subsequently be exported to professional formats like PPTX and PDF.

The architecture is centered around a "Double-Loop" workflow: the AI agent manages the content strategy and layout selection, while the local runtime handles the deterministic rendering, media processing, and export logic.

### System Overview Diagram

The following diagram illustrates the data flow from initial user input through the various transformation stages.

**Deck Generation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt"]
        Agent["AI Agent (Claude/Codex)"]
    end

    subgraph "Logic & Orchestration"
        GoalJSON["goal.json"]
        Scaffold["goal:scaffold"]
        Query["layout:query"]
    end

    subgraph "Code Entity Space (project/scripts/)"
        RenderGoal["render-goal-deck.jsx"]
        DeckComposer["deckComposer.jsx"]
        RenderDeck["renderDeck.jsx"]
        PreviewServer["start-preview-server.mjs"]
        ExportEngine["export-pptx.mjs"]
    end

    subgraph "Output Artifacts"
        HTML["index.html + assets/"]
        PPTX["Editable .pptx"]
        PDF["Static .pdf"]
    end

    User --> Agent
    Agent -- "1. Plan Layouts" --> Query
    Agent -- "2. Structure Deck" --> Scaffold
    Scaffold --> GoalJSON
    GoalJSON --> RenderGoal
    RenderGoal --> DeckComposer
    DeckComposer --> RenderDeck
    RenderDeck --> HTML
    HTML --> PreviewServer
    PreviewServer --> ExportEngine
    ExportEngine --> PPTX
    ExportEngine --> PDF
```
Sources: [skills/dashi-ppt/SKILL.md:8-10](), [skills/dashi-ppt/SKILL.md:109-120](), [skills/dashi-ppt/project/package.json:7-19]()

---

## 2.1 Goal Specification & Deck Composition

The `goal.json` file serves as the primary contract between the AI agent and the rendering engine. It defines the `themePack`, `language`, and a sequence of `slides` containing specific `layout` identifiers and content `props`.

For complex decks, the system utilizes a **scaffolding workflow**. The `goal:scaffold` script generates a layout skeleton and a `fill-plan.json`, which informs the agent of the exact character budgets and field requirements for each chosen slide. The `deckComposer.jsx` then translates these specifications into a unified view model.

For details, see [Goal Specification & Deck Composition](#2.1).

Sources: [skills/dashi-ppt/SKILL.md:78-79](), [skills/dashi-ppt/SKILL.md:85-90](), [skills/dashi-ppt/project/package.json:11]()

---

## 2.2 Rendering Pipeline

The rendering pipeline is responsible for turning the abstract deck model into a physical `index.html` file. This process is driven by `render-goal-deck.jsx`, which invokes `renderDeck.jsx` to perform React Server-Side Rendering (SSR).

Key responsibilities include:
*   **Theme Injection**: Selecting and loading the specified `themePack` (e.g., `theme01` to `theme12`).
*   **Asset Management**: Copying theme-specific CSS, fonts, and user-staged media into the `assets/` directory.
*   **i18n**: Applying language settings (defaulting to Chinese, with `"en"` support).

For details, see [Rendering Pipeline](#2.2).

Sources: [skills/dashi-ppt/SKILL.md:33-34](), [skills/dashi-ppt/SKILL.md:55-58](), [skills/dashi-ppt/project/package.json:13]()

---

## 2.3 Preview Server & Browser-Side Runtime

Once rendered, the deck is served via a local HTTPS preview server. This environment provides more than just viewing; it includes a `client-runtime.jsx` hydration layer that enables:
*   **Live Editing**: A per-page console for manual content adjustments.
*   **State Persistence**: Saving modifications back to the local environment via `/api/save-deck-state`.
*   **Interactivity**: Handling slide transitions and animations (powered by `gsap`).

For details, see [Preview Server & Browser-Side Runtime](#2.3).

Sources: [skills/dashi-ppt/SKILL.md:96](), [skills/dashi-ppt/project/package.json:14-15](), [skills/dashi-ppt/project/package.json:22]()

---

## 2.4 Export Pipeline (PPTX & PDF)

The export pipeline converts the dynamic HTML deck into static or editable documents. The `export-pptx.mjs` script utilizes **Playwright** to drive a headless Chrome instance. 

*   **PPTX Export**: Uses a proprietary "capture-and-map" approach to translate HTML elements into native PowerPoint objects via `pptxgenjs`.
*   **PDF Export**: Captures high-fidelity screenshots of each slide and assembles them using `pdf-lib`.

The pipeline supports both browser-initiated exports and direct CLI execution for environments without a GUI.

For details, see [Export Pipeline (PPTX & PDF)](#2.4).

Sources: [skills/dashi-ppt/SKILL.md:56-57](), [skills/dashi-ppt/SKILL.md:98](), [skills/dashi-ppt/project/package.json:18-19](), [skills/dashi-ppt/project/package.json:24](), [skills/dashi-ppt/project/package.json:32-33]()

---

# Page: Goal Specification & Deck Composition

# Goal Specification & Deck Composition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dashi-ppt/SKILL.md](skills/dashi-ppt/SKILL.md)
- [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs](skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs)
- [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs](skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs)

</details>



The **Goal Specification** serves as the primary contract between the AI agent and the rendering engine. It is defined by a `goal.json` file that specifies the theme, metadata, and a sequence of slides with their respective layouts and content properties. **Deck Composition** is the process of translating this high-level intent into a concrete view model ready for React SSR.

## The Goal Schema (`goal.json`)

The `goal.json` file is the central artifact produced by the agent. It defines the structural and content requirements for the entire deck.

| Field | Type | Description |
| :--- | :--- | :--- |
| `title` | `string` | The title of the presentation. [skills/dashi-ppt/SKILL.md:111-111]() |
| `themePack` | `string` | The visual theme ID (e.g., `theme01`). [skills/dashi-ppt/SKILL.md:58-58]() |
| `language` | `string` | Optional. Set to `"en"` for non-Chinese decks. [skills/dashi-ppt/SKILL.md:55-55]() |
| `slides` | `Array` | An array of slide objects containing `layout` and `props`. [skills/dashi-ppt/SKILL.md:85-85]() |
| `preview` | `object` | Runtime configuration, e.g., `themeSwitcher: true`. [skills/dashi-ppt/SKILL.md:84-84]() |

### Slide Object Structure
Each slide in the `slides` array must specify:
1.  **layout**: The unique identifier for a theme component (e.g., `theme01_page001`). [skills/dashi-ppt/SKILL.md:87-87]()
2.  **props**: A key-value map of content (text, media paths, counts) that adheres to the layout's prop contract. [skills/dashi-ppt/SKILL.md:85-85]()

**Sources:** `skills/dashi-ppt/SKILL.md`

## Deck Composition Workflow

The transition from Natural Language to a rendered deck follows a structured pipeline where the agent uses specialized tools to query layouts and validate properties.

### 1. Layout Querying (`layout:query`)
Agents do not guess layout names. They use `layout-query.mjs` to find candidates based on a `role` (e.g., `cover`, `comparison`, `process`) and media requirements. [skills/dashi-ppt/SKILL.md:75-77]()

### 2. Layout Inspection (`inspect:layout`)
Once a layout is selected, the agent calls `inspect-layout.mjs` to retrieve the **Fill Plan**. This plan provides:
*   **copyKeys**: A flattened list of all text paths that must be filled. [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:171-171]()
*   **propShapes**: The expected JSON structure for complex props (objects/arrays). [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:85-87]()
*   **copyBudgets**: Character limits for each text field to prevent layout breaking. [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:22-28]()

### 3. Long Deck Scaffolding (`goal:scaffold`)
For decks exceeding 5-8 slides, the agent uses the `goal:scaffold` workflow. This generates a skeleton `goal.json` with layouts but no content, alongside a `goal.fill-plan.json` which the agent then processes in chunks. [skills/dashi-ppt/SKILL.md:78-78]()

### Natural Language to Code Entity Mapping

The following diagram illustrates how user intent is mapped to specific code entities and scripts during composition.

**Intent Mapping Diagram**
```mermaid
graph TD
    User["User Natural Language Request"] --> Agent["AI Agent (Claude/Codex)"]
    
    subgraph "Intent Extraction"
        Agent -- "Identify Role" --> Role["ROLE_KEYWORDS (e.g. 'trend')"]
        Agent -- "Select Theme" --> Theme["themePack (e.g. 'theme02')"]
    end

    subgraph "Code Entity Space"
        Role --> LQ["layout-query.mjs"]
        Theme --> LQ
        LQ -- "Returns" --> LayoutID["Layout ID (theme02_page012)"]
        
        LayoutID --> IL["inspect-layout.mjs"]
        IL -- "Generates" --> FP["Fill Plan (fillPlan.text)"]
        
        FP --> PS["props:safe (write-safe-props.mjs)"]
        PS -- "Produces" --> GoalJSON["goal.json"]
    end
    
    style User stroke-dasharray: 5 5
```
**Sources:** `skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs`, `skills/dashi-ppt/SKILL.md`

## Fill-Plan Generation

The `fillPlan` is the technical bridge that ensures the agent writes "safe" data. It is generated by `inspect-fillplan.mjs` and `copy-contract.mjs`.

### Copy Budgets and Roles
`getCopyBudgetsForLayout` analyzes a layout's default properties and controls to determine which fields are "fillable" (non-decorative, non-style fields). [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:22-29]()

*   **isFillableCopyLeaf**: Determines if a property is a valid text target. [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:48-48]()
*   **expandCopyKeys**: Flattens nested objects (like `copy.quote`) into dot-notation paths for the agent. [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:55-59]()

### Array and Media Constraints
The `fillPlan` also specifies `visibleCount` for arrays, ensuring the agent doesn't provide more items than the UI can display. [skills/dashi-ppt/SKILL.md:79-79]()

**Sources:** `skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs`, `skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs`

## Deck Composition Logic

The composition process is finalized by the `deckComposer.jsx` (and associated scripts) which translates the `goal.json` into a View Model.

**Data Flow: Composition to Rendering**
```mermaid
sequenceDiagram
    participant A as Agent
    participant S as goal:scaffold
    participant I as inspect-layout.mjs
    participant C as deckComposer (Logic)
    participant V as View Model

    A->>S: Request Scaffold (Title, Theme, N Pages)
    S->>I: Query Layouts for each Role
    I-->>S: Layout Records & Contracts
    S-->>A: goal.json (Skeleton) + fill-plan.json
    
    loop Per Chunk
        A->>A: Generate Content based on fill-plan
    end

    A->>C: Final goal.json
    C->>C: validate-goal-spec.mjs
    C->>V: Map slides to Theme Components
```

### Key Functions in Composition
*   **`getCopyKeyRoots`**: Filters `defaultProps` to identify the root keys (e.g., `items`, `copy`) that contain user-editable content. [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:32-51]()
*   **`buildFillablePropShapes`**: Constructs a JSON schema-like object representing the required structure for the `props` field. [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:85-104]()
*   **`normalizeSlidePropsForContract`**: Ensures that the data written by the agent matches the internal expectations of the React components, handling type conversions and default values. [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:17-21]()

**Sources:** `skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs`, `skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs`, `skills/dashi-ppt/SKILL.md`

---

# Page: Rendering Pipeline

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dashi-ppt/project/assets/template-swiss.html](skills/dashi-ppt/project/assets/template-swiss.html)
- [skills/dashi-ppt/project/assets/vendor/editable-pptx-browser.js](skills/dashi-ppt/project/assets/vendor/editable-pptx-browser.js)
- [skills/dashi-ppt/project/package.json](skills/dashi-ppt/project/package.json)
- [skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs](skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs)
- [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx](skills/dashi-ppt/project/src/components/themes/client-runtime.jsx)

</details>



The rendering pipeline is responsible for transforming a high-level deck composition (the `swiss-deck` structure) into a self-contained, interactive HTML file. This process involves React Server-Side Rendering (SSR), template injection, asset management, and theme-specific bundling.

## Overview of the Rendering Flow

The pipeline operates in two primary stages: **Static Generation** (via Node.js) and **Hydration** (via the browser-side runtime).

1.  **View Model Construction**: The `deckComposer.jsx` output is processed into a final view model.
2.  **React SSR**: Slides are rendered to static HTML strings using `react-dom/server`.
3.  **Template Injection**: The rendered slides and the deck's state are injected into `assets/template-swiss.html` [skills/dashi-ppt/project/assets/template-swiss.html:1-34]().
4.  **Asset Consolidation**: Required fonts, scripts, and theme-specific assets are copied to the output directory.
5.  **Validation**: The resulting HTML is checked for integrity and missing assets.

## Key Components

### `render-goal-deck.jsx`
This is the entry point for the rendering CLI command `npm run render:goal` [skills/dashi-ppt/project/package.json:13-13](). It orchestrates the reading of `goal.json`, invokes the composer, and writes the final output to the filesystem.

### `renderDeck.jsx`
The core logic for transforming a deck object into HTML. It handles:
*   **Theme Pack Selection**: Loading the correct React components based on the `themeId` specified in the goal.
*   **i18n**: Applying language-specific formatting and font stacks.
*   **Asset Mapping**: Resolving local paths for images and videos staged via `media:stage`.

### `client-runtime.jsx`
A React component and utility suite that hydrates the static HTML in the browser [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:1-15](). It enables:
*   **Live Editing**: Real-time prop updates via the `postMessage` API from the preview server.
*   **Page Numbering**: Dynamic calculation of `pageno` and `page/total` strings [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:62-92]().
*   **Media Handling**: Client-side compression and aspect-ratio adjustment for user-uploaded images [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:146-179]().

## Rendering Data Flow

The following diagram illustrates how natural language goals are transformed into code entities and finally into a rendered HTML file.

**Title: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserGoal["User Intent (e.g., 'Make a 5-slide tech PPT')"]
        ThemeChoice["Visual Style (e.g., 'Modern/Theme01')"]
    end

    subgraph "Code Entity Space"
        GoalJSON["goal.json (Specification)"]
        DeckComposer["deckComposer.jsx (Logic)"]
        RenderGoal["render-goal-deck.jsx (CLI)"]
        RenderDeck["renderDeck.jsx (SSR Engine)"]
        SwissTemplate["template-swiss.html (Shell)"]
        ThemeRegistry["@dashi/theme-registry (Assets)"]
    end

    subgraph "Output Space"
        IndexHTML["index.html (Self-contained)"]
        AssetsDir["/assets (Fonts/Scripts)"]
    end

    UserGoal --> GoalJSON
    ThemeChoice --> GoalJSON
    GoalJSON --> RenderGoal
    RenderGoal --> DeckComposer
    DeckComposer --> RenderDeck
    RenderDeck --> SwissTemplate
    ThemeRegistry --> RenderDeck
    RenderDeck --> IndexHTML
    RenderDeck --> AssetsDir
```
**Sources:** [skills/dashi-ppt/project/package.json:1-20](), [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:13-22]()

## Detailed Rendering Pipeline

The pipeline ensures that all visual effects (gradients, masks, and custom fonts) are correctly captured for both the browser view and the eventual export to PPTX.

**Title: Internal Rendering Logic**
```mermaid
sequenceDiagram
    participant CLI as render-goal-deck.jsx
    participant RD as renderDeck.jsx
    participant SSR as react-dom/server
    participant TMPL as template-swiss.html
    participant VAL as validate-swiss-deck.mjs

    CLI->>RD: Invoke renderDeck(deckState)
    RD->>RD: Select Theme (e.g., theme01)
    RD->>SSR: renderToString(<DeckView />)
    SSR-->>RD: Static HTML String
    RD->>TMPL: Inject HTML into #deck container
    RD->>TMPL: Inject JSON state into window.__DECK_STATE__
    RD->>RD: Copy REQUIRED_OUTPUT_ASSETS
    RD-->>CLI: Final HTML Content
    CLI->>VAL: Run validate:swiss [index.html]
    VAL->>VAL: collectLocalAssetRefs()
    VAL-->>CLI: Validation Result
```
**Sources:** [skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs:4-44](), [skills/dashi-ppt/project/package.json:13-16]()

## Asset Management & Validation

The pipeline includes a strict validation step via `validate-swiss-deck.mjs` to ensure the generated deck is portable and complete.

### Asset Collection Logic
The validator parses the generated HTML to find all local references [skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs:46-54]():
*   **Attributes**: `src`, `href`, `poster`, `srcset` [skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs:66-75]().
*   **CSS**: `url()` references in style tags [skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs:77-83]().
*   **Strings**: Paths matching `assets/`, `images/`, or `uploads/` within scripts [skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs:85-91]().

### Critical Asset Requirements
| Asset Category | Purpose |
| :--- | :--- |
| **Fonts** | Self-hosted WOFF2 files (e.g., Anton, Archivo) to avoid CDN dependency [skills/dashi-ppt/project/assets/template-swiss.html:8-34](). |
| **Runtime** | `imported-theme-runtime.js` for hydration and interactive features [skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs:32-35](). |
| **Favicon** | `dashi-ppt-favicon.png` for professional branding [skills/dashi-ppt/project/assets/template-swiss.html:6-6](). |

## Theme-Specific Rendering

Each theme provides a `runtimePage` entry [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:22-22](). The pipeline uses these entries to:
1.  **Resolve Prop Contracts**: Ensure the agent's input matches the theme's capabilities [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:5-12]().
2.  **Apply Default Props**: Fill in missing values before rendering.
3.  **Handle Media Slots**: Wrap images in providers that manage aspect ratios and loading states [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:15-15]().

**Sources:**
* `skills/dashi-ppt/project/package.json`
* `skills/dashi-ppt/project/assets/template-swiss.html`
* `skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs`
* `skills/dashi-ppt/project/src/components/themes/client-runtime.jsx`

---

# Page: Preview Server & Browser-Side Runtime

# Preview Server & Browser-Side Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dashi-ppt/project/assets/template-swiss.html](skills/dashi-ppt/project/assets/template-swiss.html)
- [skills/dashi-ppt/project/assets/vendor/editable-pptx-browser.js](skills/dashi-ppt/project/assets/vendor/editable-pptx-browser.js)
- [skills/dashi-ppt/project/package.json](skills/dashi-ppt/project/package.json)
- [skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs](skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs)
- [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx](skills/dashi-ppt/project/src/components/themes/client-runtime.jsx)

</details>



The local HTTPS preview server and browser-side runtime provide a real-time, interactive environment for AI agents and users to view, edit, and export decks. This system bridges the gap between static React components and a persistent, stateful presentation experience.

## Preview Server Infrastructure

The preview server is composed of two primary scripts that handle lifecycle management and secure HTTPS serving. It is designed to run locally, allowing the AI agent to provide a "live" URL to the user.

### Lifecycle Management (`start-preview-server.mjs`)
The entry point for the preview environment is `start-preview-server.mjs`. It performs the following roles:
*   **Port Management**: Detects available ports (defaulting to 3000-3010) to avoid conflicts [skills/dashi-ppt/project/scripts/start-preview-server.mjs:15-25]().
*   **Process Spawning**: Launches `serve-preview-https.mjs` as a background process [skills/dashi-ppt/project/scripts/start-preview-server.mjs:45-55]().
*   **Health Checks**: Polls the server until it is responsive before returning the URL to the agent [skills/dashi-ppt/project/scripts/start-preview-server.mjs:60-75]().

### Secure Serving (`serve-preview-https.mjs`)
The server uses a self-signed certificate approach to provide HTTPS, which is required by many modern browser APIs (like Clipboard or certain Media APIs) used in the editing console.
*   **Static Assets**: Serves the generated `index.html` and the `assets/` directory [skills/dashi-ppt/project/scripts/serve-preview-https.mjs:110-120]().
*   **State API**: Provides a `/api/save-deck-state` endpoint. This allows the browser runtime to persist edits back to the local filesystem, ensuring that manual tweaks are not lost if the page is refreshed or the server restarted [skills/dashi-ppt/project/scripts/serve-preview-https.mjs:140-160]().

**Sources:** [skills/dashi-ppt/project/scripts/start-preview-server.mjs:1-80](), [skills/dashi-ppt/project/scripts/serve-preview-https.mjs:1-200](), [skills/dashi-ppt/project/package.json:14-15]()

## Browser-Side Runtime & Hydration

The `client-runtime.jsx` layer is the "glue" that turns a static HTML export into a dynamic React application. It handles hydration, prop synchronization, and media management.

### Hydration Flow
When the deck loads, the runtime identifies all `<section class="slide">` elements and mounts React roots into them using `createRoot` [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:34-41]().

| Function | Responsibility |
| :--- | :--- |
| `getRootApi(root)` | Manages a `WeakMap` of `mountedRoots` to prevent multiple React roots on the same element [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:17-41](). |
| `withDeckPageProps` | Injects dynamic page numbers (e.g., "01 / 12") into slide props at runtime [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:76-92](). |
| `wrapThemeImageProviders` | Wraps theme components with necessary context for image slot handling [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:15-16](). |

### Media Handling & Compression
The runtime includes a sophisticated media processing pipeline to handle user-uploaded images and videos directly in the browser:
*   **Image Compression**: Raster images are automatically downscaled to a maximum dimension of 1400px and converted to WebP (0.78 quality) to keep the deck state size manageable [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:19-20, 146-179]().
*   **Video Metadata**: Uses a temporary `<video>` element to extract dimensions and aspect ratios for uploaded video files [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:103-123]().

**Sources:** [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:1-200]()

## Deck State Persistence

The system maintains "Single Source of Truth" for the deck's visual model through a multi-layered persistence strategy.

### State Synchronization Diagram
This diagram shows how the `DeckViewModel` flows between the browser's memory and permanent storage.

**Deck State Flow (Runtime to Storage)**
```mermaid
graph TD
    subgraph "Browser Runtime"
        "UserEdit"["User Editing Console"]
        "ClientRuntime"["client-runtime.jsx"]
        "LocalStorage"["localStorage / IndexedDB"]
    end

    subgraph "Local Server"
        "SaveAPI"["/api/save-deck-state"]
        "FileSystem"["index.html (Data Attributes)"]
    end

    "UserEdit" -- "updateProps()" --> "ClientRuntime"
    "ClientRuntime" -- "Sync" --> "LocalStorage"
    "ClientRuntime" -- "POST" --> "SaveAPI"
    "SaveAPI" -- "fs.writeFileSync" --> "FileSystem"
    "FileSystem" -- "Hydrate" --> "ClientRuntime"
```
**Sources:** [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:17-41](), [skills/dashi-ppt/project/scripts/serve-preview-https.mjs:140-160](), [skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs:167-185]()

## The Editing Console

Each slide in the preview mode includes an overlay console that allows for direct manipulation of the `props` defined in the `prop-contract-core.mjs`.

### Key Features
1.  **Prop Validation**: The console uses `normalizeSlidePropsForContract` to ensure that any manual edits adhere to the theme's schema [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:9-12]().
2.  **Asset Integrity**: `validate-swiss-deck.mjs` runs checks to ensure that the deck output is not missing local assets or using prohibited selectors [skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs:30-44, 150-152]().
3.  **Export Integration**: The console provides triggers for `window.__exportDeckPptx` and `window.__exportDeckPdf`, which communicate with the backend export pipeline [skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs:167-185]().

### Runtime Entity Mapping
This diagram maps the high-level runtime concepts to specific code entities and files.

**Runtime Entity Mapping**
```mermaid
graph LR
    subgraph "Logic Entities"
        "Hydration"["Hydration Layer"]
        "Persistence"["State Persistence"]
        "Media"["Media Processing"]
    end

    subgraph "Code Implementation"
        "CR"["client-runtime.jsx"]
        "SPH"["serve-preview-https.mjs"]
        "VSD"["validate-swiss-deck.mjs"]
        "PCC"["prop-contract-core.mjs"]
    end

    "Hydration" --> "CR"
    "Persistence" --> "SPH"
    "Persistence" --> "VSD"
    "Media" --> "CR"
    "CR" -- "uses" --> "PCC"
```
**Sources:** [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:1-15](), [skills/dashi-ppt/project/scripts/serve-preview-https.mjs:1-20](), [skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs:1-10]()

## Export Handlers in Browser

The browser runtime exposes specific global functions that the preview server's UI calls to initiate exports. These functions are validated for existence and correct behavior by the system's test suite.

| Global Function | Description | Implementation Requirement |
| :--- | :--- | :--- |
| `window.__exportDeckPdf` | Triggers PDF generation | Must use `/api/export-pdf` and `startServerExportDownload` [skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs:167-174](). |
| `window.__exportDeckPptx` | Triggers PPTX generation | Must use `editable-pptx-browser.js` logic to capture slide rects [skills/dashi-ppt/project/assets/vendor/editable-pptx-browser.js:26-30](). |
| `downloadBlob` | Unified download helper | Must NOT revoke blob URLs prematurely to allow LAN downloads to finish [skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs:154-161](). |

**Sources:** [skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs:154-185](), [skills/dashi-ppt/project/assets/vendor/editable-pptx-browser.js:1-30]()

---

# Page: Export Pipeline (PPTX & PDF)

# Export Pipeline (PPTX & PDF)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dashi-ppt/project/assets/template-swiss.html](skills/dashi-ppt/project/assets/template-swiss.html)
- [skills/dashi-ppt/project/assets/vendor/editable-pptx-browser.js](skills/dashi-ppt/project/assets/vendor/editable-pptx-browser.js)
- [skills/dashi-ppt/project/package.json](skills/dashi-ppt/project/package.json)
- [skills/dashi-ppt/project/packages/html-deck-to-pptx/dist/editable.min.mjs](skills/dashi-ppt/project/packages/html-deck-to-pptx/dist/editable.min.mjs)
- [skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs](skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs)

</details>



The export pipeline is responsible for transforming the high-fidelity HTML/React deck into portable, professional formats. It employs a "Capture-and-Map" approach where a headless browser executes the deck runtime, and a proprietary engine extracts layout metadata and visual snapshots to reconstruct the presentation in PPTX or PDF formats.

## Pipeline Architecture

The pipeline is driven by `export-pptx.mjs`, which orchestrates Playwright to load the deck and interact with the `html-deck-to-pptx` engine.

### High-Level Data Flow

Title: Export Pipeline Data Flow
```mermaid
graph TD
  subgraph "Node.js Environment"
    A["export-pptx.mjs"] -- "launches" --> B["Playwright (Headless Chrome)"]
    A -- "injects" --> C["html-deck-to-pptx engine"]
    D["Local Deck Assets"] -- "served by" --> E["Preview Server"]
  end

  subgraph "Browser Context"
    B -- "navigates to" --> E
    C -- "executes" --> F["collectActiveSlide()"]
    F -- "DOM Traversal" --> G["Slide View Model (JSON)"]
    G -- "Element Snapshots" --> H["PNG/DataURL Buffers"]
  end

  G -- "transfer" --> A
  H -- "transfer" --> A

  subgraph "Assembly Phase"
    A -- "PPTX Mode" --> I["PptxGenJS + Layout Mapper"]
    A -- "PDF Mode" --> J["pdf-lib + Screenshot Stitching"]
    I --> K[".pptx File"]
    J --> L[".pdf File"]
  end
```
Sources: [skills/dashi-ppt/project/package.json:18-19](), [skills/dashi-ppt/project/packages/html-deck-to-pptx/dist/editable.min.mjs:1-15]()

## The Capture-and-Map Approach

Unlike simple "HTML-to-Image" converters, the PPTX engine performs a deep structural analysis of the DOM to create an **editable** PPTX file.

### Key Functions and Classes

| Entity | Location | Role |
| :--- | :--- | :--- |
| `collectActiveSlide` | `editable.min.mjs` | Entry point in the browser to scrape the current active slide's DOM structure. |
| `captureElement` | `editable.min.mjs` | Recursive function that maps DOM nodes to PPTX-compatible primitives (text, shapes, images). |
| `export:pptx` | `package.json` | CLI command to trigger the full PPTX export sequence. |
| `__editablePptxBrowser` | `editable-pptx-browser.js` | Browser-side runtime global that provides the export hooks. |

### Implementation Detail: `captureElement`
The engine traverses the DOM and applies a filtering logic to determine how to represent each element:
1.  **Text Nodes:** Extracted as native PPTX text boxes with computed styles (font-family, size, weight, color) [packages/html-deck-to-pptx/dist/editable.min.mjs:3-10]().
2.  **Images (`<img>`):** Captured as native image objects.
3.  **Complex Visuals:** Elements with CSS filters, complex gradients, or `clip-path` are identified by `visualScreenshotFallbackKind` and rendered as high-resolution PNG snapshots to preserve visual fidelity [packages/html-deck-to-pptx/dist/editable.min.mjs:50-65]().
4.  **SVGs:** Rasterized into PNGs to ensure compatibility across all PowerPoint versions [packages/html-deck-to-pptx/dist/editable.min.mjs:40-48]().

Sources: [skills/dashi-ppt/project/packages/html-deck-to-pptx/dist/editable.min.mjs:20-80](), [skills/dashi-ppt/project/assets/vendor/editable-pptx-browser.js:1-50]()

## PDF Export Pipeline

PDF export uses a screenshot-based approach to ensure 1:1 visual parity with the browser rendering, including animations (at their final state) and custom fonts.

Title: PDF Generation Sequence
```mermaid
sequenceDiagram
    participant CLI as export-pptx.mjs (--pdf)
    participant PW as Playwright
    participant Page as Browser Page
    participant PDF as pdf-lib

    CLI->>PW: Start Headless Chrome
    PW->>Page: Load deck index.html
    Loop Every Slide
        CLI->>Page: window.__deck.next()
        Page->>Page: Render Slide & Fonts
        CLI->>PW: page.screenshot({ fullPage: false })
        PW-->>CLI: Buffer (PNG)
        CLI->>PDF: drawImage(PNG)
    End
    CLI->>PDF: save()
    PDF-->>CLI: Final PDF File
```
Sources: [skills/dashi-ppt/project/package.json:19](), [skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs:167-183]()

## Browser Export Auth & Security

To prevent unauthorized access to the proprietary export engine, the pipeline implements a browser-side check.

1.  **Localhost Enforcement:** The PDF and PPTX export APIs are typically restricted to localhost to ensure the export service is running alongside the skill [scripts/validate-swiss-deck.mjs:172-174]().
2.  **Snapshot Building:** Before calling the export service, the deck must call `buildPdfExportSnapshot` or equivalent to serialize the current application state (including `goal.json` and any runtime edits) [scripts/validate-swiss-deck.mjs:180-182]().
3.  **Asset Validation:** The `validate-swiss-deck.mjs` script ensures that all local assets (fonts, images) referenced in the HTML are physically present before export begins to avoid broken links in the generated file [scripts/validate-swiss-deck.mjs:30-44]().

## Key Style Mapping

The engine tracks a specific subset of CSS properties to reconstruct the layout in PPTX:

| Category | CSS Keys Monitored |
| :--- | :--- |
| **Box Model** | `width`, `height`, `top`, `left`, `zIndex`, `padding` |
| **Typography** | `fontFamily`, `fontSize`, `fontWeight`, `lineHeight`, `color`, `textAlign` |
| **Visuals** | `backgroundColor`, `backgroundImage`, `opacity`, `border`, `boxShadow` |
| **Advanced** | `transform`, `filter`, `clipPath`, `mixBlendMode` |

Sources: [skills/dashi-ppt/project/packages/html-deck-to-pptx/dist/editable.min.mjs:2-5](), [skills/dashi-ppt/project/assets/vendor/editable-pptx-browser.js:1-5]()

---

# Page: Theme System

# Theme System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dashi-ppt/README.md](skills/dashi-ppt/README.md)
- [skills/dashi-ppt/project/layout-manifest.json](skills/dashi-ppt/project/layout-manifest.json)
- [skills/dashi-ppt/project/src/components/themes/generated-metadata.js](skills/dashi-ppt/project/src/components/themes/generated-metadata.js)

</details>



The Theme System in `dashi-ppt` provides a structured library of 12 distinct visual styles, ranging from technical "code" aesthetics to high-end "magazine" layouts [skills/dashi-ppt/README.md:36-51](). Each theme is more than just a stylesheet; it is a collection of React-based slide templates (layouts) with defined prop contracts, metadata for agent selection, and a specialized build pipeline that bundles them for the browser runtime.

### Visual Themes Overview

The system includes 12 theme packs (`theme01` through `theme12`), totaling over 900 unique slide layouts [skills/dashi-ppt/project/src/components/themes/generated-metadata.js:1-122](). Each theme targets specific scenarios and audiences:

| Theme ID | Name | Target Scenario | Page Count |
| :--- | :--- | :--- | :--- |
| `theme01` | 轻拟态风 | Product intros, corporate reports | 84 |
| `theme03` | 深浅代码风 | Technical solutions, architecture | 77 |
| `theme05` | 色谱图表风 | Data reports, market analysis | 94 |
| `theme09` | 深蓝杂志风 | Brand stories, interviews | 111 |

For a full list of themes and their specific metadata, see **[Theme Catalogue & Metadata (#3.1)]()**.

### Natural Language to Code Entity Mapping

The Theme System bridges the gap between an agent's high-level intent (e.g., "Make it look professional for investors") and specific React components via the `layout-manifest.json`.

**Intent Translation Flow:**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Intent (Scenario/Audience)"] --> B["Theme Selection"]
        C["Slide Content (Role/Keywords)"] --> D["Layout Selection"]
    end

    subgraph "Code Entity Space"
        B -- "matches" --> E["GENERATED_THEME_PACKS"]
        D -- "queries" --> F["layout-manifest.json"]
        F -- "resolves to" --> G["Layout Key (e.g., theme01_page001)"]
        G -- "renders" --> H["React Component (THEME01-001)"]
    end
```
Sources: [skills/dashi-ppt/project/src/components/themes/generated-metadata.js:1-122](), [skills/dashi-ppt/project/layout-manifest.json:91-100]()

### The Layout Registry

The `layout-manifest.json` serves as the central registry for the entire system [skills/dashi-ppt/project/layout-manifest.json:1](). It maps semantic "slots" (e.g., `cover-editorial`, `chart-bar`) to specific theme pages and defines `countArrayBindings` [skills/dashi-ppt/project/layout-manifest.json:3-90](). These bindings ensure that if an agent provides 3 items in a list, the UI controls (like `metaCount`) are automatically updated to match the data length [skills/dashi-ppt/project/layout-manifest.json:178-198]().

For details on the selection logic and reproducibility, see **[Layout Manifest & Layout Query (#3.2)]()**.

### Runtime and Build Pipeline

Themes are authored as standard React components but are consumed as pre-bundled assets. This separation allows the core skill to remain lightweight while the preview server serves heavy visual assets.

**Build and Delivery Pipeline:**
```mermaid
graph LR
    subgraph "Build Time (esbuild)"
        A["Theme Source (JSX/CSS)"] --> B["themeNN.module.mjs (ESM)"]
        A --> C["imported-theme-runtime.themeNN.js (IIFE)"]
    end

    subgraph "Runtime (Browser)"
        D["client-runtime.jsx"] -- "dynamic import" --> B
        E["HTML Template"] -- "script tag" --> C
        B --> F["React Hydration"]
    end
```
Sources: [skills/dashi-ppt/project/src/components/themes/generated-metadata.js:124-248](), [skills/dashi-ppt/project/layout-manifest.json:92-98]()

The build system uses `esbuild` to generate both ESM modules for the React hydration layer and IIFE bundles for direct browser inclusion. This ensures that visual styles are consistent between the static HTML export and the interactive preview.

For technical details on the bundling process, see **[Theme Runtime Build System (#3.3)]()**.

### Child Pages
*   **[Theme Catalogue & Metadata](#3.1)**: Detailed breakdown of all 12 themes, metadata generation, and target use cases.
*   **[Layout Manifest & Layout Query](#3.2)**: Deep dive into the registry, `layout:query` mechanics, and the `randomSeed` system.
*   **[Theme Runtime Build System](#3.3)**: Technical architecture of the bundling pipeline and how themes are loaded at runtime.

Sources: [skills/dashi-ppt/README.md:34-51](), [skills/dashi-ppt/project/src/components/themes/generated-metadata.js:1-122](), [skills/dashi-ppt/project/layout-manifest.json:1-202]()

---

# Page: Theme Catalogue & Metadata

# Theme Catalogue & Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dashi-ppt/project/src/components/themes/generated-metadata.js](skills/dashi-ppt/project/src/components/themes/generated-metadata.js)
- [skills/dashi-ppt/project/src/components/themes/theme01/metadata.js](skills/dashi-ppt/project/src/components/themes/theme01/metadata.js)
- [skills/dashi-ppt/project/src/components/themes/theme02/metadata.js](skills/dashi-ppt/project/src/components/themes/theme02/metadata.js)
- [skills/dashi-ppt/project/src/components/themes/theme03/metadata.js](skills/dashi-ppt/project/src/components/themes/theme03/metadata.js)
- [skills/dashi-ppt/project/src/components/themes/theme05/metadata.js](skills/dashi-ppt/project/src/components/themes/theme05/metadata.js)
- [skills/dashi-ppt/project/src/components/themes/theme06/metadata.js](skills/dashi-ppt/project/src/components/themes/theme06/metadata.js)
- [skills/dashi-ppt/project/src/components/themes/theme07/metadata.js](skills/dashi-ppt/project/src/components/themes/theme07/metadata.js)
- [skills/dashi-ppt/project/src/components/themes/theme08/metadata.js](skills/dashi-ppt/project/src/components/themes/theme08/metadata.js)
- [skills/dashi-ppt/project/src/components/themes/theme09/metadata.js](skills/dashi-ppt/project/src/components/themes/theme09/metadata.js)
- [skills/dashi-ppt/project/src/components/themes/theme10/metadata.js](skills/dashi-ppt/project/src/components/themes/theme10/metadata.js)
- [skills/dashi-ppt/project/src/components/themes/theme11/metadata.js](skills/dashi-ppt/project/src/components/themes/theme11/metadata.js)
- [skills/dashi-ppt/project/src/components/themes/theme12/metadata.js](skills/dashi-ppt/project/src/components/themes/theme12/metadata.js)

</details>



This page provides a technical catalog of the 12 visual themes available in the `dashi-ppt-skill` and details the implementation of the metadata system that drives theme selection and property validation.

## Theme Catalogue Overview

The system includes 12 distinct theme packs (`theme01` through `theme12`), each designed for specific professional scenarios and target audiences. Each theme contains a set of layouts (pages) with unique visual styles and configurable properties.

### Theme List & Target Scenarios

| Key | Display Name | Target Scenarios | Target Audience | Page Count |
|:---|:---|:---|:---|:---|
| `theme01` | 轻拟态风 | Product intros, corporate reports, solution briefs | Startups, PMs, Sales | 84 |
| `theme02` | 炫光紫绿风 | Tech launches, AI/Robotics, growth stories | Tech founders, CTOs, VCs | 74 |
| `theme03` | 深浅代码风 | Technical solutions, dev conferences, architecture | Engineers, Architects | 77 |
| `theme04` | 玻璃糖果风 | Youth brands, consumer products, creative pitches | Designers, Content creators | 74 |
| `theme05` | 色谱图表风 | Data reports, market analysis, KPI reviews | Data analysts, Consultants | 94 |
| `theme06` | 深色图谱风 | High-density data, strategy, industry reports | Strategists, Investors, Execs | 83 |
| `theme07` | 冷白调研风 | White papers, competitive analysis, academic | Research institutes, Gov/Think tanks | 71 |
| `theme08` | 黑金实验风 | High-end launches, luxury tech narratives | Brand directors, Event planners | 84 |
| `theme09` | 深蓝杂志风 | Brand stories, interviews, corporate brochures | PR teams, Media editors | 111 |
| `theme10` | 金色指数风 | Financial data, investment reports, indices | Investors, Financial analysts | 95 |
| `theme11` | 高能增长风 | Growth reviews, business plans, roadshows | Entrepreneurs, Sales teams | 87 |
| `theme12` | 声波霓虹风 | Entertainment, trendy events, live content | Event planners, Lifestyle brands | 86 |

**Sources:** [skills/dashi-ppt/project/src/components/themes/generated-metadata.js:2-121]()

---

## Metadata Architecture

The theme system relies on a tiered metadata structure. Each theme folder contains a local `metadata.js` file, which is aggregated into a global `generated-metadata.js` registry.

### Data Flow: Metadata Generation

The metadata is strictly generated and should not be edited manually. The source of truth resides in the theme component definitions and their associated configuration files.

Title: Theme Metadata Aggregation Pipeline
```mermaid
graph TD
    subgraph "Theme Source Space"
        T01["theme01/index.jsx"]
        T02["theme02/index.jsx"]
        TNN["themeNN/index.jsx"]
    end

    subgraph "Per-Theme Metadata"
        M01["theme01/metadata.js"]
        M02["theme02/metadata.js"]
        MNN["themeNN/metadata.js"]
    end

    subgraph "Global Registry"
        GM["generated-metadata.js"]
    end

    subgraph "Code Entity Space"
        GTP["GENERATED_THEME_PACKS"]
        GPG["GENERATED_THEME_PAGES"]
    end

    T01 -->|"npm run metadata:update"| M01
    T02 -->|"npm run metadata:update"| M02
    TNN -->|"npm run metadata:update"| MNN

    M01 & M02 & MNN --> GM
    GM --> GTP
    GM --> GPG
```
**Sources:** [skills/dashi-ppt/project/src/components/themes/theme01/metadata.js:1-1]() | [skills/dashi-ppt/project/src/components/themes/generated-metadata.js:1-124]()

---

## Per-Theme Metadata Structure

Each `metadata.js` file (e.g., `theme01/metadata.js`) exports two primary constants: `theme` and `pages`.

### 1. The `theme` Object
Defines the high-level identity of the theme pack.

| Field | Type | Description |
|:---|:---|:---|
| `key` | string | Internal ID (e.g., `theme01`). |
| `displayName` | string | User-facing name. |
| `scenario` | string | Description of intended use cases. |
| `audience` | string | Description of target viewers. |
| `mode` | string | Either `replace` (replaces default styles) or `new` (adds to them). |

**Sources:** [skills/dashi-ppt/project/src/components/themes/theme01/metadata.js:3-11]()

### 2. The `pages` Array
Contains a list of all layouts available in that theme. Each entry includes:
- **Identification:** `key`, `themeKey`, `layout`.
- **Slot Mapping:** The `slot` field (e.g., `cover-editorial`, `cover-minimal`) identifies the logical role of the page. [skills/dashi-ppt/project/src/components/themes/theme01/metadata.js:12-20]()
- **Controls:** An array of interactive UI components (sliders, toggles, color pickers) that modify the page's appearance. [skills/dashi-ppt/project/src/components/themes/theme01/metadata.js:21-100]()
- **Default Props:** A complete `defaultProps` object that serves as the schema and initial state for the layout. [skills/dashi-ppt/project/src/components/themes/theme01/metadata.js:101-135]()

---

## Controls & Prop Contracts

The `controls` array in the metadata defines how an AI agent or user can interact with the slide. These controls are mapped to `defaultProps`.

### Control Types and Mapping
The system supports several control types that dictate the `prop-contract`:

- **number / slider:** Used for counts (e.g., `metaCount`, `chipCount`). [skills/dashi-ppt/project/src/components/themes/theme01/metadata.js:23-45]()
- **boolean / toggle:** Used for visibility (e.g., `showLead`, `showBokeh`). [skills/dashi-ppt/project/src/components/themes/theme01/metadata.js:46-62]()
- **color:** Provides a palette of `options` for themed elements. [skills/dashi-ppt/project/src/components/themes/theme01/metadata.js:63-91]()
- **enum / select / segment:** Provides discrete choices for layouts or color schemes. [skills/dashi-ppt/project/src/components/themes/theme02/metadata.js:23-43]()

Title: Prop Mapping from Metadata to Runtime
```mermaid
graph LR
    subgraph "Metadata Entity"
        C["controls[i]"]
        PK["publicKey"]
        DEF["default"]
    end

    subgraph "Runtime Entity"
        DP["defaultProps"]
        P["Slide Prop"]
    end

    PK -->|"identifies"| P
    DEF -->|"initializes"| DP
    DP -->|"merged with goal.json"| P
```
**Sources:** [skills/dashi-ppt/project/src/components/themes/theme01/metadata.js:133-145]() | [skills/dashi-ppt/project/src/components/themes/theme01/metadata.js:213-247]()

---

## The Global Registry: `generated-metadata.js`

The `GENERATED_THEME_PACKS` and `GENERATED_THEME_PAGES` constants in `generated-metadata.js` are the runtime consumption points for the layout registry.

### Layout Discovery
When the system needs to select a layout (via `layout:query`), it iterates through `GENERATED_THEME_PAGES`. It filters by:
1. `themeKey`: Matching the requested theme.
2. `slot`: Matching the intended content role (e.g., `cover`, `content`, `chart`).

### Prop Validation
The `defaultProps` found in the metadata are used by the `prop-contract-core.mjs` to determine which fields are "Content" (written by the agent) vs "Controls" (visual settings).

**Sources:** [skills/dashi-ppt/project/src/components/themes/generated-metadata.js:1-124]() | [skills/dashi-ppt/project/src/components/themes/theme01/metadata.js:213-247]()

---

# Page: Layout Manifest & Layout Query

# Layout Manifest & Layout Query

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dashi-ppt/SKILL.md](skills/dashi-ppt/SKILL.md)
- [skills/dashi-ppt/project/layout-manifest.json](skills/dashi-ppt/project/layout-manifest.json)
- [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs](skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs)

</details>



The layout system in Dashi PPT provides a structured registry of all available slide templates across 12 visual themes. It enables AI agents to programmatically query, inspect, and select layouts based on semantic roles, media requirements, and structural constraints.

## Layout Manifest Registry

The `layout-manifest.json` acts as the central database for the entire skill. It catalogs every slide component (layout) and its associated metadata, including supported controls, array bindings, and visual labels.

### Structure of layout-manifest.json
The manifest is divided into two primary sections:
1.  **countArrayBindings**: A global mapping of control keys (e.g., `itemCount`) to the data arrays they govern (e.g., `items`, `stats`) [[project/layout-manifest.json:3-90]]().
2.  **layouts**: A dictionary keyed by unique layout IDs (e.g., `theme01_page001`). Each entry contains:
    *   `themePack`: The parent theme (e.g., `theme01`) [[project/layout-manifest.json:94-94]]().
    *   `controls`: UI controls available for the layout, including types like `range`, `toggle`, and `select` [[project/layout-manifest.json:99-176]]().
    *   `countBindings`: Specific logic linking range controls to array visibility [[project/layout-manifest.json:177-198]]().
    *   `slot`: A semantic identifier for the layout's visual role (e.g., `cover-editorial`) [[project/layout-manifest.json:97-97]]().

### Data Flow: Manifest to Agent
The manifest is consumed by CLI tools that filter and transform this data into formats the AI agent can use to build a `goal.json` specification.

**Sources:** `[project/layout-manifest.json:1-306]()`, `[skills/dashi-ppt/SKILL.md:75-77]()`

## Layout Querying (layout:query)

The `layout:query` command (implemented in `layout-query.mjs`) is the primary interface for selecting slide templates. It matches natural language intent (roles) against the manifest's metadata.

### Selection Logic
The query engine filters candidate pages based on:
*   **Theme**: Restricts results to a specific `themePack` [[skills/dashi-ppt/SKILL.md:75-75]]().
*   **Role/Keywords**: Uses `ROLE_KEYWORDS` to map high-level intents (e.g., `data`, `process`, `team`) to specific layout slots [[scripts/workflow/inspect-fillplan.mjs:57-81]]().
*   **Media Intent**: Filters layouts based on the presence of media slots or specific image requirements (`--needs-media`, `--planned-images`) [[skills/dashi-ppt/SKILL.md:75-75]]().

### The randomSeed Mechanism
To ensure reproducible deck generation while maintaining variety, the system uses a `randomSeed`.
*   **Format**: Typically `<theme>-<date>-<3-random-chars>` [[skills/dashi-ppt/SKILL.md:112-112]]().
*   **Function**: The seed ensures that if an agent runs the same query twice, it receives the same "randomized" order of candidate layouts, allowing for stable iterative editing [[skills/dashi-ppt/SKILL.md:75-75]]().

### Query Entity Map
The following diagram illustrates how natural language intents are mapped to code entities during a query.

**Natural Language to Layout Query Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Intent["'I need a data chart'"]
        ThemeReq["'Use Blue Magazine style'"]
    end

    subgraph "Code Entity Space (layout-query.mjs)"
        QueryEngine["layout:query CLI"]
        RoleMap["ROLE_KEYWORDS['data']"]
        Manifest["layout-manifest.json"]
    end

    Intent -->|"role: 'data'"| QueryEngine
    ThemeReq -->|"--theme 'theme09'"| QueryEngine
    QueryEngine --> RoleMap
    RoleMap -->|"Matches 'metric', 'chart', etc."| Manifest
    Manifest -->|"Returns theme09_page024"| Result["Candidate Layouts"]
```
**Sources:** `[skills/dashi-ppt/SKILL.md:75-77]()`, `[scripts/workflow/inspect-fillplan.mjs:57-81]()`

## Layout Inspection (inspect:layout)

Once a layout is selected, the agent calls `inspect:layout` to understand the "Prop Contract"—the exact schema of data the layout accepts.

### Inspection Output
The `inspectLayout` function generates a comprehensive report including:
*   **Prop Shapes**: The nested structure of the `props` object (e.g., whether `items` is an array of strings or objects) [[scripts/workflow/inspect-fillplan.mjs:85-104]]().
*   **Fill Plan**: Detailed character budgets (`maxChars`) for text fields and visibility constraints for arrays [[scripts/workflow/inspect-fillplan.mjs:158-175]]().
*   **Media Slots**: Identifies which fields can accept images or videos and their required aspect ratios [[scripts/workflow/inspect-fillplan.mjs:167-167]]().
*   **Decorative Keys**: Fields that are purely visual and should not be populated with content [[scripts/workflow/inspect-fillplan.mjs:168-168]]().

### Contract Enforcement
The inspection ensures that agents do not attempt to write to `contentLocked` pages or use prohibited HTML tags like `<span>` [[skills/dashi-ppt/SKILL.md:80-80, 91-91]]().

**Layout Inspection Flow**
```mermaid
graph LR
    subgraph "Agent Workflow"
        Goal["goal.json"]
        Select["Selected: theme01_page005"]
    end

    subgraph "Inspection Logic (inspect-fillplan.mjs)"
        Contract["Prop Contract Core"]
        Budgets["getCopyBudgets()"]
        Media["getMediaSlots()"]
    end

    Select -->|"inspect:layout"| Contract
    Contract --> Budgets
    Contract --> Media
    Budgets -->|"propShapes + fillPlan"| Goal
    Media -->|"mediaSlots"| Goal
```

**Sources:** `[scripts/workflow/inspect-fillplan.mjs:1-175]()`, `[skills/dashi-ppt/SKILL.md:76-80, 89-91]()`

## Summary Table: Query vs. Inspection

| Feature | `layout:query` | `inspect:layout` |
| :--- | :--- | :--- |
| **Primary Goal** | Discovery of candidate pages | Structural understanding of one page |
| **Input** | Theme, Role, Media Needs, Seed | Specific Layout ID |
| **Key Output** | List of Layout IDs | `propShapes`, `fillPlan`, `mediaSlots` |
| **Constraint Logic** | `ROLE_KEYWORDS` matching | `copy-contract.mjs` character limits |
| **Reproducibility** | Driven by `randomSeed` | Deterministic based on component code |

**Sources:** `[skills/dashi-ppt/SKILL.md:75-78]()`, `[scripts/workflow/inspect-fillplan.mjs:57-175]()`

---

# Page: Theme Runtime Build System

# Theme Runtime Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dashi-ppt/project/dist/theme-runtime/imported-theme-runtime.theme01.js](skills/dashi-ppt/project/dist/theme-runtime/imported-theme-runtime.theme01.js)
- [skills/dashi-ppt/project/dist/theme-runtime/theme01.module.mjs](skills/dashi-ppt/project/dist/theme-runtime/theme01.module.mjs)
- [skills/dashi-ppt/project/dist/theme-runtime/theme04.module.mjs](skills/dashi-ppt/project/dist/theme-runtime/theme04.module.mjs)
- [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx](skills/dashi-ppt/project/src/components/themes/client-runtime.jsx)

</details>



The **Theme Runtime Build System** is responsible for transforming React-based theme source code into optimized, portable assets used for deck rendering and client-side hydration. It produces two primary artifacts for each of the 12 themes: ESM modules for server-side/static rendering and IIFE bundles for the browser-based preview and editing environment.

## Overview of Artifacts

The build system targets the `skills/dashi-ppt/project/dist/theme-runtime/` directory, generating files following the `themeNN` naming convention.

| Artifact Type | Filename Pattern | Format | Purpose |
|:---|:---|:---|:---|
| **ESM Module** | `themeNN.module.mjs` | ESM | Used by `renderDeck.jsx` during the static HTML generation phase. |
| **Client Bundle** | `imported-theme-runtime.themeNN.js` | IIFE | Injected into the browser to power the live preview, slide editing, and hydration. |

Sources: [skills/dashi-ppt/project/dist/theme-runtime/theme01.module.mjs:1-5](), [skills/dashi-ppt/project/dist/theme-runtime/imported-theme-runtime.theme01.js:1-5]()

## Build Pipeline Implementation

The system uses `esbuild` to bundle the React components. The build process ensures that shared dependencies (like `react`) are handled correctly depending on the target environment.

### ESM Module Generation (`themeNN.module.mjs`)
These modules are generated to be imported by the Node.js rendering pipeline. They contain the theme's layout components, default props, and metadata.
- **Dependency Handling**: React is treated as an external dependency to avoid duplication in the final deck bundle.
- **Optimization**: Components are minified and transpiled to support modern ESM environments.

### Client-Side IIFE (`imported-theme-runtime.themeNN.js`)
The client-side bundle is a self-contained Immediately Invoked Function Expression (IIFE). It encapsulates the entire React runtime and theme logic into a single global variable (e.g., `DeckJsxRuntime`).
- **Self-Contained**: Unlike the ESM version, this bundle often includes a localized version of the React runtime to ensure stability within the preview iframe [skills/dashi-ppt/project/dist/theme-runtime/imported-theme-runtime.theme01.js:1-10]().
- **Hydration**: It provides the `runtimePages` registry used by `client-runtime.jsx` to mount components into the DOM [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:15-22]().

## Data Flow: Build to Render

The following diagram illustrates how the build system connects the source components to the final rendered deck.

**Theme Build and Linking Flow**

```mermaid
graph TD
    subgraph "Source Space"
        SRC["Theme React Components<br/>(theme01/index.jsx, etc.)"]
    end

    subgraph "Build System (esbuild)"
        ESM_B["Build ESM Module"]
        IIFE_B["Build IIFE Bundle"]
    end

    subgraph "Distribution Space (dist/theme-runtime/)"
        MOD["themeNN.module.mjs"]
        IIFE["imported-theme-runtime.themeNN.js"]
    end

    subgraph "Execution: renderDeck.jsx"
        REG["@dashi/theme-registry"]
        HTML["Static HTML Output"]
    end

    subgraph "Execution: client-runtime.jsx"
        HYD["Browser Hydration"]
        EDT["Live Editing Console"]
    end

    SRC --> ESM_B
    SRC --> IIFE_B
    ESM_B --> MOD
    IIFE_B --> IIFE
    MOD --> REG
    REG --> HTML
    IIFE --> HYD
    HYD --> EDT
```

Sources: [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:13-22](), [skills/dashi-ppt/project/dist/theme-runtime/theme01.module.mjs:1-10]()

## Client-Side Runtime Linking

The `client-runtime.jsx` acts as the bridge between the prebuilt IIFE bundles and the browser DOM. It utilizes the `runtimePages` array exported by the theme registry.

### Key Runtime Functions
- **`getRootApi(root)`**: Manages `react-dom/client` roots, ensuring each slide has a persistent root for updates [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:34-41]().
- **`renderSlide(slide, options)`**: The primary entry point for rendering a specific slide. It looks up the layout in `entriesByKey` (derived from `runtimePages`) and performs a `flushSync` render [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:22-22](), [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:320-350]().
- **`withDeckPageProps`**: Injects dynamic page numbering (e.g., "01 / 12") into the component props at render time [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:76-92]().

**Runtime Entity Relationship**

```mermaid
classDiagram
    class "client-runtime.jsx" {
        +Map entriesByKey
        +WeakMap mountedRoots
        +renderSlide(slide, options)
        +getRootApi(root)
    }
    class "themeNN.module.mjs" {
        +Object defaultProps
        +Function controls
        +Component Layout
    }
    class "ThemeRegistry" {
        +Array runtimePages
        +wrapThemeImageProviders()
    }

    "client-runtime.jsx" --> "ThemeRegistry" : imports @dashi/theme-registry
    "ThemeRegistry" o-- "themeNN.module.mjs" : aggregates
    "client-runtime.jsx" ..> "themeNN.module.mjs" : invokes Layout
```

Sources: [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:15-22](), [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:34-41](), [skills/dashi-ppt/project/src/components/themes/client-runtime.jsx:320-330]()

## Asset Transformation logic

The build system also embeds specific transformation logic within the bundles to handle localized strings and prop mapping. For example, `theme01.module.mjs` contains a large mapping object `Qs` for translating technical prop keys into Chinese display labels for the UI [skills/dashi-ppt/project/dist/theme-runtime/theme01.module.mjs:1-10]().

It also includes normalization functions like `ep(o, e)` and `tp(o)` which map internal property names (e.g., `dealCount`) to public-facing contract names (e.g., `exampleCount`) [skills/dashi-ppt/project/dist/theme-runtime/theme01.module.mjs:12-35](). This ensures that while the React components use internal naming, the AI agent and the user-facing editor see consistent, human-readable terms.

Sources: [skills/dashi-ppt/project/dist/theme-runtime/theme01.module.mjs:1-35](), [skills/dashi-ppt/project/dist/theme-runtime/theme04.module.mjs:1-30]()

---

# Page: Prop Contracts & Validation

# Prop Contracts & Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs](skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs)
- [skills/dashi-ppt/project/scripts/write-safe-props.mjs](skills/dashi-ppt/project/scripts/write-safe-props.mjs)
- [skills/dashi-ppt/project/src/prop-contract-core.mjs](skills/dashi-ppt/project/src/prop-contract-core.mjs)

</details>



The Prop Contract system is the governance layer that mediates between the LLM (Agent) and the React-based slide components. It ensures that any data written into `goal.json` adheres to the structural, numeric, and content constraints defined by the theme layouts. This system prevents the agent from "hallucinating" non-existent props or exceeding the visual capacity of a slide.

### Relationship Between Natural Language & Code Entities

The following diagram illustrates how the abstract "Prop Contract" bridges the gap between the Agent's natural language intent and the concrete code entities that enforce validation.

**Prop Contract Mediation Flow**
```mermaid
graph TD
  subgraph "Natural Language Space (Agent)"
    A["Agent Intent (JSON)"]
    B["Fill Plan (Instructions)"]
  end

  subgraph "Code Entity Space (System)"
    C["createContract"]
    D["defaultProps"]
    E["controls"]
    F["validateGoalSpec"]
    G["normalizeSlidePropsForContract"]
  end

  A -->|Validated by| F
  B -->|Derived from| C
  C -->|Reads| D
  C -->|Reads| E
  F -->|Invokes| G
  G -->|Matches against| C
```
**Sources:** [skills/dashi-ppt/project/src/prop-contract-core.mjs:45-75](), [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:22-29]()

---

## 4.1 Prop Contract Core
The core module defines the schema of a "Contract." A contract is derived from a layout's `defaultProps` and its `controls` (interactive GUI elements defined in the theme). It establishes rules for:
*   **Array Bindings**: Mapping count variables (e.g., `itemCount`) to data arrays (e.g., `items[]`) using `COUNT_ARRAY_BINDINGS` [skills/dashi-ppt/project/src/prop-contract-core.mjs:15-41]().
*   **Content Identification**: Distinguishing between content fields (text/media) and non-content fields (styles/IDs) via `NON_CONTENT_FIELD_PATTERN` [skills/dashi-ppt/project/src/prop-contract-core.mjs:11-11]().
*   **Media Detection**: Identifying media-related keys using `MEDIA_ARRAY_KEYS` [skills/dashi-ppt/project/src/prop-contract-core.mjs:9-9]().

For details, see [Prop Contract Core](#4.1).

**Sources:** [skills/dashi-ppt/project/src/prop-contract-core.mjs:1-136]()

---

## 4.2 Copy Budgets & Fill Plan
Before an agent writes content, the system generates a **Fill Plan**. This plan calculates "Copy Budgets"—character limits based on the visual layout's design.
*   **Copy Key Roots**: The system identifies which top-level props are "fillable" by filtering out decorative or control-only keys [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:32-51]().
*   **Visual-Width Folding**: The logic accounts for CJK characters and visual density to provide the agent with a realistic `charLength` budget [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:22-29]().
*   **Path Expansion**: Complex nested objects (e.g., `copy.points[].t`) are flattened into paths that the agent can target directly [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:55-110]().

For details, see [Copy Budgets & Fill Plan](#4.2).

**Sources:** [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:22-110]()

---

## 4.3 Goal Spec & Props Validation
Validation occurs at multiple stages to ensure the integrity of the deck.
*   **Structural Validation**: `validate-goal-spec.mjs` checks for layout existence, media usage, and allowed HTML tags [skills/dashi-ppt/project/scripts/write-safe-props.mjs:105-117]().
*   **Normalization**: `write-safe-props.mjs` acts as a "safe-write" utility. It can salvage slides by stripping invalid fields while keeping valid ones, or even switch a layout if the agent provides more media items than the current layout can hold [skills/dashi-ppt/project/scripts/write-safe-props.mjs:154-174]().
*   **Runtime Enforcement**: `normalizeSlidePropsForContract` is used during rendering to throw errors if the final props violate the contract's numeric bounds or types [skills/dashi-ppt/project/src/prop-contract-core.mjs:77-135]().

For details, see [Goal Spec & Props Validation](#4.3).

**Sources:** [skills/dashi-ppt/project/scripts/write-safe-props.mjs:37-131](), [skills/dashi-ppt/project/src/prop-contract-core.mjs:77-135]()

---

### System Entity Mapping

This table maps internal system concepts to the code entities that implement them.

| System Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Contract Generator** | `createContract` | Analyzes a React component to produce a JSON contract. |
| **Property Normalizer** | `normalizeSlidePropsForContract` | Coerces agent output into the format expected by React components. |
| **Budget Calculator** | `getCopyBudgets` | Determines how many characters an agent can fit into a text field. |
| **Media Slot Resolver** | `getPreferredMediaSlot` | Finds a layout that matches the agent's provided image/video count. |
| **Safe Writer** | `write-safe-props.mjs` | CLI entry point for validating and saving `goal.json`. |

**Sources:** [skills/dashi-ppt/project/src/prop-contract-core.mjs:145-149](), [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:22-29](), [skills/dashi-ppt/project/scripts/write-safe-props.mjs:71-81]()

---

# Page: Prop Contract Core

# Prop Contract Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dashi-ppt/project/src/components/themes/decorative-overrides.mjs](skills/dashi-ppt/project/src/components/themes/decorative-overrides.mjs)
- [skills/dashi-ppt/project/src/prop-contract-core.mjs](skills/dashi-ppt/project/src/prop-contract-core.mjs)

</details>



The Prop Contract system is the governing layer that defines the interface between the AI agent and the slide components. It ensures that the unstructured "Natural Language Space" of the agent's intent is correctly mapped to the strict "Code Entity Space" of React component props. The `prop-contract-core.mjs` module is the central engine for deriving, validating, and serializing these contracts.

## 1. Overview and Purpose

The primary role of `prop-contract-core.mjs` is to transform a theme page's `defaultProps` and `controls` into a machine-readable **Contract**. This contract tells the agent:
1. Which fields are content (text/media) vs. decorative/functional.
2. How numeric "count" controls (e.g., `itemCount`) relate to data arrays (e.g., `items[]`).
3. The valid ranges and constraints for every property.

### Key Module Constants
- **`COUNT_ARRAY_BINDINGS`**: A mapping of standard numeric prop names to the array props they control. For example, `stepCount` is bound to the `steps` array [skills/dashi-ppt/project/src/prop-contract-core.mjs:15-41]().
- **`MEDIA_ARRAY_KEYS`**: A list of property names identified as media collections (e.g., `images`, `photos`, `logos`) [skills/dashi-ppt/project/src/prop-contract-core.mjs:9-9]().
- **`NON_CONTENT_FIELD_PATTERN`**: A regex used to exclude technical or stylistic props (like `id`, `layout`, `theme`, `align`) from being treated as editable copy by the agent [skills/dashi-ppt/project/src/prop-contract-core.mjs:11-11]().

**Sources:** [skills/dashi-ppt/project/src/prop-contract-core.mjs:1-41]()

---

## 2. Data Flow: From Component to Contract

The contract generation process extracts metadata from React components. Every theme page exports a `page` object containing `defaultProps` and a `controls` array.

### Contract Derivation Logic
The `createContract` function performs the following steps:
1. **Normalization**: Invokes `normalizeControls` to ensure all control definitions follow a standard schema [skills/dashi-ppt/project/src/prop-contract-core.mjs:147-147]().
2. **Binding Inference**: Matches numeric controls to arrays using `COUNT_ARRAY_BINDINGS` or by inferring relationships based on key naming (e.g., `items` -> `itemCount`) [skills/dashi-ppt/project/src/prop-contract-core.mjs:151-158]().
3. **Clamping**: Adjusts `min` and `max` limits based on the actual length of arrays provided in `defaultProps` [skills/dashi-ppt/project/src/prop-contract-core.mjs:147-148]().

### Diagram: Contract Extraction Flow
This diagram shows how the system bridges the **React Component Definitions** to the **Contract State** used by the agent.

```mermaid
graph TD
    subgraph "Code Entity Space (Theme Components)"
        P["page.defaultProps"]
        C["page.controls"]
    end

    subgraph "prop-contract-core.mjs Logic"
        CC["createContract()"]
        IB["inferCountArrayBindings()"]
        NC["normalizeControls()"]
    end

    subgraph "Contract Core Entities"
        Contract["Layout Contract Object"]
        CB["countBindings"]
        PS["propShapes"]
    end

    P --> CC
    C --> NC
    NC --> CC
    CC --> IB
    IB --> CB
    CC --> PS
    CB --> Contract
    PS --> Contract
```
**Sources:** [skills/dashi-ppt/project/src/prop-contract-core.mjs:145-170]()

---

## 3. Key Functions

### `createLayoutContracts(pages)`
Iterates through a list of page objects to generate a `Map` where keys are layout IDs and values are their respective contracts [skills/dashi-ppt/project/src/prop-contract-core.mjs:45-47]().

### `createLazyLayoutContracts(pages)`
A performance-optimized version of the above. It returns a proxy-like object that only computes the contract for a specific layout when it is actually requested via `.get(key)`. This prevents the CLI from incurring the overhead of building hundreds of contracts when only one slide is being inspected [skills/dashi-ppt/project/src/prop-contract-core.mjs:50-75]().

### `normalizeSlidePropsForContract(layout, props, contract)`
This is the runtime validation engine. It takes raw props (often authored by an AI agent) and:
1. **Resolves Aliases**: Maps public-facing names to internal component props [skills/dashi-ppt/project/src/prop-contract-core.mjs:78-78]().
2. **Synchronizes Counts**: If an agent provides an array of 5 items but forgets to set `itemCount: 5`, this function derives the count from the array length [skills/dashi-ppt/project/src/prop-contract-core.mjs:80-80]().
3. **Validates Ranges**: Ensures numeric values fall within the `min`/`max` bounds defined in the contract [skills/dashi-ppt/project/src/prop-contract-core.mjs:125-128]().
4. **Throws on Mismatch**: If the props violate the structural contract, it throws an error to prevent rendering a broken slide [skills/dashi-ppt/project/src/prop-contract-core.mjs:131-133]().

**Sources:** [skills/dashi-ppt/project/src/prop-contract-core.mjs:45-135]()

---

## 4. Property Classification

The system uses specific patterns to distinguish between content the agent should write and technical parameters it should leave alone or use only for configuration.

| Category | Patterns / Logic | Usage in Contract |
| :--- | :--- | :--- |
| **Non-Content Fields** | `NON_CONTENT_FIELD_PATTERN` (e.g., `id`, `type`, `variant`) | Excluded from the "copy" requirements for the agent [skills/dashi-ppt/project/src/prop-contract-core.mjs:11-11](). |
| **Visual Containers** | `VISUAL_CONTAINER_FIELD_PATTERN` (e.g., `pos`, `layout`, `swatch`) | Identified as structural layout properties [skills/dashi-ppt/project/src/prop-contract-core.mjs:12-12](). |
| **Visual Numbers** | `VISUAL_NUMBER_FIELD_PATTERN` (e.g., `x`, `y`, `w`, `opacity`) | Treated as coordinate or styling math, not data counts [skills/dashi-ppt/project/src/prop-contract-core.mjs:13-13](). |
| **Decorative Slots** | `DECORATIVE_SLOTS` (from `decorative-overrides.mjs`) | Hardcoded list of keys that look like content but are purely aesthetic (e.g., background flourishes) [skills/dashi-ppt/project/src/components/themes/decorative-overrides.mjs:1-10](). |

### Diagram: Prop Normalization and Validation
This diagram illustrates how `normalizeSlidePropsForContract` acts as a gatekeeper between the **Agent Output** and the **Render Pipeline**.

```mermaid
sequenceDiagram
    participant Agent as "AI Agent (goal.json)"
    participant Core as "normalizeSlidePropsForContract"
    participant Alias as "resolvePublicPropAliases"
    participant Count as "deriveAuthoredCounts"
    participant Render as "renderDeck.jsx"

    Agent->>Core: raw props (e.g. { items: [...] })
    Core->>Alias: Resolve Aliases
    Alias-->>Core: Internal Prop Keys
    Core->>Count: Sync counts with array lengths
    Count-->>Core: Updated itemCount/stepCount
    Note over Core: Validate against contract.min/max
    alt Validation Fails
        Core-->>Agent: Throw Error (Slide props mismatch)
    else Validation Passes
        Core->>Render: Cleaned & Normalized Props
    end
```
**Sources:** [skills/dashi-ppt/project/src/prop-contract-core.mjs:77-135](), [skills/dashi-ppt/project/src/control-naming.mjs:1-6]()

---

## 5. Media and Array Handling

### Media Array Detection
The contract identifies media-heavy slots using `MEDIA_ARRAY_KEYS`. If a property name matches this list, the system flags it as a `mediaSlot`, allowing the `media:stage` pipeline to prioritize these fields for image processing [skills/dashi-ppt/project/src/prop-contract-core.mjs:9-9]().

### Count Binding Enforcement
The `COUNT_ARRAY_BINDINGS` object is the source of truth for structural integrity. If a layout has `barCount`, the contract ensures that the `bars` array length is synchronized with this value during normalization. This prevents "ghost items" (data without a visible slot) or "empty slots" (slots without data) [skills/dashi-ppt/project/src/prop-contract-core.mjs:15-41]().

**Sources:** [skills/dashi-ppt/project/src/prop-contract-core.mjs:9-41](), [skills/dashi-ppt/project/src/prop-contract-core.mjs:93-127]()

---

# Page: Copy Budgets & Fill Plan

# Copy Budgets & Fill Plan

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs](skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs)
- [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs](skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs)

</details>



This page details the technical implementation of character budget calculation and fill-plan assembly. These systems ensure that AI agents receive precise constraints on text length and structure, preventing visual overflow and ensuring content fits the layout's design intent.

## Overview of the Copy System

The system distinguishes between "Natural Language Space" (where the agent writes content) and "Code Entity Space" (where the React components consume props). The bridge between these is the **Fill Plan**, which provides a schema of fillable fields, their expected types, and their visual constraints.

### Key Responsibilities
*   **Character Budgeting**: Calculating `charLength` and `visualWidth` based on default values and font characteristics.
*   **Path Expansion**: Flattening complex nested prop structures (e.g., `copy.points[].t`) into predictable paths for the agent.
*   **Prop Shaping**: Generating a template object (`propShapes`) that defines the expected data structure for a layout.
*   **Role Identification**: Mapping fields to semantic roles like `title`, `eyebrow`, or `metric` to guide the agent's writing style.

Sources: `[skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:1-30]()`, `[skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:1-55]()`

---

## Copy Budgets & Character Constraints

The `copy-contract.mjs` module is responsible for analyzing a layout's `defaultProps` to determine how much text can safely fit in each field.

### Budget Calculation Logic
The function `getCopyBudgets` iterates through the prop tree and computes constraints for every fillable leaf node.

1.  **Visual Width Folding**: The system distinguishes between raw character count and visual width. For example, CJK characters typically occupy more visual space than Latin characters.
2.  **Default Value Analysis**: The budget is often derived from the length of the placeholder text provided in the theme's `defaultProps`.
3.  **Role-Based Buffers**: Certain fields (like `title`) may have more generous buffers than tight UI elements (like `labels`).

### Key Functions
*   `getCopyKeyRoots`: Identifies top-level keys in `defaultProps` that contain fillable text, excluding decorative elements and control-only keys [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:32-51]().
*   `expandCopyKeys`: Flattens nested objects and arrays into dot-notated paths (e.g., `items[].label`) [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:55-59]().
*   `isFillableCopyLeaf`: Determines if a specific value is intended to be overwritten by the agent (e.g., excluding technical IDs or color strings) [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:189-205]().

### Visual Mapping: Natural Language to Code Entities

The following diagram shows how user-perceived "text fields" are mapped to code-level paths and budgets.

**Text Budget Mapping Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Slide Title"]
        B["Bullet Point"]
        C["Statistic Label"]
    end

    subgraph "Code Entity Space (copy-contract.mjs)"
        A -->|maps to| D["copy.title"]
        B -->|maps to| E["copy.points[].t"]
        C -->|maps to| F["items[].label"]
        
        D --> G["getCopyBudgets()"]
        E --> G
        F --> G
        
        G --> H["charLength: 20"]
        G --> I["visualWidth: 40"]
    end

    subgraph "Output (Fill Plan)"
        H --> J["fillPlan.copy_title"]
        I --> J
    end
```
Sources: `[skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:22-51]()`, `[skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:170-185]()`

---

## The Fill Plan Assembly

The `inspect-fillplan.mjs` module assembles the final "contract" consumed by the AI agent. This contract includes the `fillPlan` (the "how-to-fill" instructions) and `propShapes` (the "what-it-looks-like" schema).

### Component Data Flow
The `inspectLayout` function is the primary entry point for generating these artifacts.

| Data Entity | Function / Source | Description |
| :--- | :--- | :--- |
| `copyKeyRoots` | `getCopyKeyRoots` | Top-level entry points for text content. |
| `copyKeys` | `expandCopyKeys` | All flattened paths that accept text. |
| `copyBudgets` | `getCopyBudgets` | The character limits for every path in `copyKeys`. |
| `propShapes` | `buildFillablePropShapes` | A skeleton object representing the required JSON structure. |
| `fillPlan` | `buildFillPlan` | A human-readable list of fields with roles and budgets. |

### Semantic Role Mapping
The agent uses `ROLE_KEYWORDS` to understand the intent of a layout. Fields are tagged with roles like `data`, `report`, `comparison`, or `process` based on their path names and default values [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:57-81]().

### Data Flow: inspectLayout to Agent
```mermaid
sequenceDiagram
    participant R as theme-registry.mjs
    participant C as copy-contract.mjs
    participant I as inspect-fillplan.mjs
    participant A as AI Agent

    I->>R: getLayoutRecord(layout)
    R-->>I: record (defaultProps, controls)
    I->>C: getCopyKeyRoots(defaultProps)
    C-->>I: roots[]
    I->>C: getCopyBudgets(defaultProps, roots)
    C-->>I: budgets{}
    I->>I: buildFillablePropShapes()
    I->>I: buildFillPlan()
    I-->>A: { fillPlan, propShapes, mediaSlots }
```
Sources: `[skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:158-190]()`, `[skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:22-29]()`

---

## Prop Shapes and Structural Validation

`propShapes` are crucial for agents using structured generation (like Claude's tool use or OpenAI's JSON mode).

### Building Shapes
The `buildFillablePropShapes` function [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:85-104]() creates a template:
1.  It iterates through `defaultProps`.
2.  For arrays, it identifies the "item shape" (e.g., an object with `t` and `label`).
3.  It produces a minimal JSON structure that the agent can fill, ensuring that required nested fields are not missed.

### Array Constraints
The system also extracts bounds for arrays (e.g., "this list must have between 2 and 6 items").
*   `explicitNumberBoundsForArrayKey`: Checks if the contract explicitly defines limits [skills/src/prop-contract-core.mjs:9]().
*   `numberBoundsForArrayItems`: Infers limits from the `defaultProps` sample size if not explicit [skills/src/prop-contract-core.mjs:18]().

Sources: `[skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:85-116]()`, `[skills/src/prop-contract-core.mjs:9-21]()`

---

## Implementation Details: Character Budgeting

The `getCopyBudgets` function performs a recursive walk of the `defaultProps` tree.

### Budget Heuristics
1.  **Empty/Null Handling**: If a field is null in `defaultProps` but part of a known content structure, it is assigned a default budget based on its role [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:95-102]().
2.  **Visual Width Logic**:
    *   CJK characters (Chinese, Japanese, Korean) are detected via regex `/[一-龥]/` [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:43-44]().
    *   The `visualWidth` is calculated to prevent line-breaking in fixed-width containers.
3.  **Media Captions**: Special logic in `getCopyKeyRoots` ensures that text fields inside media arrays (like photo captions) are preserved as fillable text, while the `src` or `url` fields are handled by the media staging system [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:39-46]().

Sources: `[skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:22-51]()`, `[skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:61-110]()`

---

# Page: Goal Spec & Props Validation

# Goal Spec & Props Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dashi-ppt/project/assets/template-swiss.html](skills/dashi-ppt/project/assets/template-swiss.html)
- [skills/dashi-ppt/project/assets/vendor/editable-pptx-browser.js](skills/dashi-ppt/project/assets/vendor/editable-pptx-browser.js)
- [skills/dashi-ppt/project/scripts/validate-goal-copy.mjs](skills/dashi-ppt/project/scripts/validate-goal-copy.mjs)
- [skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs](skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs)
- [skills/dashi-ppt/project/scripts/write-safe-props.mjs](skills/dashi-ppt/project/scripts/write-safe-props.mjs)

</details>



This page describes the validation and normalization layer that ensures `goal.json` specifications and slide properties adhere to the system's structural invariants, visual contracts, and safety requirements. This layer acts as a gatekeeper between the AI agent's creative output and the deterministic rendering pipeline.

## Overview of Validation Pipeline

The validation process is divided into three distinct phases: structural integrity of the `goal.json`, content safety/leak detection, and final deck invariant checks.

1.  **Goal Specification Validation**: Ensures the JSON structure, layout selections, and media usage comply with the theme's capabilities.
2.  **Copy & Placeholder Validation**: Detects "placeholder leaks" where AI agents fail to replace template text or include forbidden internal terms.
3.  **Swiss Deck Invariants**: Validates the final rendered HTML to ensure local assets are present and export-critical JavaScript functions are intact.
4.  **Safe Props Normalization**: A "salvage" layer that attempts to fix minor property errors (like media count mismatches) before failing the build.

### Data Flow: Spec to Validated Props

The following diagram illustrates how the `write-safe-props.mjs` utility bridges the gap between raw agent output and the validated state.

**Figure 1: Prop Normalization and Validation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Output (goal.json)"]
    end

    subgraph "Code Entity Space: Validation Logic"
        B["write-safe-props.mjs"]
        C["validate-goal-spec.mjs"]
        D["validate-goal-copy.mjs"]
        E["skill-workflow-utils.mjs"]
    end

    A --> B
    B --> E["normalizeProps()"]
    E --> C["validateGoalSpec()"]
    C --> F{"Valid?"}
    F -- "No: Try Salvage" --> G["salvageSlideProps()"]
    G --> H["stripKeys()"]
    H --> B
    F -- "Yes" --> I["validate-goal-copy.mjs"]
    I --> J["Final Validated goal.json"]
```
Sources: [scripts/write-safe-props.mjs:37-131](), [scripts/write-safe-props.mjs:177-189](), [scripts/validate-goal-spec.mjs:1-50]()

---

## Goal Specification Rules (`validate-goal-spec.mjs`)

This module enforces the "contract" of the `goal.json` file. It checks for:

*   **Layout Existence**: Every `layout` key must exist in the `layout-manifest.json` [scripts/validate-swiss-deck.mjs:131-141]().
*   **HTML Safety**: Validates that any HTML strings provided in props do not contain forbidden tags or broken boundaries [scripts/write-safe-props.mjs:102-103]().
*   **Cover Constraints**: Enforces that a deck should ideally start with a valid cover layout.
*   **Media Usage**: Ensures that media items (images/videos) provided in props match the `mediaSlots` defined for that specific layout [scripts/write-safe-props.mjs:7-15]().

Sources: [scripts/validate-goal-spec.mjs:1-100](), [scripts/write-safe-props.mjs:105-117]()

---

## Copy & Placeholder Detection (`validate-goal-copy.mjs`)

To ensure high-quality output, the system performs "leak detection" on the generated text. This prevents the final deck from containing template filler or internal AI instructions.

### Placeholder Leak Rules
The validator maintains a list of "Neutral Placeholders" and "Theme Terms" that should never appear in a finished deck unless specifically requested by the user.

| Category | Example Terms | Logic |
| :--- | :--- | :--- |
| **Neutral Placeholders** | `请输入文本`, `请输` | Always fails if found in visible text [scripts/validate-goal-copy.mjs:48-48](). |
| **Template Residuals** | `AI CAPITAL`, `SoundWave` | Fails if found unless the `goal.json` context explicitly mentions these brands [scripts/validate-goal-copy.mjs:71-104](). |
| **Unexpected Defaults** | `Key Metrics`, `End of Report` | Fails if present in HTML but absent from `goal.json` [scripts/validate-goal-copy.mjs:114-125](). |

### Implementation Detail: Visible Text Extraction
The script extracts text from the rendered HTML using `extractSlideText` and `extractVisibleDeckPropsText` to ensure it only validates what the user actually sees, ignoring hidden metadata [scripts/validate-goal-copy.mjs:170-188]().

Sources: [scripts/validate-goal-copy.mjs:48-130](), [scripts/validate-goal-copy.mjs:170-188]()

---

## Structural Invariants (`validate-swiss-deck.mjs`)

Once the deck is rendered into its "Swiss" HTML format, `validate-swiss-deck.mjs` performs a final audit of the output directory.

### Asset Integrity
The script crawls the HTML and the theme runtime (`imported-theme-runtime.js`) to collect all local asset references. It verifies that every referenced image, font, and script exists on disk [scripts/validate-swiss-deck.mjs:31-43]().

### Runtime Safety
It enforces specific architectural constraints to ensure the deck remains compatible with the export engine:
*   **Selector Isolation**: Prevents the use of descendant `.slide` selectors that might accidentally target nested theme components [scripts/validate-swiss-deck.mjs:150-152]().
*   **Export Pipeline Health**: Checks for the presence of `window.__exportDeckPdf` and ensures it uses the correct server-side screenshot API rather than the standard browser print flow [scripts/validate-swiss-deck.mjs:167-178]().
*   **Blob Lifecycle**: Ensures `downloadBlob` does not revoke URLs prematurely, which would break LAN-based downloads [scripts/validate-swiss-deck.mjs:154-161]().

Sources: [scripts/validate-swiss-deck.mjs:30-54](), [scripts/validate-swiss-deck.mjs:150-182]()

---

## Safe Props Normalization (`write-safe-props.mjs`)

This utility provides a "soft" failure mechanism. Instead of rejecting a slide for a single invalid property, it attempts to "salvage" the page.

### Layout Rescue & Salvage
If an agent provides too many media items for a chosen layout, `trySafeLayoutForSlide` searches the theme for a similar layout that *can* accommodate the count [scripts/write-safe-props.mjs:161-174](). If properties are invalid according to the contract, `salvageSlideProps` strips only the offending keys, allowing the rest of the slide content to render with defaults for the missing fields [scripts/write-safe-props.mjs:177-189]().

### Media Normalization
The script maps raw media sources into the `typedMediaItem` format (including aspect ratios and posters) and ensures they are assigned to the correct `writableProp` defined in the layout's `mediaSlots` [scripts/write-safe-props.mjs:70-96]().

**Figure 2: Media Slot Assignment Logic**
```mermaid
graph LR
    subgraph "Input"
        A["mediaInput (items)"]
    end

    subgraph "Logic: skill-workflow-utils.mjs"
        B["getPreferredMediaSlot()"]
        C["mediaSlotWriteKey()"]
    end

    subgraph "Result"
        D["props[writeKey]"]
        E["props[countKey]"]
    end

    A --> B
    B --> C
    C --> D
    B -- "count" --> E
```
Sources: [scripts/write-safe-props.mjs:70-96](), [scripts/skill-workflow-utils.mjs:1-15]()

---

## Summary of Validation Scripts

| Script | Purpose | Critical Check |
| :--- | :--- | :--- |
| `validate-goal-spec.mjs` | Schema & Contract | Does the layout exist and are the props shaped correctly? |
| `validate-goal-copy.mjs` | Content Quality | Are there "请输入文本" (Please input text) leftovers? |
| `validate-swiss-deck.mjs` | Build Integrity | Are all `assets/` files physically present in the output? |
| `write-safe-props.mjs` | Normalization | Can we fix the media count by switching layouts? |

Sources: [scripts/validate-goal-spec.mjs:1-20](), [scripts/validate-goal-copy.mjs:1-20](), [scripts/validate-swiss-deck.mjs:1-20](), [scripts/write-safe-props.mjs:1-35]()

---

# Page: Media Handling

# Media Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dashi-ppt/SKILL.md](skills/dashi-ppt/SKILL.md)
- [skills/dashi-ppt/project/src/components/themes/theme04/source/image-slot.js](skills/dashi-ppt/project/src/components/themes/theme04/source/image-slot.js)
- [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js](skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js)

</details>



The **Media Handling** system manages the lifecycle of visual assets—images and videos—from user provision or AI generation through to their final placement in a rendered deck. The system ensures that assets are optimized for the web, validated against theme constraints, and correctly referenced within the `goal.json` specification.

### High-Level Media Workflow

The process typically follows a three-stage pipeline:
1.  **Staging**: Local files are processed and moved into the deck's asset directory [skills/dashi-ppt/SKILL.md:105-105]().
2.  **Contract Resolution**: The agent queries `mediaSlots` to identify where a specific theme allows media placement [skills/dashi-ppt/SKILL.md:103-103]().
3.  **Runtime Rendering**: The deck's browser runtime uses specialized `<image-slot>` components to display media with support for cropping, reframing, and persistence [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:3-12]().

### System Component Mapping

The following diagram bridges the natural language intent (e.g., "Add this image") to the specific code entities that handle the request.

**Media Data Flow: Intent to Entity**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Use my logo.png'"]
        AIIntent["'Generate a tech background'"]
    end

    subgraph "CLI & Logic (Code Entity Space)"
        StageCLI["media:stage (stage-media.mjs)"]
        LayoutQuery["layout:query --needs-media"]
        InspectLayout["inspect:layout"]
    end

    subgraph "Filesystem & State"
        GoalJSON["goal.json (media paths)"]
        AssetDir["ppt/assets/"]
        Manifest[".stage-media-manifest.json"]
    end

    UserIntent -->|"node media:stage"| StageCLI
    AIIntent -->|"subagent workflow"| LayoutQuery
    StageCLI -->|"writes"| AssetDir
    StageCLI -->|"returns relative path"| GoalJSON
    LayoutQuery -->|"identifies slots"| InspectLayout
    InspectLayout -->|"validates presetProp"| GoalJSON
    AssetDir -->|"tracked by"| Manifest
```
**Sources:** [skills/dashi-ppt/SKILL.md:103-107](), [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:54-61]()

---

### 5.1 Media Staging (`media:stage`)

When a user provides local assets, the `media:stage` CLI tool is used to prepare them for the deck. This tool performs critical optimization and normalization tasks:
*   **Downscaling**: Raster images are resized (often using `sips` on macOS) to ensure performance without quality loss [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:147-150]().
*   **Video Processing**: Extracts posters/thumbnails using `ffmpeg` and ensures compatibility with browser-native video players [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:58-60]().
*   **Path Resolution**: It moves files into the `ppt/` subdirectory of the deck and returns a relative path that the agent can safely write into `goal.json` [skills/dashi-ppt/SKILL.md:103-105]().

For details, see [Media Staging (media:stage)](#5.1).

---

### 5.2 Media Slots & Image-Slot Components

The integration of media into slides is governed by the **Media Slots** contract. Themes define specific areas where media is permitted, identified by the `canPresetMedia` flag in the layout metadata [skills/dashi-ppt/SKILL.md:103-103]().

#### The `<image-slot>` Component
At the UI level, themes use a custom Web Component, `<image-slot>`, to handle the display and user interaction of media [skills/dashi-ppt/project/src/components/themes/theme04/source/image-slot.js:51-52]().

**Key Features:**
*   **Persistence**: User-driven changes (like dragging a new image into a slot) are saved to a `.image-slots.state.json` sidecar file [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:54-54]().
*   **Reframe Mode**: Supports `object-fit: cover` with interactive repositioning and scaling [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:28-33]().
*   **Format Support**: Handles PNG, JPEG, WebP, AVIF, and common video formats like MP4 and WebM [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:60-60]().

**Component Entity Relationship**
```mermaid
graph LR
    subgraph "Theme Component"
        Page["themeXX_pageNN.jsx"]
        Slot["image-slot.js"]
    end

    subgraph "State Management"
        StateFile[".image-slots.state.json"]
        LocalStorage["localStorage (Fallback)"]
    end

    Page -->|"instantiates"| Slot
    Slot -->|"reads/writes"| StateFile
    Slot -->|"backups to"| LocalStorage
    Slot -->|"renders"| HTMLMedia["img / video / canvas"]
```
**Sources:** [skills/dashi-ppt/project/src/components/themes/theme04/source/image-slot.js:54-55](), [skills/dashi-ppt/project/src/components/themes/theme04/source/image-slot.js:125-136]()

For details, see [Media Slots & Image-Slot Components](#5.2).

---

### 5.3 Image-Gen Parallel Workflow

When the agent needs to generate original visual content, it uses a parallel subagent workflow to maintain performance. 
*   **Concurrency**: If more than two images are required, multiple subagents are spawned to generate them simultaneously rather than sequentially [skills/dashi-ppt/SKILL.md:107-107]().
*   **Independence**: Each subagent is responsible for a single image to avoid "composite" or "collage" outputs [skills/dashi-ppt/SKILL.md:107-107]().
*   **Staging Integration**: Generated images are immediately passed to the staging workflow to be placed in the deck's local `ppt/assets` folder [skills/dashi-ppt/SKILL.md:105-105]().

**Sources:** [skills/dashi-ppt/SKILL.md:105-107]()

---

# Page: Media Staging (media:stage)

# Media Staging (media:stage)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dashi-ppt/SKILL.md](skills/dashi-ppt/SKILL.md)
- [skills/dashi-ppt/project/package.json](skills/dashi-ppt/project/package.json)

</details>



The Media Staging system is a CLI-driven pipeline designed to prepare user-provided or agent-generated raster images and videos for use within the Dashi PPT runtime. It handles directory resolution, format normalization, downscaling, and video poster extraction, ensuring that all media referenced in a `goal.json` is optimized and correctly pathed for the final deck.

## Overview and CLI Interface

The primary entry point for media processing is the `stage-media.mjs` script, which is exposed via the `npm run media:stage` command [[project/package.json:9-9]](). The script accepts a target output directory and a list of source media files.

### Execution Flow
1.  **Directory Resolution**: The script identifies the target deck directory (e.g., `output/my-deck/ppt`) and ensures the `assets/` subdirectory exists.
2.  **Normalization**: It iterates through provided file paths, resolving absolute paths and verifying file existence.
3.  **Processing**:
    *   **Raster Images**: Downscaled using system tools (like `sips` on macOS) to prevent excessively large deck sizes.
    *   **Videos**: Processed via `ffmpeg` to extract a "poster" frame for use as a placeholder in the UI.
4.  **Manifest Generation**: Writes a `.stage-media-manifest.json` file to track processed assets.
5.  **Path Resolution**: Returns a JSON object containing relative paths (prefixed with `ppt/`) which the AI agent then writes into the `goal.json` specification [[skills/dashi-ppt/SKILL.md:103-105]]().

### Data Flow: Natural Language to Code Entity Space

The following diagram illustrates how user-provided media files are transformed from raw filesystem paths into valid `goal.json` references through the staging script.

**Media Path Transformation Pipeline**
```mermaid
graph TD
    User["User/Agent Files"] -- "File Paths" --> CLI["scripts/stage-media.mjs"]
    CLI -- "mkdir -p" --> PPTDir["output/deck/ppt/assets/"]
    
    subgraph "Processing Engine"
        CLI -- "raster images" --> SIPS["sips (Downscale)"]
        CLI -- "video files" --> FF["ffmpeg (Poster Extract)"]
    end
    
    SIPS -- "Optimized File" --> PPTDir
    FF -- "Poster Image" --> PPTDir
    
    CLI -- "JSON Output" --> Agent["AI Agent"]
    Agent -- "Write 'ppt/assets/...' " --> Goal["goal.json"]
    
    Goal -- "Render" --> HTML["index.html"]
```
Sources: [[skills/dashi-ppt/SKILL.md:101-107]](), [[project/package.json:9-9]]()

## Implementation Details

### Directory and Asset Resolution
The script enforces a strict relative path structure. All media must reside within the `ppt/assets/` directory of the deck's output folder [[skills/dashi-ppt/SKILL.md:103-103]](). This ensures that the generated HTML deck remains portable and can be opened offline or moved without breaking asset links.

### Processing Logic
*   **Downscaling (sips)**: To maintain performance in the browser-based runtime, high-resolution images are downscaled. On macOS, the script utilizes the native `sips` utility.
*   **Video Poster Extraction (ffmpeg)**: When a video is staged, the system attempts to generate a `.jpg` poster frame using `ffmpeg`. This poster is used by the `image-slot.js` components in the theme runtime to provide a visual preview before the video is played.
*   **AVIF Normalization**: The staging process handles format conversion, specifically targeting AVIF files to ensure compatibility with standard browser environments [[skills/dashi-ppt/SKILL.md:105-105]]().

### The Media Manifest
The `.stage-media-manifest.json` serves as a registry of all assets successfully moved into the `ppt/` directory. It prevents redundant processing and allows the `validate:goal-spec` script to verify that every `mediaSlot` referenced in the `goal.json` actually exists on disk [[skills/dashi-ppt/SKILL.md:106-106]]().

## Code Entity Mapping

This diagram maps the conceptual "Media Staging" workflow to the specific files and script definitions within the codebase.

**Code Entity Map: Media Handling**
```mermaid
graph LR
    subgraph "CLI Layer"
        M_STAGE["scripts/stage-media.mjs"]
    end

    subgraph "Validation Layer"
        V_SPEC["scripts/validate-goal-spec.mjs"]
        V_COPY["scripts/validate-goal-copy.mjs"]
    end

    subgraph "Contract Layer"
        P_CORE["scripts/prop-contract-core.mjs"]
    end

    M_STAGE -- "Generates relative paths" --> V_SPEC
    P_CORE -- "Defines MEDIA_ARRAY_KEYS" --> V_SPEC
    V_SPEC -- "Verifies files in" --> ASSETS["ppt/assets/"]
```
Sources: [[project/package.json:9-12]](), [[skills/dashi-ppt/SKILL.md:103-106]]()

## Usage Rules for Agents

When using the `media:stage` CLI, agents must follow these constraints:
*   **Relative Paths Only**: The `goal.json` must only reference paths starting with `ppt/`. Absolute paths or `file://` URLs are strictly prohibited [[skills/dashi-ppt/SKILL.md:103-103]]().
*   **Single Use**: Each staged asset should ideally be used only once to avoid visual repetition unless explicitly requested by the user [[skills/dashi-ppt/SKILL.md:106-106]]().
*   **Slot Compatibility**: Media should only be written to slots where `canPresetMedia: true` is defined in the layout contract [[skills/dashi-ppt/SKILL.md:103-103]]().

| Action | Command / Entity | Output / Result |
| :--- | :--- | :--- |
| **Stage Files** | `npm run media:stage -- <dir> <files...>` | Optimized files in `ppt/assets/` + JSON paths |
| **Verify Goal** | `npm run validate:goal-spec` | Ensures all `ppt/` paths in `goal.json` exist |
| **Contract Check** | `MEDIA_ARRAY_KEYS` in `prop-contract-core.mjs` | Identifies which props can accept media paths |

Sources: [[skills/dashi-ppt/SKILL.md:101-107]](), [[project/package.json:9-12]]()

---

# Page: Media Slots & Image-Slot Components

# Media Slots & Image-Slot Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs](skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs)
- [skills/dashi-ppt/project/src/components/themes/theme04/source/image-slot.js](skills/dashi-ppt/project/src/components/themes/theme04/source/image-slot.js)
- [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js](skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js)

</details>



The media handling system in `dashi-ppt-skill` governs how visual assets are defined in prop contracts, validated during deck composition, and rendered via specialized browser components. It bridges the gap between the agent's high-level media intent and the theme's specific layout requirements.

## 1. Media Slot Contracts

Media slots are defined within the layout metadata to inform agents of available placeholders. The system distinguishes between "preset media" (images defined in the `goal.json`) and user-provided media staged via the CLI.

### Key Contract Entities
The `mediaSlots` contract is derived during layout inspection and contains the following properties:
*   **canPresetMedia**: A boolean indicating if the layout supports pre-defining images via props [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:167]().
*   **fieldPath**: The path in the props object where the media source is expected [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:170]().
*   **mediaSlotCapacity**: A helper function that determines how many media items a specific control can accommodate [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:39]().

### Data Flow: From Contract to Fill Plan
The `inspectLayout` function aggregates these contracts into a `fillPlan` that the agent uses to decide which images to generate or request [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:158-170]().

| Function | Responsibility |
| :--- | :--- |
| `getMediaSlots` | Extracts media requirements from layout records [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:43](). |
| `isMediaCountControl` | Identifies if a control specifically manages the number of images displayed [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:37](). |
| `normalizeMediaKind` | Ensures media is categorized as either `image` or `video` [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:41](). |

**Sources:**
*   [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:35-43]()
*   [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:158-170]()

---

## 2. Image-Slot Components (`<image-slot>`)

Each theme includes a specialized `image-slot.js` component. This is a Web Component (`customElements`) that provides a standardized interface for rendering and interacting with media placeholders.

### Component Architecture
The component manages a "sidecar" state file named `.image-slots.state.json` [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:54](). This allows user-dropped media to persist across reloads and be captured during PPTX export.

**Natural Language Intent to Code Entity Mapping:**

| Intent | Code Implementation | File Reference |
| :--- | :--- | :--- |
| **Persistence** | `STATE_FILE = '.image-slots.state.json'` | [theme08/source/image-slot.js:54]() |
| **Constraint** | `MAX_DIM = 1200` (Downscaling limit) | [theme08/source/image-slot.js:57]() |
| **Validation** | `ACCEPT = ['image/png', ... 'video/mp4']` | [theme08/source/image-slot.js:60]() |
| **Storage** | `localStorage` (Fallback for non-omelette envs) | [theme04/source/image-slot.js:130-142]() |

### Implementation Logic: Loading and Merging
The component uses a sophisticated loading strategy to ensure that in-memory changes (like a fresh drag-and-drop) are not overwritten by the sidecar fetch.

```mermaid
graph TD
    A["Component Connected"] --> B["load() called"]
    B --> C{"fetch('.image-slots.state.json')"}
    C -- Success --> D["Merge with local 'slots' cache"]
    D --> E["Apply 'tombstones' (deleted items)"]
    E --> F["Notify subscribers (subs.forEach)"]
    C -- Fail --> G["Fallback to localStorage"]
    G --> F
```
**Sources:**
*   [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:76-101]()
*   [skills/dashi-ppt/project/src/components/themes/theme04/source/image-slot.js:77-104]()

---

## 3. Media Processing & Reframe

The `<image-slot>` component handles complex client-side media processing, including downscaling and "reframe" (cropping) modes.

### Image Downscaling
To prevent the `.image-slots.state.json` file from becoming too large, images are downscaled to a maximum dimension of 1200px (2x a standard 600px slot for retina clarity) [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:55-57](). This is performed using `createImageBitmap` and a canvas-based `toDataUrl` helper [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:147-149]().

### Interaction Flow
1.  **Drop/Browse**: User provides a file.
2.  **Normalization**: `getSlot(id)` normalizes the value into a standard object `{u, s, x, y}` (URL, Scale, X-offset, Y-offset) [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:124-129]().
3.  **Reframe Mode**: Double-clicking enters a mode where the user can drag to reposition or corner-drag to scale the image within its mask [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:29-33]().
4.  **Save**: The updated coordinates are written back to the sidecar via `window.omelette.writeFile` [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:111-114]().

**Sources:**
*   [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:109-117]()
*   [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:124-140]()

---

## 4. System Mapping: Media Space to Code Entities

The following diagram maps the logical concepts of media handling to the specific functions and files responsible for them.

```mermaid
graph LR
    subgraph "Natural Language Intent"
        intent1["Define Media Capacity"]
        intent2["Process User Upload"]
        intent3["Persist Media State"]
    end

    subgraph "Code Entity Space"
        entity1["media-slots.mjs :: mediaSlotCapacity()"]
        entity2["image-slot.js :: toDataUrl()"]
        entity3["image-slot.js :: save()"]
        entity4["inspect-fillplan.mjs :: getMediaSlots()"]
    end

    intent1 --> entity1
    intent1 --> entity4
    intent2 --> entity2
    intent3 --> entity3

    style entity1 stroke-dasharray: 5 5
    style entity2 stroke-dasharray: 5 5
    style entity3 stroke-dasharray: 5 5
    style entity4 stroke-dasharray: 5 5
```

**Sources:**
*   [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:36-43]()
*   [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:109-117]()
*   [skills/dashi-ppt/project/src/components/themes/theme08/source/image-slot.js:147-149]()

---

# Page: Distribution & Publishing

# Distribution & Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [npm-dist/README.md](npm-dist/README.md)
- [npm-dist/install.mjs](npm-dist/install.mjs)
- [npm-dist/publish-npm-skill.mjs](npm-dist/publish-npm-skill.mjs)

</details>



The `dashi-ppt-skill` is distributed as a self-contained agent skill. It is primarily packaged as an npm package to facilitate easy installation across various agent environments (Claude Code, Codex, etc.) and is listed in the Claude plugin marketplace. The distribution architecture focuses on atomic updates, dependency preservation, and accessibility for users in the China region via `npmmirror`.

### Marketplace Integration
The skill is defined for the Claude plugin marketplace via `.claude-plugin/marketplace.json`. This manifest specifies the skill's location and metadata, allowing agent hosts to discover and load the `dashi-ppt` skill from the local filesystem [/.claude-plugin/marketplace.json:1-21]().

## 6.1 NPM Installer (install.mjs)

The `npm-dist/install.mjs` script is the entry point for users running `npx dashi-ppt-skill`. Its primary responsibility is to detect agent skill directories and perform an atomic installation or upgrade of the skill files.

### Key Mechanism: Atomic Staging
To prevent corrupted installations, the installer uses a "staging and swap" strategy. It creates a temporary staging directory [npm-dist/install.mjs:92-92](), copies the new skill files into it [npm-dist/install.mjs:106-106](), and then uses `renameSync` to atomically replace the old skill directory with the new one [npm-dist/install.mjs:112-113]().

### Dependency & Registry Management
*   **Registry Probing**: The installer detects if the user is using `npmmirror` via the `npm_config_registry` environment variable. If detected, it locks the configuration using a `PROBED_MARK` in the generated `.npmrc` [npm-dist/install.mjs:64-70]().
*   **Dependency Sentinel**: During upgrades, the installer compares the old and new `package-lock.json` [npm-dist/install.mjs:101-110](). If dependencies have changed, it deletes the `.package-lock.json` sentinel in `node_modules`, signaling the runtime to execute a fresh `npm install` [npm-dist/install.mjs:117-120]().

For details on directory detection and legacy migration, see **[NPM Installer (install.mjs)](#6.1)**.

**Installer Data Flow**

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Source** | `SKILL_SOURCE` | The `skill/` directory inside the npm package [npm-dist/install.mjs:21-21](). |
| **Registry Logic** | `resolveNpmrc` | Reconstructs `.npmrc` from templates or existing probes [npm-dist/install.mjs:64-70](). |
| **Atomic Swap** | `renameSync` | Swaps `staging` -> `dest` and `dest` -> `retired` [npm-dist/install.mjs:112-113](). |
| **Migration** | `legacyDir` | Handles renaming `dashiai-ppt` to `dashi-ppt` [npm-dist/install.mjs:78-88](). |

**Sources:**
* [npm-dist/install.mjs:21-128]()
* [npm-dist/README.md:5-6]()

---

## 6.2 Publish Pipeline (publish-npm-skill.mjs)

The `publish-npm-skill.mjs` script automates the creation and publication of the `dashi-ppt-skill` package to the npm registry. It ensures that the published artifact is strictly synchronized with the current repository state.

### Automated Staging
The script does not publish from the local development directory directly. Instead, it:
1.  Triggers a fresh sync of the skill tree to a temporary directory using `scripts/sync-skill.mjs` [npm-dist/publish-npm-skill.mjs:39-46]().
2.  Validates the existence of critical files like `SKILL.md`, `project/src`, and rendering scripts [npm-dist/publish-npm-skill.mjs:51-55]().
3.  Assembles a staging area containing the skill payload, the installer bin, and a generated `package.json` [npm-dist/publish-npm-skill.mjs:70-89]().

### Idempotency and Sync
The pipeline checks the npm registry to see if the current version is already published [npm-dist/publish-npm-skill.mjs:59-68](). After a successful publish, it explicitly triggers a sync request to `npmmirror` to ensure the package is immediately available in the China region [npm-dist/publish-npm-skill.mjs:113-118]().

For details on validation rules and staging assembly, see **[Publish Pipeline (publish-npm-skill.mjs)](#6.2)**.

**Publication Pipeline Mapping**

```mermaid
graph TD
    subgraph "Local Workspace"
        A["scripts/sync-skill.mjs"] --> B["Temporary SKILL_ROOT"]
    end

    subgraph "Staging Area (staging)"
        B --> C["/skill"]
        D["npm-dist/install.mjs"] --> E["/bin/install.mjs"]
        F["Generated package.json"]
    end

    subgraph "Distribution Registries"
        G["npm Registry"]
        H["npmmirror (China)"]
    end

    C & E & F --> I["npm publish"]
    I --> G
    G -- "PUT /syncs" --> H
```

**Sources:**
* [npm-dist/publish-npm-skill.mjs:9-122]()
* [npm-dist/README.md:6-6]()

---

### Summary of Distribution Entities

| Entity | Path / Identifier | Description |
| :--- | :--- | :--- |
| **NPM Package** | `dashi-ppt-skill` | The public package name [npm-dist/publish-npm-skill.mjs:16-16](). |
| **Skill Payload** | `/skill` | The actual skill logic installed into agent directories [npm-dist/install.mjs:21-21](). |
| **Installer Bin** | `bin/install.mjs` | The script executed by `npx` [npm-dist/publish-npm-skill.mjs:80-80](). |
| **Registry Probe** | `# dashi-registry-probed` | Marker used to remember user's registry preference [npm-dist/install.mjs:24-24](). |

**Sources:**
* [npm-dist/install.mjs:21-24]()
* [npm-dist/publish-npm-skill.mjs:16-80]()

---

# Page: NPM Installer (install.mjs)

# NPM Installer (install.mjs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [npm-dist/README.md](npm-dist/README.md)
- [npm-dist/install.mjs](npm-dist/install.mjs)

</details>



The `npm-dist/install.mjs` script is the primary entry point for the `dashi-ppt-skill` distribution. It functions as an idempotent installer that detects agent skill directories, manages atomic updates to the skill source code, and handles dependency lifecycle transitions to ensure the AI agent always has a functional environment.

### Installation Logic and Target Detection

The installer targets common agent configuration directories to ensure the skill is available across different platforms (Claude Code, Codex, etc.) simultaneously [npm-dist/install.mjs:35-41]().

| Feature | Implementation |
| :--- | :--- |
| **Detection** | Scans `~/.agents/skills`, `~/.claude/skills`, `~/.codex/skills`, and `~/.config/agents/skills` [npm-dist/install.mjs:36-41](). |
| **Manual Override** | Supports `--dir <path>` for explicit installation targets [npm-dist/install.mjs:27-32](). |
| **Multi-Target** | If no directory is specified, it installs to all detected candidate roots to prevent version drift between different agents [npm-dist/install.mjs:140-142](). |

#### Data Flow: Target Resolution
This diagram shows how the `main` function resolves which directories will receive the skill update.

**Installer Target Resolution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User runs npx dashi-ppt-skill"]
        Path["Explicit Path"]
        Auto["Auto-detected Paths"]
    end

    subgraph "Code Entity Space"
        main["main()"]
        detect["detectSkillRoots()"]
        candidates["candidates[]"]
        explicitDir["explicitDir variable"]
    end

    User --> main
    main --> detect
    detect -- "fs.existsSync" --> candidates
    main -- "Check --dir flag" --> explicitDir
    explicitDir -- "If present" --> FinalTargets["targetRoots"]
    detect -- "If no --dir" --> FinalTargets
```
Sources: [npm-dist/install.mjs:130-157](), [npm-dist/install.mjs:35-45]()

---

### Atomic Staging and Migration

The installer uses a "Staging and Swap" pattern to ensure that an interrupted installation never leaves the skill in a corrupted state [npm-dist/install.mjs:89-91]().

1.  **Cleanup**: Deletes any stale `.dashi-ppt-staging-*` or `.dashi-ppt-old-*` directories from previous failed attempts [npm-dist/install.mjs:95-99]().
2.  **Staging**: Copies the new skill content into a temporary staging directory [npm-dist/install.mjs:92-106]().
3.  **Legacy Migration**: If a directory named `dashiai-ppt` exists (the legacy name), it renames the `node_modules` into the new `dashi-ppt` structure and deletes the old folder [npm-dist/install.mjs:78-88]().
4.  **Atomic Swap**: Renames the current production directory to `retired` and renames the `staging` directory to the production name (`dashi-ppt`) [npm-dist/install.mjs:112-113]().

#### Code Entity Mapping: Atomic Swap
This diagram associates the file system states with the variables used in `installInto`.

**Atomic Directory Swap Mechanism**
```mermaid
graph LR
    subgraph "Staging Phase"
        S["staging (.dashi-ppt-staging-PID)"]
        D["dest (dashi-ppt)"]
    end

    subgraph "Code Entities"
        renameSync["renameSync()"]
        retired["retired (.dashi-ppt-old-PID)"]
    end

    S -- "1. cpSync from SKILL_SOURCE" --> S
    D -- "2. renameSync(dest, retired)" --> retired
    S -- "3. renameSync(staging, dest)" --> D
    retired -- "4. rmSync(retired)" --> Deleted["(Deleted)"]
```
Sources: [npm-dist/install.mjs:72-128]()

---

### Dependency Sentinel Mechanism

To minimize installation time, the script preserves the `node_modules` directory across updates [npm-dist/install.mjs:114-116](). However, it must detect when `package-lock.json` has changed to trigger a fresh `npm install` during the first run of the skill.

*   **Sentinel File**: The file `project/node_modules/.package-lock.json` acts as a sentinel.
*   **Detection**: The script compares the `previousLock` (from the existing installation) with the `nextLock` (from the new package) [npm-dist/install.mjs:101-110]().
*   **Invalidation**: If the locks differ, the sentinel is deleted (`rmSync`) [npm-dist/install.mjs:117-120](). The rendering scripts (e.g., in the preview server) check for this sentinel and run `npm install` if it is missing.

Sources: [npm-dist/install.mjs:101-124]()

---

### Registry Resolution (`.npmrc`)

The installer manages the `.npmrc` file to ensure reliable dependency resolution, particularly for users in regions requiring mirrors (like `npmmirror.com`).

#### `resolveNpmrc` Logic
The `resolveNpmrc` function determines the content of the final `.npmrc` based on a hierarchy of signals [npm-dist/install.mjs:64-70]():

1.  **Explicit Environment**: If the user installed the package via `npmmirror` (detected via `npm_config_registry`), the installer locks the registry to `https://registry.npmmirror.com` and appends the `PROBED_MARK` [npm-dist/install.mjs:47-50]().
2.  **Existing Probe**: If the previous installation already has the `PROBED_MARK` (`# dashi-registry-probed`), the existing `.npmrc` is preserved [npm-dist/install.mjs:66-67]().
3.  **Template Fallback**: If neither apply, it uses the `project/npmrc.template` provided in the package [npm-dist/install.mjs:68-69]().

| Symbol | Definition |
| :--- | :--- |
| `PROBED_MARK` | `# dashi-registry-probed` - Indicates the registry has been intentionally set and should not be overwritten [npm-dist/install.mjs:24](). |
| `MIRROR_REGISTRY` | `https://registry.npmmirror.com` [npm-dist/install.mjs:23](). |
| `resolveNpmrc()` | Function that decides final registry configuration [npm-dist/install.mjs:64](). |

Sources: [npm-dist/install.mjs:23-24](), [npm-dist/install.mjs:47-70]()

---

# Page: Publish Pipeline (publish-npm-skill.mjs)

# Publish Pipeline (publish-npm-skill.mjs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [npm-dist/publish-npm-skill.mjs](npm-dist/publish-npm-skill.mjs)

</details>



The `publish-npm-skill.mjs` script automates the distribution of the `dashi-ppt-skill` as an npm package. It ensures that the distributed code is strictly synchronized with the current development state, performs idempotency checks to prevent duplicate releases, and triggers mirrors for accessibility in the China region.

## Overview

The publish pipeline transforms the development repository into a distributable npm package. This package primarily serves as an installer (`bin/install.mjs`) that users can execute via `npx` to deploy the skill into their local agent environments (e.g., Claude Code, Codex).

### Key Responsibilities
1.  **Skill Tree Assembly**: Generates a clean version of the skill tree by excluding local runtime artifacts [npm-dist/publish-npm-skill.mjs:19-20]().
2.  **Idempotency**: Queries the npm registry to see if the current version (from `project/package.json`) is already published [npm-dist/publish-npm-skill.mjs:59-65]().
3.  **Staging**: Constructs a temporary directory containing the installer, the skill assets, and the generated `package.json` [npm-dist/publish-npm-skill.mjs:70-89]().
4.  **Distribution**: Executes `npm publish` and subsequently notifies `npmmirror` to synchronize the package for China-region users [npm-dist/publish-npm-skill.mjs:108-118]().

## Pipeline Workflow

The following diagram maps the logical stages of the publish pipeline to the specific code entities and external registries involved.

### Logical Flow to Code Entities
Title: Publish Pipeline Data Flow
```mermaid
graph TD
    subgraph "Local Workspace"
        ROOT["ROOT (Repo)"]
        SYNC["scripts/sync-skill.mjs"]
        PUBLISH["npm-dist/publish-npm-skill.mjs"]
    end

    subgraph "Temporary Staging"
        TMP_SYNC["Temporary Sync Root"]
        TMP_STAGING["Staging Directory"]
    end

    subgraph "Registries"
        NPM["npm Registry"]
        MIRROR["npmmirror.com"]
    end

    PUBLISH -- "calls" --> SYNC
    SYNC -- "generates" --> TMP_SYNC
    PUBLISH -- "validates" --> TMP_SYNC
    PUBLISH -- "copySkillTree()" --> TMP_STAGING
    PUBLISH -- "npm view" --> NPM
    PUBLISH -- "npm publish" --> NPM
    PUBLISH -- "fetch(PUT)" --> MIRROR

    style ROOT stroke-dasharray: 5 5
```
Sources: [npm-dist/publish-npm-skill.mjs:37-47](), [npm-dist/publish-npm-skill.mjs:70-75](), [npm-dist/publish-npm-skill.mjs:108-115]()

## Implementation Details

### Skill Tree Resolution
To ensure the published content matches the current commit exactly (and ignores stale local installations), the script executes `scripts/sync-skill.mjs` into a temporary directory [npm-dist/publish-npm-skill.mjs:39-46](). This temporary root is then used as the source for the staging area.

### Validation Requirements
Before proceeding, the script verifies the existence of critical skill components in the resolved root:
*   `SKILL.md`: The agent-facing instruction manual.
*   `project/package.json`: Contains the version string.
*   `project/src`: Core logic.
*   `assets`: Theme assets and media templates.
*   `scripts/render_goal_deck.sh/ps1`: Shell entry points for the agent.

Sources: [npm-dist/publish-npm-skill.mjs:51-55]()

### Staging and Assembly
The staging directory is constructed with the following structure:
*   `skill/`: The filtered skill tree (excluding `node_modules`, `output`, and `.DS_Store`) [npm-dist/publish-npm-skill.mjs:19-20]().
*   `bin/install.mjs`: The installer script copied from `npm-dist/install.mjs` [npm-dist/publish-npm-skill.mjs:74]().
*   `package.json`: A generated manifest defining the `dashi-ppt-skill` binary and metadata [npm-dist/publish-npm-skill.mjs:76-89]().

### Versioning and Idempotency
The script extracts the version from `project/package.json` [npm-dist/publish-npm-skill.mjs:56](). It uses `npm view [package]@[version] version` to check if that specific version already exists on the registry. If the versions match, the script terminates gracefully to prevent deployment errors [npm-dist/publish-npm-skill.mjs:61-64]().

## Package Metadata Configuration

The generated `package.json` defines the environment and licensing for the distributed skill.

| Field | Value / Source | Description |
| :--- | :--- | :--- |
| `name` | `dashi-ppt-skill` | The public npm package name [npm-dist/publish-npm-skill.mjs:16](). |
| `bin` | `{"dashi-ppt-skill": "bin/install.mjs"}` | Enables execution via `npx dashi-ppt-skill` [npm-dist/publish-npm-skill.mjs:80](). |
| `engines` | `node: >=20` | Aligns with the requirements of the `html-deck-to-pptx` engine [npm-dist/publish-npm-skill.mjs:88](). |
| `license` | `AGPL-3.0-only` | The license for the skill framework [npm-dist/publish-npm-skill.mjs:83](). |

Sources: [npm-dist/publish-npm-skill.mjs:76-89]()

## Registry Interaction

Title: Registry Interaction Sequence
```mermaid
sequenceDiagram
    participant P as publish-npm-skill.mjs
    participant N as npm Registry
    participant M as npmmirror

    P->>N: npm view dashi-ppt-skill@VERSION
    alt Version Exists
        N-->>P: Return Version String
        P->>P: Exit (Idempotent)
    else Version 404
        N-->>P: Error/404
        P->>N: npm publish (staging dir)
        N-->>P: Success
        P->>M: fetch(PUT) /-/package/dashi-ppt-skill/syncs
        M-->>P: Sync Triggered
    end
```
Sources: [npm-dist/publish-npm-skill.mjs:60-68](), [npm-dist/publish-npm-skill.mjs:108-118]()

### npmmirror Synchronization
Because many users in China experience connectivity issues with the primary npm registry, the script explicitly triggers a synchronization request to `https://registry-direct.npmmirror.com` after a successful publish [npm-dist/publish-npm-skill.mjs:115-117](). This ensures that `npx --registry=https://registry.npmmirror.com dashi-ppt-skill` works immediately after release.

## Execution Options
*   `--dry-run`: Performs all assembly and validation steps but adds the `--dry-run` flag to the `npm publish` command and skips the `npmmirror` sync [npm-dist/publish-npm-skill.mjs:17, 108, 113]().
*   `DASHI_PPT_KEEP_NPM_STAGING`: If this environment variable is set, the temporary staging directory is not deleted after execution, allowing for manual inspection of the publish artifacts [npm-dist/publish-npm-skill.mjs:120]().

Sources: [npm-dist/publish-npm-skill.mjs:17-121]()

---

# Page: Contributing & Issue Reporting

# Contributing & Issue Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)

</details>



This section outlines the protocols for reporting bugs and proposing enhancements to the `dashi-ppt-skill` codebase. To maintain high-quality issue tracking for a project that spans multiple AI agent environments and complex rendering pipelines, we utilize structured GitHub issue templates and a stage-based triage model.

The contribution process is designed to capture the specific state of the "Double-Loop" workflow (interaction between the AI agent and the local skill environment) to ensure issues can be reproduced across different operating systems and agent implementations.

## Issue Reporting Overview

All issues are categorized at the point of entry to facilitate rapid triage. The project uses a stage-based pipeline model to identify where in the generation-to-export lifecycle a failure occurred.

### Stage-Based Triage
When reporting an issue, contributors must identify the specific stage of the failure. This helps maintainers determine if the bug lies in the agent's goal construction, the React SSR rendering, or the Playwright-based export engine.

| Stage | Scope | Key Code Entities |
| :--- | :--- | :--- |
| **Installation** | NPM/npx setup and dependency resolution. | `install.mjs` |
| **Generation** | AI agent writing `goal.json` or rendering the initial HTML. | `render-goal-deck.jsx` |
| **Preview** | Local HTTPS server or browser-side runtime errors. | `start-preview-server.mjs` |
| **Export** | Failures during PDF or PPTX conversion. | `export-pptx.mjs` |

**Sources:** [ .github/ISSUE_TEMPLATE/bug_report.yml:8-15 ]()

### Localhost Enforcement
A common failure point for export issues is the security context of the browser. The project enforces a **Localhost Requirement** for all export-related bug reports. Issues occurring when an HTML file is opened via the `file://` protocol (double-clicking the file) are generally rejected, as the export engine requires the `http://127.0.0.1` context to handle asset loading and authentication flows correctly.

**Sources:** [ .github/ISSUE_TEMPLATE/bug_report.yml:47-51 ]()

## Bug Reporting Process

Bug reports are handled through a structured form that requires specific environmental data. This is critical because the skill behaves differently depending on the host Agent (e.g., Claude Code vs. Codex) and the OS.

For a detailed breakdown of the validation rules and diagnostic data requirements, see **[Bug Report Template](#7.1)**.

### Diagnostic Data Sources
A complete bug report should include data from three primary sources:
1.  **Terminal Output:** Errors from the `npx` command or the local preview server.
2.  **Browser Console:** Red error logs (F12) from the deck preview interface.
3.  **Skill Version:** The "Current Version" string found in `SKILL.md`.

**Sources:** [ .github/ISSUE_TEMPLATE/bug_report.yml:29-31 ](), [ .github/ISSUE_TEMPLATE/bug_report.yml:40-43 ]()

## Feature Requests

We follow a **Problem-First** approach to feature requests. Instead of proposing a specific technical solution immediately, contributors are encouraged to describe the scenario and the pain point they are experiencing.

For details on the bilingual interface and enhancement labeling, see **[Feature Request Template](#7.2)**.

**Sources:** [ .github/ISSUE_TEMPLATE/feature_request.yml:8-11 ]()

## System Interaction Mapping

The following diagram maps the issue reporting stages to the specific code entities responsible for those operations, bridging the "Natural Language Space" of the issue templates to the "Code Entity Space."

### Issue Stage to Code Entity Mapping
```mermaid
graph TD
    subgraph "Issue Template Stages"
        S1["'安装/更新 skill'"]
        S2["'生成 PPT'"]
        S3["'浏览器内编辑/预览'"]
        S4["'导出 PDF/PPTX'"]
    end

    subgraph "Code Entity Space"
        E1["install.mjs"]
        E2["render-goal-deck.jsx"]
        E3["start-preview-server.mjs"]
        E4["export-pptx.mjs"]
        E5["client-runtime.jsx"]
    end

    S1 --> E1
    S2 --> E2
    S3 --> E3
    S3 --> E5
    S4 --> E4
```
**Sources:** [ .github/ISSUE_TEMPLATE/bug_report.yml:8-15 ]()

### Diagnostic Data Flow
```mermaid
graph LR
    subgraph "User Environment"
        T["Terminal Output"]
        BC["Browser Console (F12)"]
        SM["SKILL.md Version"]
    end

    subgraph "GitHub Issue Template"
        L["id: logs"]
        V["id: version"]
    end

    T --> L
    BC --> L
    SM --> V
```
**Sources:** [ .github/ISSUE_TEMPLATE/bug_report.yml:26-43 ]()

---
- **[Bug Report Template](#7.1)** — Detailed field validation and diagnostic requirements.
- **[Feature Request Template](#7.2)** — Guidelines for proposing new themes and functionality.

---

# Page: Bug Report Template

# Bug Report Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)

</details>



The `dashi-ppt-skill` project utilizes a structured GitHub issue template to streamline the triage and resolution of technical issues. This template is defined in `.github/ISSUE_TEMPLATE/bug_report.yml` and is designed to capture specific diagnostic data required to debug failures across the multi-stage pipeline (generation, rendering, and export).

## Purpose and Scope

The bug report system enforces a data-driven approach to troubleshooting. Because the skill operates across multiple environments—including the AI agent's terminal, a local Node.js server, and a headless browser—standardized reporting is necessary to identify which layer of the stack is failing.

## Template Fields and Validation

The template utilizes GitHub's YAML-based issue forms to enforce validation on critical metadata.

### 1. Stage-Based Categorization
Users must select the specific stage where the failure occurred. This allows maintainers to immediately narrow down the search space to specific scripts or modules.

| Stage Option | Likely Code Area |
| :--- | :--- |
| **Install/update the skill** | `npm-dist/install.mjs`, `npm-dist/publish-npm-skill.mjs` |
| **Generate PPT (render failure)** | `scripts/render-goal-deck.jsx`, `scripts/renderDeck.jsx` |
| **In-browser edit/preview** | `src/runtime/client-runtime.jsx`, `scripts/start-preview-server.mjs` |
| **Export PDF / PPTX** | `scripts/export-pptx.mjs`, Playwright integration |

**Implementation:** Defined as a required dropdown in [.github/ISSUE_TEMPLATE/bug_report.yml:5-17]().

### 2. Environment and Versioning
*   **Agent/OS Combinations:** Users are required to specify both their Operating System and the AI Agent (e.g., Claude Code, Codex, or Doubao) [.github/ISSUE_TEMPLATE/bug_report.yml:18-25](). This is critical because different agents handle terminal escapes and file system permissions differently.
*   **Skill Version:** The version must be retrieved from the `SKILL.md` file located in the user's installation directory [.github/ISSUE_TEMPLATE/bug_report.yml:26-31](). This ensures the report is compared against the correct git tag or npm release.

### 3. Diagnostic Data Sources
The template prompts for three distinct types of logs to cover the full execution path [.github/ISSUE_TEMPLATE/bug_report.yml:39-43]():
1.  **Terminal Output:** Captures failures during `npx` execution or server startup.
2.  **Browser Console (F12):** Captures JavaScript runtime errors during preview or hydration in `client-runtime.jsx`.
3.  **On-page Dialogs:** Captures high-level errors caught by the UI error boundaries.

### 4. Localhost Enforcement (Self-Check)
A significant portion of export issues (PDF/PPTX) arise from users attempting to open generated HTML files directly via the `file://` protocol. The template includes a mandatory checklist to confirm the user is using the local preview server [.github/ISSUE_TEMPLATE/bug_report.yml:44-51]().

*   **Requirement:** Pages must be accessed via `http://127.0.0.1:<port>/` [.github/ISSUE_TEMPLATE/bug_report.yml:49]().
*   **Reasoning:** The export engine (Playwright) and the theme runtime rely on relative asset resolution and browser APIs (like `localStorage` or `fetch`) that are often restricted or non-functional when running from a static file path.

**Sources:**
- [.github/ISSUE_TEMPLATE/bug_report.yml:1-51]()

## Data Flow: From Issue to Debugging

The following diagram illustrates how the fields in the `bug_report.yml` map to specific technical entities within the codebase to facilitate debugging.

### Mapping Bug Reports to Code Entities
```mermaid
graph TD
    subgraph "GitHub Issue (bug_report.yml)"
        STAGE["stage (Dropdown)"]
        ENV["environment (Input)"]
        VER["version (Input)"]
        LOGS["logs (Textarea)"]
    end

    subgraph "Codebase Entities"
        INSTALL["install.mjs / .package-lock.json"]
        RENDER["render-goal-deck.jsx / deckComposer.jsx"]
        RUNTIME["client-runtime.jsx / serve-preview-https.mjs"]
        EXPORT["export-pptx.mjs / Playwright"]
    end

    STAGE -- "Install/update" --> INSTALL
    STAGE -- "Generate PPT" --> RENDER
    STAGE -- "In-browser edit" --> RUNTIME
    STAGE -- "Export PDF/PPTX" --> EXPORT

    VER -- "Validate against" --> SKILL_MD["SKILL.md (Current Version)"]
    LOGS -- "Terminal Error" --> SHELL["Node.js Process / CLI"]
    LOGS -- "Console Error" --> BROWSER["Browser Runtime / ESM Modules"]
```
**Sources:**
- [.github/ISSUE_TEMPLATE/bug_report.yml:5-43]()

## Error Categorization Workflow

When a bug report is submitted, the triage process follows the logic defined by the "Stage" field to isolate the failure point in the "Double-Loop" workflow.

### Bug Triage Logic Diagram
```mermaid
flowchart TD
    START["User Submits Bug Report"] --> CHECK_VERSION{"Version Valid?"}
    CHECK_VERSION -- "No" --> REQ_UPDATE["Request Update to Latest"]
    CHECK_VERSION -- "Yes" --> EVAL_STAGE{"Evaluate 'stage' field"}

    EVAL_STAGE -- "Export PPTX/PDF" --> CHECK_LOCALHOST{"Checklist: Using 127.0.0.1?"}
    CHECK_LOCALHOST -- "No" --> REJECT["Instruct to use start-preview-server.mjs"]
    CHECK_LOCALHOST -- "Yes" --> DEBUG_EXPORT["Inspect export-pptx.mjs logs"]

    EVAL_STAGE -- "Generate PPT" --> DEBUG_COMPOSER["Inspect goal.json vs deckComposer.jsx"]
    
    EVAL_STAGE -- "Browser Edit" --> DEBUG_RUNTIME["Inspect client-runtime.jsx Console Logs"]

    DEBUG_EXPORT --> FINISH["Identify Fix"]
    DEBUG_COMPOSER --> FINISH
    DEBUG_RUNTIME --> FINISH
```

**Sources:**
- [.github/ISSUE_TEMPLATE/bug_report.yml:9-15]()
- [.github/ISSUE_TEMPLATE/bug_report.yml:49]()

---

# Page: Feature Request Template

# Feature Request Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)

</details>



The `dashi-ppt-skill` project utilizes a structured GitHub Issue Form to manage the evolution of the skill. The Feature Request template is designed to prioritize **problem-discovery** over **solution-specification**, ensuring that new features address genuine user pain points rather than adding unnecessary complexity to the deck composition or rendering pipelines.

## Purpose and Design Philosophy

The feature request workflow is implemented via YAML-based GitHub Issue Forms. Unlike standard markdown templates, these forms provide structured data that can be programmatically parsed or triaged. 

The design follows a "Problem-First" approach:
1.  **Need over Proposal**: The template forces contributors to articulate the "Why" (the scenario and pain point) before the "How" (the implementation).
2.  **Bilingual Interface**: To support a global contributor base, all fields are presented in both Chinese and English.
3.  **Automatic Categorization**: Issues created via this template are automatically tagged with the `enhancement` label to integrate with the project's triaging workflow.

### Feature Request Data Flow

The following diagram illustrates how a user's conceptual need is transformed into a structured GitHub issue that the development team can act upon.

**Diagram: Feature Request Submission Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User / Contributor"]
        PainPoint["Pain Point / Scenario"]
    end

    subgraph "GitHub Interface (.github/ISSUE_TEMPLATE/)"
        Template["feature_request.yml"]
        Config["config.yml"]
    end

    subgraph "Code Entity Space"
        Issue["GitHub Issue Object"]
        Label["enhancement label"]
        BodyNeed["id: need (Textarea)"]
        BodyProposal["id: proposal (Textarea)"]
    end

    User -->|Accesses Issues| Config
    Config -->|Allows| Template
    PainPoint -->|Input into| BodyNeed
    Template -->|Generates| Issue
    Issue -->|Auto-assigns| Label
    BodyNeed -.->|Informs| FeatureImplementation["New Feature Implementation"]
```
Sources: [.github/ISSUE_TEMPLATE/feature_request.yml:1-17](), [.github/ISSUE_TEMPLATE/config.yml:1-2]()

---

## Form Structure and Validation

The template is defined in `.github/ISSUE_TEMPLATE/feature_request.yml`. It consists of specific blocks that separate the user's requirements into logical segments.

### 1. Problem Definition (`id: need`)
This is the only mandatory field in the form. It encourages users to describe the "Scenario and Pain Point" rather than a specific solution. This is critical for the `dashi-ppt-skill` because many user requests (e.g., "I want a button to change colors") are better solved by the Agent during the `goal:scaffold` or `deckComposer.jsx` phase rather than adding hardcoded UI elements.

*   **Requirement**: `required: true` [.github/ISSUE_TEMPLATE/feature_request.yml:11-11]()
*   **Target**: Captured in the `need` field [.github/ISSUE_TEMPLATE/feature_request.yml:6-6]()

### 2. Proposed Solution (`id: proposal`)
An optional field where users can describe their vision for the feature. This is particularly useful for requests involving:
*   **New Theme Styles**: Suggestions for visual layouts or CSS-based theme packs.
*   **UX Improvements**: Changes to the `start-preview-server.mjs` console or the CLI output.

*   **Requirement**: `required: false` (Optional)
*   **Target**: Captured in the `proposal` field [.github/ISSUE_TEMPLATE/feature_request.yml:13-13]()

### 3. Metadata and Labeling
The template automatically applies the `enhancement` label to any issue generated through this form, allowing the maintainers to filter feature requests separately from bugs (which use the `bug_report.yml` template).

| Field | Value | Role |
| :--- | :--- | :--- |
| `name` | `💡 功能建议 / Feature Request` | Display name in GitHub UI |
| `labels` | `enhancement` | Automated categorization for triage |
| `blank_issues_enabled` | `true` | Allows fallback to standard issues if needed |

Sources: [.github/ISSUE_TEMPLATE/feature_request.yml:1-17](), [.github/ISSUE_TEMPLATE/config.yml:1-1]()

---

## Technical Implementation Details

The implementation relies on GitHub's native Issue Forms schema. The `config.yml` file ensures that the environment is flexible enough to allow for blank issues if a contributor has a unique request that doesn't fit the form.

**Diagram: Mapping Template Fields to System Components**
```mermaid
classDiagram
    class FeatureRequestTemplate {
        +String name: "💡 功能建议 / Feature Request"
        +List labels: ["enhancement"]
        +Textarea need: "What problem are you trying to solve?"
        +Textarea proposal: "What would you like it to look like?"
    }

    class ProjectImpact {
        <<System Component>>
        +themeSystem: "New Theme Styles"
        +deckComposer: "New Layout Logic"
        +previewServer: "UX Improvements"
    }

    FeatureRequestTemplate ..> ProjectImpact : "Influences development of"
    FeatureRequestTemplate : id "need" --> ProjectImpact : "Defines Requirements"
    FeatureRequestTemplate : id "proposal" --> ProjectImpact : "Suggests Implementation"
```
Sources: [.github/ISSUE_TEMPLATE/feature_request.yml:1-17]()

### Bilingual Interface Support
The template uses a specific naming convention to ensure accessibility for both Chinese-speaking and English-speaking contributors. Labels and descriptions are paired using the `/` separator (e.g., `想解决什么问题? / What problem are you trying to solve?`). This is consistent with the project's overall i18n strategy used in the rendering pipeline and theme metadata.

Sources: [.github/ISSUE_TEMPLATE/feature_request.yml:1-16]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [LICENSE](LICENSE)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [npm-dist/README.md](npm-dist/README.md)
- [npm-dist/install.mjs](npm-dist/install.mjs)
- [npm-dist/publish-npm-skill.mjs](npm-dist/publish-npm-skill.mjs)
- [skills/dashi-ppt/SKILL.md](skills/dashi-ppt/SKILL.md)
- [skills/dashi-ppt/project/assets/template-swiss.html](skills/dashi-ppt/project/assets/template-swiss.html)
- [skills/dashi-ppt/project/assets/vendor/editable-pptx-browser.js](skills/dashi-ppt/project/assets/vendor/editable-pptx-browser.js)
- [skills/dashi-ppt/project/layout-manifest.json](skills/dashi-ppt/project/layout-manifest.json)
- [skills/dashi-ppt/project/package-lock.json](skills/dashi-ppt/project/package-lock.json)
- [skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs](skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs)
- [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs](skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs)
- [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs](skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs)
- [skills/dashi-ppt/project/src/components/themes/generated-metadata.js](skills/dashi-ppt/project/src/components/themes/generated-metadata.js)
- [skills/dashi-ppt/project/src/prop-contract-core.mjs](skills/dashi-ppt/project/src/prop-contract-core.mjs)

</details>



This page defines the technical terms, abbreviations, and domain concepts used within the `dashi-ppt-skill` codebase. It serves as a bridge between natural language requirements and the underlying code implementation.

## Core Concepts

### Goal Specification (`goal.json`)
The primary input to the rendering pipeline. It is a JSON object that defines the deck's metadata (theme, title, language) and an array of slide objects.
*   **Implementation**: Validated by `validate-goal-spec.mjs`.
*   **Data Flow**: The AI Agent constructs this file; the system then uses it to drive the composition and rendering stages.
*   **Key Fields**: `themePack`, `slides`, `language`, `randomSeed`.

### Theme Pack
A curated collection of visual styles and layouts. The system currently supports 12 themes (`theme01` to `theme12`).
*   **Implementation**: Defined in `GENERATED_THEME_PACKS` within [skills/dashi-ppt/project/src/components/themes/generated-metadata.js:1-122]().
*   **Metadata**: Includes `displayName`, `scenario`, `audience`, and `pageCount`.

### Layout
A specific React component template within a theme. Each theme contains approximately 70-110 unique layouts.
*   **Code Entity**: Identified by a `layout` ID (e.g., `THEME01-001`) and a `key` (e.g., `theme01_page001`).
*   **Registry**: Managed in `GENERATED_THEME_PAGES` [skills/dashi-ppt/project/src/components/themes/generated-metadata.js:124-248]().

### Prop Contract
A schema-like definition that governs which properties (`props`) an agent can modify for a specific layout. It prevents agents from breaking the visual structure by restricting them to "safe" fields.
*   **Core Logic**: [skills/dashi-ppt/project/src/prop-contract-core.mjs]().
*   **Content vs. Decorative**: Contracts distinguish between content fields (editable text/media) and decorative fields (internal theme logic).

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Swiss Deck** | The internal name for the unified, cross-theme deck structure. | `validate-swiss-deck.mjs` |
| **Fill Plan** | A generated guide telling the Agent exactly which fields to fill and their character budgets. | `inspect-fillplan.mjs` |
| **Kicker** | A short, punchy label above a main title (common in editorial layouts). | `defaultProps.kicker` |
| **Media Slot** | A reserved position in a layout for an image or video. | `media-slots.mjs` |
| **Atomic Staging** | The process of installing the skill into a temporary directory before renaming it to the final destination to prevent corruption. | [npm-dist/install.mjs:89-93]() |

---

## Architecture: Natural Language to Code Entity Space

The following diagrams illustrate how high-level concepts map to specific files and functions within the codebase.

### 1. From User Intent to Deck Structure
This diagram shows how a user's request for a "10-page report" is transformed into a structured `goal.json` using the `scaffold` and `query` utilities.

```mermaid
graph TD
    User["User Intent (Natural Language)"] --> Agent["AI Agent (Claude/Doubao)"]
    
    subgraph "Selection & Structure Space"
        Agent -- "1. Query Layouts" --> Query["layout-query.mjs"]
        Query -- "Reads" --> Manifest["layout-manifest.json"]
        Agent -- "2. Create Skeleton" --> Scaffold["goal-scaffold.mjs"]
        Scaffold -- "Generates" --> FillPlan["goal.fill-plan.json"]
    end

    subgraph "Code Entity Space"
        FillPlan -- "Informs" --> GoalJSON["goal.json"]
        GoalJSON -- "Validated by" --> SpecVal["validate-goal-spec.mjs"]
    end
```
**Sources**: [skills/dashi-ppt/SKILL.md:75-78](), [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:57-81]()

### 2. The Prop Validation & Rendering Pipeline
This diagram tracks how raw text from the Agent is validated against "Contracts" before being rendered into the final HTML.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["Agent Provided Props (Text/Numbers)"]
    end

    subgraph "Contract Enforcement Space"
        Input --> SafeProps["write-safe-props.mjs"]
        SafeProps --> ContractCore["prop-contract-core.mjs"]
        ContractCore -- "Budget Check" --> CopyContract["copy-contract.mjs"]
    end

    subgraph "Code Entity Space"
        ContractCore --> Render["renderDeck.jsx"]
        Render --> ThemeMeta["generated-metadata.js"]
        ThemeMeta --> HTML["template-swiss.html"]
    end
```
**Sources**: [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:22-29](), [skills/dashi-ppt/project/src/components/themes/generated-metadata.js:133-212]()

---

## Implementation Details

### Copy Budgets
The system calculates `charLength` and visual-width folding to ensure text does not overflow its container.
*   **Function**: `getCopyBudgetsForLayout(layout)` [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:22-29]().
*   **Logic**: It recursively expands `copyKeyRoots` to find all fillable leaf nodes (strings/numbers) [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:55-60]().

### Media Staging (`media:stage`)
User-provided assets must be localized and optimized before they can be referenced in a `goal.json`.
*   **Process**:
    1.  **Detection**: Identifies file types (images/videos).
    2.  **Transformation**: Converts AVIF to compatible formats; extracts posters from videos.
    3.  **Manifesting**: Writes `.stage-media-manifest.json` for the Agent to reference relative paths.
*   **Source**: [skills/dashi-ppt/SKILL.md:105-107]().

### Exporting (PPTX/PDF)
The export process relies on a proprietary browser-side engine that maps HTML DOM nodes to PPTX shapes.
*   **Entry Point**: `npm run export:pptx`.
*   **Runtime Dependency**: `editable-pptx-browser.js`.
*   **Auth Flow**: Requires a local HTTPS preview server to bypass browser security restrictions for file generation.
*   **Source**: [README.md:164-169](), [skills/dashi-ppt/SKILL.md:97-98]().

---
**Sources**: 
- [README.md:1-169]()
- [skills/dashi-ppt/SKILL.md:1-115]()
- [skills/dashi-ppt/project/src/components/themes/generated-metadata.js:1-290]()
- [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:1-162]()
- [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:1-170]()
- [npm-dist/install.mjs:1-158]()