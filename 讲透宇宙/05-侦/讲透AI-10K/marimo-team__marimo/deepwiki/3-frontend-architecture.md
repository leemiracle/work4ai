<!-- source: DeepWiki mcp.deepwiki.com · repo marimo-team/marimo · page 3 Frontend Architecture · fetched 2026-11-19 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_design_md.yaml](.github/workflows/test_design_md.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DESIGN.md](DESIGN.md)
- [Makefile](Makefile)
- [frontend/e2e-tests/playwright-container-proxy.cjs](frontend/e2e-tests/playwright-container-proxy.cjs)
- [frontend/e2e-tests/visual-regression.container.config.ts](frontend/e2e-tests/visual-regression.container.config.ts)
- [frontend/islands/vite.config.mts](frontend/islands/vite.config.mts)
- [frontend/package.json](frontend/package.json)
- [frontend/src/__tests__/__snapshots__/CellStatus.test.tsx.snap](frontend/src/__tests__/__snapshots__/CellStatus.test.tsx.snap)
- [frontend/src/components/editor/actions/useCellActionButton.tsx](frontend/src/components/editor/actions/useCellActionButton.tsx)
- [frontend/src/components/editor/cell/CellStatus.tsx](frontend/src/components/editor/cell/CellStatus.tsx)
- [frontend/src/components/editor/cell/code/cell-editor.tsx](frontend/src/components/editor/cell/code/cell-editor.tsx)
- [frontend/src/components/tracing/tracing-spec.ts](frontend/src/components/tracing/tracing-spec.ts)
- [frontend/src/core/cells/__tests__/__snapshots__/cells.test.ts.snap](frontend/src/core/cells/__tests__/__snapshots__/cells.test.ts.snap)
- [frontend/src/core/cells/__tests__/cell.test.ts](frontend/src/core/cells/__tests__/cell.test.ts)
- [frontend/src/core/cells/__tests__/cells.test.ts](frontend/src/core/cells/__tests__/cells.test.ts)
- [frontend/src/core/cells/__tests__/utils.test.ts](frontend/src/core/cells/__tests__/utils.test.ts)
- [frontend/src/core/cells/cell.ts](frontend/src/core/cells/cell.ts)
- [frontend/src/core/cells/cells.ts](frontend/src/core/cells/cells.ts)
- [frontend/src/core/cells/types.ts](frontend/src/core/cells/types.ts)
- [frontend/src/core/cells/utils.ts](frontend/src/core/cells/utils.ts)
- [frontend/src/core/codemirror/__tests__/__snapshots__/setup.test.ts.snap](frontend/src/core/codemirror/__tests__/__snapshots__/setup.test.ts.snap)
- [frontend/src/core/codemirror/__tests__/setup.test.ts](frontend/src/core/codemirror/__tests__/setup.test.ts)
- [frontend/src/core/codemirror/cells/extensions.ts](frontend/src/core/codemirror/cells/extensions.ts)
- [frontend/src/core/codemirror/cm.ts](frontend/src/core/codemirror/cm.ts)
- [frontend/src/core/codemirror/keymaps/__tests__/keymaps.test.ts](frontend/src/core/codemirror/keymaps/__tests__/keymaps.test.ts)
- [frontend/src/core/codemirror/keymaps/__tests__/vimrc.test.ts](frontend/src/core/codemirror/keymaps/__tests__/vimrc.test.ts)
- [frontend/src/core/codemirror/keymaps/keymaps.ts](frontend/src/core/codemirror/keymaps/keymaps.ts)
- [frontend/src/core/codemirror/keymaps/vim.ts](frontend/src/core/codemirror/keymaps/vim.ts)
- [frontend/src/core/codemirror/keymaps/vimrc.ts](frontend/src/core/codemirror/keymaps/vimrc.ts)
- [frontend/src/core/codemirror/vim/cursor-visibility.ts](frontend/src/core/codemirror/vim/cursor-visibility.ts)
- [frontend/src/core/islands/utils.ts](frontend/src/core/islands/utils.ts)
- [frontend/src/stories/cell.stories.tsx](frontend/src/stories/cell.stories.tsx)
- [frontend/vite.config.mts](frontend/vite.config.mts)
- [package.json](package.json)
- [packages/llm-info/package.json](packages/llm-info/package.json)
- [packages/lsp/package.json](packages/lsp/package.json)
- [packages/smart-cells/package.json](packages/smart-cells/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/generate-design-md.ts](scripts/generate-design-md.ts)

</details>





## Purpose and Scope

This document outlines the architecture of marimo's frontend, a React/TypeScript single-page application. It covers key concepts like the build system (including the monorepo structure), state management using Jotai, the component layout with CodeMirror integration, and real-time backend connectivity through WebSocket. For detailed technical explanations on each topic, please refer to the linked child pages.

## Overview

The marimo frontend delivers an interactive notebook environment enabling editing, executing, and viewing reactive Python notebook cells. Built mainly with React and TypeScript, it emphasizes modular, reactive components and seamless synchronization with the backend kernel.

### High-Level Frontend Architecture

```mermaid
graph TB
  subgraph "Frontend Application"
    Mount["mount() Entry Point\n(frontend/src/mount.tsx)"]
    ThemeProvider["ThemeProvider"]
    Provider["Jotai Provider (store)"]
    MarimoApp["MarimoApp\n(core/MarimoApp.tsx)"]

    subgraph "App Components"
      EditApp["EditApp\n(core/edit-app.tsx)"]
      RunApp["RunApp\n(core/run-app.tsx)"]
      AppContainer["AppContainer\n(components/editor/app-container.tsx)"]
      CellsRenderer["CellsRenderer\n(cell-array / renderers)"]
      CellArray["CellArray\n(components/editor/renderers/cell-array.tsx)"]
      CellEditor["CellEditor\n(CodeMirror wrappers)"]
    end

    Mount --> Provider --> ThemeProvider --> MarimoApp
    MarimoApp -->|render| EditApp
    MarimoApp -->|render| RunApp
    EditApp --> AppContainer --> CellsRenderer --> CellArray --> CellEditor
  end
```

**Sources:** [frontend/src/mount.tsx:80-130](), [frontend/src/core/edit-app.tsx:1-199](), [frontend/src/core/run-app.tsx:1-117](), [frontend/src/components/editor/app-container.tsx:1-63](), [frontend/src/components/editor/renderers/cell-array.tsx:1-201]()

## Build System and Package Structure

### Monorepo and Workspace Layout

The marimo frontend is part of a pnpm-based monorepo orchestrated with Turbo. It combines multiple related packages organized for reuse and modularity:

| Package                         | Purpose                                     | Location             |
|--------------------------------|---------------------------------------------|----------------------|
| `@marimo-team/frontend`         | Main React/TypeScript frontend app          | `frontend/`          |
| `@marimo-team/lsp`              | Language Server Protocol WebSocket bridge   | `packages/lsp/`      |
| `@marimo-team/marimo-api`       | Generated OpenAPI client/types               | `packages/openapi/`  |
| `@marimo-team/smart-cells`      | Parsing and analyzing specialized cells     | `packages/smart-cells/` |
| `@marimo-team/llm-info`         | Large Language Model provider metadata       | `packages/llm-info/` |

These packages enable a modular codebase where the frontend imports LSP bridges and API types separately from backend logic.

### Build Tooling

- **Vite** is the main bundler and dev server with React integration.
- **Turbo** orchestrates builds and tasks across the monorepo.
- Support exists for specialized "islands" builds which enable partial hydration of React components as interactive islands embedded in static content.
- Script commands include `dev`, `build`, `build:watch`, `test`, and `lint`.

For a deep dive into the build system, workspace layout, Turbo orchestration, Vite configuration, and islands build process, see [Frontend Build System and Monorepo](#3.1).

**Sources:** [frontend/package.json:165-185](), [pnpm-workspace.yaml:1-54]()

## State Management with Jotai

Marimo uses **Jotai**, an atomic React state management library, to manage reactive state throughout the frontend.

### Core Notebook State Atom (`notebookAtom`)

The central state atom, `notebookAtom`, holds the entire notebook state, defined as:

- `cellIds`: ordered, possibly multi-column notebook cell IDs (`MultiColumn<CellId>`).
- `cellData`: cell view state containing source code, configuration, etc.
- `cellRuntime`: transient execution state like status and outputs.
- `cellHandles`: React refs to cell editor instances.
- `history`: undo stack for deletions and moves.
- `scrollKey`: anchor for programmatic scrolling.
- `cellLogs`: recorded kernel messages per cell.
- `untouchedNewCells`: tracks newly created cells with code hidden initially.

```typescript
export interface NotebookState {
  cellIds: MultiColumn<CellId>;
  cellData: Record<CellId, CellData>;
  cellRuntime: Record<CellId, CellRuntimeState>;
  cellHandles: Record<CellId, React.RefObject<CellHandle | null>>;
  history: HistoryEntry[];
  scrollKey: CellId | null;
  cellLogs: CellLog[];
  untouchedNewCells: Set<CellId>;
}
```

### State Modification and Actions

State is updated through a reducer + typed actions pattern. Actions cover creating, deleting, moving, running cells, and updating configurations. Derived atoms derive computed info efficiently.

### State Flow Diagram

```mermaid
graph LR
  ReactComponents["React Components"] -->|Dispatch| Actions["Typed Actions via useActions()"]
  Actions --> Reducer["Reducer with state transition logic"]
  Reducer --> notebookAtom["notebookAtom (core/cells/cells.ts)"]
  notebookAtom --> ReactComponents
```

**Sources:** [frontend/src/core/cells/cells.ts:87-125,198-235](), [frontend/src/core/cells/__tests__/cells.test.ts:119-236]()

## Component Architecture and Lifecycle

### Cell Rendering and Editor Integration

- Each cell is a React component rendering a notebook cell.
- For code cells, `CellEditor` wraps **CodeMirror 6** configured with:

  - Language adapters for Python, Markdown, SQL, etc.
  - Extensions for autocompletion, linting, keymaps, and AI features.
  - Real-time collaboration using Loro CRDTs.

- The editor manages lifecycle states including mounting, loading serialized state, editing, and reflecting execution status.

### Editor Initialization and Execution Flow

```mermaid
stateDiagram-v2
    [*] --> Created : createNewCell()
    Created --> InitEditor : Component mounts
    InitEditor --> EditorReady : setupCodeMirror() with extensions
    EditorReady --> Idle : User editing ready
    Idle --> Queued : runCell() requested
    Queued --> Running : Kernel starts execution
    Running --> Idle : Execution complete, outputs updated
```

### Cell Component Actions

The frontend exposes actions as React hooks and buttons via `useCellActionButtons()` including:

| Action      | Purpose                                 |
|-------------|-----------------------------------------|
| Run Cell    | Execute cell on backend kernel          |
| Split Cell  | Split cell at cursor position           |
| Hide Code   | Toggle code visibility per cell         |
| Format Code | Beautify code via integrated formatter  |

These interact with the notebookAtom state and send mutations to the backend.

**Sources:** [frontend/src/components/editor/cell/code/cell-editor.tsx:59-187](), [frontend/src/components/editor/actions/useCellActionButton.tsx:80-217]()

## Integration with Backend Kernel and WebSocket

### WebSocket Kernel Connection

The frontend maintains a persistent WebSocket connection to the backend kernel via `useMarimoKernelConnection`. Responsibilities include:

- Managing kernel session lifecycle and reconnections.
- Sending cell execution requests in batch or individually.
- Streaming incremental output and execution state messages.
- Synchronizing runtime cell statuses (queued, running, idle).

### Execution Message Flow

```mermaid
sequenceDiagram
  participant UI as React Components
  participant State as notebookAtom
  participant WS as WebSocketClient
  participant Kernel as Python Kernel

  UI->>State: Action dispatch (run cell or update code)
  State->>WS: Send kernel request (run/interrupt/etc.)
  WS->>Kernel: Forward message to backend kernel
  Kernel-->>WS: Stream cell execution output messages
  WS-->>State: handleCellMessage updates Jotai state
  State-->>UI: React re-renders cells with new output/runtime status
```

This bi-directional real-time protocol enables reactive and synchronous notebook editing and execution feedback.

**Sources:** [frontend/src/core/edit-app.tsx:59-194](), [frontend/src/core/run-app.tsx:41-117](), [frontend/src/core/cells/cells.ts:28-30]()

## Configuration and UI Integration

- User preferences and app configuration are modeled as React atoms and schemas using Zod-based validation.
- Configuration UIs interact through `UserConfigForm` and `AppConfigForm` components allowing runtime updates.
- Config changes are persisted and propagated to the backend to maintain sync.

See [Configuration UI](#3.4) for detailed documentation.

**Sources:** [frontend/src/core/config/config-schema.ts](), [frontend/src/components/editor/cell/code/cell-editor.tsx:119-120]()

## Layout, Panels, and Navigation

The app shell includes:

- Sidebar, footer, and panel components for navigation between notebooks, files, and tools.
- File explorer and tree panel for browsing projects.
- Home gallery and notebook listing pages.
- Keyboard navigation and global hotkeys via React context.

Refer to [App Shell, Panels, and Navigation](#3.5) for full coverage.

## Testing and Quality

The frontend has comprehensive unit and integration tests using Vitest, covering:

- State management reducers and actions.
- Editor integration and CodeMirror extension behaviors.
- UI components and interaction workflows.

Mock stores and simulated kernel message handlers enable isolated environment-independent tests.

**Sources:** [frontend/src/core/cells/__tests__/cells.test.ts](), [frontend/package.json:171-181]()

---

## Child Pages for Detailed Exploration

- **[Frontend Build System and Monorepo](#3.1):** Covers monorepo setup, Turbo, Vite config, and islands partial hydration builds.
- **[Code Editor, LSP, and Debugger](#3.2):** Details CodeMirror integration, language servers, LSP bridge, and debugger UI.
- **[Cell State Management and Rendering](#3.3):** Explains `notebookAtom`, cell lifecycle, Jotai actions, layout renderers, and cell editor components.
- **[Configuration UI](#3.4):** Documents React forms for user/app config, validation, override logic, and backend syncing.
- **[App Shell, Panels, and Navigation](#3.5):** Describes app chrome, sidebars, panels, file explorer, home screen, and keyboard navigation.
- **[Frontend Networking and Kernel Connection](#3.6):** Covers request layers, OpenAPI types, WebSocket kernel connection lifecycle, and message protocols.

---

# Terminology Diagram Bridging Natural Language and Code Entities

```mermaid
graph LR
  UI["User Interface\n(React Components)"] --> EditApp["EditApp (core/edit-app.tsx)"]
  UI --> RunApp["RunApp (core/run-app.tsx)"]
  EditApp --> NotebookView["NotebookBanner + CellArray"]
  NotebookView --> CellComponent["Cell + CellEditor"]
  CellEditor --> CodeMirrorConfig["setupCodeMirror() (core/codemirror/cm.ts)"]

  StateManagement["Jotai State Management"] --> notebookAtom["notebookAtom (core/cells/cells.ts)"]
  notebookAtom --> Actions["Actions and Reducer (core/cells/cells.ts)"]
  Actions --> ReactUpdate["React Components"]

  BackendWS["Backend WebSocket Connection"] --> useMarimoKernelConnection["useMarimoKernelConnection (core/websocket/useMarimoKernelConnection.ts)"]
  useMarimoKernelConnection --> notebookAtom

  ConfigUI["Config UI"] --> UserConfigForm["UserConfigForm"]
  ConfigUI --> AppConfigForm["AppConfigForm"]

  UI --> ConfigUI
  UI --> StateManagement
  UI --> BackendWS
```

This diagram connects high-level natural language concepts to core code artifacts, clarifying the system layout:

- React UI components (EditApp, RunApp, CellEditor)
- Jotai state atom (`notebookAtom`) and actions in `core/cells/cells.ts`
- Backend WebSocket connection lifecycle in `useMarimoKernelConnection`
- Configuration UI components `UserConfigForm` and `AppConfigForm`

---

This high-level overview describes how React components interact with Jotai for state management, connect via WebSocket to backend kernel sessions, and handle user configuration through dedicated form UIs. Each major area is detailed in its respective child page.

# Sources

- [frontend/src/mount.tsx:1-130]()
- [frontend/src/core/edit-app.tsx:1-199]()
- [frontend/src/core/run-app.tsx:1-117]()
- [frontend/src/components/editor/app-container.tsx:1-63]()
- [frontend/src/components/editor/renderers/cell-array.tsx:1-201]()
- [frontend/src/core/cells/cells.ts:1-225,87-124,198-236]()
- [frontend/src/components/editor/cell/code/cell-editor.tsx:59-187](), [frontend/src/components/editor/actions/useCellActionButton.tsx:80-217]()
- [frontend/package.json:165-185]()
- [pnpm-workspace.yaml:1-54]()
- [frontend/src/core/codemirror/cm.ts:1-208]()
- [frontend/src/core/cells/__tests__/cells.test.ts:110-236]()
- [frontend/src/core/edit-app.tsx:59-194]()
- [frontend/src/core/run-app.tsx:41-117]()

---

