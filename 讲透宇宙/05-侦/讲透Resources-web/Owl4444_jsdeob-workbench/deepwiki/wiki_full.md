# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [img/annotated_interface.png](img/annotated_interface.png)
- [img/main-ui.png](img/main-ui.png)
- [package.json](package.json)

</details>



### Purpose and Scope

`jsdeob-workbench` is a visual, modular web-based workbench designed for reversing and deobfuscating complex JavaScript codebases, such as packed malware samples, obfuscator.io outputs, and heavy Webpack bundles [README.md:1-17](). It bridges abstract syntax tree (AST) inspection with programmatic Babel-powered transformations, allowing reverse engineers to build, chain, test, and share transformation pipelines visually [README.md:17-25](). 

This parent page provides a high-level architectural view of the workbench, detailing its end-to-end deobfuscation workflow, the client/server split, and a map of the documentation wiki. For installation and environment setup, see [Getting Started](#1.1). For an interactive tour of the workbench UI and keyboard shortcuts, see [User Guide and UI Tour](#1.2).

Sources: `README.md:1-25](), [package.json:1-5]()

---

### The Deobfuscation Workflow

The core workflow of the workbench moves raw, obfuscated text through a series of AST transformations, generating metrics and refined code outputs at each step [README.md:17-21](). Users paste target scripts into the input editor, inspect structural elements via the AST Viewer and Scope Analyzer, and apply either built-in passes or custom scripts [README.md:37-52]().

```mermaid
graph TD
    sub-title["Deobfuscation Workflow Pipeline"]
    Input["InputEditorCode"] --> Parser["BabelParserParse"]
    Parser --> AST["BabelASTNode"]
    AST --> Transform["TransformRunnerEngine"]
    Transform --> Generator["BabelGeneratorGen"]
    Generator --> Output["OutputEditorCode"]
    AST --> Analyzer["ScopeAnalyzerAndASTViewer"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: High-level deobfuscation workflow bridging UI concepts to Babel parsing and transformation routines.*

Sources: `README.md:37-52](), [package.json:23-28]()

---

### Client/Server Architecture Split

The application uses a client/server split. The backend is an Express server initialized in `server/index.js` [package.json:5]() that manages project storage, loads plugins from disk, and executes untrusted transform scripts within a sandboxed context [package.json:14-31](). The frontend is a static web application hosted in `client/` that embeds Monaco Editor instances, renders the visual recipe chain manager, and interacts with the backend via HTTP REST endpoints [package.json:14-16]().

```mermaid
graph TD
    sub-title["Client and Server Component Split"]
    subgraph Client ["Client Browser Runtime"]
        UI["AppController"]
        Editors["EditorManager"]
        Recipe["RecipeManager"]
    end
    subgraph Server ["NodeJS Express Backend"]
        Entry["server/index.js"]
        Routes["RestApiRoutes"]
        Engine["TransformRunner"]
        Storage["FileSystemStorage"]
    end
    Client -->|HTTP REST API| Server
    Entry --> Routes
    Routes --> Engine
    Engine --> Storage

    classDef default stroke:#000,fill:none;
```
*Figure 2: Architecture map showing the boundary between client UI managers and server transformation infrastructure.*

Sources: `package.json:5-31]()

---

### Navigation and Wiki Map

The documentation for `jsdeob-workbench` is organized into a hierarchical wiki structure:

- **1. Overview** (Current Page) — High-level introduction, workflow, architecture, and wiki map.
  - **1.1. Getting Started** — Installation, `--stack-size` execution flags, development mode, and standalone executable packaging [package.json:7-22]().
  - **1.2. User Guide and UI Tour** — Interface panel layout, recipe chaining walkthrough, and keyboard shortcuts [README.md:37-45](), [README.md:188-195]().
- **2. Client Application** — Frontend layout, Monaco integration, recipe chain manager, and client API communication.
- **3. Server** — Express server configuration, route handlers, and sandboxed transform execution.
- **4. Extending the Workbench** — Writing custom plugins, parsing recipe card configuration parameters, and packaging binaries [README.md:120-178](), [package.json:7-13]().
- **5. Glossary** — Index of technical terms, AST nodes, and architectural patterns.

Sources: `README.md:37-195](), [package.json:1-36]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/babel-bundle-entry.js](scripts/babel-bundle-entry.js)

</details>



## Purpose and Scope
This page covers the initial setup, environment requirements, execution workflows, directory layout, and binary packaging procedures for `jsdeob-workbench`. It details how Node.js memory limits are adjusted for deep AST processing, how the Express server is initialized, how dynamic data folders are managed under `.gitignore`, and how `esbuild` and `pkg` compile the workbench into standalone executables.

Sources: [package.json:1-36](), [.gitignore:1-36]()

---

## Installation and Setup

To install dependencies for `jsdeob-workbench`, ensure you have Node.js installed, then run the standard package installation command in the root directory:

```bash
npm install
```

The application relies on core parsing and traversal libraries specified in `package.json`, including `@babel/core`, `@babel/parser`, `@babel/traverse`, `@babel/generator`, `@babel/types`, `express`, and `uuid` [package.json:23-31](). Development dependencies include `esbuild` for bundling browser-side worker scripts and `pkg` for generating standalone binaries [package.json:32-35]().

Sources: [package.json:1-36]()

---

## Running the Application

Because JavaScript deobfuscation often involves deeply nested Abstract Syntax Trees (ASTs), standard V8 stack limits can trigger stack overflow exceptions during recursive traversals. To mitigate this, startup commands explicitly configure the V8 call stack size to `65536` kilobytes [package.json:8-9]().

### Standard Mode
To launch the Express backend and start the workbench in production/standard mode:
```bash
npm start
```
This executes `node --stack-size=65536 server/index.js` [package.json:8]().

### Development Mode
To run the server with file-watching enabled for automatic reloads during development:
```bash
npm run dev
```
This executes `node --stack-size=65536 --watch server/index.js` [package.json:9]().

```mermaid
graph TD
    A["User CLI: npm start / npm dev"] --> B["Node.js Process"]
    B --> C["V8 Engine Flag: --stack-size=65536"]
    C --> D["Entry Point: server/index.js"]
    D --> E["Express Server Initialization"]

    sub: "Code Entity Space"
    classDef file fill:#f9f,stroke:#333,stroke-width:2px;
    class D file;
```
*Figure 1: Application startup flow and stack size configuration.*

Sources: [package.json:7-13]()

---

## Directory Layout and Data Management

The repository is structured to separate server entry points, client UI components, plugins, runtime data storage, and build artifacts. 

### Key Directory Structure
* `server/`: Express backend code, API route handlers, transform runner, and built-in transformations (`server/transforms/`) [package.json:18]().
* `client/`: Browser-side assets, HTML, Monaco editor instances, CSS, and worker scripts (`client/js/babel-bundle.js`) [package.json:16]().
* `plugins/`: User-extensible plugin modules organized by category [package.json:17]().
* `data/`: Local user storage for saved projects, custom scripts, and workbench state (excluded from version control).
* `dist/`: Output directory for packaged binaries produced by `pkg` [package.json:21]().

### Version Control Exclusion (.gitignore)
The `.gitignore` file ensures that local user data, temporary build files, environment variables, and external/third-party plugin clones are not committed to source control [.gitignore:1-36](). Specifically, it excludes:
* `node_modules/` dependencies [.gitignore:2]()
* User-generated project data and custom scripts under `data/` [.gitignore:4-5]()
* Build outputs and temporary caches in `dist/`, `build/`, and `tmp/` [.gitignore:27-32]()
* Specific third-party plugin directories such as `plugins/nyx` and `plugins/retn0-deobfuscation` [.gitignore:36-37]()

Sources: [.gitignore:1-37](), [package.json:14-22]()

---

## Building and Packaging Standalone Executables

`jsdeob-workbench` supports compilation into a single self-contained binary using `esbuild` and `pkg`. The build pipeline executes two sequential steps: bundling Babel for the Web Worker environment, and packing the Node.js runtime along with project assets into an executable [package.json:10-12]().

### Build Scripts
1. **Babel Worker Bundle:**
   ```bash
   npm run build:babel
   ```
   This invokes `esbuild` on `scripts/babel-bundle-entry.js`, outputting an IIFE bundle (`client/js/babel-bundle.js`) with globals exposed for browser workers [package.json:10](), [scripts/babel-bundle-entry.js:1-30]().
2. **Standalone Executable Compilation:**
   ```bash
   npm run build
   ```
   This bundles Babel and runs `pkg .` targeting `node18-win-x64`, placing the binary in `dist/jsdeob-workbench.exe` [package.json:11]().
   
   Alternatively, build for multiple platforms (`win-x64`, `linux-x64`, `macos-x64`) using:
   ```bash
   npm run build:all
   ```
   [package.json:12]()

### Packaging Assets
The `pkg` configuration within `package.json` explicitly bundles client files, plugins, built-in server transforms, and the Monaco Editor minified distribution into the snapshot filesystem:
```json
"pkg": {
  "assets": [
    "client/**/*",
    "plugins/**/*",
    "server/transforms/**/*",
    "node_modules/monaco-editor/min/**/*"
  ],
  "outputPath": "dist"
}
```
[package.json:14-22]()

```mermaid
graph TD
    A["npm run build:babel"] --> B["esbuild scripts/babel-bundle-entry.js"]
    B --> C["Output: client/js/babel-bundle.js"]
    C --> D["npm run build / build:all"]
    D --> E["pkg . --targets node18-..."]
    E --> F["Embedded Assets: client/**, plugins/**, server/transforms/**"]
    F --> G["Standalone Executable: dist/jsdeob-workbench"]

    sub: "Code Entity Space"
    classDef script fill:#f9f,stroke:#333,stroke-width:2px;
    class B,E script;
```
*Figure 2: Build and packaging pipeline mapping build scripts to asset inclusion.*

Sources: [package.json:10-22](), [scripts/babel-bundle-entry.js:1-30]()

---

# Page: User Guide and UI Tour

# User Guide and UI Tour

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [img/complete_default_example.png](img/complete_default_example.png)
- [img/main-ui2.png](img/main-ui2.png)
- [img/scopeanalysis.png](img/scopeanalysis.png)
- [img/script-editor.png](img/script-editor.png)
- [img/summary.png](img/summary.png)

</details>



## Purpose and Scope

This section provides a technical walkthrough of the `jsdeob-workbench` graphical user interface. It details the primary interface panels, the visual recipe chaining workflow, interactive script authoring, and system keyboard shortcuts. It maps the visual user experience to the underlying frontend and backend modules.

Sources: `README.md:37-45`

---

## Interface Layout and Panels

The workbench interface is structured as a multi-pane layout optimized for simultaneous AST inspection, code editing, and transformation chaining. 

| Panel Area | Component Role & Description | Key Code References |
| :--- | :--- | :--- |
| **Left Sidebar** | Houses the catalog of built-in transformation passes, categorized user plugins, and the active **Recipe Chain** manager (`README.md:37-40`). | `README.md:37-40` |
| **Middle Editors** | Dual Monaco editor instances (`README.md:41`). The left pane accepts obfuscated source input; the right pane displays transformed code output. | `README.md:41` |
| **Right Panels** | Comprises analysis tooling including the **AST Viewer**, **Scope Analyzer**, and the execution **Summary** dashboard (`README.md:42-43`). | `README.md:42-43` |

Sources: `README.md:37-45`

### UI Component Architecture

The following diagram bridges natural language interface descriptions with code entity spaces, illustrating how UI sections correspond to application components.

```mermaid
graph TD
    subgraph "Natural Language Space"
        LS["Left Sidebar / Recipe Manager"]
        ME["Middle Editors (Input/Output)"]
        RP["Right Panels (AST/Scope/Summary)"]
        SE["Script Editor Modal"]
    end

    subgraph "Code Entity Space"
        LS -->|"renders tree"| RM["RecipeManager"]
        ME -->|"hosts instances"| EM["EditorManager"]
        RP -->|"synchronizes tree"| AST["ASTViewer & ScopeAnalyzer"]
        SE -->|"evaluates sandbox"| TR["TransformRunner"]
    end
```
Sources: `README.md:37-43`, `README.md:56-68`

---

## Recipe Chaining Workflow

The recipe chaining mechanism allows users to sequence multiple Babel-based transformation passes, adjust execution parameters dynamically, and execute either individual steps or the entire pipeline.

```mermaid
graph TD
    Start["Obfuscated Code Input"] --> Parse["Babel Parser parse()"]
    Parse --> Step1["Recipe Step 1: Built-in / Plugin"]
    Step1 -->|Config Parameter Mapping| Eval1["Transform Execution with config"]
    Eval1 --> Step2["Recipe Step 2: Custom Script"]
    Step2 -->|Stats Tracking| Gen["Code Generator generate()"]
    Gen --> Output["Transformed Code Output"]
```
Sources: `README.md:19-23`, `README.md:56-68`

### Writing and Testing Custom Scripts

Users can write and inject custom transformation scripts on the fly by invoking the script editor (`README.md:56-58`). These scripts have direct access to sandbox globals injected during execution (`README.md:59-68`):

- `ast`: The parsed Babel Abstract Syntax Tree (`README.md:60`).
- `traverse`: The traversal visitor runner (`README.md:61`).
- `t`: Babel types utility helper (`README.md:62`).
- `config`: Configuration parameters parsed from the recipe card (`README.md:63`).
- `stats`: Metrics collector for tracking changes (e.g., `stats.replaced = 5`) (`README.md:64`).
- `parser` / `generate`: Code parsing and code generation utilities (`README.md:65-66`).
- `run`: Eval helper for rapid expression testing (`README.md:67`).

Sources: `README.md:56-68`, `README.md:90-93`

---

## Keyboard Shortcuts

The workbench exposes global shortcut keys to streamline navigation, script editing, project state persistence, and dangerous evaluations:

| Shortcut | Action Description | Target Component / Handler |
| :--- | :--- | :--- |
| `Ctrl+E` | Toggle the script editor overlay (`README.md:192`) | `ScriptEditor` modal |
| `Ctrl+Shift+E` | Toggle the evaluation panel (`README.md:193`) | `EvalPanel` sandbox |
| `Ctrl+S` | Save the current project state (`README.md:194`) | Project persistence store |

Sources: `README.md:188-195`

---

# Page: Client Application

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

# Page: App Controller and Layout

# App Controller and Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/css/styles.css](client/css/styles.css)
- [client/index.html](client/index.html)
- [client/js/app.js](client/js/app.js)

</details>



This leaf page details the client application controller (`App` singleton), its lifecycle and initialization sequence, event wiring, project state/dirty tracking mechanisms, and the underlying HTML/CSS layout structure and design tokens.

---

## 1. App Singleton Lifecycle and Initialization

The frontend application is orchestrated by the `App` singleton object defined in `client/js/app.js`. The lifecycle begins when `App.init()` is invoked, sequentially bootstrapping the Monaco editor, background worker, recipe manager, analysis tools, event handlers, and loading initial project metadata.

### Initialization Sequence

The `App.init()` function performs the following asynchronous steps:
1. Initializes the Monaco editor manager via `EditorManager.init()` [client/js/app.js:43]().
2. Boots up the Web Worker for non-blocking heavy transformations via `API.initWorker()` [client/js/app.js:47]().
3. Loads recipe categories and plugins via `RecipeManager.init()` [client/js/app.js:54]().
4. Initializes analysis components (`ASTViewer`, `ScopeAnalyzer`, and `StringDecoder`) [client/js/app.js:57-64]().
5. Wires global UI event listeners, resize handlers, and keyboard shortcuts [client/js/app.js:67-69]().
6. Loads saved projects, settings, and sample code before attaching window unload safety hooks [client/js/app.js:71-88]().

```mermaid
graph TD
    subgraph "Initialization Flow"
        Start["DOMContentLoaded / Script Load"] --> Init["App.init()"]
        Init --> EdInit["EditorManager.init()"]
        Init --> WorkerInit["API.initWorker()"]
        Init --> RecInit["RecipeManager.init()"]
        Init --> AstInit["ASTViewer.init() / ScopeAnalyzer.init()"]
        Init --> StrInit["StringDecoder.init()"]
        Init --> Setup["App.setupEventListeners() / setupResizeHandlers()"]
        Setup --> ProjectLoad["App.loadProjectsList()"]
        ProjectLoad --> Sample["App.setSampleCode()"]
        Sample --> Unload["App.setupBeforeUnload()"]
    end
```

Sources: [client/js/app.js:35-96]()

---

## 2. Project State and Dirty Tracking

The `App` module maintains comprehensive dirty tracking to prevent accidental data loss when navigating away or closing the workbench. It tracks project modifications by comparing current editor/recipe states against a baseline snapshot.

### Key State Tracking Functions

- **`App.hasUnsavedChanges()`**: Checks whether any open script panel tabs or the current active project have uncommitted modifications [client/js/app.js:137-149]().
- **`App.isProjectModified()`**: Compares the result of `App.getProjectState()` against `App.lastSavedState` [client/js/app.js:154-173]().
- **`App.getProjectState()`**: Gathers the current input code (`EditorManager.getInput()`), output code (`EditorManager.getOutput()`), and recipe chain array (`RecipeManager.getChainData()`) [client/js/app.js:178-184]().
- **`App.markProjectSaved()`**: Serializes the current state into `App.lastSavedState`, resets the `projectModified` flag, and updates the UI indicator [client/js/app.js:188-193]().
- **`App.setupBeforeUnload()`**: Registers a `beforeunload` event listener on `window` to trigger native browser prompt guards when `hasUnsavedChanges()` is true [client/js/app.js:101-109]().
- **`App.setupContentChangeTracking()`**: Listens to custom window events (`input-changed`, `output-changed`, `chain-changed`) with debouncing to update document titles and dirty indicators dynamically [client/js/app.js:114-132]().

```mermaid
graph TD
    subgraph "State Tracking Data Flow"
        Event["input-changed / output-changed / chain-changed"] --> Track["App.setupContentChangeTracking()"]
        Track --> Debounce["debouncedUpdate()"]
        Debounce --> Indicator["App.updateProjectIndicator()"]
        Indicator --> Title["Update document.title with '●'"]
        
        Unload["window.beforeunload"] --> Check["App.hasUnsavedChanges()"]
        Check -->|True| Prompt["e.preventDefault() / Set returnValue"]
        Check -->|False| Allow["Allow Exit"]
    end
```

Sources: [client/js/app.js:101-211]()

---

## 3. Event Wiring and Debouncing

To ensure responsiveness during rapid typing or parameter adjustment, `App` provides a built-in debounce utility (`App.debounce()`) that manages timeout handles per key [client/js/app.js:23-33]().

- **`App.debounce(key, fn, delay)`**: Clears any existing timeout associated with `key` and schedules `fn` to execute after `delay` milliseconds [client/js/app.js:25-33]().
- **`App.setupEventListeners()`**: Binds DOM events across header controls, panel toggles, project selector dropdowns, and execution triggers [client/js/app.js:216-217]().

Sources: [client/js/app.js:23-33](), [client/js/app.js:216-217]()

---

## 4. HTML Structure and CSS Layout Tokens

The workbench layout is anchored by a CSS Grid and Flexbox structure defined in `client/index.html` and styled via custom CSS properties in `client/css/styles.css`.

### Layout Tokens (`:root`)

The application defines layout geometry and color variables in `:root`:

| Token Name | Default Value | Description |
| :--- | :--- | :--- |
| `--header-height` | `56px` | Top navigation bar height [client/css/styles.css:47]() |
| `--sidebar-width` | `260px` | Recipe library sidebar width [client/css/styles.css:48]() |
| `--tools-width` | `500px` | Analysis tools panel width [client/css/styles.css:50]() |
| `--console-height` | `200px` | Bottom output/console height [client/css/styles.css:51]() |
| `--bg-primary` | `#0d0d0d` | Main background color [client/css/styles.css:4]() |
| `--accent-primary` | `#00d4aa` | Primary accent / success color [client/css/styles.css:19]() |

### DOM Hierarchy

The root element `#app` houses the header, main content splitting area, and footer regions [client/index.html:14-82]():

```mermaid
graph TD
    subgraph "DOM Hierarchy"
        App["div#app"] --> Header["header.header"]
        App --> Main["main.main-content"]
        Header --> Logo["div.logo"]
        Header --> ProjSelect["div.project-selector"]
        Header --> Actions["Header Action Buttons"]
        Main --> LeftPanel["div.left-panel#left-panel"]
        Main --> EditorArea["Editor Workspace"]
        Main --> ToolsPanel["Analysis Tools Pane"]
    end
```

Sources: [client/css/styles.css:1-63](), [client/index.html:1-126]()

---

# Page: Editors (Monaco Integration)

# Editors (Monaco Integration)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/js/editor.js](client/js/editor.js)

</details>



## Purpose and Scope

The `EditorManager` module provides the core code editing infrastructure for the jsdeob-workbench frontend. Built around the Monaco Editor, it manages multiple editor instances (`inputEditor`, `outputEditor`, `inlineEditor`, `pluginEditor`, `diffEditor`), a custom dark theme (`deob-dark`), Babel/AST type definitions and autocompletions, large-file and simple fallback performance modes, version history tracking, and event synchronization with analysis tools.

Sources: `client/js/editor.js:1-188`()

---

## EditorManager Instance Structure and Lifecycle

`EditorManager` is structured as a singleton object managing various Monaco editor instances and state flags. The initialization routine (`init()`) loads the Monaco script via AMD (`require`), registers the custom `deob-dark` theme with defined token styles and UI colors, registers Babel completions and type definitions, and instantiates the main input and output editors [client/js/editor.js:34-97]().

```mermaid
graph TD
    A["EditorManager.init()"] --> B["require.config()"]
    B --> C["monaco.editor.defineTheme('deob-dark')"]
    C --> D["EditorManager.registerBabelCompletions()"]
    D --> E["EditorManager.addTypeDefinitions()"]
    E --> F["monaco.editor.create(input-editor)"]
    E --> G["monaco.editor.create(output-editor)"]
    F --> H["Event Listeners & Keybindings Setup"]
    G --> H
```
*Figure 1: Initialization sequence of Monaco Editor instances within `EditorManager`.*

Sources: `client/js/editor.js:34-97`()

---

## Large-File and Simple Performance Modes

To maintain responsiveness when handling obfuscated scripts containing thousands of lines or large payloads, `EditorManager` implements size and line thresholds:

* `LARGE_FILE_SIZE` (500KB): Enables performance optimization modes [client/js/editor.js:27]().
* `SIMPLE_MODE_SIZE` (800KB): Switches from Monaco to plain HTML `<textarea>` elements (`simpleInputEl`, `simpleOutputEl`) to prevent browser memory exhaustion [client/js/editor.js:16-18, 28]().
* `LARGE_FILE_LINES` (10,000 lines): Triggers line-count safety checks [client/js/editor.js:29]().

Sources: `client/js/editor.js:15-30`()

---

## Babel Completions and Type Definitions

`EditorManager` enhances the editing environment by injecting context-aware auto-completions and type definitions specific to AST manipulation and Babel visitors. 

```mermaid
graph TD
    sub:CodeEntity["Code Entity Space"]
    EM[EditorManager] --> RBC["registerBabelCompletions()"]
    EM --> ATD["addTypeDefinitions()"]
    RBC --> COM[Monaco CompletionItemProvider]
    ATD --> LIB[monaco.languages.typescript.javascriptDefaults.addExtraLib]
    
    COM -->|Provides| AST[AST Node Types & Visitor Methods]
    LIB -->|Provides| TS[Babel Types & Helper Definitions]
```
*Figure 2: Integration of Babel completions and TypeScript type definitions into Monaco.*

Sources: `client/js/editor.js:78-83`()

---

## Diff Views and History Management

The workbench supports diff modes (`isDiffMode`) to inspect transformations between input/output or step-by-step intermediate states (`diffType: 'initial'` vs `step`) [client/js/editor.js:10-13](). 

Additionally, an internal history stack (`history`, `historyIndex`, `maxHistory: 50`) tracks editor state transitions, allowing users to step backward and forward through changes [client/js/editor.js:20-22]().

Sources: `client/js/editor.js:10-22`()

---

## Event Wiring and Keybindings

User interactions within the Monaco instances are translated into application-wide custom DOM events and editor actions:

* **F5**: Dispatches `run-transforms` [client/js/editor.js:144-151]().
* **F6**: Dispatches `run-step` [client/js/editor.js:153-160]().
* **Ctrl+Enter**: Dispatches `apply-output` [client/js/editor.js:162-169]().
* **Ctrl+Click (on line)**: Triggers `editor-line-clicked`, passing line content to the String Decoder pane [client/js/editor.js:171-188]().
* **Cursor Position / Content Changes**: Dispatches `cursor-changed` and `input-changed` for AST tree syncing [client/js/editor.js:103-134]().

```mermaid
sequenceDiagram
    participant User
    participant Monaco as inputEditor
    participant EM as EditorManager
    participant Window as Window Event Dispatcher

    User->>Monaco: Press F5 or Ctrl+Enter
    Monaco->>EM: Action handler triggered
    EM->>Window: dispatchEvent(CustomEvent('run-transforms'))
    
    User->>Monaco: Ctrl + Click Line
    Monaco->>EM: onMouseDown with ctrlKey
    EM->>Window: dispatchEvent(CustomEvent('editor-line-clicked', lineContent))
```
*Figure 3: Event dispatching flow from Monaco keybindings and mouse interactions.*

Sources: `client/js/editor.js:103-188`()

---

# Page: Recipe Chain Manager

# Recipe Chain Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/js/recipeManager.js](client/js/recipeManager.js)

</details>



The Recipe Chain Manager (`RecipeManager`) is the client-side module responsible for managing deobfuscation recipe libraries, constructing transformation chains via drag-and-drop, parsing configuration parameters from plugin source comments, and orchestrating step-by-step or batch execution (`runAll`, `runStep`) against the workbench code editor [client/js/recipeManager.js:1-217]().

---

## Core Architecture and State Management

`RecipeManager` is implemented as a singleton object that holds the complete state of available transformation recipes, loaded scripts, user plugins, and the active execution chain [client/js/recipeManager.js:5-19](). 

Key state properties managed by the module include:
- `builtins`: Array of built-in transformation passes fetched from the server [client/js/recipeManager.js:6]().
- `userPlugins`: Array of custom user plugins categorized by folder structure [client/js/recipeManager.js:7-8]().
- `inlineScripts`: Array of quick scripts loaded from or synchronized with the backend [client/js/recipeManager.js:9]().
- `chain`: Ordered array of active recipes and control flow items placed into the execution queue [client/js/recipeManager.js:10]().
- `intermediateSteps`: Storage array tracking code states, sizes, and names after each transformation step for diffing [client/js/recipeManager.js:16-18]().
- `controlFlowItems`: Special control constructs such as loops (`loop`) [client/js/recipeManager.js:20-23]().

```mermaid
graph TD
  A["RecipeManager Initialization"] --> B["API.getBuiltins"]
  A --> C["API.getPlugins"]
  A --> D["API.getScripts"]
  B --> E["RecipeManager.builtins"]
  C --> F["RecipeManager.userPlugins"]
  D --> G["RecipeManager.inlineScripts"]
  E --> H["RecipeManager.renderLibrary"]
  F --> H
  G --> H
  H --> I["RecipeManager.renderChain"]
  I --> J["RecipeManager.setupDragAndDrop"]
  I --> K["RecipeManager.setupEventListeners"]

  classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [client/js/recipeManager.js:124-135]()*

---

## Library Loading and Initialization

The lifecycle of `RecipeManager` begins with `RecipeManager.init()`, an asynchronous routine that populates the library panels from the backend API and attaches DOM event listeners for UI interactions [client/js/recipeManager.js:124-135]().

1. **Built-ins Loading**: Calls `API.getBuiltins()` to fetch available server-side transforms and stores them in `RecipeManager.builtins` [client/js/recipeManager.js:140-148]().
2. **User Plugins**: Calls `API.getPlugins()` to retrieve plugins and dynamic folder categories (`RecipeManager.pluginCategories`) [client/js/recipeManager.js:152-163]().
3. **Scripts & Migration**: Loads custom scripts via `API.getScripts()`, handling legacy browser migrations from `localStorage` (`RecipeManager.migrateLocalStorageScripts`) [client/js/recipeManager.js:166-215]().

---

## Configuration Parameter Parsing

To support dynamic UI configuration inputs for custom scripts and plugins, `RecipeManager.parseConfigComments(code)` scans plugin source code for specially formatted comment blocks (`// CONFIG PARAMETERS:`) [client/js/recipeManager.js:34-43]().

```mermaid
graph TD
  A["Plugin Source Code"] --> B["RecipeManager.parseConfigComments"]
  B --> C["RegExp Match // CONFIG PARAMETERS:"]
  C --> D["Extract Parameter Lines"]
  D --> E["Map Parameter Types (string, number, boolean, array, object)"]
  E --> F["Parse Default Values"]
  F --> G["Return Config Hints Object"]

  classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [client/js/recipeManager.js:34-121]()*

The parser recognizes parameter definitions following the format:
```javascript
// CONFIG PARAMETERS:
// - paramName: description - Type (default: value)
```
It extracts the parameter name, description, mapped type (`string`, `number`, `boolean`, `array`, `object`), and coerces the default value accordingly [client/js/recipeManager.js:54-118]().

---

## Sources
- [client/js/recipeManager.js:1-2994]()

---

# Page: Analysis Tools

# Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/js/astViewer.js](client/js/astViewer.js)
- [client/js/stringDecoder.js](client/js/stringDecoder.js)

</details>



The Analysis Tools pane group provides core inspection, debugging, and utility interfaces within the workbench frontend. These tools bridge raw source text in the Monaco editors and high-level abstract syntax structures, allowing reverse engineers to inspect code anatomy, resolve variable scopes, and decode obfuscated literals interactively.

For details on individual inspection panes, refer to the respective child pages:
- [AST Viewer](#2.4.1) — AST rendering, lazy loading, spatial index, cursor sync, context menus and visitor template generation.
- [Scope Analyzer](#2.4.2) — Scope tree, bindings, references, filtering and bidirectional editor/AST sync.
- [String Decoder](#2.4.3) — The string decoding utility pane: inputs, built-in decoders, custom scripts, editor line integration.

---

## Analysis Tools Architecture

The analysis tools coordinate with editor events, spatial indices, and parsing pipelines to provide real-time structural feedback.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserEditor["Code Editor Input"]
        UserClick["Editor Line Click"]
        SearchQuery["AST Search Query"]
    end

    subgraph "Code Entity Space"
        ASTViewer["ASTViewer (client/js/astViewer.js)"]
        StringDecoder["StringDecoder (client/js/stringDecoder.js)"]
        SpatialIndex["Spatial Line Index (_lineIndex)"]
        DecoderEngine["Decoding Engine (decodeHex/decodeBase64)"]
    end

    UserEditor -->|Cursor Move| ASTViewer
    SearchQuery -->|performSearch()| ASTViewer
    ASTViewer -->|Spatial Lookup| SpatialIndex
    UserClick -->|editor-line-clicked| StringDecoder
    StringDecoder -->|decode()| DecoderEngine
```
Sources: [client/js/astViewer.js:5-40](), [client/js/stringDecoder.js:5-64]()

---

## 1. Abstract Syntax Tree (AST) Viewer

The AST Viewer renders hierarchical AST structures generated from code inputs. Managed by the `ASTViewer` object, it features spatial indexing (`_lineIndex`) to support rapid cursor-to-node synchronization and live search matching [client/js/astViewer.js:5-38](). 

For comprehensive documentation on node rendering limits, lazy loading thresholds, and visitor generation, see [AST Viewer](#2.4.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        CodeInput["Source Code String"]
        CursorPos["Editor Cursor Position"]
    end

    subgraph "Code Entity Space"
        ASTViewerObj["ASTViewer"]
        UpdateMethod["ASTViewer.updateFromCode()"]
        NodeMap["ASTViewer.nodeMap"]
        LineIndex["ASTViewer._lineIndex"]
    end

    CodeInput -->|Parse| UpdateMethod
    UpdateMethod -->|Build Tree| NodeMap
    CursorPos -->|Position Lookup| LineIndex
    LineIndex -->|Highlight Node| ASTViewerObj
```
Sources: [client/js/astViewer.js:5-39](), [client/js/astViewer.js:84-90]()

Sources: [client/js/astViewer.js:1-90]()

---

## 2. Scope Analyzer

The Scope Analyzer inspects lexical environments, symbol bindings, and identifier references across the active script. It interacts directly with the AST and editor view to track variable lifetimes, declarations, and scope nesting.

For detailed information on scope trees, binding filters, and bidirectional synchronization, see [Scope Analyzer](#2.4.2).

Sources: [client/js/astViewer.js:1-40]()

---

## 3. String Decoder

The String Decoder utility pane extracts and transforms encoded string fragments commonly found in packed or obfuscated scripts. Managed by `StringDecoder` [client/js/stringDecoder.js:5-12], it provides built-in format handlers alongside custom script execution [client/js/stringDecoder.js:101-125].

```mermaid
graph TD
    subgraph "Natural Language Space"
        RawString["Obfuscated String Input"]
        EditorLine["Monaco Editor Line Click"]
    end

    subgraph "Code Entity Space"
        StringDecoderObj["StringDecoder"]
        DecodeRouter["StringDecoder.decode()"]
        CustomEval["StringDecoder.decodeCustom()"]
    end

    RawString -->|Input Change| DecodeRouter
    EditorLine -->|editor-line-clicked Event| StringDecoderObj
    DecodeRouter -->|Type Dispatch| CustomEval
```
Sources: [client/js/stringDecoder.js:5-64](), [client/js/stringDecoder.js:88-137]()

Sources: [client/js/stringDecoder.js:1-170]()

---

# Page: AST Viewer

# AST Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/js/astViewer.js](client/js/astViewer.js)

</details>



## Purpose and Scope

The AST Viewer module provides hierarchical rendering, spatial indexing, search capabilities, and bidirectional cursor synchronization for Abstract Syntax Trees (ASTs) generated during deobfuscation. It serves as the primary visual debugging interface for inspecting AST structures from either the input or output code panes.

The scope of this document covers the internal architecture of the `ASTViewer` object, performance optimizations (such as lazy loading and node limits), spatial index construction for cursor-to-node mapping, search functionality, and visitor template generation.

Sources: `client/js/astViewer.js:1-60`

---

## AST Viewer Architecture and State Management

The `ASTViewer` is structured as a singleton object containing state variables for tracking active AST trees, rendered nodes, selection status, and synchronization preferences. 

```mermaid
graph TD
    subgraph "Natural Language Space: AST Management"
      A["Initialization & Config"] --> B["Node Map & Indexing"]
      B --> C["Lazy Loading & Limits"]
    end

    subgraph "Code Entity Space: client/js/astViewer.js"
      A1["ASTViewer.init()"]:::codeEntity --> B1["ASTViewer.nodeMap (Map)"]:::codeEntity
      B1 --> C1["ASTViewer.MAX_RENDER_NODES"]:::codeEntity
      C1 --> D1["ASTViewer._lazyNodeData"]:::codeEntity
    end

    classDef codeEntity font-family:monospace;
```

### Key State Properties
* `ast`, `inputAst`, `outputAst`: References to the currently active, input, and output Babel AST structures (`client/js/astViewer.js:6-8`).
* `currentSource`: String indicator (`'input'` or `'output'`) tracking which AST is currently rendered (`client/js/astViewer.js:9`).
* `nodeMap`: Maps unique string identifiers to actual AST node references for O(1) lookup (`client/js/astViewer.js:13`).
* `expandedNodes`: A `Set` storing node identifiers that are currently expanded in the DOM tree (`client/js/astViewer.js:12`).

Sources: `client/js/astViewer.js:5-60`

---

## Lazy Loading and Performance Guards

Rendering deep or massive ASTs can block the main thread and exhaust DOM memory. The AST Viewer employs strict performance thresholds and a lazy-loading mechanism to keep the UI responsive.

```mermaid
graph TD
    subgraph "Natural Language Space: Performance Control"
      S1["Render Request"] --> S2["Check Node Count vs Threshold"]
      S2 -- "Exceeds MAX_RENDER_NODES" --> S3["Activate Lazy Mode"]
      S2 -- "Within Limits" --> S4["Full Render"]
      S3 --> S5["Store Unrendered Data in _lazyNodeData"]
    end

    subgraph "Code Entity Space: client/js/astViewer.js"
      E1["ASTViewer.MAX_RENDER_NODES"]:::codeEntity --> E2["ASTViewer.lazyLoadEnabled"]:::codeEntity
      E2 --> E3["ASTViewer._lazyNodeData"]:::codeEntity
    end

    classDef codeEntity font-family:monospace;
```

### Performance Limits
* `MAX_RENDER_NODES`: Hard ceiling (default `5000`) on rendered nodes before triggering safety warnings (`client/js/astViewer.js:21`).
* `MAX_RENDER_DEPTH`: Maximum recursion depth (default `50`) to prevent stack overflows on heavily nested constructs (`client/js/astViewer.js:22`).
* `lazyLoadThreshold`: Node count threshold (default `1000`) that switches rendering into lazy mode (`client/js/astViewer.js:29`). When active, nodes deeper than `lazyLoadDepth` (`3`) store their payload in `_lazyNodeData` and are populated on user expansion (`client/js/astViewer.js:28-31`).

Sources: `client/js/astViewer.js:20-32`

---

## Spatial Index and Cursor Synchronization

To link the Monaco editor cursor position with the AST view, `ASTViewer` builds a spatial index (`_lineIndex` and `_nodesByLine`) mapping line and column ranges to specific AST node identifiers.

```mermaid
graph TD
    subgraph "Natural Language Space: Spatial Indexing"
      MI["Editor Cursor Position Change"] --> SI["Query _lineIndex Spatial Map"]
      SI --> SN["Locate Corresponding AST Node ID"]
      SN --> SC["Synchronize and Highlight AST Node"]
    end

    subgraph "Code Entity Space: client/js/astViewer.js"
      MI1["EditorManager cursor event"]:::codeEntity --> SI1["ASTViewer._lineIndex"]:::codeEntity
      SI1 --> SN1["ASTViewer._nodesByLine"]:::codeEntity
      SN1 --> SC1["ASTViewer.inputLiveSync / outputLiveSync"]:::codeEntity
    end

    classDef codeEntity font-family:monospace;
```

### Cursor Synchronization Flow
* `init()` hooks event listeners and checks initial editor states (`client/js/astViewer.js:64-90`).
* `inputLiveSync` and `outputLiveSync` flags control whether cursor movements in the editor automatically focus and highlight the corresponding node in the active AST (`client/js/astViewer.js:15-18`).
* Debounce timers (`_highlightDebounceTimer`) prevent excessive re-indexing or rapid DOM reflows during fast navigation (`client/js/astViewer.js:37-38`).

Sources: `client/js/astViewer.js:33-90`

---

## Search and Navigation

The search subsystem allows users to query AST node properties, types, and inline values in real-time.

```mermaid
graph TD
    subgraph "Natural Language Space: Search & Match"
      Q1["User Types Query"] --> Q2["Debounced Input Event"]
      Q2 --> Q3["Traverse DOM Headers (.ast-node-header)"]
      Q3 --> Q4["Populate searchMatches Array"]
      Q4 --> Q5["Expand Parent Nodes & Scroll to Match"]
    end

    subgraph "Code Entity Space: client/js/astViewer.js"
      R1["ASTViewer.setupSearchListeners()"]:::codeEntity --> R2["ASTViewer.performSearch()"]:::codeEntity
      R2 --> R3["ASTViewer.searchMatches"]:::codeEntity
      R3 --> R4["ASTViewer.navigateSearch()"]:::codeEntity
      R4 --> R5["ASTViewer.highlightCurrentMatch()"]:::codeEntity
    end

    classDef codeEntity font-family:monospace;
```

### Search Functions
* `setupSearchListeners()`: Attaches debounced input handlers and keydown triggers (Enter for next/previous, Escape to clear) (`client/js/astViewer.js:93-120`).
* `performSearch(query)`: Iterates over `.ast-node-header` elements, checks for string matches, expands parent DOM nodes automatically if collapsed, and stores results in `searchMatches` (`client/js/astViewer.js:125-164`).
* `navigateSearch(direction)`: Cycles through `searchMatches` indices and triggers `highlightCurrentMatch()` to scroll the target node into view (`client/js/astViewer.js:169-198`).
* `clearSearch()`: Resets all match highlights and clears search state arrays (`client/js/astViewer.js:203-208`).

Sources: `client/js/astViewer.js:93-208`

---

# Page: Scope Analyzer

# Scope Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/js/astViewer.js](client/js/astViewer.js)
- [img/scopeanalysis.png](img/scopeanalysis.png)

</details>



The Scope Analyzer module provides structural visibility into variable scoping, identifier bindings, reference resolution, and lexical hierarchies within the parsed Abstract Syntax Tree (AST). It acts as an analytical bridge between raw JavaScript source code, the Monaco editor instances, and the AST rendering engine, enabling developers to inspect variable lifecycles and scopes interactively.

Sources: [client/js/astViewer.js:1-208]()

---

## Scope Tree and Identifier Bindings

The scope analysis subsystem evaluates lexical environments across program boundaries. It constructs a hierarchical scope tree where each node represents a distinct scope domain (such as global, function, or block scopes). Within these scopes, identifier bindings (variables, parameters, functions, imports) and their corresponding reference sites are cataloged.

The frontend view relies on node mapping structures to manage hierarchical expansion and state tracking. As defined in `ASTViewer`, node states—including collapse/expand status, selection pointers, and unique node identifiers—are maintained via internal collections:

```javascript
// State management structures in ASTViewer
selectedNode: null,
expandedNodes: new Set(),
nodeMap: new Map(),
nodeIdCounter: 0
```

Sources: [client/js/astViewer.js:11-14]()

---

## Filtering, Search, and Spatial Indexing

To handle complex obfuscated scripts containing thousands of nodes, the analyzer incorporates search filtering and a spatial index for rapid position lookup. 

### Search Mechanics
The search feature scans AST node headers for query strings matching property values, node types, or identifier names. When a match is found, parent nodes are automatically expanded to ensure visibility, and the matching element is highlighted:

```javascript
// Search matching and automatic parent expansion logic
allHeaders.forEach(header => {
  const text = header.textContent.toLowerCase();
  if (text.includes(queryLower)) {
    this.searchMatches.push(header);
    header.classList.add('search-match');
    
    let parent = header.closest('.ast-node');
    while (parent) {
      if (parent.classList.contains('collapsed')) {
        parent.classList.remove('collapsed');
        const nodeId = parent.dataset.nodeId;
        if (nodeId) this.expandedNodes.add(nodeId);
      }
      parent = parent.parentElement?.closest('.ast-node');
    }
  }
});
```

### Spatial Indexing
For efficient cursor-to-node synchronization, the system maintains a spatial index (`_lineIndex` and `_nodesByLine`) that maps source code line and column ranges directly to AST node IDs. This avoids full tree traversals during rapid cursor movements.

Sources: [client/js/astViewer.js:33-39](), [client/js/astViewer.js:137-154]()

---

## Bidirectional Editor and AST Synchronization

Bidirectional synchronization ensures that moving the cursor in the Monaco editor highlights the corresponding node in the Scope/AST viewer, and selecting a node in the viewer reveals its location in the source code.

Live synchronization flags (`inputLiveSync` and `outputLiveSync`) control whether cursor movements automatically trigger AST position updates. Debounce timers (`_parseDebounceTimer` and `_highlightDebounceTimer`) prevent performance degradation during rapid editing or cursor navigation.

```mermaid
title "Natural Language Space to Code Entity Space - Synchronization Architecture"

graph TD
    UserCursor["User Cursor Movement"] --> EditorManager["EditorManager Component"]
    EditorManager --> ASTViewerSync["ASTViewer._syncingFromCursor"]
    ASTViewerSync --> SpatialIndex["Spatial Index _lineIndex"]
    SpatialIndex --> NodeHighlight["ASTNode Highlight & Scroll"]

    subgraph "Code Entity Space"
      ASTViewer["client/js/astViewer.js:ASTViewer"]
      InitFn["client/js/astViewer.js:init()"]
      SearchFn["client/js/astViewer.js:performSearch()"]
      IndexMap["client/js/astViewer.js:_lineIndex"]
    end

    UserCursor -.-> ASTViewer
    EditorManager -.-> InitFn
    ASTViewerSync -.-> SearchFn
    SpatialIndex -.-> IndexMap
```

Sources: [client/js/astViewer.js:15-38](), [client/js/astViewer.js:64-90]()

---

## Data Flow and Component Integration

The scope and AST analysis pipeline processes input code through initialization routines, builds spatial reference maps, and manages user interactions via search and event listeners.

```mermaid
title "Scope and AST Data Flow Pipeline"

graph TD
    InputCode["Source Code Input"] --> ParseCode["ASTViewer.updateFromCode"]
    ParseCode --> BuildTree["Generate AST & Node Map"]
    BuildTree --> SpatialMap["Build Spatial Line Index"]
    
    UserSearch["User Search Query"] --> Debounce["Search Input Debounce (150ms)"]
    Debounce --> ExecuteSearch["ASTViewer.performSearch"]
    ExecuteSearch --> ExpandParents["Auto-expand Parent AST Nodes"]
    ExpandParents --> HighlightMatch["Highlight & Scroll to Match"]

    subgraph "Code Entity Space"
      ParseAST["client/js/astViewer.js:updateFromCode"]
      SearchHandler["client/js/astViewer.js:setupSearchListeners"]
      MatchNav["client/js/astViewer.js:navigateSearch"]
    end

    ParseCode -.-> ParseAST
    Debounce -.-> SearchHandler
    ExecuteSearch -.-> MatchNav
```

Sources: [client/js/astViewer.js:64-120](), [client/js/astViewer.js:125-198]()

---

# Page: String Decoder

# String Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/js/stringDecoder.js](client/js/stringDecoder.js)

</details>



The String Decoder utility pane (`client/js/stringDecoder.js`) provides an interactive interface for analysts to inspect, transform, and decode obfuscated string literals encountered during deobfuscation workflows. It supports standard encoding formats (Hex, Unicode, Base64, URL encoding, ROT13), safe JavaScript evaluation, and arbitrary custom transformation scripts, alongside direct line-level integration with the Monaco editor.

---

## 1. Initialization and Event Binding

The decoder component is anchored by the `StringDecoder` singleton object. Initialization occurs via the `init()` method, which sets up DOM event listeners and binds editor interaction hooks.

```javascript
  init() {
    this.setupEventListeners();
    this.setupEditorLineClick();
  },
```
*[client/js/stringDecoder.js:9-12]*

User actions—such as typing into the decoder input field, clicking decode buttons, altering custom script text, or switching the active decoder radio button—trigger immediate UI updates or re-evaluations via `setupEventListeners()` [client/js/stringDecoder.js:17-52](). When the active decoding strategy is set to custom, changes to `#decoder-custom-script` automatically re-trigger the decoding pipeline [client/js/stringDecoder.js:38-43]().

Sources: `client/js/stringDecoder.js:9-52`

---

## 2. Built-in Decoding Formats

The core routing logic resides in the `decode()` function, which reads the current input value and selected decode type, processes the text, and writes the output or formatting errors to the output element (`#decoder-output`) [client/js/stringDecoder.js:88-137]().

```mermaid
graph TD
    A["decode()"] --> B{"getDecodeType()"}
    B -->|"hex"| C["decodeHex()"]
    B -->|"unicode"| D["decodeUnicode()"]
    B -->|"base64"| E["decodeBase64()"]
    B -->|"url"| F["decodeUrl()"]
    B -->|"rot13"| G["decodeRot13()"]
    B -->|"eval"| H["decodeEval()"]
    B -->|"custom"| I["decodeCustom()"]
    C --> J["OutputElement"]
    D --> J
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
```
*Figure 1: Control flow of `StringDecoder.decode()` routing requests to specific decoder implementations.*

Sources: `client/js/stringDecoder.js:88-137`

### Hex and Unicode Handlers
* **`decodeHex(input)`**: Parses escape sequences such as `\xNN`, space-separated `0xNN` bytes, or raw contiguous hexadecimal strings, converting them via `String.fromCharCode()` [client/js/stringDecoder.js:189-213]().
* **`decodeUnicode(input)`**: Decodes `\uNNNN`, ES6 `\u{NNNN}` code points, and `U+NNNN` formats via `String.fromCharCode()` and `String.fromCodePoint()` [client/js/stringDecoder.js:218-235]().

Sources: `client/js/stringDecoder.js:189-235`

---

## 3. Dynamic Evaluation and Custom Scripts

For complex obfuscation schemes where static decoding is insufficient, the string decoder offers evaluation and custom script sandboxing.

* **`decodeEval(input)`**: Evaluates the input string directly as a JavaScript expression within a `try...catch` block, converting the result to a string representation [client/js/stringDecoder.js:142-150]().
* **`decodeCustom(input)`**: Dynamically constructs a function instance using `new Function('input', script)` where `input` is passed as an argument, allowing custom JavaScript transformations to execute against the input buffer [client/js/stringDecoder.js:155-170]().

```javascript
  decodeCustom(input) {
    const script = document.getElementById('decoder-custom-script')?.value || '';
    
    if (!script.trim()) {
      return input;
    }
    
    try {
      const fn = new Function('input', script);
      const result = fn(input);
      return result !== undefined ? String(result) : '';
    } catch (e) {
      throw new Error(`Custom script error: ${e.message}`);
    }
  },
```
*[client/js/stringDecoder.js:155-170]*

Sources: `client/js/stringDecoder.js:142-170`

---

## 4. Editor Line Integration

The string decoder integrates directly with the main source editors by listening to click events dispatched from the editor manager.

```mermaid
graph TD
    A["EditorManager"] -->|"editor-line-clicked"| B["window.addEventListener"]
    B -->|"EventDetail(line,content,source)"| C["StringDecoder.setupEditorLineClick()"]
    C -->|"setInput(content)"| D["DecoderInputDOM"]
    D -->|"input event"| E["StringDecoder.decode()"]
```
*Figure 2: Event flow bridging editor line selections to the String Decoder input field.*

When an analyst clicks a line in the Monaco editor, a custom `editor-line-clicked` event is fired. The `StringDecoder` captures this event, extracts the line content, and populates the decoder input field for immediate inspection [client/js/stringDecoder.js:57-64]().

Additionally, processed outputs can be copied to the system clipboard via `copyOutput()`, which interfaces with `navigator.clipboard` and logs success or error states through `App.log()` [client/js/stringDecoder.js:175-184]().

Sources: `client/js/stringDecoder.js:57-64`, `client/js/stringDecoder.js:175-184`

---

# Page: Client API Layer and Worker

# Client API Layer and Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/js/api.js](client/js/api.js)
- [client/js/babel-bundle.js](client/js/babel-bundle.js)
- [client/js/transformWorker.js](client/js/transformWorker.js)

</details>



## Purpose and Scope

The Client API Layer and Worker subsystem provides the frontend application interface for communicating with the Express backend server and offloading CPU-intensive Abstract Syntax Tree (AST) transformations to a background Web Worker. This page details the implementation of HTTP request wrappers, the request cancellation architecture, nesting-depth preflight checks to prevent browser and server stack overflows, background worker offloading via message passing, and the bundled Babel runtime environment.

Sources: `client/js/api.js:1-150` [client/js/api.js](), `client/js/transformWorker.js:1-33` [client/js/transformWorker.js](), `client/js/babel-bundle.js:1-27` [client/js/babel-bundle.js]()

---

## API Module and HTTP Wrappers

The core client-side communication layer is implemented as the `API` singleton object defined in `client/js/api.js`. It exposes asynchronous methods that wrap REST endpoints under the `/api` base URL (`API.baseUrl`).

Key responsibilities of the `API` module include:
- Request dispatching with automatic JSON serialization for request payloads [client/js/api.js:102-121]().
- Response validation and error extraction [client/js/api.js:122-139]().
- Specialized transform action wrappers such as `API.parse(code)` [client/js/api.js:175-186](), `API.generate(ast)` [client/js/api.js:191-196](), `API.runTransform(code, transform, config)` [client/js/api.js:201-206](), and `API.runChain(code, recipe, stepMode)` [client/js/api.js:211-216]().

```mermaid
graph TD
    UI["UI Components / EditorManager"] -->|Calls method| APIObj["API Object (client/js/api.js)"]
    APIObj -->|Serializes body & wraps fetch| Fetch["fetch('/api/transform/*')"]
    Fetch -->|HTTP POST/GET| Server["Express Server REST API"]
    Server -->|JSON Response| APIObj
    APIObj -->|Resolves Promise| UI

    sub5["Sources: client/js/api.js:102-251"]
    style sub5 fill:none,stroke:none
```
*Figure 1: Natural language to code space mapping for `API` request encapsulation.*

Sources: `client/js/api.js:6-251` [client/js/api.js]()

---

## Request Cancellation and Abort Handling

To ensure responsiveness when a user cancels a running deobfuscation task or modifies state mid-request, the `API` module manages an active `AbortController` instance (`API._currentAbortController`) [client/js/api.js:16-16]().

- **Cancellation Trigger**: Invoking `API.cancel()` aborts the active `AbortController` signal, clears pending worker callback mappings in `API._workerCallbacks`, and safely halts ongoing network streams [client/js/api.js:81-88]().
- **Signal Binding**: Every `API.request()` invocation instantiates a fresh `AbortController` and attaches its `.signal` to the underlying `fetch` configuration object [client/js/api.js:107-114]().
- **Error Interception**: If an operation is aborted, `fetch` throws an `AbortError`, which is intercepted and translated into a standardized `'Operation cancelled'` exception [client/js/api.js:141-143]().

```mermaid
graph TD
    UserAction["User Clicks Cancel"] -->|Invokes| APICancel["API.cancel()"]
    APICancel -->|Triggers| AbortCtrl["API._currentAbortController.abort()"]
    APICancel -->|Clears| Callbacks["API._workerCallbacks.clear()"]
    AbortCtrl -->|Signals AbortError| FetchReq["fetch() Request"]
    FetchReq -->|Catches AbortError| ErrorHandler["Throw 'Operation cancelled'"]

    sub6["Sources: client/js/api.js:81-88,141-143"]
    style sub6 fill:none,stroke:none
```
*Figure 2: Natural language to code space mapping for the cancellation flow utilizing `AbortController`.*

Sources: `client/js/api.js:15-17,81-97,140-149` [client/js/api.js]()

---

## Nesting-Depth Preflight Check

Obfuscated JavaScript files—particularly those utilizing JSFuck-style encoding—frequently contain thousands of nested brackets, parentheses, or braces. Passing such code directly to Babel parsers or AST transformers can trigger a native JavaScript call stack overflow, crashing the browser tab or server process.

To mitigate this, `API.checkNestingDepth(code, maxDepth)` scans the initial portion of code strings prior to parsing [client/js/api.js:156-170]().
- **Scan Window**: It iterates through characters up to a maximum length threshold (`Math.min(code.length, 100000)`) [client/js/api.js:158-158]().
- **Tracker**: Incrementally tracks nesting depth on encountering `[`, `(`, or `{`, and decrements on closing tokens [client/js/api.js:160-167]().
- **Early Exit / Guard**: If the current nesting level exceeds `maxDepth` (default: `300`), it immediately halts execution and throws a detailed error instructing the user to evaluate via the browser console [client/js/api.js:164-164,178-180]().

Sources: `client/js/api.js:156-186` [client/js/api.js]()

---

## Transform Worker Offloading

To keep the main UI thread responsive during heavy AST parsing, generation, and transformations, the workbench can offload operations to a dedicated Web Worker initialized at `client/js/transformWorker.js` [client/js/transformWorker.js:1-4]().

### Worker Lifecycle and Initialization
- **Worker Bootstrapping**: `API.initWorker()` spawns the worker script from `/js/transformWorker.js` [client/js/api.js:21-26]().
- **Message Protocol**: The main thread communicates asynchronously via `API._workerRequest(type, payload)`, mapping request identifiers (`_workerId`) to outstanding promise resolvers stored in `_workerCallbacks` [client/js/api.js:70-76]().
- **Fallback Mechanism**: If worker initialization fails or times out after 5,000 milliseconds, the system falls back gracefully to server-side or synchronous execution paths [client/js/api.js:52-64]().

### Worker Execution Sandbox
Inside `client/js/transformWorker.js`, incoming messages are processed based on their `type` (`parse`, `generate`, `transform`, `format`, `runChain`) [client/js/transformWorker.js:147-219](). 
The `runTransform` function sets up a secure, isolated evaluation context:
- **Console Capture**: A custom `console` mock captures `log`, `warn`, `error`, and `info` calls into a local `logs` array [client/js/transformWorker.js:63-68]().
- **Smart Traverse**: Wraps Babel's `traverse` utility to validate visitor signatures and flag modification states [client/js/transformWorker.js:70-85]().
- **Safe Globals Injection**: User transform code is evaluated using `new Function(...)` with explicitly injected globals (`ast`, `traverse`, `t`, `config`, `stats`, standard built-ins, and helper utilities like `run()`) [client/js/transformWorker.js:120-133]().

Sources: `client/js/api.js:21-76` [client/js/api.js](), `client/js/transformWorker.js:1-219` [client/js/transformWorker.js]()

---

## Bundled Babel Runtime

Because Web Workers operate in a separate global scope without direct access to Node.js modules or main-thread module loaders, all required Babel packages are pre-bundled into a single self-contained script: `client/js/babel-bundle.js` [client/js/transformWorker.js:7]().

- **Build Origin**: Generated via esbuild from `scripts/babel-bundle-entry.js` [client/js/transformWorker.js:6]().
- **Worker Import**: Loaded directly inside the Web Worker via `importScripts('./babel-bundle.js')` [client/js/transformWorker.js:7]().
- **Exposed Globals**: Assigns parser, traverse, generator, and types modules to `self` properties (`self.babelParser`, `self.babelTraverse`, `self.babelGenerator`, `self.babelTypes`), which are subsequently retrieved by `transformWorker.js` [client/js/transformWorker.js:10-14]().

Sources: `client/js/babel-bundle.js:1-27` [client/js/babel-bundle.js](), `client/js/transformWorker.js:6-14` [client/js/transformWorker.js]()

---

# Page: Server

# Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/index.js](server/index.js)

</details>



## Purpose and Scope

The server component is an Express-based backend [server/index.js:1-12]() responsible for managing file-backed data storage, serving static client assets [server/index.js:28-31](), mounting API routes [server/index.js:34-37](), and orchestrating AST transformations. It supports both standard Node.js execution and standalone binary packaging via `pkg` [server/index.js:15]().

This is a parent page providing a high-level overview. For deep technical details, refer to the child pages:
- For endpoint specifications, see [REST API Routes](#3.1).
- For transformation execution logic and sandboxing, see [Transform Engine](#3.2).

---

## Server Startup and Lifecycle

The server initializes by configuring Express middleware [server/index.js:23](), establishing persistence directories via `ensureDataDirs()` [server/index.js:40-57](), and binding to a configurable port [server/index.js:12](). 

```mermaid
graph TD
    Start["Node.js Process"] --> Index["server/index.js"]
    Index --> PkgCheck["Check isPkg process.pkg"]
    Index --> SetupDirs["ensureDataDirs()"]
    SetupDirs --> MakeData["fs.mkdir data/ & plugins/"]
    MakeData --> SetGlobal["global.DATA_BASE_PATH"]
    SetGlobal --> BindApp["app.listen(PORT)"]
    BindApp --> Running["Express Server Ready"]

    style Index fill:none,stroke:#000,stroke-width:1px
    style SetupDirs fill:none,stroke:#000,stroke-width:1px
    style BindApp fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Server initialization and asynchronous directory bootstrapping sequence.*

Sources: `server/index.js:1-82`

---

## Packaging Paths and Static Assets

To ensure seamless deployment as either a script or a standalone executable compiled with `pkg`, the server dynamically resolves execution paths [server/index.js:14-20](). 

- **`isPkg`**: Boolean check detecting if `process.pkg` is defined [server/index.js:15]().
- **`getBasePath()`**: Resolves to the directory containing the executable when packaged, or the project root during local development [server/index.js:18]().
- **Static Serving**: Serves frontend assets from the `client` directory and the Monaco Editor library directly from `node_modules` [server/index.js:28-31]().

```mermaid
graph LR
    Req["HTTP Request"] --> App["server/index.js Express App"]
    App --> StaticClient["express.static client/"]
    App --> StaticMonaco["express.static monaco-editor/min"]
    App --> API["Mount /api/* Routers"]
    
    subgraph "Filesystem Context"
        IsPkg["isPkg flag"] --> BasePath["getBasePath()"]
        BasePath --> DataDir["data/ directories"]
        BasePath --> PluginDir["plugins/ directories"]
    end

    style App fill:none,stroke:#000,stroke-width:1px
    style IsPkg fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Routing architecture and packaging path resolution.*

Sources: `server/index.js:14-38`

---

## Route Mounting and API Overview

The server delegates endpoint handling to modular route handlers imported into `server/index.js` [server/index.js:6-9](). These routers manage everything from AST transformations to file CRUD operations.

| Mount Point | Route Module | Description |
| :--- | :--- | :--- |
| `/api/transform` | `transformRoutes` [server/index.js:34]() | AST parsing, code generation, rule execution, and scope analysis. |
| `/api/plugins` | `pluginRoutes` [server/index.js:35]() | Custom plugin management and storage under `data/plugins/`. |
| `/api/projects` | `projectRoutes` [server/index.js:36]() | Project state persistence under `data/projects/`. |
| `/api/scripts` | `scriptRoutes` [server/index.js:37]() | Quick script storage under `data/scripts/`. |

For detailed information on request payloads and response formats, see [REST API Routes](#3.1).

Sources: `server/index.js:5-38`

---

# Page: REST API Routes

# REST API Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/routes/plugins.js](server/routes/plugins.js)
- [server/routes/projects.js](server/routes/projects.js)
- [server/routes/scripts.js](server/routes/scripts.js)
- [server/routes/transform.js](server/routes/transform.js)

</details>



## Purpose and Scope

The `jsdeob-workbench` server exposes a set of Express REST API endpoints mounted under the `/api` namespace. These endpoints manage code parsing, AST manipulation, single transform execution, optimized batch recipe chaining, and file-backed persistence for user projects, custom scripts, and category-organized plugins. 

This page serves as a high-level parent overview of the backend routing architecture. For granular technical details regarding specific endpoint payloads, stack-overflow guards, and file storage mechanisms, refer to the child pages:
- For transform execution, parsing, generation, and scope analysis, see [Transform Routes](#3.1.1).
- For CRUD operations, validation, import/export workflows, and file-backed storage under `data/` and `plugins/`, see [Plugins, Scripts and Projects Routes](#3.1.2).

Sources: `server/routes/transform.js:1-192]`, `server/routes/plugins.js:1-168]`, `server/routes/projects.js:1-40]`, `server/routes/scripts.js:1-35]()`

---

## Architectural Overview of API Endpoints

The Express application mounts four primary route handlers to dispatch incoming HTTP requests to their corresponding domain modules. 

Diagram: API Routing Architecture
```mermaid
graph TD
    ClientRequest["Client HTTP Request"] --> ExpressApp["Express Server App"]
    
    ExpressApp --> TransformRoute["/api/transform routes\nserver/routes/transform.js"]
    ExpressApp --> PluginsRoute["/api/plugins routes\nserver/routes/plugins.js"]
    ExpressApp --> ProjectsRoute["/api/projects routes\nserver/routes/projects.js"]
    ExpressApp --> ScriptsRoute["/api/scripts routes\nserver/routes/scripts.js"]

    TransformRoute --> ParserEngine["@babel/parser & @babel/generator"]
    TransformRoute --> TransformRunner["server/transforms/runner.js"]
    
    PluginsRoute --> FileScan["fs.readdir / fs.readFile"]
    ProjectsRoute --> ProjectStorage["data/projects/*.json"]
    ScriptsRoute --> ScriptStorage["data/scripts/*.json"]
```
Sources: `server/routes/transform.js:1-15]`, `server/routes/plugins.js:1-15]`, `server/routes/projects.js:1-10]`, `server/routes/scripts.js:1-15]()`

---

## Core Endpoint Categories

### 1. Transform Endpoints (`/api/transform`)
Managed in `server/routes/transform.js`, these routes provide core AST operations and execution pipelines:
- **Parse & Generate**: Convert raw JavaScript code to Babel AST (`/parse`) and generate source code from AST (`/generate`) [server/routes/transform.js:16-49]().
- **Single Execution**: Run a single built-in or custom transform against code (`/run`) [server/routes/transform.js:51-85]().
- **Recipe Chaining**: Execute multi-step deobfuscation recipes with parsing optimizations and nesting-depth preflight checks (`/run-chain`) [server/routes/transform.js:87-192]().

For detailed information on parsing behavior, built-in lookup, and stack-overflow protection, see [Transform Routes](#3.1.1).

Sources: `server/routes/transform.js:1-192]()`

### 2. Plugin Endpoints (`/api/plugins`)
Managed in `server/routes/plugins.js`, these endpoints scan the file system for modular transformation passes:
- **Plugin Discovery**: Scans `plugins/` subfolders as categories and reads user-saved JSON metadata from `data/plugins/` [server/routes/plugins.js:110-168]().
- **Config Extraction**: Extracts parameter hints from inline comments via `extractConfigHints()` [server/routes/plugins.js:22-62]().

For detailed information on folder scanning and config hint parsing, see [Plugins, Scripts and Projects Routes](#3.1.2).

Sources: `server/routes/plugins.js:1-207]()`

### 3. Project Endpoints (`/api/projects`)
Managed in `server/routes/projects.js`, these routes handle workspace persistence:
- **CRUD Operations**: Create, read, update, and delete workbench project states stored as JSON files under `data/projects/` [server/routes/projects.js:11-138]().
- **Import/Export**: Facilitates project duplication and clean export without internal IDs [server/routes/projects.js:140-212]().

For detailed schemas and storage mechanisms, see [Plugins, Scripts and Projects Routes](#3.1.2).

Sources: `server/routes/projects.js:1-212]()`

### 4. Script Endpoints (`/api/scripts`)
Managed in `server/routes/scripts.js`, quick scripts allow users to save and run custom transform snippets:
- **Validation**: Validates user transform code using `transformRunner.validateTransform()` before writing to disk [server/routes/scripts.js:63-68]().
- **Storage**: Persists scripts to `data/scripts/` with unique identifiers [server/routes/scripts.js:69-84]().

For detailed validation and script storage rules, see [Plugins, Scripts and Projects Routes](#3.1.2).

Sources: `server/routes/scripts.js:1-147]()`

---

## Request Execution Flow

Diagram: Transform Execution and Persistence Pipeline
```mermaid
graph TD
    Incoming["Client Request /api/transform/run-chain"] --> Preflight["Nesting Depth & Stack Overflow Check"]
    Preflight --> ParseAST["parser.parse code"]
    
    ParseAST --> LoopRecipe["For each recipe step"]
    LoopRecipe --> CheckType{"builtin or custom transform?"}
    
    CheckType -->|Builtin| RunBuiltin["builtInTransforms id"]
    CheckType -->|Custom/Plugin| RunDirect["directRunner.runTransform"]
    
    RunBuiltin --> UpdateState["Update currentAST / currentCode"]
    RunDirect --> UpdateState
    
    UpdateState --> FinishChain["Generate Final Code & Return JSON"]
```
Sources: `server/routes/transform.js:87-192]`, `server/transforms/runner.js:1-50]()`

---

## Child Pages Navigation

- [Transform Routes](#3.1.1) — Detailed specifications for `/api/transform/*` endpoints, including AST caching, step execution, and nesting-depth safety guards.
- [Plugins, Scripts and Projects Routes](#3.1.2) — Detailed specifications for CRUD workflows, import/export formats, and file storage patterns under `data/` and `plugins/`.

Sources: `server/routes/transform.js:1-192]`, `server/routes/plugins.js:1-207]`, `server/routes/projects.js:1-212]`, `server/routes/scripts.js:1-147]()`

---

# Page: Transform Routes

# Transform Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/routes/transform.js](server/routes/transform.js)

</details>



The `server/routes/transform.js` module provides the core REST API endpoints responsible for parsing JavaScript source code into Abstract Syntax Trees (AST), generating code from ASTs, executing single transforms, running multi-step transform recipe chains, analyzing scopes, and managing built-in transform routines. It also integrates safety guards to prevent stack overflow exceptions caused by maliciously or deeply nested code structures.

Sources: [server/routes/transform.js:1-192]()

## Core Endpoints Overview

The router exposes several primary HTTP POST endpoints under the transform route namespace:

- `POST /parse`: Accepts a JSON body containing `code`. It invokes `parser.parse()` from `@babel/parser` with unambiguous source type and plugins for `jsx`, `typescript`, and `decorators-legacy` [server/routes/transform.js:16-23](). If parsing triggers a stack overflow exception due to extreme nesting, it catches the error and responds with an HTTP 400 status code and diagnostic instructions [server/routes/transform.js:25-34]().
- `POST /generate`: Accepts an `ast` object in the request body and converts it back into source code using `generate()` from `@babel/generator` with comments enabled and compact mode disabled [server/routes/transform.js:38-49]().
- `POST /run`: Executes a single transform on provided code. It supports `builtin` transforms loaded from `builtInTransforms[transform.id]` as well as custom user, inline, script, example, plugin, or folder transforms executed via `directRunner.runTransform()` [server/routes/transform.js:52-71](). It returns the transformed code, execution statistics, logs, and duration [server/routes/transform.js:73-81]().

### Transform Request Execution Flow

```mermaid
graph TD
    Client["Client Request"] --> ParseRoute["router.post('/parse')"]
    Client --> GenerateRoute["router.post('/generate')"]
    Client --> RunRoute["router.post('/run')"]
    
    ParseRoute --> Parser["parser.parse()"]
    GenerateRoute --> Generator["generate()"]
    
    RunRoute --> CheckType{"transform.type"}
    CheckType -->|builtin| BuiltinFn["builtInTransforms[transform.id]"]
    CheckType -->|user/plugin/script| DirectRunner["directRunner.runTransform()"]
```
Sources: [server/routes/transform.js:16-85]()

## Optimized Recipe Chain Execution (`/run-chain`)

The `POST /run-chain` endpoint executes an ordered array of transform steps against a single input string [server/routes/transform.js:88-93](). To maximize performance, it parses the input code into an AST *once* at the beginning of the chain (`currentAST`), passes the AST directly between sequential transforms, and only regenerates source code or re-parses when structural mutations require it [server/routes/transform.js:115-182]().

Each entry in the `recipe` array is inspected; disabled steps are skipped [server/routes/transform.js:123-131](). Depending on whether a step is a `builtin` module or a user-defined script, the runner invokes the corresponding transform function with optimization flags (`inputIsAST: true`, `returnAST: true`) [server/routes/transform.js:139-183]().

### Recipe Chain Execution Architecture

```mermaid
graph TD
    Start["router.post('/run-chain')"] --> NestCheck["Nesting Depth Scan"]
    NestCheck --> InitialParse["parser.parse(code)"]
    InitialParse --> Loop{"For each recipe step"}
    
    Loop --> CheckEnabled{"transform.enabled"}
    CheckEnabled -->|No| Skip["Skip Step"] --> Loop
    CheckEnabled -->|Yes| CheckTypeChain{"transform.type"}
    
    CheckTypeChain -->|builtin| RunBuiltin["builtInTransforms[transform.id]()"]
    CheckTypeChain -->|user/plugin| RunDirect["directRunner.runTransform()"]
    
    RunBuiltin --> UpdateAST["Update currentAST / currentCode"]
    RunDirect --> UpdateAST
    
    UpdateAST --> CheckLast{"Is Last Step or stepMode"}
    CheckLast -->|Yes| GenCode["generate(currentAST)"]
    CheckLast -->|No| Loop
    GenCode --> End["Return Results"]
```
Sources: [server/routes/transform.js:88-192]()

## Nesting and Stack-Overflow Guards

Because obfuscated scripts (such as JSFuck or heavily packed payloads) frequently exceed JavaScript engine call-stack limits during parsing or traversal, `server/routes/transform.js` implements proactive heuristics:

1. **Preflight Character Scan**: In `/run-chain`, the engine scans up to the first `100,000` characters of the input string to calculate maximum nesting depth by tracking opening and closing brackets `[`, `(`, `{` vs `]`, `)`, `}` [server/routes/transform.js:95-106](). If `maxNesting > 500`, the route immediately short-circuits and returns an HTTP 400 error before invoking Babel parsers [server/routes/transform.js:108-113]().
2. **Parser Exception Interception**: The `/parse` endpoint explicitly inspects caught parsing error messages for the substring `'stack'` to identify stack overflow conditions, returning a descriptive error message [server/routes/transform.js:26-32]().

Sources: [server/routes/transform.js:25-34](), [server/routes/transform.js:95-113]()

---

# Page: Plugins, Scripts and Projects Routes

# Plugins, Scripts and Projects Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/routes/plugins.js](server/routes/plugins.js)
- [server/routes/projects.js](server/routes/projects.js)
- [server/routes/scripts.js](server/routes/scripts.js)

</details>



## Purpose and Scope

This page documents the server-side routing module for plugins, user scripts, and workbench projects located in `server/routes/`. These endpoints provide file-backed storage, CRUD operations, import/export capabilities, configuration parameter extraction, and code validation under the `data/` and `plugins/` directories.

Sources: [server/routes/plugins.js:1-207](), [server/routes/projects.js:1-212](), [server/routes/scripts.js:1-147]()

---

## Storage Layout and Base Path Resolution

All three route modules utilize a helper function `getBasePath()` to determine the root directory for file-backed operations. This supports standard execution as well as packaged environments (such as `pkg`) via the `global.DATA_BASE_PATH` override.

```
server/routes/
├── plugins.js  --> Scans "plugins/" and "data/plugins/"
├── projects.js --> Manages "data/projects/"
└── scripts.js  --> Manages "data/scripts/"
```

* `getBasePath()` evaluates `global.DATA_BASE_PATH || path.join(__dirname, '../..')` [server/routes/plugins.js:8-14](), [server/routes/projects.js:7-9](), [server/routes/scripts.js:8-10]().
* Plugin files reside either in category subfolders under `plugins/` or as metadata JSON records under `data/plugins/`.
* Projects and scripts are serialized as JSON documents stored in `data/projects/` and `data/scripts/` respectively.

Sources: [server/routes/plugins.js:8-15](), [server/routes/projects.js:7-10](), [server/routes/scripts.js:8-15]()

---

## Plugins Routes (`/api/plugins`)

The plugins router exposes endpoints to list, retrieve, and inspect built-in and user-saved transform plugins.

### Category Scanning and Config Hint Extraction
* `router.get('/')` reads the root plugins directory, treating each subdirectory as a distinct category [server/routes/plugins.js:110-134]().
* `scanPluginFolder(folderPath, category)` reads individual `.js` files, generating readable names via `fileNameToReadable()` and parsing configuration parameter hints [server/routes/plugins.js:68-107]().
* `extractConfigHints(code)` parses JSDoc-style comments matching `// CONFIG PARAMETERS:` to automatically infer parameter types (`string`, `array`, `number`, `boolean`, `object`) [server/routes/plugins.js:22-62]().
* User-saved plugins are loaded separately from `data/plugins/` JSON files and appended with the category `user-saved` [server/routes/plugins.js:136-158]().

### Single Plugin Retrieval
* `router.get('/:id')` checks if the requested ID corresponds to a folder-based plugin (using a hyphen-separated format `category-filename`) or a user-saved JSON record in `data/plugins/` [server/routes/plugins.js:171-207]().

```mermaid
graph TD
    subcode["Code Entity Space: plugins.js"]
        A["router.get('/')"] --> B["scanPluginFolder"]
        B --> C["extractConfigHints"]
        A --> D["getUserPluginsDir"]
        E["router.get('/:id')"] --> F["fs.readFile"]
    end

    Sources: [server/routes/plugins.js:22-207]()
```

Sources: [server/routes/plugins.js:22-207]()

---

## Scripts Routes (`/api/scripts`)

The scripts router manages user-created quick scripts and custom transform scripts stored in `data/scripts/`.

### CRUD and Code Validation
* `router.get('/')` lists all script JSON files present in the scripts directory [server/routes/scripts.js:18-35]().
* `router.post('/')` creates a new script entry after validating the provided JavaScript source code via `transformRunner.validateTransform(code)` [server/routes/scripts.js:54-90](). If validation fails, it returns an HTTP 400 error.
* `router.put('/:id')` updates an existing script, re-validating the code if it has been modified [server/routes/scripts.js:93-130]().
* `router.delete('/:id')` unlinks the corresponding JSON file from disk [server/routes/scripts.js:133-145]().

```mermaid
graph TD
    subcode["Code Entity Space: scripts.js"]
        S1["router.post('/')"] --> S2["ensureDir"]
        S2 --> S3["transformRunner.validateTransform"]
        S3 --> S4["fs.writeFile"]
        S5["router.put('/:id')"] --> S6["transformRunner.validateTransform"]
        S6 --> S7["fs.writeFile"]
    end

    Sources: [server/routes/scripts.js:13-122]()
```

Sources: [server/routes/scripts.js:13-145]()

---

## Projects Routes (`/api/projects`)

The projects router implements project state management, persistence, duplication, import, and export capabilities under `data/projects/`.

### Operations Summary
* **Listing (`GET /`)**: Reads all project JSON files, extracts lightweight metadata (ID, name, description, timestamps, recipe count), and sorts them by `updatedAt` in descending order [server/routes/projects.js:11-40]().
* **Retrieval (`GET /:id`)**: Loads and parses the full project JSON document [server/routes/projects.js:42-56]().
* **Creation (`POST /`)**: Generates a new UUID via `uuidv4()`, initializes default input code, output code, recipe arrays, and history logs, then persists to disk [server/routes/projects.js:58-89]().
* **Update (`PUT /:id`)**: Merges updates into existing project properties and bumps the `updatedAt` timestamp [server/routes/projects.js:92-123]().
* **Deletion (`DELETE /:id`)**: Removes the project file via `fs.unlink()` [server/routes/projects.js:126-138]().
* **Duplication (`POST /:id/duplicate`)**: Reads an existing project, assigns a new UUID, appends `(Copy)` to the name, and saves it as a new file [server/routes/projects.js:141-169]().
* **Export (`GET /:id/export`)**: Strips internal identifiers and returns a clean exportable JSON structure containing code and recipe steps [server/routes/projects.js:172-201]().
* **Import (`POST /import`)**: Accepts an external project payload, validates its format, assigns a new UUID, and stores it in the projects directory [server/routes/projects.js:203-212]().

```mermaid
graph TD
    subcode["Code Entity Space: projects.js"]
        P1["router.post('/')"] --> P2["uuidv4"]
        P2 --> P3["fs.writeFile"]
        P4["router.post('/:id/duplicate')"] --> P5["uuidv4"]
        P5 --> P6["fs.writeFile"]
        P7["router.get('/:id/export')"] --> P8["map recipe items"]
        P9["router.post('/import')"] --> P10["uuidv4"]
    end

    Sources: [server/routes/projects.js:58-212]()
```

Sources: [server/routes/projects.js:1-212]()

---

# Page: Transform Engine

# Transform Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/transforms/helpers.js](server/transforms/helpers.js)
- [server/transforms/index.js](server/transforms/index.js)
- [server/transforms/runner.js](server/transforms/runner.js)

</details>



## Purpose and Scope

The Transform Engine manages the execution lifecycle of user-provided transform scripts, quick scripts, and built-in deobfuscation passes within the workbench. It provides a sandboxed execution environment via `new Function` [server/transforms/runner.js:96-102](), standardizes AST parsing and code generation via shared helper utilities [server/transforms/helpers.js:23-114](), and dynamically loads built-in modules at startup [server/transforms/index.js:45-85](). 

As a parent page, this document outlines the high-level architecture of the transform subsystem. For detailed implementation mechanics, see [Transform Runner and Injected Globals](#3.2.1) and [Built-in Transforms](#3.2.2).

---

## Execution Pipeline Overview

The transform engine processes inputs either as raw code strings or direct Abstract Syntax Trees (ASTs). When a transform executes, the engine ensures a valid AST is present, sets up logging and modification tracking, and invokes the transformation logic.

Transform Creation Architecture:

```mermaid
graph TD
  "InputSource" -->|"inputIsAST / string"| A["createTransform (helpers.js)"]
  A --> B["parseCode (helpers.js)"]
  B --> C["transformFn (AST, config)"]
  C --> D["generateCode (helpers.js)"]
  D --> E["Formatted Output (code/ast, stats)"]
```

Shared helper functions in `server/transforms/helpers.js` simplify transform authoring by abstracting repetitive parsing and code generation boilerplate. Functions like `createTransform()` [server/transforms/helpers.js:23-65]() and `createASTTransform()` [server/transforms/helpers.js:71-92]() wrap raw visitor logic to handle configuration inputs and return formatting automatically.

Sources: `server/transforms/helpers.js:23-114`, `server/transforms/runner.js:19-31`

---

## Registry and Module Loading

Built-in transforms are organized within the `server/transforms/builtins/` directory. On server startup, the engine scans this directory, clears the module require cache to support development hot-reloading, and normalizes filenames into camelCase identifiers [server/transforms/index.js:45-83]().

Built-in Loading Flow:

```mermaid
graph TD
  A["BUILTINS_DIR (index.js)"] --> B["loadTransformsFromDir"]
  B --> C["Require and Cache Clear"]
  C --> D["TransformMap (transforms)"]
  C --> E["filePathMap (index.js)"]
```

The resulting `TransformMap` exposes each pass by its camelCase ID, while `filePathMap` tracks source file paths to support runtime source inspection [server/transforms/index.js:71-73]().

Sources: `server/transforms/index.js:35-112`

---

## Sub-Topics and Child Pages

- **[Transform Runner and Injected Globals](#3.2.1)**: Deep dive into the `runTransform` pipeline, sandboxed `new Function` injections (`ast`, `traverse`, `t`, `config`, `stats`, `parser`, `generate`, `run`), console capture mechanisms, and syntax validation.
- **[Built-in Transforms](#3.2.2)**: Comprehensive catalog of built-in deobfuscation passes, categorizations, configuration parameters, and operational details.

---

# Page: Transform Runner and Injected Globals

# Transform Runner and Injected Globals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/transforms/helpers.js](server/transforms/helpers.js)
- [server/transforms/runner.js](server/transforms/runner.js)

</details>



This page covers the core execution engine of the deobfuscation workbench backend, located primarily in `server/transforms/runner.js` and `server/transforms/helpers.js`. It details the `runTransform` pipeline, sandbox injection via `new Function`, console capture, smart traversal helpers, and syntax validation.

---

## 1. The `runTransform` Pipeline and Data Flow

The `runTransform` function accepts code strings or existing Abstract Syntax Trees (ASTs), parses them when necessary via `@babel/parser`, executes user-provided transform scripts within a sandboxed environment, and produces modified code or AST output alongside execution statistics, console logs, and modification flags [server/transforms/runner.js:19-128]().

```mermaid
graph TD
    sub:Input["Input (\"string\" or AST)"] --> parse[parser.parse]
    parse --> ast["AST Object"]
    ast --> sandbox["new Function() Sandbox"]
    sandbox --> visitorCheck["module.exports Visitor Check"]
    visitorCheck --> traverse["smartTraverse()"]
    traverse --> output["generate(ast) or AST"]
    output --> result["Return { code, ast, stats, logs, modified }"]

    Sources: server/transforms/runner.js:19-128
```

### Pipeline Steps

1. **Input Parsing:** Checks `options.inputIsAST`. If false or if input is a string, parses code using `@babel/parser` with `sourceType: 'unambiguous'` and plugins (`jsx`, `typescript`, `decorators-legacy`) [server/transforms/runner.js:20-31]().
2. **Context Initialization:** Instantiates an empty `stats` dictionary, a `logs` array for console capture, and a `modified` boolean flag [server/transforms/runner.js:33-35]().
3. **Sandbox Execution:** Compiles and executes the user's script using JavaScript's built-in `new Function` mechanism with a rich set of injected globals [server/transforms/runner.js:96-109]().
4. **Export Resolution:** If the user script assigns an AST visitor object to `module.exports`, `smartTraverse` is automatically invoked [server/transforms/runner.js:112-116]().
5. **Output Generation:** Serializes the modified AST back into a code string unless `options.returnAST` is enabled [server/transforms/runner.js:121-127]().

Sources: [server/transforms/runner.js:19-128]()

---

## 2. Injected Globals and Sandbox Environment

To allow user transform scripts to inspect and manipulate ASTs safely and conveniently, `runTransform` builds a dynamic execution scope using `new Function`. 

```mermaid
graph TD
    sub:UserScript["User Transform Script"] --> fn["new Function Scope"]
    fn --> ast["ast"]
    fn --> smartTraverse["traverse (smartTraverse)"]
    fn --> types["t / types"]
    fn --> config["config"]
    fn --> stats["stats"]
    fn --> customConsole["console"]
    fn --> wrappers["parser / generate / run"]
    fn --> builtins["Built-ins: JSON, Math, eval, etc."]

    Sources: server/transforms/runner.js:96-109
```

### Injected Parameters and Helpers

| Parameter Name | Code Entity / Role | Description |
| --- | --- | --- |
| `ast` | AST Root Node | The working Abstract Syntax Tree for the target script [server/transforms/runner.js:97](). |
| `traverse` | `smartTraverse` | Custom wrapper around `@babel/traverse` that auto-sets the `modified` flag [server/transforms/runner.js:46-60,97](). |
| `t`, `types` | `@babel/types` | Babel types library for creating and asserting AST nodes [server/transforms/runner.js:9,97](). |
| `config` | User Configuration | Runtime parameters passed into the transform [server/transforms/runner.js:15,97](). |
| `stats` | Statistics Object | Accumulator for transform metrics (e.g., replacement counts) [server/transforms/runner.js:33,97](). |
| `console` | `customConsole` | Intercepts `log`, `warn`, `error`, and `info` calls into the `logs` array [server/transforms/runner.js:38-43,97](). |
| `parser` | `parserWrapper` | Safe sub-parser configured with default plugins [server/transforms/runner.js:69-76,108](). |
| `generate` | `generateWrapper` | Code generator wrapper preserving comments and formatting [server/transforms/runner.js:79-83,108](). |
| `run` | `eval` wrapper | Safely evaluates obfuscated expressions or strings with error capture [server/transforms/runner.js:87-94,108](). |
| Standard JS Objects | `JSON`, `Math`, `String`, `RegExp`, etc. | Standard built-in global objects for data manipulation [server/transforms/runner.js:98-99](). |

Sources: [server/transforms/runner.js:38-109]()

---

## 3. Shared Helpers and AST Management

The module `server/transforms/helpers.js` provides higher-order utility wrappers like `createTransform` and `createASTTransform` to standardize transform definitions across the workbench.

```mermaid
graph TD
    sub:Input["Input String / AST"] --> wrapper["createTransform() / createASTTransform()"]
    wrapper --> parseCode["parseCode()"]
    parseCode --> transformFn["transformFn(ast, config)"]
    transformFn --> formatOutput["formatOutput() / generateCode()"]
    formatOutput --> Result["{ code, stats } or { ast, stats }"]

    Sources: server/transforms/helpers.js:23-92
```

### Key Functions in `helpers.js`

- **`createTransform(meta, transformFn)`:** Wraps a transform function, handling incoming code or AST inputs, executing the underlying logic, and serializing the resulting AST back to code unless `returnAST` is requested [server/transforms/helpers.js:23-65]().
- **`createASTTransform(meta, transformFn)`:** Designed for AST-native passes that do not require re-parsing [server/transforms/helpers.js:71-92]().
- **`parseCode(code)`:** Parses raw source code using standard `PARSE_OPTIONS` (unambiguous sourceType, JSX, TypeScript, legacy decorators) [server/transforms/helpers.js:9-12,95-97]().
- **`generateCode(ast)`:** Generates code from an AST with built-in stack-overflow protection. If deep nesting triggers a stack overflow exception during generation, it retries in compact minified mode before throwing [server/transforms/helpers.js:100-114]().

Sources: [server/transforms/helpers.js:1-158]()

---

## 4. Syntax Validation

Before executing user scripts, `validateTransform` checks the syntax validity of the transform code string [server/transforms/runner.js:133-143]().

```mermaid
graph TD
    sub:Validate["validateTransform(transformCode)"] --> parse["parser.parse(transformCode)"]
    parse -->|Success| valid["Return { valid: true }"]
    parse -->|SyntaxError| invalid["Return { valid: false, error: message }"]

    Sources: server/transforms/runner.js:133-143
```

- **Implementation:** Uses `@babel/parser` with unambiguous source type and standard plugins to parse the user transform code [server/transforms/runner.js:134-142]().
- **Error Handling:** Catches parsing exceptions and formats them into an error object returned to the API layer [server/transforms/runner.js:140-142]().

Sources: [server/transforms/runner.js:133-143]()

---

# Page: Built-in Transforms

# Built-in Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/transforms/builtins/Beautify.js](server/transforms/builtins/Beautify.js)
- [server/transforms/builtins/ConstantFolding.js](server/transforms/builtins/ConstantFolding.js)
- [server/transforms/builtins/DecodeStrings.js](server/transforms/builtins/DecodeStrings.js)
- [server/transforms/builtins/InlineArrayValues.js](server/transforms/builtins/InlineArrayValues.js)
- [server/transforms/builtins/InlineStringArray.js](server/transforms/builtins/InlineStringArray.js)
- [server/transforms/builtins/OpaquePredicateRemoval.js](server/transforms/builtins/OpaquePredicateRemoval.js)
- [server/transforms/builtins/RemoveComments.js](server/transforms/builtins/RemoveComments.js)
- [server/transforms/builtins/RemoveIIFE.js](server/transforms/builtins/RemoveIIFE.js)
- [server/transforms/builtins/RemoveUnusedCode.js](server/transforms/builtins/RemoveUnusedCode.js)
- [server/transforms/builtins/SimplifyLiterals.js](server/transforms/builtins/SimplifyLiterals.js)
- [server/transforms/index.js](server/transforms/index.js)

</details>



## Purpose and Scope

This page provides a technical catalog of the built-in deobfuscation passes included in `jsdeob-workbench`. It details how each built-in transform is loaded, its structural categorization, configuration options, and implementation specifics via Babel AST visitors. All built-in transforms reside under `server/transforms/builtins/` and are automatically scanned and registered by `server/transforms/index.js` [server/transforms/index.js:31-98]().

Sources: `server/transforms/index.js:31-98`

---

## Transform Loading and Registry Architecture

The workbench initializes its built-in transform suite at startup through `loadAllTransforms()` in `server/transforms/index.js` [server/transforms/index.js:91-98](). The module scans the `server/transforms/builtins/` directory, dynamically requires each `.js` file, clears the `require.cache` to support hot-reloading [server/transforms/index.js:61-63](), and maps filenames to camelCase identifiers [server/transforms/index.js:67-73]().

```mermaid
graph TD
    A["loadAllTransforms()"] --> B["loadTransformsFromDir()"]
    B --> C["fs.readdirSync(BUILTINS_DIR)"]
    C --> D["Transform File .js"]
    D --> E["delete require.cache"]
    E --> F["require(filePath)"]
    F --> G["TransformMap ID Mapping"]
    G --> H["filePathMap Record"]

    style A fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for transform initialization.*

Sources: `server/transforms/index.js:31-113`

---

## Catalog of Built-in Passes

Built-in transforms are grouped into four functional categories: **Formatting**, **Simplification**, **Deobfuscation**, and **Cleanup**.

### 1. Formatting Category

#### Beautify (`Beautify.js`)
* **Description**: Parses and regenerates code through Babel's AST for consistent formatting [server/transforms/builtins/Beautify.js:10-16]().
* **Implementation**: The transform itself performs no direct AST mutations; formatting consistency is handled entirely by Babel's code generator during AST-to-code conversion [server/transforms/builtins/Beautify.js:18-30]().

Sources: `server/transforms/builtins/Beautify.js:1-31`

---

### 2. Simplification Category

#### ConstantFolding (`ConstantFolding.js`)
* **Description**: Greedily folds constant expressions using Babel path evaluation (`path.evaluate()`) [server/transforms/builtins/ConstantFolding.js:10-23]().
* **Configuration**: Supports toggling `foldStrings`, `foldMath`, `foldLogical`, `foldComparisons`, `foldArrays`, `foldTemplateLiterals`, along with `maxStringLength`, `maxArrayLength`, and `maxPasses` [server/transforms/builtins/ConstantFolding.js:13-22]().
* **Implementation**: Uses helper functions like `canConvertToNode(value)` and `valueToNode(value)` to safely convert evaluated JavaScript primitives back into valid Babel AST literal nodes [server/transforms/builtins/ConstantFolding.js:122-176]().

#### SimplifyLiterals (`SimplifyLiterals.js`)
* **Description**: Simplifies obfuscated literal idioms such as `!0` to `true`, `!1` to `false`, `void 0` to `undefined`, and normalizes hex numeric literals [server/transforms/builtins/SimplifyLiterals.js:20-32]().
* **Configuration**: `simplifyBooleans`, `simplifyVoid`, `simplifyHex`, `simplifyInfinity`, `simplifyNaN`, `simplifyTypeof`, and `convertToIdentifier` [server/transforms/builtins/SimplifyLiterals.js:24-32]().
* **Implementation**: Traverses `UnaryExpression` nodes to inspect operators and arguments, matching falsy/truthy patterns and replacing them with literal or identifier nodes [server/transforms/builtins/SimplifyLiterals.js:105-178]().

Sources: 
- `server/transforms/builtins/ConstantFolding.js:1-176`
- `server/transforms/builtins/SimplifyLiterals.js:1-178`

---

### 3. Deobfuscation Category

#### DecodeStrings (`DecodeStrings.js`)
* **Description**: Decodes multiple string obfuscation vectors including hex escapes, unicode escapes, base64 data (`atob()`, `Buffer.from`), `String.fromCharCode()`, charAt access, reversed strings, and `split().join()` patterns [server/transforms/builtins/DecodeStrings.js:22-38]().
* **Configuration**: Global `all` toggle alongside individual feature switches (`decodeHex`, `decodeUnicode`, `decodeBase64`, `decodeCharCode`, `decodeCharAt`, `decodeReverse`, `decodeSplit`, `decodeReplace`) and `maxStringLength` [server/transforms/builtins/DecodeStrings.js:27-38]().
* **Implementation**: Inspects raw string extra metadata (`node.extra.raw`) to parse escape sequences and inline decoded plain text [server/transforms/builtins/DecodeStrings.js:139-177]().

#### InlineArrayValues (`InlineArrayValues.js`)
* **Description**: Finds constant arrays and replaces member access expressions (e.g., `arr[0]`) with actual literal values [server/transforms/builtins/InlineArrayValues.js:8-17]().
* **Configuration**: `removeArray`, `maxArraySize`, `onlyStringArrays`, and `inlineObjects` [server/transforms/builtins/InlineArrayValues.js:12-16]().
* **Implementation**: Rebuilds scope bindings via `path.scope.crawl()` [server/transforms/builtins/InlineArrayValues.js:120-124](), tracks references on variable bindings, and verifies that arrays remain unmodified before inlining elements [server/transforms/builtins/InlineArrayValues.js:153-171]().

#### InlineStringArray (`InlineStringArray.js`)
* **Description**: Resolves string array rotation/lookup patterns (commonly seen in commercial obfuscators like `jsfuck` or custom array-shufflers using `_0x...` naming conventions) [server/transforms/builtins/InlineStringArray.js:19-30]().
* **Configuration**: `removeArray`, `minArraySize`, `maxArraySize`, and `onlyObfuscatedNames` [server/transforms/builtins/InlineStringArray.js:24-28]().
* **Implementation**: Scans for array declarations matching literal patterns, evaluates index expressions (including binary expressions and hex literals), and replaces member references [server/transforms/builtins/InlineStringArray.js:84-154]().

#### OpaquePredicateRemoval (`OpaquePredicateRemoval.js`)
* **Description**: Evaluates conditional statements, ternary expressions, and logical operators to remove dead branches where conditions evaluate unconditionally to true or false [server/transforms/builtins/OpaquePredicateRemoval.js:7-18]().
* **Configuration**: `removeDeadElse`, `removeDeadIf`, `foldTernary`, `foldLogical`, and `unwrapBlocks` [server/transforms/builtins/OpaquePredicateRemoval.js:12-17]().
* **Implementation**: Invokes `test.evaluate()` on `IfStatement` paths [server/transforms/builtins/OpaquePredicateRemoval.js:128-135](); when confident, it unwraps or removes consequent/alternate blocks based on constant evaluation results [server/transforms/builtins/OpaquePredicateRemoval.js:137-178]().

#### RemoveIIFE (`RemoveIIFE.js`)
* **Description**: Unwraps Immediately Invoked Function Expressions (IIFEs) matching configurable safety criteria [server/transforms/builtins/RemoveIIFE.js:6-18]().
* **Configuration**: `removeNoArgs`, `removeWithArgs`, `preserveThis`, `preserveArguments`, `preserveReturn`, and `unwrapSingleStatement` [server/transforms/builtins/RemoveIIFE.js:11-17]().
* **Implementation**: Inspects function bodies for `this` expressions (`usesThis`), `arguments` usage (`usesArguments`), return value usage (`returnValueUsed`), and return values (`hasReturnValue`) to ensure safety prior to unwrap [server/transforms/builtins/RemoveIIFE.js:87-166]().

Sources:
- `server/transforms/builtins/DecodeStrings.js:1-177`
- `server/transforms/builtins/InlineArrayValues.js:1-171`
- `server/transforms/builtins/InlineStringArray.js:1-179`
- `server/transforms/builtins/OpaquePredicateRemoval.js:1-178`
- `server/transforms/builtins/RemoveIIFE.js:1-166`

---

### 4. Cleanup Category

#### RemoveComments (`RemoveComments.js`)
* **Description**: Strips single-line (`//`) and block (`/* */`) comments from AST nodes [server/transforms/builtins/RemoveComments.js:5-15]().
* **Configuration**: `removeLineComments`, `removeBlockComments`, `preserveJSDoc`, and `preservePatterns` [server/transforms/builtins/RemoveComments.js:10-14]().
* **Implementation**: Traverses all nodes, inspecting `leadingComments`, `trailingComments`, and `innerComments` arrays through `filterComments()` [server/transforms/builtins/RemoveComments.js:65-106]().

#### RemoveUnusedCode (`RemoveUnusedCode.js`)
* **Description**: Removes unused variables, function declarations, class declarations, and imports with zero references [server/transforms/builtins/RemoveUnusedCode.js:7-22]().
* **Configuration**: `removeVariables`, `removeFunctions`, `removeClasses`, `removeParams`, `removeImports`, `preservePatterns`, `preserveExports`, `maxPasses`, and `removeSideEffectFree` [server/transforms/builtins/RemoveUnusedCode.js:12-21]().
* **Implementation**: Leverages Babel scope binding analysis to check reference counts and evaluates initializers for side effects (`hasSideEffects`) before removal [server/transforms/builtins/RemoveUnusedCode.js:122-167]().

Sources:
- `server/transforms/builtins/RemoveComments.js:1-128`
- `server/transforms/builtins/RemoveUnusedCode.js:1-167`

---

## Transform Execution Flow

```mermaid
graph TD
    A["Client/API Request"] --> B["runTransform Pipeline"]
    B --> C["loadAllTransforms()"]
    C --> D["Selected Built-in Transform Fn"]
    D --> E["Babel traverse(ast, visitors)"]
    E --> F["AST Mutation & Stats Accumulation"]
    F --> G["Return { stats }"]

    style A fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Diagram 2: Execution pipeline mapping transformation execution requests to AST visitor modifications.*

Sources: `server/transforms/index.js:91-105`

---

# Page: Extending the Workbench

# Extending the Workbench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/utilities/bracket-to-dot-notation.js](plugins/utilities/bracket-to-dot-notation.js)

</details>



## Purpose and Scope

The purpose of this section is to provide a high-level overview of how developers and reverse engineers can extend `jsdeob-workbench` with custom deobfuscation logic. The workbench supports writing custom scripts on the fly, organizing them into reusable plugins stored in category subdirectories, and configuring them dynamically via recipe cards. 

This is a PARENT page. Detailed technical specifications, code implementation examples, and build configurations are delegated to the following child pages:
- **Writing Plugins** ([Writing Plugins](#4.1)) — Covers the `plugins/<category>/Name.js` convention, Babel visitor patterns, the `bracket-to-dot-notation.js` worked example, and dynamic loading/reloading mechanisms.
- **Config Parameters and Recipe Cards** ([Config Parameters and Recipe Cards](#4.2)) — Details the `CONFIG PARAMETERS` comment format, parsing logic into UI inputs, and how default values and configuration objects flow into running transforms.
- **Build and Packaging** ([Build and Packaging](#4.3)) — Explains the esbuild babel bundle entry points, `pkg` targets and assets, distribution layout, and known stack-size execution limitations.

Sources: [README.md:1-201]()

---

## Overview of Extension Mechanisms

The workbench treats custom transforms as modular Babel AST visitor scripts. Scripts have direct access to a sandbox of global utilities—including `ast`, `traverse`, `t` (Babel types), `config`, `stats`, `parser`, `generate`, and `run` [README.md:58-68](). 

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Custom Transform"] --> B["Plugin File Structure"]
        B --> C["Recipe Card Configuration"]
        C --> D["Standalone Executable Build"]
    end

    subgraph "Code Entity Space"
        A --> E["plugins/utilities/bracket-to-dot-notation.js"]
        B --> F["plugins/<category>/Name.js"]
        C --> G["config object & stats"]
        D --> H["esbuild and pkg targets"]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Diagram 1: Bridging natural language extension concepts to underlying code entities.*

Sources: [README.md:58-68](), [README.md:120-137](), [plugins/utilities/bracket-to-dot-notation.js:1-32]()

---

## 4.1 Writing Plugins

Custom scripts can be tested interactively in the client script editor using `Ctrl+E` and `Ctrl+Enter`, then saved permanently as plugins [README.md:56-92](). Files placed inside category subdirectories automatically populate the sidebar grouped by category [README.md:120-123](). Filenames determine the plugin display name, while folder names define the category namespace [README.md:126-129]().

For detailed instructions on visitor patterns, loading workflows, and the `bracket-to-dot-notation.js` worked example, see [Writing Plugins](#4.1).

Sources: [README.md:56-129](), [plugins/utilities/bracket-to-dot-notation.js:1-32]()

---

## 4.2 Config Parameters and Recipe Cards

Transforms can expose tunable parameters by referencing properties on the global `config` object (e.g., `config.targetValue`) [README.md:73-76](). The workbench inspects or infers these variables to dynamically generate UI inputs on the recipe card, allowing users to tweak transformation behavior without editing source code [README.md:95-99]().

For detailed documentation on parameter comment formats, parsing rules, and state flow, see [Config Parameters and Recipe Cards](#4.2).

Sources: [README.md:73-76](), [README.md:95-99](), [README.md:167-178]()

---

## 4.3 Build and Packaging

The workbench supports packaging the Node.js backend and client assets into a single standalone binary using `pkg` alongside `esbuild` for bundling the Babel runtime [README.md:196-201](). Developers should note potential stack-size limitations when processing heavily nested obfuscated AST structures in standalone binaries [README.md:196-198]().

For complete build scripts, asset configuration mappings, and stack-size workarounds, see [Build and Packaging](#4.3).

Sources: [README.md:196-201]()

---

# Page: Writing Plugins

# Writing Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [img/plugin_filestructure.png](img/plugin_filestructure.png)
- [plugins/utilities/bracket-to-dot-notation.js](plugins/utilities/bracket-to-dot-notation.js)
- [server/routes/plugins.js](server/routes/plugins.js)

</details>



## Purpose and Scope

This page documents the plugin architecture and authoring model in `jsdeob-workbench`. It covers the filesystem convention (`plugins/<category>/Name.js`), AST visitor patterns using Babel, a detailed walkthrough of the `bracket-to-dot-notation.js` worked example, and how the server dynamically scans, parses configuration hints, and loads plugins into the workbench interface.

Sources: [server/routes/plugins.js:1-429](), [plugins/utilities/bracket-to-dot-notation.js:1-32]()

---

## Plugin Directory Convention (`plugins/<category>/Name.js`)

The workbench uses a structured directory convention to organize and discover transformation plugins. The root `plugins/` directory contains subfolders where each directory name represents a distinct plugin category (e.g., `utilities`, `deobfuscation`, `simplify`) [server/routes/plugins.js:11-12](). 

Inside each category folder, individual plugin scripts are saved as JavaScript files using dash-cased naming conventions (e.g., `bracket-to-dot-notation.js`). The server-side route handler scans these directories, ignores demo files, reads the file contents, extracts configuration parameter hints from comments, and transforms filenames into human-readable titles [server/routes/plugins.js:68-107]().

```mermaid
graph TD
    A["PluginRootDirectory"] --> B["CategoryFolder"]
    B --> C["PluginFileJS"]
    C --> D["scanPluginFolder"]
    D --> E["fileNameToReadable"]
    D --> F["extractConfigHints"]
    E --> G["PluginMetadata"]
    F --> G

    subgraph "Filesystem"
        A
        B
        C
    end

    subgraph "server/routes/plugins.js"
        D
        E
        F
        G
    end
```
*Figure 1: Plugin filesystem scanning architecture and metadata extraction.*

Sources: [server/routes/plugins.js:11-107]()

---

## Visitor Patterns and AST Manipulation

Transforms in `jsdeob-workbench` are written as Babel AST visitor scripts. The execution environment provides global helpers such as `traverse`, `t` (Babel types), `config`, and others injected by the transform runner [3.2.1]().

When authoring a plugin, developers typically export or directly invoke a visitor pattern via `traverse(visitor)` [plugins/utilities/bracket-to-dot-notation.js:12](). The visitor object defines methods corresponding to Babel AST node types (e.g., `MemberExpression`, `Identifier`, `Literal`). Each visitor function receives a `path` object representing the traversal path, enabling structural inspection, node mutation, replacement, or deletion.

```mermaid
graph TD
    A["TransformExecutionRunner"] --> B["traverseVisitor"]
    B --> C["MemberExpressionPath"]
    C --> D["CheckComputedProperty"]
    D --> E["MutateASTNode"]

    subgraph "plugins/utilities/bracket-to-dot-notation.js"
        B
        C
        D
        E
    end
    
    subgraph "server/transforms/runner.js"
        A
    end
```
*Figure 2: AST traversal visitor execution flow mapping to code entities.*

Sources: [plugins/utilities/bracket-to-dot-notation.js:12-32](), [server/routes/plugins.js:6-6]()

---

## Worked Example: `bracket-to-dot-notation.js`

The built-in plugin `bracket-to-dot-notation.js` demonstrates a concrete AST transformation pass. Its purpose is to convert computed property access using string literals (e.g., `console["log"]`) into standard dot notation (`console.log`) [plugins/utilities/bracket-to-dot-notation.js:1-6].

### Implementation Breakdown

1. **Targeting Member Expressions**: The visitor targets `MemberExpression` nodes [plugins/utilities/bracket-to-dot-notation.js:13]().
2. **Checking Computed State**: It checks whether `path.node.computed === true`, which identifies bracket notation syntax [plugins/utilities/bracket-to-dot-notation.js:14]().
3. **Validating Property Literal**: It verifies that the property is a string literal (`t.isStringLiteral(prop)`) and that its string value matches a valid JavaScript identifier using the regular expression `/^[a-zA-Z_][a-zA-Z_0-9]*$/` [plugins/utilities/bracket-to-dot-notation.js:18-20]().
4. **Mutating the AST**: 
   - Sets `path.node.computed = false` to switch from bracket to dot notation [plugins/utilities/bracket-to-dot-notation.js:22]().
   - Replaces the property node with a Babel identifier using `t.identifier(prop.value)` [plugins/utilities/bracket-to-dot-notation.js:25]().

```javascript
traverse({
  MemberExpression(path) {
    if(path.node.computed === true){
      prop = path.node.property
      if(t.isStringLiteral(prop) && /^[a-zA-Z_][a-zA-Z_0-9]*$/.test(prop.value)){
        path.node.computed = false;
        path.node.property = t.identifier(prop.value)
      }
    }
  }
});
```

Sources: [plugins/utilities/bracket-to-dot-notation.js:1-32]()

---

## Loading, Scanning, and Reloading

Plugins are loaded dynamically by the Express backend and made accessible to the client frontend via REST endpoints [3.1.2]().

### Scanning and Discovery
The `GET /api/plugins` endpoint scans the `plugins/` directory and any subdirectories on every request or initialization phase [server/routes/plugins.js:110-134](). It also reads user-saved plugins stored as JSON files under `data/plugins/` [server/routes/plugins.js:136-158]().

### Configuration Parameter Extraction
The `extractConfigHints(code)` function scans plugin source code for comment blocks matching the `// CONFIG PARAMETERS:` pattern [server/routes/plugins.js:22-62](). It parses parameter descriptions, infers types (`string`, `array`, `number`, `boolean`, `object`), and establishes default values which the UI renders as configuration input fields [4.2]().

### Hot-Reloading Behavior
Because folder-based plugins are read directly from disk (`fs.readFile`) on API requests, modifying or adding `.js` files in `plugins/<category>/` does not require restarting the workbench server [server/routes/plugins.js:83-85](). Refreshing the client plugin list or re-running a recipe chain fetches the updated script content instantly.

Sources: [server/routes/plugins.js:22-168]()

---

# Page: Config Parameters and Recipe Cards

# Config Parameters and Recipe Cards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/js/recipeManager.js](client/js/recipeManager.js)
- [img/plugin_parameters.png](img/plugin_parameters.png)

</details>



## Purpose and Scope

This page details the configuration parameters framework within the `jsdeob-workbench` application. It covers the `// CONFIG PARAMETERS:` comment format used in transformer scripts and plugins, the parsing engine implemented in `RecipeManager` (`client/js/recipeManager.js`), how parameter hints dynamically generate UI form inputs on recipe cards, and how configuration states flow from the UI chain representation down into the sandboxed transform execution context.

Sources: `client/js/recipeManager.js`

---

## 1. CONFIG PARAMETERS Comment Format

To make transforms configurable without requiring modifications to their underlying source code, the workbench parses standardized comment blocks embedded at the top of plugin or script files. 

The expected format uses a `// CONFIG PARAMETERS:` header followed by bulleted parameter descriptions:

```javascript
// CONFIG PARAMETERS:
// - paramName: Description of the parameter - Type (default: value)
// - maxPasses: Maximum number of AST iteration loops - Number (default: 5)
// - aggressive: Enable aggressive renaming and unwrapping - Boolean (default: true)
// - targetNames: List of identifiers to filter - Array (default: ["a", "b"])
```

### Supported Types and Coercion

The parser normalizes user-defined type aliases into standard JavaScript types and coerces the default string values accordingly:

| Type Aliases in Comment | Mapped Internal Type | Default Coercion Logic |
| :--- | :--- | :--- |
| `string`, `str` | `string` | Strips surrounding single or double quotes |
| `number`, `num`, `int`, `integer`, `float` | `number` | Parsed via `parseFloat()`, defaults to `0` if `NaN` |
| `boolean`, `bool` | `boolean` | Evaluates case-insensitive match against `'true'` |
| `array`, `list` | `array` | Parsed via `JSON.parse()`, falls back to `[]` |
| `object`, `obj` | `object` | Parsed via `JSON.parse()`, falls back to `{}` |

Sources: `client/js/recipeManager.js:44-121`

---

## 2. Parsing Engine Implementation

The parsing logic is entirely contained within `RecipeManager.parseConfigComments(code)` located in `client/js/recipeManager.js`. 

```mermaid
title "Comment Parsing Flow from Source Code to Hints Object"

graph TD
    A["PluginSourceCode"] --> B["RecipeManager.parseConfigComments(code)"]
    B --> C{Regex Match Config Block}
    C -->|Found| D["Extract configBlock string"]
    C -->|Not Found| E["Return Empty Hints Object"]
    D --> F["Iterate paramRegex Matches"]
    F --> G["Extract paramName, description, typeStr, defaultStr"]
    G --> H["Map typeStr via typeMap"]
    H --> I["Coerce defaultStr based on Mapped Type"]
    I --> J["Populate hints[paramName]"]
    J --> K["Return hints Object"]

    classDef default stroke:#000,fill:#fff;
```

Sources: `client/js/recipeManager.js:44-121`

### Key Function Implementation Details

The parsing routine uses a block matcher to isolate the configuration documentation and a line-by-line regular expression to capture individual parameter specifications:

```javascript
// client/js/recipeManager.js snippet for reference
const configMatch = code.match(/\/\/\s*CONFIG\s*PARAMETERS\s*:?\s*([\s\S]*?)(?=\n\s*\n|\nconst|\nlet|\nvar|\nfunction|\n\/\/[^-]|$)/i);
const paramRegex = /\/\/\s*-\s*(\w+)\s*:\s*([^-\n]+?)(?:\s*-\s*(\w+))?(?:\s*\(default:\s*([^)]+)\))?\s*$/gm;
```

If a parameter definition lacks an explicit type or default value, sensible defaults are assigned (`string` type with undefined or empty value).

Sources: `client/js/recipeManager.js:48-118`

---

## 3. Recipe Cards and Configuration State Flow

When a transform or script is added to the active recipe chain (`RecipeManager.chain`), a recipe card is rendered in the UI. Each card displays interactive input fields corresponding to the parsed configuration hints.

```mermaid
title "Natural Language Space to Code Entity Space: Parameter Configuration Lifecycle"

subgraph "Natural Language Space"
    NL1["User writes documentation comments: // - threshold: String length limit - Number (default: 10)"]
end

subgraph "Code Entity Space"
    CE1["RecipeManager.parseConfigComments(code)"]
    CE2["RecipeManager.renderChain()"]
    CE3["RecipeCard DOM Inputs"]
    CE4["API.runTransform(code, chainItem.config)"]
    CE5["runTransform Sandbox Context (config.threshold)"]
end

NL1 --> CE1
CE1 --> CE2
CE2 --> CE3
CE3 --> CE4
CE4 --> CE5

    classDef default stroke:#000,fill:#fff;
```

Sources: `client/js/recipeManager.js:44-121`, `client/js/recipeManager.js:131-132`

### Configuration Flow into Transforms

When the user executes a recipe chain or a single step, the configuration values stored inside the recipe card state are serialized and transmitted to the server backend. 

```mermaid
title "Data Flow of Configuration Objects from UI to Transform Runtime"

graph TD
    UI["Recipe Card UI Inputs"] -->|User Modification| RM["RecipeManager.chain"]
    RM -->|Payload Serialization| API["API.runChain / API.runTransform"]
    API -->|HTTP POST Request| SRV["Express Server Route (/api/transform/run)"]
    SRV -->|Passes config object| RT["Transform Runner (runTransform)"]
    RT -->|Injected Globals| SB["New Function Sandbox (ast, traverse, t, config, stats)"]

    classDef default stroke:#000,fill:#fff;
```

Sources: `client/js/recipeManager.js:10-14`, `client/js/recipeManager.js:189`

Inside the sandboxed transform execution environment, the `config` object is made directly available to the transform script author, allowing transforms to dynamically adapt their AST traversal behavior based on UI-configured parameters.

Sources: `client/js/recipeManager.js:44-121`

---

# Page: Build and Packaging

# Build and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [scripts/babel-bundle-entry.js](scripts/babel-bundle-entry.js)
- [server/index.js](server/index.js)

</details>



## Purpose and Scope

This page details the build, bundling, and packaging infrastructure of `jsdeob-workbench`. It covers the esbuild compilation pipeline for the Web Worker Babel runtime, the `pkg` packaging configuration for generating standalone executables across multiple operating system targets, runtime filesystem layout resolution for packaged binaries (`isPkg`), writable data directory initialization, and V8 stack-size constraints required for deep AST traversals.

Sources: `package.json:1-36`, `scripts/babel-bundle-entry.js:1-31`, `server/index.js:1-83`

---

## Babel Bundle Compilation with `esbuild`

The workbench bundles the core Babel packages (`@babel/parser`, `@babel/traverse`, `@babel/generator`, and `@babel/types`) into a single standalone IIFE script using `esbuild`. This bundle is loaded by the client-side Web Worker to perform AST parsing, traversal, and code generation locally in the browser environment without requiring external network CDNs.

The build script is defined in `package.json` [package.json:10]() and references the entry point file `scripts/babel-bundle-entry.js` [scripts/babel-bundle-entry.js:1-4](). 

```mermaid
graph TD
      A["scripts/babel-bundle-entry.js"] -->| "npm run build:babel" | B["esbuild"]
      B -->| "--bundle --format=iife" | C["client/js/babel-bundle.js"]
      C -->| "Exposes Globals" | D["self.BabelModules"]
```
*Figure 1: Babel bundle compilation flow from entry script to output file using esbuild.*

Sources: `package.json:10`, `scripts/babel-bundle-entry.js:1-31`

---

## Standalone Packaging with `pkg`

To distribute the workbench as a self-contained executable for Windows, Linux, and macOS, the project utilizes Vercel's `pkg` utility. The packaging behavior, target selection, and static asset inclusion rules are configured inside the `pkg` block of `package.json` [package.json:14-22]().

### Configuration and Assets

The `pkg` configuration explicitly embeds essential runtime assets into the binary snapshot filesystem:
* Client application files (`client/**/*`) [package.json:16]()
* Built-in and user-extensible plugins (`plugins/**/*`) [package.json:17]()
* Server-side transforms (`server/transforms/**/*`) [package.json:18]()
* Monaco Editor production scripts (`node_modules/monaco-editor/min/**/*`) [package.json:19]()

### Build Targets

The `package.json` scripts define three packaging profiles:
* `build:babel`: Compiles the Babel worker bundle [package.json:10]().
* `build`: Compiles the Babel bundle and packages a single Windows x64 executable to `dist/jsdeob-workbench.exe` [package.json:11]().
* `build:all`: Compiles the Babel bundle and packages executables for Windows, Linux, and macOS targets simultaneously [package.json:12]().

```mermaid
graph TD
      A["package.json"] -->| "pkg ." | B["pkg"]
      B -->| "targets node18-win-x64, linux, macos" | C["dist/jsdeob-workbench"]
      B -->| "embeds assets" | D["client, plugins, server/transforms, monaco-editor"]
```
*Figure 2: Standalone binary generation and asset snapshot embedding via pkg.*

Sources: `package.json:1-36`

---

## Filesystem Layout and Runtime Path Resolution

When running inside a packaged binary (`pkg`), code and static assets reside within a read-only virtual snapshot filesystem (`/snapshot/jsdeob-workbench`). However, user projects, scripts, and plugins must remain persistently writable on the host machine's physical disk.

The backend server resolves paths dynamically depending on the execution context (`isPkg`) [server/index.js:14-20]().

| Path Helper | Development Mode | Packaged Mode (`pkg`) |
| :--- | :--- | :--- |
| `getBasePath()` | Project root directory (`path.join(__dirname, '..')`) [server/index.js:18]() | Directory containing the executable (`path.dirname(process.execPath)`) [server/index.js:18]() |
| `getSnapshotPath()` | Project root directory [server/index.js:20]() | Virtual snapshot path (`path.dirname(process.execPath)/snapshot/jsdeob-workbench`) [server/index.js:20]() |

### Data Directory Initialization

Upon server startup, `ensureDataDirs()` checks and provisions necessary writable directories relative to `getBasePath()` [server/index.js:40-57](). This guarantees that SQLite databases, saved projects, scripts, and custom plugins can be persisted outside the read-only snapshot.

```mermaid
graph TD
      S["server/index.js"] -->| "Start Server" | T["ensureDataDirs()"]
      T -->| "Check process.pkg" | U["getBasePath()"]
      U -->| "Create if missing" | V["data/projects, data/plugins, data/scripts, plugins/examples"]
      V -->| "Export Global" | W["global.DATA_BASE_PATH"]
```
*Figure 3: Runtime environment detection and writable data directory provisioning.*

Sources: `server/index.js:1-83`

---

## V8 Stack-Size Limitations and Execution Flags

Deobfuscating heavily nested JavaScript ASTs (such as heavily obfuscated control-flow flattening constructs or deeply nested binary expressions) frequently causes V8 call stack exhaustion errors (`Maximum call stack size exceeded`) during traversal and recursive code generation.

To mitigate this, the workbench execution scripts explicitly override the default V8 maximum stack size by passing the `--stack-size=65536` flag to Node.js [package.json:8-9]().

```json
{
  "scripts": {
    "start": "node --stack-size=65536 server/index.js",
    "dev": "node --stack-size=65536 --watch server/index.js"
  }
}
```

This configuration ensures that recursive visitor methods executed by `@babel/traverse` [package.json:27]() or the `runTransform` sandbox environment can process deep AST structures without crashing the backend process.

Sources: `package.json:7-13`, `server/index.js:1-83`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client/js/astViewer.js](client/js/astViewer.js)
- [client/js/recipeManager.js](client/js/recipeManager.js)
- [server/transforms/runner.js](server/transforms/runner.js)

</details>



## Purpose and Scope

This section defines key domain terms, architectural concepts, UI modes, and engine features used throughout the `jsdeob-workbench` codebase. Each entry details its role, implementation, and code pointers to help developers navigate the client, server, and transform runner architectures.

---

## Core Concepts & AST Terminology

### Abstract Syntax Tree (AST)
* **Definition**: A hierarchical tree representation of the syntactic structure of JavaScript source code. In `jsdeob-workbench`, code is parsed using `@babel/parser` [server/transforms/runner.js:6-31]() into a tree of nodes (e.g., `StringLiteral`, `Identifier`, `CallExpression`) which can then be manipulated, traversed, and regenerated via `@babel/generator` [server/transforms/runner.js:8-122]().
* **Code Pointers**: `server/transforms/runner.js:27-31` [server/transforms/runner.js:27-31](), `client/js/astViewer.js:5-15` [client/js/astViewer.js:5-15]().

### Visitor
* **Definition**: An object pattern used by Babel's traversal mechanism (`@babel/traverse`) where methods corresponding to AST node types (e.g., `Identifier(path)`, `MemberExpression(path)`) are invoked automatically as the traversal walks the tree depth-first.
* **Implementation**: User scripts define visitors directly or via exported modules which are executed by the runner's `smartTraverse` wrapper [server/transforms/runner.js:46-60]().
* **Code Pointers**: `server/transforms/runner.js:46-60` [server/transforms/runner.js:46-60](), `README.md:143-163` [README.md:143-163]().

### Built-in Transform
* **Definition**: A pre-packaged, standard deobfuscation pass provided out-of-the-box by the workbench (e.g., *Constant Folding*, *Decode Strings*, *Opaque Predicate Removal*). These are loaded via the server API and displayed in the transformation library.
* **Code Pointers**: `README.md:107-119` [README.md:107-119](), `client/js/recipeManager.js:140-148` [client/js/recipeManager.js:140-148]().

### Plugin Category
* **Definition**: A logical grouping mechanism for custom plugins based on their physical folder structure under the `plugins/` directory (e.g., `plugins/Utilities/`). The folder name dictates the category assigned to the plugin in the client UI sidebar.
* **Code Pointers**: `README.md:120-130` [README.md:120-130](), `client/js/recipeManager.js:153-162` [client/js/recipeManager.js:153-162]().

```mermaid
graph TD
    A["User Plugin File"] --> B["plugins/Utilities/Bracket-to-dot.js"]
    B --> C["API.getPlugins()"]
    C --> D["RecipeManager.userPlugins"]
    D --> E["UI Sidebar Grouping"]

    subgraph "Code Entity Space"
      B
      C
      D
    end
```

Sources: `server/transforms/runner.js:6-60`, `client/js/astViewer.js:5-15`, `client/js/recipeManager.js:140-162`, `README.md:107-163`

---

## Recipe Execution & Workflow

### Recipe Chain
* **Definition**: An ordered sequence of transform steps (built-in transforms, user plugins, or quick scripts) executed sequentially against an input script. The output of one step becomes the input of the next.
* **Code Pointers**: `client/js/recipeManager.js:5-19` [client/js/recipeManager.js:5-19]().

### Quick Script
* **Definition**: An ad-hoc, inline transformation script written directly in the client script editor (`Ctrl+E`) and tested instantly (`Ctrl+Enter`) or appended to the recipe chain without requiring a permanent file save.
* **Code Pointers**: `README.md:56-93` [README.md:56-93](), `client/js/recipeManager.js:9-10` [client/js/recipeManager.js:9-10]().

### Loop Card
* **Definition**: A specialized control-flow recipe item that repeats a designated sub-chain of transforms multiple times (useful for iterative deobfuscation passes where resolving one layer exposes another).
* **Code Pointers**: `client/js/recipeManager.js:20-24` [client/js/recipeManager.js:20-24]().

### Config Parameters
* **Definition**: Dynamic parameters parsed from special comment blocks (`// CONFIG PARAMETERS:`) in plugin code. The workbench parses these comments to automatically generate UI input controls on recipe cards.
* **Implementation**: Scanned using regex extraction in `RecipeManager.parseConfigComments(code)` to configure default values, types (string, number, boolean, array, object), and descriptions.
* **Code Pointers**: `client/js/recipeManager.js:34-121` [client/js/recipeManager.js:34-121](), `README.md:167-175` [README.md:167-175]().

Sources: `client/js/recipeManager.js:5-121`, `README.md:56-175`

---

## UI, Modes & Analysis Tools

### Simple / Large-File Mode
* **Definition**: Editor performance modes managed by `EditorManager` to handle large obfuscated bundles or massive AST outputs without locking the browser UI, adjusting Monaco editor features and syntax highlighting thresholds.

### Diff Mode
* **Definition**: A visual inspection mode in the editor and AST viewer that highlights differences between input and output source code or between intermediate transformation steps (`intermediateSteps`).
* **Code Pointers**: `client/js/astViewer.js:10` [client/js/astViewer.js:10](), `client/js/recipeManager.js:16-19` [client/js/recipeManager.js:16-19]().

### Eval Panel
* **Definition**: A raw JavaScript evaluation pane toggled via `Ctrl+Shift+E` allowing manual execution of expressions against the current context (marked as dangerous / intended for sandboxed local analysis).
* **Code Pointers**: `README.md:188-195` [README.md:188-195]().

### Spatial Index
* **Definition**: An internal coordinate map (`_lineIndex`, `_nodesByLine`) maintained by `ASTViewer` to provide $O(1)$ fast lookups of AST nodes corresponding to specific line and column numbers in the source editor during cursor synchronization.
* **Code Pointers**: `client/js/astViewer.js:33-38` [client/js/astViewer.js:33-38]().

### Lazy Loading
* **Definition**: A performance optimization in `ASTViewer` that prevents DOM bloat by only rendering visible AST nodes up to a pre-configured depth (`lazyLoadDepth: 3`) and rendering deeper nodes on-demand when expanded.
* **Code Pointers**: `client/js/astViewer.js:26-32` [client/js/astViewer.js:26-32]().

```mermaid
graph TD
    A["Editor Cursor Move"] --> B["ASTViewer._lineIndex Lookup"]
    B --> C["Spatial Index match"]
    C --> D["Highlight AST Node Tree"]
    
    subgraph "ASTViewer Code Space"
      A
      B
      C
      D
    end
```

Sources: `client/js/astViewer.js:10-38`, `client/js/recipeManager.js:16-19`, `README.md:188-195`

---

## Engine, Safeguards & Packaging

### Nesting Depth Guard / Stack-Overflow Guard
* **Definition**: Preflight safety checks implemented on both client and server to prevent infinite recursion or excessive AST nesting depth from crashing the Node.js process or browser thread.
* **Code Pointers**: `README.md:196-199` [README.md:196-199](), `server/transforms/runner.js:21-31` [server/transforms/runner.js:21-31]().

### Pkg Snapshot
* **Definition**: The standalone executable distribution artifact created via `pkg`, bundling the Node.js runtime, Express backend, static assets, and plugin directories into a single binary.
* **Code Pointers**: `README.md:196-201` [README.md:196-201]().

### Sandbox Globals (`runTransform`)
* **Definition**: The set of runtime objects injected into user-provided scripts via `new Function(...)` inside `runTransform`. Includes `ast`, `traverse` (wrapped as `smartTraverse`), `t`, `config`, `stats`, `parser`, `generate`, and `run`.
* **Implementation**:
```javascript
const fn = new Function(
  'ast', 'traverse', 't', 'types', 'config', 'stats', 'console',
  ...
  transformCode
);
```
* **Code Pointers**: `server/transforms/runner.js:96-110` [server/transforms/runner.js:96-110](), `README.md:59-68` [README.md:59-68]().

```mermaid
graph TD
    A["runTransform()"] --> B["new Function() Sandbox"]
    B --> C["Injected Globals: ast, traverse, t, config, stats, parser, generate, run"]
    C --> D["User Transform Execution"]
    D --> E["Return { code, ast, stats, logs, modified }"]

    subgraph "server/transforms/runner.js"
      A
      B
      C
      E
    end
```

Sources: `server/transforms/runner.js:19-128`, `README.md:56-68, 196-201`