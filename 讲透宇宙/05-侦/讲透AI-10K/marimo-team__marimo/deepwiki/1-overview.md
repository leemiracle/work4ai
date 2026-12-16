<!-- source: DeepWiki mcp.deepwiki.com · repo marimo-team/marimo · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_Chinese.md](README_Chinese.md)
- [README_Japanese.md](README_Japanese.md)
- [README_Spanish.md](README_Spanish.md)
- [README_Traditional_Chinese.md](README_Traditional_Chinese.md)
- [docs/api/control_flow.md](docs/api/control_flow.md)
- [docs/api/index.md](docs/api/index.md)
- [docs/api/inputs/button.md](docs/api/inputs/button.md)
- [docs/api/inputs/index.md](docs/api/inputs/index.md)
- [docs/api/inputs/microphone.md](docs/api/inputs/microphone.md)
- [docs/api/inputs/refresh.md](docs/api/inputs/refresh.md)
- [docs/api/inputs/run_button.md](docs/api/inputs/run_button.md)
- [docs/api/layouts/index.md](docs/api/layouts/index.md)
- [docs/api/layouts/outline.md](docs/api/layouts/outline.md)
- [docs/api/media/audio.md](docs/api/media/audio.md)
- [docs/api/media/image.md](docs/api/media/image.md)
- [docs/api/media/index.md](docs/api/media/index.md)
- [docs/api/media/pdf.md](docs/api/media/pdf.md)
- [docs/api/outputs.md](docs/api/outputs.md)
- [docs/api/watch.md](docs/api/watch.md)
- [docs/faq.md](docs/faq.md)
- [docs/getting_started/index.md](docs/getting_started/index.md)
- [docs/getting_started/installation.md](docs/getting_started/installation.md)
- [docs/getting_started/key_concepts.md](docs/getting_started/key_concepts.md)
- [docs/getting_started/quickstart.md](docs/getting_started/quickstart.md)
- [docs/guides/coming_from/jupyter.md](docs/guides/coming_from/jupyter.md)
- [docs/guides/coming_from/jupytext.md](docs/guides/coming_from/jupytext.md)
- [docs/guides/deploying/deploying_kubernetes.md](docs/guides/deploying/deploying_kubernetes.md)
- [docs/guides/deploying/deploying_skypilot.md](docs/guides/deploying/deploying_skypilot.md)
- [docs/guides/exporting/quarto.md](docs/guides/exporting/quarto.md)
- [docs/guides/index.md](docs/guides/index.md)
- [docs/guides/interactivity.md](docs/guides/interactivity.md)
- [docs/guides/outputs.md](docs/guides/outputs.md)
- [docs/guides/publishing/github.md](docs/guides/publishing/github.md)
- [docs/guides/publishing/mkdocs.md](docs/guides/publishing/mkdocs.md)
- [docs/guides/reactivity.md](docs/guides/reactivity.md)
- [docs/guides/working_with_data/dataframes.md](docs/guides/working_with_data/dataframes.md)
- [docs/index.md](docs/index.md)
- [docs/reading.md](docs/reading.md)
- [docs/recipes.md](docs/recipes.md)
- [docs/vercel.json](docs/vercel.json)
- [examples/ui/button.py](examples/ui/button.py)
- [examples/ui/dataframe.py](examples/ui/dataframe.py)
- [frontend/src/plugins/plugins.ts](frontend/src/plugins/plugins.ts)
- [marimo/__init__.py](marimo/__init__.py)
- [marimo/_output/builder.py](marimo/_output/builder.py)
- [marimo/_plugins/ui/__init__.py](marimo/_plugins/ui/__init__.py)
- [marimo/_runtime/watch/__init__.py](marimo/_runtime/watch/__init__.py)
- [marimo/_runtime/watch/_directory.py](marimo/_runtime/watch/_directory.py)
- [marimo/_runtime/watch/_file.py](marimo/_runtime/watch/_file.py)
- [marimo/_runtime/watch/_path.py](marimo/_runtime/watch/_path.py)
- [marimo/_smoke_tests/run_button.py](marimo/_smoke_tests/run_button.py)
- [tests/_output/test_builder.py](tests/_output/test_builder.py)
- [tests/snapshots/api.txt](tests/snapshots/api.txt)
- [tests/snapshots/optional-dependencies-sql.txt](tests/snapshots/optional-dependencies-sql.txt)

</details>





## Purpose and Scope

This page provides a high-level system-level overview of marimo, a reactive Python notebook system. It introduces marimo's architecture, execution model, file format, and key subsystems. This overview is intended for technical contributors and developers who want to understand the internal architecture of marimo.

This is a parent page. For detailed treatment of specific subsystems, see the corresponding child pages:
- **Core Concepts and Public API**: Document the marimo library's public API (`mo.ui`, `mo.sql`, etc.), cell-based reactive programming model, and fundamental abstractions like `App`, `Cell`, and `UIElement`. See [Core Concepts and Public API](#1.1).
- **Reactive Execution Model**: Explain marimo's reactive dataflow engine: how static analysis builds a dependency graph (`DirectedGraph`), how cell changes trigger dependent cell re-execution, and the difference between auto-run and lazy modes. See [Reactive Execution Model](#1.2).
- **Architecture Overview**: System-level architecture showing the relationship between CLI, HTTP server, frontend, kernel, execution environments (native, sandbox, Docker, Pyodide), and key subsystems. See [Architecture Overview](#1.3).
- **Project Structure and Build Configuration**: Document the monorepo structure, build system (`pnpm` workspaces, Turbo, Hatch/`uv_build`), dependency management, and how frontend/backend packages are organized. See [Project Structure and Build Configuration](#1.4).

Sources: [README.md:38-55](), [docs/index.md:24-37](), [mkdocs.yml:78-84]()

## What is marimo

marimo is a reactive Python notebook designed to store notebooks as pure `.py` files instead of JSON-based formats. Unlike traditional notebooks (e.g., Jupyter), marimo tracks inter-cell dependencies proactively via static analysis and automatically re-executes dependent cells when inputs change, eliminating hidden state and ensuring reproducibility.

A marimo notebook can be used in several ways:
1. **Interactive editing** via `marimo edit` — an environment with automatic reactive execution.
2. **Read-only app mode** with `marimo run` — serves the notebook as a web app with code hidden.
3. **Standard Python script execution** using `python notebook.py`.
4. **Browser-based execution** through WebAssembly (WASM) powered by Pyodide.

Sources: [README.md:38-53](), [docs/index.md:24-37](), [docs/faq.md:11-31]()

## File Format

marimo notebooks are stored as pure Python files (`.py`), treating notebooks as Python modules defining an `App` (`marimo._ast.app.App`) and registering reactive cells with decorators (`@app.cell`).

Example:

```python
import marimo as mo

app = mo.App()

@app.cell
def __():
    import pandas as pd
    df = pd.read_csv("data.csv")
    return df,

@app.cell
def __(df):
    df.head()
    return
```

Advantages of this format include line-by-line Git diffs, direct script execution, importable notebook functions and classes, and compatibility with standard Python linters and type checkers.

Sources: [marimo/__init__.py:19-20](), [docs/faq.md:28-30](), [docs/guides/editor_features/watching.md:20-56]()

## System Architecture

The architecture connects user interfaces, the server, and the core reactive execution engine. Execution environments and extension systems provide isolated runtimes and plugin capabilities.

### High-Level System Map

This diagram bridges natural language concepts to concrete code entities across the marimo codebase, mapping subsystems to their implementation files.

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["CLI Command Handler<br/>marimo/_cli/cli.py"]
        Browser["React Frontend<br/>frontend/src"]
        VSCode["VS Code Extension<br/>vscode-marimo"]
    end
    
    subgraph "Server Layer"
        Server["Starlette ASGI Server<br/>marimo/_server/asgi.py"]
        SessionManager["SessionManager<br/>marimo/_server/sessions.py"]
        WebSocket["WebSocket Router<br/>marimo/_server/api/"]
    end
    
    subgraph "Core Execution Layer"
        Kernel["Kernel Runtime<br/>marimo/_runtime/runtime.py"]
        DirectedGraph["Dataflow DAG<br/>marimo/_runtime/dataflow.py"]
        Runner["Cell Runner<br/>marimo/_runtime/runner/cell_runner.py"]
        InternalApp["InternalApp Model<br/>marimo/_ast/app.py"]
    end
    
    subgraph "Execution Environments"
        Native["Native Python"]
        Sandbox["vended uv Sandbox<br/>marimo/_runtime/packages"]
        Docker["Docker Container"]
        Pyodide["PyodideSession<br/>marimo/_pyodide/pyodide_session.py"]
    end
    
    subgraph "Extension Systems"
        UIPlugins["UIElement Base<br/>marimo/_plugins/ui/_core/ui_element.py"]
        SQLEngine["SQL Execution Engine<br/>marimo/_sql/sql.py"]
        AIProviders["AI Provider Abstractor<br/>marimo/_ai/providers.py"]
    end
    
    CLI --> Server
    Browser --> WebSocket
    VSCode --> Server
    
    Server --> SessionManager
    SessionManager --> Kernel
    
    Kernel --> DirectedGraph
    Kernel --> Runner
    Kernel --> InternalApp
    
    Kernel --> Native
    Kernel --> Sandbox
    Kernel --> Docker
    Kernel --> Pyodide
    
    Kernel --> UIPlugins
    Kernel --> SQLEngine
    Kernel --> AIProviders
```

Sources: [marimo/__init__.py:17-165](), [marimo/_server/asgi.py:1-165](), [marimo/_runtime/runtime.py:1-150](), [frontend/src/plugins/plugins.ts:1-124]()

## Core Components

### Public API

The main `marimo` package exposes a rich public API for notebook construction, layout, and UI bindings.

| Component          | Purpose                                | Code Entity Location                      |
|--------------------|--------------------------------------|------------------------------------------|
| `App`              | Notebook application definition       | `marimo._ast.app.App`                    |
| `Cell`             | Decorator for defining cells          | `marimo._ast.cell.Cell`                  |
| `ui`               | Interactive UI components              | `marimo._plugins.ui`                     |
| `md`               | Markdown rendering with interpolation | `marimo._output.md.md`                   |
| `sql`              | SQL cell execution support             | `marimo._sql.sql.sql`                    |
| `state`            | Mutable reactive state                 | `marimo._runtime.state.state`            |
| `stop`             | Conditional execution control          | `marimo._runtime.control_flow.stop`     |
| `cache`            | Caching system                        | `marimo._save.save.cache`                 |

Sources: [marimo/__init__.py:29-165](), [marimo/_ast/app.py:100-110]()

### Cell and App Model

marimo models notebooks as an `App` instance containing multiple reactive `Cell` objects. Each cell encapsulates compiled bytecode and metadata regarding variable definitions (`defs`) and variable references (`refs`).

### Lifecycle: From Code to Graph

This diagram maps the compilation and AST analysis pipeline from raw Python source code to the internal `InternalApp` and `CellImpl` classes.

```mermaid
graph LR
    subgraph "App Lifecycle and AST Analysis"
        AppFile["Python Script File<br/>notebook.py"]
        Parse["ast_parse()<br/>marimo/_ast/parse.py"]
        InternalApp["InternalApp Model<br/>marimo/_ast/app.py"]
        CellImpl["CellImpl Class<br/>marimo/_ast/cell.py"]
        Visitor["ScopedVisitor Analysis<br/>marimo/_ast/visitor.py"]
    end
    
    AppFile -->|"ast_parse()"| Parse
    Parse -->|"constructs"| InternalApp
    InternalApp -->|"contains"| CellImpl
    CellImpl -->|"analyzed by"| Visitor
    
    Visitor -->|"extracts"| Defs["defs: set[str]"]
    Visitor -->|"extracts"| Refs["refs: set[str]"]
    CellImpl -->|"compiles to"| Code["body: CodeType"]
```

Sources: [marimo/_ast/app.py:80-120](), [marimo/_ast/cell.py:80-120](), [marimo/_ast/visitor.py:50-100]()

### Reactive Runtime

The kernel manages execution state and builds a directed acyclic graph (DAG) via `DirectedGraph` (`marimo/_runtime/dataflow.py`). When a cell updates or a UI element fires an event, dependent cells are computed and scheduled via `cell_runner`.

### Execution Flow

```mermaid
graph TB
    CellEdit["User edits cell or UI element"]
    CellEdit --> Analyze["ScopedVisitor extracts refs/defs<br/>marimo/_ast/visitor.py"]
    Analyze --> UpdateGraph["DirectedGraph.register_cell()<br/>marimo/_runtime/dataflow.py"]
    UpdateGraph --> FindDescendants["DirectedGraph.get_transitive_referrers()"]
    FindDescendants --> Schedule["cell_runner.run_cells()<br/>marimo/_runtime/runner/cell_runner.py"]
    Schedule --> Execute["Execute cells in topological order"]
    Execute --> Notify["WebSocket Broadcast to Frontend"]
```

Sources: [marimo/_runtime/runtime.py:130-150](), [marimo/_runtime/dataflow.py:40-90](), [marimo/_runtime/runner/cell_runner.py:50-100]()

## Execution Environments

marimo supports multiple execution environments to guarantee isolation and portability:
- **Native Python**: Runs directly in the user environment.
- **Sandbox**: Isolated `uv` virtual environments (`marimo/_runtime/packages`) using PEP 723 inline script metadata.
- **Docker**: Containerized execution for remote or untrusted code.
- **Browser WASM**: Client-side execution via `PyodideSession` (`marimo/_pyodide/pyodide_session.py`).

### Environment Selection Flow

```mermaid
graph TB
    Start["CLI execution starts"]
    Start --> CheckCmd{Command type?}
    
    CheckCmd -->|"edit or run"| CheckSandbox{--sandbox flag?}
    CheckCmd -->|"python notebook.py"| NativeExec["Native Python Execution"]
    
    CheckSandbox -->|"No"| CheckRemote{Remote URL?}
    CheckSandbox -->|"Yes"| CheckMulti{Multiple notebooks?}
    
    CheckRemote -->|"Remote and untrusted"| DockerExec["Docker Container Runtime"]
    CheckRemote -->|"Local"| NativeExec
    
    CheckMulti -->|"Single"| UVSingle["uv Virtual Environment Sandbox<br/>marimo/_runtime/packages"]
    CheckMulti -->|"Multiple"| UVMulti["Multi-IPC Sandbox Manager"]
    
    Start --> CheckWASM{WASM mode?}
    CheckWASM -->|"Yes"| PyodideExec["PyodideSession<br/>marimo/_pyodide/pyodide_session.py"]
```

Sources: [pyproject.toml:50-100](), [marimo/_dependencies/dependencies.py:15-61](), [marimo/_pyodide/pyodide_session.py:40-80]()

## Summary

marimo combines pure Python storage, reactive dataflow execution, browser-based and server-driven runtimes, and a rich plugin ecosystem. 

For detailed technical guides, explore the child pages:
- [Core Concepts and Public API](#1.1)
- [Reactive Execution Model](#1.2)
- [Architecture Overview](#1.3)
- [Project Structure and Build Configuration](#1.4)

Sources: [README.md:38-55](), [docs/index.md:24-37](), [mkdocs.yml:78-84]()

---

