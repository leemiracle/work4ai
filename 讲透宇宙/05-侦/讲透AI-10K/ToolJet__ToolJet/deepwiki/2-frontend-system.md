<!-- source: DeepWiki mcp.deepwiki.com · repo ToolJet/ToolJet · page 2 Frontend System · fetched 2026-11-19 -->

# Frontend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/App/App.jsx](frontend/src/App/App.jsx)
- [frontend/src/RootRouter.jsx](frontend/src/RootRouter.jsx)
- [frontend/src/ToolJetUI/DateRangepicker/index.jsx](frontend/src/ToolJetUI/DateRangepicker/index.jsx)
- [frontend/src/_helpers/appUtils.js](frontend/src/_helpers/appUtils.js)
- [frontend/src/_helpers/utils.js](frontend/src/_helpers/utils.js)
- [frontend/src/index.jsx](frontend/src/index.jsx)
- [frontend/webpack.config.js](frontend/webpack.config.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [server/package-lock.json](server/package-lock.json)
- [server/package.json](server/package.json)
- [server/src/helpers/bootstrap.helper.ts](server/src/helpers/bootstrap.helper.ts)
- [server/src/main.ts](server/src/main.ts)
- [server/src/otel/tracing.ts](server/src/otel/tracing.ts)

</details>



The ToolJet Frontend System is a React-based application architecture that provides the user interface for building, managing, and viewing low-code applications. This document outlines the core architecture, component system, and styling approach that power the ToolJet frontend experience.

## Architecture Overview

The ToolJet frontend is built on React `18.2.0` [frontend/package.json:104]() and follows a component-based architecture with centralized state management using `zustand` [frontend/package.json:181](). It implements a visual app building paradigm where users can drag and drop components onto a canvas, configure their properties, and connect them to data sources.

### Natural Language to Code Entity Mapping

The following diagram bridges system concepts to their specific implementation entities in the codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Builder["App Builder"]
        Dash["Management Dashboard"]
        State["Application State"]
        Resolver["Expression Resolver"]
        Environment["Edition Management"]
    end

    subgraph "Code Entity Space"
        AppBuilderJS["AppBuilder.jsx"]
        HomePageJS["HomePage/index.jsx"]
        CurrentStateStore["_stores/currentStateStore.js"]
        ResolveReferences["_helpers/utils.js:resolveReferences"]
        NormalModuleReplacementPlugin["webpack.config.js:NormalModuleReplacementPlugin"]
    end

    Builder --- AppBuilderJS
    Dash --- HomePageJS
    State --- CurrentStateStore
    Resolver --- ResolveReferences
    Environment --- NormalModuleReplacementPlugin
```

Sources:
- [frontend/src/App/App.jsx:8-18]()
- [frontend/src/_helpers/utils.js:195-202]()
- [frontend/webpack.config.js:60-70]()
- [frontend/package.json:181]()

## Core Frontend Subsystems

The frontend is divided into several specialized modules, each handled in detail by child pages.

### App Builder
The central editor interface where users build applications. It manages the application structure, page management, and real-time collaboration via `yjs` [frontend/package.json:174]() and `y-websocket` [frontend/package.json:173]().
For details, see [App Builder](#2.1).

### Component Library
ToolJet uses a `WidgetManager` [frontend/src/_helpers/appUtils.js:5]() to handle the UI component library. The library includes built-in components defined in `componentTypes` [frontend/src/_helpers/appUtils.js:5]() and supports dynamic metadata building via `buildComponentMetaDefinition` [frontend/src/_helpers/appUtils.js:191]().
For details, see [Component Library](#2.2).

### App Management Dashboard
The `HomePage` component [frontend/src/App/App.jsx:8]() serves as the entry point for users to organize apps into folders, manage workspace settings, and handle app import/export flows. It includes specialized views like `SwitchWorkspacePage` [frontend/src/App/App.jsx:18]().
For details, see [App Management Dashboard](#2.3).

### Workflows Editor
A specialized interface for building backend automation logic, featuring an execution engine that uses Server-Sent Events (SSE) via `@microsoft/fetch-event-source` [frontend/package.json:22]().
For details, see [Workflows Editor](#2.4).

### ToolJet Database UI
The built-in interface for managing the internal ToolJet Database [frontend/src/App/App.jsx:9](). It provides a table browser and query editor for managing PostgREST-backed data.
For details, see [ToolJet Database UI](#2.5).

## Component Rendering and Resolution

ToolJet implements a powerful system for resolving dynamic values and binding data. The `resolveReferences` function [frontend/src/_helpers/utils.js:195]() is the core engine that evaluates JavaScript expressions wrapped in double curly braces `{{ }}`.

### Expression Evaluation Flow

The system uses a scoped `Function` constructor to evaluate code while providing access to the application state (queries, components, globals, etc.) [frontend/src/_helpers/utils.js:104-122]().

```mermaid
flowchart LR
    Input["String with '{{queries.getData.data}}'"] --> Regex["Regex Match: /\\{\\{.+?\\}\\}/g"]
    Regex --> resolveCode["resolveCode()"]
    resolveCode --> NativeEval["Function(variables, components, queries, ...)"]
    NativeEval --> State["currentStateStore"]
    State --> Result["Resolved Value"]
```

Sources:
- [frontend/src/_helpers/utils.js:93-146]()
- [frontend/src/_helpers/utils.js:147-169]()

## Build and Styling Approach

### Build System
The project uses `webpack` [frontend/webpack.config.js:112]() with a configuration that handles environment-specific builds (CE vs EE vs Cloud). A `NormalModuleReplacementPlugin` is used to swap restricted modules (e.g., `@ee/` or `@cloud/`) with an `emptyModule` for the Community Edition [frontend/webpack.config.js:60-70]().

### Styling
ToolJet employs a combination of:
- **Sass (SCSS):** Global themes and component-specific styles [frontend/src/App/App.jsx:21]().
- **Tailwind CSS:** For utility-first styling [frontend/package.json:164]().
- **UI Primitives:** Integration with `react-bootstrap` [frontend/package.json:113]() and `@radix-ui/react-*` primitives [frontend/package.json:24-42]().

Sources:
- [frontend/webpack.config.js:1-112]()
- [frontend/package.json:24-47, 164]()
- [frontend/src/App/App.jsx:21-24]()

## Frontend State Stores

State management is centralized using `zustand`. The system maintains several specialized stores to ensure high performance and reactive updates.

| Store Name | Primary Responsibility | Code Entity |
| :--- | :--- | :--- |
| **App Data Store** | App metadata and global configuration | `useAppDataStore` [frontend/src/_helpers/utils.js:8]() |
| **Current State Store** | Runtime values of components and queries | `state` (passed to resolver) [frontend/src/_helpers/utils.js:209]() |
| **Keyboard Shortcut Store** | Global hotkey management | `useKeyboardShortcutStore` [frontend/src/_helpers/utils.js:12]() |

Sources:
- [frontend/src/_helpers/utils.js:8-12]()
- [frontend/package.json:181]()

---
*For more information on specific frontend areas, please navigate to the child pages listed in the sidebar.*

---

