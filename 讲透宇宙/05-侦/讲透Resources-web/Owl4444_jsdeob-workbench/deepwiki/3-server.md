<!-- source: DeepWiki mcp.deepwiki.com · repo Owl4444/jsdeob-workbench · page 3 Server · fetched 2026-11-16 -->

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

