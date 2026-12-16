<!-- source: DeepWiki mcp.deepwiki.com · repo Owl4444/jsdeob-workbench · page 2 Client Application · fetched 2026-11-16 -->

# Client Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/css/styles.css](client/css/styles.css)
- [client/index.html](client/index.html)
- [client/js/app.js](client/js/app.js)

</details>



The client application forms the browser-based frontend of the JS Deobfuscation Workbench. It provides a multi-panel, responsive workspace for loading, analyzing, transforming, and refactoring obfuscated JavaScript code [client/index.html:14-126](). The frontend architecture relies on a structured DOM layout [client/index.html:1-127](), a robust set of CSS variables and utility classes for a dark-themed UI [client/css/styles.css:1-63](), and central orchestration via the `App` singleton module [client/js/app.js:5-33]().

This page provides a high-level architectural overview of the browser frontend, outlining its page structure, styling system, core module responsibilities, and how individual subsystems communicate.

```mermaid
graph TD
    UI[""HTML Shell (client/index.html)""] --> CSS[""Styles (client/css/styles.css)""]
    UI --> App[""App Controller (client/js/app.js)""]
    
    App --> EditorMgr[""EditorManager""]
    App --> RecipeMgr[""RecipeManager""]
    App --> ASTViewer[""ASTViewer & ScopeAnalyzer""]
    App --> StringDecoder[""StringDecoder""]
    App --> API[""API & Worker Layer""]

    subgraph "Child Pages"
        EditorMgr -.-> Child22[""2.2 Editors""]
        RecipeMgr -.-> Child23[""2.3 Recipe Chain Manager""]
        ASTViewer -.-> Child24[""2.4 Analysis Tools""]
        API -.-> Child25[""2.5 Client API Layer and Worker""]
    end
```
*Sources: [client/index.html:1-127](), [client/css/styles.css:1-63](), [client/js/app.js:5-65]()*

---

## 2.1 App Controller and Layout

The root initialization, lifecycle management, and global event coordination are handled by the `App` singleton [client/js/app.js:5-96](). It tracks project modification states, unsaved changes (`beforeunload` warnings) [client/js/app.js:99-109](), and handles debounced content change tracking across panels [client/js/app.js:114-132](). 

The visual layout is established by `client/index.html` [client/index.html:1-127]() and styled using CSS custom properties (variables) defined in `client/css/styles.css` [client/css/styles.css:1-63](). The layout uses CSS flexbox and grid structures to manage fixed headers, collapsible sidebars, resizable editor panes, recipe chain docks, and interactive tool drawers.

For technical details on singleton lifecycle events, panel resizing, project state tracking, and summary chart integrations, see [App Controller and Layout](#2.1).

*Sources: [client/css/styles.css:1-63](), [client/index.html:1-127](), [client/js/app.js:5-194]()*

---

## 2.2 Editors (Monaco Integration)

Monaco Editor instances power the primary code views within the workbench. Managed via `EditorManager`, the editor layer provides syntax highlighting, custom dark themes (`deob-dark`), Babel-based type definitions and code completions, split-pane diff views, and dual operating modes (simple single-editor mode vs. dual input/output mode) [client/js/app.js:12]().

For details on editor initialization, instance management, diff-step navigation, and editing history, see [Editors (Monaco Integration)](#2.2).

*Sources: [client/js/app.js:42-44]()*, [client/css/styles.css:223-290]()

---

## 2.3 Recipe Chain Manager

The `RecipeManager` module controls the interactive recipe building workspace visible in the left panel [client/index.html:84-126](). It renders grouped library catalogs (built-in transforms, saved plugins, and quick scripts), supports drag-and-drop or click-to-add chain building, manages nested loops, parses card-specific configuration parameters from transformation source comments, and handles execution orchestration (`runAll`, `runStep`, and batch runs).

For details on library rendering, chain manipulation, and execution routines, see [Recipe Chain Manager](#2.3).

*Sources: [client/index.html:84-126](), [client/js/app.js:53-55]()*, [client/css/styles.css:1-295]()

---

## 2.4 Analysis Tools

The workbench includes dedicated analysis tool panes designed to inspect and manipulate abstract syntax trees, variable scopes, and encoded string literals:
- **AST Viewer**: Interactive tree rendering, spatial indexing, lazy loading, and bidirectional cursor synchronization.
- **Scope Analyzer**: Variable binding trees, reference tracking, and filtering.
- **String Decoder**: Built-in and custom decoding utilities integrated directly into editor lines.

For deep dives into each analysis tool, see [Analysis Tools](#2.4).

*Sources: [client/js/app.js:57-64]()*

---

## 2.5 Client API Layer and Worker

To prevent UI thread starvation during heavy AST manipulations, the client offloads parsing, traversal, and transformation pipelines to a dedicated web worker (`API.initWorker()`) backed by a bundled Babel runtime [client/js/app.js:46-51](). The `API` module manages HTTP wrappers, request cancellations, nesting-depth preflight checks, and automatic fallbacks to the Express server if worker initialization fails [client/js/app.js:49-51]().

```mermaid
graph TD
    UIAction[""UI Action / Auto-Run Timer""] --> AppRun[""App.runTransform() / API Module""]
    AppRun --> WorkerCheck{""Worker Initialized?""}
    WorkerCheck -- Yes --> WebWorker[""transformWorker.js (Off-thread Babel runtime)""]
    WorkerCheck -- No --> ServerFallback[""Express Server REST API (/api/transform)""]
    WebWorker --> EditorUpdate[""EditorManager Output Update""]
    ServerFallback --> EditorUpdate
```
*Sources: [client/js/app.js:46-51]()*

For details on HTTP wrappers, nesting depth guards, and worker message passing, see [Client API Layer and Worker](#2.5).

*Sources: [client/js/app.js:46-51]()*, [client/index.html:1-127]()

---

