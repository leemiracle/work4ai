<!-- source: DeepWiki mcp.deepwiki.com · repo marimo-team/marimo · page 6 Specialized Features · fetched 2026-11-19 -->

# Specialized Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/exporting/webassembly_html.md](docs/guides/exporting/webassembly_html.md)
- [docs/guides/island_example.md](docs/guides/island_example.md)
- [frontend/islands/__demo__/index.html](frontend/islands/__demo__/index.html)
- [frontend/islands/__demo__/output.html](frontend/islands/__demo__/output.html)
- [frontend/islands/generate.py](frontend/islands/generate.py)
- [frontend/src/core/islands/__tests__/parse.test.ts](frontend/src/core/islands/__tests__/parse.test.ts)
- [frontend/src/core/islands/components/output-wrapper.tsx](frontend/src/core/islands/components/output-wrapper.tsx)
- [frontend/src/core/islands/components/web-components.tsx](frontend/src/core/islands/components/web-components.tsx)
- [frontend/src/core/islands/parse.ts](frontend/src/core/islands/parse.ts)
- [frontend/src/css/katex.min.css](frontend/src/css/katex.min.css)
- [marimo/_internal/templates.py](marimo/_internal/templates.py)
- [marimo/_islands/_island_generator.py](marimo/_islands/_island_generator.py)
- [marimo/_schemas/islands.py](marimo/_schemas/islands.py)
- [tests/_islands/snapshots/body-dependencies.txt](tests/_islands/snapshots/body-dependencies.txt)
- [tests/_islands/snapshots/header.txt](tests/_islands/snapshots/header.txt)
- [tests/_islands/snapshots/html-payload.txt](tests/_islands/snapshots/html-payload.txt)
- [tests/_islands/snapshots/html.txt](tests/_islands/snapshots/html.txt)
- [tests/_islands/snapshots/notebook-dependencies.txt](tests/_islands/snapshots/notebook-dependencies.txt)
- [tests/_islands/test_island_generator.py](tests/_islands/test_island_generator.py)
- [tests/test_api.py](tests/test_api.py)
- [tests/utils.py](tests/utils.py)

</details>



This document provides a high-level overview of marimo's advanced capabilities that go beyond its core reactive Python notebook execution. These specialized features empower users to run notebooks interactively in browsers, collaborate in real-time, export static formats, embed notebooks into other web apps, and automatically reload code modules on external changes.

For foundational architecture and execution, see [Reactive Execution Model](#1.2) and [Server and Session Management](#2.4).

---

## Overview of Specialized Capabilities

marimo extends its reactive notebook system with six key specialized features:

| Feature                          | Purpose                                   | Key Components                                                                                       |
|---------------------------------|-------------------------------------------|----------------------------------------------------------------------------------------------------|
| **Real-Time Collaboration**      | Multi-user concurrent editing              | RTC extension for CodeMirror, Loro-based shared state, backend WebSocket sync and conflict handlers |
| **Browser-based WASM Execution** | Run notebooks entirely in the browser      | `PyodideSession`, `PyodideBridge`, Pyodide kernel, async queues, micropip package management        |
| **Static HTML Export**            | Generate standalone interactive exports   | `Exporter` class for HTML/IPYNB/PDF/WASM, virtual file inlining, run-then-export flow               |
| **Embedding Islands Runtime**    | Embed interactive notebook cells          | Marimo islands web components, hydration with Pyodide WASM sessions, bridge communication           |
| **Module Auto-Reloading**        | Detect external file changes and reload   | `ModuleWatcher`, `FileState`, `DirectoryState`, filesystem polling and debouncing                   |
| **Embedding in ASGI Apps**       | Integrate notebooks into other web apps   | `create_asgi_app` for FastAPI/Flask embedding, authentication middleware, health endpoints          |

These features leverage marimo’s reactive architecture and integrate with its Python-forward `.py` notebook format to make notebooks more versatile—from sharing to deployment to collaborative coding.

**Sources:**  
[frontend/src/core/wasm/worker/bootstrap.ts:33-187](),  
[frontend/src/core/islands/main.ts:21-79](),  
[frontend/src/core/wasm/worker/worker.ts:1-226](),  
[frontend/src/core/islands/worker/worker.tsx:1-226](),  
[marimo/_server/export/exporter.py:93-167](),  
[marimo/_runtime/runtime.py:100-134](),  
[marimo/_runtime/reload/module_watcher.py:1-60]()

---

## Real-Time Collaboration Architecture

**Details:** See [Real-Time Collaboration](#6.1)

Real-time collaboration in marimo enables multiple users to concurrently edit notebooks with consistent merging of changes. This is achieved by integrating:

- A CodeMirror editor extension supporting real-time collaborative editing (RTC extension).  
- Loro, a CRDT-like shared state library, to maintain synchronized notebook cell contents across clients.  
- Backend WebSocket servers that coordinate operational transforms and document state consistency.  
- Integration with the backend `SessionImpl` and `Kernel` to propagate code changes to the reactive runtime.

### Collaboration Workflow Diagram

```mermaid
graph TB
  subgraph Browser_Client_A
    CM_A["CodeMirror w/ RTC Extension"]
    State_A["Local notebookAtom state"]
  end
  
  subgraph Browser_Client_B
    CM_B["CodeMirror w/ RTC Extension"]
    State_B["Local notebookAtom state"]
  end
  
  subgraph RTC_Server
    WS_Server["WebSocket RTC Server"]
    OT_Engine["Operational Transform Engine"]
  end
  
  subgraph Backend_Process
    Session["SessionImpl"]
    Kernel["Kernel (Reactive Runtime)"]
  end
  
  CM_A -->|Edit Operations| WS_Server
  CM_B -->|Edit Operations| WS_Server
  WS_Server -->|Transforms & Broadcasts| OT_Engine
  OT_Engine -->|Push Changes| CM_A
  OT_Engine -->|Push Changes| CM_B

  State_A -->|Sync Cell Code| Session
  State_B -->|Sync Cell Code| Session
  Session --> Kernel
```

Each client sends editing operations to the RTC server through WebSocket, which serializes and broadcasts operations to all connected clients. The backend session synchronizes these cell code changes with the kernel for execution and live updates to all users.

**Sources:**  
[marimo/_runtime/runtime.py:53-63](), (Child page: 6.1)

---

## Browser-Based WASM Execution with Pyodide

**Details:** See [Pyodide, WASM, and Islands](#6.2)

marimo supports running reactive notebooks entirely in the browser by leveraging Pyodide — a Python interpreter compiled to WebAssembly (WASM). This feature is encapsulated primarily in `PyodideSession` and related components enabling execution with Python semantics without requiring a backend.

### Pyodide Session Architecture

```mermaid
graph TB
  subgraph Browser_Environment
    JS_Bridge["IslandsPyodideBridge (JS-Python Bridge)"]
    Pyodide_Session["PyodideSession (Browser session / kernel lifecycle)"]
    Async_Queues["AsyncQueueManager (queues: control, UI events)"]
    Pyodide_Kernel["_launch_pyodide_kernel (Reactive kernel)"]
    Pyodide_Streams["PyodideStream (stdout, stderr, stdin)"]
    WASM_Runtime["Pyodide WASM Runtime"]
  end

  subgraph Python_in_Browser
    Micropip_Mgr["MicropipPackageManager (micropip wrapper)"]
    App_FileMgr["In-memory AppFileManager (virtual filesystem)"]
  end

  JS_Bridge -->|put_control_request()| Pyodide_Session
  JS_Bridge -->|save(), read_code()| App_FileMgr

  Pyodide_Session --> Async_Queues
  Async_Queues --> Pyodide_Kernel
  Pyodide_Kernel --> WASM_Runtime
  Pyodide_Kernel --> Pyodide_Streams

  Pyodide_Session -->|find_packages()| Micropip_Mgr
  Micropip_Mgr -->|micropip.install()| WASM_Runtime
```

- `PyodideSession` manages the lifecycle of the kernel within Pyodide and controls asynchronous queues used for kernel requests and UI events.  
- Multiple `asyncio.Queue`s are used to serialize control commands and completions.  
- The kernel is bootstrapped inside the WASM runtime with reactive execution capabilities mirroring the core Python backend kernel.  
- Virtual in-memory app filesystems store notebook code and artifacts dynamically.  
- `MicropipPackageManager` allows installing Python packages at runtime using micropip, guided by PEP 723 style inline script metadata.  

This setup enables fully offline or CDN-served browser notebooks with rich interactivity and reactivity.

**Sources:**  
[frontend/src/core/wasm/worker/bootstrap.ts:33-187](),  
[frontend/src/core/wasm/worker/worker.ts:1-226](),  
[marimo/_pyodide/pyodide_session.py:83-221](),  
[marimo/_utils/inline_script_metadata.py:1-50](), (Child page: 6.2)

---

## Static Export System

**Details:** See [Static HTML Export](#6.3)

marimo offers a powerful static export system allowing users to export notebooks as standalone interactive files in formats including HTML, IPYNB, Markdown, PDF, and WASM-based HTML. The `Exporter` class orchestrates this process.

### Exporter Class and Workflow

```mermaid
graph TB
  subgraph CLI_Commands
    CLI_HTML["marimo export html"]
    CLI_WASM["marimo export html-wasm"]
    CLI_IPYNB["marimo export ipynb"]
  end

  subgraph Exporter_Class
    ExportHTML["export_as_html() (marimo/_server/export/exporter.py)"]
    ExportWASM["export_as_wasm() (WASM-enabled HTML)"]
    ExportIPYNB["export_as_ipynb()"]
    InlineFiles["_inline_virtual_files() (data URI conversion)"]
    CodePrep["_prepare_code() (strip code and runtime flags)"]
  end

  subgraph Serialization
    SerializeSession["serialize_session_view() (session outputs)"]
    SerializeNotebook["serialize_notebook()"]
  end

  CLI_HTML --> ExportHTML
  CLI_WASM --> ExportWASM
  CLI_IPYNB --> ExportIPYNB

  ExportHTML --> SerializeSession
  ExportHTML --> SerializeNotebook
  ExportHTML --> InlineFiles
  ExportHTML --> CodePrep
```

- The exporter serializes the current notebook session including outputs and state snapshots.  
- It processes virtual files and asset references, converting them into inline data URIs ensuring a self-contained export.  
- Static templates and asset bundles provide full interactivity offline or served statically.  
- Run-then-export workflows enable computing outputs prior to export to embed execution results as previews.  
- Background auto-export tasks streamline continuous export during notebook editing.

This system supports flexible sharing and publishing of interactive notebooks without requiring a live backend.

**Sources:**  
[marimo/_server/export/exporter.py:93-167](),  
[marimo/_cli/export/commands.py:172-230](),  
[marimo/_server/export/__init__.py:82-148](), (Child page: 6.3)

---

## Embedding Islands Runtime

marimo supports embedding interactive notebook "islands" — individual reactive notebook cells — directly into any HTML page. These islands hydrate with a Pyodide WASM kernel runtime, enabling interactive code execution inside embedded widgets.

### Islands Initialization Lifecycle

```mermaid
graph TB
  Browser["Browser DOM with <marimo-island> elements"]
  IslandsJS["Islands frontend JS bundle (src/core/islands/main.ts)"]
  Bridge["IslandsPyodideBridge (bridge.ts)"]
  Worker["Pyodide Worker (worker.tsx) / WasmController"]
  PyodideSession["PyodideSession in Worker"]

  Browser --> IslandsJS
  IslandsJS --> Bridge
  Bridge <--> Worker
  Worker --> PyodideSession
```

- `<marimo-island>` web components encapsulate cell code, output, and reactivity metadata.  
- IslandsJS bundle, loaded in the browser, handles parsing islands from HTML and mounting them as React roots.  
- `IslandsPyodideBridge` manages communication between the DOM/reactive frontend and Pyodide worker for code execution and result updates.  
- The Pyodide worker runs isolated instances of `PyodideSession` for islands, allowing independent reactive sub-apps on the same page.  

This architecture enables rich embedding scenarios including static exports, documentation sites, and hybrid JS/Python interactive widgets.

**Sources:**  
[frontend/src/core/islands/main.ts:21-79](),  
[frontend/src/core/islands/worker/worker.tsx:1-226](),  
[frontend/src/core/islands/bridge.ts:1-200] (context),  
[frontend/src/core/wasm/worker/worker.ts:1-226](), (Child page: 6.2)

---

## Module Auto-Reloading and File Watching

**Details:** See [Module Auto-Reloading and File Watching](#6.4)

marimo facilitates automatic detection of external source code changes and module reloads to streamline iterative development. When files change on disk, marimo automatically reloads Python modules and triggers re-execution of affected notebook cells.

### File Watching and Autoreload Architecture

```mermaid
graph TB
  ExtFile["External module or data file"]
  FileWatcher["FileWatcher (mo.watch)"]
  ModuleWatcher["ModuleWatcher (autoreload)"]
  AutoreloadManager["AutoreloadManager (runtime autoreload)"]
  Kernel["Kernel (runtime)"]
  Cell["Notebook Cell"]

  ExtFile -->|change detected| FileWatcher
  FileWatcher --> ModuleWatcher
  ModuleWatcher --> AutoreloadManager
  AutoreloadManager -->|re-execute stale cells| Kernel
  Kernel --> Cell
```

- `FileWatcher` monitors filesystem changes using polling and debouncing, implemented in `mo.watch`.  
- `ModuleWatcher` detects changes in imported Python modules and triggers the autoreload mechanism.  
- When a change is detected, the autoreload manager marks dependent cells stale and schedules kernel re-execution to refresh outputs.  
- This tightly integrated system speeds up development cycles without manual restart or refresh.

**Sources:**  
[marimo/_runtime/runtime.py:132-133](),  
[marimo/_cli/export/commands.py:134-169](),  
[marimo/_runtime/reload/module_watcher.py:1-80](), (Child page: 6.4)

---

## Embedding in ASGI Applications and Deployment

**Details:** See [Embedding in ASGI Apps and Deployment](#6.5)

Beyond notebook usage, marimo can be embedded as a component inside existing ASGI web applications such as FastAPI or Flask. The core entrypoint is `create_asgi_app`, which integrates marimo’s notebook HTTP and WebSocket server components elegantly into larger applications.

Key integration features include:

- Mount notebooks under configurable URL prefixes inside the host app.  
- Optional authentication middleware to enforce security and user access control in embedded deployments.  
- Built-in health and readiness endpoints to monitor application status during deployment.  
- Support for deployment patterns ranging from serverless to containerized backends.

This embedding approach enables flexible and secure notebook integrations in professional web infrastructures.

**Sources:**  
[marimo/_server/export/asgi.py:15-120](),  
[frontend/src/core/server/embedding.ts:1-100]() (context), (Child page: 6.5)

---

# Summary Table: Specialized Features

| Feature                    | Runs Where                 | Key Components                         | Usage Scenarios                            |
|----------------------------|----------------------------|--------------------------------------|--------------------------------------------|
| Real-Time Collaboration    | Backend + Client Browsers  | RTC CodeMirror extension, Loro state | Multi-user editing and synchronized notebooks |
| WASM/Pyodide Execution     | Browser WebAssembly        | PyodideSession, PyodideBridge, WasmController | Offline/embedded notebooks, no backend required |
| Static Export              | Any client (static file)   | Exporter class, virtual file inlining | Share fully interactive static HTML, IPYNB, PDF |
| Embedding Islands          | Browser + Worker           | MarimoIslandElement, IslandsBridge    | Seamless notebook cell embedding in arbitrary sites |
| Module Auto-Reloading      | Backend Python environment | ModuleWatcher, FileWatcher, AutoreloadManager | Developer file watching and auto code reload |
| ASGI Embedding & Deployment| Backend web apps           | create_asgi_app, middleware          | Embed notebooks into FastAPI/Flask for production |

---

# Bridging Natural Language to Code Entity Spaces: Feature Maps

```mermaid
graph TD
  subgraph Natural_Language_Space
    A_RTC["Real-Time Collaboration"]
    A_WASM["WASM Execution in Browser"]
    A_STATIC["Static Export"]
    A_EMBED["Embedding Notebooks"]
    A_RELOAD["Auto-Reloading Modules"]
    A_ASGI["Embedding in ASGI Apps"]
  end

  subgraph Code_Entity_Space
    B_RTC_EXT["RTC CodeMirror Extension"]
    B_LORO["Loro Collaborative State"]
    B_SESSION_IMPL["SessionImpl (Backend)"]
    B_KERNEL["Kernel (marimo/_runtime/runtime.py)"]

    B_PYODIDE_SESS["PyodideSession (pyodide_session.py)"]
    B_PYODIDE_BRIDGE["IslandsPyodideBridge (bridge.ts)"]
    B_PYODIDE_WORKER["Pyodide Worker (worker.tsx)"]

    B_EXPORTER["Exporter (exporter.py)"]
    B_AUTOEXPORTER["AutoExporter (export-background tasks)"]

    B_MODULE_WATCHER["ModuleWatcher (runtime/reload/module_watcher.py)"]
    B_FILE_WATCHER["FileWatcher (mo.watch)"]

    B_ASGI_APP["create_asgi_app()"]
    B_AUTH_MW["Auth Middleware"]
  end

  A_RTC --> B_RTC_EXT
  A_RTC --> B_LORO
  B_LORO --> B_SESSION_IMPL
  B_SESSION_IMPL --> B_KERNEL

  A_WASM --> B_PYODIDE_SESS
  A_WASM --> B_PYODIDE_BRIDGE
  B_PYODIDE_BRIDGE --> B_PYODIDE_WORKER
  B_PYODIDE_WORKER --> B_PYODIDE_SESS

  A_STATIC --> B_EXPORTER
  A_STATIC --> B_AUTOEXPORTER

  A_EMBED --> B_PYODIDE_BRIDGE
  A_EMBED --> B_PYODIDE_WORKER

  A_RELOAD --> B_MODULE_WATCHER
  A_RELOAD --> B_FILE_WATCHER
  B_MODULE_WATCHER --> B_KERNEL

  A_ASGI --> B_ASGI_APP
  A_ASGI --> B_AUTH_MW
```

```mermaid
graph TD
  subgraph Natural_Language_Concepts
    "Multi-user editing"
    "Browser WASM runtime"
    "Standalone static exports"
    "Notebook embedding"
    "Auto-reload on file change"
    "Embedding in web frameworks"
  end

  subgraph Code_Entities
    "CodeMirror RTC extension"
    "PyodideSession and Bridge"
    "Exporter class"
    "MarimoIslandElement Web Component"
    "ModuleWatcher and FileWatcher"
    "create_asgi_app and Middleware"
  end

  "Multi-user editing" --> "CodeMirror RTC extension"
  "Multi-user editing" --> "SessionImpl (backend session)"

  "Browser WASM runtime" --> "PyodideSession and Bridge"
  "Browser WASM runtime" --> "Pyodide Worker"

  "Standalone static exports" --> "Exporter class"
  "Standalone static exports" --> "AutoExporter background tasks"

  "Notebook embedding" --> "MarimoIslandElement Web Component"
  "Notebook embedding" --> "IslandsPyodideBridge"

  "Auto-reload on file change" --> "ModuleWatcher and FileWatcher"
  "Auto-reload on file change" --> "Reactive Kernel"

  "Embedding in web frameworks" --> "create_asgi_app and Middleware"
```

---

This concludes the high-level overview of marimo's specialized, advanced features. For full technical details, refer to the respective child documentation pages:

- [Real-Time Collaboration](#6.1)  
- [Pyodide, WASM, and Islands](#6.2)  
- [Static HTML Export](#6.3)  
- [Module Auto-Reloading and File Watching](#6.4)  
- [Embedding in ASGI Apps and Deployment](#6.5)  

---

**End of page**

---

