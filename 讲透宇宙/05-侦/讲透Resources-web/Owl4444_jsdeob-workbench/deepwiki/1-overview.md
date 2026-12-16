<!-- source: DeepWiki mcp.deepwiki.com · repo Owl4444/jsdeob-workbench · page 1 Overview · fetched 2026-11-16 -->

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

