<!-- source: DeepWiki mcp.deepwiki.com · repo chrismaltby/gb-studio · page 2 Architecture · fetched 2026-11-12 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/apps/gb-studio-cli/gb-studio-cli.ts
- src/apps/gb-studio/main.ts
- src/apps/gb-studio/project/initProject.ts
- src/apps/gbs-music-web/store/rootReducer.ts
- src/components/debugger/DebuggerRomUsage.tsx
- src/lib/compiler/buildProject.ts
- src/lib/compiler/buildResult.ts
- src/lib/compiler/buildRunner.ts
- src/lib/compiler/buildUsage.ts
- src/lib/compiler/buildWorker.ts
- src/lib/electron/dialog/confirmDeleteVariable.ts
- src/renderer/lib/api/setup.ts
- src/renderer/lib/workers/VariableUses.worker.ts
- src/renderer/lib/workers/variableUses.ts
- src/store/configureStore.ts
- src/store/features/buildGame/buildGameActions.ts
- src/store/features/debugger/debuggerState.ts
- src/store/features/entities/entitiesActions.ts
- src/store/features/music/musicListeners.ts
- src/store/features/project/projectActions.ts
- src/store/listenerMiddleware.ts
- src/store/rootReducer.ts
- test/__mocks__/apiMock.ts
- test/compiler/buildProject.test.ts
- test/compiler/buildRunner.test.ts
- test/compiler/buildUsage.test.ts
- test/compiler/buildWorker.test.ts
- test/main/main.test.ts
- test/store/features/buildGame/buildGameActions.test.ts
- test/store/features/entities/entitiesActions.test.ts
- test/store/features/music/musicListeners.test.ts
- test/store/features/soundfx/soundfxMiddleware.test.ts
- test/store/middleware.test.ts

</details>



This document provides a high-level overview of the core architecture of GB Studio, outlining how the desktop application framework, state management, and UI subsystems are structured. GB Studio is architected as an Electron desktop application running a React and Redux-based frontend that communicates with native main process services and a C-based compilation toolchain.

As this is a parent architecture page, detailed technical breakdowns of specific layers are delegated to dedicated child pages:
- For the underlying desktop shell, IPC surface, and window management, see [Electron Application Architecture](#2.1).
- For details regarding store configuration, entity adapters, and middleware pipelines, see [Redux State Management](#2.2).
- For information on primitive elements, virtualized lists, and design system components, see [UI Component Library](#2.3).

## High-Level System Architecture

GB Studio separates concerns across multiple distinct layers, moving from the user interface and reactive state down to project asset management and the ROM compilation pipeline.

```mermaid
graph TB
    subgraph "Presentation Layer"
        UI["React UI Components"]
        UIComp["UI Component Library"]
    end

    subgraph "State & Data Layer"
        Store["Redux Store"]
        Middleware["Custom Middleware & Listeners"]
    end

    subgraph "Desktop Shell Layer"
        Renderer["Renderer Process"]
        Main["Electron Main Process"]
        IPC["IPC & Preload Bridge"]
    end

    subgraph "Compilation & Engine Layer"
        Compiler["Build Pipeline & Workers"]
        GBDK["GBDK Toolchain & GBVM"]
    end

    UI --> Store
    UIComp --> UI
    Store --> Middleware
    Renderer --> IPC
    IPC --> Main
    Main --> Compiler
    Compiler --> GBDK
```

Sources:
- [src/store/configureStore.ts:1-34]()
- [src/apps/gb-studio/main.ts:1-166]()
- [src/renderer/lib/api/setup.ts:1-211]()

---

## 2.1. Electron Application Architecture

GB Studio is structured around an Electron multi-process architecture consisting of a privileged **Main Process** and isolated **Renderer Processes**. The main process (`src/apps/gb-studio/main.ts`) manages application lifecycles, native window creation (such as project editors, splash screens, and preferences), file system interactions, and background task orchestration [src/apps/gb-studio/main.ts:1-166]().

Communication between the renderer and main processes is handled securely via an IPC API bridge (`src/renderer/lib/api/setup.ts`), which exposes typed invocation methods for opening files, triggering builds, and listening to workspace events [src/renderer/lib/api/setup.ts:186-211]().

For deep technical details on window management, menu registration, preload scripts, and the complete IPC API surface, see [Electron Application Architecture](#2.1).

Sources:
- [src/apps/gb-studio/main.ts:1-166]()
- [src/renderer/lib/api/setup.ts:1-211]()

---

## 2.2. Redux State Management

State across the application is managed via a centralized Redux Toolkit store configured in `src/store/configureStore.ts`. The store coordinates normalized entity states (scenes, actors, triggers, assets), editor interaction states, and asynchronous workflows [src/store/configureStore.ts:1-34]().

A suite of custom middleware intercepts actions to synchronize state changes with the Electron main process, manage sound effects, handle throttling, and execute asset pipelines [src/store/configureStore.ts:3-33](). Project actions handle serialization, asynchronous project loading, and entity denormalization [src/store/features/project/projectActions.ts:49-84]().

For comprehensive information on store configuration, root reducers, entity adapters, and listener middleware, see [Redux State Management](#2.2).

Sources:
- [src/store/configureStore.ts:1-41]()
- [src/store/features/project/projectActions.ts:1-248]()

---

## 2.3. UI Component Library

The user interface relies on a robust library of primitive components, hooks, and styled primitives located under `src/components/ui`. These include virtualized lists (`FlatList`), input controls, buttons, menus, split panes, and themed wrappers designed to maintain consistent styling across all editor windows.

Components integrate directly with Redux selectors and action dispatchers to provide responsive visual feedback during world editing, script authoring, and asset inspection.

For complete documentation on UI primitives, icons, forms, and Storybook stories, see [UI Component Library](#2.3).

Sources:
- [src/store/configureStore.ts:1-41]()

---

