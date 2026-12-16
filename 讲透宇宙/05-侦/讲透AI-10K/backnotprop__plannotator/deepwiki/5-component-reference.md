<!-- source: DeepWiki mcp.deepwiki.com · repo backnotprop/plannotator · page 5 Component Reference · fetched 2026-11-19 -->

# Component Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bun.lock](bun.lock)
- [docs/agent-guides/guides-and-shared-ui.md](docs/agent-guides/guides-and-shared-ui.md)
- [packages/core/package.json](packages/core/package.json)
- [packages/ui/HANDOFF.md](packages/ui/HANDOFF.md)
- [packages/ui/README.md](packages/ui/README.md)
- [packages/ui/package.json](packages/ui/package.json)

</details>



This section provides technical reference documentation for the internal workspace packages that implement Plannotator's core logic: React component libraries, application state management, HTTP servers, shared data types, utility functions, and AI runtime modules.

The Component Reference covers monorepo packages (`packages/*`), rather than agent integration plugins (`apps/*`). For plugin-level documentation, see the [Plugin Reference](#7). For architectural context on how these packages are assembled and deployed, see the [Architecture](#3) section.

---

## Packages Covered

The monorepo divides core logic into several installable and internal workspace packages:

| Sub-page | Package name | Workspace path | Description |
|---|---|---|---|
| [UI Components](#5.1) | `@plannotator/ui` | `packages/ui` | Reusable React components, themes, markdown rendering, and `configurePlannotatorUI` [packages/ui/package.json:2-35]() |
| [Editor Application](#5.2) | `@plannotator/editor` | `packages/editor` | Plan review application state, orchestration, and API wiring [packages/ui/package.json:41-47]() |
| [Review Editor](#5.3) | `@plannotator/review-editor` | `packages/review-editor` | Code diff review app, dockview panels, and `DiffViewer` [apps/guides-show/package.json:41]() |
| [Server API](#5.4) | `@plannotator/server` | `packages/server` | Local Bun HTTP server implementations for plan, review, and inbox |
| [Data Types](#5.5) | `@plannotator/core` | `packages/core` | Zero-dependency, browser-safe core utilities and types [packages/ui/HANDOFF.md:10-11]() |
| [Utilities and Shared Packages](#5.6) | `@plannotator/references` & shared utils | `packages/references` | Adapters for GitHub, GitLab, Linear, and storage/export helpers |
| [AI Runtime and Agent Jobs](#5.7) | `@plannotator/ai` | `packages/ai` | AI provider adapters, agent job runner, and review automation |

Sources: [packages/ui/package.json:2-38](), [packages/core/package.json:1-73](), [packages/ui/HANDOFF.md:10-22]()

---

## Package Dependency Graph

The following diagram maps high-level component layers (Natural Language Space) directly to their underlying workspace packages and entry points (Code Entity Space).

Title: Package Dependency and Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        CoreTypes["Core Types & Utilities"]
        UIComp["UI Component Library"]
        PlanEditor["Plan Review Editor"]
        CodeReview["Code Review Editor"]
        ServerAPI["Local HTTP Servers"]
        AIRuntime["AI Agent Runtime"]
    end

    subgraph "Code Entity Space"
        PkgCore["@plannotator/core\n(packages/core/index.ts)"]
        PkgUi["@plannotator/ui\n(packages/ui/configure.ts)"]
        PkgEditor["@plannotator/editor\n(packages/editor/App.tsx)"]
        PkgReview["@plannotator/review-editor\n(packages/review-editor/App.tsx)"]
        PkgServer["@plannotator/server\n(packages/server/index.ts)"]
        PkgAI["@plannotator/ai\n(packages/ai/index.ts)"]
    end

    CoreTypes --> PkgCore
    UIComp --> PkgUi
    PlanEditor --> PkgEditor
    CodeReview --> PkgReview
    ServerAPI --> PkgServer
    AIRuntime --> PkgAI

    PkgUi --> PkgCore
    PkgEditor --> PkgUi
    PkgEditor --> PkgCore
    PkgReview --> PkgUi
    PkgReview --> PkgCore
    PkgServer --> PkgCore
    PkgAI --> PkgCore
```

Sources: [packages/ui/package.json:67-88](), [packages/core/package.json:1-73](), [packages/ui/HANDOFF.md:37-47]()

---

## Sub-page to Code Entity Map

The following diagram details how individual subsystem concepts map directly to concrete files, hooks, and modules across the codebase.

Title: Sub-page to Code Entity Mapping

```mermaid
graph LR
    subgraph "Sub-pages"
        p51["5.1 UI Components"]
        p52["5.2 Editor Application"]
        p53["5.3 Review Editor"]
        p54["5.4 Server API"]
        p55["5.6 Utilities"]
        p57["5.7 AI Runtime"]
    end

    subgraph "Code Entities"
        Viewer["Viewer.tsx\n(packages/ui/components)"]
        Configure["configurePlannotatorUI\n(packages/ui/configure.ts)"]
        EditorApp["App.tsx\n(packages/editor)"]
        ReviewApp["App.tsx\n(packages/review-editor)"]
        ServerIndex["server/index.ts\n(packages/server)"]
        References["@plannotator/references\n(packages/references)"]
        AiRuntime["ai-runtime.ts\n(packages/ai)"]
    end

    p51 --> Viewer
    p51 --> Configure
    p52 --> EditorApp
    p53 --> ReviewApp
    p54 --> ServerIndex
    p55 --> References
    p57 --> AiRuntime
```

Sources: [packages/ui/package.json:5-35](), [packages/ui/HANDOFF.md:10-30](), [packages/core/package.json:1-73]()

---

## Sub-page Summaries

### 5.1 — UI Components
Covers `@plannotator/ui` (`packages/ui`), providing markdown rendering, theme management, the annotation toolbar/toolstrip, settings panes, table of contents, decision controls, image zooming, and diagram views. It also details the `configurePlannotatorUI` seam pattern that allows external applications (such as commercial Workspaces) to bind custom backend logic [packages/ui/HANDOFF.md:1-44].

For details, see [UI Components](#5.1).
Sources: [packages/ui/package.json:1-38](), [packages/ui/HANDOFF.md:1-44]()

### 5.2 — Editor Application
Covers `@plannotator/editor` (`packages/editor`), managing plan review state, interaction loops with `/api/plan`, `/api/approve`, and `/api/deny`, keyboard shortcuts, feedback document wiring, and WebMCP document tools.

For details, see [Editor Application](#5.2).
Sources: [bun.lock:61-84](), [packages/ui/HANDOFF.md:20-22]()

### 5.3 — Review Editor
Covers `@plannotator/review-editor` (`packages/review-editor`), providing the dockview workspace workspace (`ReviewApp`), `DiffViewer`, `AllFilesCodeView`, `FileTree`, and review sidebar components for managing git patches and review decisions.

For details, see [Review Editor](#5.3).
Sources: [apps/guides-show/package.json:41]()

### 5.4 — Server API
Covers HTTP endpoints exposed by plan, review, annotate, inbox, and paste servers located in `packages/server`. Documents shared handlers, reference handlers, and request/response payload schemas.

For details, see [Server API](#5.4).
Sources: [apps/hook/package.json:31]()

### 5.5 — Data Types
Covers shared core types exported by `@plannotator/core` (`packages/core`), including `Annotation`, `Block`, `EditorMode`, `ImageAttachment`, `Frontmatter`, `CodeAnnotation`, `DiffFile`, `GitContext`, and inbox-related data models.

For details, see [Data Types](#5.5).
Sources: [packages/core/package.json:1-73]()

### 5.6 — Utilities and Shared Packages
Covers critical utility modules such as `parseMarkdownToBlocks`, annotation exporters, sharing mechanisms, browser launchers, storage management, and reference adapters (`@plannotator/references`) for GitHub, GitLab, and Linear.

For details, see [Utilities and Shared Packages](#5.6).
Sources: [packages/core/package.json:1-73]()

### 5.7 — AI Runtime and Agent Jobs
Covers `@plannotator/ai` and the agent job execution engine, detailing provider adapters (Claude Agent SDK, OpenCode SDK, Codex app-server), review job runners (`claude-review`, `codex-review`), agent tab components, and chat utilities (`useAIChat`).

For details, see [AI Runtime and Agent Jobs](#5.7).
Sources: [bun.lock:8-10](), [apps/opencode-plugin/package.json:59]()

---

