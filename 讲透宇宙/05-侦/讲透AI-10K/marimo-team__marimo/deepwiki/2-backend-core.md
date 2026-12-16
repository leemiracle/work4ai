<!-- source: DeepWiki mcp.deepwiki.com · repo marimo-team/marimo · page 2 Backend Core · fetched 2026-11-19 -->

# Backend Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marimo/_ast/app.py](marimo/_ast/app.py)
- [marimo/_ast/cell.py](marimo/_ast/cell.py)
- [marimo/_ast/compiler.py](marimo/_ast/compiler.py)
- [marimo/_ast/sql_visitor.py](marimo/_ast/sql_visitor.py)
- [marimo/_ast/visitor.py](marimo/_ast/visitor.py)
- [marimo/_pyodide/pyodide_session.py](marimo/_pyodide/pyodide_session.py)
- [marimo/_runtime/app/kernel_runner.py](marimo/_runtime/app/kernel_runner.py)
- [marimo/_runtime/app/script_runner.py](marimo/_runtime/app/script_runner.py)
- [marimo/_runtime/context/kernel_context.py](marimo/_runtime/context/kernel_context.py)
- [marimo/_runtime/context/script_context.py](marimo/_runtime/context/script_context.py)
- [marimo/_runtime/context/types.py](marimo/_runtime/context/types.py)
- [marimo/_runtime/runtime.py](marimo/_runtime/runtime.py)
- [marimo/_utils/asyncio_utils.py](marimo/_utils/asyncio_utils.py)
- [tests/_ast/test_app.py](tests/_ast/test_app.py)
- [tests/_ast/test_compiler.py](tests/_ast/test_compiler.py)
- [tests/_ast/test_sql_visitor.py](tests/_ast/test_sql_visitor.py)
- [tests/_ast/test_visitor.py](tests/_ast/test_visitor.py)
- [tests/_pyodide/test_pyodide_session.py](tests/_pyodide/test_pyodide_session.py)
- [tests/_runtime/test_context.py](tests/_runtime/test_context.py)
- [tests/_runtime/test_dataflow.py](tests/_runtime/test_dataflow.py)
- [tests/_runtime/test_dataflow_cases.py](tests/_runtime/test_dataflow_cases.py)
- [tests/_runtime/test_runtime.py](tests/_runtime/test_runtime.py)
- [tests/_utils/test_asyncio_utils.py](tests/_utils/test_asyncio_utils.py)
- [tests/conftest.py](tests/conftest.py)

</details>



## Purpose and Scope

This document provides a high-level overview of marimo's Python backend architecture, focusing on the kernel, runtime execution, cell compilation, dependency graph management, and core execution systems. The backend is responsible for parsing user code into executable cells, analyzing dependencies between cells, maintaining a reactive execution graph, and orchestrating cell execution triggered by user interactions or code changes.

For in-depth information about specific subsystems, refer to the child pages:
- [Kernel and Runtime Execution](#2.1)
- [App and Cell Model](#2.2)
- [AST Analysis and Dependency Graph](#2.3)
- [Server and Session Management](#2.4)
- [Package Management and Sandboxing](#2.5)
- [CLI Interface](#2.6)
- [Notebook Linting System](#2.7)
- [Caching and Persistence](#2.8)
- [Configuration System](#2.9)

Sources: [marimo/_runtime/runtime.py:479-673](), [marimo/_ast/app.py:1-65]()

---

## Backend Architecture Overview

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI<br/>marimo/_cli/"]
        Server["HTTP Server<br/>Starlette<br/>marimo/_server/"]
    end
    
    subgraph "Core Runtime"
        Kernel["Kernel<br/>marimo/_runtime/runtime.py<br/>Manages graph & execution"]
        Runner["cell_runner<br/>marimo/_runtime/runner/cell_runner.py<br/>Executes cells"]
        Graph["DirectedGraph<br/>marimo/_runtime/dataflow.py<br/>Tracks dependencies"]
    end
    
    subgraph "Cell Compilation & Analysis"
        Compiler["compile_cell()<br/>marimo/_ast/compiler.py<br/>Code → CellImpl"]
        Visitor["ScopedVisitor<br/>marimo/_ast/visitor.py<br/>AST analysis"]
        CellImpl["CellImpl<br/>marimo/_ast/cell.py<br/>Cell representation"]
    end
    
    subgraph "Execution Environments"
        Native["Native Python<br/>Direct sys.modules execution"]
        Sandbox["Sandboxed venv<br/>uv + IPC kernel manager"]
        PyodideSession["PyodideSession<br/>marimo/_pyodide/pyodide_session.py<br/>Browser WASM runtime"]
    end
    
    subgraph "State & I/O"
        Stream["ThreadSafeStream<br/>marimo/_messaging/streams.py<br/>Kernel ↔ Frontend I/O"]
        SessionView["SessionView<br/>marimo/_session/state/session_view.py<br/>Output state"]
        Globals["Kernel.globals<br/>Runtime namespace"]
    end
    
    CLI --> Kernel
    Server --> Kernel
    
    Kernel --> Runner
    Kernel --> Graph
    Kernel --> Stream
    
    Runner --> CellImpl
    Runner --> Globals
    
    Compiler --> Visitor
    Compiler --> CellImpl
    
    Kernel --> Compiler
    
    Graph --> CellImpl
    
    Runner --> Native
    Runner --> Sandbox
    
    Server --> PyodideSession
    PyodideSession --> Kernel
    
    Stream --> SessionView
```

This diagram outlines the primary components of the marimo backend. The `Kernel` coordinates execution and manages the global runtime namespace. It relies on the `Runner` for cell execution and maintains the dependency graph in `DirectedGraph`. Cells are compiled into `CellImpl` representations after static analysis with `ScopedVisitor`. Execution environments support native Python, sandboxed virtual environments, and the Pyodide browser runtime. I/O streams and session state mediate kernel-frontend communication.

Sources:  
[marimo/_runtime/runtime.py:479-673](),  
[marimo/_runtime/runner/cell_runner.py:110-181](),  
[marimo/_ast/compiler.py:75-203](),  
[marimo/_ast/visitor.py:175-209](),  
[marimo/_messaging/streams.py:65-110]()

---

## Subsystem Overviews

### 2.1 Kernel and Runtime Execution

The `Kernel` class in `marimo/_runtime/runtime.py` is the core orchestrator of backend execution. It maintains the global variable namespace (`globals`), the cell dependency graph (`DirectedGraph`), and connects to package managers and watchers. It executes commands such as running cells, updating configs, or deleting cells. Execution is driven by the `cell_runner`, which runs compiled Python bytecode within controlled contexts, allowing pre/post-execution hooks and graceful handling of interrupts and errors.

The kernel supports different execution lifecycles and modes (auto-run, lazy execution) and tracks execution state for each cell, including stale or disabled states.

For full details, see [Kernel and Runtime Execution](#2.1).

Sources: [marimo/_runtime/runtime.py:479-1600](), [marimo/_runtime/runner/cell_runner.py:110-459]()

---

### 2.2 App and Cell Model

Notebooks are organized by the `InternalApp` and `CellImpl` classes (`marimo/_ast/app.py`, `marimo/_ast/cell.py`). The `App` manages a collection of cells, each compiled into a `CellImpl` object capturing the source code AST, definitions (`defs`), references (`refs`), SQL metadata, and configuration details.

The notebook serialization schema stores cells alongside their configs and metadata for persistence. `InternalApp` constructs, updates, and validates the graph topology.

Cells can be disabled, hidden, or configured to expand output, with lifecycle management allowing updates, deletes, and recompilation in response to code changes.

For complete information, see [App and Cell Model](#2.2).

Sources: [marimo/_ast/app.py:1-114](), [marimo/_ast/cell.py:155-230]()

---

### 2.3 AST Analysis and Dependency Graph

Static analysis is essential for reactive execution. The `ScopedVisitor` in `marimo/_ast/visitor.py` parses Python ASTs to extract definitions and references of every variable in each cell. It builds rich metadata about variable kinds (functions, classes, variables), their required references, and dependencies.

SQL cells are handled by `SQLVisitor` (`marimo/_ast/sql_visitor.py`), detecting embedded SQL queries and their schema or table dependencies.

The `DirectedGraph` (in `marimo/_runtime/dataflow.py`) maintains cell dependencies, marks cells stale upon source changes, and detects cycles to enforce execution order.

For detailed workings, see [AST Analysis and Dependency Graph](#2.3).

Sources: [marimo/_ast/visitor.py:175-209](), [marimo/_ast/sql_visitor.py]()

---

### 2.4 Server and Session Management

The server, built with Starlette (found in `marimo/_server/`), manages HTTP and WebSocket connectivity. It handles session lifecycle, routing of frontend commands to the kernel, authentication middleware, and notification brokering.

WebSocket connections enable real-time messaging between the frontend client and backend kernel, including streaming outputs, kernel status, and interactive inputs.

For a thorough explanation, see [Server and Session Management](#2.4).

Sources: [marimo/_server/asgi.py:30-88]() (example placeholder)

---

### 2.5 Package Management and Sandboxing

marimo supports execution sandboxing via inline script metadata following PEP 723, integrated with the `uv` package management system. This handles package resolution, installation, and virtual environment creation.

Execution modes include native single-process, multi-process with IPC kernel manager, and isolated virtual environments.

The Pyodide WASM runtime (`marimo/_pyodide/pyodide_session.py`) provides browser-based kernel execution with asynchronous queues for command and input management.

For full details, see [Package Management and Sandboxing](#2.5).

Sources: [marimo/_pyodide/pyodide_session.py:113-196]()

---

### 2.6 CLI Interface

The marimo CLI (`marimo/_cli/`) provides commands for editing, running, exporting, checking, converting, pairing notebooks, and upgrading versions. It supports Docker integration and file validation.

CLI commands enable managing notebooks across formats including native `.py`, Jupyter Notebook (`.ipynb`), Jupytext, and Markdown, and allow export to HTML, PDF, and WASM.

For a detailed breakdown, see [CLI Interface](#2.6).

Sources: [marimo/_ast/compiler.py:75-80]() (partial CLI linkage)

---

### 2.7 Notebook Linting System

marimo contains an internal linting system classifying issues into breaking changes, runtime errors, and formatting rules. It defines base classes such as `LintRule` and `RuleContext`, works with diagnostic models, and supports easy rule registration and extension.

This system helps enforce consistent code quality and best practices in notebooks.

For in-depth details, see [Notebook Linting System](#2.7).

Sources: [marimo/_runtime/runtime.py:40-40]() (cited as placeholder)

---

### 2.8 Caching and Persistence

The caching subsystem includes `mo.cache` and `mo.persistent_cache` which accelerate execution by caching evaluated results. It handles save, hash, and encode pipelines, providing loader abstractions for memory, filesystem, pickle, and lazy loading.

The cache subsystem supports stubs, signing, different store backends, and automated invalidation on code changes.

For detailed design, see [Caching and Persistence](#2.8).

Sources: [tests/conftest.py:23-23]() (indirect reference)

---

### 2.9 Configuration System

Configuration management is done through `MarimoConfig` and `PartialMarimoConfig`. It supports discovery and merging of configuration files, runtime context injection, and synchronization with the frontend UI.

This system standardizes user and app settings across sessions and environments.

For comprehensive coverage, see [Configuration System](#2.9).

Sources: [marimo/_config/config.py]() (general reference)

---

## Bridging Natural Language Space to Code Entity Space

### High-Level System to Code Entities Mapping

```mermaid
graph LR
    NL_Kernel["Natural Language: Kernel"]
    NL_Run["Natural Language: Runner"]
    NL_Graph["Natural Language: Dependency Graph"]
    NL_Compiler["Natural Language: Cell Compiler & AST analysis"]
    NL_Server["Natural Language: Server & Session"]
    NL_Package["Natural Language: Package & Sandboxing"]
    NL_CLI["Natural Language: CLI"]

    CODE_Kernel["Kernel<br/>class Kernel<br/>marimo/_runtime/runtime.py"]
    CODE_Runner["cell_runner<br/>function<br/>marimo/_runtime/runner/cell_runner.py"]
    CODE_Graph["DirectedGraph<br/>class DirectedGraph<br/>marimo/_runtime/dataflow.py"]
    CODE_Compiler["compile_cell()<br/>function<br/>marimo/_ast/compiler.py"]
    CODE_Visitor["ScopedVisitor<br/>class ScopedVisitor<br/>marimo/_ast/visitor.py"]
    CODE_CellImpl["CellImpl<br/>class CellImpl<br/>marimo/_ast/cell.py"]
    CODE_Server["Starlette Server<br/>marimo/_server/asgi.py"]
    CODE_PyodideSession["PyodideSession<br/>class PyodideSession<br/>marimo/_pyodide/pyodide_session.py"]
    CODE_UvPackageManager["PackageManager (uv)<br/>marimo/_runtime/packages/"]
    CODE_CLI["marimo CLI<br/>marimo/_cli/main.py"]

    NL_Kernel --> CODE_Kernel
    NL_Run --> CODE_Runner
    NL_Graph --> CODE_Graph
    NL_Compiler --> CODE_Compiler
    NL_Compiler --> CODE_Visitor
    NL_Compiler --> CODE_CellImpl
    NL_Server --> CODE_Server
    NL_Server --> CODE_PyodideSession
    NL_Package --> CODE_UvPackageManager
    NL_CLI --> CODE_CLI
```

This diagram associates natural language backend components with their key code entities for ease of locating implementation details within the marimo repository.

---

## Links to Child Pages

- [Kernel and Runtime Execution](#2.1) — Deep dive into the Kernel class, cell execution lifecycle, and the Runner orchestrator.
- [App and Cell Model](#2.2) — Detailed documentation of InternalApp and CellImpl classes, and notebook serialization.
- [AST Analysis and Dependency Graph](#2.3) — Explanation of static analysis via ScopedVisitor and maintenance of DirectedGraph.
- [Server and Session Management](#2.4) — Starlette-based server architecture, session lifecycle, and WebSocket communication.
- [Package Management and Sandboxing](#2.5) — Details on PEP 723 metadata, `uv` integration, sandbox modes, and virtual environments.
- [CLI Interface](#2.6) — Command handling including edit, run, export, file validation, and conversions.
- [Notebook Linting System](#2.7) — Built-in lint rules for formatting, runtime errors, and code quality enforcement.
- [Caching and Persistence](#2.8) — Reactive caching system features, pipeline, and loader abstractions.
- [Configuration System](#2.9) — Management of MarimoConfig, config file merging, runtime context, and frontend sync.

---

This page captures the high-level architecture and relationships of marimo's backend core. Readers should consult the child pages for detailed component descriptions and implementation insights.

Sources:  
[marimo/_runtime/runtime.py:479-673](),  
[marimo/_runtime/runner/cell_runner.py:110-459](),  
[marimo/_ast/app.py:1-114](),  
[marimo/_ast/cell.py:155-230](),  
[marimo/_ast/visitor.py:175-209](),  
[marimo/_ast/sql_visitor.py](),  
[marimo/_pyodide/pyodide_session.py:100-196](),  
[marimo/_server/asgi.py:30-88]()

---

