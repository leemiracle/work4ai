# Page: Overview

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

# Page: Core Concepts and Public API

# Core Concepts and Public API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [examples/ui/button.py](examples/ui/button.py)
- [frontend/src/plugins/impl/CheckboxPlugin.tsx](frontend/src/plugins/impl/CheckboxPlugin.tsx)
- [frontend/src/plugins/impl/RadioPlugin.tsx](frontend/src/plugins/impl/RadioPlugin.tsx)
- [frontend/src/plugins/impl/RefreshPlugin.tsx](frontend/src/plugins/impl/RefreshPlugin.tsx)
- [frontend/src/plugins/impl/SwitchPlugin.tsx](frontend/src/plugins/impl/SwitchPlugin.tsx)
- [frontend/src/plugins/plugins.ts](frontend/src/plugins/plugins.ts)
- [marimo/__init__.py](marimo/__init__.py)
- [marimo/_output/builder.py](marimo/_output/builder.py)
- [marimo/_plugins/ui/__init__.py](marimo/_plugins/ui/__init__.py)
- [marimo/_plugins/ui/_core/ui_element.py](marimo/_plugins/ui/_core/ui_element.py)
- [marimo/_plugins/ui/_impl/array.py](marimo/_plugins/ui/_impl/array.py)
- [marimo/_plugins/ui/_impl/batch.py](marimo/_plugins/ui/_impl/batch.py)
- [marimo/_plugins/ui/_impl/dictionary.py](marimo/_plugins/ui/_impl/dictionary.py)
- [marimo/_plugins/ui/_impl/microphone.py](marimo/_plugins/ui/_impl/microphone.py)
- [marimo/_plugins/ui/_impl/refresh.py](marimo/_plugins/ui/_impl/refresh.py)
- [marimo/_plugins/ui/_impl/run_button.py](marimo/_plugins/ui/_impl/run_button.py)
- [marimo/_plugins/ui/_impl/switch.py](marimo/_plugins/ui/_impl/switch.py)
- [marimo/_runtime/watch/__init__.py](marimo/_runtime/watch/__init__.py)
- [marimo/_runtime/watch/_directory.py](marimo/_runtime/watch/_directory.py)
- [marimo/_runtime/watch/_file.py](marimo/_runtime/watch/_file.py)
- [marimo/_runtime/watch/_path.py](marimo/_runtime/watch/_path.py)
- [marimo/_smoke_tests/arrays_and_dicts.py](marimo/_smoke_tests/arrays_and_dicts.py)
- [marimo/_smoke_tests/inputs.py](marimo/_smoke_tests/inputs.py)
- [marimo/_smoke_tests/refresh.py](marimo/_smoke_tests/refresh.py)
- [marimo/_smoke_tests/run_button.py](marimo/_smoke_tests/run_button.py)
- [tests/_output/test_builder.py](tests/_output/test_builder.py)
- [tests/_plugins/ui/_core/test_ui_element.py](tests/_plugins/ui/_core/test_ui_element.py)
- [tests/_plugins/ui/_impl/test_array.py](tests/_plugins/ui/_impl/test_array.py)
- [tests/_plugins/ui/_impl/test_batch.py](tests/_plugins/ui/_impl/test_batch.py)
- [tests/_plugins/ui/_impl/test_dictionary.py](tests/_plugins/ui/_impl/test_dictionary.py)
- [tests/_plugins/ui/_impl/test_refresh.py](tests/_plugins/ui/_impl/test_refresh.py)
- [tests/_plugins/ui/_impl/test_run_button.py](tests/_plugins/ui/_impl/test_run_button.py)
- [tests/snapshots/api.txt](tests/snapshots/api.txt)

</details>



This page documents the marimo library's public API, focusing on its core abstractions (`App`, `Cell`, `UIElement`), the cell-based reactive programming model, and fundamental subsystems like SQL integration and UI plugins. It provides a technical overview grounded in source code references and architectural diagrams.

For deep dives into the kernel execution engine, refer to [2.1 Kernel and Runtime Execution](); for CLI and server management, see [2.6 CLI Interface](); for UI plugin internals, see [4.1 UI Element Architecture]().

---

## Public API Overview

The marimo library exposes its complete public API through the top-level package namespace in [marimo/__init__.py:1-165](). Users interact with marimo programmatically by importing the library:

```python
import marimo as mo
```

The public namespace bridges natural language concepts and functional components to internal code entities across core modules.

Title: "marimo Public API Module Structure"
```mermaid
graph TB
    subgraph "Natural Language & Functional Space"
        CoreConcept["Core Abstractions"]
        UIComponents["Interactive UI Inputs"]
        LayoutWidgets["Layout & Stateless Outputs"]
        SQLIntegration["SQL Query Engine"]
        AIUtilities["AI-Assisted Tools"]
    end

    subgraph "Code Entity Space (marimo/__init__.py)"
        AppCell["App, Cell, AppMeta<br/>marimo/_ast/app.py:94-366<br/>marimo/_ast/cell.py:95-281"]
        UIModule["mo.ui namespace<br/>marimo/_plugins/ui/__init__.py:2-90"]
        StatelessModule["Stateless UI functions: accordion, hstack, vstack, etc.<br/>marimo/_plugins/stateless/*"]
        SQLModule["mo.sql (SQL integration)<br/>marimo/_sql/sql.py:1-50"]
        AIModule["mo.ai (AI utilities)<br/>marimo/_ai/__init__.py"]
    end

    CoreConcept --> AppCell
    UIComponents --> UIModule
    LayoutWidgets --> StatelessModule
    SQLIntegration --> SQLModule
    AIUtilities --> AIModule
```

Key namespaces and utilities exported by `marimo/__init__.py:29-165]()`:
- **Core Classes**: `App`, `Cell`, `AppMeta` ([marimo/_ast/app.py:94-180](), [marimo/_ast/cell.py:95-150]()).
- **UI Elements**: `mo.ui` namespace containing widgets like `slider`, `table`, `dropdown`, and `chat` ([marimo/_plugins/ui/__init__.py:2-89]()).
- **Outputs & Formatting**: Markdown, LaTeX, HTML helpers like `mo.md()`, `mo.latex()`, `mo.as_html()`, `mo.Html()` ([marimo/__init__.py:109-115]()).
- **Layouts**: Stateless layout functions such as `mo.accordion()`, `mo.hstack()`, `mo.vstack()` ([marimo/__init__.py:118-140]()).
- **Runtime & Control Flow**: `mo.state()`, `mo.stop()`, `mo.cache()`, threading primitives ([marimo/__init__.py:141-162]()).
- **SQL & Data**: SQL support and integration with DuckDB through `mo.sql()` ([marimo/__init__.py:164]()).

Sources:  
[marimo/__init__.py:1-165](), [marimo/_plugins/ui/__init__.py:2-89](), [tests/snapshots/api.txt:1-131]()

---

## The App Abstraction

The primary structural container for a marimo notebook is an instance of the `App` class defined in [marimo/_ast/app.py:94-366](). The `App` class coordinates cells, manages reactive dependency graphs, and holds notebook-level configuration such as layout width and page title.

### App Creation and Reactive Graph Management

Users instantiate an `App` object then register cells by decorating functions with `@app.cell`. This decorator triggers static analysis using AST parsing to determine global variables defined (`defs`) and referenced (`refs`) by the cell code, enabling tracking of cell dependencies.

Internally, the `App` constructs and maintains a Directed Acyclic Graph (DAG) where nodes are cells and edges represent variable dependencies. This graph drives reactive execution: changes in one cell propagate execution to all dependents.

Title: "App Initialization, Cell Registration, and Dependency Graph Construction"
```mermaid
graph TB
    subgraph "User Code"
        UserInstance["app = marimo.App()"]
        UserDecorator["@app.cell decorator on function"]
    end

    subgraph "App Module (marimo/_ast/app.py)"
        AppInit["App.__init__()"]
        AddCellMethod["App.cell() decorator method"]
        CellManager["_CellManager"]
    end

    subgraph "Cell Module & AST Analysis"
        CompileCell["compile_cell() (compilation, marimo/_ast/cell.py)"]
        ScopedVisitor["ScopedVisitor (AST static analysis)"]
    end

    UserInstance --> AppInit
    UserDecorator --> AddCellMethod
    AddCellMethod --> CompileCell
    CompileCell --> ScopedVisitor
    ScopedVisitor --> CellManager
```

### App Configuration Parameters

The `App` constructor supports initialization options including:

- `width` (str): Layout container width, options `"normal"`, `"medium"`, and `"full"`.
- `app_title` (str): Title displayed in the browser tab.
- `layout_file` (str): Path to custom notebook layout configuration.

These provide notebook authors control over runtime appearance and behavior.

Sources:  
[marimo/_ast/app.py:94-180](), [marimo/_tutorials/intro.py:11-15]()

---

## The Cell Abstraction

A `Cell` represents one atomic notebook unit — essentially a block of Python code with reactive dependencies and output state. It is a thin wrapper around an internal `CellImpl` class ([marimo/_ast/cell.py:95-281]()).

### Cell Data and Properties

| Property   | Type          | Description                                    |
|------------|---------------|------------------------------------------------|
| `cell_id`  | `CellId_t`    | A unique identifier assigned to the cell.     |
| `code`    | `str`         | Raw source code string of the Python cell.     |
| `defs`    | `set[str]`    | Global variable names defined in the cell.     |
| `refs`    | `set[str]`    | Global variable names referenced by the cell. |
| `body`    | `CodeType`    | Compiled bytecode of the cell excl. final expr.|
| `last_expr`| `CodeType | None` | Compiled bytecode of the cell's final expr (if any). |

Variables prefixed with an underscore (e.g., `_internal_var`) are treated as private to the cell, excluded from definitions and downstream references ([marimo/_tutorials/intro.py:163-181]()).

Sources:  
[marimo/_ast/cell.py:95-281](), [marimo/_tutorials/intro.py:163-181]()

---

## The Reactive Execution Model

marimo implements a **cell-based reactive dataflow model** for notebook execution ([marimo/_tutorials/dataflow.py:20-65]()):

1. **Static Code Analysis**: Each cell's AST is traversed by `ScopedVisitor` to extract global variable definitions and references.

2. **Dependency DAG Construction**: A `DirectedGraph` is built with cells as nodes and dependencies as edges — from defining cell to cells that consume those variables.

3. **Automatic Propagation**: When a cell or a UI element's value changes, the reactive engine recomputes all downstream dependent cells automatically.

4. **Lazy Mode**: Cells can run in lazy or auto-run modes. In lazy mode, dependent cells are marked stale but not executed immediately, providing manual control over execution timing ([marimo/_tutorials/intro.py:32-60]()).

Title: "Reactive Dataflow Model and Dependency Propagation"
```mermaid
graph LR
    CodeCell["Code Cell (marimo Cell)"] 
    ASTAnalysis["AST Analysis (ScopedVisitor)"]
    DAGGraph["Dependency Graph (DirectedGraph)"]
    UIElement["UIElement (interactive)"]
    CellExecution["Cell Execution & Scheduling"]
    Propagation["Reactive Propagation of Changes"]

    CodeCell --> ASTAnalysis
    ASTAnalysis --> DAGGraph
    DAGGraph --> CellExecution
    UIElement --> CellExecution
    CellExecution --> Propagation
    Propagation -.-> DAGGraph
```

Sources:  
[marimo/_tutorials/dataflow.py:20-65](), [marimo/_tutorials/intro.py:32-60]()

---

## UI Elements (`mo.ui` Namespace)

Interactive UI components are accessible via the `mo.ui` namespace, a rich library of widgets that enable building reactive user interfaces within marimo notebooks ([marimo/_plugins/ui/__init__.py:2-89](), [docs/api/inputs/index.md:5-42]()).

### UIElement Base Class

All UI components derive from the abstract generic base class `UIElement[S, T]` ([marimo/_plugins/ui/_core/ui_element.py:80-200]()):

- **S**: The frontend (serialized) value type.
- **T**: The Python-side value type.

The class tracks the element’s current value and synchronizes state with the frontend through custom web components (e.g., `<marimo-slider>`, `<marimo-table>`).

It manages:
- Lifecycle and initialization with random tokens forcing re-renders on cell re-execution.
- Value conversion and validation between frontend and backend.
- Callback registration for change events to trigger reactive downstream updates.

Title: "UIElement Architecture – Types and Reactive Value Binding"
```mermaid
classDiagram
    class UIElement{
      <<abstract>>
      - _value_frontend : S
      - _value : T
      + __init__(component_name, initial_value: S, label, on_change, args, slotted_html, functions)
      + _convert_value(value: S) -> T
      + _update_value(value: S)
      + _clone() -> UIElement
      + value : T {read-only property}
    }
```

### Composite UI Elements: Arrays and Dictionaries

marimo supports higher-order UI elements grouping other UI components:

- `mo.ui.array(elements: Sequence[UIElement])` — an ordered collection of UI elements acting as a single value with a list-like interface.

- `mo.ui.dictionary(elements: Mapping[str, UIElement])` — a mapping collection with dictionary semantics.

Both clones the original elements to avoid shared mutable state and support batch updates/interaction ([marimo/_plugins/ui/_impl/array.py:15-178](), [marimo/_plugins/ui/_impl/dictionary.py:19-161]()).

### UI Plugins and Frontend Integration

On the frontend, each UI element corresponds to a custom React or Web Component plugin (e.g., SliderPlugin, CheckboxPlugin) managed in `frontend/src/plugins/plugins.ts` ([frontend/src/plugins/plugins.ts:5-97]()).

The marimo runtime initializes these elements to bind frontend UI changes back to Python, enabling seamless interactive notebooks with reactive dataflow.

Sources:  
[marimo/_plugins/ui/__init__.py:2-89](), [marimo/_plugins/ui/_core/ui_element.py:80-200](), [marimo/_plugins/ui/_impl/array.py:15-178](), [marimo/_plugins/ui/_impl/dictionary.py:19-161](), [frontend/src/plugins/plugins.ts:5-97]()

---

## SQL Integration (`mo.sql`)

marimo provides first-class SQL support via the `mo.sql()` API function ([marimo/__init__.py:164](), [marimo/_sql/sql.py:1-50]()).

- SQL cells act as syntactic sugar to run queries using DuckDB.
- Supports referencing Python dataframes and variables via f-string interpolation.
- Results can be extracted as Pandas/Polars DataFrames or kept as lazy DuckDB relations.
- Supports querying external data sources seamlessly (e.g., Parquet, CSV, cloud storage, PostgreSQL, SQLite).

This facilitates integrating tabular data processing directly in a reactive notebook environment.

Sources:  
[marimo/__init__.py:164](), [marimo/_sql/sql.py:1-50](), [marimo/_tutorials/markdown_format.md:215-246]()

---

## AI-Assisted Coding Tools (`mo.ai`)

marimo integrates AI and LLM support via the `mo.ai` namespace ([marimo/__init__.py:104]() and [tests/snapshots/api.txt:9-20]()):

- **Provider Abstraction**: Supports multiple LLM providers including OpenAI, Anthropic, Google, AWS Bedrock, Ollama, and compatible endpoints.
- **Tooling**: Exposes APIs for chat UI, code completion editors, agent panels, and notebook tools to assist cell generation, refactoring, and debugging.
- Supports streaming, message conversion, and model metadata management.

This empowers intelligent notebook coding workflows enhanced by AI capabilities.

Sources:  
[marimo/__init__.py:104](), [tests/snapshots/api.txt:9-20]()

---

# Summary Table of Key Public API Components

| Category               | Symbol(s)                  | Source Location                             | Description                          |
| ---------------------- | --------------------------|--------------------------------------------|------------------------------------|
| Core Abstractions      | `App`, `Cell`, `AppMeta`  | `marimo/_ast/app.py:94-366`<br>`marimo/_ast/cell.py:95-281` | Notebook application core, cell model |
| UI Components          | `mo.ui.*`                 | `marimo/_plugins/ui/__init__.py:2-90`      | UI interactive input elements       |
| Layout & Stateless     | `mo.accordion`, `mo.hstack`, `mo.vstack`, etc. | `marimo/__init__.py:118-140`  | Layout containers and stateless UI   |
| SQL Integration        | `mo.sql`                  | `marimo/_sql/sql.py:1-50`                   | SQL cell support, DuckDB integration |
| AI Utilities           | `mo.ai`                   | `marimo/_ai/__init__.py`                     | AI and large language model tools   |
| Reactive Runtime       | `state`, `stop`, `cache`   | `marimo/__init__.py:141-162`                  | Runtime state and execution control  |
| Output & Formatting    | `md`, `latex`, `Html`, `as_html` | `marimo/__init__.py:109-115`             | Markdown and HTML output helpers    |

---

# Conclusion

This page outlined marimo’s core programming model built on cell-based reactive dataflow, the key abstractions including `App`, `Cell`, and `UIElement`, and the comprehensive public API namespace bridging source code to user-facing concepts. The API includes a modular UI framework (`mo.ui`), seamless SQL integration (`mo.sql`), and AI capabilities (`mo.ai`).

For architectural context, especially kernel execution, dependency analysis, and frontend integration, see the related pages [2.1 Kernel and Runtime Execution](), [4.1 UI Element Architecture](), and [1.2 Reactive Execution Model]().

---

Sources:  
[marimo/__init__.py:1-165](),  
[marimo/_ast/app.py:94-180](),  
[marimo/_ast/cell.py:95-281](),  
[marimo/_plugins/ui/__init__.py:2-89](),  
[marimo/_plugins/ui/_core/ui_element.py:80-200](),  
[marimo/_plugins/ui/_impl/array.py:15-178](),  
[marimo/_plugins/ui/_impl/dictionary.py:19-161](),  
[marimo/_sql/sql.py:1-50](),  
[marimo/_tutorials/dataflow.py:20-65](),  
[marimo/_tutorials/intro.py:11-60,163-181](),  
[frontend/src/plugins/plugins.ts:5-97](),  
[tests/snapshots/api.txt:1-131]()

---

# Page: Reactive Execution Model

# Reactive Execution Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_Chinese.md](README_Chinese.md)
- [README_Japanese.md](README_Japanese.md)
- [README_Spanish.md](README_Spanish.md)
- [README_Traditional_Chinese.md](README_Traditional_Chinese.md)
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
- [examples/ui/dataframe.py](examples/ui/dataframe.py)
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
- [tests/snapshots/optional-dependencies-sql.txt](tests/snapshots/optional-dependencies-sql.txt)

</details>




## Purpose and Scope

This document explains marimo's reactive dataflow execution model, which automatically determines cell execution order and triggers re-execution when dependencies change. It covers the static analysis that builds the dependency graph (DAG), how changes to cells or UI elements trigger dependent cell re-execution, and the difference between autorun and lazy execution modes. For details on the broader system architecture, see [Architecture Overview](#1.3). For the public API and core abstractions like `App` and `Cell`, see [Core Concepts and Public API](#1.1).

Sources: [marimo/_runtime/runtime.py:478-1139](), [marimo/_ast/visitor.py:175-495](), [marimo/_runtime/dataflow.py:35-308]()

---

## Overview

marimo's reactive execution model replaces the linear, manual execution model common in traditional notebook environments like Jupyter. Instead, it uses static analysis on cells' Python code to detect variable definitions and references, building a dependency DAG where nodes are `CellImpl` objects and edges represent variable dependencies.

When a cell’s code or UI element changes, marimo automatically triggers the re-execution of that cell and all dependent descendant cells (`autorun` mode), or alternatively marks dependent cells as stale (`lazy` mode), thereby keeping program state consistent and eliminating hidden state or manual re-running errors.

### Reactive Execution Flow

```mermaid
graph TB
    subgraph "Code Entity Space"
    Parse["ast_parse()"] --> Extract["ScopedVisitor"]
    Extract --> Compile["compile_cell()"]
    Compile --> Register["DirectedGraph.register_cell()"]
    Register --> Topo["topological_sort()"]
    Topo --> Runner["cell_runner()"]
    end

    subgraph "Natural Language Space"
    CodeEdit["Cell Code Edit"] --> Parse
    UIChange["UI Element Value Change"] --> Runner
    end
```

Sources: [marimo/_runtime/runtime.py:478-1139](), [marimo/_ast/visitor.py:175-495](), [marimo/_runtime/dataflow.py:35-308]()

---

## AST Analysis and Variable Extraction

When a cell is added or updated, its Python source code is parsed into an Abstract Syntax Tree (AST) using `ast_parse()` [marimo/_ast/visitor.py:175-220](), then analyzed by `ScopedVisitor` to extract variables defined and referenced [marimo/_ast/visitor.py:175-495]().

### `ScopedVisitor` Class

- Traverses the AST of the cell's code
- Collects:
  - **Definitions (`defs`)**: all top-level global names the cell defines (variables, functions, classes, imports)
  - **References (`refs`)**: global names the cell reads but does not define
  - **Variable metadata** (`variable_data`): e.g. kind of variable (function, class, import, normal variable) and dependencies
- Maintains a stack of `Block` scopes to track nested lexical contexts (module, function, class, comprehension, annotation)
- Performs name mangling for local variables starting with `_` to avoid conflicts between cells
- Handles imports and import metadata
- Supports extraction of SQL references within SQL cells using `SQLVisitor` and related utilities

### ScopedVisitor Data Structures Highlight

| Attribute           | Description                                                   | Types                                      | Example                |
|---------------------|---------------------------------------------------------------|--------------------------------------------|------------------------|
| `block_stack`       | Stack of nested lexical scopes                                | `list[Block]`                              | Module or function scope|
| `defs`              | Set of globally defined names in this cell                    | `set[str]`                                | `{"x", "foo", "Bar"}`  |
| `refs`              | Set of referenced global names not defined here               | `set[str]`                                | `{"y", "os"}`          |
| `variable_data`     | Detailed metadata about variables - kind, refs, annotations   | `dict[str, list[VariableData]]`           | See below              |

### Diagram: `ScopedVisitor` Internal Logic (Code Entity Mapping)

```mermaid
graph LR
    subgraph "Code Entity Space"
        Mod["ast.Module"]
        Visitor["ScopedVisitor.visit()"] --> Mod
        Visitor --> BlockStack["block_stack (list of Block)"]
        BlockStack --> Collect["Defs, Refs collected"]
        Collect --> VarData["variable_data (VariableData metadata)"]
    end

    subgraph "Natural Language Space"
        Source["Python Cell Source Code"] --> Mod
    end
```

### Name Mangling of Local Variables

Variables starting with an underscore `_` are considered local to a cell. These names are mangled by prefixing with the unique cell id to prevent conflicts across cells. For example:

```python
# In cell with id 'abc123'
_local_var = 10

# In kernel's global scope, stored as
_abc123_local_var = 10
```

This prevents variable collisions and scopes cell-local variables uniquely.

Sources: [marimo/_ast/visitor.py:260-278](), [marimo/_ast/variables.py:19-40]()

---

### Handling Special Python Constructs

- **Comprehensions**: Treated as local scopes to avoid incorrectly marking comprehension variables as global references [marimo/_ast/visitor.py:449-465]().
- **Global Keyword**: Variables declared as `global` are counted as top-level variables in `defs` [marimo/_ast/visitor.py:395-402]().
- **Imports**: Import statements are tracked in detail via `ImportData` with module name, import alias, and import level [marimo/_ast/visitor.py:40-66]().
- **SQL Cells**: SQL dependencies are extracted via `SQLVisitor` and related parsing methods to detect table/view dependencies within SQL code [marimo/_ast/sql_visitor.py:16-120](), [marimo/_ast/sql_visitor.py:180-205]().

Sources: [marimo/_ast/visitor.py:395-495](), [marimo/_ast/sql_visitor.py:16-120]()

---

## Dependency Graph Construction

The reactive execution depends on maintaining a Directed Acyclic Graph (DAG) of cell dependencies. This is implemented by the `DirectedGraph` class managing nodes (cells) and edges (definition-to-reference dependencies) [marimo/_runtime/dataflow.py:35-95]().

### Graph Registration Workflow

1. **Compile Cell:**

   - `compile_cell()` parses and analyzes the cell, returning a `CellImpl` instance with code, defs, refs, and variable metadata [marimo/_ast/compiler.py:30-100]().

2. **Register Cell:**

   - `DirectedGraph.register_cell(cell_impl)` inserts or updates the cell node in the graph.
   - Updates `definitions`, `cells`, `children`, and `parents` mappings to record dependencies.

3. **Validation:**

   - Check for cycles in dependencies using a depth-first search (`DirectedGraph.cycles`) [marimo/_runtime/dataflow.py:150-180]().
   - Check for multiple definitions of the same variable name across cells (`DirectedGraph.definitions`).
   - Raise `CycleError` or `MultipleDefinitionError` if found, preventing registration.

4. **On success:**

   - The cell and its edges are added to the graph, ready for execution scheduling.

### Diagram: DirectedGraph Registration and Validation

```mermaid
graph TB
    subgraph "Code Entity Space"
        CompileCell["compile_cell()"] --> CellImpl["CellImpl"]
        CellImpl --> Register["DirectedGraph.register_cell()"]
        Register --> CheckCycles["DirectedGraph.cycles"]
        Register --> CheckDefs["DirectedGraph.definitions"]
        CheckCycles -->|Cycle Found| CycleError["CycleError (exception)"]
        CheckDefs -->|Multiple Defs| MultiDefError["MultipleDefinitionError (exception)"]
    end
```

Sources: [marimo/_runtime/dataflow.py:35-180](), [marimo/_runtime/runtime.py:830-860](), [tests/_runtime/test_runtime.py:61-66]()

---

### DirectedGraph Core Data Structures

| Attribute       | Description                                             |
|-----------------|---------------------------------------------------------|
| `cells`         | Map from cell ID to `CellImpl` instance                 |
| `definitions`   | Map from variable name to list of cells defining it     |
| `parents`       | Map from cell ID to set of cell IDs it depends on       |
| `children`      | Map from cell ID to set of cell IDs that depend on it   |

Sources: [marimo/_runtime/dataflow.py:35-95]()

---

### Cycle Detection

The graph enforces acyclicity through the `cycles` property, which performs a DFS over the graph to detect cycles. If cycles are detected, a `CycleError` is raised, preventing cell registration until the cycle is resolved.

Sources: [marimo/_runtime/dataflow.py:150-180](), [marimo/_messaging/errors.py:105-115]()

---

## Reactive Execution Modes

marimo supports two main reactive execution modes configurable by the user via `on_cell_change` or `reactive_execution_mode`:

| Mode     | Behavior                                                                             | Default Setting                    |
|----------|-------------------------------------------------------------------------------------|----------------------------------|
| `autorun`| Automatically run the modified cell and all dependent descendant cells immediately  | `"autorun"`                      |
| `lazy`   | Mark dependent cells as stale, deferring execution until explicitly requested       | `"lazy"`                         |

Sources: [marimo/_config/config.py:30-38]()

---

### Autorun Mode

In autorun mode, when a cell's code or a UI element's value changes:

- The `Kernel` updates the dependency graph to reflect new defs/refs.
- Calculates the set of dependent descendant cells.
- Executes these cells in topological order using the cell runner.
- Ensures program state is always consistent.

Example flow on code change:

```mermaid
sequenceDiagram
    participant Editor as User Code/UI
    participant Kernel as Kernel
    participant Graph as DirectedGraph
    participant Runner as cell_runner

    Editor->>Kernel: Notify code/UI element change
    Kernel->>Graph: register_cell() or update UI element state
    Graph-->>Kernel: Updated dependency graph
    Kernel->>Kernel: Identify dependent descendants
    Kernel->>Runner: Run all dependent cells in order
    Runner-->>Kernel: Execution results
```

Sources: [marimo/_runtime/runtime.py:630-700](), [marimo/_runtime/runner/cell_runner.py:170-400]()

---

### Lazy Mode

In lazy mode:

- Changes to a cell mark all descendants stale (`CellImpl._stale = True`).
- No immediate execution occurs.
- Dependent cells run only when explicitly triggered by the user.
- Useful for notebooks with expensive computations or when avoiding long unintended runs.

Sources: [marimo/_runtime/runtime.py:690-695](), [marimo/_ast/cell.py:160-165](), [tests/_runtime/test_runtime.py:112-130]()

---

## Reactivity Triggers in Kernel

Key triggers that cause reactivity:

1. **Code Modification:**

   - Updates the cell's code, runs static analysis, registers in graph.
   - Triggers dependent cell execution or stale marking.
   
2. **UI Element Value Changes:**

   - Changing a UI element's value triggers dependent cells that read that UI element to re-execute.
   
3. **Cell Deletion:**

   - Removing a cell deletes its definitions and re-updates dependent cells or marks their descendants stale.

These are implemented by methods like `Kernel._maybe_register_cell()`, `Kernel.set_ui_element_value()`, and `Kernel.delete_cell()`.

Sources: [marimo/_runtime/runtime.py:930-1020](), [marimo/_runtime/runtime.py:1360-1470](), [marimo/_runtime/runtime.py:1060-1160]()

---

## Execution Flow

### Topological Sorting

The execution order is computed by topologically sorting the cells in the dependency graph so that each cell executes only after all its dependencies (parents) have been computed.

- Implemented via `topological_sort()` in the dataflow module.
- Ensures correct ordering without cycles.
  
Sources: [marimo/_runtime/dataflow.py:310-355]()

---

### Cell Execution Pipeline

Execution of cells is managed by the `cell_runner` and associated hooks:

- Prepares a cell's namespace and environment.
- Executes the cell's compiled Python code inside `Kernel.globals`.
- Captures output and exceptions.
- Runs post-execution hooks for cleanup and notifications.

This pipeline enables reactive, consistent cell re-execution respecting dependencies.

Sources: [marimo/_runtime/runner/cell_runner.py:170-456](), [marimo/_runtime/runner/hooks.py:180-190]()

---

## Comparison with Traditional Notebook Models

| Aspect                | marimo                                                                 | Jupyter                                                       |
|-----------------------|------------------------------------------------------------------------|----------------------------------------------------------------|
| Execution order       | Determined by static dependency graph (DAG), dynamically updated       | Linear, user-driven execution order                             |
| Re-execution          | Automatic reactive re-execution of dependent cells                     | Manual re-execution by user                                    |
| Hidden state          | Eliminated (cells deleted remove variables)                           | Common hidden state; deletions don't remove variables          |
| Dependency tracking   | Static AST parsing to build dependency graph                          | No dependency tracking                                        |
| Multiple definitions  | Disallowed; raises an error                                           | Allowed; last assignment wins                                 |

Sources: [README.md:67-100](), [docs/faq.md:10-54]()

---

# Summary

marimo achieves reactive execution through a multi-step pipeline:

- Static Python AST analysis using `ScopedVisitor` that detects variable defs and refs, including SQL dependencies  
- Construction and validation of a `DirectedGraph` to model cell dependencies as a DAG  
- Execution modes dictating automatic or deferred re-execution (`autorun` vs `lazy`)  
- Automatic triggering of reactivity via `Kernel` methods on cell edit, UI changes, or cell deletion  
- Execution ordering from topological sort and cell execution coordinated by `cell_runner` and `Runner` hooks  

This approach guarantees consistent program state, eliminates hidden state, and enables native reactive programming within a Python notebook environment.

---

# References for Further Exploration

- [AST Visitor and Dependency Extraction - `ScopedVisitor`](marimo/_ast/visitor.py:175-495)
- [Dependency Graph - `DirectedGraph`](marimo/_runtime/dataflow.py:35-355)
- [Cell Execution Runner - `cell_runner`](marimo/_runtime/runner/cell_runner.py:170-456)
- [Kernel Runtime and Reactive Triggers](marimo/_runtime/runtime.py:478-1140)

Sources:  
[marimo/_runtime/runtime.py:478-1140](),  
[marimo/_ast/visitor.py:175-495](),  
[marimo/_runtime/dataflow.py:35-355](),  
[marimo/_runtime/runner/cell_runner.py:170-456]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/query_params.md](docs/api/query_params.md)
- [docs/guides/deploying/programmatically.md](docs/guides/deploying/programmatically.md)
- [frontend/src/core/config/feature-flag.tsx](frontend/src/core/config/feature-flag.tsx)
- [marimo/_cli/cli.py](marimo/_cli/cli.py)
- [marimo/_cli/export/commands.py](marimo/_cli/export/commands.py)
- [marimo/_cli/sandbox.py](marimo/_cli/sandbox.py)
- [marimo/_schemas/export.py](marimo/_schemas/export.py)
- [marimo/_server/api/deps.py](marimo/_server/api/deps.py)
- [marimo/_server/api/endpoints/assets.py](marimo/_server/api/endpoints/assets.py)
- [marimo/_server/api/endpoints/export.py](marimo/_server/api/endpoints/export.py)
- [marimo/_server/api/endpoints/files.py](marimo/_server/api/endpoints/files.py)
- [marimo/_server/api/lifespans.py](marimo/_server/api/lifespans.py)
- [marimo/_server/asgi.py](marimo/_server/asgi.py)
- [marimo/_server/models/models.py](marimo/_server/models/models.py)
- [marimo/_server/print.py](marimo/_server/print.py)
- [marimo/_server/start.py](marimo/_server/start.py)
- [marimo/_smoke_tests/custom_server/my_server.py](marimo/_smoke_tests/custom_server/my_server.py)
- [marimo/_smoke_tests/inline_theme_dark.py](marimo/_smoke_tests/inline_theme_dark.py)
- [marimo/_utils/inline_script_metadata.py](marimo/_utils/inline_script_metadata.py)
- [marimo/_utils/requests.py](marimo/_utils/requests.py)
- [tests/_cli/test_cli.py](tests/_cli/test_cli.py)
- [tests/_cli/test_cli_export.py](tests/_cli/test_cli_export.py)
- [tests/_cli/test_sandbox.py](tests/_cli/test_sandbox.py)
- [tests/_runtime/watch/test_watch.py](tests/_runtime/watch/test_watch.py)
- [tests/_server/api/endpoints/test_assets.py](tests/_server/api/endpoints/test_assets.py)
- [tests/_server/api/endpoints/test_export.py](tests/_server/api/endpoints/test_export.py)
- [tests/_server/api/endpoints/test_files.py](tests/_server/api/endpoints/test_files.py)
- [tests/_server/api/endpoints/test_requires_decorator.py](tests/_server/api/endpoints/test_requires_decorator.py)
- [tests/_server/mocks.py](tests/_server/mocks.py)
- [tests/_server/test_asgi.py](tests/_server/test_asgi.py)
- [tests/_server/test_session_manager.py](tests/_server/test_session_manager.py)
- [tests/_utils/test_inline_script_metadata.py](tests/_utils/test_inline_script_metadata.py)

</details>



## Purpose and Scope

This document presents a detailed system-level architecture of **marimo**, a reactive Python notebook system. It explains the interaction and relationship between components including the Command-Line Interface (CLI), HTTP server, frontend UI, kernel runtime, and several execution environments such as native Python, sandboxed with `uv`, Docker containers, and Pyodide (WASM Python). This overview is technical and detailed, aimed at developer onboarding and system understanding, covering data flow, key classes, and core subsystems.

For foundational concepts and detailed execution models, see related wiki pages: 1.1 (Core Concepts and Public API) and 1.2 (Reactive Execution Model).

---

## System Components Overview

marimo is composed of several interconnected components:

- **CLI:** Entry point for command-line users managing notebook editing, running, exporting, conversion, and integration with Docker or sandboxing.
- **HTTP Server:** Starlette-based ASGI server exposing HTTP APIs and WebSockets to the frontend.
- **Frontend:** React + TypeScript web app delivering the UI, editor, reactive cells, and visualizations.
- **Kernel:** Core Python runtime executing notebooks reactively via a dependency graph.
- **Execution Environments:** Native Python, sandboxed virtual environments with `uv`, Docker containers, and WebAssembly Pyodide runtime.
- **Subsystems:** Session management, language servers (LSP), AI integration (MCP server), caching, configuration, and security.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Browser (React Frontend)"]
        PyodideRuntime["Pyodide Runtime (WASM Python)"]
    end

    subgraph "Server Layer"
        CLI["CLI (marimo._cli.cli:main)"]
        HTTPServer["HTTP Server (Starlette ASGI)"]
        SessionManager["SessionManager (marimo._server.session_manager)"]
    end

    subgraph "Kernel Layer"
        Kernel["Kernel (marimo._runtime.runtime:Kernel)"]
        DirectedGraph["DirectedGraph (marimo._runtime.dataflow)"]
        KernelManager["KernelManagerImpl (marimo._session.managers)"]
    end

    subgraph "Execution Layer"
        NativeExec["Native Python (sys.modules)"]
        UVSandbox["uv Sandbox (marimo._cli.sandbox)"]
        MCPServer["MCP Server (marimo._mcp.setup)"]
    end

    Browser -->|WebSocket (KernelMessage)| HTTPServer
    Browser -->|Embedded Execution| PyodideRuntime
    CLI -->|start()| SessionManager
    HTTPServer --> SessionManager
    SessionManager --> KernelManager
    KernelManager --> Kernel
    Kernel --> DirectedGraph
    Kernel --> NativeExec
    Kernel --> UVSandbox
    Kernel --> MCPServer
    PyodideRuntime -->|PyodideBridge| Kernel
```

This layered architecture shows how the frontend communicates with the backend server over WebSocket using `KernelMessage` protocols, while the server manages user sessions and orchestrates kernels that execute notebook code. The kernel interfaces with different execution environments according to the notebook mode and user setup.

**Sources:**  
[marimo/_cli/cli.py:201-211](), [marimo/_server/start.py:160-189](), [marimo/_server/session_manager.py:31-40](), [marimo/_cli/sandbox.py:33-41](), [tests/_server/test_sessions.py:130-150]()

---

## Backend Architecture

### Server Startup and Lifecycle

The marimo backend uses a Starlette ASGI server, started via `marimo._server.start.start()`.

Key steps:

- **Port Allocation:** Uses `find_free_port()` to automatically select an available port if not specified.
- **ASGI App Creation:** Calls `create_starlette_app()` to build the app with registered routes, middleware, and session handling.
- **Lifespan Events:** Registers async context managers such as LSP server, MCP (AI integration) server, logging, and tool managers to start and clean up during app lifetime.
- **Uvicorn Invocation:** Runs the ASGI app with proper signal handling and resource limits.

The server also supports running startup commands asynchronously with log streaming to user sessions.

```mermaid
graph TD
    ServerStart["marimo._server.start:start()"]
    FindPort["find_free_port()"]
    CreateApp["create_starlette_app()"]
    Lifespans["LIFESPAN_REGISTRY (lsp(), mcp(), tool_manager(), logging())"]
    Uvicorn["uvicorn.run()"]

    ServerStart --> FindPort
    FindPort --> CreateApp
    CreateApp --> Lifespans
    Lifespans --> Uvicorn
```

**Sources:**  
[marimo/_server/start.py:160-189](), [marimo/_server/api/lifespans.py:20-140]()

---

### Session and Kernel Management

Sessions represent active client interactions and mediate between the frontend and the kernel runtime.

| Component             | Description & Implementation Details |
|-----------------------|-------------------------------------|
| **SessionManager**    | Manages all active sessions, routes WebSocket messages, maintains session lifecycle, and coordinates with kernel managers. Located in `marimo._server.session_manager` [marimo/_server/session_manager.py:31-40]() |
| **SessionImpl**       | Represents an individual user session, binding frontend consumers to kernel processes or threads, maintaining kernel states and event bus communications [marimo/_session/session.py:50-70]() |
| **KernelManagerImpl** | Manages kernel process/thread lifecycles, executes kernel commands, handles interrupts, and serializes communication [marimo/_session/managers.py:40-50]() |
| **QueueManagerImpl**  | IPC abstraction using queue queues (cross-platform supporting Windows and Unix), used between sessions and kernel managers for communication and control [marimo/_session/managers.py:40-50]() |

The backend ensures robust kernel management, supporting running, interrupting, and clean shutdown while maintaining responsiveness to frontend actions.

**Sources:**  
[marimo/_server/session_manager.py:31-40](), [marimo/_session/session.py:50-70](), [marimo/_session/managers.py:40-50](), [tests/_server/test_sessions.py:130-150]()

---

### Kernel Runtime

The heart of marimo is the reactive execution kernel implemented in `marimo._runtime.runtime.Kernel`.

Key responsibilities:

- Maintains a **DirectedGraph** of cell dependencies derived from static program analysis.
- Executes code cells reactively, triggering invalidation and re-execution when dependencies update.
- Handles execution commands such as `ExecuteCellCommand`, `DeleteCellCommand`, and `UpdateUIElementCommand`.
- Provides hooks for output handling, error capturing, and interaction with runtime subsystems like AI tools and secrets storage.
- Redirects stdin/stdout/stderr streams and supports debugging features (e.g. pdb integration).
- Orchestrates reactive dataflow among cells based on dependency graph.

```mermaid
graph TB
    Kernel["Kernel (marimo._runtime.runtime:Kernel)"]
    DirectedGraph["DirectedGraph (marimo._runtime.dataflow)"]
    Cells["Cell Execution Engine"]
    Commands["Execution Commands (ExecuteCellCommand, etc.)"]

    Kernel --> DirectedGraph
    Kernel --> Cells
    Cells --> Commands
    Kernel -->|Reactive Invalidation| DirectedGraph
```

This engine enables the reactive notebook semantics fundamental to marimo.

**Sources:**  
[marimo/_runtime/runtime.py:1-160](), [marimo/_session/managers.py:40-50]()  

---

## Execution Environments and Sandboxing

marimo supports flexible execution modes optimized for isolation, reproducibility, and convenience.

### Native Python Execution

- Executes notebook code in the local Python interpreter environment.
- Code runs in kernel process global namespace using standard `sys.modules`.
- Offers fastest path but without isolation.

### uv Sandbox Environments

- Uses the `uv` tool to provision isolated Python virtual environments on-demand per notebook.
- Supports two sandbox modes via the `SandboxMode` enum:
  - **SINGLE:** Entire process is wrapped, suitable for single notebook files.
  - **MULTI:** Supports multiple files/workspaces, with IPC kernel runners.
- Honors inline script metadata (PEP 723 format) to track and declare package dependencies.
- Automatically installs and manages dependencies in sandbox environment.
- This isolation improves security and package stability.
- CLI commands detect inline dependencies and optionally prompt users to run in sandbox.

### Docker Container Execution

- CLI supports running marimo inside Docker containers for full OS-level isolation.
- Enables controlled reproducible environments and deployment scenarios.
- Users invoke Docker commands transparently via CLI wrappers.

### Pyodide (WASM Python)

- Enables marimo kernel execution fully inside browsers using Pyodide.
- Implements `PyodideSession` and `PyodideBridge` to asynchronously manage command queues and JSON communication with the frontend.
- Supports reactive execution of notebook cells in-browser without backend calls.
- Useful for no-install demos, client-side execution, and embedding islands.

```mermaid
graph LR
    Kernel["marimo._runtime.runtime:Kernel"]
    NativePython["Native Python Execution (sys.modules)"]
    UVSingle["uv Sandbox SINGLE Mode (marimo._cli.sandbox)"]
    UVMulti["uv Sandbox MULTI Mode with IPC"]
    Docker["Docker Container Execution (CLI integration)"]
    Pyodide["Pyodide WASM In-Browser Runtime (marimo._pyodide)"]

    Kernel --> NativePython
    Kernel --> UVSingle
    Kernel --> UVMulti
    CLI --> Docker
    Browser --> Pyodide
    Pyodide --> Kernel
```

**Sources:**  
[marimo/_cli/sandbox.py:33-41](), [marimo/_runtime/runtime.py:1-160](), [marimo/_cli/cli.py:140-210](), [marimo/_pyodide/pyodide_session.py:70-170]()

---

## ASGI Application Builder for Server

The marimo backend builds Starlette ASGI apps serving notebooks either as single files or dynamically loaded directories.

Features:

- The `ASGIAppBuilder` abstract base class supports two main methods:
  - `with_app(path, root)` to mount single static notebook apps.
  - `with_dynamic_directory(path, directory)` to serve a dynamic directory of notebooks.
- `DynamicDirectoryMiddleware` supports routing requests dynamically by matching URL paths to notebook files, safely handling path traversal and redirects.
- This middleware caches apps for matched notebook files and applies middleware layers as requested.
- The architecture allows frontend UI and WebSocket connections to interact with different notebooks hosted in the same server.

```mermaid
graph LR
    ASGIAppBuilder["marimo._server.asgi:ASGIAppBuilder"]
    WithApp["with_app(path, root)"]
    WithDynDir["with_dynamic_directory(path, directory)"]
    DynamicMiddleware["DynamicDirectoryMiddleware"]
    FileMatcher["_find_matching_file()"]

    ASGIAppBuilder --> WithApp
    ASGIAppBuilder --> WithDynDir
    WithDynDir --> DynamicMiddleware
    DynamicMiddleware --> FileMatcher
```

**Sources:**  
[marimo/_server/asgi.py:30-88]()

---

## Frontend Architecture

The frontend is implemented as a React + TypeScript single-page app focusing on rich notebook interactivity.

Key points:

- **State Management:** Uses `jotai` atoms to hold notebook state, cell execution state, configuration, and kernel connection.
- **Code Editor:** Integrates CodeMirror 6 with Python, SQL syntax support, LSP features, completions, find/replace, go-to-definition, and debugger UI.
- **UI Plugins:** Implements reactive UI components as plugins extending `mo.ui` namespace: sliders, tables, data editors, charts, and output renderers.
- **Communication:** Uses a WebSocket-based kernel connection sending/receiving structured `KernelMessage` JSON, supporting commands and notifications.
- **Visualization:** Supports Altair, Plotly, Matplotlib, Panel, and custom interactive visualizations.
- **Configuration UI:** React forms for user/app configuration enable dynamic runtime config changes pushing to backend.

The frontend build uses pnpm workspaces, Turbo, and Vite for optimized development and production builds.

**Sources:**  
[frontend/src/core/config/feature-flag.tsx:1-58](), [marimo/_server/api/endpoints/assets.py:30-110]()

---

## Communication Protocol and Data Flow

Communication between frontend and backend is primarily WebSocket messages carrying `KernelMessage` JSON objects.

Message types:

- **Commands (frontend → backend):**
  - `ExecuteCellCommand`: Requests cell or batch execution.
  - `UpdateUIElementCommand`: Updates reactive UI element values.
  - `CodeCompletionCommand`: Requests code completions.
  - `UpdateUserConfigCommand`: Updates runtime user config.
- **Notifications (backend → frontend):**
  - `VariablesNotification`: Updates about variable states in cells.
  - `NotebookDocumentTransactionNotification`: Collaborative edit synchronization.
  - `StartupLogsNotification`: Streaming logs from server or sandbox lifecycle.

Backend uses a `RequestRouter` to route commands efficiently with batched concurrency control, mapping messages to kernel API calls.

---

## Static Exports and WASM Support

marimo supports exporting notebooks to several formats:

- **Static HTML:** Self-contained pages with embedded notebook code and reactive outputs.
- **Jupyter IPYNB:** Interoperability with Jupyter environment.
- **Markdown and Python Scripts:** Popular formats for static use or integration.
- **Standalone WASM HTML:** Browser-executable notebooks via Pyodide and marimo WASM runtime.
- **PDF:** Export with rasterization options and multiple presets.

The export subsystem uses an `Exporter` class managing serialization, resource inlining, and optional run-before-export for consistent outputs.

---

## Summary

marimo integrates a modular architecture combining:

- A powerful **reactive Python kernel** with static analysis-driven dependency graph execution.
- A **Starlette ASGI server** that manages sessions, authentication, WebSocket communication, and integration with language servers and AI subsystems.
- Multiple **execution environments** providing native, sandboxed, containerized, or in-browser WASM Python runtimes.
- A modern **React/TypeScript frontend** delivering rich UI/UX for notebook editing and visualization.
- A comprehensive **CLI** orchestrating server start, sandboxed runs, conversion tools, linting, exporting, and docker integrations.
- Extensible **subsystems** for LSP, AI interactions, caching, configuration, and real-time collaboration.

This architecture supports interactive, reproducible, and secure Python notebooks featuring reactive execution and extensible UI plugins.

---

**Sources:**  
- marimo/_runtime/runtime.py:1-160  
- marimo/_cli/cli.py:150-215  
- marimo/_server/start.py:160-189  
- marimo/_server/session_manager.py:30-50  
- marimo/_cli/sandbox.py:30-45  
- marimo/_pyodide/pyodide_session.py:70-170  
- marimo/_server/asgi.py:30-88  
- tests/_server/test_sessions.py:130-150  
- frontend/src/core/config/feature-flag.tsx:1-60  
- marimo/_server/api/endpoints/assets.py:30-110

---

# Page: Project Structure and Build Configuration

# Project Structure and Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/renovate.json5](.github/renovate.json5)
- [.github/workflows/test_design_md.yaml](.github/workflows/test_design_md.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DESIGN.md](DESIGN.md)
- [Makefile](Makefile)
- [frontend/e2e-tests/playwright-container-proxy.cjs](frontend/e2e-tests/playwright-container-proxy.cjs)
- [frontend/e2e-tests/visual-regression.container.config.ts](frontend/e2e-tests/visual-regression.container.config.ts)
- [frontend/islands/vite.config.mts](frontend/islands/vite.config.mts)
- [frontend/package.json](frontend/package.json)
- [frontend/src/__tests__/__snapshots__/CellStatus.test.tsx.snap](frontend/src/__tests__/__snapshots__/CellStatus.test.tsx.snap)
- [frontend/src/components/app-config/optional-features.tsx](frontend/src/components/app-config/optional-features.tsx)
- [frontend/src/components/tracing/tracing-spec.ts](frontend/src/components/tracing/tracing-spec.ts)
- [frontend/src/core/islands/utils.ts](frontend/src/core/islands/utils.ts)
- [frontend/vite.config.mts](frontend/vite.config.mts)
- [marimo/_dependencies/dependencies.py](marimo/_dependencies/dependencies.py)
- [marimo/_plugins/ui/_impl/tables/utils.py](marimo/_plugins/ui/_impl/tables/utils.py)
- [marimo/_runtime/runner/hooks_lens.py](marimo/_runtime/runner/hooks_lens.py)
- [marimo/_server/errors.py](marimo/_server/errors.py)
- [package.json](package.json)
- [packages/llm-info/package.json](packages/llm-info/package.json)
- [packages/lsp/package.json](packages/lsp/package.json)
- [packages/smart-cells/package.json](packages/smart-cells/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [pyproject.toml](pyproject.toml)
- [scripts/generate-design-md.ts](scripts/generate-design-md.ts)
- [tests/_dependencies/test_dependencies.py](tests/_dependencies/test_dependencies.py)
- [tests/_output/test_doc.py](tests/_output/test_doc.py)
- [tests/_runtime/test_lens_autoload.py](tests/_runtime/test_lens_autoload.py)
- [tests/_server/test_errors.py](tests/_server/test_errors.py)
- [tests/snapshots/dependencies.txt](tests/snapshots/dependencies.txt)
- [tests/snapshots/optional-dependencies-recommended.txt](tests/snapshots/optional-dependencies-recommended.txt)

</details>



This document describes marimo's monorepo structure, build systems, and dependency management. It covers how the TypeScript/React frontend and Python backend are organized, built, and packaged together.

## Monorepo Overview

marimo uses a **monorepo** architecture with separate but integrated frontend (TypeScript/React) and backend (Python) codebases. The repository structure is designed to support local development with hot-reloading and production packaging that embeds frontend assets into the Python package.

### Directory Structure

```
marimo/
├── marimo/              # Python backend source
│   ├── _static/         # Built frontend assets (generated)
│   ├── _lsp/            # Built LSP server binaries (generated)
│   ├── _dependencies/   # Dependency management logic [marimo/_dependencies/dependencies.py:1-100]()
│   └── _cli/            # CLI entry points [pyproject.toml:80-82]()
├── frontend/            # React/TypeScript frontend application [frontend/package.json:1-166]()
│   ├── src/             # Frontend source code
│   └── package.json     # Frontend-specific dependencies and scripts
├── packages/            # pnpm workspace packages
│   ├── lsp/             # Language server proxy [packages/lsp/package.json:1-15]()
│   ├── openapi/         # Generated API types
│   ├── smart-cells/     # Cell parsing utilities [packages/smart-cells/package.json:1-10]()
│   └── llm-info/        # LLM model metadata
├── pyproject.toml       # Python project configuration [pyproject.toml:1-113]()
├── package.json         # Root workspace configuration [package.json:1-23]()
└── pnpm-lock.yaml       # pnpm lockfile [pnpm-lock.yaml:1-41]()
```

The build process compiles the frontend and embeds it into the Python package, creating a single `marimo` wheel containing both frontend and backend.

**Sources:** [pyproject.toml:1-82](), [frontend/package.json:1-22](), [package.json:1-23](), [pnpm-lock.yaml:1-41](), [pnpm-workspace.yaml:1-5]()

## Frontend Build System

### Workspace Structure

The frontend uses **pnpm workspaces** combined with **Turbo** for build orchestration, caching, and task pipelining. The workspace is defined at the repository root and includes the main `frontend` package plus utility packages under `packages/`.

#### Key Packages in the Workspace:

| Package                         | Description                                                  |
|--------------------------------|--------------------------------------------------------------|
| `@marimo-team/frontend`         | Core React frontend application, UI components, state management |
| `@marimo-team/lsp`              | Language server proxy implemented with `tsup`                |
| `@marimo-team/marimo-api`       | Generated TypeScript API types from Python OpenAPI spec      |
| `@marimo-team/smart-cells`      | Parsing and processing logic for smart notebook cells        |
| `@marimo-team/llm-info`         | Metadata/configuration for Large Language Models             |

The main frontend package (`@marimo-team/frontend`) depends on workspace packages like `marimo-api`, `smart-cells`, and `llm-info` using workspace references to enable synchronized development.

### Workspace Dependency Diagram

```mermaid
graph TB
    root["Root package.json<br/>Monorepo workspace"]
    frontend["@marimo-team/frontend<br/>frontend/package.json"]
    lsp["@marimo-team/lsp<br/>packages/lsp/package.json"]
    openapi["@marimo-team/marimo-api<br/>packages/openapi/"]
    smart["@marimo-team/smart-cells<br/>packages/smart-cells/package.json"]
    llm["@marimo-team/llm-info<br/>packages/llm-info/package.json"]

    root --> frontend
    root --> lsp
    root --> openapi
    root --> smart
    root --> llm

    frontend -.->|"workspace:*"| openapi
    frontend -.->|"workspace:*"| smart
    frontend -.->|"workspace:*"| llm

    style frontend stroke-width:2px
    style root stroke-dasharray: 5 5
```

**Sources:** [package.json:1-23](), [frontend/package.json:1-166](), [pnpm-workspace.yaml:1-5](), [packages/lsp/package.json:1-15]()

### Build Tools and Configuration

- **pnpm**: Manages dependencies and workspaces (requires v10+).
- **Turbo**: Orchestrates monorepo tasks like build, test, and typecheck efficiently with caching and parallelism.
- **Vite**: Bundles the React/TypeScript frontend and serves as dev server.
- **oxlint/oxfmt**: Provides fast linting and formatting on frontend source code.
- **Vitest**: Frontend unit test framework integrated with the build.
- **Playwright**: For end-to-end browser testing.

The frontend build output is produced by Vite and copied into the Python package static folder (`marimo/_static/`) for backend serving.

**Sources:** [package.json:1-23](), [frontend/package.json:167-189](), [pnpm-lock.yaml:1-41]()

## Backend Build System

### Python Packaging with uv and uv_build

The Python backend uses `uv_build` as the PEP 517 build backend. This modern backend replaces setuptools for faster and more predictable builds including dependency resolution and reproducibility [pyproject.toml:1-3](). The `pyproject.toml` config specifies `uv_build` as the `[build-system]` backend.

#### Python Backend Wheel Build Flow

```mermaid
graph LR
    pyproject["pyproject.toml<br/>[build-system] section"]
    uv_build["uv_build Backend"]
    wheel["marimo Wheel File"]
    
    pyproject --> uv_build
    uv_build --> wheel
    
    wheel --> assets["Includes built frontend assets (marimo/_static/)"]
    wheel --> lsp_bin["Includes LSP server (marimo/_lsp/)"]
    wheel --> py_src["Includes Python backend source (marimo/*.py)"]
```

The resulting Python wheel includes:

- The Python backend source code under `marimo/`
- The frontend build assets bundled into `marimo/_static`
- The language server binaries under `marimo/_lsp`

This packaging strategy unifies frontend and backend into a single installer.

**Sources:** [pyproject.toml:1-3]()

### Python Dependency Management

Dependencies are declared in the `pyproject.toml`, structured into:

| Dependency Category  | Description | Examples |
|---------------------|-------------|----------|
| Core Dependencies    | Essential runtime dependencies | `starlette`, `uvicorn`, `jedi`, `markdown`, `narwhals` [pyproject.toml:12-59]() |
| Optional Dependency Groups | Feature-specific, opt-in dependencies | `sql` (duckdb, polars, sqlglot), `sandbox` (pyzmq, uv) [pyproject.toml:90-100]() |
| Development & Testing | Tools the developers use locally or in CI | `ruff`, `pytest`, `typos`, `opentelemetry` [pyproject.toml:133-174]() |

Using grouped optional dependencies allows users to install only needed features, supporting modular extensibility. For example, SQL support requires `duckdb`, `polars`, and `sqlglot`.

**Sources:** [pyproject.toml:12-100](), [pyproject.toml:133-174]()

### DependencyManager Utility for Runtime Checks

Located in `marimo/_dependencies/dependencies.py`, the `DependencyManager` is a Python utility class that implements runtime checks for presence and version constraints of dependencies, allowing conditional enabling of features depending on availability [marimo/_dependencies/dependencies.py:1-215](). 

Main aspects of the `Dependency` class include:

- Using `importlib.util.find_spec` to check if a package is installed [marimo/_dependencies/dependencies.py:25-37]()
- Performing Python package version checks with support for minimum and maximum bounds [marimo/_dependencies/dependencies.py:175-212]()
- Raising user-friendly errors if required packages are missing or incorrectly versioned [marimo/_dependencies/dependencies.py:66-101]()
- Handling subpackage import cache invalidation for inline installs

### Dependency Management Architecture Diagram

```mermaid
classDiagram
    class Dependency {
        +str pkg
        +str min_version
        +str max_version
        +bool has(bool quiet=False)
        +void require(str why)
        +str get_version()
    }
    class DependencyManager {
        +Dependency altair
        +Dependency pandas
        +Dependency polars
        +Dependency duckdb
        +Dependency sqlglot
    }
    DependencyManager --> Dependency : contains
```

This system underpins features that depend on optional Python packages dynamically, e.g., displaying SQL cells only if `duckdb` is installed.

**Sources:** [marimo/_dependencies/dependencies.py:1-215]()

## Integration of Frontend and Backend

The frontend React application is built by Vite, outputting static assets placed into the Python backend directory `marimo/_static`. The backend Python package serves these assets via the Starlette web framework.

The build coordination is managed by the `Makefile` with targets such as:

- `make fe` — builds the frontend using the `./scripts/buildfrontend.sh` shell script [Makefile:49-55]()
- The built assets are placed in `marimo/_static` for inclusion in the Python wheel
- The LSP package under `packages/lsp` is built separately using `tsup` and copied into `marimo/_lsp` [packages/lsp/package.json:1-10]()

### Local Development Server Startup Flow

```mermaid
flowchart LR
    Makefile["Makefile command: make dev"]
    frontend_dev["pnpm dev (Vite dev server)"]
    backend_dev["uv run marimo edit --no-token --headless --port 2718"]

    Makefile --> frontend_dev
    Makefile --> backend_dev

    frontend_dev -->|hot reload| Browser
    backend_dev -->|API/WebSocket| Browser
```

This development setup simultaneously runs:

- The backend marimo server with hot-reload and headless mode
- The frontend Vite dev server with hot module replacement

This enables an efficient full-stack development workflow with live updates.

**Sources:** [Makefile:61-67](), [frontend/package.json:167-189](), [packages/lsp/package.json:1-10]()

## Summary of Build System Components

| Component                    | Role                                                   | Location / Config                                     |
|-----------------------------|--------------------------------------------------------|-----------------------------------------------------|
| pnpm Workspaces             | Monorepo package/dependency management                 | `package.json`, `pnpm-workspace.yaml`               |
| Turbo                      | Build orchestration, caching, task running             | `package.json` scripts like `turbo build`           |
| Vite                       | Frontend bundler and dev server                         | `frontend/package.json`, `frontend/vite.config.mts` |
| uv (python)                | Python build backend and dependency resolution          | `[build-system]` section in `pyproject.toml`        |
| Makefile                   | Top-level development commands for build/test/dev       | `Makefile`                                           |
| DependencyManager          | Python runtime dependency verification utility           | `marimo/_dependencies/dependencies.py`              |
| Frontend packages          | React UI, parsing, LSP proxy                            | `frontend/`, `packages/lsp/`, `packages/smart-cells/`|
| Backend Python packages    | Core backend code, CLI, server, runtime                 | `marimo/`                                            |

---

This integrated monorepo architecture with modern build tooling and clear separation of concerns facilitates efficient full-stack development and packaging of the marimo reactive notebook system.

**Sources:**  
[pyproject.toml:1-113](), [package.json:1-23](), [frontend/package.json:1-166](), [pnpm-workspace.yaml:1-5](), [marimo/_dependencies/dependencies.py:1-215](), [Makefile:49-74](), [packages/lsp/package.json:1-15]()

---

# Page: Backend Core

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

# Page: Kernel and Runtime Execution

# Kernel and Runtime Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marimo/_ast/app.py](marimo/_ast/app.py)
- [marimo/_ast/cell.py](marimo/_ast/cell.py)
- [marimo/_ast/compiler.py](marimo/_ast/compiler.py)
- [marimo/_ast/sql_visitor.py](marimo/_ast/sql_visitor.py)
- [marimo/_ast/visitor.py](marimo/_ast/visitor.py)
- [marimo/_messaging/cell_output.py](marimo/_messaging/cell_output.py)
- [marimo/_messaging/console_output_worker.py](marimo/_messaging/console_output_worker.py)
- [marimo/_messaging/streams.py](marimo/_messaging/streams.py)
- [marimo/_messaging/types.py](marimo/_messaging/types.py)
- [marimo/_pyodide/pyodide_session.py](marimo/_pyodide/pyodide_session.py)
- [marimo/_pyodide/streams.py](marimo/_pyodide/streams.py)
- [marimo/_runtime/app/kernel_runner.py](marimo/_runtime/app/kernel_runner.py)
- [marimo/_runtime/app/script_runner.py](marimo/_runtime/app/script_runner.py)
- [marimo/_runtime/context/kernel_context.py](marimo/_runtime/context/kernel_context.py)
- [marimo/_runtime/context/script_context.py](marimo/_runtime/context/script_context.py)
- [marimo/_runtime/context/types.py](marimo/_runtime/context/types.py)
- [marimo/_runtime/handlers.py](marimo/_runtime/handlers.py)
- [marimo/_runtime/kernel_lifecycle.py](marimo/_runtime/kernel_lifecycle.py)
- [marimo/_runtime/redirect_streams.py](marimo/_runtime/redirect_streams.py)
- [marimo/_runtime/runner/cell_runner.py](marimo/_runtime/runner/cell_runner.py)
- [marimo/_runtime/runner/hook_context.py](marimo/_runtime/runner/hook_context.py)
- [marimo/_runtime/runner/hooks.py](marimo/_runtime/runner/hooks.py)
- [marimo/_runtime/runner/hooks_on_finish.py](marimo/_runtime/runner/hooks_on_finish.py)
- [marimo/_runtime/runner/hooks_post_execution.py](marimo/_runtime/runner/hooks_post_execution.py)
- [marimo/_runtime/runner/hooks_pre_execution.py](marimo/_runtime/runner/hooks_pre_execution.py)
- [marimo/_runtime/runner/hooks_preparation.py](marimo/_runtime/runner/hooks_preparation.py)
- [marimo/_runtime/runtime.py](marimo/_runtime/runtime.py)
- [marimo/_runtime/state.py](marimo/_runtime/state.py)
- [marimo/_runtime/win32_interrupt_handler.py](marimo/_runtime/win32_interrupt_handler.py)
- [marimo/_utils/asyncio_utils.py](marimo/_utils/asyncio_utils.py)
- [marimo/_utils/signals.py](marimo/_utils/signals.py)
- [tests/_ast/test_app.py](tests/_ast/test_app.py)
- [tests/_ast/test_compiler.py](tests/_ast/test_compiler.py)
- [tests/_ast/test_sql_visitor.py](tests/_ast/test_sql_visitor.py)
- [tests/_ast/test_visitor.py](tests/_ast/test_visitor.py)
- [tests/_messaging/test_cell_output.py](tests/_messaging/test_cell_output.py)
- [tests/_messaging/test_streams.py](tests/_messaging/test_streams.py)
- [tests/_messaging/test_types.py](tests/_messaging/test_types.py)
- [tests/_pyodide/test_pyodide_session.py](tests/_pyodide/test_pyodide_session.py)
- [tests/_pyodide/test_pyodide_streams.py](tests/_pyodide/test_pyodide_streams.py)
- [tests/_runtime/_helpers/session.py](tests/_runtime/_helpers/session.py)
- [tests/_runtime/runner/test_cancelled_cells.py](tests/_runtime/runner/test_cancelled_cells.py)
- [tests/_runtime/runner/test_cell_runner.py](tests/_runtime/runner/test_cell_runner.py)
- [tests/_runtime/runner/test_hooks.py](tests/_runtime/runner/test_hooks.py)
- [tests/_runtime/test_context.py](tests/_runtime/test_context.py)
- [tests/_runtime/test_dataflow.py](tests/_runtime/test_dataflow.py)
- [tests/_runtime/test_dataflow_cases.py](tests/_runtime/test_dataflow_cases.py)
- [tests/_runtime/test_interrupt_handlers.py](tests/_runtime/test_interrupt_handlers.py)
- [tests/_runtime/test_kernel_lifecycle.py](tests/_runtime/test_kernel_lifecycle.py)
- [tests/_runtime/test_redirect_streams.py](tests/_runtime/test_redirect_streams.py)
- [tests/_runtime/test_runtime.py](tests/_runtime/test_runtime.py)
- [tests/_runtime/test_state.py](tests/_runtime/test_state.py)
- [tests/_utils/test_asyncio_utils.py](tests/_utils/test_asyncio_utils.py)
- [tests/_utils/test_signals.py](tests/_utils/test_signals.py)
- [tests/conftest.py](tests/conftest.py)

</details>



This document provides a deep dive into the `Kernel` class, the centerpiece of marimo's reactive Python notebook execution model. It explains how the `Kernel` manages cell execution, maintains the reactive dependency graph with `DirectedGraph`, handles I/O stream redirection for per-cell output/input, and coordinates the `Runner` class to execute cells with pre/post execution hooks for extensibility and side effects.

---

## Kernel Class Overview

The `Kernel` class is defined in `marimo/_runtime/runtime.py` [marimo/_runtime/runtime.py:474-688](). It acts as the orchestrator of the notebook's reactive runtime environment. The kernel manages the notebook's global namespace, the reactive dependency graph, and the lifecycle of cells including incremental re-execution.

### Core State Entities Initialization

When instantiated, the kernel sets up several key state entities that it continuously maintains throughout its lifetime:

```mermaid
graph TB
  KernelInit["Kernel.__init__()"]

  subgraph "Core State Entities"
    Graph["self.graph: DirectedGraph"]
    ModuleRegistry["self.module_registry: ModuleRegistry"]
    CellMetadata["self.cell_metadata: dict[CellId_t, CellConfig]"]
    Globals["self.globals: dict[str, Any]"]
  end

  subgraph "I/O Streams & Messaging"
    Stdout["self.stdout: ThreadSafeStdout"]
    Stderr["self.stderr: ThreadSafeStderr"]
    Stdin["self.stdin: ThreadSafeStdin"]
    MsgStream["self.stream: Stream"]
  end

  KernelInit --> Graph
  KernelInit --> ModuleRegistry
  KernelInit --> CellMetadata
  KernelInit --> Globals
  KernelInit --> Stdout
  KernelInit --> Stderr
  KernelInit --> Stdin
  KernelInit --> MsgStream
```

- **`DirectedGraph (self.graph)`**: The reactive dependency graph tracks the relationships and dependencies between cells, variables, and other notebook entities.
- **`ModuleRegistry (self.module_registry)`**: Manages loaded modules for the session to support auto-reloading and package management.
- **`cell_metadata`**: Maintains cell configuration such as `disabled`, `hide_code`, and other UI-related flags (`CellConfig`).
- **`globals`**: The dictionary serving as the global namespace for cell execution, which holds variable states.
- **Thread-safe I/O stream wrappers (`stdout`, `stderr`, `stdin`)**: These ensure outputs and inputs are correctly handled and linked to the currently executing cell.
- **`stream`**: Abstraction for sending output and status notifications to clients.

---

### Kernel Attributes Summary

| Attribute               | Type                         | Purpose                                                                                 |
|------------------------|------------------------------|-----------------------------------------------------------------------------------------|
| `graph`                 | `DirectedGraph`              | Tracks dependencies between cells and variables for reactive execution.                 |
| `module_registry`       | `ModuleRegistry`             | Tracks imported Python modules aiding in hot-reload and sandboxing.                     |
| `cell_metadata`         | `dict[CellId_t, CellConfig]`| Stores configuration and state for each cell.                                          |
| `globals`               | `dict[str, Any]`             | Execution global namespace dictionary for Python cells.                                 |
| `execution_type`        | `ExecutionType`              | Controls execution strictness (e.g., `"relaxed"` or `"strict"` modes).                  |
| `reactive_execution_mode` | `OnCellChangeType`          | Whether dependent cells rerun automatically (`"autorun"`) or lazily (`"lazy"`).        |

Sources: `[marimo/_runtime/runtime.py:509-646]()`, `[marimo/_ast/cell.py:35-85]()`


---

## Dependency Graph Management with `DirectedGraph`

The kernel leverages a reactive dependency graph implemented in the `DirectedGraph` class which models dependencies between cells and variables.

### Cell Static Analysis and Integration into the Graph

When code is introduced or changed in cells, it is first **statically analyzed** to extract:

- Variable/function/class definitions (`defs`)
- Variable references (`refs`)

This parsing and analysis flow is:

```mermaid
graph LR
  Code["Raw Cell Code"]
  Compile["compile_cell() → AST (ast.Module)"]
  StaticAnalysis["ScopedVisitor → Extract defs & refs"]
  GraphUpdate["DirectedGraph.register_cell()"]
  UpdateEdges["Compute dependency edges (parents, children)"]
  Validation["check_for_errors() and lint validation"]

  Code --> Compile --> StaticAnalysis --> GraphUpdate --> UpdateEdges --> Validation
```

- Code is compiled and parsed into an AST with meta information.
- `ScopedVisitor` traverses the AST to determine variable definitions and usages.
- The graph updates its nodes and edges representing cells and variable dependencies.
- Validation detects cycles or conflicting definitions preventing runtime errors.

This dependency graph enables efficient incremental re-execution of only affected cells when inputs change.

Sources: `[marimo/_ast/compiler.py:231-332]()`, `[marimo/_runtime/dataflow.py:122-268]()`, `[marimo/_ast/visitor.py:180-220]()`, `[marimo/_lint/validate_graph.py:15-40]()`


### DirectedGraph Internals

`DirectedGraph` keeps core mappings to efficiently track dependencies:

| Attribute      | Description                                                    | Location                      |
|----------------|----------------------------------------------------------------|------------------------------|
| `children`     | Maps from a cell ID to the set of *dependent* cells (those depending on it). | `[marimo/_runtime/dataflow.py:52-53]()` |
| `parents`      | Maps from a cell ID to the set of cells it depends on.          | `[marimo/_runtime/dataflow.py:55-56]()` |
| `definitions`  | Maps variables to the cell that defines them.                  | `[marimo/_runtime/dataflow.py:58-59]()` |

These data structures enable efficient stale detection and topological sorting during execution.

Sources: `[marimo/_runtime/dataflow.py:52-59]()`


---

## Execution Orchestration via Runner

Actual execution of code cells is managed by a `Runner` instance located in `marimo/_runtime/runner/cell_runner.py` [marimo/_runtime/runner/cell_runner.py:141-429]().

### Runner Responsibilities

- Takes a set of root cells to run (updated or stale).
- Obtains the dependency graph snapshot.
- Determines an execution order respecting dependencies.
- Executes cells sequentially.
- Emits pre-execution and post-execution hooks for extensibility.

The runner coordinates the execution lifecycle, catching exceptions and updating runtime state.

### Runner Execution Flow with Hooks

```mermaid
sequenceDiagram
    participant Kernel as Kernel
    participant Runner as Runner
    participant Hooks as NotebookCellHooks
    participant Executor as cell_runner.run_cell

    Kernel->>Runner: Instantiate with roots, graph, globals, hooks
    Runner->>Runner: Topological sort cells to run
    Runner->>Hooks: PREPARE hooks

    loop For each cell in ordered run list
        Runner->>Hooks: PRE_EXECUTION (cell)
        Runner->>Executor: run_cell(cell)
        Executor-->>Runner: RunResult (output, exception)
        Runner->>Hooks: POST_EXECUTION (cell, RunResult)
    end

    Runner->>Hooks: ON_FINISH hooks
```

Key features:

- Uses a `SequentialScheduler` to manage ordered cell execution.
- Supports hook priorities and multiple lifecycle callbacks.
- Maintains exception state to decide continuation or cancellation of subsequent cells.

Sources: `[marimo/_runtime/runner/cell_runner.py:141-429]()`, `[marimo/_runtime/runner/hooks.py:20-100]()`


### Post-Execution Hooks

The runner triggers post-execution hooks such as:

- `_set_imported_defs`: Updates import workspace for import-only cells.
- `_set_status_idle`: Sets cells back to an `"idle"` runtime state.
- `_set_run_result_status`: Marks the cell with `success`, `exception`, `cancelled`, or `interrupted`.
- `_broadcast_variables`: Broadcasts the new variable values to the frontend UI.
- `_broadcast_datasets`: Signals datasets for live data explorer updates.
- `_broadcast_data_source_connection`: Notifies active SQL data sources or engines.

These hooks facilitate side effects vital for UI updates and notebook state consistency.

Sources: `[marimo/_runtime/runner/hooks_post_execution.py:60-230]()`


---

## I/O Stream Management and Redirection

The kernel manages standard I/O streams associated with cell execution using thread-safe stream wrappers and redirectors.

### I/O Stream Architecture

```mermaid
graph TD

  subgraph "Kernel I/O Entities"
    ThreadSafeStdout["ThreadSafeStdout"]
    ThreadSafeStderr["ThreadSafeStderr"]
    ThreadSafeStdin["ThreadSafeStdin"]
  end

  subgraph "Stream Redirection"
    RedirectStreams["redirect_streams(cell_id) context manager"]
  end

  subgraph "Messaging Layer"
    Stream["Stream: ThreadSafeStream"]
    WebSocket["QueuePipe / WebSocket"]
  end

  RedirectStreams --> ThreadSafeStdout
  RedirectStreams --> ThreadSafeStderr
  ThreadSafeStdout --> Stream
  ThreadSafeStderr --> Stream
  Stream --> WebSocket
```

- When the kernel executes a cell, it uses the `redirect_streams` context manager to temporarily attach I/O streams tagged with the cell ID.
- `ThreadSafeStdout` and `ThreadSafeStderr` buffers and wraps output so that messages can be correctly attributed to the running cell.
- The `Stream` abstraction sends output messages to clients through queues or WebSocket pipes.
- Similarly, `ThreadSafeStdin` captures input requests from the frontend to the running code.

This system ensures correct routing of input and output in concurrent or asynchronous execution scenarios.

Sources: `[marimo/_runtime/redirect_streams.py:21-60]()`, `[marimo/_messaging/streams.py:80-160]()`, `[marimo/_messaging/cell_output.py:49-55]()`, `[marimo/_runtime/runtime.py:781-826]()`


---

## Reactive Execution Triggers and Update Propagation

### UI Element Updates and Reactive Execution

Reactive execution is triggered by user interactions with UI elements or state changes.

When a UI element is updated, the following sequence happens:

```mermaid
sequenceDiagram
    participant Frontend as FE
    participant Kernel as K
    participant Graph as G
    participant Runner as R
    
    FE->>K: Send UpdateUIElementCommand(element_id, new_value)
    K->>Globals: Update corresponding UIElement value in globals
    K->>G: Mark defining and dependent cells stale (graph.set_stale())
    alt reactive_execution_mode == "autorun"
      K->>R: Schedule run of stale dependent cells
      R->>...: Cells execute reactively
    else reactive_execution_mode == "lazy"
      Note right of K: Stale cells remain unexecuted until manually run
    end
```

- The kernel updates the UI element's value in the global namespace.
- The dependency graph marks affected cells as stale.
- If the mode is `"autorun"`, dependent cells are scheduled for immediate re-execution.

Sources: `[marimo/_runtime/runtime.py:1594-1685]()`, `[marimo/_runtime/dataflow.py:358-474]()`

---

### State Updates and Dependency Tracking

The `State` class manages reactive variable state changes. When a state variable changes:

- The `Kernel` is signaled about the dirty variable.
- Dependent cells in the dependency graph are marked as stale.
- Based on execution mode, these cells are either automatically run or scheduled for later execution.

This enables fine-grained reactive programming and efficient incremental computation in marimo notebooks.

Sources: `[marimo/_runtime/state.py:20-80]()`


---

## Summary of Key Classes and Functions

| Name                                   | Location                               | Description                                                    |
|---------------------------------------|--------------------------------------|----------------------------------------------------------------|
| `Kernel`                              | `marimo/_runtime/runtime.py`          | Main orchestrator managing runtime state, graph, I/O, execution. |
| `DirectedGraph.register_cell`         | `marimo/_runtime/dataflow.py`         | Updates dependency graph with static cell analysis info.         |
| `Runner`                             | `marimo/_runtime/runner/cell_runner.py` | Manages ordered execution of cells and triggers lifecycle hooks. |
| `cell_runner.run_cell`                 | `marimo/_runtime/runner/cell_runner.py` | Runs a compiled cell in the kernel context.                      |
| `compile_cell`                        | `marimo/_ast/compiler.py`              | Compiles source code string to AST and prepares cell metadata.  |
| `redirect_streams`                    | `marimo/_runtime/redirect_streams.py` | Context manager that redirects stdout/stderr for correct attribution. |

---

This architecture enables marimo to implement a reactive Python notebook system that compiles and executes cell code on demand, tracks dependencies through a graph, updates dependents on change, and provides guaranteed correct routing of I/O streams with fine control over execution lifecycle through extensible hooks.

---

## References and Sources

- Kernel core and orchestration: `[marimo/_runtime/runtime.py:474-688, 781-826, 1210-1330, 1594-1685]()`
- Dependency graph and dataflow: `[marimo/_runtime/dataflow.py:50-70, 122-268, 358-474]()`
- Runner and execution hooks: `[marimo/_runtime/runner/cell_runner.py:106-292, 141-429]()`, `[marimo/_runtime/runner/hooks_post_execution.py:60-230]()`, `[marimo/_runtime/runner/hooks.py:20-100]()`
- AST compilation and analysis: `[marimo/_ast/compiler.py:230-332]()`, `[marimo/_ast/visitor.py:180-220]()`
- I/O stream redirection and messaging: `[marimo/_runtime/redirect_streams.py:21-60]()`, `[marimo/_messaging/streams.py:80-160]()`, `[marimo/_messaging/cell_output.py:49-55]()`
- Reactive state tracking: `[marimo/_runtime/state.py:20-80]()`

---

# End of 2.1 Kernel and Runtime Execution

---

# Page: App and Cell Model

# App and Cell Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/deploying/deploying_slurm.md](docs/guides/deploying/deploying_slurm.md)
- [examples/slurm/README.md](examples/slurm/README.md)
- [examples/slurm/run_marimo.sh](examples/slurm/run_marimo.sh)
- [examples/slurm/submit_notebook.py](examples/slurm/submit_notebook.py)
- [marimo/_ast/app_config.py](marimo/_ast/app_config.py)
- [marimo/_ast/cell_manager.py](marimo/_ast/cell_manager.py)
- [marimo/_ast/codegen.py](marimo/_ast/codegen.py)
- [marimo/_ast/load.py](marimo/_ast/load.py)
- [marimo/_ast/parse.py](marimo/_ast/parse.py)
- [marimo/_ast/toplevel.py](marimo/_ast/toplevel.py)
- [marimo/_convert/markdown/to_ir.py](marimo/_convert/markdown/to_ir.py)
- [marimo/_lint/rules/formatting/empty_cells.py](marimo/_lint/rules/formatting/empty_cells.py)
- [marimo/_lint/rules/runtime/reusable_definition_order.py](marimo/_lint/rules/runtime/reusable_definition_order.py)
- [marimo/_messaging/notebook/document.py](marimo/_messaging/notebook/document.py)
- [marimo/_output/formatters/flax_formatters.py](marimo/_output/formatters/flax_formatters.py)
- [marimo/_runtime/dataflow/__init__.py](marimo/_runtime/dataflow/__init__.py)
- [marimo/_schemas/serialization.py](marimo/_schemas/serialization.py)
- [marimo/_server/api/endpoints/editing.py](marimo/_server/api/endpoints/editing.py)
- [marimo/_session/file_change_handler.py](marimo/_session/file_change_handler.py)
- [marimo/_session/notebook/file_manager.py](marimo/_session/notebook/file_manager.py)
- [marimo/_session/notebook/serializer.py](marimo/_session/notebook/serializer.py)
- [marimo/_utils/formatter.py](marimo/_utils/formatter.py)
- [tests/_ast/codegen_data/test_generate_filecontents_toplevel.py](tests/_ast/codegen_data/test_generate_filecontents_toplevel.py)
- [tests/_ast/codegen_data/test_stacked_decorators_toplevel.py](tests/_ast/codegen_data/test_stacked_decorators_toplevel.py)
- [tests/_ast/test_cell_manager.py](tests/_ast/test_cell_manager.py)
- [tests/_ast/test_codegen.py](tests/_ast/test_codegen.py)
- [tests/_ast/test_load.py](tests/_ast/test_load.py)
- [tests/_ast/test_parse.py](tests/_ast/test_parse.py)
- [tests/_ast/test_pytest_toplevel.py](tests/_ast/test_pytest_toplevel.py)
- [tests/_ast/test_toplevel.py](tests/_ast/test_toplevel.py)
- [tests/_code_mode/test_staleness.py](tests/_code_mode/test_staleness.py)
- [tests/_convert/markdown/test_markdown_conversion.py](tests/_convert/markdown/test_markdown_conversion.py)
- [tests/_lint/test_files/markdown_dedent.py](tests/_lint/test_files/markdown_dedent.py)
- [tests/_lint/test_markdown_dedent.py](tests/_lint/test_markdown_dedent.py)
- [tests/_messaging/notebook/test_document.py](tests/_messaging/notebook/test_document.py)
- [tests/_save/test_extensionless_script.py](tests/_save/test_extensionless_script.py)
- [tests/_server/api/endpoints/test_editing.py](tests/_server/api/endpoints/test_editing.py)
- [tests/_server/test_file_manager.py](tests/_server/test_file_manager.py)
- [tests/_session/notebook/test_serializer.py](tests/_session/notebook/test_serializer.py)
- [tests/_session/test_file_change_handler.py](tests/_session/test_file_change_handler.py)
- [tests/_utils/test_formatter.py](tests/_utils/test_formatter.py)

</details>





**Purpose**: This document describes marimo's internal application and cell model, covering how notebooks are represented as `InternalApp` and `App` objects, how individual cells are compiled from Python code into executable units (`CellImpl`), and how the notebook is serialized to the `NotebookSerializationV1` schema.

**Scope**: This page focuses on the static structure, compilation, and serialization of marimo applications. For information about runtime execution and the dataflow graph, see [Kernel and Runtime Execution](./2.1).

---

## InternalApp and App Architecture

The `App` class is the public-facing container for a marimo notebook, while `InternalApp` provides an internal interface for the kernel and compiler to interact with the notebook's state without exposing internal-only methods to users.

### Core Components and Entities

The following diagram bridges the conceptual "Notebook" to the specific classes used in the codebase.

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Notebook["Notebook File"]
        CellNode["Notebook Cell"]
        GlobalConfig["App Configuration"]
    end

    subgraph "Code_Entity_Space"
        App["App<br/>(marimo/_ast/app.py)"]
        InternalApp["InternalApp<br/>(marimo/_ast/app.py)"]
        CellManager["CellManager<br/>(marimo/_ast/cell_manager.py)"]
        CellImpl["CellImpl<br/>(marimo/_ast/cell.py)"]
        AppConfig["_AppConfig<br/>(marimo/_ast/app_config.py)"]
    end

    Notebook -.->|"represented by"| App
    CellNode -.->|"implemented as"| CellImpl
    GlobalConfig -.->|"stored in"| AppConfig

    App -->|"_cell_manager"| CellManager
    App -->|"_config"| AppConfig
    InternalApp -->|"_app"| App
    CellManager -->|"_cell_data"| CellDataMap["dict[CellId_t, CellData]"]
    CellDataMap -->|"cell"| CellImpl
```

**Description**:
- `App` holds the notebook state via `CellManager` which manages all registered cells [marimo/_ast/app.py:223-273]().
- `InternalApp` wraps `App` to provide internal execution helpers [marimo/_ast/app.py:1008-1015]().
- `CellManager` controls cell storage, registration, and naming queries [marimo/_ast/cell_manager.py:48-73]().
- `CellImpl` represents a compiled executable cell unit [marimo/_ast/cell.py:155-199]().
- `_AppConfig` stores global app configurations [marimo/_ast/app_config.py]().

**Sources**: [marimo/_ast/app.py:223-273](), [marimo/_ast/app.py:1008-1015](), [marimo/_ast/cell_manager.py:48-73](), [marimo/_ast/cell.py:155-199]()

### Cell Registration and Lifecycle

The `App` class exposes decorator methods to register cells in a marimo notebook. These decorators compile Python functions or code blocks into reactive cells.

| Decorator | Internal Function | Role |
|-----------|-------------------|------|
| `@app.cell` | `cell_decorator` | Compiles function bodies into reactive cells. Main registration path [marimo/_ast/app.py:315-477](). |
| `@app.function` | `function_decorator` | Registers a top-level function cell (non-reactive) [marimo/_ast/app.py:480-492](). |
| `@app.class_definition` | `class_decorator` | Registers a top-level class definition cell [marimo/_ast/app.py:494-506](). |

These decorators manage internal bookkeeping like assigning unique `CellId_t` identifiers, associating configuration flags, and linking cells to the app's `CellManager`.

**Sources**: [marimo/_ast/app.py:315-477](), [marimo/_ast/app.py:480-506](), [marimo/_ast/cell_manager.py:100-175]()

---

## CellImpl: The Compiled Cell Model

`CellImpl` is the core data structure representing a compiled marimo cell, holding all metadata and bytecode needed for execution and incremental dataflow tracking [marimo/_ast/cell.py:155-199]().

### CellImpl Structure

```mermaid
classDiagram
    class CellImpl {
        +CellId_t cell_id
        +str code
        +ast.Module mod
        +set~Name~ defs
        +set~Name~ refs
        +dict~Name,SQLRef~ sql_refs
        +dict~Name,list~VariableData~~ variable_data
        +CodeType body
        +CodeType last_expr
        +Language language
        +CellConfig config
        +RuntimeState _status
        +CellStaleState _stale
    }
    
    class CellConfig {
        +int column
        +bool disabled
        +bool hide_code
        +bool expand_output
    }
    
    class VariableData {
        +str kind
        +set~Name~ required_refs
        +set~Name~ unbounded_refs
        +ImportData import_data
    }
    
    CellImpl --> CellConfig
    CellImpl --> VariableData
```

**Explanation of key fields**:
- `code`: Raw source code string of the cell [marimo/_ast/cell.py:158]().
- `mod`: Parsed AST module of the cell [marimo/_ast/cell.py:159]().
- `defs`: Names defined by this cell [marimo/_ast/cell.py:160]().
- `refs`: Names referenced by this cell that must exist elsewhere [marimo/_ast/cell.py:161]().
- `sql_refs`: Special SQL-related references (tables, schemas) [marimo/_ast/cell.py:163]().
- `variable_data`: Metadata per variable (required references, import info) [marimo/_ast/cell.py:168]().
- `body` and `last_expr`: Compiled Python bytecode objects; `body` excludes final expression, `last_expr` holds the final expression to produce cell output reactively [marimo/_ast/cell.py:170-171]().
- `language`: Language of the cell source (`python` or `sql`) [marimo/_ast/cell.py:173]().
- `config`: Configuration like disabled status, column number, or hidden code flag, expansion of output [marimo/_ast/cell.py:188-191]().
- `_status` and `_stale`: Track runtime evaluation state and staleness for reactive recalculation [marimo/_ast/cell.py:194-199]().

### Runtime and Stale State Enums

| RuntimeState            | Description                                   |
|------------------------|-----------------------------------------------|
| `idle`                 | Cell has run with latest inputs; output ready [marimo/_ast/cell.py:93]()  |
| `queued`               | Cell is scheduled to run [marimo/_ast/cell.py:94]()             |
| `running`              | Cell is currently executing [marimo/_ast/cell.py:95]()          |
| `disabled-transitively`| Skipped due to parent cell disabled [marimo/_ast/cell.py:96]()  |

| CellStaleState         | Description                                   |
|-----------------------|-----------------------------------------------|
| `unknown`             | Staleness unknown; initial or reset state [marimo/_ast/cell.py:197]() |
| `fresh`               | Cell is fresh (up-to-date) [marimo/_ast/cell.py:198]()           |
| `stale`               | Cell needs re-execution [marimo/_ast/cell.py:199]()             |

**Sources**: [marimo/_ast/cell.py:35-88](), [marimo/_ast/cell.py:90-126](), [marimo/_ast/cell.py:155-199]()

---

## Cell Compilation Pipeline

marimo compiles a cell's Python source into executable bytecode and analyzes its AST for dependency extraction and reactive dataflow.

### Compilation Flow

```mermaid
sequenceDiagram
    participant Source as "Source_Code"
    participant Parser as "ast_parse"
    participant Visitor as "ScopedVisitor"
    participant Compiler as "compile_cell"
    participant CellImpl as "CellImpl_Instance"

    Source->>Parser: Parse source to AST module
    Parser-->>Compiler: AST Module
    Compiler->>Visitor: Analyze AST for defs, refs, variable_data
    Visitor-->>Compiler: Variable info extracted
    Compiler->>Compiler: Split AST into body and last_expr
    Compiler->>Compiler: Compile to bytecode objects
    Compiler-->>CellImpl: Create CellImpl with compiled code and metadata
```

**Key implementation details**:
- Raw Python source is parsed using `ast_parse()` [marimo/_ast/parse.py:46-55]().
- `ScopedVisitor` walks the AST to identify defined and referenced variables plus special metadata [marimo/_ast/visitor.py:175-203]().
- The AST is split so that the trailing expression is compiled separately into `last_expr`, enabling reactive outputs [marimo/_ast/compiler.py:231-359]().
- A `CellImpl` instance is created embedding this compiled information, cell config, and metadata [marimo/_ast/cell.py:155-199]().

**Sources**: [marimo/_ast/compiler.py:231-359](), [marimo/_ast/compiler.py:367-426](), [marimo/_ast/visitor.py:175-203](), [marimo/_ast/parse.py:46-55]()

### Code Splitting for Last Expression

marimo treats the trailing expression in a cell specially:
- If the last statement is an `Expr` node, it becomes `last_expr` to produce cell output reactively.
- If the cell code ends with a semicolon (`;`), `last_expr` is suppressed to avoid output [marimo/_ast/compiler.py:89-117]().
- The rest of the code forms the `body`, which contains statements without trailing expression.

**Sources**: [marimo/_ast/compiler.py:83-117](), [marimo/_ast/compiler.py:367-426]()

---

## Notebook Serialization and Schema

marimo notebooks are serialized in a structured schema capturing all cells, configs, and app instantiation data.

### NotebookV1 Format

The primary serialization schema is defined by `NotebookSerializationV1`:
- `Header`: Global notebook docstring and metadata [marimo/_schemas/serialization.py]().
- `CellDef`: Each cell's source `code`, `name`, and `CellConfig` [marimo/_schemas/serialization.py]().
- `AppInstantiation`: Code snippet or data to instantiate and configure the app instance [marimo/_schemas/serialization.py]().

These data structures form the internal representation of marimo notebooks saved as `.py` or `.md` with metadata.

**Sources**: [marimo/_schemas/serialization.py](), [marimo/_ast/app.py:60-65]()

### Codegen: Converting InternalApp to Python Source

marimo provides a code generator in `marimo/_ast/codegen.py` to convert an `InternalApp` into a pure Python script representation suitable for saving or exporting.

```mermaid
graph TD
    InternalApp["InternalApp"]
    Codegen["codegen.py"]
    PyFile["Pure_Python_File"]

    InternalApp -->|"1. extract_header"| Codegen
    InternalApp -->|"2. format_cells"| Codegen
    InternalApp -->|"3. build_setup_section"| Codegen
    Codegen -->|"concatenate strings"| PyFile
```

- **Header Generation**: Extract notebook-level docstring/comments, `__generated_with__` version tag, and import of marimo as `mo` [marimo/_ast/codegen.py:333-350]().
- **Cell Formatting**: Each cell is emitted as a decorated function, e.g., `@app.cell` with relevant configuration [marimo/_ast/codegen.py:254-314]().
- **Setup Section**: If a special `setup` cell exists, it is emitted first using context manager syntax [marimo/_ast/codegen.py:228-252]().

This approach ensures notebooks are stored as pure Python, maintaining both the reactive notebook logic and code readability.

**Sources**: [marimo/_ast/codegen.py:48-66](), [marimo/_ast/codegen.py:228-252](), [marimo/_ast/codegen.py:254-314](), [marimo/_ast/codegen.py:333-491]()

---

## Cell Lifecycle and State Management

Cells undergo state transitions managed by the kernel and are tracked by the `CellManager`.

### Cell Update and Deletion Process

When code in a cell is changed or a cell is deleted:
1. **Compilation**: New code is compiled into a new `CellImpl` instance via `compile_cell()` [marimo/_ast/compiler.py:231-359]().
2. **Registration/Update**: `CellManager` updates its internal cell mapping and metadata [marimo/_ast/cell_manager.py:140-155]().
3. **Graph Rebuilding**: The dependency graph (`DirectedGraph`) in the runtime is rebuilt to reflect new cell dependencies [marimo/_runtime/runtime.py]() (not detailed here).
4. **Variable Cleanup**: Variables from deleted cells are cleaned from the runtime global context [marimo/_runtime/runtime.py]().

This ensures notebook cells remain consistent with user code changes and reactive updates flow properly.

**Sources**: [marimo/_ast/cell_manager.py:140-155](), [marimo/_ast/compiler.py:231-359](), [marimo/_ast/cell.py:90-126]()

---

## Summary Diagram: Natural Language to Code Entity Mapping

```mermaid
graph LR
    NotebookFile["Notebook_File"] -->|Contains| Cells["Notebook_Cells"]
    NotebookFile -->|Has| Metadata["App_Metadata"]

    Cells -->|Compiled by| compile_cell["compile_cell"]
    compile_cell --> CellImplInstance["CellImpl_Instance"]
    CellImplInstance -->|Tracked in| CellManagerInstance["CellManager"]
    CellManagerInstance -->|Used by| InternalAppInstance["InternalApp"]

    Metadata -->|Stored in| AppConfigInstance["_AppConfig"]
    InternalAppInstance -->|Wraps| AppPublic["App"]

    InternalAppInstance -->|Serialized to| NotebookV1Schema["NotebookSerializationV1"]
    InternalAppInstance -->|Codegen| CodegenModule["codegen.py"]
    CodegenModule -->|Outputs| PythonFile["Pure_Python_Script"]
```

This diagram summarizes the conceptual mapping from source notebook files and cells to their compiled and managed forms inside the marimo backend core.

**Sources**: [marimo/_ast/app.py:223-273](), [marimo/_ast/cell.py:155-199](), [marimo/_ast/compiler.py:231-359](), [marimo/_ast/cell_manager.py:48-73](), [marimo/_ast/codegen.py:48-66]()

---

# Page: AST Analysis and Dependency Graph

# AST Analysis and Dependency Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marimo/_ast/app.py](marimo/_ast/app.py)
- [marimo/_ast/cell.py](marimo/_ast/cell.py)
- [marimo/_ast/compiler.py](marimo/_ast/compiler.py)
- [marimo/_ast/sql_visitor.py](marimo/_ast/sql_visitor.py)
- [marimo/_ast/transformers.py](marimo/_ast/transformers.py)
- [marimo/_ast/visitor.py](marimo/_ast/visitor.py)
- [marimo/_convert/ipynb/to_ir.py](marimo/_convert/ipynb/to_ir.py)
- [marimo/_lint/rules/formatting/markdown_dedent.py](marimo/_lint/rules/formatting/markdown_dedent.py)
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
- [tests/_ast/test_transformers.py](tests/_ast/test_transformers.py)
- [tests/_ast/test_visitor.py](tests/_ast/test_visitor.py)
- [tests/_convert/ipynb/snapshots/converted_comments_preservation.py.txt](tests/_convert/ipynb/snapshots/converted_comments_preservation.py.txt)
- [tests/_convert/ipynb/snapshots/converted_hides_markdown_cells.py.txt](tests/_convert/ipynb/snapshots/converted_hides_markdown_cells.py.txt)
- [tests/_convert/ipynb/snapshots/converted_pip_commands.py.txt](tests/_convert/ipynb/snapshots/converted_pip_commands.py.txt)
- [tests/_convert/ipynb/test_ipynb_to_ir.py](tests/_convert/ipynb/test_ipynb_to_ir.py)
- [tests/_convert/snapshots/pypercent_format.py.txt](tests/_convert/snapshots/pypercent_format.py.txt)
- [tests/_convert/snapshots/pypercent_markdown_only.py.txt](tests/_convert/snapshots/pypercent_markdown_only.py.txt)
- [tests/_pyodide/test_pyodide_session.py](tests/_pyodide/test_pyodide_session.py)
- [tests/_runtime/test_context.py](tests/_runtime/test_context.py)
- [tests/_runtime/test_dataflow.py](tests/_runtime/test_dataflow.py)
- [tests/_runtime/test_dataflow_cases.py](tests/_runtime/test_dataflow_cases.py)
- [tests/_runtime/test_runtime.py](tests/_runtime/test_runtime.py)
- [tests/_save/test_cache_invalidation.py](tests/_save/test_cache_invalidation.py)
- [tests/_utils/test_asyncio_utils.py](tests/_utils/test_asyncio_utils.py)
- [tests/conftest.py](tests/conftest.py)

</details>



This document explains how marimo performs static analysis on Python code and embedded SQL queries inside notebook cells. It details the use of the `ScopedVisitor` and `SQLVisitor` classes to extract variable definitions (`defs`), references (`refs`), and SQL dependencies. It further describes how this static information feeds into the construction and maintenance of the central reactive dependency graph (`DirectedGraph`), supporting marimo’s reactive execution model.

The chapter covers internals and data flow from raw source code through AST parsing and visitor analysis to building cell metadata (`CellImpl`) and integrating it into the graph for dependency tracking.

---

## AST Analysis Pipeline

The AST analysis pipeline transforms raw cell source into a detailed metadata object describing variable defs, refs, and SQL relations. This metadata is then registered to update the reactive dependency graph, allowing marimo to reason about execution order and dependencies between notebook cells.

```mermaid
graph TD
    Code["Raw Cell Source Code"]
    Parse["ast_parse() from marimo/_ast/app.py"]
    Visitor["ScopedVisitor + SQLVisitor (marimo/_ast/visitor.py, sql_visitor.py)"]
    Extract["Extract def/ref metadata + SQL deps"]
    Mangle["_if_local_then_mangle() (marimo/_ast/variables.py)"]
    Impl["CellImpl dataclass (marimo/_ast/cell.py)"]
    GraphReg["DirectedGraph.register_cell() (runtime/dataflow.py)"]
    Edges["Build dependency edges"]
    Validate["check_for_errors() (runtime/runtime.py)"]
    Sort["topological_sort()"]
    
    Code --> Parse --> Visitor --> Extract --> Mangle --> Impl --> GraphReg --> Edges --> Validate --> Sort
```

**Diagram: Static Analysis and Graph Construction Pipeline**

- **Parsing:** Source code is parsed to Python AST with `ast_parse()`, supporting Python top-level await syntax.
- **Visiting:** 
  - `ScopedVisitor` walks the Python AST to collect visible variable definitions (`defs`), references (`refs`), and detailed variable metadata.
  - `SQLVisitor` extracts embedded SQL queries from `.execute()` and `.sql()` calls.
- **Metadata Extraction:** The sets of defs, refs, SQL refs, temporaries, and variable data are collected.
- **Name Mangling:** Variables prefixed by a single underscore `_` are mangled locally with a unique cell ID to isolate them.
- **CellImpl:** An immutable object encapsulating all analysis results for the cell.
- **Graph Registration:** The cell’s defs and refs update the `DirectedGraph` to reflect dependency edges.
- **Validation and Sorting:** The graph is verified for cycles and multiple definitions, then topologically sorted for execution order.

Sources: [marimo/_ast/app.py:39-39](), [marimo/_ast/visitor.py:1-1242](), [marimo/_ast/sql_visitor.py:30-74](), [marimo/_ast/cell.py:170-196](), [marimo/_ast/variables.py:31-35](), [marimo/_runtime/runtime.py:40-40]()

---

## ScopedVisitor: Python Variable Extraction

`ScopedVisitor` (defined in `marimo/_ast/visitor.py`) is the core class used for static analysis of Python code within a cell to collect the following:

- **Defs** — names of variables defined at global (top-level) scope in the cell.
- **Refs** — names of variables referenced but not defined locally.
- **VariableData** — rich metadata per variable: kind (function, class, import, etc), required refs for closures, annotation data, and import info.
- **Scopes** — manages nested lexically scoped blocks (modules, functions, classes).
- **Local Name Mangling Identifier** — a unique string used for mangling cell-local variables to avoid cross-cell leakage.

### Key Class Attributes

```mermaid
classDiagram
    class ScopedVisitor {
        +id: str
        +blocks: list~Block~
        +ref_stack: list~set~Name~~
        +_refs: dict~Name, list~RefData~~
        +defs: set~Name~
        +refs: set~Name~
        +variable_data: dict~Name, list~VariableData~~
        +visit(node: ast.AST)
        +_define(node, name, VariableData)
        +_add_ref(node, name)
    }
    
    class Block {
        +defs: set~Name~
        +global_names: set~Name~
        +variable_data: dict~Name, list~VariableData~~
        +scope_kind: LexicalScope
    }
    
    class VariableData {
        +kind: str
        +required_refs: set~Name~
        +unbounded_refs: set~Name~
        +annotation_data: AnnotationData | None
        +import_data: ImportData | None
        +sql_ref: SQLRef | None
    }
    
    ScopedVisitor --> Block
    ScopedVisitor --> VariableData
```

**Diagram: ScopedVisitor and Related Metadata Classes**

- **`block_stack`** implements lexical scoping, pushing and popping `Block` instances as scope nesting changes.
- **`ref_stack`** keeps track of unresolved references in each nested scope.
- **`_refs`** maps referenced names to `RefData` capturing visibility and usage contexts.
- **`id`** is a unique ID (UUID-based string) used to mangle cell-local variables starting with `_`.
- **`defs`** and **`refs`** are the finalized global definitions and references for the cell.
- **`variable_data`** holds detailed metadata about each variable, including if it's a function, import, or SQL-related.

### Scoping and Reference Mechanics

- The outermost `Block` in `block_stack` represents the module (cell) scope.
- Variables declared there become cell-wide global defs.
- Inner blocks represent functions, classes, or comprehensions. Variables declared there are local and generally not part of the cell's global `defs`.
- Functions, methods, and classes delay their reference binding to call time; their closure refs are computed with `get_closure_refs()`.
- Imports are recorded specially to differentiate between import types and symbols.
- Attributes `annotation_data` capture typing annotations while traversing.

Sources: [marimo/_ast/visitor.py:41-120](), [marimo/_ast/visitor.py:122-168](), [marimo/_ast/visitor.py:172-210]()

---

## SQL Dependency Analysis

Marimo allows embedding SQL inside Python cells, typically with `.execute()` or `.sql()` calls on database connection objects. For this, it uses `SQLVisitor` (in `marimo/_ast/sql_visitor.py`) to extract SQL strings and related dependency metadata.

### SQLVisitor: Extracting Embedded SQL Queries

- Traverses `Call` AST nodes to find function calls where the method is `.execute` or `.sql`.
- Supports extraction of raw string literals and f-strings (`ast.Constant` and `ast.JoinedStr`).
- f-strings are normalized by replacing interpolations with safe placeholders (`"1"`) so SQL parsers can parse them without error.
- Extracted SQL strings are stored for later dependency parsing.

```mermaid
graph TD
    PythonAST["Python AST"]
    SQLVisitor["SQLVisitor.visit(Call)"]
    SQLStrings["Collected SQL Statements"]
    SQLDefs["find_sql_defs(SQLStrings)"]
    SQLRefs["find_sql_refs(SQLStrings)"]

    PythonAST --> SQLVisitor --> SQLStrings --> SQLDefs
    SQLStrings --> SQLRefs
```

### SQL Dependency Artifact Types

Marimo classifies SQL dependencies as one of:

- Tables
- Views
- Schemas
- Catalogs

These correspond to the `SQLKind` literal types.

The functions `find_sql_defs()` and `find_sql_refs()` parse SQL queries (via DuckDB tokenizer and heuristics) to identify:

- Tables and views created or altered.
- Schemas and catalogs referenced.
- Other SQL object dependencies for graph integration.

Sources: [marimo/_ast/sql_visitor.py:30-74](), [marimo/_ast/cell.py:16-17]()

---

## Name Mangling of Cell-Local Variables

To prevent accidental leakage of cell-private variables and hidden stateful interactions, marimo mangles variable names starting with a single underscore (`_`) at the top-level scope.

### Mangling Mechanism

- Variables identified as local by the `is_local()` predicate (names starting with `_` but not `__`) are prefixed with a unique cell ID string generated by `ScopedVisitor.id`.
- Mangling is applied only to top-level defs, not inside local scopes.
- This guarantees that two cells may have `_x` defined independently without collision.

```mermaid
graph TD
    CellID_A["Cell 'abc123'"]
    CellID_B["Cell 'def456'"]
    _x_A["Variable _x"]
    _x_B["Variable _x"]
    Mangle_A["Mangled: __abc123__x"]
    Mangle_B["Mangled: __def456__x"]

    CellID_A --> _x_A --> Mangle_A
    CellID_B --> _x_B --> Mangle_B
```

Sources: [marimo/_ast/variables.py:31-35](), [marimo/_ast/compiler.py:27-31]()

---

## DirectedGraph: Tracking Dependencies

`DirectedGraph` (in `marimo/_runtime/dataflow.py`) maintains the reactive DAG of cells and their dependencies, enabling efficient re-execution based on changes.

### Core Graph Structure

- **Definitions map:** maps variable names to the cells that define them.
- **Parent edges:** link cells to their dependencies (cells defining variables the cell refs).
- **Child edges:** link cells to dependents that rely on their defs.

### Validation and Execution Order

- The graph is validated with `check_for_errors()` to detect cycles (`CycleError`) and multiple definitions (`MultipleDefinitionError`), preventing invalid reactive graphs.
- `topological_sort()` computes a linear order of cell execution consistent with data dependencies.

```mermaid
graph LR
    subgraph DirectedGraph
        Defs["definitions: var -> cell_id"]
        Parents["parents: cell_id -> cells it depends on"]
        Children["children: cell_id -> dependent cells"]
    end
    subgraph ExecutionOrder
        Validate["check_for_errors()"]
        Sort["topological_sort()"]
    end

    Defs --> Parents
    Parents --> Validate --> Sort
```

Sources: [tests/_runtime/test_runtime.py:20-27](), [marimo/_runtime/dataflow.py]()

---

## CellImpl and Cell Metadata

The analysis results of a cell are encapsulated in the immutable `CellImpl` dataclass (defined in `marimo/_ast/cell.py`).

### Key Attributes of `CellImpl`

| Attribute                  | Description                                                      |
|----------------------------|------------------------------------------------------------------|
| `code`                     | Raw source code string from the cell                             |
| `mod`                      | Parsed Python AST (`ast.Module`)                                 |
| `defs`                     | Set of global variable names defined in the cell                 |
| `refs`                     | Set of variable names referenced but not defined locally          |
| `sql_refs`                 | Mapping of variable names to SQLRef dependencies extracted        |
| `temporaries`              | Variables that live only for cell duration, not retained globally |
| `variable_data`            | Detailed metadata per variable (kind, closure refs, imports, SQL) |
| `language`                 | Language of cell: `"python"` or `"sql"`                           |
| `cell_id`                  | Unique cell identifier                                            |
| `closed_over_temporaries`  | Variables temporarily defined but closed over by closures         |

This object is the source of truth for the static analysis of individual cells and is registered into the dependency graph.

Sources: [marimo/_ast/cell.py:170-196]()

---

## Special Handling of the Setup Cell

The cell named by the special constant `SETUP_CELL_NAME` (`"setup"`) has distinct behavior:

- It may not redefine the global `app` symbol.
- It may not reference `refs` outside the builtins and itself.
- These constraints prevent improper dependencies and undefined behavior.

The check and enforcement happen as part of the static analysis and top-level cell management.

Sources: [marimo/_ast/app.py:130-138](), [marimo/_ast/names.py:1-12]()

---

# Summary

marimo’s static analysis system primarily uses `ScopedVisitor` for Python AST traversal, and `SQLVisitor` for embedded SQL queries, to extract variable definitions, references, SQL dependencies, and more. It applies cell-local variable name mangling for isolation. The compiled cell metadata (`CellImpl`) is registered with the `DirectedGraph`, which validates dependencies and generates execution order for reactive evaluation.

This design supports marimo’s core reactive programming principles by ensuring precise, per-cell dependency tracking and incremental updates.

---

## References

- marimo/_ast/visitor.py [1-1242]()
- marimo/_ast/sql_visitor.py [1-1134]()
- marimo/_ast/cell.py [154-196]()
- marimo/_ast/variables.py [31-35]()
- marimo/_ast/app.py [126-138]()
- marimo/_ast/compiler.py [20-74]()
- marimo/_runtime/runtime.py [40-40]()
- tests/_runtime/test_runtime.py [20-27]()

---

# Page: Server and Session Management

# Server and Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/query_params.md](docs/api/query_params.md)
- [docs/guides/configuration/index.md](docs/guides/configuration/index.md)
- [docs/guides/deploying/programmatically.md](docs/guides/deploying/programmatically.md)
- [docs/guides/editor_features/home.md](docs/guides/editor_features/home.md)
- [frontend/src/components/debugger/__tests__/debugger-code.test.tsx](frontend/src/components/debugger/__tests__/debugger-code.test.tsx)
- [frontend/src/components/debugger/debugger-code.tsx](frontend/src/components/debugger/debugger-code.tsx)
- [frontend/src/components/editor/output/console/ConsoleOutput.tsx](frontend/src/components/editor/output/console/ConsoleOutput.tsx)
- [frontend/src/components/editor/output/console/__tests__/ConsoleOutput.test.tsx](frontend/src/components/editor/output/console/__tests__/ConsoleOutput.test.tsx)
- [frontend/src/core/config/feature-flag.tsx](frontend/src/core/config/feature-flag.tsx)
- [frontend/src/hooks/__tests__/useInputHistory.test.tsx](frontend/src/hooks/__tests__/useInputHistory.test.tsx)
- [frontend/src/hooks/useInputHistory.ts](frontend/src/hooks/useInputHistory.ts)
- [marimo/_config/settings.py](marimo/_config/settings.py)
- [marimo/_convert/common/dom_traversal.py](marimo/_convert/common/dom_traversal.py)
- [marimo/_export/_limits.py](marimo/_export/_limits.py)
- [marimo/_export/_nbconvert.py](marimo/_export/_nbconvert.py)
- [marimo/_export/exporter.py](marimo/_export/exporter.py)
- [marimo/_export/file.py](marimo/_export/file.py)
- [marimo/_export/requests.py](marimo/_export/requests.py)
- [marimo/_schemas/export.py](marimo/_schemas/export.py)
- [marimo/_server/_pylsp.py](marimo/_server/_pylsp.py)
- [marimo/_server/api/auth.py](marimo/_server/api/auth.py)
- [marimo/_server/api/deps.py](marimo/_server/api/deps.py)
- [marimo/_server/api/endpoints/export.py](marimo/_server/api/endpoints/export.py)
- [marimo/_server/api/endpoints/files.py](marimo/_server/api/endpoints/files.py)
- [marimo/_server/api/endpoints/ws/ws_connection_validator.py](marimo/_server/api/endpoints/ws/ws_connection_validator.py)
- [marimo/_server/api/endpoints/ws/ws_kernel_ready.py](marimo/_server/api/endpoints/ws/ws_kernel_ready.py)
- [marimo/_server/api/endpoints/ws/ws_rtc_handler.py](marimo/_server/api/endpoints/ws/ws_rtc_handler.py)
- [marimo/_server/api/endpoints/ws/ws_session_connector.py](marimo/_server/api/endpoints/ws/ws_session_connector.py)
- [marimo/_server/api/endpoints/ws_endpoint.py](marimo/_server/api/endpoints/ws_endpoint.py)
- [marimo/_server/api/lifespans.py](marimo/_server/api/lifespans.py)
- [marimo/_server/api/middleware.py](marimo/_server/api/middleware.py)
- [marimo/_server/app_defaults.py](marimo/_server/app_defaults.py)
- [marimo/_server/asgi.py](marimo/_server/asgi.py)
- [marimo/_server/files/path_validator.py](marimo/_server/files/path_validator.py)
- [marimo/_server/lsp.py](marimo/_server/lsp.py)
- [marimo/_server/main.py](marimo/_server/main.py)
- [marimo/_server/models/models.py](marimo/_server/models/models.py)
- [marimo/_server/print.py](marimo/_server/print.py)
- [marimo/_server/rtc/doc.py](marimo/_server/rtc/doc.py)
- [marimo/_server/start.py](marimo/_server/start.py)
- [marimo/_session/_venv.py](marimo/_session/_venv.py)
- [marimo/_session/extensions/extensions.py](marimo/_session/extensions/extensions.py)
- [marimo/_session/managers/__init__.py](marimo/_session/managers/__init__.py)
- [marimo/_session/managers/ipc.py](marimo/_session/managers/ipc.py)
- [marimo/_session/session.py](marimo/_session/session.py)
- [marimo/_session/state/serialize.py](marimo/_session/state/serialize.py)
- [marimo/_session/state/session_view.py](marimo/_session/state/session_view.py)
- [marimo/_session/types.py](marimo/_session/types.py)
- [marimo/_smoke_tests/_matplotlib/with_slider.py](marimo/_smoke_tests/_matplotlib/with_slider.py)
- [marimo/_smoke_tests/custom_server/my_server.py](marimo/_smoke_tests/custom_server/my_server.py)
- [marimo/_types/ids.py](marimo/_types/ids.py)
- [packages/lsp/index.test.ts](packages/lsp/index.test.ts)
- [packages/lsp/index.ts](packages/lsp/index.ts)
- [packages/lsp/websocket-server.test.ts](packages/lsp/websocket-server.test.ts)
- [tests/_convert/common/test_dom_traversal.py](tests/_convert/common/test_dom_traversal.py)
- [tests/_export/test_export_images.py](tests/_export/test_export_images.py)
- [tests/_export/test_exporter.py](tests/_export/test_exporter.py)
- [tests/_runtime/watch/test_watch.py](tests/_runtime/watch/test_watch.py)
- [tests/_server/api/endpoints/test_auto_instantiate.py](tests/_server/api/endpoints/test_auto_instantiate.py)
- [tests/_server/api/endpoints/test_export.py](tests/_server/api/endpoints/test_export.py)
- [tests/_server/api/endpoints/test_files.py](tests/_server/api/endpoints/test_files.py)
- [tests/_server/api/endpoints/test_kiosk.py](tests/_server/api/endpoints/test_kiosk.py)
- [tests/_server/api/endpoints/test_resume_session.py](tests/_server/api/endpoints/test_resume_session.py)
- [tests/_server/api/endpoints/test_sse.py](tests/_server/api/endpoints/test_sse.py)
- [tests/_server/api/endpoints/test_ws.py](tests/_server/api/endpoints/test_ws.py)
- [tests/_server/api/endpoints/test_ws_rtc.py](tests/_server/api/endpoints/test_ws_rtc.py)
- [tests/_server/api/endpoints/ws_helpers.py](tests/_server/api/endpoints/ws_helpers.py)
- [tests/_server/api/test_auth.py](tests/_server/api/test_auth.py)
- [tests/_server/api/test_middleware.py](tests/_server/api/test_middleware.py)
- [tests/_server/conftest.py](tests/_server/conftest.py)
- [tests/_server/mocks.py](tests/_server/mocks.py)
- [tests/_server/rtc/test_rtc_doc.py](tests/_server/rtc/test_rtc_doc.py)
- [tests/_server/test_asgi.py](tests/_server/test_asgi.py)
- [tests/_server/test_lsp.py](tests/_server/test_lsp.py)
- [tests/_server/test_path_validator.py](tests/_server/test_path_validator.py)
- [tests/_server/test_pylsp.py](tests/_server/test_pylsp.py)
- [tests/_server/test_session_manager.py](tests/_server/test_session_manager.py)
- [tests/_server/test_sessions.py](tests/_server/test_sessions.py)
- [tests/_session/extensions/test_extensions.py](tests/_session/extensions/test_extensions.py)
- [tests/_session/managers/test_ipc.py](tests/_session/managers/test_ipc.py)
- [tests/_session/state/test_serialize_session.py](tests/_session/state/test_serialize_session.py)
- [tests/_session/state/test_serialize_session_missing_type.py](tests/_session/state/test_serialize_session_missing_type.py)
- [tests/_session/state/test_session_view.py](tests/_session/state/test_session_view.py)

</details>





The Server and Session Management system in marimo provides the infrastructure for HTTP and WebSocket communication, session lifecycle management, kernel command routing, and secrets provisioning. Built on the Starlette framework, this system manages client connections, coordinates kernel processes, handles file routing, and manages application configuration and secrets.

This page documents the Starlette server setup, lifecycle of sessions and session views (`SessionImpl`, `SessionView`), WebSocket communication patterns and routing commands from the frontend to the kernel, and the secrets management system including providers and API endpoints.

For kernel execution internals, see [Kernel and Runtime Execution (2.1)](). For frontend integration details, see [Frontend Architecture (3)]().

---

## Starlette Server Architecture

marimo uses Starlette as the asynchronous web framework to provide both REST API endpoints and WebSocket bidirectional communication.

### Server Creation and Initialization

The server startup is orchestrated in `marimo/_server/start.py` by the `start()` function. This function initializes environment parameters, resolves any proxy configuration for correct external addressing, adjusts file descriptor limits, sets up the asyncio event loop, and creates the Starlette application with the proper routing and middleware.

Important steps in `start()` include:

- **Proxy resolution**: The `_resolve_proxy` function parses any configured proxy URL or hostname to determine the external port and host that the server should advertise and serve from.

- **Asyncio and FD limits**: The server initializes the event loop via `initialize_asyncio()` and adjusts the file descriptor limit to accommodate many simultaneous connections through `initialize_fd_limit()`.

- **SessionManager creation**: This manages all active user sessions and kernel lifecycle.

- **Starlette app creation**: By calling `create_starlette_app()`, the server registers routes, middleware, and lifespan event handlers.

- **Uvicorn server run**: Finally, the Uvicorn ASGI server is launched to serve requests.

```mermaid
sequenceDiagram
    participant CLI as "marimo CLI"
    participant Start as "marimo/_server/start.py::start()"
    participant Main as "marimo/_server/main.py::create_starlette_app()"
    participant Uvicorn as "uvicorn.Server"
    participant Lifespans as "marimo/_server/api/lifespans.py"

    CLI->>Start: "marimo edit/run command"
    Start->>Start: "_resolve_proxy() for proxy ports"
    Start->>Start: "initialize_fd_limit() for file descriptors"
    Start->>Start: "initialize_asyncio() event loop setup"
    Start->>Main: "create_starlette_app(base_url, mode, etc.)"
    Main->>Main: "Configure middleware (CORS, auth, skew protection)"
    Main->>Main: "Build routes (REST + WebSocket)"
    Main->>Lifespans: "Register lifespan event handlers"
    Main-->>Start: "Starlette app instance returned"
    Start->>Uvicorn: "Initialize uvicorn.Server(app)"
    Start->>Uvicorn: "uvicorn.Server.run()"
    Uvicorn->>Lifespans: "Execute asynccontextmanagers for startup"
```

This initialization ensures a secure, efficient server ready to handle reactive notebook sessions and real-time kernel communication.

Sources: [marimo/_server/start.py:125-189](), [marimo/_server/start.py:188-240](), [marimo/_server/main.py:40-114](), [marimo/_server/api/lifespans.py:42-193]()

---

### Server State and Configuration

The application's shared state is encapsulated by `StarletteServerStateInit`, which is attached to `app.state` and exposes core server configuration and objects managing sessions and config.

| Field                  | Type                      | Description                                                                                  |
|------------------------|---------------------------|----------------------------------------------------------------------------------------------|
| `port`                 | `int`                     | Actual external port (may differ due to proxy).                                              |
| `host`                 | `str`                     | Interface address to bind to (e.g., `0.0.0.0`).                                             |
| `base_url`             | `str`                     | URL prefix path when hosted behind a proxy or subpath.                                       |
| `session_manager`      | `SessionManager`          | Manages all active sessions and kernel lifecycles.                                           |
| `config_manager`       | `MarimoConfigManager`     | User and app configuration manager.                                                          |
| `enable_auth`          | `bool`                    | Whether to enforce authentication on API/WebSocket requests.                                 |
| `skew_protection`      | `bool`                    | Enables token checks to prevent stale client access after server restarts or updates.       |
| `quiet`                | `bool`                    | Suppresses logging output during startup.                                                   |
| `headless`             | `bool`                    | Indicates if the server should avoid opening a browser automatically.                         |

This state centralizes configuration needed during request handling, middleware, and lifespan events.

Sources: [marimo/_server/config.py:20-45](), [marimo/_server/start.py:287-301]()

---

### Middleware and Lifespan Management

marimo configures a layered middleware stack and lifecycle event managers to enforce authentication, security, observability, and runtime features.

#### Middleware Stack

```mermaid
graph TD
    CORS[CORSMiddleware]
    Session[CustomSessionMiddleware]
    Skew[SkewProtectionMiddleware]
    Auth[CustomAuthenticationMiddleware (using AuthBackend)]
    OpenTelemetry[OpenTelemetryMiddleware]
    Timeout[TimeoutMiddleware]

    CORS --> Session --> Skew --> Auth --> OpenTelemetry --> Timeout
```

- **`AuthBackend`**: Custom authentication class that validates tokens and assigns permissions based on the current session mode (`RUN` or `EDIT`), returning appropriate `AuthCredentials` for dependency injection in routes.

- **`SkewProtectionMiddleware`**: Protects against stale client requests that occur after server upgrades by verifying a server token header. Rejects unauthorized POST requests outside of exempt endpoints like login or WebSocket.

- **`OpenTelemetryMiddleware`**: Integrates OpenTelemetry tracing if enabled.

- **`TimeoutMiddleware`**: Enforces request timeouts and cancellation.

Sources: [marimo/_server/api/middleware.py:80-180](), [marimo/_server/api/middleware.py:110-175](), [marimo/_server/api/middleware.py:690-730]()

#### Lifespan Event Managers

Starlette's lifespan context managers are used for server startup and shutdown hooks:

- **Language Server Protocol (LSP)**: `lsp()` context manager starts LSP servers in Edit mode if configured.
- **Model Context Protocol (MCP)**: `mcp()` launches MCP client connections to AI tools based on user config.
- **Tool Manager**: `tool_manager()` initializes auxiliary tool management.
- **Open browser**: `open_browser()` conditionally launches the default browser on startup.
- **Logging**: Outputs startup information, including server URLs and tips.

```mermaid
graph TD
    lsp["lsp() - Start LSP Servers"]
    mcp["mcp() - Manage MCP Clients"]
    tool_manager["tool_manager() - Setup Tool Manager"]
    open_browser["open_browser() - Open URL"]
    logging["logging() - Startup Logging"]

    lsp --> mcp --> tool_manager --> open_browser --> logging
```

Sources: [marimo/_server/api/lifespans.py:40-200]()

#### Dynamic Directory Middleware

`DynamicDirectoryMiddleware` supports mounting notebooks dynamically from a directory path, enabling multi-notebook hosting.

```mermaid
flowchart TD
    Request["Incoming HTTP or WS Request"]
    CheckPath{"Does path match dynamic directory base_path?"}
    CacheCheck{"Is ASGIApp cached for path?"}
    FindFile["Find matching Python file in directory"]
    BuildApp["Build ASGIApp for notebook file"]
    CacheStore["Cache new ASGIApp"]
    ServeApp["Serve matched ASGIApp"]
    PassOn["Pass to next app or middleware"]

    Request --> CheckPath
    CheckPath -- No --> PassOn
    CheckPath -- Yes --> CacheCheck
    CacheCheck -- Hit --> ServeApp
    CacheCheck -- Miss --> FindFile
    FindFile -- Found --> BuildApp --> CacheStore --> ServeApp
    FindFile -- NotFound --> PassOn
```

- Prevents path traversal for security.
- Performs filesystem checks and dynamically constructs ASGI apps routing.

Sources: [marimo/_server/asgi.py:90-135](), [marimo/_server/asgi.py:153-175]()

---

## Session and Kernel Management

The core user session and kernel interaction is managed by the `SessionManager` class, coordinating session lifecycle, message routing, and kernel command queuing.

### Core Session Lifecycle Components

```mermaid
classDiagram
    class SessionManager {
        +sessions: dict[SessionId, Session]
        +file_router: AppFileRouter
        +create_session(session_id, consumer, query_params)
        +maybe_resume_session(session_id, consumer)
        +close_session(session_id)
        +rename_session(session_id, filename)
    }

    class SessionImpl {
        +kernel_manager: KernelManagerImpl
        +session_view: SessionView
        +app_file_manager: AppFileManager
        +notify(message, from_consumer_id)
        +put_control_request(...)
        +put_input_request(...)
        +connection_state()
        +close()
    }

    class KernelManagerImpl {
        +queue_manager: QueueManagerImpl
        +start_kernel()
        +interrupt_kernel()
        +close_kernel()
    }

    class SessionView {
        +ui_elements: dict[str, Any]
        +last_interaction_time: float
        +save_execution_time(notification, phase)
        +update_ui_element(...)
    }

    SessionManager "1" --> "*" SessionImpl : manages
    SessionImpl "1" --> "1" KernelManagerImpl : manages execution
    SessionImpl "1" --> "1" SessionView : tracks UI state and metrics
    SessionImpl "1" --> "1" AppFileManager : manages notebook source
```

- **`SessionManager`** holds all active `SessionImpl` instances keyed by `SessionId`.
- **`SessionImpl`** represents a notebook session, routing messaging to/from WebSocket clients and the kernel.
- **`KernelManagerImpl`** manages kernel lifecycle, command queues, and execution.
- **`SessionView`** holds view state including UI elements and execution timing relevant to the client experience.

Sources: [marimo/_server/session_manager.py:20-120](), [marimo/_session/session.py:40-120](), [marimo/_session/managers/kernel.py:60-130](), [marimo/_session/types.py:20-60]()

---

### Session Creation and Resumption

When a client connects to a WebSocket endpoint, session management ensures either resuming an existing session or creating a new one.

```mermaid
flowchart TD
    WSConnect["WebSocket Connection Request"]
    Validate["ws_connection_validator.py::validate_ws_connection()"]
    AuthCheck{"Is Authentication Token Valid?"}
    SessionExists{"Does Session with ID Exist?"}
    SessionOrphaned{"Is Session Orphaned (no active consumers)?"}
    ResumeSession["SessionManager::maybe_resume_session()"]
    CreateSession["SessionManager::create_session()"]
    RejectConnection["Reject WebSocket Close(1000 or 1003)"]

    WSConnect --> Validate --> AuthCheck
    AuthCheck -- No --> RejectConnection
    AuthCheck -- Yes --> SessionExists
    SessionExists -- Yes --> SessionOrphaned
    SessionExists -- No --> CreateSession
    SessionOrphaned -- Yes --> ResumeSession
    SessionOrphaned -- No --> RejectConnection
```

The logic flow:

- Validates the session ID and authentication token via query params.
- If a session exists but has no consumers (orphaned), client reconnects and session is resumed.
- If no session exists, a new session is created.
- If a session exists with active consumers, duplicate connections may be rejected or handled accordingly.

This mechanism supports multi-consumer clients and session persistence across client disconnects.

Sources: [marimo/_server/session_manager.py:130-210](), [marimo/_server/api/endpoints/ws/ws_connection_validator.py:20-90](), [tests/_server/api/endpoints/test_resume_session.py:30-110]()

---

## WebSocket Communication and Kernel Routing

WebSocket endpoints provide the realtime interface for frontend clients to communicate with the kernel running user notebooks.

### Frontend Command Routing

- The WebSocket handler is implemented in `marimo/_server/api/endpoints/ws_endpoint.py`. It accepts client JSON messages encoding commands with an `"op"` key denoting the command type.
  
- Upon receipt, the message is deserialized into strongly typed command models defined in `marimo/_server/models/models.py` (e.g., `ExecuteCellsRequest`, `UpdateUIElementRequest`).
  
- Commands are transformed into kernel commands in `marimo._runtime.commands` (e.g., ExecuteCellsCommand), then enqueued to the session's `KernelManagerImpl`.

- The kernel then asynchronously processes commands, executes cell code, and produces notifications.

```mermaid
sequenceDiagram
    participant FE as "Frontend Client"
    participant WS as "marimo/_server/api/endpoints/ws_endpoint.py"
    participant Session as "SessionImpl (marimo/_session/session.py)"
    participant KernelMg as "KernelManagerImpl (marimo/_session/managers/kernel.py)"
    participant KernelRunner

    FE->>WS: Send JSON {op: "update_ui_element", data: UpdateUIElementRequest}
    WS->>Session: Identify session by session_id
    Session->>KernelMg: Enqueue UpdateUIElementCommand in control queue
    KernelMg->>KernelRunner: Process queued commands
    KernelRunner->>KernelMg: Send kernel notifications (cell output, ready)
    KernelMg->>Session: Notify clients with updates
    Session->>WS: Forward kernel notification to WebSocket clients
```

This architecture allows asynchronous, stateful management of notebooks and cells.

Sources: [marimo/_server/api/endpoints/ws_endpoint.py:30-80](), [marimo/_session/session.py:250-300](), [marimo/_runtime/commands.py:30-60](), [marimo/_server/models/models.py:85-115]()

---

### Kernel Notifications to Clients

Kernel-generated notifications, such as:

- `KernelReadyNotification`
- `StartupLogsNotification`
- `CellNotification`

are dispatched via the `SessionImpl` to connected WebSocket consumers. The clients reactively update UI components, output console, and status accordingly.

The underlying framework supports high-throughput concurrent notification dispatching to multiple clients over the lifetime of the session.

Sources: [marimo/_messaging/notification.py:10-70](), [marimo/_session/types.py:20-60](), [marimo/_server/api/endpoints/ws/ws_kernel_ready.py:30-80]()

---

## Secrets Management System

Secure management and exposure of secrets (such as API keys) is crucial for backend integrations, especially AI services.

### Secrets Providers

marimo supports multiple secrets providers abstracted under a unified interface:

| Provider                  | Description                                         | Location                   |
|---------------------------|-----------------------------------------------------|----------------------------|
| `EnvSecretsProvider`       | Retrieves secrets from OS environment variables.   | `marimo/_server/secrets.py`|
| `DotEnvSecretsProvider`    | Loads secrets from `.env` files for runtime config. | `marimo/_server/secrets.py`|

This abstraction decouples the source of secrets from consumers like AI backend services.

Sources: [marimo/_config/settings.py:50-60]() (partial), [marimo/_session/extensions/extensions.py:10-85]() (inferred)

---

### Secrets Panel API

The frontend UI interacts with secrets through REST API endpoints handled by commands such as:

- `ListSecretKeysRequest`: returns available secret keys and values.
- `UpdateUserConfigRequest`: updates user configuration including secret values.

Secrets can be stored either in environment variables or persisted in the runtime `.env` file as specified by the configuration. This allows users to securely manage API keys and other sensitive info.

Sources: [marimo/_server/models/models.py:35-45](), [marimo/_server/models/models.py:180-195](), [marimo/_server/api/endpoints/ai.py:35-60]() (partially inferred)

---

# Summary Diagrams Bridging Natural Language to Code Entities

### 1. Server and Session Manager System Overview

```mermaid
graph TD
    CLI["marimo CLI"]
    Start["start() (marimo/_server/start.py)"]
    StarletteApp["Starlette App (marimo/_server/main.py)"]
    SessionMgr["SessionManager (marimo/_server/session_manager.py)"]
    KernelMgr["KernelManagerImpl (marimo/_session/managers/kernel.py)"]
    Session["SessionImpl (marimo/_session/session.py)"]
    WebSocket["WebSocket Endpoint (marimo/_server/api/endpoints/ws_endpoint.py)"]
    SecretsAPI["Secrets API Endpoints (marimo/_server/api/endpoints/ai.py)"]

    CLI --> Start
    Start --> StarletteApp
    StarletteApp --> SessionMgr
    WebSocket --> Session
    SessionMgr --> Session
    Session --> KernelMgr
    SecretsAPI -->|uses| EnvSecretsProvider["EnvSecretsProvider"]
    SecretsAPI -->|uses| DotEnvSecretsProvider["DotEnvSecretsProvider"]
```

### 2. WebSocket Command and Notification Flow

```mermaid
sequenceDiagram
    participant FE as "Frontend Client"
    participant WS as "marimo/_server/api/endpoints/ws_endpoint.py"
    participant Session as "SessionImpl (marimo/_session/session.py)"
    participant Kernel as "KernelManagerImpl (marimo/_session/managers/kernel.py)"
    participant Commands as "marimo/_runtime/commands.py"
    participant Models as "marimo/_server/models/models.py"

    FE->>WS: Send command JSON {op: "update_ui_element", data: UpdateUIElementRequest}
    WS->>Session: Identify session (session_id)
    Session->>Kernel: Put command (UpdateUIElementCommand) in control/input queue
    Kernel->>Session: Send notifications (CellNotification, KernelReadyNotification)
    Session->>WS: Notify connected WebSocket clients
    WS->>FE: Forward kernel notifications
```

---

# References

- Session lifecycle, kernel management, and command routing: [marimo/_server/session_manager.py:40-212](), [marimo/_session/session.py:40-120](), [marimo/_session/managers/kernel.py:60-130]()
- WebSocket communication and tests: [marimo/_server/api/endpoints/ws_endpoint.py:30-80](), [tests/_server/api/endpoints/test_ws.py:40-180]()
- Starlette server setup, middleware, and lifespans: [marimo/_server/start.py:125-240](), [marimo/_server/main.py:40-114](), [marimo/_server/api/lifespans.py:40-200](), [marimo/_server/api/middleware.py:80-180]()
- Secrets management: [marimo/_config/settings.py:50-60](), [marimo/_server/api/endpoints/ai.py:35-60]() (partial), inferred patterns
- Session resumption and WebSocket testing: [tests/_server/api/endpoints/test_resume_session.py:30-110]()
- Dynamic Directory Middleware: [marimo/_server/asgi.py:90-135](), [marimo/_server/asgi.py:153-175]()

---

This completes the technical wiki documentation for marimo's Server and Session Management subsystem.

---

# Page: Package Management and Sandboxing

# Package Management and Sandboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dev_build.yaml](.github/workflows/dev_build.yaml)
- [.gitignore](.gitignore)
- [frontend/src/components/editor/__tests__/package-alert.test.tsx](frontend/src/components/editor/__tests__/package-alert.test.tsx)
- [frontend/src/components/editor/chrome/panels/packages-panel.tsx](frontend/src/components/editor/chrome/panels/packages-panel.tsx)
- [frontend/src/components/editor/package-alert.tsx](frontend/src/components/editor/package-alert.tsx)
- [frontend/src/core/alerts/state.ts](frontend/src/core/alerts/state.ts)
- [marimo/_cli/cli.py](marimo/_cli/cli.py)
- [marimo/_cli/export/commands.py](marimo/_cli/export/commands.py)
- [marimo/_cli/sandbox.py](marimo/_cli/sandbox.py)
- [marimo/_ipc/__init__.py](marimo/_ipc/__init__.py)
- [marimo/_ipc/connection.py](marimo/_ipc/connection.py)
- [marimo/_ipc/launch_kernel.py](marimo/_ipc/launch_kernel.py)
- [marimo/_ipc/queue_manager.py](marimo/_ipc/queue_manager.py)
- [marimo/_ipc/queue_proxy.py](marimo/_ipc/queue_proxy.py)
- [marimo/_ipc/types.py](marimo/_ipc/types.py)
- [marimo/_plugins/ui/_impl/tables/geometry.py](marimo/_plugins/ui/_impl/tables/geometry.py)
- [marimo/_plugins/ui/_impl/tables/selection.py](marimo/_plugins/ui/_impl/tables/selection.py)
- [marimo/_runtime/packages/conda_package_manager.py](marimo/_runtime/packages/conda_package_manager.py)
- [marimo/_runtime/packages/module_name_to_pypi_name.py](marimo/_runtime/packages/module_name_to_pypi_name.py)
- [marimo/_runtime/packages/package_manager.py](marimo/_runtime/packages/package_manager.py)
- [marimo/_runtime/packages/pypi_package_manager.py](marimo/_runtime/packages/pypi_package_manager.py)
- [marimo/_runtime/packages/utils.py](marimo/_runtime/packages/utils.py)
- [marimo/_server/api/endpoints/assets.py](marimo/_server/api/endpoints/assets.py)
- [marimo/_server/api/endpoints/packages.py](marimo/_server/api/endpoints/packages.py)
- [marimo/_server/models/packages.py](marimo/_server/models/packages.py)
- [marimo/_session/managers/queue.py](marimo/_session/managers/queue.py)
- [marimo/_smoke_tests/errors/toasts.py](marimo/_smoke_tests/errors/toasts.py)
- [marimo/_smoke_tests/inline_theme_dark.py](marimo/_smoke_tests/inline_theme_dark.py)
- [marimo/_utils/inline_script_metadata.py](marimo/_utils/inline_script_metadata.py)
- [marimo/_utils/requests.py](marimo/_utils/requests.py)
- [patches/html-to-image@1.11.13.patch](patches/html-to-image@1.11.13.patch)
- [tests/_cli/test_cli.py](tests/_cli/test_cli.py)
- [tests/_cli/test_cli_export.py](tests/_cli/test_cli_export.py)
- [tests/_cli/test_sandbox.py](tests/_cli/test_sandbox.py)
- [tests/_ipc/test_kernel_communication.py](tests/_ipc/test_kernel_communication.py)
- [tests/_plugins/ui/_impl/tables/geometry_fixtures.py](tests/_plugins/ui/_impl/tables/geometry_fixtures.py)
- [tests/_plugins/ui/_impl/tables/snapshots/false_positives.pandas.field_types.json](tests/_plugins/ui/_impl/tables/snapshots/false_positives.pandas.field_types.json)
- [tests/_plugins/ui/_impl/tables/snapshots/false_positives.pandas.json](tests/_plugins/ui/_impl/tables/snapshots/false_positives.pandas.json)
- [tests/_plugins/ui/_impl/tables/snapshots/false_positives.polars.field_types.json](tests/_plugins/ui/_impl/tables/snapshots/false_positives.polars.field_types.json)
- [tests/_plugins/ui/_impl/tables/snapshots/false_positives.polars.json](tests/_plugins/ui/_impl/tables/snapshots/false_positives.polars.json)
- [tests/_plugins/ui/_impl/tables/snapshots/false_positives.pyarrow.field_types.json](tests/_plugins/ui/_impl/tables/snapshots/false_positives.pyarrow.field_types.json)
- [tests/_plugins/ui/_impl/tables/snapshots/false_positives.pyarrow.json](tests/_plugins/ui/_impl/tables/snapshots/false_positives.pyarrow.json)
- [tests/_plugins/ui/_impl/tables/snapshots/false_positives.shapely_objects.field_types.json](tests/_plugins/ui/_impl/tables/snapshots/false_positives.shapely_objects.field_types.json)
- [tests/_plugins/ui/_impl/tables/snapshots/ordinary.duckdb.field_types.json](tests/_plugins/ui/_impl/tables/snapshots/ordinary.duckdb.field_types.json)
- [tests/_plugins/ui/_impl/tables/snapshots/ordinary.duckdb.json](tests/_plugins/ui/_impl/tables/snapshots/ordinary.duckdb.json)
- [tests/_plugins/ui/_impl/tables/snapshots/ordinary.pyarrow.field_types.json](tests/_plugins/ui/_impl/tables/snapshots/ordinary.pyarrow.field_types.json)
- [tests/_plugins/ui/_impl/tables/test_geometry.py](tests/_plugins/ui/_impl/tables/test_geometry.py)
- [tests/_plugins/ui/_impl/tables/test_geometry_fixtures.py](tests/_plugins/ui/_impl/tables/test_geometry_fixtures.py)
- [tests/_plugins/ui/_impl/tables/test_selection.py](tests/_plugins/ui/_impl/tables/test_selection.py)
- [tests/_runtime/packages/test_package_managers.py](tests/_runtime/packages/test_package_managers.py)
- [tests/_runtime/packages/test_package_utils.py](tests/_runtime/packages/test_package_utils.py)
- [tests/_runtime/packages/test_pypi_package_manager.py](tests/_runtime/packages/test_pypi_package_manager.py)
- [tests/_runtime/test_manage_script_metadata.py](tests/_runtime/test_manage_script_metadata.py)
- [tests/_server/api/endpoints/test_assets.py](tests/_server/api/endpoints/test_assets.py)
- [tests/_server/api/endpoints/test_packages.py](tests/_server/api/endpoints/test_packages.py)
- [tests/_server/api/endpoints/test_requires_decorator.py](tests/_server/api/endpoints/test_requires_decorator.py)
- [tests/_server/test_start.py](tests/_server/test_start.py)
- [tests/_utils/test_inline_script_metadata.py](tests/_utils/test_inline_script_metadata.py)

</details>



This document explains marimo's package management and sandboxing infrastructure. It covers PEP 723 inline script metadata parsing, `uv` integration for dependency and environment management, sandboxed execution modes (SINGLE vs MULTI), the IPC kernel manager's role in isolated session execution, and virtual environment management for consistent dependency resolution.

## PackageManager Abstraction

Marimo provides a unified `PackageManager` interface to standardize package management across different Python ecosystems. The core abstractions are defined in `marimo/_runtime/packages/package_manager.py`. Key points:

- `PackageManager` declares abstract methods for installing/uninstalling packages, listing installed packages, and managing notebook inline script metadata per PEP 723 standards.
- Both synchronous and asynchronous APIs are supported, where blocking calls run in threads using `asyncio.to_thread`.
- `CanonicalizingPackageManager` extends this interface by mapping Python import module names to their canonical PyPI package names, handling mismatches in naming conventions (e.g., `sklearn` → `scikit-learn`).

### Package Manager Class Structure

```mermaid
graph TB
    PackageManager["PackageManager (abstract)"]
    CanonicalizingPM["CanonicalizingPackageManager (maps module to package)"]

    PypiPM["PypiPackageManager"]
    PipPM["PipPackageManager"]
    UvPM["UvPackageManager"]
    PoetryPM["PoetryPackageManager"]
    RyePM["RyePackageManager"]
    MicropipPM["MicropipPackageManager"]

    CondaPM["CondaPackageManager"]
    PixiPM["PixiPackageManager"]

    PackageManager --> CanonicalizingPM
    CanonicalizingPM -->|extends| PypiPM
    CanonicalizingPM -->|extends| CondaPM
    PypiPM --> PipPM
    PypiPM --> UvPM
    PypiPM --> PoetryPM
    PypiPM --> RyePM
    PypiPM --> MicropipPM
    CondaPM --> PixiPM
```

The concrete package manager instances are created using the factory function `create_package_manager()` in `marimo/_runtime/packages/package_managers.py`, based on configuration and environment heuristics.

Sources:  
[marimo/_runtime/packages/package_manager.py:36-266]()  
[marimo/_runtime/packages/package_managers.py:11-32]()  
[marimo/_runtime/packages/pypi_package_manager.py:96-120]()

## Supported Package Managers

Marimo supports various package managers optimized for different distributions and environments:

| Manager         | Class                     | Documentation URL                        | Highlights                                       |
|-----------------|---------------------------|----------------------------------------|-------------------------------------------------|
| pip             | `PipPackageManager`       | https://pip.pypa.io/                    | Default installer, uses `python -m pip`         |
| uv              | `UvPackageManager`        | https://docs.astral.sh/uv/              | Fast installs, PEP 723 inline script syncing    |
| poetry          | `PoetryPackageManager`    | https://python-poetry.org/docs/         | Dependency parsing via `poetry show`             |
| rye             | `RyePackageManager`       | https://rye.astral.sh/                  | Modern Python project manager                     |
| pixi            | `PixiPackageManager`      | https://prefix.dev/docs/pixi/            | Conda-based with JSON dependency listing         |
| micropip (WASM) | `MicropipPackageManager`  | https://micropip.pyodide.org/            | For Pyodide/Wasm environments                      |

### UV Package Manager Key Features

- Detects a uv Python project by inspecting environment variables or project files (`pyproject.toml`, `uv.lock`).
- Full support for syncing PEP 723 style inline dependency declarations from notebook scripts.
- Maintains version maps for deterministic and consistent installation versions.
- Supports adding/removing dependencies with `uv add --script` and `uv remove --script`.
- Integration with marimo's notebook inline metadata for automatic dependency resolution.

Sources:  
[marimo/_runtime/packages/pypi_package_manager.py:223-380]()  
[marimo/_runtime/packages/conda_package_manager.py:22-63]()

## PEP 723 Inline Script Metadata

Marimo supports declaring Python package dependencies inside notebook scripts following [PEP 723](https://peps.python.org/pep-0723/) metadata directives. This inline metadata allows dependency and Python version requirements to be embedded in notebook source files without needing external requirements files.

### Example Inline Metadata Format

```python
# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "polars>=1.0",
#     "altair>=5.0",
# ]
# ///
```

### PyProjectReader Implementation

The `PyProjectReader` class encapsulates functionality to extract this inline metadata from:

- Local Python script files (`*.py`),
- Markdown/QMD documents containing embedded metadata blocks,
- Remote URLs (including raw GitHub URLs),
- Directly from dictionaries (config objects).

```mermaid
graph LR
    script_file["Python .py file or URL with inline metadata"]
    md_file["Markdown/QMD file with metadata block"]
    dict_input["Python dict with config"]

    parse_filename["PyProjectReader.from_filename(filename)"]
    parse_script["PyProjectReader.from_script(script_content)"]

    dependencies[".dependencies property (list[str])"]
    python_version[".python_version property (str)"]

    script_file --> parse_filename
    md_file --> parse_filename
    dict_input --> PyProjectReader

    parse_filename --> parse_script
    parse_script --> dependencies
    parse_script --> python_version
```

By parsing these script headers, marimo introspects declared Python version requirements and package dependencies at runtime, enabling sandbox setup and environment consistency.

Sources:  
[marimo/_utils/inline_script_metadata.py:24-126]()  
[marimo/_cli/sandbox.py:60-63]()

## Sandbox Mode

Marimo allows notebooks to run in sandboxed, isolated Python environments using virtual environments managed via `uv`. This protects the system environment and isolates dependencies per notebook or project.

### SandboxMode Enum

Defined in `marimo/_cli/sandbox.py`:

| Mode   | Description                                         |
|--------|---------------------------------------------------|
| SINGLE | Single-file sandbox: wraps a single notebook run with a `uv run` subprocess call. |
| MULTI  | Multi-file sandbox: uses IPC kernel manager to create dedicated kernels in venvs per notebook or project directory. |

```python
class SandboxMode(Enum):
    SINGLE = "single"
    MULTI = "multi"
```

### Resolving Sandbox Mode

The function `resolve_sandbox_mode(sandbox: bool | None, name: str | None) -> SandboxMode | None` determines sandbox mode as follows:

- If the `sandbox` flag is unspecified (`None`), for a single file notebook with inline metadata indicating dependencies, it prompts the user to confirm sandboxed execution.
- For directories or project folders, it opts for MULTI mode without prompting.
- Returns `None` if sandboxing is disabled.

This chooses an isolation strategy based on the notebook type and user preferences.

### Sandbox Activation Flow

```mermaid
graph TD
    A["User runs marimo with target (file or directory)"]
    B["resolve_sandbox_mode(target)"]
    C{"Is the target a directory?"}
    D["Prompt user if single notebook has PEP 723 metadata"]
    E["SandboxMode.SINGLE (wrap entire run with uv run)"]
    F["SandboxMode.MULTI (IPC kernels per notebook with venv)"]
    G["Direct run without sandbox"]

    A --> B --> C
    C -->|No| D
    D -->|User confirms| E
    D -->|User declines| G
    C -->|Yes| F
    E --> G
    F --> G
```

### Constructing `uv` Commands for Sandboxing

The function `construct_uv_command()` builds the full CLI command to run marimo inside a uv sandboxed environment. Highlights:

- It normalizes dependencies with `_normalize_sandbox_dependencies()` which ensures that the `marimo` package is included with correct versioning and optional feature flags.
- It reads inline dependencies from the notebook script using `uv export --script`.
- The command includes `--isolated --no-project --compile-bytecode` flags to create a clean virtual environment.
- It handles Python version specifiers (`--python`) based on `requires-python` from script metadata.
- It disables passing the `--sandbox` flag itself downstream to prevent recursion.

This guarantees the notebook executes reliably with declared dependencies installed in an isolated venv.

Sources:  
[marimo/_cli/sandbox.py:33-272]()  
[marimo/_cli/cli.py:147-151]()

## IPC Kernel Manager and Sandboxed Execution Modes

In MULTI sandbox mode, marimo manages multiple isolated kernels using an IPC kernel manager implemented mainly in `marimo/_ipc/launch_kernel.py` and `marimo/_session/managers/ipc.py`. Each kernel runs in its own virtual environment created from the notebook's inline script metadata.

Key functionalities:

- Launching, monitoring, and messaging multiple kernel subprocesses via multiprocessing or threading queues.
- Each kernel runs with isolated venv environment, created and managed by uv.
- Kernel lifecycle and execution are managed asynchronously, allowing concurrency.
- The frontend kernel communication uses asynchronous message passing via queues supporting commands like execute, interrupt, shutdown.
- The kernel loads notebooks with synchronized dependencies and the configured virtual environment.

This IPC kernel manager design isolates notebook runs at the process and environment level, enabling reactivity and safe concurrent scheduling.

Sources:  
[marimo/_ipc/launch_kernel.py:20-60]()  
[marimo/_session/managers/ipc.py:40-120]()

## Virtual Environment Management and Automatic Dependency Sync

When the global configuration flag `MANAGE_SCRIPT_METADATA` is enabled (`GLOBAL_SETTINGS.MANAGE_SCRIPT_METADATA`), marimo performs automatic management of virtual environments and package metadata during notebook execution.

Key behaviors include:

- The kernel detects missing imports dynamically by monitoring import errors.
- The frontend UI, particularly the `PackagesPanel` React component, exposes interactive package installation for missing dependencies.
- When the user requests package installation, marimo's backend uses the `UvPackageManager.update_notebook_script_metadata()` method to update the notebook's inline metadata block, automatically persisting dependency changes.
- This ensures that the notebook's inline dependency declarations are always in sync with the installed environment.
- Virtual environments managed by `uv` are then recreated or updated as needed for consistent execution.

### PackagesPanel Installation Flow

```mermaid
graph LR
    frontend["Frontend PackagesPanel UI"]
    server_api["Server API: /api/packages/install"]
    pkg_mgr["PackageManager (e.g., UvPackageManager)"]
    metadata_sync["update_notebook_script_metadata()"]

    frontend --> server_api
    server_api --> pkg_mgr
    pkg_mgr --> metadata_sync
```

This integration creates a smooth feedback loop: notebook execution errors trigger install prompts; installs update inline metadata; updated metadata triggers environment rebuilding; and the notebook runs with consistent dependencies.

Sources:  
[frontend/src/components/editor/chrome/panels/packages-panel.tsx:68-163]()  
[marimo/_runtime/packages/pypi_package_manager.py:350-380]()  
[marimo/_cli/sandbox.py:50-52]()

---

This package management and sandboxing system provide marimo notebooks a robust, reproducible, and secure environment to execute Python code while maintaining seamless integration with multiple package managers and modern PEP 723 dependency declarations. The combined use of inline script metadata, `uv` tooling, sandbox modes, and IPC kernel management form the core technical foundation for package and environment isolation in marimo.

# Summary Diagram: Package Management Components

```mermaid
graph LR
    
    subgraph "PEP 723 Inline Dependency"
        PyProjectReader["PyProjectReader (inline metadata parser)"]
    end
    
    subgraph "Package Managers"
        PipPM["PipPackageManager"]
        UvPM["UvPackageManager"]
        PoetryPM["PoetryPackageManager"]
        RyePM["RyePackageManager"]
        PixiPM["PixiPackageManager"]
        MicropipPM["MicropipPackageManager"]
    end
    
    subgraph "Sandbox Modes"
        SandboxMode["SandboxMode (SINGLE / MULTI)"]
        SandboxingLogic["resolve_sandbox_mode(), construct_uv_command()"]
    end
    
    subgraph "IPC Kernel Manager"
        KernelManager["IPC Kernel Manager (kernel lifecycle, IPC)"]
    end
    
    subgraph "UI"
        PackagesPanel["PackagesPanel (frontend React)"]
    end
    
    PyProjectReader --> SandboxingLogic
    SandboxingLogic --> SandboxMode
    SandboxMode --> KernelManager
    KernelManager --> UvPM
    PackagesPanel --> KernelManager
    KernelManager --> UvPM
```

# Summary Diagram: Execution Path for Sandboxed Notebook

```mermaid
graph TD

    User["User runs marimo CLI (edit/run)"]
    ResolveSandbox["resolve_sandbox_mode() determines mode"]
    IsDir{"Is target a directory?"}
    HasMetadata{"Does notebook have PEP 723 metadata?"}
    PromptUser["maybe_prompt_run_in_sandbox() user confirmation"]
    SandboxSingle["SandboxMode.SINGLE: wrap with `uv run`"]
    SandboxMulti["SandboxMode.MULTI: IPC kernel with per-venv"]
    ConstructCmd["construct_uv_command() builds uv run command"]
    LaunchProc["Launch subprocess or IPC kernel(s)"]
    KernelExec["Kernel executes notebook cells with env from venv"]
    UIInstall["User installs packages via PackagesPanel UI"]
    UpdateMetadata["UvPackageManager updates inline script metadata"]

    User --> ResolveSandbox
    ResolveSandbox --> IsDir
    IsDir -->|No| HasMetadata
    HasMetadata -->|Yes| PromptUser
    PromptUser -->|Yes| SandboxSingle
    PromptUser -->|No| LaunchProc
    SandboxSingle --> ConstructCmd --> LaunchProc
    IsDir -->|Yes| SandboxMulti --> LaunchProc
    LaunchProc --> KernelExec
    UIInstall --> UpdateMetadata --> KernelExec
```

---

Sources:  
- [marimo/_runtime/packages/package_manager.py:36-266]()  
- [marimo/_runtime/packages/package_managers.py:11-32]()  
- [marimo/_runtime/packages/pypi_package_manager.py:39-380]()  
- [marimo/_utils/inline_script_metadata.py:24-126]()  
- [marimo/_cli/sandbox.py:33-272]()  
- [frontend/src/components/editor/chrome/panels/packages-panel.tsx:68-163]()  
- [marimo/_ipc/launch_kernel.py:20-60]()  
- [marimo/_session/managers/ipc.py:40-120]()

---

# Page: CLI Interface

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/cli_args.md](docs/api/cli_args.md)
- [docs/guides/apps.md](docs/guides/apps.md)
- [docs/guides/scripts.md](docs/guides/scripts.md)
- [examples/running_as_a_script/with_argparse.py](examples/running_as_a_script/with_argparse.py)
- [examples/running_as_a_script/with_simple_parsing.py](examples/running_as_a_script/with_simple_parsing.py)
- [frontend/src/plugins/impl/DateRangePlugin.tsx](frontend/src/plugins/impl/DateRangePlugin.tsx)
- [frontend/src/plugins/impl/DateTimePickerPlugin.tsx](frontend/src/plugins/impl/DateTimePickerPlugin.tsx)
- [frontend/src/plugins/impl/__tests__/DateTimePickerPlugin.test.tsx](frontend/src/plugins/impl/__tests__/DateTimePickerPlugin.test.tsx)
- [marimo/_ai/text_to_notebook.py](marimo/_ai/text_to_notebook.py)
- [marimo/_cli/cli.py](marimo/_cli/cli.py)
- [marimo/_cli/cli_validators.py](marimo/_cli/cli_validators.py)
- [marimo/_cli/config/commands.py](marimo/_cli/config/commands.py)
- [marimo/_cli/convert/commands.py](marimo/_cli/convert/commands.py)
- [marimo/_cli/convert/utils.py](marimo/_cli/convert/utils.py)
- [marimo/_cli/export/commands.py](marimo/_cli/export/commands.py)
- [marimo/_cli/print.py](marimo/_cli/print.py)
- [marimo/_cli/sandbox.py](marimo/_cli/sandbox.py)
- [marimo/_cli/tips.py](marimo/_cli/tips.py)
- [marimo/_cli/upgrade.py](marimo/_cli/upgrade.py)
- [marimo/_cli/utils.py](marimo/_cli/utils.py)
- [marimo/_config/cli_state.py](marimo/_config/cli_state.py)
- [marimo/_output/formatters/sympy_formatters.py](marimo/_output/formatters/sympy_formatters.py)
- [marimo/_plugins/ui/_impl/dates.py](marimo/_plugins/ui/_impl/dates.py)
- [marimo/_server/api/endpoints/assets.py](marimo/_server/api/endpoints/assets.py)
- [marimo/_server/config.py](marimo/_server/config.py)
- [marimo/_server/recents.py](marimo/_server/recents.py)
- [marimo/_smoke_tests/inline_theme_dark.py](marimo/_smoke_tests/inline_theme_dark.py)
- [marimo/_smoke_tests/issues/2550-search-polars.py](marimo/_smoke_tests/issues/2550-search-polars.py)
- [marimo/_utils/inline_script_metadata.py](marimo/_utils/inline_script_metadata.py)
- [marimo/_utils/log_formatter.py](marimo/_utils/log_formatter.py)
- [marimo/_utils/requests.py](marimo/_utils/requests.py)
- [marimo/_utils/variable_name.py](marimo/_utils/variable_name.py)
- [marimo/_utils/xdg.py](marimo/_utils/xdg.py)
- [tests/_cli/snapshots/ipynb_to_marimo.txt](tests/_cli/snapshots/ipynb_to_marimo.txt)
- [tests/_cli/snapshots/ipynb_to_marimo_with_output.txt](tests/_cli/snapshots/ipynb_to_marimo_with_output.txt)
- [tests/_cli/snapshots/markdown_to_marimo.txt](tests/_cli/snapshots/markdown_to_marimo.txt)
- [tests/_cli/test_cli.py](tests/_cli/test_cli.py)
- [tests/_cli/test_cli_convert.py](tests/_cli/test_cli_convert.py)
- [tests/_cli/test_cli_export.py](tests/_cli/test_cli_export.py)
- [tests/_cli/test_cli_print.py](tests/_cli/test_cli_print.py)
- [tests/_cli/test_file_path.py](tests/_cli/test_file_path.py)
- [tests/_cli/test_sandbox.py](tests/_cli/test_sandbox.py)
- [tests/_cli/test_tips.py](tests/_cli/test_tips.py)
- [tests/_cli/test_upgrade.py](tests/_cli/test_upgrade.py)
- [tests/_output/formatters/test_sympy.py](tests/_output/formatters/test_sympy.py)
- [tests/_plugins/ui/_impl/test_dates.py](tests/_plugins/ui/_impl/test_dates.py)
- [tests/_server/api/endpoints/test_assets.py](tests/_server/api/endpoints/test_assets.py)
- [tests/_server/api/endpoints/test_requires_decorator.py](tests/_server/api/endpoints/test_requires_decorator.py)
- [tests/_server/test_print.py](tests/_server/test_print.py)
- [tests/_server/test_startup_url.py](tests/_server/test_startup_url.py)
- [tests/_utils/test_inline_script_metadata.py](tests/_utils/test_inline_script_metadata.py)

</details>



The marimo CLI is the primary user interface designed to work with reactive Python notebooks. It facilitates a variety of notebook lifecycle operations including creation, editing, running, exporting, checking, and conversion. Implemented with the `click` library, it provides a comprehensive command hierarchy with sophisticated argument parsing, prompts, and validation.

Moreover, the CLI integrates with sandboxed execution environments (powered by tools like `uv`) to provide dependency isolation and security. It also supports safe execution of remote or untrusted notebooks through Docker container integration. File validation, notebook format conversion, and static analysis tooling are embedded to ensure user workflows remain robust and seamless.

---

## CLI Command Structure

The CLI is structured around a core command group declared in `marimo/_cli/cli.py`, which dispatches to several principal commands and grouped subcommands. The command group is implemented via Click’s `Group` class, with a custom `ColoredGroup` variant for colorized, user-friendly help output.

### Available Commands

| Command           | Associated Function/Module             | Description                                                              |
|-------------------|--------------------------------------|--------------------------------------------------------------------------|
| `edit`            | `edit()` - `marimo/_cli/cli.py`      | Opens or creates notebooks in an interactive reactive editing session.  |
| `run`             | `run()` - `marimo/_cli/cli.py`       | Runs notebooks as read-only, shareable apps served via HTTP.             |
| `new`             | `new()` - `marimo/_cli/cli.py`       | Creates a new notebook, optionally with AI-guided prompts.              |
| `convert`          | `convert()` - `marimo/_cli/convert/commands.py` | Converts external notebook formats (Jupyter, Jupytext, Markdown) to marimo `.py` scripts. |
| `export`           | `export()` - `marimo/_cli/export/commands.py` | Exports notebooks into formats such as HTML, PDF, Markdown, or WebAssembly. |
| `check`            | `run_check()` - `marimo/_lint/__init__.py` | Performs static analysis and linting on notebooks.                      |
| `pair`             | `pair()` - `marimo/_cli/pair/commands.py` | Manages AI agent pairing for collaborative features.                    |
| `upgrade`          | `check_for_updates()` - `marimo/_cli/upgrade.py` | Checks for updates and helps upgrade the marimo CLI tool.              |
| `config` (group)   | `config` - `marimo/_cli/config/commands.py` | Configuration related subcommands.                                      |
| `development` (group) | `development` - `marimo/_cli/development/commands.py` | Development tools subcommands.                                         |
| `env`              | `get_system_info()` - `marimo/_cli/envinfo.py` | Displays environment and system diagnostics.                           |

The CLI also supports global options like logging level, quiet mode, auto-yes prompts, and development mode for debugging.

Sources: [`marimo/_cli/cli.py:165-174, 201-211`](), [`marimo/_cli/convert/commands.py:34-143`](), [`marimo/_cli/export/commands.py:108-186`](), [`marimo/_cli/pair/commands.py`](), [`marimo/_cli/upgrade.py`]()

---

## Global Options and Configuration

The marimo CLI accepts the following global options which apply across all commands:

| Flag                   | Purpose                                                      |
|------------------------|--------------------------------------------------------------|
| `-l, --log-level`       | Sets the logging verbosity level (`DEBUG`, `INFO`, `WARN`, `ERROR`, `CRITICAL`). Using `--development-mode` overrides this to `DEBUG`. |
| `-q, --quiet`           | Suppresses standard output for quiet operation.              |
| `-y, --yes`             | Skips interactive confirmations to enable non-interactive scripts. |
| `-d, --development-mode` | Activates debugging features, extra verbose logging, and automatic server reload on file changes. |

These options are applied during CLI startup and stored in the global `GLOBAL_SETTINGS` object, controlling runtime behaviors such as logging and prompt interactions.

Sources: [`marimo/_cli/cli.py:175-210`](), [`marimo/_config/settings.py:1-20`]()

---

## Execution Flow: Natural Language to Code Entities

User CLI commands translate into backend code execution through a pipeline of key components that manage argument parsing, file verification, environment setup, and server start sequences.

```mermaid
graph TD
    User["User: e.g. 'marimo edit notebook.py'"]
    CLIMain["marimo/_cli/cli.py: main()"]
    EditCmd["marimo/_cli/cli.py: edit()"]
    RunCmd["marimo/_cli/cli.py: run()"]
    ConvertCmd["marimo/_cli/convert/commands.py: convert()"]
    ExportCmd["marimo/_cli/export/commands.py: export()"]
    CheckCmd["marimo/_lint/__init__.py: run_check()"]
    PairCmd["marimo/_cli/pair/commands.py: pair()"]
    UpgradeCmd["marimo/_cli/upgrade.py: check_for_updates()"]

    subgraph "File Validation & Routing"
        NameVal["marimo/_cli/files/file_path.py: validate_name()"]
        FileRouter["marimo/_cli/files/file_router.py: AppFileRouter"]
    end

    subgraph "Execution Environment Setup"
        SandboxMode["marimo/_cli/sandbox.py: resolve_sandbox_mode()"]
        DockerPrompt["marimo/_cli/run_docker.py: prompt_run_in_docker_container()"]
    end

    subgraph "Server Launch"
        ServerStart["marimo/_server/start.py: start()"]
    end

    User --> CLIMain
    CLIMain -->|edit| EditCmd
    CLIMain -->|run| RunCmd
    CLIMain -->|convert| ConvertCmd
    CLIMain -->|export| ExportCmd
    CLIMain -->|check| CheckCmd
    CLIMain -->|pair| PairCmd
    CLIMain -->|upgrade| UpgradeCmd

    EditCmd --> NameVal --> FileRouter --> SandboxMode --> DockerPrompt --> ServerStart
    RunCmd --> NameVal --> FileRouter --> SandboxMode --> DockerPrompt --> ServerStart
    ConvertCmd -->|convert| NameVal

    ExportCmd --> NameVal
```

This flow highlights how commands first validate file inputs (`validate_name`), then utilize a file router abstraction for workspace handling. Next, depending on inline metadata and command options, the system decides on sandboxing and optionally prompts for running within Docker for added isolation. Finally, the marimo server launches to serve or process the notebook as requested.

Sources: [`marimo/_cli/cli.py:201-211`](), [`marimo/_cli/files/file_path.py:10-52`](), [`marimo/_cli/files/file_router.py:15-41`](), [`marimo/_cli/sandbox.py:30-130`](), [`marimo/_cli/run_docker.py:30-50`](), [`marimo/_server/start.py:180-220`](), [`marimo/_cli/convert/commands.py:34-143`]()

---

## Sandboxed Execution

The marimo CLI supports running notebooks in isolated environments (sandboxes) that encapsulate dependencies declared within the notebook using PEP 723 inline metadata. This approach is essential when notebooks include external package requirements.

### Sandbox Modes

The `SandboxMode` enum in `marimo/_cli/sandbox.py` defines two main modes:

- **SINGLE**: Runs a single notebook file inside a virtual environment managed by the external tool `uv`. This virtual environment is created according to the notebook’s inline dependencies. This mode wraps the entire process, ensuring strict environment isolation for single notebook execution.

- **MULTI**: Used when running directories or default home pages. This mode employs an IPC-based kernel manager that can handle multiple notebooks simultaneously, with each possibly running inside its own isolated venv for reactive multi-notebook apps.

### Resolving Sandbox Mode

The function `resolve_sandbox_mode(sandbox: bool | None, name: str | None) -> SandboxMode | None` decides whether to enable sandboxing, which backend to use (default `uv` or optional `pixi`), and whether to prompt the user for sandbox enablement based on the presence of inlined package dependencies. It respects flags like `--no-sandbox` and automatic yes (`--yes`). For notebooks without declared dependencies, sandboxing is not activated.

### Dependency Normalization and Pinning

Dependencies extracted from inline metadata are processed by `_normalize_sandbox_dependencies()` which:

- Normalizes multiple `marimo` package requirements into a single pinned dependency matching the CLI version.
- Adds any additional features as extras, e.g., `[lsp,recommended]`.
- Detects editable installs (`-e`) in development setups.
- Converts relative local path dependencies to absolute paths based on the notebook’s directory.

This ensures consistent dependency versions for CLI and kernel processes, avoiding execution protocol mismatches.

Sources: [`marimo/_cli/sandbox.py:33-94, 135-210`]()

---

## Docker Integration for Untrusted Notebooks

For security, when users attempt to run notebooks loaded from URLs (especially untrusted sources such as GitHub Gists), marimo optionally runs these notebooks inside Docker containers to isolate the host system from potential harmful execution.

### Docker Prompt and Execution Path

- The CLI checks if the target notebook file path is a URL.
- If the user has not explicitly trusted the notebook with a `--trusted` flag and sandbox management is disabled (`MARIMO_MANAGE_SCRIPT_METADATA`), it prompts the user via `prompt_run_in_docker_container()`—asking for confirmation to run inside Docker.
- Upon confirmation, execution proceeds inside a Docker container using `run_in_docker()`.
- Declining the prompt continues with the normal CLI flow.

### Docker Run Flow Diagram

```mermaid
graph TD
    IsURL{"Is target file path a URL?"}
    IsTrusted{"Is '--trusted' flag set?"}
    EnvCheck{"Is MANAGE_SCRIPT_METADATA unset or disabled?"}

    DockerPrompt["marimo/_cli/run_docker.py: prompt_run_in_docker_container()"]
    DockerExec["marimo/_cli/run_docker.py: run_in_docker()"]
    NormalRun["Execute normally in host environment"]

    IsURL -- No --> NormalRun
    IsURL -- Yes --> IsTrusted
    IsTrusted -- Yes --> NormalRun
    IsTrusted -- No --> EnvCheck
    EnvCheck -- Yes --> DockerPrompt
    EnvCheck -- No --> NormalRun
    DockerPrompt -- Confirmed --> DockerExec
    DockerPrompt -- Declined --> NormalRun
```

This design protects users from unknowingly running unsafe remote code directly on their systems.

Sources: [`marimo/_cli/run_docker.py:25-42`](), [`marimo/_cli/cli.py:20-50`]()

---

## File Validation and Notebook Conversion

### File Path Validation

Before acting on notebook files, the marimo CLI validates the provided paths with `validate_name()` from `marimo/_cli/files/file_path.py`. Validation covers:

- Confirming the file exists or can be newly created if allowed.
- Checking file extensions against allowed types.
- Handling directory input when allowed (for multi-file workspaces).
- Disallowing invalid paths with informative CLI error messages.
- Supporting URLs and special sources (GitHub, Gist, etc.).

This ensures the CLI operates only on valid inputs and prevents confusing error cases.

### Notebook Conversion

The `marimo convert` command supports importing notebooks and scripts from various external formats into marimo’s reactive `.py` notebook format:

- **Jupyter Notebook (`.ipynb`)**: Parses JSON content, extracts code cells and metadata, producing a `.py` notebook script.
- **Markdown / Quarto Markdown (`.md`, `.qmd`)**: Extracts fenced Python code blocks, preserving structure and metadata.
- **Python Scripts (`.py`)**: Detects marimo notebooks (e.g., `py:percent` format) and converts to standard reactive `.py` format.

Conversion logic is implemented in `marimo/_cli/convert/commands.py` utilizing the `MarimoConvert` class. If the user provides an output filename (`-o`), the result is saved; otherwise it prints the script to stdout.

Example:

```bash
marimo convert input_notebook.ipynb -o converted_notebook.py
marimo convert notes.md -o notes.py
```

Sources: [`marimo/_cli/convert/commands.py:34-143`](), [`marimo/_cli/files/file_path.py:30-52`](), [`marimo/_cli/utils.py:40-50`]()

---

## System Health and Update Checks

### Upgrade Command

The `marimo upgrade` command queries the remote package index or marimo API for the latest available version. If a newer version than the current installed is found, it notifies the user with instructions on how to upgrade, optionally showing recent important notices.

The version check avoids frequent polling by caching state daily and handles network errors gracefully.

Sources: [`marimo/_cli/upgrade.py:50-185`]()

### Environment Diagnostics

The `env` command displays detailed system and environment information, including Python and OS versions, presence of essential binaries (`node`, `uv`), and internal config state to aid troubleshooting.

### Static Analysis Checks

The `check` command executes static linting and runtime checks on notebooks, serving as an early warning system for code issues and style violations.

Sources: [`marimo/_cli/envinfo.py:10-50`](), [`marimo/_lint/__init__.py`]()

---

## Summary Diagram: CLI Command to Notebook Conversion and Execution Flow

```mermaid
flowchart TD
    subgraph "CLI Commands"
        EditCmd["edit()"]
        RunCmd["run()"]
        ConvertCmd["convert()"]
        ExportCmd["export()"]
    end

    subgraph "Validation & Preparation"
        ValidateFile["validate_name()"]
        ConversionLoader["load_external_file()"]
        MarimoConvert["MarimoConvert"]
    end

    subgraph "Execution & Environment Setup"
        SandboxResolver["resolve_sandbox_mode()"]
        DockerPrompt["prompt_run_in_docker_container()"]
        ServerStart["start()"]
    end

    EditCmd --> ValidateFile --> SandboxResolver --> DockerPrompt --> ServerStart
    RunCmd --> ValidateFile --> SandboxResolver --> DockerPrompt --> ServerStart
    ConvertCmd --> ConversionLoader --> MarimoConvert
    ExportCmd --> ValidateFile
```

This diagram consolidates the layered approach marimo uses to handle CLI commands: input validation, format conversion or sandbox environment setup, and eventual notebook execution or serving.

---

## Detailed Argument Handling

Argument parsing and CLI assistant features are implemented in these modules:

- `marimo/_cli/parse_args.py`: Handles sophisticated argument splitting, supports separating notebook files from positional arguments or flags.
- `marimo/_cli/cli_validators.py`: Provides validation helpers for file paths and argument correctness.
- User-friendly CLI errors and usage help are enhanced by patching Click’s `UsageError.show` with `helpful_usage_error()` for compact outputs.
- Flag interactions influence backend behavior; e.g., `--sandbox` triggers sandbox mode, `--trusted` disables Docker prompts for URLs.
- Piping support (feeding notebook content from stdin) is enabled to improve UNIX-style workflows.

This robust argument handling ensures a smooth, interactive command-line experience tailored for notebooks and environments.

Sources: [`marimo/_cli/cli.py:170-220`]()

---

# References

- **Main CLI Entrypoint and Commands:** `marimo/_cli/cli.py`  
- **Sandboxing and Virtual Environment Wrapping:** `marimo/_cli/sandbox.py`  
- **Docker Container Integration:** `marimo/_cli/run_docker.py`  
- **File Path Validation and Routing:** `marimo/_cli/files/file_path.py`, `marimo/_cli/files/file_router.py`  
- **Notebook Conversion:** `marimo/_cli/convert/commands.py`  
- **Export Subcommands and Watch Mode:** `marimo/_cli/export/commands.py`  
- **Upgrade and Environment Info:** `marimo/_cli/upgrade.py`, `marimo/_cli/envinfo.py`  
- **Server Startup Coordination:** `marimo/_server/start.py`  
- **Static Analysis Checking:** `marimo/_lint/__init__.py`  

---

This page documents marimo’s CLI interface thoroughly, covering command structure, runtime environment decisions, sandbox and Docker integration, file validations, and notebook conversion workflow along with internal code references and execution data-flow diagrams. It serves as a technical resource for contributors and advanced users seeking to understand or extend the marimo CLI system.

---

# Page: Notebook Linting System

# Notebook Linting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/e2e-tests/py/bad_button.py](frontend/e2e-tests/py/bad_button.py)
- [frontend/e2e-tests/py/bugs.py](frontend/e2e-tests/py/bugs.py)
- [frontend/e2e-tests/py/cells.py](frontend/e2e-tests/py/cells.py)
- [frontend/e2e-tests/py/disabled_cells.py](frontend/e2e-tests/py/disabled_cells.py)
- [frontend/src/components/editor/cell/CreateCellButton.tsx](frontend/src/components/editor/cell/CreateCellButton.tsx)
- [frontend/src/components/editor/cell/code/language-toggle.tsx](frontend/src/components/editor/cell/code/language-toggle.tsx)
- [frontend/src/components/editor/cell/collapse.tsx](frontend/src/components/editor/cell/collapse.tsx)
- [frontend/src/components/editor/notebook-cell.tsx](frontend/src/components/editor/notebook-cell.tsx)
- [frontend/src/components/editor/output/JsonOutput.tsx](frontend/src/components/editor/output/JsonOutput.tsx)
- [frontend/src/components/editor/output/Outputs.css](frontend/src/components/editor/output/Outputs.css)
- [frontend/src/components/ui/table.tsx](frontend/src/components/ui/table.tsx)
- [frontend/src/core/codemirror/language/LanguageAdapters.ts](frontend/src/core/codemirror/language/LanguageAdapters.ts)
- [frontend/src/css/app/Cell.css](frontend/src/css/app/Cell.css)
- [marimo/_ast/codegen.py](marimo/_ast/codegen.py)
- [marimo/_ast/toplevel.py](marimo/_ast/toplevel.py)
- [marimo/_lint/diagnostic.py](marimo/_lint/diagnostic.py)
- [marimo/_output/formatters/structures.py](marimo/_output/formatters/structures.py)
- [marimo/_runtime/dataflow/graph.py](marimo/_runtime/dataflow/graph.py)
- [marimo/_runtime/packages/import_error_extractors.py](marimo/_runtime/packages/import_error_extractors.py)
- [marimo/_server/ai/mcp/types.py](marimo/_server/ai/mcp/types.py)
- [marimo/_smoke_tests/structures.py](marimo/_smoke_tests/structures.py)
- [marimo/_utils/env.py](marimo/_utils/env.py)
- [marimo/_utils/lists.py](marimo/_utils/lists.py)
- [tests/_ast/codegen_data/test_generate_filecontents_toplevel.py](tests/_ast/codegen_data/test_generate_filecontents_toplevel.py)
- [tests/_ast/test_codegen.py](tests/_ast/test_codegen.py)
- [tests/_ast/test_pytest_toplevel.py](tests/_ast/test_pytest_toplevel.py)
- [tests/_ast/test_toplevel.py](tests/_ast/test_toplevel.py)
- [tests/_lint/test_files/markdown_dedent.py](tests/_lint/test_files/markdown_dedent.py)
- [tests/_lint/test_markdown_dedent.py](tests/_lint/test_markdown_dedent.py)
- [tests/_output/formatters/test_structures.py](tests/_output/formatters/test_structures.py)

</details>



The marimo notebook linting system provides comprehensive static analysis and integrity checks tailored for marimo notebooks. These notebooks are stored as pure Python files, making traditional linting insufficient due to marimo's reactive programming model and unique execution semantics. The lint system enforces correctness of notebook structure, reactive execution graph integrity, runtime safety, and formatting conventions to maintain quality, reliability, and consistency.

The system is implemented primarily in the `marimo/_lint/` package and is integrated with notebook parsing, reactive graph construction, and the command-line interface (CLI) tool (`marimo check`). It is designed to be configurable, extensible, and able to produce automated fixes where possible.

---

## Overview

The lint rules are organized into three main categories by severity and focus:

| Category       | Prefix | Description                                                  |
|----------------|--------|--------------------------------------------------------------|
| **Breaking**   | `MB`   | Critical problems that compromise the reactive notebook model or break the dependency graph. Must be fixed before the notebook runs. |
| **Runtime**    | `MR`   | Issues likely to cause runtime errors or unexpected behavior during execution but not necessarily fatal upfront. |
| **Formatting** | `MF`   | Non-critical style or formatting issues to improve code quality and readability. |

Rules in these categories are assigned codes prefixed by their category, such as `MB001`, `MR002`, or `MF010`. This enables selective enabling/disabling and prioritization in diagnostics.

---

## Architecture and Data Flow

The linting system tightly integrates with the notebook AST parsing, serialization, and reactive runtime model. The high-level data flow and interaction among main components is illustrated below:

```mermaid
graph TD
    subgraph Input_Space
        File["Notebook File (.py)"]
        CLI["CLI Arguments (--select, --ignore, --fix)"]
    end

    subgraph Processing_Space
        Loader[get_notebook_status()]
        Linter["Linter Class"]
        RuleEngine["RuleEngine (executes lint rules)"]
    end

    subgraph Analysis_Space
        NotebookIR["NotebookSerialization (cells, violations)"]
        Context["RuleContext (lint environment)"]
        BaseRule["LintRule Base Class"]
    end

    subgraph Output_Space
        Diagnostic["Diagnostic Model (problems found)"]
        Formatter["Formatter (JSON / human)"]
        AutoFix["Autofix (optional)"]
    end

    File --> Loader
    Loader --> NotebookIR
    CLI --> Linter
    Linter --> RuleEngine
    NotebookIR --> RuleEngine
    RuleEngine --> Context
    Context --> BaseRule
    BaseRule --> Diagnostic
    Diagnostic --> Formatter
    Formatter --> CLI
    AutoFix -- modifies --> File
```

**Explanation:**

- The CLI or backend calls `get_notebook_status()` which parses the notebook `.py` file, returning a `NotebookSerialization` object that contains extracted cells and any immediate violations.
- The lint `Linter` receives the notebook serialization and CLI options, creates a `RuleContext`, and iteratively runs enabled lint rules through the `RuleEngine`.
- Each `LintRule` inspects the AST, reactive graph metadata, and cell data provided by the context, emitting zero or more `Diagnostic` objects describing issues found.
- Diagnostics are formatted and output to the user. If autofix is enabled and supported by a rule, fixes may be applied automatically.

---

## Core Components

### LintRule Base Class

The abstract base class for lint rules is `LintRule`, defined in `marimo/_lint/rules/base.py`. It defines the shared interface and common logic for all lint rules:

- **Attributes:**
  - `code`: Unique identifier string, e.g. `"MB001"`.
  - `name`: Human-readable rule title.
  - `severity`: Enumerated severity level — `BREAKING`, `RUNTIME`, or `FORMATTING`.
  - `fixable`: Boolean indicating support for automatic fixes.
- **Key Method:**
  - `check(ctx: RuleContext) -> list[Diagnostic]`: The main function where rule-specific analysis and detection logic occurs. Returns diagnostics found.

Rules receive an immutable `RuleContext` object exposing notebook state and analyses, enabling comprehensive checks on cells, AST nodes, reactive graph status, and metadata. Diagnostics returned include granular metadata and location information.

---

### RuleContext

`RuleContext`, implemented in `marimo/_lint/rule_engine.py`, is the key environment object passed to lint rules. It bundles:

- The full `NotebookSerialization` including cells, code, and parsing violations.
- The reactive dependency graph and metadata needed to assess cell dependencies and execution order.
- Notebook-level metadata such as file path and configuration options.
- Utilities for sharing state during lint processing and triggering fixes.

Rules leverage `RuleContext` to access notebook internals and query semantic relationships between cells and variables.

---

### Diagnostic Model

Lint diagnostics are modeled in `marimo/_lint/diagnostic.py` as instances of the `Diagnostic` class. Each diagnostic contains:

- `code`: Rule code identifying the source rule.
- `message`: Descriptive message for the issue.
- `severity`: One of the severity enums (`BREAKING`, `RUNTIME`, `FORMATTING`, or `WASM` for WebAssembly warnings).
- `location`: Precise position information including line/column and optionally cell ID.
- `fix`: Optional autofix data describing how to repair the problem.

Diagnostics form the main output of the linting process and are aggregated across rules for CLI or editor presentation.

---

## Rule Categories and Example Checks

Marimo organizes its lint rules into three main categories, corresponding to prefixes in their rule codes:

```mermaid
graph TD
    RuleCategories["Rule Categories"]
    BreakingMB["Breaking (MB)"]
    RuntimeMR["Runtime (MR)"]
    FormattingMF["Formatting (MF)"]

    RuleCategories --> BreakingMB
    RuleCategories --> RuntimeMR
    RuleCategories --> FormattingMF

    BreakingMB --> MBRules["Rules in marimo/_lint/rules/breaking"]
    RuntimeMR --> MRRrules["Rules in marimo/_lint/rules/runtime"]
    FormattingMF --> MFRules["Rules in marimo/_lint/rules/formatting"]

    MBRules --> LintRule
    MRRrules --> LintRule
    MFRules --> LintRule
```

### 1. Breaking Rules (`MB`)

- Detect cycles or invalid edges in the reactive dependency graph.
- Flag variables or functions defined multiple times across cells.
- Enforce API constraints on decorators and reactive cell usage.

These errors prevent correct notebook execution and must be fixed before running.

### 2. Runtime Rules (`MR`)

- Identify potentially unsafe runtime constructs and operations.
- Warn on imports such as `import *`.
- Catch runtime incompatible API or environment usage.

Runtime rules reduce bugs and undefined behavior but may not halt execution immediately.

### 3. Formatting Rules (`MF`)

- Enforce consistent code style and formatting.
- Detect empty or unused cells.
- Identify duplicated decorators or other stylistic issues.

Formatting rules improve code clarity and are usually autofixable.

---

## Implementation: Static Analysis Pipeline

The lint system relies on the AST extractor and the notebook serialization intermediate representation:

```mermaid
graph LR
    RawSource["Raw Notebook Source (.py)"]
    ASTModule["Python ast.Module"]
    Extractor["Extractor (AST visitor)"]

    CellsList["list[CellDef]"]
    ViolationsList["list[Violation]"]
    NotebookIR["NotebookSerialization (cells + violations)"]

    RuleEngine["RuleEngine - executes each LintRule"]
    DiagnosticsList["list[Diagnostic]"]

    RawSource --> ASTModule
    ASTModule --> Extractor
    Extractor --> CellsList
    Extractor --> ViolationsList
    CellsList --> NotebookIR
    ViolationsList --> NotebookIR
    NotebookIR --> RuleEngine
    RuleEngine --> DiagnosticsList
```

Detailed behavior:

1. Marimo parses the notebook file `.py` as a Python AST `Module`.
2. A custom `Extractor` visits the AST, extracting cell definitions and parsing violations.
3. Extracted data is encapsulated in a `NotebookSerialization` which serves as the core IR.
4. The `RuleEngine` iterates over registered lint rules, providing the serialization via `RuleContext`.
5. Each rule inspects node details, reactive graph data, and metadata to generate diagnostics.

---

## Rule Registration and CLI Integration

- Lint rules are implemented as classes under `marimo/_lint/rules/`.
- Active rules are registered in the `RULE_CODES` dictionary inside `marimo/_lint/rules/__init__.py`.
- The marimo CLI (`marimo check`) accepts `--select` and `--ignore` options for targeting rules.
- The CLI supports a `--fix` flag to apply automatic corrections with fixable rules.
- Per-notebook lint configuration can be specified via PEP 723 inline script metadata under `[tool.marimo.lint]`.

This modular system supports flexible linting policies and gradual rule additions.

---

## How to Add New Lint Rules

To add a new lint rule to marimo, follow these steps:

1. **Implement the Rule**

   Create a new class subclassing `LintRule` inside `marimo/_lint/rules/`. Define:

   - A unique rule `code` (e.g., `"MB099"`).
   - A descriptive `name` and set the `severity`.
   - Override the `check(ctx: RuleContext)` method to implement analysis logic. Return a list of `Diagnostic` instances.
   - Optionally set `fixable = True` if the rule supports automatic fixes.

2. **Register the Rule**

   Add the rule class to the `RULE_CODES` dictionary in `marimo/_lint/rules/__init__.py` so it is discoverable by the linter.

3. **Write Tests**

   Create tests to validate the detection of violations and correctness of proposed fixes on sample notebook data.

4. **Document**

   Add documentation explaining the rationale, category, and examples to help users understand and address the rule.

5. **Run and Verify**

   Use the CLI with `marimo check` to test the rule interactively and verify diagnostics in real notebooks.

---

## Summary

Marimo's notebook linting system is a structured, extensible static analysis engine designed to:

- Enforce notebook correctness and reactive graph integrity (`MB` Breaking rules).
- Warn about potentially unsafe runtime behaviors (`MR` Runtime rules).
- Maintain clean code style and formatting (`MF` Formatting rules).
- Provide a shared base class and rich context object for rule authors.
- Produce diagnostics with precise source locations and optional autofixes.
- Integrate with CLI and notebook metadata for configuration and automation.

---

## Glossary Linking: Natural Language to Key Code Entities

```mermaid
graph TD
    User["User / Developer"]
    MarimoLint["Notebook Linting System\n(marimo/_lint/)"]

    MarimoLint --> LintRule["LintRule Base Class\nmarimo/_lint/rules/base.py"]
    MarimoLint --> RuleContext["RuleContext\nmarimo/_lint/rule_engine.py"]
    MarimoLint --> Diagnostic["Diagnostic Model\nmarimo/_lint/diagnostic.py"]
    MarimoLint --> Linter["Linter Class\nmarimo/_lint/linter.py"]
    MarimoLint --> RuleEngine["RuleEngine\nmarimo/_lint/rule_engine.py"]
    
    User --> CLI["marimo check CLI"]
    CLI --> Linter
    Linter --> RuleEngine
    RuleEngine --> LintRule
    LintRule --> Diagnostic
    Diagnostic -- reports to --> User
```

---

```mermaid
graph TD
    RuleCategories["Rule Categories"]
    BreakingMB["Breaking (MB)"]
    RuntimeMR["Runtime (MR)"]
    FormattingMF["Formatting (MF)"]

    RuleCategories --> BreakingMB
    RuleCategories --> RuntimeMR
    RuleCategories --> FormattingMF

    BreakingMB --> MBRules["Rules in marimo/_lint/rules/breaking"]
    RuntimeMR --> MRRrules["Rules in marimo/_lint/rules/runtime"]
    FormattingMF --> MFRules["Rules in marimo/_lint/rules/formatting"]

    MBRules --> LintRule
    MRRrules --> LintRule
    MFRules --> LintRule
```

---

## Sources

- `marimo/_lint/rules/base.py:10-40`  
- `marimo/_lint/diagnostic.py:6-45`  
- `marimo/_lint/linter.py:77-154`  
- `marimo/_lint/rule_engine.py:17-88`  
- `marimo/_ast/parse.py:99-132`  
- `marimo/_schemas/serialization.py:105-132`  
- `marimo/_lint/__init__.py:26-55`  
- `marimo/_lint/rules/__init__.py:120-134`

---

# Page: Caching and Persistence

# Caching and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/caching.md](docs/api/caching.md)
- [docs/guides/expensive_notebooks.md](docs/guides/expensive_notebooks.md)
- [marimo/_ast/variables.py](marimo/_ast/variables.py)
- [marimo/_cli/cache/__init__.py](marimo/_cli/cache/__init__.py)
- [marimo/_cli/cache/commands.py](marimo/_cli/cache/commands.py)
- [marimo/_runtime/callbacks/cache.py](marimo/_runtime/callbacks/cache.py)
- [marimo/_runtime/cell_lifecycle_item.py](marimo/_runtime/cell_lifecycle_item.py)
- [marimo/_runtime/cell_lifecycle_registry.py](marimo/_runtime/cell_lifecycle_registry.py)
- [marimo/_runtime/exceptions.py](marimo/_runtime/exceptions.py)
- [marimo/_runtime/executor/lifecycles/cached.py](marimo/_runtime/executor/lifecycles/cached.py)
- [marimo/_runtime/primitives.py](marimo/_runtime/primitives.py)
- [marimo/_runtime/side_effect.py](marimo/_runtime/side_effect.py)
- [marimo/_save/__init__.py](marimo/_save/__init__.py)
- [marimo/_save/cache.py](marimo/_save/cache.py)
- [marimo/_save/cache_dirs.py](marimo/_save/cache_dirs.py)
- [marimo/_save/encode.py](marimo/_save/encode.py)
- [marimo/_save/hash.py](marimo/_save/hash.py)
- [marimo/_save/loaders/__init__.py](marimo/_save/loaders/__init__.py)
- [marimo/_save/loaders/json.py](marimo/_save/loaders/json.py)
- [marimo/_save/loaders/lazy.py](marimo/_save/loaders/lazy.py)
- [marimo/_save/loaders/loader.py](marimo/_save/loaders/loader.py)
- [marimo/_save/loaders/memory.py](marimo/_save/loaders/memory.py)
- [marimo/_save/loaders/pickle.py](marimo/_save/loaders/pickle.py)
- [marimo/_save/manifest.py](marimo/_save/manifest.py)
- [marimo/_save/save.py](marimo/_save/save.py)
- [marimo/_save/signing.py](marimo/_save/signing.py)
- [marimo/_save/signing_policy.py](marimo/_save/signing_policy.py)
- [marimo/_save/stores/__init__.py](marimo/_save/stores/__init__.py)
- [marimo/_save/stores/file.py](marimo/_save/stores/file.py)
- [marimo/_save/stores/redis.py](marimo/_save/stores/redis.py)
- [marimo/_save/stores/store.py](marimo/_save/stores/store.py)
- [marimo/_save/stores/tiered.py](marimo/_save/stores/tiered.py)
- [marimo/_save/stubs/__init__.py](marimo/_save/stubs/__init__.py)
- [marimo/_save/stubs/function_stub.py](marimo/_save/stubs/function_stub.py)
- [marimo/_save/stubs/lazy_stub.py](marimo/_save/stubs/lazy_stub.py)
- [marimo/_save/stubs/module_stub.py](marimo/_save/stubs/module_stub.py)
- [tests/_ast/test_demangle_locals.py](tests/_ast/test_demangle_locals.py)
- [tests/_cli/conftest.py](tests/_cli/conftest.py)
- [tests/_cli/test_cli_cache.py](tests/_cli/test_cli_cache.py)
- [tests/_runtime/test_cache_callbacks.py](tests/_runtime/test_cache_callbacks.py)
- [tests/_runtime/test_cached_stage.py](tests/_runtime/test_cached_stage.py)
- [tests/_runtime/test_primitives.py](tests/_runtime/test_primitives.py)
- [tests/_save/loaders/mocks.py](tests/_save/loaders/mocks.py)
- [tests/_save/loaders/test_lazy_signing.py](tests/_save/loaders/test_lazy_signing.py)
- [tests/_save/loaders/test_lazy_wasm.py](tests/_save/loaders/test_lazy_wasm.py)
- [tests/_save/loaders/test_loader.py](tests/_save/loaders/test_loader.py)
- [tests/_save/stores/test_file.py](tests/_save/stores/test_file.py)
- [tests/_save/stores/test_store_config.py](tests/_save/stores/test_store_config.py)
- [tests/_save/stubs/test_lazy_asset_codec.py](tests/_save/stubs/test_lazy_asset_codec.py)
- [tests/_save/stubs/test_module_stub.py](tests/_save/stubs/test_module_stub.py)
- [tests/_save/stubs/test_unhashable_stub.py](tests/_save/stubs/test_unhashable_stub.py)
- [tests/_save/test_cache.py](tests/_save/test_cache.py)
- [tests/_save/test_cache_dirs.py](tests/_save/test_cache_dirs.py)
- [tests/_save/test_encode.py](tests/_save/test_encode.py)
- [tests/_save/test_hash.py](tests/_save/test_hash.py)
- [tests/_save/test_signing_policy.py](tests/_save/test_signing_policy.py)

</details>



This page details marimo’s caching and persistence system—primarily implemented in `mo.cache` and `mo.persistent_cache`. It explains the full pipeline from saving cell outputs keyed by deterministic hashes, loading cached values with multiple loader abstractions, stub-based object serialization, store backends, and cache invalidation mechanisms. This system underpins marimo's reactive execution by avoiding redundant recomputations while maintaining correctness in dynamic notebook environments.

---

## 1. Purpose and Scope

Caching in marimo allows notebook cells or blocks wrapped with `@mo.cache` or `mo.persistent_cache` to save their output data persistently keyed by a content- and context-aware hash. When a cell is re-executed, if the cached result is valid and present, the system restores the cached output instead of re-running the code, dramatically improving performance in workflows involving expensive calculations or data transformations.

Persistence is layered through multiple abstractions—loaders that handle serialization and key lookup, backed by stores interfacing with the physical or remote storage (filesystem, Redis, etc.). The system handles complex nested and recursive Python structures with stubs and signing to ensure safe, reliable restores.

---

## 2. Save / Hash / Encode Pipeline

Caching starts when a decorated function or persistent cache block triggers the saving pipeline, which creates a hash that uniquely identifies the computation and its dependencies.

### 2.1 Pipeline Steps

1. **AST Code Extraction and Analysis**:  
   On first invocation, marimo introspects the cached function using `inspect.signature` and frame inspection to extract the function’s source code and its references in scope—these include variables, functions, and modules accessed during the function's execution context (`_cache_call._set_context`) [marimo/_save/save.py:130-220]().

2. **Hash Computation (`BlockHasher`)**:  
   The `BlockHasher` class receives the notebook cells' AST and the directed graph of dependencies, along with the current scope, to compute a deterministic hash reflecting the function’s code, referenced values, and execution context [marimo/_save/hash.py:140-217]().  
   Different cache types influence what is hashed: `Pure` functions hash code and these references; `ContentAddressed` hashes values of dependencies; and `ExecutionPath` considers the reactive execution graph as part of the hash [marimo/_save/cache.py:51-62]().

3. **Encoding and Serialization**:  
   After function execution generates output variables, marimo encodes these results into a deterministic binary form (`deterministic_dumps`) that handles primitives, complex nested containers, arrays, and special case serialization for UI elements or modules using stubs [marimo/_save/encode.py:150-180]().

4. **Persistence via Loader**:  
   The encoded output bytes are passed to a `Loader`, which requests a `Store` backend to physically write the cache. Keyed by the hash string, the loader handles serialization format, file naming, and any additional indirections (e.g. manifests for lazy loading) [marimo/_save/loaders/loader.py:100-140]().

### 2.2 Diagram: Save / Hash / Encode Pipeline

```mermaid
graph TD
  subgraph "Natural Language Space"
    UserCode["User marks function as @mo.cache / persistent_cache"]
    CodeChange["Code or Variable Dependency Changes"]
  end

  subgraph "Code Entity Space"
    _CacheCall["_cache_call (marimo/_save/save.py)"]
    BlockHasher["BlockHasher (marimo/_save/hash.py)"]
    DeterministicDumps["deterministic_dumps (marimo/_save/encode.py)"]
    Loader["Loader abstraction (marimo/_save/loaders/loader.py)"]
    Store["Store backend (e.g. FileStore)"]
  end

  UserCode -->|calls| _CacheCall
  CodeChange -.->|hash invalidation triggers recomputation| BlockHasher
  _CacheCall -->|code & context analysis| BlockHasher
  BlockHasher -->|create hash key| DeterministicDumps
  DeterministicDumps -->|serialize output| Loader
  Loader -->|save bytes| Store
```

Sources:  
[marimo/_save/save.py:130-220](),  
[marimo/_save/hash.py:140-217](),  
[marimo/_save/encode.py:150-180](),  
[marimo/_save/loaders/loader.py:100-140](),  
[marimo/_save/stores/file.py:15-34]()  

---

## 3. Cache Invalidation and Types

The system supports multiple `CacheType`s which inform how cache validity is computed and when buckets are invalidated.

| CacheType            | Description                                                  | Invalidation Trigger                                         |
|----------------------|--------------------------------------------------------------|-------------------------------------------------------------|
| `Pure`               | Cache depends on function inputs & pure code                 | Function code or argument value changes                      |
| `ContentAddressed`    | Cache keyed on content-dependent references                  | Changes in referenced variable values                        |
| `ExecutionPath`       | Based on notebook execution graph                            | Changes in any reactive cell in ancestor execution path     |
| `ContextExecutionPath`| Like ExecutionPath but includes global execution context      | Changes in execution graph topology or global state         |
| `Deferred`            | Placeholder cache, deferred computation                       | N/A                                                         |
| `Unknown`             | Unclassified/legacy cache type                               | Fallback invalidation                                        |

### 3.1 Hashing Mechanism

`BlockHasher` encapsulates the algorithm to compute hashes by processing ASTs of cells, dependency graph topology, and hashing execution groups (via `hash_cell_execution`) [marimo/_save/hash.py:146-160](). The hash combines bytecode, dependency values, and optionally module pins to detect changes.

### 3.2 Invalidation Flow

When a cell or function executes and produces a new hash that differs from the stored one, the cache is considered stale. The new computation proceeds and stores the new result, invalidating dependent caches downstream. If the hash matches, cached results may be reused.

Sources:  
[marimo/_save/cache.py:51-62](),  
[marimo/_save/hash.py:140-161]()  

---

## 4. Loader Abstractions and Stores

To decouple serialization and storage mediums, marimo defines `Loader` and `Store` classes.

### 4.1 Loader Types

- **MemoryLoader**:  
  Keeps cache data in RAM during a session, using an LRU `OrderedDict` for rapid access [marimo/_save/loaders/memory.py:20-50]().

- **PickleLoader**:  
  Serializes Python objects using `pickle` (binary, general-purpose) [marimo/_save/loaders/pickle.py:12-20]().

- **JsonLoader**:  
  For JSON-serializable objects, supports text-based interchange [marimo/_save/loaders/json.py:12-20]() (note: JSON loader implied in loaders folder, typical).

- **LazyLoader**:  
  Uses a manifest file referencing multiple data blobs, allowing large objects to be stored and lazily loaded in separate files [marimo/_save/loaders/lazy.py:10-30]().

Loaders manage the mapping of a cache `hash` to storage keys, perform validation, and restore objects from stored bytes.

### 4.2 Store Backends

- **FileStore**:  
  Default local filesystem store writing cache files into a `.marimo/__cache__/` directory. Manages directory structure and file naming conventions [marimo/_save/stores/file.py:15-34]().

- **RedisStore**:  
  (Optional) Keeps caches in a Redis database for distributed cache sharing [marimo/_save/stores/redis.py:10-25]() (not shown but part of the system).

- **TieredStore**, **RestStore**:  
  Support combined or remote backends for flexibility [marimo/_save/stores/__init__.py:15-50]().

### 4.3 Diagram: Loader to Store Association

```mermaid
graph LR
  subgraph "marimo/_save/loaders"
    MemoryLoader["MemoryLoader"]
    PickleLoader["PickleLoader"]
    JsonLoader["JsonLoader"]
    LazyLoader["LazyLoader"]
  end

  subgraph "marimo/_save/stores"
    FileStore["FileStore"]
    RedisStore["RedisStore"]
  end

  MemoryLoader -->|In-memory dict| RAM["System Memory"]
  PickleLoader --> FileStore --> Disk["Local Disk"]
  JsonLoader --> FileStore
  LazyLoader --> FileStore
  PickleLoader --> RedisStore
```

Sources:  
[marimo/_save/loaders/memory.py:20-50](),  
[marimo/_save/loaders/pickle.py:12-20](),  
[marimo/_save/loaders/lazy.py:10-30](),  
[marimo/_save/stores/file.py:15-34](),  
[marimo/_save/stores/__init__.py:15-60]()  

---

## 5. Stubs and Signing in Serialization

### 5.1 Purpose of Stubs

Marimo avoids persisting large or unserializable objects directly by replacing them with **stubs** in the cache metadata. Stubs are lightweight serializable representations that can reconstruct or lazily load the original objects on restore.

Examples include:  
- `ModuleStub` for modules  
- `FunctionStub` for wrapped/referenced functions  
- `UIElementStub` for UI objects  
- Lazy-loading stubs for deferred objects [marimo/_save/stubs/__init__.py]().

### 5.2 Restoring from Stubs

The `Cache.restore` method (in the `Cache` class) traverses cached metadata and recursively replaces stubs with actual live objects, safely handling circular references and dependencies, ensuring the restored scope resembles the original execution environment [marimo/_save/cache.py:170-215]().

### 5.3 Signing and Security

To prevent untrusted or malicious code execution during cache restores (for example, via unsafe `pickle.loads`), marimo supports **cache signing**:

- A `SigningPolicy` defines whether cache entries must be signed and how verification is enforced [marimo/_save/signing_policy.py]().

- Functions like `attempt_signed_bytes` handle signing cache bytes during encoding and verifying on load to guarantee integrity and origin trust [marimo/_save/encode.py:20-70]().

- Lazy loaders coordinate this across complex manifest-based cache entries.

This mechanism ensures that caches restored from untrusted origins cannot trigger execution of unexpected code.

Sources:  
[marimo/_save/cache.py:160-215](),  
[marimo/_save/stubs/__init__.py](),  
[marimo/_save/signing_policy.py](),  
[marimo/_save/encode.py:20-70]()  

---

## 6. Persistence and Cache Usage API

### 6.1 `_cache_call` Wrapper

The core cache decorator and persistent cache context internally use the `_cache_call` generic class [marimo/_save/save.py:80-160]():

- Wraps a callable, analyzes its signature and execution context.

- Retrieves or computes the hash key for the function.

- Connects to the loader for a cache attempt.

On function call:

- It requests a cache retrieval from the loader for the computed hash key.

- If a _hit_, it calls `cache.restore` to inject cached variables into the current scope.

- If a _miss_, it executes the function, collects results, updates the cache object (`cache.update`), and saves via the loader.

### 6.2 `persistent_cache` Context Manager

Users typically interact with the persistent cache via a context manager:

```python
with persistent_cache(name="foo") as cache:
    # code whose outputs are cached
```

This delegates to `_cache_call`'s mechanisms and loader storage, providing convenient in-block caching with automatic save and restore.

### 6.3 Cache Update and Restore Cycle

- **Restore**: Cached variables and meta information are safely restored into the execution scope, handling stub deserialization and maintaining object graph integrity.

- **Update**: After code execution, values are traversed and replaced with stubs or serialized forms before persisting to ensure safe and efficient storage.

Sources:  
[marimo/_save/save.py:270-340](),  
[marimo/_save/cache.py:170-215](),  
[marimo/_save/loaders/loader.py:100-150]()  

---

## 7. Cache Invalidation and State Management

marimo manages cache-related state in a global per-runtime `CacheState` singleton:

- Holds the current cache `Store` backend, signing policy, cached hash memoization, active lazy loaders, and lists of poisoned or stale cache keys, all scoped to the runtime session [marimo/_save/cache.py:70-95]().

- Maintains a `hash_memo` dictionary memoizing content hashes of notebook cells to avoid expensive recomputation.

### 7.1 Cache Poisoning and Staleness

- `poisoned_keys`: set of cache keys detected as corrupted or invalid, preventing reuse.

- `stale_keys`: keys invalidated due to code or data changes, flagged for re-execution.

- The lifecycle item `HashMemoCleanup` clears these memo caches when dependencies or source cells re-execute to enforce consistency [marimo/_save/cache.py:107-130]().

Sources:  
[marimo/_save/cache.py:70-130]()  

---

## Summary

marimo's caching and persistence subsystem orchestrates:

- Intelligent, context-aware hashing based on code, dependency graph, and execution context.

- Safe save and restore pipelines using loaders and stores with flexible serialization including stub-based object proxies.

- Secure cache signing policies to prevent malicious code execution on restore.

- Session and execution state tracking to maintain cache correctness during reactive notebook evaluation.

The design supports performant, reactive notebook execution by minimizing redundant recomputation while preserving correctness and security.

---

# Appendix: Key Classes and Functions

| Name                | Location                         | Role                                                  |
|---------------------|---------------------------------|-------------------------------------------------------|
| `_cache_call`        | `marimo/_save/save.py:80-160`   | Decorator + context wrapper implementing cache logic. |
| `BlockHasher`        | `marimo/_save/hash.py:140-217`  | Computes deterministic code and dependency hashes.   |
| `Cache`              | `marimo/_save/cache.py:170-215` | Main cache object holding variables and meta data.    |
| `CacheState`         | `marimo/_save/cache.py:70-95`   | Runtime cache management per session.                  |
| `Loader`             | `marimo/_save/loaders/loader.py`| Abstract loader interface for cache serialization.    |
| `FileStore`          | `marimo/_save/stores/file.py`   | Filesystem-backed persistent storage for caches.      |
| `MemoryLoader`       | `marimo/_save/loaders/memory.py`| In-memory fast cache loader.                           |
| `PickleLoader`       | `marimo/_save/loaders/pickle.py`| Binary pickle serialization cache loader.             |
| `LazyLoader`         | `marimo/_save/loaders/lazy.py`  | Manifest-based lazy loading with blob references.     |
| `UIElementStub`      | `marimo/_save/stubs/ui_element_stub.py`| Serialization stub for UI elements.               |
| `SigningPolicy`      | `marimo/_save/signing_policy.py`| Defines cache signature requirements and verification.|

---

Sources Summary:

- marimo/_save/save.py:80-220  
- marimo/_save/hash.py:140-217  
- marimo/_save/cache.py:50-130,170-215  
- marimo/_save/loaders/loader.py:90-150  
- marimo/_save/loaders/memory.py:20-50  
- marimo/_save/loaders/pickle.py:12-20  
- marimo/_save/loaders/lazy.py:10-30  
- marimo/_save/stores/file.py:15-34  
- marimo/_save/encode.py:150-180  
- marimo/_save/stubs/__init__.py  
- marimo/_save/signing_policy.py

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [docs/guides/configuration/runtime_configuration.md](docs/guides/configuration/runtime_configuration.md)
- [docs/guides/configuration/theming.md](docs/guides/configuration/theming.md)
- [docs/security.md](docs/security.md)
- [frontend/src/components/app-config/user-config-form.tsx](frontend/src/components/app-config/user-config-form.tsx)
- [frontend/src/core/config/__tests__/config-schema.test.ts](frontend/src/core/config/__tests__/config-schema.test.ts)
- [frontend/src/core/config/config-schema.ts](frontend/src/core/config/config-schema.ts)
- [marimo/_config/config.py](marimo/_config/config.py)
- [marimo/_config/manager.py](marimo/_config/manager.py)
- [marimo/_config/packages.py](marimo/_config/packages.py)
- [marimo/_config/reader.py](marimo/_config/reader.py)
- [marimo/_config/utils.py](marimo/_config/utils.py)
- [marimo/_messaging/notification.py](marimo/_messaging/notification.py)
- [marimo/_pyodide/bootstrap.py](marimo/_pyodide/bootstrap.py)
- [marimo/_runtime/commands.py](marimo/_runtime/commands.py)
- [marimo/_utils/config/config.py](marimo/_utils/config/config.py)
- [marimo/_utils/scripts.py](marimo/_utils/scripts.py)
- [marimo/_utils/toml.py](marimo/_utils/toml.py)
- [packages/openapi/api.yaml](packages/openapi/api.yaml)
- [packages/openapi/src/api.ts](packages/openapi/src/api.ts)
- [scripts/check_test_filenames.py](scripts/check_test_filenames.py)
- [tests/_cli/test_endpoint.py](tests/_cli/test_endpoint.py)
- [tests/_config/test_config_packages.py](tests/_config/test_config_packages.py)
- [tests/_config/test_config_utils.py](tests/_config/test_config_utils.py)
- [tests/_config/test_manager.py](tests/_config/test_manager.py)
- [tests/_config/test_reader.py](tests/_config/test_reader.py)
- [tests/_server/templates/snapshots/export1.txt](tests/_server/templates/snapshots/export1.txt)
- [tests/_server/templates/snapshots/export2.txt](tests/_server/templates/snapshots/export2.txt)
- [tests/_server/templates/snapshots/export3.txt](tests/_server/templates/snapshots/export3.txt)
- [tests/_server/templates/snapshots/export4.txt](tests/_server/templates/snapshots/export4.txt)
- [tests/_server/templates/snapshots/export5.txt](tests/_server/templates/snapshots/export5.txt)
- [tests/_server/templates/snapshots/export6.txt](tests/_server/templates/snapshots/export6.txt)
- [tests/_server/templates/test_templates.py](tests/_server/templates/test_templates.py)
- [tests/_session/app_host/test_app_host.py](tests/_session/app_host/test_app_host.py)
- [tests/_session/managers/test_app_host_kernel_manager.py](tests/_session/managers/test_app_host_kernel_manager.py)
- [tests/_session/notebook/test_app_file_manager.py](tests/_session/notebook/test_app_file_manager.py)
- [tests/_session/notebook/test_filesystem_storage.py](tests/_session/notebook/test_filesystem_storage.py)
- [tests/_utils/config/__init__.py](tests/_utils/config/__init__.py)
- [tests/_utils/config/test_config_reader.py](tests/_utils/config/test_config_reader.py)
- [tests/_utils/test_scripts.py](tests/_utils/test_scripts.py)

</details>





The configuration system in Marimo provides a comprehensive and flexible mechanism to customize and control the behavior of the Marimo environment. It supports layered configuration from various sources including user settings, project-level config files, runtime environment variables, script overrides, and security-enforced settings. This system ensures that configuration is merged and applied correctly in different contexts such as the backend kernel execution or the frontend UI, while also taking care to handle sensitive secrets securely.

This page documents the main components of the configuration system including the data models (`MarimoConfig`), the discovery and merging of config files, runtime context integration, various supported settings, and how configuration is propagated to the frontend.

---

## 1. Configuration Data Models: `MarimoConfig` and `PartialMarimoConfig`

### `MarimoConfig` and `PartialMarimoConfig`

- The core data structure representing configuration is based on nested Python dictionaries conforming to the `MarimoConfig` type and partial configurations conforming to `PartialMarimoConfig`. These are typed dictionaries describing various configuration sections and options.  
- The configuration schema is strongly typed with default values, documented keys, and supports optional keys for extensibility.
- Examples of config sections include:
  - `completion`: code completion behavior.
  - `runtime`: runtime execution behavior.
  - `display`: UI display preferences.
  - `keymap`: editor key bindings.
  - `ai`: AI/ML related user settings.
  - `package_management`: package manager selection.
  - `save`: autosave and formatting on save.
  - `formatting`: code formatting rules.
  - `server`, `experimental`, `language_servers`, and others.

The structures defined in `marimo/_config/config.py` use `TypedDict` with dataclass-like metadata docstrings, defining keys with specific types and sometimes default or optional values. For example, `RuntimeConfig` includes options for `auto_instantiate`, `auto_reload`, `on_cell_change`, `watcher_on_save`, and others.  
This file also defines enums and literals for key config values, e.g., `"autorun"` or `"lazy"` for reload modes, or `"pip"` and `"uv"` for package managers.  
`merge_config` functions enable deep merging of partial config dicts to create the effective config.  
[marimo/_config/config.py:1-189]()

---

## 2. Configuration File Discovery and Merging

### Overview

Marimo supports layered configuration from multiple sources discovered and merged together by specialized manager classes in `marimo/_config/manager.py`. The merging respects priority rules and a final effective configuration is exposed by `MarimoConfigManager`.

Key sources include:

- User configuration (e.g., user config file),
- Project-level configuration (e.g., `pyproject.toml` inside a project directory),
- Script-level overrides (config embedded in notebooks or scripts),
- Environment variables,
- Security constraints applied last.

### Main Classes and Flow

- `MarimoConfigReader` (abstract base): Defines interface to read a config dict. Provides convenience cached properties that expose config slices, e.g., `.theme`, `.package_manager`.  
- `PartialMarimoConfigReader`: Abstract base for sources that provide partial (override) configurations.

- `MarimoConfigManager`:
  - Constructed with user config manager and multiple partial config sources.
  - Provides `get_config()` to return final merged config = defaults + user config + overrides + security constraints.
  - Security-related partial config managers are merged last to enforce immutable constraints.
  - Supports `get_user_config()`, `get_config_overrides()`, `get_config_defaults()` to access config layers individually.
  - Uses `merge_config` to combine nested dictionaries representing configuration.

- `get_default_config_manager(current_path)` factory:
  - Produces a default manager combining the following partial managers in priority order:
    - `UserConfigManager()`
    - `ProjectConfigManager(current_path)`
    - `ScriptConfigManager(current_path)`
    - `EnvConfigManager()`
    - `SecurityConfigManager()` (merged last)

### Config File Parsing Utilities

- Located mainly in `marimo/_config/reader.py`.
- Support finding nearest `pyproject.toml` with Marimo config sections.
- Reading config dicts and extracting trusted keys.
- Validating config keys via whitelist `ALLOWED_SCRIPT_CONFIG_TOP_KEYS`.
- Masking and removing secrets to protect sensitive data.
- Loading inline config from special script metadata or config fields.

### Merging Priority

1. Defaults from partial configs (under user)
2. User config file (lowest user editable)
3. Overrides from project, script, environment
4. Security partials (highest priority, immutable overrides)

This layered merge ensures user changes take precedence over defaults but can be overridden by project or environment settings, while security settings forcibly override any.

### Diagram: Configuration Sources and Merging Flow

```mermaid
flowchart TD
  A[UserConfigManager] -->|user config| M[MarimoConfigManager]
  B[ProjectConfigManager] -->|project config| M
  C[ScriptConfigManager] -->|script config| M
  D[EnvConfigManager] -->|env vars| M
  E[SecurityConfigManager] -->|security overrides| M
  M -->|merge_config| FinalConfig[Effective MarimoConfig]

  subgraph Config Sources
    A
    B
    C
    D
    E
  end
```

This diagram summarizes the layered config sources merged into the final effective configuration exposed by `MarimoConfigManager`.  
[marimo/_config/manager.py:10-199](), [marimo/_config/reader.py]()

---

## 3. Runtime Context Configuration

The runtime configuration is a subset of the overall config focused on controlling kernel and notebook execution behavior. It is defined under the `runtime` key and includes:

- `auto_instantiate`: If `False`, notebook cells won't auto-run on start.
- `auto_reload`: `"off" | "lazy" | "autorun"` controls re-execution on source file changes.
- `watcher_on_save`: `"lazy" | "autorun"` controls behavior when saving source files.
- `on_cell_change`: `"lazy" | "autorun"` controls dependency re-execution on changed cells.
- `reactive_tests`: run pytest automatically on test cells.
- `output_max_bytes`: max output size to avoid frontend performance issues.
- `std_stream_max_bytes`: max size for standard streams outputs.
- `serve_cached_sessions_in_apps`: whether to initialize apps with cached sessions.
- `default_sql_output`: default SQL output format, e.g., `auto`.
- `default_csv_encoding`: default encoding for CSV exports.
- `pythonpath`: list of directories added to sys.path.
- `dotenv`: list of `.env` files to load environment variables from.
- `show_tracebacks`: whether to show detailed tracebacks in run mode.

The runtime config is exposed via `MarimoConfigReader` properties and injected into runtime components like the kernel context and reactive execution engine.

```mermaid
flowchart LR
  MarimoConfigManager --> RuntimeConfig[RuntimeConfig Subset]
  RuntimeConfig -- used by --> KernelContext
  RuntimeConfig -- informs --> ReactiveExecutionEngine
```

This subset configures critical behavior during notebook runs and code execution.  
[marimo/_config/config.py:130-181]()

---

## 4. Settings and Capabilities

The configuration system encompasses a broad range of settings supporting many functional areas:

### Package Management

- `package_management.manager`: package manager choice from `"pip"`, `"uv"`, `"rye"`, `"poetry"`, `"pixi"`.
- Determines how packages are installed and managed in the environment.

### Editor Completion and UI Behavior

- `completion` config governs completion activation, signature hints, copilot integration, auto-bracket closing, and API keys.
- `keymap` config allows selecting preset keymaps (`default`, `vim`) and key overrides.
- `display` config controls UI themes (`light`, `dark`, `system`), font sizes, dataframe display style, code lens, and default component widths.
- `save` config controls autosave behavior and formatting on save.
- `formatting` config includes line length settings.

### AI Model and Provider Settings

- `ai` config includes enabling AI features, rules for AI completions, max tokens, mode (manual/agent/ask/code_mode), inline tooltip, and provider-specific keys (open_ai, anthropic, azure, github, etc.).
- Custom AI providers are supported with their own config blocks.
- Defines available AI models and runtime usage.

### Experimental and Server Settings

- `experimental`: feature flags for experimental features (e.g., markdown, rtc).
- `server`: controls server behavior such as browser defaults and file symlink following.

### Integration with Frontend UI Capabilities

- Frontend accesses many of these settings to toggle features, set themes, configure editors, and personalize user experience.

---

## 5. How Configuration Reaches the Frontend

The backend serializes the effective configuration into the HTML page served to clients. This config snapshot is exposed as a frozen global object accessible to frontend JavaScript.

### Backend Serialization in Exported HTML

In the exported notebook page HTML, a script tag embeds config as `window.__MARIMO_MOUNT_CONFIG__`:

```html
<script data-marimo="true">
  Object.defineProperty(window, "__MARIMO_MOUNT_CONFIG__", {
    value: Object.freeze({
      filename: "notebook.py",
      cwd: "",
      mode: "read",
      version: "0.0.0",
      serverToken: "token",
      config: { ...merged user config... },
      configOverrides: { ...overrides... },
      appConfig: { sql_output: "auto", width: "compact" },
      ...
    }),
    writable: false,
    configurable: false,
  });
</script>
```

- This object contains all effective configuration seen by the frontend.
- The config is deeply frozen to prevent runtime mutation.

### Frontend Consumption and State Management

- The frontend uses React with Jotai atoms to manage config state.
- `useUserConfig()` hook accesses user config atom.
- `configOverridesAtom` holds config overrides.
- The merged config is exposed through `resolvedMarimoConfigAtom`.
- UI components like `UserConfigForm` read from and write to these atoms.
- When users edit config, changes are asynchronously saved back to the backend.

### Lifecycle and Data Flow Diagram

```mermaid
flowchart LR
  Backend[MarimoConfigManager/backend] -->|serialize| HTMLExport[HTML page]
  HTMLExport -->|window.__MARIMO_MOUNT_CONFIG__| FrontendJS[Frontend JS Runtime]

  FrontendJS --> UserConfigAtom[useUserConfig hook (Jotai)]
  FrontendJS --> OverridesAtom[configOverridesAtom]
  FrontendJS --> ResolvedConfig[resolvedMarimoConfigAtom]

  UserConfigForm[UserConfigForm Component] -- read/write --> UserConfigAtom
  AppConfigForm[AppConfigForm Component] -- read/write --> OverridesAtom

  UserConfigAtom -. save changes via API .-> BackendAPI[Backend API to save user config]
```

This flow illustrates how config flows from backend through HTML injection to frontend data atoms, enabling reactive config editing and persistence.  
[tests/_server/templates/snapshots/export1.txt:24-106](), [frontend/src/components/app-config/user-config-form.tsx:1-216]()

---

## 6. Summary of Key Functions and Classes

| Name                     | Location                      | Role / Description                             |
|--------------------------|-------------------------------|-----------------------------------------------|
| `MarimoConfigManager`    | `marimo/_config/manager.py`   | Main config manager merging user + overrides to provide global config |
| `get_default_config_manager`  | `marimo/_config/manager.py`   | Produces default multi-source config manager given a directory context |
| `PartialMarimoConfigReader` | `marimo/_config/manager.py`   | Abstract base for config source partial readers |
| `read_marimo_config`     | `marimo/_config/reader.py`    | Reads marimo config from pyproject or scripts |
| `allowlist_script_config`| `marimo/_config/reader.py`    | Filters untrusted keys in script config dicts |
| `merge_config`           | `marimo/_config/config.py`    | Deep merge function combining multiple config dicts |
| `UserConfigManager`      | `marimo/_config/manager.py`   | Reads and manages user config file `.marimorc` |
| `ScriptConfigManager`    | `marimo/_config/manager.py`   | Handles inline script-embedded config |
| `EnvConfigManager`       | `marimo/_config/manager.py`   | Applies environment variable based config |
| `SecurityConfigManager`  | `marimo/_config/manager.py`   | Enforces security constraints on config |
| `UserConfigForm`         | `frontend/src/components/app-config/user-config-form.tsx` | React component UI for editing user config |
| `mergeConfig` (frontend) | `frontend/src/core/config/config.ts` | Merges frontend config patches reactively |

---

## 7. Additional Notes

- Marimo config supports [PEP 723](https://peps.python.org/pep-0723/) style inline script config.
- Secrets in configs are masked and removed as needed when exposed to untrusted contexts.
- The layering of config ensures user flexibility while allowing project and environment control.
- Frontend config editing uses the shared schema and validation defined on the backend.
- The runtime context configuration informs many systems such as reactive execution, AI, and package management.

---

# Summary Mermaid Diagram: Configuration System from Natural Language to Code Entities

```mermaid
flowchart LR
  subgraph NaturalLanguageSpace
    A["User Configuration"]
    B["Project Configuration"]
    C["Script-Level Configuration"]
    D["Environment Configuration"]
    E["Security Constraints"]
    F["Runtime Configuration Settings"]
    G["Frontend Configuration UI"]
  end

  subgraph CodeEntitySpace
    UCM["UserConfigManager\n(marimo/_config/manager.py)"]
    PCM["ProjectConfigManager\n(marimo/_config/manager.py)"]
    SCM["ScriptConfigManager\n(marimo/_config/manager.py)"]
    ECM["EnvConfigManager\n(marimo/_config/manager.py)"]
    SCMgr["SecurityConfigManager\n(marimo/_config/manager.py)"]
    MCM["MarimoConfigManager\n(marimo/_config/manager.py)"]

    RR["read_marimo_config\n(marimo/_config/reader.py)"]
    AC["allowlist_script_config\n(marimo/_config/reader.py)"]
    MC["merge_config\n(marimo/_config/config.py)"]

    RUB["RuntimeConfig\n(marimo/_config/config.py)"]
    UCF["UserConfigForm\n(frontend/src/components/app-config/user-config-form.tsx)"]
    FConf["FrontendConfigAtoms\n(frontend/src/core/config/config.ts)"]
  end

  A --> UCM
  B --> PCM
  C --> SCM
  D --> ECM
  E --> SCMgr

  UCM --> MCM
  PCM --> MCM
  SCM --> MCM
  ECM --> MCM
  SCMgr --> MCM

  MCM -->|merge_config| MC
  MCM --> FConf

  RR --> UCM
  AC --> SCM

  MCM --> RUB
  MCM -->|exposed config| G
  G --> UCF
  UCF --> FConf
```

This diagram bridges the natural language understanding of configuration sources and logical configurations with their code entities in the Marimo codebase.  
[marimo/_config/manager.py:10-200](), [marimo/_config/config.py:1-189](), [marimo/_config/reader.py](), [frontend/src/components/app-config/user-config-form.tsx:1-216]()

---

# References

- `marimo/_config/config.py` — Defines the schema and types for the configuration data models.  
- `marimo/_config/manager.py` — Implements config managers, merging, discovery, and saving logic.  
- `marimo/_config/reader.py` — Contains utilities to read and sanitize config files.  
- `frontend/src/components/app-config/user-config-form.tsx` — Frontend UI for user config editing.  
- `tests/_server/templates/snapshots/export1.txt` — HTML export showing embedded config JSON.  

Sources:  
`marimo/_config/config.py`  
`marimo/_config/manager.py`  
`marimo/_config/reader.py`  
`frontend/src/components/app-config/user-config-form.tsx`  
`tests/_server/templates/snapshots/export1.txt`

---

# Page: Frontend Architecture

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

# Page: Frontend Build System and Monorepo

# Frontend Build System and Monorepo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_design_md.yaml](.github/workflows/test_design_md.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DESIGN.md](DESIGN.md)
- [Makefile](Makefile)
- [frontend/.oxlintrc.json](frontend/.oxlintrc.json)
- [frontend/e2e-tests/accessibility.spec.ts](frontend/e2e-tests/accessibility.spec.ts)
- [frontend/e2e-tests/playwright-container-proxy.cjs](frontend/e2e-tests/playwright-container-proxy.cjs)
- [frontend/e2e-tests/visual-regression.container.config.ts](frontend/e2e-tests/visual-regression.container.config.ts)
- [frontend/islands/vite.config.mts](frontend/islands/vite.config.mts)
- [frontend/package.json](frontend/package.json)
- [frontend/src/__tests__/__snapshots__/CellStatus.test.tsx.snap](frontend/src/__tests__/__snapshots__/CellStatus.test.tsx.snap)
- [frontend/src/components/editor/chrome/components/contribute-snippet-button.tsx](frontend/src/components/editor/chrome/components/contribute-snippet-button.tsx)
- [frontend/src/components/editor/output/MarimoTracebackOutput.tsx](frontend/src/components/editor/output/MarimoTracebackOutput.tsx)
- [frontend/src/components/editor/output/VideoOutput.tsx](frontend/src/components/editor/output/VideoOutput.tsx)
- [frontend/src/components/editor/output/__tests__/traceback.test.tsx](frontend/src/components/editor/output/__tests__/traceback.test.tsx)
- [frontend/src/components/editor/output/console/text-rendering.tsx](frontend/src/components/editor/output/console/text-rendering.tsx)
- [frontend/src/components/home/components.tsx](frontend/src/components/home/components.tsx)
- [frontend/src/components/pages/run-page.tsx](frontend/src/components/pages/run-page.tsx)
- [frontend/src/components/static-html/share-modal.tsx](frontend/src/components/static-html/share-modal.tsx)
- [frontend/src/components/static-html/static-banner.tsx](frontend/src/components/static-html/static-banner.tsx)
- [frontend/src/components/tracing/tracing-spec.ts](frontend/src/components/tracing/tracing-spec.ts)
- [frontend/src/components/ui/__tests__/button.test.ts](frontend/src/components/ui/__tests__/button.test.ts)
- [frontend/src/components/ui/__tests__/menu-items.test.ts](frontend/src/components/ui/__tests__/menu-items.test.ts)
- [frontend/src/components/ui/alert-dialog.tsx](frontend/src/components/ui/alert-dialog.tsx)
- [frontend/src/components/ui/badge.tsx](frontend/src/components/ui/badge.tsx)
- [frontend/src/components/ui/button.tsx](frontend/src/components/ui/button.tsx)
- [frontend/src/components/ui/checkbox.tsx](frontend/src/components/ui/checkbox.tsx)
- [frontend/src/components/ui/command.tsx](frontend/src/components/ui/command.tsx)
- [frontend/src/components/ui/context-menu.tsx](frontend/src/components/ui/context-menu.tsx)
- [frontend/src/components/ui/date-input.tsx](frontend/src/components/ui/date-input.tsx)
- [frontend/src/components/ui/dialog.tsx](frontend/src/components/ui/dialog.tsx)
- [frontend/src/components/ui/dropdown-menu.tsx](frontend/src/components/ui/dropdown-menu.tsx)
- [frontend/src/components/ui/links.tsx](frontend/src/components/ui/links.tsx)
- [frontend/src/components/ui/menu-items.tsx](frontend/src/components/ui/menu-items.tsx)
- [frontend/src/components/ui/native-select.tsx](frontend/src/components/ui/native-select.tsx)
- [frontend/src/components/ui/navigation.tsx](frontend/src/components/ui/navigation.tsx)
- [frontend/src/components/ui/popover.tsx](frontend/src/components/ui/popover.tsx)
- [frontend/src/components/ui/range-slider.tsx](frontend/src/components/ui/range-slider.tsx)
- [frontend/src/components/ui/select.tsx](frontend/src/components/ui/select.tsx)
- [frontend/src/components/ui/sheet.tsx](frontend/src/components/ui/sheet.tsx)
- [frontend/src/components/ui/toast.tsx](frontend/src/components/ui/toast.tsx)
- [frontend/src/components/ui/toaster.tsx](frontend/src/components/ui/toaster.tsx)
- [frontend/src/components/ui/tooltip.tsx](frontend/src/components/ui/tooltip.tsx)
- [frontend/src/core/codemirror/completion/__tests__/keymap.test.ts](frontend/src/core/codemirror/completion/__tests__/keymap.test.ts)
- [frontend/src/core/codemirror/completion/accept-on-enter-atom.ts](frontend/src/core/codemirror/completion/accept-on-enter-atom.ts)
- [frontend/src/core/codemirror/completion/keymap.ts](frontend/src/core/codemirror/completion/keymap.ts)
- [frontend/src/core/codemirror/utils.ts](frontend/src/core/codemirror/utils.ts)
- [frontend/src/core/islands/utils.ts](frontend/src/core/islands/utils.ts)
- [frontend/src/css/app/codemirror.css](frontend/src/css/app/codemirror.css)
- [frontend/src/css/globals.css](frontend/src/css/globals.css)
- [frontend/src/utils/__tests__/events.test.ts](frontend/src/utils/__tests__/events.test.ts)
- [frontend/src/utils/events.ts](frontend/src/utils/events.ts)
- [frontend/vite.config.mts](frontend/vite.config.mts)
- [marimo/_smoke_tests/inputs/keyboard_shortcuts.py](marimo/_smoke_tests/inputs/keyboard_shortcuts.py)
- [package.json](package.json)
- [packages/llm-info/package.json](packages/llm-info/package.json)
- [packages/lsp/package.json](packages/lsp/package.json)
- [packages/smart-cells/package.json](packages/smart-cells/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/generate-design-md.ts](scripts/generate-design-md.ts)

</details>



## Purpose and Scope

This page documents marimo's frontend build system and monorepo architecture. It covers the `pnpm` workspace structure, build orchestration via Turbo, Vite configuration (including islands builds), package exports, linting configurations, and the organization of frontend packages. marimo uses a modern TypeScript stack centered around React 19, focusing on a highly reactive UI integrated closely with the Python backend.

**Sources**: [package.json:1-23](), [frontend/package.json:1-22]()

---

## Monorepo Structure

marimo employs a `pnpm` workspace-based monorepo for managing its frontend and supporting packages. The configuration is defined in `pnpm-workspace.yaml`, which describes included packages and enforces dependency overrides for consistency:

- Packages located in `frontend/` and `packages/*` directories are part of the workspace.
- Dependency overrides lock core packages such as `react`, `react-dom`, and `vite` to specific versions to ensure consistency.
- Local patches are applied to some dependencies (e.g., `html-to-image`).
- Peer dependency rules limit certain package versions (e.g., Vite 8 series).

Below is a diagram illustrating the monorepo workspace structure:

```mermaid
graph TB
    Root["Root Workspace<br/>(package.json)"]
    Frontend["@marimo-team/frontend<br/>(frontend/)"]
    OpenAPI["@marimo-team/marimo-api<br/>(packages/openapi/)"]
    LSP["@marimo-team/lsp<br/>(packages/lsp/)"]
    SmartCells["@marimo-team/smart-cells<br/>(packages/smart-cells/)"]
    LLMInfo["@marimo-team/llm-info<br/>(packages/llm-info/)"]
    
    Root --> Frontend
    Root --> OpenAPI
    Root --> LSP
    Root --> SmartCells
    Root --> LLMInfo
    
    Frontend -.->|workspace:*| OpenAPI
    Frontend -.->|workspace:*| SmartCells
    Frontend -.->|workspace:*| LLMInfo
```

### Package Roles

| Package                          | Purpose                                     | Key Technologies                          |
|---------------------------------|---------------------------------------------|------------------------------------------|
| `@marimo-team/frontend`          | Main React notebook interface                | React 19, Jotai, CodeMirror 6, Tailwind CSS 4 |
| `@marimo-team/lsp`               | WebSocket bridge for Language Servers (e.g. Copilot) | TypeScript, tsup, WebSocket, RPC protocols |
| `@marimo-team/smart-cells`       | Parsing library for marimo smart cells (markdown, SQL, etc.) | Lezer parser system, TypeScript         |
| `@marimo-team/marimo-api`        | Generated TypeScript client from OpenAPI specs | OpenAPI TypeScript generation            |
| `@marimo-team/llm-info`           | Metadata for AI providers and models         | TypeScript, JSON schemas                 |

**Sources**: [pnpm-workspace.yaml:1-4](), [frontend/package.json:61-64](), [packages/lsp/package.json:1-15]()

---

## Build Tools and Configuration

### pnpm Workspaces and Overrides

The repository uses `pnpm` as the package manager with workspaces, configured in `pnpm-workspace.yaml`. This file defines workspace packages, dependency overrides, patches, and peer dependency version policies:

- Ensures `react`, `react-dom`, and `vite` are locked to consistent versions across all packages.
- Allows for patching vulnerable or broken third-party packages.
- Enforces allowed versions to prevent downgrades and incompatible versions.
  
This setup guarantees deterministic installs and cohesive dependency versions across the monorepo.

### Task Orchestration with Turbo

marimo uses **Turbo** as a task orchestrator to efficiently run build, lint, test, typechecking, and codegen scripts across all workspace packages in parallel and with caching.

The root `package.json` defines scripts that delegate work to Turbo tasks like:

| Root Script      | Turbo Task        | Description                                |
|------------------|-------------------|--------------------------------------------|
| `pnpm build`     | `turbo build`     | Build all workspace packages                |
| `pnpm typecheck` | `turbo typecheck` | Run type checking across packages           |
| `pnpm test`      | `turbo test`      | Run tests in parallel across packages       |
| `pnpm codegen`   | `turbo run codegen` | Run code generation scripts                   |

Turbo caches previous runs and optimizes task execution order based on dependency graphs, significantly speeding up developer workflows.

**Sources**: [package.json:2-9](), [package.json:15-15](), [pnpm-workspace.yaml:1-54]()

### Vite Configuration

The frontend uses **Vite** as its build tool with custom configuration in `frontend/vite.config.mts` and a specialized config for "Islands" builds in `frontend/islands/vite.config.mts`.

Key points about the Vite config:

- Uses the official React plugin (`@vitejs/plugin-react`), but with an `oxc-transform-react` compiler backend for JSX transformations.
- Includes `vite-plugin-wasm` for enabling WASM assets.
- Defines a custom `htmlDevPlugin` for development mode that:
  - Proxies requests to the Python marimo HTTP server (default port 2718).
  - Injects React development tools (e.g., React Scan) during dev.
  - Handles special proxies for `.well-known` paths and server connection errors gracefully.
  - Copies HTML elements (`title`, `marimo-filename`) from the backend server response to maintain sync.
- Uses environment variables:
  - `NODE_ENV` for dev vs production builds.
  - `PYODIDE` to conditionally insert WASM runtime support.
  - `VITE_MARIMO_VERSION` queried from the marimo CLI version output through child process.
- For production, builds static assets compatible with the Starlette backend server.
- The islands build config disables heavy dependencies via aliases to no-op modules and generates minimal JS+CSS bundles for embedding reactive islands inside static HTML exports.
- Islands build also runs a Python script during development to auto-generate demo HTML preview pages.

```mermaid
sequenceDiagram
    participant Browser
    participant Vite as Vite Dev Server (frontend/vite.config.mts)
    participant Python as marimo Server on port 2718
    
    Browser->>Vite: HTTP GET /
    Vite->>Python: Proxy fetch `/` (index.html)
    Python-->>Vite: Serve HTML with `__MARIMO_MOUNT_CONFIG__` placeholder
    Vite->>Vite: htmlDevPlugin transforms HTML, injects dev scripts
    Vite-->>Browser: Serve transformed index.html
```

**Sources**: [frontend/vite.config.mts:1-195](), [frontend/islands/vite.config.mts:1-149](), [pnpm-workspace.yaml:8-8]()

---

## Frontend Package Details

### `@marimo-team/frontend` Package

This is the main frontend React application located at `frontend/`.

Characteristics:

- Uses React 19 (peer dependency), with Jotai for state management.
- Integrates CodeMirror 6 as the code editor.
- Styling powered by Tailwind CSS 4 configured via `tailwind.config.cjs` and radix-ui colors (imported in `src/css/globals.css`).
- Exposes internal unstable APIs under `./unstable_internal/*` mapped to `src/*`.
- Relies on many dependencies including advanced React ecosystem packages, CodeMirror extensions, AI-related packages, and Radix UI.
- Scripts in `package.json` for dev, build, test, lint, typecheck, Storybook, and islands builds.
- The `files` field ensures only `dist` and `src` directories are packaged.
- Complex dependency tree shows deep integration with internal packages (`marimo-api`, `llm-info`, `smart-cells`) using workspace references.
  
This package is the orchestrating frontend offering the UI shell, editor, cell rendering, kernel connection, and more.

### Islands builds

- The islands build creates a minimal frontend runtime to embed interactive "islands" directly in static HTML pages, used for exports and embedded scenarios.
- Configuration is in `frontend/islands/vite.config.mts`, which:
  - Uses the same React compiler and WASM plugin as main builds.
  - Defines aliases to lightweight stubs (e.g., `SlideCellView` replaced with a no-op) to reduce bundle size.
  - Generates standalone JS and CSS bundles without full dependency overhead.
  - Supports auto-generating a static demo HTML via a Python script during development.
  
This approach allows marimo notebooks to embed reactive widgets in otherwise static content with a small runtime footprint.

**Sources**: [frontend/package.json:1-194](), [frontend/islands/vite.config.mts:1-149]()

---

## Package Export and Dependency Flow

Dependencies between key frontend packages are declared as workspace references to enable local development and exact version matching:

```mermaid
graph LR
    FrontendPkg["@marimo-team/frontend"]
    LLMInfoPkg["@marimo-team/llm-info"]
    OpenAPIPkg["@marimo-team/marimo-api"]
    SmartCellsPkg["@marimo-team/smart-cells"]

    FrontendPkg -->|workspace:*| LLMInfoPkg
    FrontendPkg -->|workspace:*| OpenAPIPkg
    FrontendPkg -->|workspace:*| SmartCellsPkg
```

- The forward workspace links ensure the frontend package uses live versions of internal libraries.
- Each package has isolated build and test pipelines managed by Turbo.
- This tight integration allows rapid iteration and consistent versioning across the stack.

**Sources**: [frontend/package.json:61-64](), [pnpm-workspace.yaml:1-4](), [package.json:1-23]()

---

## Linting Configuration

The frontend uses `oxlint` configured via `.oxlintrc.json` to handle:

- TypeScript and React linting with custom rule sets.
- Includes plugins like `typescript`, `react`, `unicorn`, `jsx-a11y`, and `vitest`.
- Custom marimo rules are enforced, e.g., `"marimo/add-event-listener-object": "error"`.
- Some categories disabled (e.g., `style`, `nursery`) for noise reduction.
- Overrides exist to relax rules in mocks, tests, or config files.
  
Linting is run as part of `make fe-lint` or `pnpm lint` scripts in CI and developer workflows.

**Sources**: [frontend/.oxlintrc.json:1-171](), [Makefile:111-114]()

---

## Summary

marimo's frontend employs a tightly integrated monorepo managed by `pnpm` workspaces and orchestrated with Turbo, allowing parallelized builds, linting, testing, and code generation across multiple interdependent packages.

The main frontend uses React 19, Vite, and advanced integrations like the `oxc` React compiler and WASM plugins, with a custom development plugin injecting backend HTML during dev for smooth iteration and synchronization.

A specialized islands build enables embedding reactive components within static exports with minimal runtime, using strategic dependency aliasing and packaging.

linting configuration with `oxlint` enforces code quality and enforces marimo-specific code style and pattern rules.

This system underpins a scalable, modular, and efficient frontend build architecture tightly synced with marimo's Python backend.

---

**Sources**:  
[package.json:1-23](),  
[pnpm-workspace.yaml:1-54](),  
[frontend/package.json:1-194](),  
[frontend/vite.config.mts:1-195](),  
[frontend/islands/vite.config.mts:1-149](),  
[packages/lsp/package.json:1-29](),  
[packages/smart-cells/package.json:1-37](),  
[packages/llm-info/package.json:1-28](),  
[frontend/.oxlintrc.json:1-171](),  
[Makefile:111-114]()

---

# Page: Code Editor, LSP, and Debugger

# Code Editor, LSP, and Debugger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ui/code_editor.py](examples/ui/code_editor.py)
- [frontend/src/components/buttons/undo-button.tsx](frontend/src/components/buttons/undo-button.tsx)
- [frontend/src/components/charts/tooltip.ts](frontend/src/components/charts/tooltip.ts)
- [frontend/src/components/editor/actions/useConfigActions.tsx](frontend/src/components/editor/actions/useConfigActions.tsx)
- [frontend/src/components/editor/alerts/connecting-alert.tsx](frontend/src/components/editor/alerts/connecting-alert.tsx)
- [frontend/src/components/editor/alerts/floating-alert.tsx](frontend/src/components/editor/alerts/floating-alert.tsx)
- [frontend/src/components/editor/alerts/stdin-blocking-alert.tsx](frontend/src/components/editor/alerts/stdin-blocking-alert.tsx)
- [frontend/src/components/editor/cell/code/__tests__/cell-editor-activity-lifecycle.test.ts](frontend/src/components/editor/cell/code/__tests__/cell-editor-activity-lifecycle.test.ts)
- [frontend/src/components/editor/cell/useDeleteCell.tsx](frontend/src/components/editor/cell/useDeleteCell.tsx)
- [frontend/src/components/editor/chrome/wrapper/footer-items/ai-status.tsx](frontend/src/components/editor/chrome/wrapper/footer-items/ai-status.tsx)
- [frontend/src/components/editor/chrome/wrapper/footer-items/backend-status.tsx](frontend/src/components/editor/chrome/wrapper/footer-items/backend-status.tsx)
- [frontend/src/components/editor/chrome/wrapper/footer-items/copilot-status.tsx](frontend/src/components/editor/chrome/wrapper/footer-items/copilot-status.tsx)
- [frontend/src/components/editor/chrome/wrapper/footer-items/rtc-status.tsx](frontend/src/components/editor/chrome/wrapper/footer-items/rtc-status.tsx)
- [frontend/src/components/editor/controls/command-palette.tsx](frontend/src/components/editor/controls/command-palette.tsx)
- [frontend/src/components/editor/controls/notebook-menu-dropdown.tsx](frontend/src/components/editor/controls/notebook-menu-dropdown.tsx)
- [frontend/src/components/editor/controls/shutdown-button.tsx](frontend/src/components/editor/controls/shutdown-button.tsx)
- [frontend/src/components/editor/documentation.css](frontend/src/components/editor/documentation.css)
- [frontend/src/components/editor/inputs/Inputs.styles.ts](frontend/src/components/editor/inputs/Inputs.styles.ts)
- [frontend/src/components/editor/stdin-blocking-alert.tsx](frontend/src/components/editor/stdin-blocking-alert.tsx)
- [frontend/src/components/find-replace/find-replace.tsx](frontend/src/components/find-replace/find-replace.tsx)
- [frontend/src/components/icons/copy-icon.tsx](frontend/src/components/icons/copy-icon.tsx)
- [frontend/src/components/icons/loading-ellipsis.tsx](frontend/src/components/icons/loading-ellipsis.tsx)
- [frontend/src/components/shortcuts/renderShortcut.tsx](frontend/src/components/shortcuts/renderShortcut.tsx)
- [frontend/src/core/codemirror/completion/Autocompleter.ts](frontend/src/core/codemirror/completion/Autocompleter.ts)
- [frontend/src/core/codemirror/completion/__tests__/hints.test.ts](frontend/src/core/codemirror/completion/__tests__/hints.test.ts)
- [frontend/src/core/codemirror/completion/completer.ts](frontend/src/core/codemirror/completion/completer.ts)
- [frontend/src/core/codemirror/completion/hints.ts](frontend/src/core/codemirror/completion/hints.ts)
- [frontend/src/core/codemirror/config/extension.ts](frontend/src/core/codemirror/config/extension.ts)
- [frontend/src/core/codemirror/copilot/__tests__/copilot.test.ts](frontend/src/core/codemirror/copilot/__tests__/copilot.test.ts)
- [frontend/src/core/codemirror/copilot/__tests__/getCodes.test.ts](frontend/src/core/codemirror/copilot/__tests__/getCodes.test.ts)
- [frontend/src/core/codemirror/copilot/__tests__/language-server.test.ts](frontend/src/core/codemirror/copilot/__tests__/language-server.test.ts)
- [frontend/src/core/codemirror/copilot/__tests__/transport.test.ts](frontend/src/core/codemirror/copilot/__tests__/transport.test.ts)
- [frontend/src/core/codemirror/copilot/client.ts](frontend/src/core/codemirror/copilot/client.ts)
- [frontend/src/core/codemirror/copilot/copilot-config.tsx](frontend/src/core/codemirror/copilot/copilot-config.tsx)
- [frontend/src/core/codemirror/copilot/extension.ts](frontend/src/core/codemirror/copilot/extension.ts)
- [frontend/src/core/codemirror/copilot/getCodes.ts](frontend/src/core/codemirror/copilot/getCodes.ts)
- [frontend/src/core/codemirror/copilot/language-server.ts](frontend/src/core/codemirror/copilot/language-server.ts)
- [frontend/src/core/codemirror/copilot/state.ts](frontend/src/core/codemirror/copilot/state.ts)
- [frontend/src/core/codemirror/copilot/transport.ts](frontend/src/core/codemirror/copilot/transport.ts)
- [frontend/src/core/codemirror/copilot/types.ts](frontend/src/core/codemirror/copilot/types.ts)
- [frontend/src/core/codemirror/find-replace/extension.ts](frontend/src/core/codemirror/find-replace/extension.ts)
- [frontend/src/core/codemirror/find-replace/navigate.ts](frontend/src/core/codemirror/find-replace/navigate.ts)
- [frontend/src/core/codemirror/find-replace/query.ts](frontend/src/core/codemirror/find-replace/query.ts)
- [frontend/src/core/codemirror/find-replace/state.ts](frontend/src/core/codemirror/find-replace/state.ts)
- [frontend/src/core/codemirror/language/__tests__/extension.test.ts](frontend/src/core/codemirror/language/__tests__/extension.test.ts)
- [frontend/src/core/codemirror/language/__tests__/markdown.test.ts](frontend/src/core/codemirror/language/__tests__/markdown.test.ts)
- [frontend/src/core/codemirror/language/__tests__/utils.test.ts](frontend/src/core/codemirror/language/__tests__/utils.test.ts)
- [frontend/src/core/codemirror/language/extension.ts](frontend/src/core/codemirror/language/extension.ts)
- [frontend/src/core/codemirror/language/languages/python.ts](frontend/src/core/codemirror/language/languages/python.ts)
- [frontend/src/core/codemirror/language/types.ts](frontend/src/core/codemirror/language/types.ts)
- [frontend/src/core/codemirror/lsp/__tests__/markdown-renderer.test.ts](frontend/src/core/codemirror/lsp/__tests__/markdown-renderer.test.ts)
- [frontend/src/core/codemirror/lsp/__tests__/notebook-lsp.test.ts](frontend/src/core/codemirror/lsp/__tests__/notebook-lsp.test.ts)
- [frontend/src/core/codemirror/lsp/federated-lsp.ts](frontend/src/core/codemirror/lsp/federated-lsp.ts)
- [frontend/src/core/codemirror/lsp/lens.ts](frontend/src/core/codemirror/lsp/lens.ts)
- [frontend/src/core/codemirror/lsp/markdown-renderer.ts](frontend/src/core/codemirror/lsp/markdown-renderer.ts)
- [frontend/src/core/codemirror/lsp/notebook-lsp.ts](frontend/src/core/codemirror/lsp/notebook-lsp.ts)
- [frontend/src/core/codemirror/lsp/transports.ts](frontend/src/core/codemirror/lsp/transports.ts)
- [frontend/src/core/codemirror/lsp/types.ts](frontend/src/core/codemirror/lsp/types.ts)
- [frontend/src/core/codemirror/lsp/utils.ts](frontend/src/core/codemirror/lsp/utils.ts)
- [frontend/src/core/config/capabilities.ts](frontend/src/core/config/capabilities.ts)
- [frontend/src/core/lsp/__tests__/transport.test.ts](frontend/src/core/lsp/__tests__/transport.test.ts)
- [frontend/src/core/lsp/transport.ts](frontend/src/core/lsp/transport.ts)
- [frontend/src/core/network/connection.ts](frontend/src/core/network/connection.ts)
- [frontend/src/core/rtc/state.ts](frontend/src/core/rtc/state.ts)
- [frontend/src/core/websocket/connection-utils.ts](frontend/src/core/websocket/connection-utils.ts)
- [frontend/src/plugins/impl/CodeEditorPlugin.tsx](frontend/src/plugins/impl/CodeEditorPlugin.tsx)
- [frontend/src/plugins/impl/code/any-language-editor.tsx](frontend/src/plugins/impl/code/any-language-editor.tsx)
- [frontend/tailwind.config.cjs](frontend/tailwind.config.cjs)
- [marimo/_runtime/complete.py](marimo/_runtime/complete.py)
- [marimo/_smoke_tests/markdown/highlight.py](marimo/_smoke_tests/markdown/highlight.py)
- [tests/_runtime/snapshots/docstrings_class.txt](tests/_runtime/snapshots/docstrings_class.txt)
- [tests/_runtime/snapshots/docstrings_function.txt](tests/_runtime/snapshots/docstrings_function.txt)
- [tests/_runtime/snapshots/docstrings_function_external.txt](tests/_runtime/snapshots/docstrings_function_external.txt)
- [tests/_runtime/snapshots/docstrings_function_google.txt](tests/_runtime/snapshots/docstrings_function_google.txt)
- [tests/_runtime/snapshots/docstrings_keyword.txt](tests/_runtime/snapshots/docstrings_keyword.txt)
- [tests/_runtime/snapshots/docstrings_module.txt](tests/_runtime/snapshots/docstrings_module.txt)
- [tests/_runtime/test_complete.py](tests/_runtime/test_complete.py)

</details>



This document provides an in-depth technical exploration of marimo's integration of CodeMirror for code editing, its Language Server Protocol (LSP) WebSocket bridge supporting services like Copilot and Basedpyright, and the interactive debugger UI. It focuses on the underlying implementation, data flows, core abstractions, and key functions/classes that power these capabilities.

---

## CellEditor Component and Lifecycle

Marimo’s notebook cells embed the `CellEditor` React component which wraps a CodeMirror 6 editor instance. This component handles CodeMirror view creation, dynamic extension assembly, and lifecycle management to provide a responsive editing experience.

- Maintains imperative references:
  - `editorViewRef: React.RefObject<EditorView>` points to the CodeMirror editor instance.
  - `editorViewParentRef: React.RefObject<HTMLDivElement>` points to the container DOM element for the editor.
- Extensions (language support, keymaps, completions, LSP, reactive references) are assembled dynamically.
- On mount, `CellEditor` creates a new `EditorView` with an `EditorState` composed of these extensions.
- When extension inputs change, a reconfiguration effect updates the editor via `view.dispatch({ effects: reconfigure })` without full recreation.

### CellEditor Lifecycle Flow

```mermaid
graph TD
    subgraph "CellEditor Component"
        CellEditorInternal["CellEditorInternal"]
        editorViewRef["editorViewRef: React.RefObject<EditorView>"]
        editorViewParentRef["editorViewParentRef: React.RefObject<HTMLDivElement>"]
        extensions["extensions: Extension[]"]
    end
    
    subgraph "Initialization Handlers"
        setupCodeMirror["setupCodeMirror(opts)"]
        EditorView_create["new EditorView()"]
        EditorState_create["EditorState.create()"]
    end
    
    subgraph "Extension Assembly"
        cellBundle["cellBundle()"]
        adaptiveLanguageConfiguration["adaptiveLanguageConfiguration()"]
        keymapBundle["keymapBundle()"]
    end
    
    subgraph "Lifecycle Triggers"
        useEffect_mount["useEffect(mount, [editorViewParentRef])"]
        useEffect_update["useEffect(reconfigure, [extensions])"]
    end
    
    CellEditorInternal --> extensions
    CellEditorInternal --> useEffect_mount
    CellEditorInternal --> useEffect_update
    
    extensions --> setupCodeMirror
    setupCodeMirror --> cellBundle
    setupCodeMirror --> adaptiveLanguageConfiguration
    setupCodeMirror --> keymapBundle
    
    useEffect_mount --> EditorState_create
    useEffect_mount --> EditorView_create
    useEffect_update --> dispatch_reconfigure["view.dispatch({effects: reconfigure})"]
    
    EditorView_create --> editorViewRef
```

This tightly-coupled React integration ensures that editor features stay up to date with current configuration, language modes, and UI state.

**Sources:**  
[frontend/src/components/editor/cell/code/cell-editor.tsx:114-115](), [frontend/src/components/editor/cell/code/cell-editor.tsx:194-202](), [frontend/src/core/codemirror/cm.ts:141-157]()

---

## CodeMirror Setup and Extension Assembly

Core to marimo’s editing environment is the `setupCodeMirror()` function, which composes a comprehensive array of CodeMirror 6 extensions tailored for notebook cells.

These extensions include:

- Basic editor UI elements (line numbers, selections)
- Keymaps (Default and Vim modes)
- Cell-specific configuration and state
- Language adapters supporting Python, SQL, Markdown
- LSP tooltips and go-to-definition
- AI-powered completions and GitHub Copilot integration
- Reactive references and specialized navigations within notebook cells

### Extension Assembly Architecture

```mermaid
graph TD
    subgraph "setupCodeMirror"
        setupCodeMirror["setupCodeMirror(opts)"]
        CodeMirrorSetupOpts["CodeMirrorSetupOpts"]
    end
    
    subgraph "Core Bundles"
        basicBundle["basicBundle(opts)"]
        keymapBundle["keymapBundle(keymapConfig, hotkeys)"]
        cellBundle["cellBundle({cellId, cellActions})"]
    end
    
    subgraph "Language & LSP"
        cellConfigExtension["cellConfigExtension()"]
        adaptiveLanguageConfiguration["adaptiveLanguageConfiguration()"]
        hintTooltip["hintTooltip(lspConfig)"]
    end
    
    subgraph "AI & Navigation"
        copilotBundle["copilotBundle()"]
        aiExtension["aiExtension()"]
        goToDefinitionBundle["goToDefinitionBundle()"]
        reactiveReferencesBundle["reactiveReferencesBundle()"]
    end
    
    CodeMirrorSetupOpts --> setupCodeMirror
    setupCodeMirror --> basicBundle
    setupCodeMirror --> keymapBundle
    setupCodeMirror --> cellBundle
    setupCodeMirror --> cellConfigExtension
    setupCodeMirror --> adaptiveLanguageConfiguration
    setupCodeMirror --> copilotBundle
    setupCodeMirror --> aiExtension
    setupCodeMirror --> hintTooltip
    setupCodeMirror --> goToDefinitionBundle
    setupCodeMirror --> reactiveReferencesBundle
```

### Extension Categories and Purpose

| Category           | Extensions                                   | Purpose                                                         |
|--------------------|----------------------------------------------|-----------------------------------------------------------------|
| **Core Editor**      | `basicBundle`, `keymapBundle`                | Provide foundational UI like line numbers, selection, keymaps.  |
| **Cell Logic**       | `cellBundle`, `cellConfigExtension`          | Manage cell state facets, IDs, and configuration.               |
| **Language Support** | `adaptiveLanguageConfiguration`              | Dynamic language modes for Python, SQL, Markdown editing.       |
| **LSP Features**     | `hintTooltip`, `goToDefinitionBundle`        | Showing hover documentation and go-to-definition in cells.     |
| **AI Integrations**  | `copilotBundle`, `aiExtension`                | GitHub Copilot inline completions and AI-assisted coding.       |
| **Reactivity**       | `reactiveReferencesBundle`                    | Track reactive variables, enable reactive hover/navigation.     |

This modular extension setup allows marimo to maintain a rich editing environment adaptable per cell and context.

**Sources:**  
[frontend/src/core/codemirror/cm.ts:141-202](), [frontend/src/core/codemirror/cm.ts:219-230]()

---

## LSP WebSocket Bridge: Backend and Frontend Clients

Marimo provides seamless language intelligence by managing backend LSP language servers and bridging them to the frontend via WebSockets.

### Backend LSP Server Supervision and Communication

The backend `BaseLspServer` class, declared in `marimo/_server/lsp.py`, orchestrates external LSP servers as supervised subprocesses:

- **Process Launch**: Uses `subprocess.Popen` with `start_new_session=True` on UNIX-like systems to avoid orphaned child processes, crucial especially for Node.js-based servers like Copilot [marimo/_server/lsp.py:103-119]().
- **Server Validation**: Validates the binary presence asynchronously before launch [marimo/_server/lsp.py:74-91]().
- **Port Readiness Polling**: After startup, polls to ensure the TCP server port is open, preventing race conditions in frontend WebSocket connections [marimo/_server/lsp.py:152-171]().
- **Health Monitoring**: A background async task monitors process health, detects crashes, and updates status/alerts [marimo/_server/lsp.py:178-186]().
- **Graceful Shutdown**: Sends termination signals to entire process groups for clean shutdown, with fallback kill on timeout [tests/_server/test_lsp.py:72-112]().

Implemented LSP servers include `BasedpyrightServer`, `CopilotLspServer`, and `TyServer`—all subclasses of `BaseLspServer`.

```mermaid
graph TD
    subgraph "marimo LSP Backend"
        BaseLspServer["BaseLspServer (marimo/_server/lsp.py)"]
        monitor_health["_monitor_process_health()"]
        start_internal["_start_internal()"]
    end

    subgraph "Subprocess Layer"
        Popen["subprocess.Popen"]
        LSP_Process["LSP Server Binary (e.g. basedpyright)"]
    end

    subgraph "Implemented Servers"
        BasedpyrightServer["BasedpyrightServer"]
        CopilotLspServer["CopilotLspServer"]
        TyServer["TyServer"]
    end

    start_internal --> Popen
    Popen --> LSP_Process
    BaseLspServer --> monitor_health
    BasedpyrightServer -- inherits --> BaseLspServer
    CopilotLspServer -- inherits --> BaseLspServer
```

---

### Frontend NotebookLanguageServerClient and Snapshotting

On the frontend, marimo wraps a `NotebookLanguageServerClient` around raw LSP clients to support multi-cell notebooks:

- **Snapshotting & Document Merging**: Uses `createNotebookLens` to merge multiple cell codes, each identified by a `CellId`, into a unified virtual document. This lens manages per-cell line offsets to translate positions between notebook cells and the merged document for LSP protocols [frontend/src/core/codemirror/lsp/notebook-lsp.ts:1-218]().
- **Forwarding Requests**: Routes LSP requests and notifications per cell while maintaining versioned snapshots.
- **Documentation Normalization**: Processes hover docs and completion item docs to support markdown and math rendering.
- **Diagnostic Tracking**: Maintains seen cell URIs to clear diagnostics and avoid memory leaks.

Snapshot internals:

```mermaid
graph LR
    CellCodes["Notebook cellCodes (CellId → string)"]
    NotebookLens["NotebookLens (mergedText, lineOffsets)"]
    LSPClient["LSP Client (NotebookLanguageServerClient)"]
    
    CellCodes --> NotebookLens
    NotebookLens --> LSPClient
```

This allows a seamless LSP experience over cells as if editing one file.

---

## Language Adapter System for Multilanguage Cells

Marimo supports multi-language editing within a single notebook cell (Python, SQL, Markdown) through a language adapter abstraction:

- Cells are saved as Python code embedding other languages syntactically (e.g., `mo.sql(f"""...""")`, `mo.md("""...""")`).
- The editor presents an isolated inner document of the embedded language (SQL, Markdown), hiding wrapping Python calls.
- The adapter manages transformations:
  - `transformIn` extracts the inner embedded language code for editing.
  - `transformOut` converts inner edits back into Python wrappers for storage.
- Switching languages uses the `switchLanguage` function, dispatching a CodeMirror effect to update language mode and content.
- Markdown adapter handles auto-imports and supports multi-quote escapes.

### Language Adapter Data Flow

```mermaid
graph LR
    subgraph "Frontend Editor"
        CM_Code["CodeMirror Document<br/>(Embedded SQL/Markdown)"]
    end

    subgraph "Language Adapters"
        switchLanguage["switchLanguage()"]
        reconfigureLanguageEffect["reconfigureLanguageEffect"]
    end

    subgraph "Python Backend Storage"
        Py_Code["Python Cell Code<br/>(mo.sql / mo.md wrappers)"]
    end

    Py_Code --|transformIn|--> CM_Code
    CM_Code --|transformOut|--> Py_Code
    switchLanguage --> reconfigureLanguageEffect
    reconfigureLanguageEffect --> CM_Code
```

This architecture achieves seamless multilanguage editing with Python script storage.

**Sources:**  
[frontend/src/components/editor/cell/code/cell-editor.tsx:21-26]()  
[frontend/src/components/editor/actions/useCellActionButton.tsx:216-231]()

---

## Keymaps and Navigation

Marimo provides rich keymap support in the notebook editor:

- The `keymapBundle()` centralizes key bindings.
- Vim mode integration via `@replit/codemirror-vim` plugin.
- Custom Vim commands added once globally include:
  - `:w` to save the notebook.
  - `gd` to go to definition.
- Cursor navigation in Normal mode supports moving between cells when at document boundaries using helper functions `isAtStartOfEditor()` and `isAtEndOfEditor()`.
- Navigation commands dispatch updates to Jotai states managing the focused cell.

### Keymap and Vim Mode Architecture

```mermaid
graph TD
    keymapBundle["keymapBundle()"]
    vimKeymapExtension["vimKeymapExtension()"]
    cellKeymaps["cellKeymaps()"]
    VimPlugin["@replit/codemirror-vim"]
    loadVimrcOnce["loadVimrcOnce()"]
    addCustomVimCommandsOnce["addCustomVimCommandsOnce()"]
    navigationHelpers["moveToNextCell(), isAtStartOfEditor(), isAtEndOfEditor()"]

    keymapBundle --> vimKeymapExtension
    vimKeymapExtension --> VimPlugin
    vimKeymapExtension --> loadVimrcOnce
    vimKeymapExtension --> addCustomVimCommandsOnce
    cellKeymaps --> navigationHelpers
```

This layered approach maintains default editor bindings and optionally Vim-style modal editing with notebook-aware commands.

**Sources:**  
[frontend/src/core/codemirror/keymaps/vim.ts:28-113]()  
[frontend/src/core/codemirror/cells/extensions.ts:38-103]()  
[frontend/src/core/codemirror/cells/extensions.ts:175-207]()

---

## Context Menu and Editor Actions

Cells feature a context menu exposing advanced inline editor actions:

| Action               | Implementation Notes                                             | Source                                                        |
|----------------------|-----------------------------------------------------------------|---------------------------------------------------------------|
| Copy Output          | Copies output text from the cell's output DOM node to clipboard.  | [frontend/src/components/editor/cell/cell-context-menu.tsx:68-87]() |
| Paste                | Reads clipboard text and inserts it at editor cursor position.    | [frontend/src/components/editor/cell/cell-context-menu.tsx:97-126]() |
| Image Handling       | When right-click on images, shows copy and download image options.| [frontend/src/components/editor/cell/cell-context-menu.tsx:127-163]() |
| Go to Definition     | Command triggers go-to-definition at cursor with focus suppression.| [frontend/src/components/editor/cell/cell-context-menu.tsx:164-176]() |

Context menu depends on references to editor instances, DOM elements, and editor commands for custom actions.

**Sources:**  
[frontend/src/components/editor/cell/cell-context-menu.tsx:44-61]()  
[frontend/src/components/editor/cell/cell-context-menu.tsx:179-186]()

---

## Summary

Marimo’s advanced editing system integrates:

- **CodeMirror 6** powered notebook cells featuring reactive extensions, multi-language editing, and AI completions.
- A **backend LSP supervisor** launching and managing LSP servers, with a robust WebSocket bridge to the frontend.
- A **frontend notebook LSP client** merging cells into virtual documents supporting language intelligence.
- **Language adapters** enabling seamless editing of embedded SQL and Markdown within Python's `.py` storage.
- **Keymaps and Vim support** tailored to notebook navigation.
- Context menu and editor actions to enhance editor interactivity.

This layered architecture enables a reactive, language-aware Python notebook environment with rich developer experience.

---

# Diagrams Bridging Natural Language Space to Code Entities

### Diagram 1: LSP WebSocket Bridge — From Natural Language Features to Backend and Frontend Classes

```mermaid
graph TB
    NatUser["User requests: code completions, diagnostics, hover info, etc."]
    WSBridge["LSP WebSocket Transport (frontend)"]
    NotebookLSClient["NotebookLanguageServerClient (frontend/src/core/codemirror/lsp/notebook-lsp.ts)"]
    LanguageAdapters["Language Adapters (Python, SQL, Markdown)"]
    
    MarimoServer["marimo/_server/lsp.py: BaseLspServer & subclasses"]
    CopilotServer["CopilotLspServer"]
    BasedpyrightServer["BasedpyrightServer"]
    TyLspServer["TyServer"]
    
    NatUser --> WSBridge
    WSBridge --> NotebookLSClient
    NotebookLSClient --> LanguageAdapters
    NotebookLSClient --> MarimoServer
    MarimoServer --> CopilotServer
    MarimoServer --> BasedpyrightServer
    MarimoServer --> TyLspServer
```

### Diagram 2: CodeMirror Extensions — From Feature Names to Functions/Classes

```mermaid
graph LR
    UserHoverDefs["Hover Tooltips & Go-To-Definition Features"]
    AICompletion["AI Inline Completion & Copilot"]
    KeyboardShortcuts["Keymaps (Default, Vim)"]
    MultilangSupport["Multi-language Editing (Python/SQL/MD)"]
    
    setupCodeMirrorFunc["setupCodeMirror(opts) (frontend/src/core/codemirror/cm.ts)"]
    cellEditorComp["CellEditor Component (frontend/src/components/editor/cell/code/cell-editor.tsx)"]
    copilotExt["copilotBundle() (frontend/src/core/codemirror/copilot/extension.ts)"]
    hintTooltipExt["hintTooltip(lspConfig) (frontend/src/core/codemirror/completion/hints.ts)"]
    goToDefExt["goToDefinitionBundle()"]
    languageAdapters["LanguageAdapter Classes"]
    keymapBundleExt["keymapBundle()"]
    
    UserHoverDefs --> hintTooltipExt
    UserHoverDefs --> goToDefExt
    AICompletion --> copilotExt
    KeyboardShortcuts --> keymapBundleExt
    MultilangSupport --> languageAdapters
    
    cellEditorComp --> setupCodeMirrorFunc
    setupCodeMirrorFunc --> copilotExt
    setupCodeMirrorFunc --> hintTooltipExt
    setupCodeMirrorFunc --> goToDefExt
    setupCodeMirrorFunc --> languageAdapters
    setupCodeMirrorFunc --> keymapBundleExt
```

---

**Sources:**  
- [marimo/_server/lsp.py:63-125]()  
- [tests/_server/test_lsp.py:72-112]()  
- [frontend/src/core/codemirror/lsp/notebook-lsp.ts:1-218]()  
- [frontend/src/components/editor/cell/code/cell-editor.tsx:114-115]()  
- [frontend/src/core/codemirror/cm.ts:141-202]()  
- [frontend/src/core/codemirror/keymaps/vim.ts:28-113]()  
- [frontend/src/core/codemirror/cells/extensions.ts:38-103]()  
- [frontend/src/components/editor/cell/cell-context-menu.tsx:44-61]()

---

# Page: Cell State Management and Rendering

# Cell State Management and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/e2e-tests/slides.spec.ts](frontend/e2e-tests/slides.spec.ts)
- [frontend/src/__mocks__/common.ts](frontend/src/__mocks__/common.ts)
- [frontend/src/components/chat/__tests__/useFileState.test.tsx](frontend/src/components/chat/__tests__/useFileState.test.tsx)
- [frontend/src/components/chat/acp/__tests__/context-utils.test.ts](frontend/src/components/chat/acp/__tests__/context-utils.test.ts)
- [frontend/src/components/chat/acp/common.tsx](frontend/src/components/chat/acp/common.tsx)
- [frontend/src/components/chat/acp/context-utils.ts](frontend/src/components/chat/acp/context-utils.ts)
- [frontend/src/components/chat/acp/session-tabs.tsx](frontend/src/components/chat/acp/session-tabs.tsx)
- [frontend/src/components/editor/RecoveryButton.tsx](frontend/src/components/editor/RecoveryButton.tsx)
- [frontend/src/components/editor/actions/name-cell-input.tsx](frontend/src/components/editor/actions/name-cell-input.tsx)
- [frontend/src/components/editor/actions/types.ts](frontend/src/components/editor/actions/types.ts)
- [frontend/src/components/editor/actions/useCellActionButton.tsx](frontend/src/components/editor/actions/useCellActionButton.tsx)
- [frontend/src/components/editor/cell/CellStatus.tsx](frontend/src/components/editor/cell/CellStatus.tsx)
- [frontend/src/components/editor/cell/cell-actions.tsx](frontend/src/components/editor/cell/cell-actions.tsx)
- [frontend/src/components/editor/cell/cell-context-menu.tsx](frontend/src/components/editor/cell/cell-context-menu.tsx)
- [frontend/src/components/editor/cell/code/cell-editor.tsx](frontend/src/components/editor/cell/code/cell-editor.tsx)
- [frontend/src/components/editor/chrome/panels/components.tsx](frontend/src/components/editor/chrome/panels/components.tsx)
- [frontend/src/components/editor/code/readonly-python-code.tsx](frontend/src/components/editor/code/readonly-python-code.tsx)
- [frontend/src/components/editor/connections/__tests__/add-connection-button.test.tsx](frontend/src/components/editor/connections/__tests__/add-connection-button.test.tsx)
- [frontend/src/components/editor/connections/add-connection-button.tsx](frontend/src/components/editor/connections/add-connection-button.tsx)
- [frontend/src/components/editor/connections/components.tsx](frontend/src/components/editor/connections/components.tsx)
- [frontend/src/components/editor/connections/quick-add-data-sources.tsx](frontend/src/components/editor/connections/quick-add-data-sources.tsx)
- [frontend/src/components/editor/controls/__tests__/notebook-menu-dropdown.test.tsx](frontend/src/components/editor/controls/__tests__/notebook-menu-dropdown.test.tsx)
- [frontend/src/components/editor/controls/command-palette-button.tsx](frontend/src/components/editor/controls/command-palette-button.tsx)
- [frontend/src/components/editor/navigation/__tests__/clipboard.test.ts](frontend/src/components/editor/navigation/__tests__/clipboard.test.ts)
- [frontend/src/components/editor/navigation/clipboard.ts](frontend/src/components/editor/navigation/clipboard.ts)
- [frontend/src/components/editor/renderers/slides-layout/__tests__/compute-slide-cells.test.ts](frontend/src/components/editor/renderers/slides-layout/__tests__/compute-slide-cells.test.ts)
- [frontend/src/components/editor/renderers/slides-layout/__tests__/plugin.test.ts](frontend/src/components/editor/renderers/slides-layout/__tests__/plugin.test.ts)
- [frontend/src/components/editor/renderers/slides-layout/compute-slide-cells.ts](frontend/src/components/editor/renderers/slides-layout/compute-slide-cells.ts)
- [frontend/src/components/editor/renderers/slides-layout/plugin.tsx](frontend/src/components/editor/renderers/slides-layout/plugin.tsx)
- [frontend/src/components/editor/renderers/slides-layout/slides-layout.tsx](frontend/src/components/editor/renderers/slides-layout/slides-layout.tsx)
- [frontend/src/components/editor/renderers/slides-layout/types.ts](frontend/src/components/editor/renderers/slides-layout/types.ts)
- [frontend/src/components/editor/renderers/vertical-layout/__tests__/vertical-layout.test.ts](frontend/src/components/editor/renderers/vertical-layout/__tests__/vertical-layout.test.ts)
- [frontend/src/components/editor/renderers/vertical-layout/utils.ts](frontend/src/components/editor/renderers/vertical-layout/utils.ts)
- [frontend/src/components/editor/renderers/vertical-layout/vertical-layout.tsx](frontend/src/components/editor/renderers/vertical-layout/vertical-layout.tsx)
- [frontend/src/components/scratchpad/scratchpad.tsx](frontend/src/components/scratchpad/scratchpad.tsx)
- [frontend/src/components/slides/__tests__/cell-output-block.test.tsx](frontend/src/components/slides/__tests__/cell-output-block.test.tsx)
- [frontend/src/components/slides/__tests__/compose-slides.test.ts](frontend/src/components/slides/__tests__/compose-slides.test.ts)
- [frontend/src/components/slides/__tests__/minimap-actions.test.tsx](frontend/src/components/slides/__tests__/minimap-actions.test.tsx)
- [frontend/src/components/slides/__tests__/minimap.test.ts](frontend/src/components/slides/__tests__/minimap.test.ts)
- [frontend/src/components/slides/__tests__/slide-cell-view.test.tsx](frontend/src/components/slides/__tests__/slide-cell-view.test.tsx)
- [frontend/src/components/slides/__tests__/slide.test.tsx](frontend/src/components/slides/__tests__/slide.test.tsx)
- [frontend/src/components/slides/compose-slides.ts](frontend/src/components/slides/compose-slides.ts)
- [frontend/src/components/slides/minimap.tsx](frontend/src/components/slides/minimap.tsx)
- [frontend/src/components/slides/reveal-component.tsx](frontend/src/components/slides/reveal-component.tsx)
- [frontend/src/components/slides/reveal-slides.css](frontend/src/components/slides/reveal-slides.css)
- [frontend/src/components/slides/slide-cell-view.tsx](frontend/src/components/slides/slide-cell-view.tsx)
- [frontend/src/components/slides/slide-form.tsx](frontend/src/components/slides/slide-form.tsx)
- [frontend/src/components/slides/slide-notes-editor.tsx](frontend/src/components/slides/slide-notes-editor.tsx)
- [frontend/src/components/slides/slide.tsx](frontend/src/components/slides/slide.tsx)
- [frontend/src/components/slides/slides.css](frontend/src/components/slides/slides.css)
- [frontend/src/components/slides/swiper-component.tsx](frontend/src/components/slides/swiper-component.tsx)
- [frontend/src/components/slides/swiper-slides.css](frontend/src/components/slides/swiper-slides.css)
- [frontend/src/components/sort/SortableCellsProvider.tsx](frontend/src/components/sort/SortableCellsProvider.tsx)
- [frontend/src/core/cells/__tests__/__snapshots__/cells.test.ts.snap](frontend/src/core/cells/__tests__/__snapshots__/cells.test.ts.snap)
- [frontend/src/core/cells/__tests__/cell.test.ts](frontend/src/core/cells/__tests__/cell.test.ts)
- [frontend/src/core/cells/__tests__/cells.test.ts](frontend/src/core/cells/__tests__/cells.test.ts)
- [frontend/src/core/cells/__tests__/names.test.ts](frontend/src/core/cells/__tests__/names.test.ts)
- [frontend/src/core/cells/__tests__/pending-cut-service.test.tsx](frontend/src/core/cells/__tests__/pending-cut-service.test.tsx)
- [frontend/src/core/cells/__tests__/readonly-code-display.test.ts](frontend/src/core/cells/__tests__/readonly-code-display.test.ts)
- [frontend/src/core/cells/__tests__/utils.test.ts](frontend/src/core/cells/__tests__/utils.test.ts)
- [frontend/src/core/cells/cell.ts](frontend/src/core/cells/cell.ts)
- [frontend/src/core/cells/cells.ts](frontend/src/core/cells/cells.ts)
- [frontend/src/core/cells/names.ts](frontend/src/core/cells/names.ts)
- [frontend/src/core/cells/pending-cut-service.ts](frontend/src/core/cells/pending-cut-service.ts)
- [frontend/src/core/cells/readonly-code-display.ts](frontend/src/core/cells/readonly-code-display.ts)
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
- [frontend/src/core/codemirror/language/panel/sql.test.tsx](frontend/src/core/codemirror/language/panel/sql.test.tsx)
- [frontend/src/core/codemirror/language/panel/sql.tsx](frontend/src/core/codemirror/language/panel/sql.tsx)
- [frontend/src/core/codemirror/vim/cursor-visibility.ts](frontend/src/core/codemirror/vim/cursor-visibility.ts)
- [frontend/src/core/vscode/vscode-bindings.ts](frontend/src/core/vscode/vscode-bindings.ts)
- [frontend/src/main.tsx](frontend/src/main.tsx)
- [frontend/src/plugins/layout/carousel/CarouselPlugin.tsx](frontend/src/plugins/layout/carousel/CarouselPlugin.tsx)
- [frontend/src/stories/cell.stories.tsx](frontend/src/stories/cell.stories.tsx)
- [frontend/src/utils/__tests__/id-tree.test.ts](frontend/src/utils/__tests__/id-tree.test.ts)
- [frontend/src/utils/arrays.ts](frontend/src/utils/arrays.ts)
- [frontend/src/utils/id-tree.tsx](frontend/src/utils/id-tree.tsx)
- [marimo/_smoke_tests/carousel.py](marimo/_smoke_tests/carousel.py)
- [marimo/_smoke_tests/slides_examples/kitchen_sink.py](marimo/_smoke_tests/slides_examples/kitchen_sink.py)
- [marimo/_smoke_tests/slides_examples/layouts/nested_slides.slides.json](marimo/_smoke_tests/slides_examples/layouts/nested_slides.slides.json)
- [marimo/_smoke_tests/slides_examples/nested_slides.py](marimo/_smoke_tests/slides_examples/nested_slides.py)

</details>



This page details the frontend state management for marimo notebooks focusing on the `notebookAtom` (Jotai), the `NotebookState` structure, cell state transitions, cell lifecycle, implementation of layout renderers (vertical, grid, slides), and the core `CellEditor` component integrating CodeMirror. It covers state modeling, flow, and UI behavior with full technical depth.

---

## NotebookState Architecture

The core model controlling cell management in the frontend is the `NotebookState` interface, stored in a Jotai atom named `notebookAtom`. This atom encapsulates all reactive state related to cells, enabling immutable updates and connectable React hooks.

### NotebookState Structure

`NotebookState` holds:

- `cellIds: MultiColumn<CellId>`  
  A multi-column tree structure ordering cells and supporting layouts with multiple side-by-side columns.

- `cellData: Record<CellId, CellData>`  
  The view state per cell, including source code, name, config flags like `hide_code` and `disabled`, editing flags, and CodeMirror serialized state.

- `cellRuntime: Record<CellId, CellRuntimeState>`  
  Execution-related state per cell such as runtime status (`idle`, `queued`, `running`), output data, console streams, timing, and flags like `errored` and `interrupted`.

- `cellHandles: Record<CellId, React.RefObject<CellHandle | null>>`  
  React refs to each cell's component, enabling imperative access to editors.

- `history: HistoryEntry[]`  
  Undo stack recording deleted or moved cells.

- `scrollKey: CellId | null`  
  Target cell identifier for scrolling operations.

- `cellLogs: CellLog[]`  
  Logs capturing all kernel messages relating to cells.

- `untouchedNewCells: Set<CellId>`  
  Remembers which cells started with `hide_code` configuration but are temporarily shown until first blur.

This normalized structure allows separation of **view concerns** (`cellData`) from **runtime/execution concerns** (`cellRuntime`), improving modular state maintenance and enabling features like editing a cell while it is running.

### Detailed State Diagram

```mermaid
graph TB
    subgraph "NotebookState"
        CI[cellIds: MultiColumn<CellId>]
        CD[cellData: Record<CellId, CellData>]
        CR[cellRuntime: Record<CellId, CellRuntimeState>]
        CH[cellHandles: Record<CellId, RefObject<CellHandle>)]
        H[history: HistoryEntry[]]
        SK[scrollKey: CellId | null]
        CL[cellLogs: CellLog[]]
        UNC[untouchedNewCells: Set<CellId>]
    end

    subgraph CellData_View["CellData (View State)"]
        CODE["code: string<br/>Cell source code"]
        NAME["name: string<br/>Cell name"]
        CONFIG["config: CellConfig<br/>hide_code, disabled, column"]
        EDITED["edited: boolean<br/>Unsaved changes"]
        LAST_RUN["lastCodeRun: string | null<br/>Snapshot from last run"]
        SERIAL["serializedEditorState<br/>CodeMirror state"]
    end

    subgraph CellRuntime_Exec["CellRuntimeState (Execution State)"]
        STATUS["status: RuntimeState<br/>idle, queued, running, disabled"]
        OUTPUT["output: OutputMessage | null<br/>Execution output"]
        CONSOLE["consoleOutputs: OutputMessage[]<br/>Stdout/stderr streams"]
        TIMING["runElapsedTimeMs, runStartTimestamp, lastRunStartTimestamp"]
        FLAGS["interrupted, errored, stopped, staleInputs: boolean"]
    end

    CD --> CODE
    CD --> NAME
    CD --> CONFIG
    CD --> EDITED
    CD --> LAST_RUN
    CD --> SERIAL

    CR --> STATUS
    CR --> OUTPUT
    CR --> CONSOLE
    CR --> TIMING
    CR --> FLAGS
```

Sources: [frontend/src/core/cells/cells.ts:88-125](), [frontend/src/core/cells/types.ts:70-128]()

---

## Jotai `notebookAtom` and State Management

The notebook state is stored in a single global Jotai atom called `notebookAtom`. It is created using a custom `createReducerAndAtoms` utility that produces:

- A reducer to handle all state transitions.
- Action creators that components use to dispatch intent.
- A `notebookAtom` that represents the current state.
- Middleware support for state changes.

This pattern facilitates reactive state updates coupled with immutable reducer logic.

### Data Flow Diagram: Notebook Jotai Store and Actions

```mermaid
graph LR
    S[store (Jotai store)]
    NA[notebookAtom<br/>@/core/cells/cells.ts]
    AC[useCellActions() - Action Creators]
    R[reducer(state, action) → newState]
    C[React Components]

    S --> NA
    NA --> C
    C --> AC
    AC --> R
    R --> NA
```

Sources: [frontend/src/core/cells/cells.ts:204-210](), [frontend/src/core/state/jotai.ts]()

Components call `useCellActions()` to dispatch actions such as creating, moving, or updating cells. The reducer processes these actions immutably and updates `notebookAtom`, triggering re-render and reactivity.

---

## Cell State Lifecycle and Transitions

Cells transition through various runtime states during their lifecycle to reflect progress in execution:

- `idle`: Not running, stable state.
- `queued`: Scheduled for execution but not started.
- `running`: Actively executing code.
- `disabled-transitively`: Execution blocked due to parent cell's disabled state.
- `interrupted`: Execution was interrupted.
- `deleted`: Cell removed, but undo records exist.

### State Transition Diagram

```mermaid
stateDiagram-v2
    [*] --> Created: createNewCell
    Created --> Idle: Initial cell state

    Idle --> Edited: updateCellCode
    Edited --> Queued: prepareCellForExecution
    Queued --> Running: kernel status 'running'
    Running --> Idle: kernel status 'idle'

    Running --> Interrupted: User interrupt
    Interrupted --> Idle: transitionCell reset

    Idle --> DisabledTransitively: Parent cell disabled
    DisabledTransitively --> Idle: Parent enabled

    Idle --> Deleted: deleteCell action
    Deleted --> [*]
    Deleted --> Created: undoDeleteCell action
```

Notes:

- `edited` indicates user made changes that differ from the last executed code.
- `runStartTimestamp` is recorded upon entering `running`.
- Console output accumulates during `running`.
- Disabled transitively means the cell is blocked due to hierarchical config.

Sources: [frontend/src/core/cells/cell.ts:12-153](), [frontend/src/core/cells/cells.ts:205-240]()

---

## Runtime State Flags

Additional boolean flags track nuanced runtime and UI conditions:

| Flag          | Description                                      | Location                          |
|---------------|------------------------------------------------|---------------------------------|
| `edited`      | User-edited content after last run              | `CellData.edited`                |
| `interrupted` | Execution interrupted mid-run                    | `CellRuntimeState.interrupted`  |
| `errored`     | Code threw an exception or errored              | `CellRuntimeState.errored`      |
| `stopped`     | Cell execution stopped via `mo.stop()`          | `CellRuntimeState.stopped`      |
| `staleInputs` | Inputs changed, signaling output is stale       | `CellRuntimeState.staleInputs`  |

Sources: [frontend/src/core/cells/cell.ts:70-120](), [frontend/src/core/cells/types.ts:82-122]()

---

## Reducer and Actions for Cell State Updates

The reducer in `frontend/src/core/cells/cells.ts` handles an extensive set of actions affecting cell lifecycle and UI:

### Reducer Flow Diagram

```mermaid
graph TB
    subgraph "Action Creators (useCellActions)"
        createNewCell
        updateCellCode
        prepareForRun
        handleCellMessage
        moveCell
        deleteCell
        undoDeleteCell
        updateCellConfig
    end

    subgraph Reducer
        switchActionType["switch(action.type)"]
        updateState["Immutable state update"]
    end

    subgraph NotebookStateUpdates
        updateCellData["cellData updates"]
        updateCellRuntime["cellRuntime updates"]
        updateCellIds["cellIds updates"]
        updateHistory["history stack updates"]
    end

    createNewCell --> switchActionType
    updateCellCode --> switchActionType
    prepareForRun --> switchActionType
    handleCellMessage --> switchActionType
    moveCell --> switchActionType
    deleteCell --> switchActionType
    undoDeleteCell --> switchActionType
    updateCellConfig --> switchActionType

    switchActionType --> updateState
    updateState --> updateCellData
    updateState --> updateCellRuntime
    updateState --> updateCellIds
    updateState --> updateHistory
```

Core action highlights:

- `createNewCell`: Inserts a new cell before/after a target, setting initial config and code.
- `updateCellCode`: Updates source code, sets `edited` flag.
- `prepareForRun`: Marks cell status as `queued` before execution.
- `handleCellMessage`: Updates runtime state and output per kernel messages.
- `moveCell`: Reorders cells, possibly changing column.
- `deleteCell`: Removes cell and records undo entry.
- `undoDeleteCell`: Restores a deleted cell.
- `updateCellConfig`: Changes cell config (e.g., hide_code, disabled).

Sources: [frontend/src/core/cells/cells.ts:204-1000]()

---

## Layout Renderers

Marimo supports multiple notebook cell layout renderers, selectable via user app configuration. These define how cells are visually arranged:

1. **Vertical Layout** (default)  
   Cells are stacked vertically or arranged in columns side-by-side.

2. **Grid Layout**  
   Cells are draggable and resizable, arranged in a customizable grid.

3. **Slides Layout**  
   Organizes cells as slides and slide fragments, powered by Reveal.js for presentations.

---

### Vertical Layout Renderer

Located at `frontend/src/components/editor/renderers/vertical-layout/vertical-layout.tsx`, this renderer groups cells by column and maps each cell to a `VerticalCell` component rendering code and output.

Key behaviors:

- Supports multiple columns (`appConfig.width === "columns"`) grouped with `groupCellsByColumn`.
- Shows loading or empty notebook messages if appropriate.
- Shows toggle buttons for code visibility in read mode.

#### Vertical Layout Component Structure Diagram

```mermaid
graph TD
    VL["VerticalLayoutRenderer<br/>@/renderers/vertical-layout"]
    WidthCheck{"appConfig.width?"}
    GroupColumns["groupCellsByColumn()"]
    RenderColumns["Render <div> columns"]
    RenderCells["cells.map(renderCell)"]
    VerticalCell["VerticalCell Component"]

    VL --> WidthCheck
    WidthCheck -->|columns| GroupColumns
    WidthCheck -->|normal| RenderCells
    GroupColumns --> RenderColumns
    RenderColumns --> VerticalCell
    RenderCells --> VerticalCell
```

Sources: [frontend/src/components/editor/renderers/vertical-layout/vertical-layout.tsx:60-161]()

---

### Grid Layout and Slides Layout

These layouts provide alternative arrangements for cells:

- **Grid Layout** enables freely arranging cells in a grid and is useful for dashboards.
- **Slides Layout** converts a notebook into presentation slides with nested slide fragments and hierarchical grouping.

Details are in separate files and components within the slides and layout directories, including Reveal.js integration for slides.

Sources: Documentation references and code at [frontend/src/components/slides/reveal-component.tsx](), [frontend/src/components/editor/renderers/slides-layout/]()

---

## CellEditor Component

The `CellEditor` component (notably `CellEditorInternal`) provides the reactive, interactive code editing interface for each notebook cell using CodeMirror 6.

Key features:

- Supports different language adapters (`python`, `markdown`, `sql`) with appropriate syntax support.
- Reactively syncs editor state with `NotebookState` via `notebookAtom`.
- Handles cell actions: run, delete, split, hide code toggling.
- Integrates with AI completions and RTC (real-time collaboration).

### Component Architecture Diagram

```mermaid
graph TD
    CE[CellEditorInternal Component]
    Props["Props: CellData, CellRuntimeState, userConfig"]
    EditorViewRef["editorViewRef: RefObject<EditorView>"]
    LanguageAdapter["languageAdapter: LanguageAdapterType"]
    Extensions["CodeMirror Extensions computed"]

    SetupCM["setupCodeMirror() @/core/codemirror/cm.ts"]
    CellKeymaps["cellKeymaps() @/core/codemirror/cells/extensions.ts"]
    ActionsFacet["cellActionsState facet (for action dispatch)"]

    CE --> Props
    CE --> EditorViewRef
    CE --> LanguageAdapter
    CE --> Extensions

    Extensions --> SetupCM
    SetupCM --> CellKeymaps
    CellKeymaps --> ActionsFacet
```

Sources: [frontend/src/components/editor/cell/code/cell-editor.tsx:90-150](), [frontend/src/core/codemirror/cm.ts:70-205](), [frontend/src/core/codemirror/cells/extensions.ts:40-70]()

---

### Editor Initialization and Configuration

`setupCodeMirror` configures the editor environment with the following:

- Core editing features: history, indentation, keymaps.
- Language-specific support and adaptive configurations.
- Extensions for AI completion, signature help, diagnostics, cell-specific keymaps.
- Custom tooltips resolution for embedding in modals or nested components.
- Reactive references highlighting and code lenses.

The component manages lifecycle:

- Instantiates `EditorView` for the cell.
- Binds event handlers to update state and invoke actions.
- Updates editor on prop changes.

Sources: [frontend/src/core/codemirror/cm.ts:120-204]()

---

### Cell User Interactions and State Updates

- **Run Cell**: `handleRunCell` triggers an action to run the cell if not already running/queued.
- **Delete Cell**: `handleDelete` safely deletes a cell, coordinating with a pending delete service if enabled.
- **Toggle Hide Code**: `toggleHideCode` toggles the code display flag and persists the config to the backend.
- **Split Cell**: Splits the current cell at the cursor position (handled by another callback).

The editor UI reflects states like loading (queued/running), errors, and output presence.

Sources: [frontend/src/components/editor/cell/code/cell-editor.tsx:140-185]()

---

## Cell Keymaps and Extensions

In `frontend/src/core/codemirror/cells/extensions.ts`, keybindings enable efficient cell operations:

- `Mod-Enter`: Run current cell.
- `Shift-Enter`: Run and move focus to next cell.
- `Mod-Shift-9`: Move cell up.
- `Shift-Backspace`: Delete empty cell.
- Arrow keys: Navigation between cells when at start/end of editor.

These are packaged in the `cellKeymaps` extension using CodeMirror's keymap facility. This ties into the `cellActionsState` facet to dispatch action handlers.

Sources: [frontend/src/core/codemirror/cells/extensions.ts:40-204]()

---

## Summary

The cell state management and rendering in marimo is a carefully architected system designed for seamless reactive notebooks. The integration of the `notebookAtom` with rich cell state partitions enables efficient reactivity and UI responsiveness. The CodeMirror-based `CellEditor` supports multiple languages, advanced editing features, and AI-assisted completions. Layout renderers provide flexible presentation formats from vertical layouts to slide presentations. Overall, this architecture supports dynamic, interactive programming environments in the browser with extensible layout and execution models.

---

# Appendices with Mermaid Diagrams

### Diagram 1: Notebook State Structure with Code Entities

```mermaid
graph TB
    NotebookState["NotebookState (interface) @frontend/src/core/cells/cells.ts:88-125"]
    cellIds["cellIds: MultiColumn<CellId>"]
    cellData["cellData: Record<CellId, CellData>"]
    cellRuntime["cellRuntime: Record<CellId, CellRuntimeState>"]
    cellHandles["cellHandles: Record<CellId, React.RefObject<CellHandle>>"]
    history["history: HistoryEntry[]"]
    scrollKey["scrollKey: CellId | null"]
    cellLogs["cellLogs: CellLog[]"]
    untouchedNewCells["untouchedNewCells: Set<CellId>"]

    NotebookState -->|contains| cellIds
    NotebookState -->|contains| cellData
    NotebookState -->|contains| cellRuntime
    NotebookState -->|contains| cellHandles
    NotebookState -->|contains| history
    NotebookState -->|contains| scrollKey
    NotebookState -->|contains| cellLogs
    NotebookState -->|contains| untouchedNewCells
```

Sources: [frontend/src/core/cells/cells.ts:87-125]()

---

### Diagram 2: Cell Lifecycle State Transition Mapping to Functions

```mermaid
stateDiagram-v2
    [*] --> Created: createNewCell
    Created --> Idle: initialNotebookState
    Idle --> Edited: updateCellCode
    Edited --> Queued: prepareCellForExecution
    Queued --> Running: handleCellMessage(status='running')
    Running --> Idle: handleCellMessage(status='idle')
    Running --> Interrupted: interruptCellExecution
    Interrupted --> Idle: transitionCell
    Idle --> DisabledTransitively: updateDisabledTransitively
    DisabledTransitively --> Idle: updateDisabledTransitively
    Idle --> Deleted: deleteCell
    Deleted --> Created: undoDeleteCell
```

Sources: [frontend/src/core/cells/cell.ts:12-153](), [frontend/src/core/cells/cells.ts:204-270]()

---

### Diagram 3: Notebook Jotai Store and Reducer Flow Bridging Natural Language to Code

```mermaid
graph LR
    Components["React Components<br/>(useAtomValue(notebookAtom))"]
    Actions["useCellActions() - Action Dispatchers"]
    Reducer["reducer(state, action)<br/>Pure function - switch(action.type)"]
    notebookAtom["notebookAtom (Atom)<br/>@/core/cells/cells.ts"]
    Store["Jotai Store<br/>@/core/state/jotai.ts"]

    Components --> Actions
    Actions --> Reducer
    Reducer --> notebookAtom
    notebookAtom --> Components
    Store --> notebookAtom
```

Sources: [frontend/src/core/cells/cells.ts:202-210](), [frontend/src/core/state/jotai.ts]()

---

### Diagram 4: CellEditor Component Composition and CodeMirror Setup

```mermaid
graph TB
    CellEditorInternal["CellEditorInternal<br/>@frontend/src/components/editor/cell/code/cell-editor.tsx"]
    Props["Props: cellId, code, status, config, editorViewRef, runCell"]
    SetupCodeMirror["setupCodeMirror()<br/>@frontend/src/core/codemirror/cm.ts"]
    CellKeymaps["cellKeymaps()<br/>@frontend/src/core/codemirror/cells/extensions.ts"]
    CellActionsFacet["cellActionsState facet"]
    EditorView["EditorView Instance<br/>CodeMirror 6"]

    CellEditorInternal --> Props
    Props --> SetupCodeMirror
    SetupCodeMirror --> CellKeymaps
    CellKeymaps --> CellActionsFacet
    SetupCodeMirror --> EditorView
    EditorView --> CellEditorInternal

    CellEditorInternal -->|calls| runCell()
```

Sources: [frontend/src/components/editor/cell/code/cell-editor.tsx:100-150](), [frontend/src/core/codemirror/cm.ts:140-202](), [frontend/src/core/codemirror/cells/extensions.ts:40-80]()

---

# End of Page

Sources used for this page:
- [frontend/src/core/cells/cells.ts:1-225, 204-1000]()
- [frontend/src/core/cells/cell.ts:1-153]()
- [frontend/src/core/cells/types.ts:70-128]()
- [frontend/src/components/editor/cell/code/cell-editor.tsx:1-187]()
- [frontend/src/core/codemirror/cm.ts:70-205]()
- [frontend/src/core/codemirror/cells/extensions.ts:40-204]()
- [frontend/src/components/editor/renderers/vertical-layout/vertical-layout.tsx:1-179]()
- [frontend/src/core/state/jotai.ts]()

---

# Page: Configuration UI

# Configuration UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/renovate.json5](.github/renovate.json5)
- [frontend/src/components/app-config/optional-features.tsx](frontend/src/components/app-config/optional-features.tsx)
- [frontend/src/components/app-config/user-config-form.tsx](frontend/src/components/app-config/user-config-form.tsx)
- [frontend/src/core/config/__tests__/config-schema.test.ts](frontend/src/core/config/__tests__/config-schema.test.ts)
- [frontend/src/core/config/config-schema.ts](frontend/src/core/config/config-schema.ts)
- [marimo/_config/config.py](marimo/_config/config.py)
- [marimo/_dependencies/dependencies.py](marimo/_dependencies/dependencies.py)
- [marimo/_messaging/notification.py](marimo/_messaging/notification.py)
- [marimo/_plugins/ui/_impl/tables/utils.py](marimo/_plugins/ui/_impl/tables/utils.py)
- [marimo/_pyodide/bootstrap.py](marimo/_pyodide/bootstrap.py)
- [marimo/_runtime/commands.py](marimo/_runtime/commands.py)
- [marimo/_runtime/runner/hooks_lens.py](marimo/_runtime/runner/hooks_lens.py)
- [marimo/_server/errors.py](marimo/_server/errors.py)
- [packages/openapi/api.yaml](packages/openapi/api.yaml)
- [packages/openapi/src/api.ts](packages/openapi/src/api.ts)
- [pyproject.toml](pyproject.toml)
- [tests/_dependencies/test_dependencies.py](tests/_dependencies/test_dependencies.py)
- [tests/_output/test_doc.py](tests/_output/test_doc.py)
- [tests/_runtime/test_lens_autoload.py](tests/_runtime/test_lens_autoload.py)
- [tests/_server/templates/snapshots/export1.txt](tests/_server/templates/snapshots/export1.txt)
- [tests/_server/templates/snapshots/export2.txt](tests/_server/templates/snapshots/export2.txt)
- [tests/_server/templates/snapshots/export3.txt](tests/_server/templates/snapshots/export3.txt)
- [tests/_server/templates/snapshots/export4.txt](tests/_server/templates/snapshots/export4.txt)
- [tests/_server/templates/snapshots/export5.txt](tests/_server/templates/snapshots/export5.txt)
- [tests/_server/templates/snapshots/export6.txt](tests/_server/templates/snapshots/export6.txt)
- [tests/_server/templates/test_templates.py](tests/_server/templates/test_templates.py)
- [tests/_server/test_errors.py](tests/_server/test_errors.py)
- [tests/snapshots/dependencies.txt](tests/snapshots/dependencies.txt)
- [tests/snapshots/optional-dependencies-recommended.txt](tests/snapshots/optional-dependencies-recommended.txt)

</details>



## Purpose and Scope

The Configuration UI provides a comprehensive frontend interface for managing marimo's user and app-level settings. This page thoroughly documents the React components `UserConfigForm` and `AppConfigForm`, the configuration schemas (`UserConfigSchema`, `AppConfigSchema`), and how changes propagate through the system—from frontend forms, through configuration merging logic, to backend persistence.

The main configuration types are:
- **User Config**: Global preferences persisted in the user’s home directory (e.g., ~/.marimo.toml).
- **App Config**: Notebook-specific settings embedded within the notebook's metadata.

This page focuses on how the UI forms manage configuration state, validate input, merge overrides, and communicate changes back to the backend.

---

## Configuration Architecture

The configuration system bridges user interactions with the underlying strongly-typed schemas and backend persistence. Multiple config sources with different priorities are merged to yield an "effective" runtime configuration.

### Data Flow and System Entities

The diagram below illustrates the flow of configuration data and key code entities involved in the UI configuration system.

```mermaid
graph TB
    subgraph "Frontend (TypeScript/React)"
        UCF["UserConfigForm<br/>user-config-form.tsx"]
        ACF["AppConfigForm<br/>app-config-form.tsx"]
        UCS["UserConfigSchema<br/>config-schema.ts"]
        ACS["AppConfigSchema<br/>config-schema.ts"]
        UCA["userConfigAtom<br/>config.ts"]
        ACA["appConfigAtom<br/>config.ts"]
        RMC["resolvedMarimoConfigAtom<br/>config.ts"]
        COA["configOverridesAtom<br/>config.ts"]
    end
    
    subgraph "Network (requests.ts)"
        RCU["useRequestClient().saveUserConfig()"]
        RCA["useRequestClient().saveAppConfig()"]
    end
    
    subgraph "Backend (Python)"
        MCM["MarimoConfigManager<br/>manager.py"]
        UCM["UserConfigManager<br/>manager.py"]
        ACM["AppConfigManager<br/>manager.py"]
        MC["MarimoConfig (TypedDict)<br/>config.py"]
    end

    UCF -->|"Validates and edits user config via"| UCS
    ACF -->|"Validates and edits app config via"| ACS
    UCF -->|"On submit, calls"| RCU
    ACF -->|"On submit, calls"| RCA
    RCU -->|"Saves to"| UCM
    RCA -->|"Saves to"| ACM
    MCM -->|"Orchestrates merging and saving"| UCM
    MCM -->|"Orchestrates merging and saving"| ACM
    
    UCM -->|"Persists to"| File["~/.marimo.toml"]
    ACM -->|"Persists to"| NotebookFile
    
    File -.->|"Loaded into"| UCA
    NotebookFile -.->|"Loaded into"| ACA
    COA -->|"Overrides merged with UCA and ACA"| RMC
    RMC -->|"State consumed by"| UCF
    RMC -->|"State consumed by"| ACF
```

This setup shows how React forms validate and edit configs using Zod schemas, update Jotai atoms, and invoke network requests to save changes. The backend managers persist data in appropriate storage (home config file vs notebook metadata) and serve merged configs back to the frontend.

**Sources:**  
- [frontend/src/components/app-config/user-config-form.tsx:123-213]()  
- [frontend/src/components/app-config/app-config-form.tsx:10-85]()  
- [frontend/src/core/config/config-schema.ts:70-206]()  
- [frontend/src/core/config/config.ts:10-80]()  
- [marimo/_config/manager.py:100-180]()  
- [marimo/_config/config.py:1-230]()  

---

## Frontend Configuration Forms

### UserConfigForm Component

`UserConfigForm` is the primary React component allowing users to edit global settings. Key implementation details:

- **Validation & Defaults**: Uses `react-hook-form` integrated with `zodResolver` to validate user input against `UserConfigSchema`, providing typed defaults and shape guarantees.
- **State Management**: Reads and writes configuration state via the `userConfigAtom` Jotai atom, which holds the global config.  
- **Category Tabs**: Settings are organized in categorized tabs (`editor`, `display`, `packageManagementAndData`, `runtime`, `ai`, `optionalDeps`, `labs`) for logical grouping.
- **Dirty Field Tracking**: On submission, only dirty fields (changed by the user) are extracted by `getDirtyValues` to avoid overwriting unchanged backend config parts.
- **AI Model Autopopulation**: When AI credentials are set, an auto-population function (`autoPopulateModels`) fills out related AI model fields.
- **Debounced Autosave**: Config changes are auto-saved with a 100ms debounce to limit network requests during rapid input.

Behaviorally, the form integrates with keyboard shortcut preferences and runtime capability flags, adjusting the UI depending on environment state and feature availability.

### AppConfigForm Component

`AppConfigForm` manages notebook-scoped settings within the app context:

- Validates inputs against `AppConfigSchema`.
- Uses the `appConfigAtom` Jotai atom for state management.
- On save, calls the network function `saveAppConfig()` to persist changes to the notebook metadata.
- Supports controls such as app width (`compact`, `medium`, etc.), default SQL output format, and auto-download export formats.

**Sources:**  
- [frontend/src/components/app-config/user-config-form.tsx:123-216]()  
- [frontend/src/components/app-config/app-config-form.tsx:12-84]()  
- [frontend/src/core/config/config-schema.ts:20-205]()  
- [frontend/src/components/app-config/user-config-form.tsx:150-210]()  

---

## Configuration Schemas

### UserConfigSchema (Frontend)

The `UserConfigSchema` is a Zod schema defining all supported user configuration keys, including types, defaults, and value transformation logic. Notable sections:

- `completion`: Typing and Copilot-like completion options (e.g., `activate_on_typing`, `copilot` preset).
- `save`: Autosave options (`autosave` mode, delay, format on save).
- `runtime`: Execution behavior parameters like `auto_reload`, `on_cell_change`, and `show_tracebacks`.
- `display`: UI display options such as theme, code editor font size, and dataframe display mode.
- `ai`: AI configuration including enablement, rules, models, and multiple AI provider credentials/settings.
- `package_management`: Default package manager (values like `pip`, `uv`, `poetry`).
  
The schema uses `.prefault()` to provide defaults and `.looseObject()` to allow unknown additional keys (for forward compatibility). This structured schema ensures strong typing of the config while supporting evolution.

### AppConfigSchema (Frontend)

Smaller schema describing notebook-scoped config, including fields:

- `width`: app layout width (`compact`, `medium`, etc.).
- `sql_output`: SQL output format (`auto`, `polars`, `pandas`, etc.).
- `auto_download`: array of export formats (`html`, `markdown`, `ipynb`).

Defaults are set to sensible values to guarantee minimal required fields.

### Backend Python TypedDicts

The backend mirrors frontend schema with Python `TypedDict` classes to document config key semantics and types:

| TypedDict           | Description                 | Key Attributes                                  | File                             |
|---------------------|-----------------------------|------------------------------------------------|---------------------------------|
| `CompletionConfig`   | Code completion settings    | `activate_on_typing`, `copilot`, `codeium_api_key` | [marimo/_config/config.py:30-59]()   |
| `SaveConfig`        | Save/autosave config        | `autosave`, `autosave_delay`, `format_on_save`  | [marimo/_config/config.py:63-76]()   |
| `RuntimeConfig`     | Notebook runtime execution   | `auto_instantiate`, `auto_reload`, `on_cell_change` | [marimo/_config/config.py:132-194]() |
| `DisplayConfig`     | UI display settings          | `theme`, `code_editor_font_size`, etc.          | [marimo/_config/config.py:198-213]() |

These Python TypedDict definitions ensure consistent config representations throughout backend and frontend layers, and are accompanied by rich docstrings enumerating keys and expected behavior.

**Sources:**  
- [frontend/src/core/config/config-schema.ts:50-205]()  
- [marimo/_config/config.py:29-250]()  
- [frontend/src/components/app-config/user-config-form.tsx:163-180]()  

---

## Merging Logic and Priority

Marimo supports layered configuration with priorities applied in the backend via the `MarimoConfigManager`. The order from highest to lowest priority is:

1. **Security Overrides (Immutable)** — Managed by `SecurityConfigManager`.
2. **CLI/Environment Overrides** — Provided by `MarimoConfigReaderWithOverrides`.
3. **Notebook Script Metadata Overrides** — Managed via `ScriptConfigManager`.
4. **Project Overrides (~pyproject.toml)** — Via `ProjectConfigManager`.
5. **User Overrides (~/.marimo.toml)** — Managed by `UserConfigManager`.

The `MarimoConfigManager` merges these in order, ensuring security overrides cannot be trampled.

```mermaid
graph TD
    P1["Security Overrides<br/>SecurityConfigManager"] --> M["MarimoConfigManager (merge_config)"]
    P2["CLI/Env Overrides<br/>MarimoConfigReaderWithOverrides"] --> M
    P3["Script Metadata Overrides<br/>ScriptConfigManager"] --> M
    P4["Project Config Overrides<br/>ProjectConfigManager"] --> M
    P5["User Config Overrides<br/>UserConfigManager"] --> M

    M --> Final["Effective Configuration"]
```

On the frontend, the `resolvedMarimoConfigAtom` represents the fully merged config by combining the `userConfigAtom`, `appConfigAtom`, and `configOverridesAtom` (which includes project and runtime overrides). This atom feeds reactive state for configuration forms and runtime usage.

### Template Injection

When rendering the notebook frontend page, the backend inserts serialized JSON config objects including:

- `userConfig` with loaded user preferences.
- `configOverrides` holding project/script/runtime overrides.
- `appConfig` from notebook metadata.

These configs hydrate the corresponding Jotai atoms upon client load, synchronizing frontend state with backend persistence.

**Sources:**  
- [marimo/_config/manager.py:120-180]()  
- [frontend/src/core/config/__tests__/config-schema.test.ts:8-100]()  
- [marimo/_server/templates/templates.py:90-150]()  

---

## Config Change Propagation

### In the React Form

- Users interact with `UserConfigForm` or `AppConfigForm` via controlled inputs connected to `react-hook-form` form state.
- On form submission, only the dirty fields (those changed by users) are extracted using the helper `getDirtyValues()` to reduce payload size and avoid overwriting unrelated config.
- A debounced (100ms) submit function issues network requests to the backend API:
  - `saveUserConfig` for global user config.
  - `saveAppConfig` for notebook app config.
- The relevant Jotai atoms (`userConfigAtom`, `appConfigAtom`) update immediately in frontend state for optimistic UI updates.
- AI-specific config changes trigger auto-population of related model selection fields before save.

### Backend Handling

- API handlers delegate saving to `UserConfigManager` or `AppConfigManager` respectively.
- Config managers update their persistent storage:
  - User config saved to `~/.marimo.toml`.
  - App config saved inside notebook metadata.
- Merging logic runs to produce the effective config.
- Updated configs are pushed via WebSocket to frontend clients or used for next page load.

This cycle ensures consistent, robust config persistence, with reactive UI update feedback.

**Sources:**  
- [frontend/src/components/app-config/user-config-form.tsx:180-210]()  
- [marimo/_config/manager.py:100-180]()  

---

## Summary

Marimo's Configuration UI integrates strongly with both frontend React forms and backend Python config management. The `UserConfigForm` and `AppConfigForm` components leverage typed schemas and atoms to provide strong guarantees and user-friendly editing. Dirty-value extraction and debounced submission optimize update efficiency. The hierarchical merge logic unifies multiple config sources, securely applying user and app overrides. Changes propagate robustly via HTTP APIs and persisted file storage, enabling live, consistent configuration management in the notebook system.

---

# Appendix: Selected Code Entities Mapping for Configuration UI

```mermaid
graph LR
    UserConfigForm["UserConfigForm<br/>frontend/src/components/app-config/user-config-form.tsx"]
    AppConfigForm["AppConfigForm<br/>frontend/src/components/app-config/app-config-form.tsx"]
    UserConfigSchema["UserConfigSchema (Zod)<br/>frontend/src/core/config/config-schema.ts"]
    AppConfigSchema["AppConfigSchema (Zod)<br/>frontend/src/core/config/config-schema.ts"]
    userConfigAtom["userConfigAtom (Jotai)<br/>frontend/src/core/config/config.ts"]
    appConfigAtom["appConfigAtom (Jotai)<br/>frontend/src/core/config/config.ts"]
    saveUserConfig["saveUserConfig()<br/>frontend/src/core/network/requests.ts"]
    saveAppConfig["saveAppConfig()<br/>frontend/src/core/network/requests.ts"]
    MarimoConfigManager["MarimoConfigManager<br/>marimo/_config/manager.py"]
    UserConfigManager["UserConfigManager<br/>marimo/_config/manager.py"]
    AppConfigManager["AppConfigManager<br/>marimo/_config/manager.py"]

    UserConfigForm --> UserConfigSchema
    AppConfigForm --> AppConfigSchema
    UserConfigForm --> userConfigAtom
    AppConfigForm --> appConfigAtom
    UserConfigForm --> saveUserConfig
    AppConfigForm --> saveAppConfig
    saveUserConfig --> UserConfigManager
    saveAppConfig --> AppConfigManager
    UserConfigManager --> MarimoConfigManager
    AppConfigManager --> MarimoConfigManager
```

**Sources:**  
- [frontend/src/components/app-config/user-config-form.tsx:1-216]()  
- [frontend/src/components/app-config/app-config-form.tsx:1-100]()  
- [frontend/src/core/config/config-schema.ts:1-205]()  
- [frontend/src/core/config/config.ts:1-100]()  
- [marimo/_config/manager.py:100-180]()

---

# Page: App Shell, Panels, and Navigation

# App Shell, Panels, and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/apps/embedding_numbers.py](docs/apps/embedding_numbers.py)
- [docs/apps/intro.py](docs/apps/intro.py)
- [docs/guides/editor_features/hotkeys.md](docs/guides/editor_features/hotkeys.md)
- [docs/guides/editor_features/index.md](docs/guides/editor_features/index.md)
- [docs/guides/editor_features/overview.md](docs/guides/editor_features/overview.md)
- [frontend/src/components/editor/actions/__tests__/useSetOutputsExpanded.test.ts](frontend/src/components/editor/actions/__tests__/useSetOutputsExpanded.test.ts)
- [frontend/src/components/editor/actions/useNotebookActions.tsx](frontend/src/components/editor/actions/useNotebookActions.tsx)
- [frontend/src/components/editor/actions/useSetOutputsExpanded.ts](frontend/src/components/editor/actions/useSetOutputsExpanded.ts)
- [frontend/src/components/editor/chrome/panels/documentation-panel.tsx](frontend/src/components/editor/chrome/panels/documentation-panel.tsx)
- [frontend/src/components/editor/chrome/panels/file-explorer-panel.tsx](frontend/src/components/editor/chrome/panels/file-explorer-panel.tsx)
- [frontend/src/components/editor/chrome/panels/outline-panel.tsx](frontend/src/components/editor/chrome/panels/outline-panel.tsx)
- [frontend/src/components/editor/chrome/panels/outline/__tests__/useActiveOutline.test.ts](frontend/src/components/editor/chrome/panels/outline/__tests__/useActiveOutline.test.ts)
- [frontend/src/components/editor/chrome/panels/outline/floating-outline.tsx](frontend/src/components/editor/chrome/panels/outline/floating-outline.tsx)
- [frontend/src/components/editor/chrome/panels/outline/useActiveOutline.tsx](frontend/src/components/editor/chrome/panels/outline/useActiveOutline.tsx)
- [frontend/src/components/editor/chrome/panels/snippets-panel.tsx](frontend/src/components/editor/chrome/panels/snippets-panel.tsx)
- [frontend/src/components/editor/chrome/state.ts](frontend/src/components/editor/chrome/state.ts)
- [frontend/src/components/editor/chrome/types.ts](frontend/src/components/editor/chrome/types.ts)
- [frontend/src/components/editor/chrome/wrapper/__tests__/useOpenAiAssistant.test.ts](frontend/src/components/editor/chrome/wrapper/__tests__/useOpenAiAssistant.test.ts)
- [frontend/src/components/editor/chrome/wrapper/app-chrome.tsx](frontend/src/components/editor/chrome/wrapper/app-chrome.tsx)
- [frontend/src/components/editor/chrome/wrapper/footer.tsx](frontend/src/components/editor/chrome/wrapper/footer.tsx)
- [frontend/src/components/editor/chrome/wrapper/lazy-panels.ts](frontend/src/components/editor/chrome/wrapper/lazy-panels.ts)
- [frontend/src/components/editor/chrome/wrapper/minimap-state.ts](frontend/src/components/editor/chrome/wrapper/minimap-state.ts)
- [frontend/src/components/editor/chrome/wrapper/sidebar.tsx](frontend/src/components/editor/chrome/wrapper/sidebar.tsx)
- [frontend/src/components/editor/chrome/wrapper/useAiPanel.ts](frontend/src/components/editor/chrome/wrapper/useAiPanel.ts)
- [frontend/src/components/editor/controls/Controls.tsx](frontend/src/components/editor/controls/Controls.tsx)
- [frontend/src/components/editor/controls/keyboard-shortcuts.tsx](frontend/src/components/editor/controls/keyboard-shortcuts.tsx)
- [frontend/src/components/editor/errors/__tests__/auto-fix.test.ts](frontend/src/components/editor/errors/__tests__/auto-fix.test.ts)
- [frontend/src/components/editor/errors/auto-fix.tsx](frontend/src/components/editor/errors/auto-fix.tsx)
- [frontend/src/components/editor/errors/fix-mode.ts](frontend/src/components/editor/errors/fix-mode.ts)
- [frontend/src/components/editor/file-tree/__tests__/file-explorer-interactions.test.tsx](frontend/src/components/editor/file-tree/__tests__/file-explorer-interactions.test.tsx)
- [frontend/src/components/editor/file-tree/__tests__/requesting-tree.test.ts](frontend/src/components/editor/file-tree/__tests__/requesting-tree.test.ts)
- [frontend/src/components/editor/file-tree/__tests__/upload.test.tsx](frontend/src/components/editor/file-tree/__tests__/upload.test.tsx)
- [frontend/src/components/editor/file-tree/file-explorer.tsx](frontend/src/components/editor/file-tree/file-explorer.tsx)
- [frontend/src/components/editor/file-tree/file-icons.tsx](frontend/src/components/editor/file-tree/file-icons.tsx)
- [frontend/src/components/editor/file-tree/file-viewer.tsx](frontend/src/components/editor/file-tree/file-viewer.tsx)
- [frontend/src/components/editor/file-tree/requesting-tree.tsx](frontend/src/components/editor/file-tree/requesting-tree.tsx)
- [frontend/src/components/editor/file-tree/state.tsx](frontend/src/components/editor/file-tree/state.tsx)
- [frontend/src/components/editor/file-tree/types.ts](frontend/src/components/editor/file-tree/types.ts)
- [frontend/src/components/editor/file-tree/upload.tsx](frontend/src/components/editor/file-tree/upload.tsx)
- [frontend/src/components/editor/links/cell-link-list.tsx](frontend/src/components/editor/links/cell-link-list.tsx)
- [frontend/src/components/editor/navigation/__tests__/navigation.test.ts](frontend/src/components/editor/navigation/__tests__/navigation.test.ts)
- [frontend/src/components/editor/navigation/multi-cell-action-toolbar.tsx](frontend/src/components/editor/navigation/multi-cell-action-toolbar.tsx)
- [frontend/src/components/editor/navigation/navigation.ts](frontend/src/components/editor/navigation/navigation.ts)
- [frontend/src/components/editor/output/MarimoErrorOutput.tsx](frontend/src/components/editor/output/MarimoErrorOutput.tsx)
- [frontend/src/components/editor/output/__tests__/JsonOutput-mimetype.test.tsx](frontend/src/components/editor/output/__tests__/JsonOutput-mimetype.test.tsx)
- [frontend/src/components/pages/gallery-page.tsx](frontend/src/components/pages/gallery-page.tsx)
- [frontend/src/components/pages/home-page.tsx](frontend/src/components/pages/home-page.tsx)
- [frontend/src/components/terminal/terminal.tsx](frontend/src/components/terminal/terminal.tsx)
- [frontend/src/components/terminal/xterm.css](frontend/src/components/terminal/xterm.css)
- [frontend/src/components/ui/reorderable-list.tsx](frontend/src/components/ui/reorderable-list.tsx)
- [frontend/src/components/utils/lazy-mount.tsx](frontend/src/components/utils/lazy-mount.tsx)
- [frontend/src/core/ai/context/providers/__tests__/datasource.test.ts](frontend/src/core/ai/context/providers/__tests__/datasource.test.ts)
- [frontend/src/core/ai/context/providers/datasource.ts](frontend/src/core/ai/context/providers/datasource.ts)
- [frontend/src/core/ai/context/providers/error.ts](frontend/src/core/ai/context/providers/error.ts)
- [frontend/src/core/cells/outline.ts](frontend/src/core/cells/outline.ts)
- [frontend/src/core/config/config.ts](frontend/src/core/config/config.ts)
- [frontend/src/core/dom/__tests__/outline.test.ts](frontend/src/core/dom/__tests__/outline.test.ts)
- [frontend/src/core/dom/outline.ts](frontend/src/core/dom/outline.ts)
- [frontend/src/core/edit-app.tsx](frontend/src/core/edit-app.tsx)
- [frontend/src/core/errors/__tests__/errors.test.ts](frontend/src/core/errors/__tests__/errors.test.ts)
- [frontend/src/core/errors/errors.ts](frontend/src/core/errors/errors.ts)
- [frontend/src/core/hotkeys/__tests__/hotkeys.test.ts](frontend/src/core/hotkeys/__tests__/hotkeys.test.ts)
- [frontend/src/core/hotkeys/__tests__/shortcuts.test.ts](frontend/src/core/hotkeys/__tests__/shortcuts.test.ts)
- [frontend/src/core/hotkeys/hotkeys.ts](frontend/src/core/hotkeys/hotkeys.ts)
- [frontend/src/core/hotkeys/shortcuts.ts](frontend/src/core/hotkeys/shortcuts.ts)
- [frontend/src/core/static/static-state.ts](frontend/src/core/static/static-state.ts)
- [frontend/src/core/static/types.ts](frontend/src/core/static/types.ts)
- [frontend/src/plugins/core/sanitize-html.ts](frontend/src/plugins/core/sanitize-html.ts)
- [frontend/src/plugins/impl/vega/fix-relative-url.ts](frontend/src/plugins/impl/vega/fix-relative-url.ts)
- [frontend/src/utils/__tests__/mime-types.test.ts](frontend/src/utils/__tests__/mime-types.test.ts)
- [frontend/src/utils/__tests__/path.test.ts](frontend/src/utils/__tests__/path.test.ts)
- [frontend/src/utils/__tests__/url.test.ts](frontend/src/utils/__tests__/url.test.ts)
- [frontend/src/utils/lazy.ts](frontend/src/utils/lazy.ts)
- [frontend/src/utils/mime-types.ts](frontend/src/utils/mime-types.ts)
- [frontend/src/utils/paths.ts](frontend/src/utils/paths.ts)
- [frontend/src/utils/pluralize.ts](frontend/src/utils/pluralize.ts)
- [frontend/src/utils/url.ts](frontend/src/utils/url.ts)
- [marimo/_messaging/errors.py](marimo/_messaging/errors.py)
- [marimo/_plugins/stateless/audio.py](marimo/_plugins/stateless/audio.py)
- [marimo/_server/api/endpoints/file_explorer.py](marimo/_server/api/endpoints/file_explorer.py)
- [marimo/_server/api/endpoints/home.py](marimo/_server/api/endpoints/home.py)
- [marimo/_server/api/endpoints/terminal.py](marimo/_server/api/endpoints/terminal.py)
- [marimo/_server/files/directory_scanner.py](marimo/_server/files/directory_scanner.py)
- [marimo/_server/files/file_system.py](marimo/_server/files/file_system.py)
- [marimo/_server/files/os_file_system.py](marimo/_server/files/os_file_system.py)
- [marimo/_server/models/files.py](marimo/_server/models/files.py)
- [marimo/_server/models/home.py](marimo/_server/models/home.py)
- [marimo/_server/resume_strategies.py](marimo/_server/resume_strategies.py)
- [marimo/_server/session_manager.py](marimo/_server/session_manager.py)
- [marimo/_server/workspace/_base.py](marimo/_server/workspace/_base.py)
- [marimo/_server/workspace/_directory.py](marimo/_server/workspace/_directory.py)
- [marimo/_session/session_repository.py](marimo/_session/session_repository.py)
- [marimo/_smoke_tests/issues/2628_bar_container.py](marimo/_smoke_tests/issues/2628_bar_container.py)
- [marimo/_smoke_tests/issues/8023_stale_table.py](marimo/_smoke_tests/issues/8023_stale_table.py)
- [marimo/_smoke_tests/markdown/latex_outline.py](marimo/_smoke_tests/markdown/latex_outline.py)
- [marimo/_smoke_tests/outline.py](marimo/_smoke_tests/outline.py)
- [marimo/_smoke_tests/outputs/dict_formatter.py](marimo/_smoke_tests/outputs/dict_formatter.py)
- [marimo/_utils/flatten.py](marimo/_utils/flatten.py)
- [tests/_messaging/test_messaging_errors.py](tests/_messaging/test_messaging_errors.py)
- [tests/_plugins/stateless/test_audio.py](tests/_plugins/stateless/test_audio.py)
- [tests/_server/api/endpoints/test_file_explorer.py](tests/_server/api/endpoints/test_file_explorer.py)
- [tests/_server/api/endpoints/test_home.py](tests/_server/api/endpoints/test_home.py)
- [tests/_server/api/endpoints/test_terminal.py](tests/_server/api/endpoints/test_terminal.py)
- [tests/_server/files/test_os_file_system.py](tests/_server/files/test_os_file_system.py)
- [tests/_server/test_directory_scanner.py](tests/_server/test_directory_scanner.py)
- [tests/_server/test_workspace.py](tests/_server/test_workspace.py)
- [tests/_session/test_resume_strategies.py](tests/_session/test_resume_strategies.py)
- [tests/_smoke_tests/test_run_as_script.py](tests/_smoke_tests/test_run_as_script.py)
- [tests/_utils/test_flatten.py](tests/_utils/test_flatten.py)

</details>



This page documents the frontend app chrome of **marimo** — the user interface elements that provide the core structure and navigation of the app. It covers the sidebar, footer, developer panels, file explorer and file tree, home page, keyboard hotkeys and navigation, notebook actions and export menus, the terminal panel, and error/traceback outputs.

---

## 1. App Shell: Structure and Panel Management

The **AppShell** or **AppChrome** is the foundational UI container orchestrating persistent chrome components such as the sidebar, developer panel, footer, and the main notebook/editor content area.

### Components

- **Sidebar**: Holds the primary navigation icons for accessing files, variables, packages, AI, outline, and more.
- **Developer Panel**: A secondary panel exposing diagnostics and developer tools like errors, logs, secrets, terminal, and scratchpad.
- **Footer**: Displays system and runtime status indicators (error counts, kernel connection status, AI, etc.) and supports global hotkeys.
- **Panels Wrapper**: A layout container rendering active sidebar or developer panel content.
- **Children**: The notebook editor or other main content displayed.

### Implementation Details

- The main component is `AppChrome` defined in `frontend/src/components/editor/chrome/wrapper/app-chrome.tsx`.
- It uses `react-resizable-panels` to create a resizable layout including the sidebar, developer panel, and main content.
- State for panel layout and visibility is maintained by Jotai atoms (`panelLayoutAtom`), accessed via the hooks `useChromeState()` and mutated with `useChromeActions()`.
- Supports dragging and reordering of panels between sidebar and developer panel sections, implemented in functions like `handleDevPanelReceive`.
- Panels are lazily preloaded on mount via `PANEL_PRELOADERS` to improve UX responsiveness.
- Panels’ visibility depends on current runtime capabilities and user configuration, validated with `isPanelHidden`.

### High-Level Data Flow Diagram

```mermaid
flowchart TB
  subgraph UI_Layer["UI Layer"]
    AC["AppChrome (app-chrome.tsx)"]
    SB["Sidebar (sidebar.tsx)"]
    DP["DeveloperPanel (lazy-panels.tsx)"]
    FT["FileExplorer Panel"]
    NF["Notebook Editor"]
    FT --> AC
    SB --> AC
    DP --> AC
    NF --> AC
    Footer["Footer (footer.tsx)"]
    Footer --> AC
  end
  subgraph State_Actions["State & Actions"]
    PLA["panelLayoutAtom"]
    CSA["useChromeState()"]
    CA["useChromeActions()"]
    CSA --> AC
    CA --> AC
    PLA --> AC
  end
  UI_Layer --> State_Actions
```

Sources:  
`frontend/src/components/editor/chrome/wrapper/app-chrome.tsx:1-189`  
`frontend/src/components/editor/chrome/wrapper/sidebar.tsx:1-167`  
`frontend/src/components/editor/chrome/types.ts:1-225`  

---

## 2. Sidebar and Developer Panel

### Sidebar

- Displays primary navigation icons representing various panels like Files, Variables, Packages, AI, Outline, etc.
- The order and visibility of panels are persisted in `panelLayoutAtom.sidebar`.
- Utilizes the `<ReorderableList>` component to enable drag-and-drop reordering and cross-list dragging between sidebar and developer panel.
- Shows error count badges on the Errors panel icon.
- Panel metadata (icon, label, tooltip, etc.) are defined in `PANEL_MAP` and `PANELS` constants.
- Panel visibility can be restricted dynamically based on runtime capabilities or config flags.

### Developer Panel

- Contains secondary diagnostic and developer utility panels: Errors, Terminal, Logs, Secrets, Scratchpad, Cache, Tracing.
- Panel order and visibility are managed in `panelLayoutAtom.developerPanel`.
- Also reorderable with drag-and-drop support interfacing with the sidebar section.
- When panels are moved or disabled, selection auto-corrects to maintain UI consistency.

### Panel Visibility Logic

Panels are hidden if:

- Marked `hidden` in descriptor (e.g., terminal hidden in WASM builds).
- Required capabilities are unavailable (e.g., terminal panel requires `"terminal"` capability).
- AI features disabled disables the AI panel.
- Determined by the central `isPanelHidden` function which takes `capabilities` and `aiEnabled` flags as input.

### Sidebar Panel Descriptor Example

```ts
{
  type: "files",
  Icon: FolderTreeIcon,
  label: "Files",
  tooltip: "View files and remote storage",
  defaultSection: "sidebar",
  additionalKeywords: ["explorer", "browser", "directory"],
}
```

### Sidebar & Developer Panel Interaction Diagram

```mermaid
graph LR
  subgraph SidebarSection
    SIDEBAR["Sidebar Components"]
  end
  subgraph DevPanelSection
    DEVPANEL["Developer Panel Components"]
  end

  PANELS["PANELS array (all panels)"]
  PANEL_MAP["PANEL_MAP (PanelDescriptor map)"]
  PLA["panelLayoutAtom (sidebar and developerPanel)"]

  PANELS --> PANEL_MAP
  PLA --> SIDEBAR
  PLA --> DEVPANEL
  SIDEBAR -. drag-drop .-> DEVPANEL
  DEVPANEL -. drag-drop .-> SIDEBAR

  isPanelHidden["isPanelHidden()"]
  PANEL_MAP --> isPanelHidden
  isPanelHidden --> SIDEBAR
  isPanelHidden --> DEVPANEL
```

Sources:  
`frontend/src/components/editor/chrome/types.ts:1-225`  
`frontend/src/components/editor/chrome/wrapper/sidebar.tsx:1-167`  
`frontend/src/components/editor/chrome/wrapper/app-chrome.tsx:100-190`  

---

## 3. File Explorer and File Tree

The **File Explorer** panel provides a navigable tree view of the file system inside the "files" sidebar panel.

### Features

- Displays directory and file hierarchy with collapsible folders.
- Supports lazy loading and asynchronous fetching of directory contents.
- Create, rename, delete, and duplicate files and folders operations.
- Supports file upload via drag-and-drop or file picker to selected folders.
- Custom file icons depending on file types.
- Configurable toggle for showing hidden files.
- Maintains open folder state persistently.
- Uses a "requesting tree" abstraction to asynchronously fetch and update tree data.
- Integrates contextual file operations menus and drag-and-drop support.

### Key Components and State

- Main UI component is `FileExplorer` (`frontend/src/components/editor/file-tree/file-explorer.tsx`).
- Uses third-party lib `react-arborist` for tree rendering and drag-and-drop.
- File tree data maintained in Jotai atoms: `treeAtom` for file structure and `openStateAtom` for which folders are expanded.
- Uses imperative modals for file/folder creation prompts.
- Tracks upload destination with `useFileExplorerUpload` hook managing upload lifecycle.
- Allows refreshing individual directory data or full tree reload.

### File Explorer Data Flow

```mermaid
flowchart LR
  FE["FileExplorer (file-explorer.tsx)"]
  RT["RequestingTree (treeAtom)"]
  OSFS["Backend OSFileSystem"]
  UM["User Modals (creation, rename prompts)"]
  UI["UI Elements: Tree, Context Menus, Upload Buttons"]

  FE -->|Async Fetches| RT
  RT -->|Reads files/folders| OSFS
  FE --> UM
  FE --> UI
  RT --> UI
```

Sources:  
`frontend/src/components/editor/file-tree/file-explorer.tsx:1-200`  
`marimo/_server/files/os_file_system.py:73-203`  

---

## 4. Home Page

The home page component (`frontend/src/components/pages/home-page.tsx`) provides a landing interface showing recent notebooks, running notebooks, workspace files, and provides quick UI for creating new notebooks and opening tutorials. It is distinct from the notebook editing interface and serves as a file/dashboard navigator.

Sources:  
`frontend/src/components/pages/home-page.tsx:1-204`  

---

## 5. Hotkeys and Keyboard Navigation

### Hotkeys Framework

- Defined in `frontend/src/core/hotkeys/hotkeys.ts`.
- Hotkeys are objects describing:
  - `name`: human-friendly action name.
  - `group`: category used in command palette.
  - `key`: key combination string, supporting platform overrides (mac, windows, linux).
  - Optional `additionalKeywords` for searchability.
- Supports default keybindings for cell navigation, editing, running, markdown commands.
- Example hotkey: `"cell.run"` triggers running a cell with `"Mod-Enter"`.

### Keyboard Navigation in Cells

- The `useCellNavigationProps` hook (`frontend/src/components/editor/navigation/navigation.ts`) provides keyboard handlers and focus management for individual cells.
- Keyboard actions cover Jupyter-inspired commands: moving cells, creating new cells above/below, running, folding, toggling comments.
- Focus handling done with `useCellFocusProps` hook managing focus/blur events and tracking the 'last focused cell'.
- Supports multi-cell operations and bulk key handling.
- Integrates with CodeMirror editor to handle editor-specific keymaps and interactions.
- Respects special UI like Vim search panel or code completion tooltips to avoid interfering with the UX.

Sources:  
`frontend/src/core/hotkeys/hotkeys.ts:1-283`  
`frontend/src/components/editor/navigation/navigation.ts:1-200`  

---

## 6. Notebook Actions and Export Menus

- The hook `useNotebookActions` (`frontend/src/components/editor/actions/useNotebookActions.tsx`) consolidates notebook-wide user actions:
  - Undo delete cell
  - Clear outputs
  - Add a setup cell
  - Collapse/Expand all cells
  - Restart kernel
  - Run all cells
  - Copy entire notebook
  - Open export dialogs (supporting HTML, WASM, MOLAB export formats)
  - Sharing and settings dialogs
  - Keyboard shortcuts dialog

- Integrates capability checks for enabling/disabling actions (e.g., AI enabled, sharing options).
- Uses toasts for user feedback on actions.
- Also provides helper functions for managing export option overrides and opening modals.

Sources:  
`frontend/src/components/editor/actions/useNotebookActions.tsx:1-182`  

---

## 7. Terminal Panel

- The terminal panel is a developer panel available only if the kernel capability `"terminal"` is present and not hidden on WASM builds.
- Provides an interactive shell interface powered by xterm-emulator.
- Terminal component is lazily loaded to reduce initial bundle size.
- Displays a `TerminalSkeleton` placeholder to smoothly transition during loading.
- Toggled via hotkey `global.toggleTerminal`.
- Managed as one of the developer panels in the `panelLayoutAtom`.

Sources:  
`frontend/src/components/editor/chrome/wrapper/app-chrome.tsx:73-93`  
`frontend/src/components/editor/chrome/types.ts:171-179`  

---

## 8. Footer and Status Indicators

- The footer component is implemented in `frontend/src/components/editor/chrome/wrapper/footer.tsx`.
- Displays:
  - Cell error count indicator from `cellErrorCount` atom.
  - Kernel backend connection status.
  - Runtime environment indicators (e.g., Pyodide, RTC).
  - AI assistant and Copilot status icons.
  - Machine performance stats.
- Interactive icons allow toggling developer panel and terminal.
- Integrates global hotkeys (`global.toggleTerminal`, `global.togglePanel`, `global.toggleMinimap`).
- Displays Kiosk mode status with tooltip.
- Reactively updates state and UI in response to runtime or error state changes.

Sources:  
`frontend/src/components/editor/chrome/wrapper/footer.tsx:1-128`  

---

## 9. Error and Traceback Output Rendering

- Errors inside notebook cells are rendered with the `MarimoErrorOutput` component (`frontend/src/components/editor/output/MarimoErrorOutput.tsx`).
- Displays semantic errors (e.g., cycles, multiple definitions, SQL errors, exceptions) with categorized grouping.
- Includes a collapsible traceback UI with expand/collapse toggle.
- Shows tips, warns with color and iconography, and links to related UI areas (package manager, code cells).
- Uses accessible UI primitives like `Accordion` and `Alert`.
- Supports interactive fixes (auto-fix buttons) and error code links.

Sources:  
`frontend/src/components/editor/output/MarimoErrorOutput.tsx:1-190`  

---

## 10. Summary Diagram: App Shell to Code Entities Mapping

```mermaid
graph TD
  subgraph AppShell["App Shell UI (frontend)"]
    AC["AppChrome (app-chrome.tsx)"]
    SB["Sidebar (sidebar.tsx)"]
    DP["Developer Panel (lazy-panels.tsx)"]
    FT["File Explorer (file-explorer.tsx)"]
    Footer["Footer (footer.tsx)"]
    NF["Notebook Editor (various)"]
    FT --> SB
    AC --> SB
    AC --> DP
    AC --> Footer
    AC --> NF
  end
  
  subgraph AppState["App Shell State & Actions"]
    PLA["panelLayoutAtom"]
    CSA["useChromeState()"]
    CA["useChromeActions()"]
    PLA --> AC
    CSA --> AC
    CA --> AC
  end
  
  subgraph Hotkeys["Hotkeys & Navigation"]
    HK["hotkeys.ts"]
    Nav["navigation.ts (cell navigation hooks)"]
    HK --> Nav
    Nav --> NF
  end
  
  subgraph FileSystem["File System Backend"]
    OSFS["OSFileSystem (os_file_system.py)"]
  end
  
  subgraph FileExplorerData["File Explorer Data & UI"]
    RT["RequestingTree (treeAtom)"]
    UM["User Modals and File Uploads"]
    RT --> OSFS
    FT --> RT
    FT --> UM
  end
  
  subgraph ErrorOutput["Error & Traceback Output UI"]
    EO["MarimoErrorOutput"]
    EO --> NF
  end
  
  AC --uses--> PLA
  AC --dispatches--> CA
  NF --uses--> HK
  NF --uses--> Nav
  SB --displays--> FT
  DP --may show--> Terminal Panel
  Footer --displays--> status indicators
  NF --renders--> EO
```

---

# Detailed Summary Table

| Feature Area          | Key Files / Components                                    | Description                                                                     |
|-----------------------|-----------------------------------------------------------|---------------------------------------------------------------------------------|
| **App Shell**         | `app-chrome.tsx`, `sidebar.tsx`, `footer.tsx`             | Core UI chrome with resizable panels; manages sidebar, developer panel, footer  |
| **Panels**            | `chrome/types.ts`, panels loaded lazily in `app-chrome.tsx`| Configured panels with icons, tooltips, hidden flags, and capability gating     |
| **File Explorer**     | `file-explorer.tsx`, `os_file_system.py`                   | File tree UI with lazy loading, create/rename/delete, drag-and-drop             |
| **Home Page**         | `home-page.tsx`                                            | Landing page showing recent notebooks, running notebooks, quick actions         |
| **Hotkeys**           | `hotkeys.ts`, `navigation.ts`                              | Keyboard shortcut definitions and hooks for cell navigation                      |
| **Notebook Actions**  | `useNotebookActions.tsx`                                   | Composite hooks for notebook-wide actions: run all, undo deletes, export menus  |
| **Terminal Panel**    | `app-chrome.tsx`, `types.ts`                               | Developer panel terminal with lazy loading and kernel capability gating         |
| **Footer**            | `footer.tsx`                                               | Status indicators and quick toggle buttons for panels and runtime features      |
| **Error Outputs**     | `MarimoErrorOutput.tsx`                                    | Semantic error reporting with tracebacks, grouped display, and fixes            |

---

# References

- `frontend/src/components/editor/chrome/wrapper/app-chrome.tsx:1-189`  
- `frontend/src/components/editor/chrome/wrapper/sidebar.tsx:1-167`  
- `frontend/src/components/editor/chrome/wrapper/footer.tsx:1-128`  
- `frontend/src/components/editor/file-tree/file-explorer.tsx:1-200`  
- `marimo/_server/files/os_file_system.py:73-203`  
- `frontend/src/core/hotkeys/hotkeys.ts:1-283`  
- `frontend/src/components/editor/navigation/navigation.ts:1-200`  
- `frontend/src/components/editor/actions/useNotebookActions.tsx:1-182`  
- `frontend/src/components/editor/output/MarimoErrorOutput.tsx:1-190`  
- `frontend/src/components/editor/chrome/types.ts:1-225`

---

# Page: Frontend Networking and Kernel Connection

# 3.6 Frontend Networking and Kernel Connection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/__mocks__/requests.ts](frontend/src/__mocks__/requests.ts)
- [frontend/src/core/islands/bridge.ts](frontend/src/core/islands/bridge.ts)
- [frontend/src/core/islands/main.ts](frontend/src/core/islands/main.ts)
- [frontend/src/core/kernel/messages.ts](frontend/src/core/kernel/messages.ts)
- [frontend/src/core/network/__tests__/requests-network.test.ts](frontend/src/core/network/__tests__/requests-network.test.ts)
- [frontend/src/core/network/requests-lazy.ts](frontend/src/core/network/requests-lazy.ts)
- [frontend/src/core/network/requests-network.ts](frontend/src/core/network/requests-network.ts)
- [frontend/src/core/network/requests-static.ts](frontend/src/core/network/requests-static.ts)
- [frontend/src/core/network/requests-toasting.tsx](frontend/src/core/network/requests-toasting.tsx)
- [frontend/src/core/network/requests.ts](frontend/src/core/network/requests.ts)
- [frontend/src/core/network/types.ts](frontend/src/core/network/types.ts)
- [frontend/src/core/runtime/__tests__/config.test.ts](frontend/src/core/runtime/__tests__/config.test.ts)
- [frontend/src/core/runtime/__tests__/createWsUrl.test.ts](frontend/src/core/runtime/__tests__/createWsUrl.test.ts)
- [frontend/src/core/runtime/__tests__/runtime.test.ts](frontend/src/core/runtime/__tests__/runtime.test.ts)
- [frontend/src/core/runtime/config.ts](frontend/src/core/runtime/config.ts)
- [frontend/src/core/runtime/runtime.ts](frontend/src/core/runtime/runtime.ts)
- [frontend/src/core/wasm/bridge.ts](frontend/src/core/wasm/bridge.ts)
- [frontend/src/core/websocket/__tests__/useMarimoKernelConnection.hook.test.tsx](frontend/src/core/websocket/__tests__/useMarimoKernelConnection.hook.test.tsx)
- [frontend/src/core/websocket/__tests__/useMarimoKernelConnection.test.ts](frontend/src/core/websocket/__tests__/useMarimoKernelConnection.test.ts)
- [frontend/src/core/websocket/transports/basic.ts](frontend/src/core/websocket/transports/basic.ts)
- [frontend/src/core/websocket/transports/transport.ts](frontend/src/core/websocket/transports/transport.ts)
- [frontend/src/core/websocket/transports/ws.ts](frontend/src/core/websocket/transports/ws.ts)
- [frontend/src/core/websocket/types.ts](frontend/src/core/websocket/types.ts)
- [frontend/src/core/websocket/useMarimoKernelConnection.tsx](frontend/src/core/websocket/useMarimoKernelConnection.tsx)
- [frontend/src/core/websocket/useWebSocket.tsx](frontend/src/core/websocket/useWebSocket.tsx)
- [marimo/_cli/development/commands.py](marimo/_cli/development/commands.py)

</details>



This page documents the frontend networking layer in marimo, focusing on the request abstractions (including direct network requests, static mode requests, and lazy/toasting wrappers), the use of OpenAPI-generated types, the lifecycle of the WebSocket kernel connection, and kernel message handling in the React frontend.

---

## 3.6.1 Overview

The frontend communicates with the backend kernel primarily through HTTP requests and WebSocket connections. The request layer abstracts REST API calls using generated OpenAPI types for type safety and clarity. There are multiple request implementations:

- **Network requests** that perform live HTTP calls.
- **Static requests** that simulate no-op behavior for static notebooks (no kernel).
- **Lazy and toasting wrappers** that provide deferred or UX-enhanced request handling.

For real-time kernel interaction, the frontend manages a WebSocket connection lifecycle that:

- Establishes and authenticates sessions.
- Handles incoming kernel messages (cell states, UI updates, errors).
- Manages connection states and retries.

---

## 3.6.2 Request Layer

### 3.6.2.1 Generated OpenAPI Types

The frontend type system relies on types generated from the OpenAPI schema defined in the backend and consumed via the `@marimo-team/marimo-api` package. These types describe requests, responses, and kernel data contracts, ensuring consistent and type-safe API usage between frontend and backend.

In `frontend/src/core/network/types.ts`, these types are re-exported and aliased as `schemas`. This includes:

- Requests and responses for kernel operations (`EditRequests`, `RunRequests`),
- Notebook cell configuration and runtime state types,
- File system operations (`FileCreateRequest`, `FileDeleteResponse`),
- Exporting formats (`ExportAsHTMLRequest`, `ExportAsMarkdownRequest`),
- Kernel control commands (restart, interrupt, save),
- Function calls and AI completion requests.

Types like `RuntimeState` specify cell execution statuses (e.g., `queued`, `running`, `idle`) as string unions.

Example excerpt for request methods:
```ts
export type EditRequests = {
  sendComponentValues: (request: schemas["SetUIElementValueRequest"]) => Promise<null>;
  sendRestart: () => Promise<null>;
  // ...additional methods for kernel control
};
```

Utilizing these generated typings enables the frontend to safely call the REST endpoints and handle responses with strict compliance to the backend API contract.

Sources: `frontend/src/core/network/types.ts:1-136`()

---

### 3.6.2.2 Network Requests Implementation (`requests-network.ts`)

The main frontend implementation for live interaction with the backend is in `requests-network.ts`.

The function `createNetworkRequests()` creates an object implementing both `EditRequests` and `RunRequests`, with methods that:

- Lazy-load the HTTP API client configured with the current runtime manager (which provides URLs and auth headers).
- Include HTTP headers for authentication, set via `sessionHeaders()`.
- Handle REST POST requests mapped to backend routes (e.g., `/api/kernel/run`, `/api/kernel/save`).
- Support form data POSTs transparently by overriding the body serializer.
- Wait for the websocket connection to open before sending certain requests to ensure kernel readiness.

Example method for sending UI element updates:
```ts
sendComponentValues: (request) => {
  return getClient()
    .POST("/api/kernel/set_ui_element_value", {
      body: request,
      params: getParams(),
    })
    .then(handleResponseReturnNull);
},
```

Similarly, other methods like `sendRun`, `sendRestart`, `sendFormat` abstract kernel API endpoints, handling responses and errors consistently.

This implementation is the default for connected, editable notebooks running against a live backend.

Sources: `frontend/src/core/network/requests-network.ts:1-228`()

---

### 3.6.2.3 Static Requests Implementation (`requests-static.ts`)

For static notebooks or exported HTML without a kernel backend, `createStaticRequests()` provides a no-op stub implementation.

Key aspects:

- Calls that mutate kernel state or request execution throw explicit errors or log warnings, asserting they should never be called in this mode.
- UI element update attempts show a toast notification informing users that interactive features are disabled.
- Read-only methods return `null` or simple placeholders.
- This design prevents accidental mutation attempts and signals the UI about the static nature of the notebook.

Example snippet:
```ts
export function createStaticRequests(): EditRequests & RunRequests {
  const throwNotInEditMode = () => {
    throw new Error("Unreachable. Expected to be in run mode");
  };

  return {
    sendComponentValues: async () => {
      showStaticNotebookToast();
      Logger.log("Updating UI elements is not supported in static mode");
      return null;
    },
    sendRun: throwNotInEditMode,
    sendRestart: throwNotInEditMode,
    // ...all other mutating methods throw similarly
  };
}
```

A toast is shown once per session to alert users that the notebook is running in static mode.

Sources: `frontend/src/core/network/requests-static.ts:1-110`()

---

### 3.6.2.4 Lazy and Toasting Wrappers (Summary)

The codebase also contains lightweight wrappers in `requests-lazy.ts` and `requests-toasting.tsx` (not detailed here) that enhance request clients by adding:

- Lazy initialization, deferring request client creation until needed.
- Toast/notification support to surface errors or important messages to users elegantly.

These wrappers compose on top of the base network or static request clients, enriching them with UX or performance behavior.

---

## 3.6.3 WebSocket Kernel Connection Lifecycle

### 3.6.3.1 RuntimeManager and URLs

The `RuntimeManager` class (in `frontend/src/core/runtime/runtime.ts`) is responsible for managing runtime endpoint URLs, authentication, and connection configuration.

- It validates the base runtime URL and holds runtime config flags (e.g., `lazy` mode).
- Offers formatted HTTP and WebSocket URLs, augmenting them with auth tokens or session IDs as needed.
- Supports cross-origin requests by injecting `access_token` query parameters when cookies are unavailable, to maintain authentication security.
- Provides URLs for kernel WebSocket (`getWsURL(sessionId)`) and Server Sent Events (SSE) fallback (`getSseURL(sessionId)`).
- Also constructs URLs for integrated subsystems like terminals and language servers.

Example `getWsURL(sessionId)` method:
```ts
public getWsURL(sessionId: SessionId): URL {
  return this.formatWsURL("/ws", this.getSessionSearchParams(sessionId));
}
```

The class is a key abstraction bridging runtime configuration and connection initiation, used by the frontend request layer and websocket hooks.

Sources: `frontend/src/core/runtime/runtime.ts:12-204`()

---

### 3.6.3.2 Connection Transport and Hook

The `useConnectionTransport` hook (`frontend/src/core/websocket/useWebSocket.tsx`) abstracts WebSocket and SSE connection lifecycle in React.

- Provides a basic no-op transport for static mode.
- Uses special Pyodide transport for WASM runtimes.
- Chooses between SSE and WebSocket transports based on runtime configuration.
- Adds event listeners for lifecycle events (open, message, close, error).
- Implements reconnection logic when connections drop unexpectedly.
- Returns the active connection transport object for sending and receiving kernel messages.

Example usage core logic:
```ts
export function useConnectionTransport(options: UseConnectionTransportOptions) {
  const [transport] = useState<IConnectionTransport>(() => {
    const socket = createConnectionTransport(options);
    socket.addEventListener("open", options.onOpen);
    socket.addEventListener("message", options.onMessage);
    // ...other listeners
    return socket;
  });
  // ...effect to handle reconnect on close
  return transport;
}
```

This hook is the foundational entry point for establishing real-time kernel communication in the React app.

Sources: `frontend/src/core/websocket/useWebSocket.tsx:1-88`()

---

### 3.6.3.3 Kernel Connection Hook — Message Handling

The `useMarimoKernelConnection` hook manages the full WebSocket connection lifecycle and message handling for the kernel.

- It classifies WebSocket close events by backend semantics, such as `MARIMO_NO_SESSION`, `MARIMO_SHUTDOWN`, or `MARIMO_UNAUTHORIZED`, to decide on reconnection or terminating the session.
- Incoming messages (often JSON or binary JSON with base64 buffer encodings) are parsed and dispatched as typed `NotificationMessageData` events.
- These notifications update frontend Jotai state atoms for cell updates, UI elements, banners, error states, debugging info, and cache synchronization.
- Manages connection states like connecting, connected, reconnecting, and closed, exposed for frontend UI responsiveness.
- Handles edge cases such as buffers embedded in JSON messages and defers message consumption when necessary.
- Provides automatic retries, session resumption, or clean shutdowns based on server signals.

Excerpt illustrating close reason classification:
```ts
export function classifyCloseEvent(event: { reason?: string }): CloseDecision {
  switch (event.reason as CloseReason | undefined) {
    case "MARIMO_NO_SESSION":
      return { kind: "terminal", status: { state: WebSocketState.CLOSED, clean: false, code: 4404 }, closeTransport: true };
    // Other cases like MARIMO_SHUTDOWN, MARIMO_UNAUTHORIZED ...
    default:
      return { kind: "retry", status: { state: WebSocketState.CONNECTING } };
  }
}
```

This hook forms the resilient kernel connection manager that drives live notebook execution and reactive updates.

Sources: `frontend/src/core/websocket/useMarimoKernelConnection.tsx:1-188`()

---

### 3.6.3.4 Pyodide and Islands Bridges (WASM and Islands Modes)

When running notebooks fully in-browser via WebAssembly (Pyodide), the frontend uses specialized bridges instead of a remote kernel connection.

- The `PyodideBridge` (in `frontend/src/core/wasm/bridge.ts`) creates a Web Worker running Pyodide. It manages:

  - Worker lifecycle and RPC calls.
  - Translates kernel API calls into worker messages.
  - Receives kernel message events and dispatches them to frontend consumers.
  - Supports an embedded save worker to asynchronously save notebooks.

- The `IslandsPyodideBridge` (`frontend/src/core/islands/bridge.ts`) supports multi-app islands mode:

  - Tracks multiple app sessions and session generations.
  - Routes messages selectively to active session generations, discarding stale messages.
  - Parses and materializes island components in the document.
  - Manages replacement, synchronization, and error handling for islanded apps.

Both bridges implement the `EditRequests` and `RunRequests` interfaces for API consistency but run kernel code locally in workers, eliminating network overhead.

Sources:  
- `frontend/src/core/wasm/bridge.ts:51-193`  
- `frontend/src/core/islands/bridge.ts:40-193`  

---

## 3.6.4 Data Flow and Sequence Diagram

This diagram depicts the layered data flow between React UI components, requests layers, runtime management, WebSocket transport, and backend kernel.

```mermaid
sequenceDiagram
  participant UI as "React Components / Hooks"
  participant ReqLayer as "Requests Layer (requests-network, requests-static)"
  participant Runtime as "RuntimeManager"
  participant WSConn as "WebSocket / Transport"
  participant Kernel as "Backend Kernel (WS Server)"

  UI->>ReqLayer: Invoke Request (e.g. sendRun)
  ReqLayer->>Runtime: Get URLs, Auth Headers
  ReqLayer->>Kernel: HTTP POST REST call
  Kernel-->>ReqLayer: Response
  ReqLayer-->>UI: Response Promise resolves

  Note over UI,WSConn: Establish and manage persistent WebSocket connection

  WSConn->>Kernel: Open WebSocket (wss://.../ws?session_id=xxx)
  Kernel-->>WSConn: Accept / send Notification messages
  WSConn-->>UI: Emit 'message' event with Notification payload
  UI->>UI: Update cells, UI, errors based on notification

  alt WASM mode
    UI->>PyodideBridge: RPC calls to Worker
    PyodideBridge->>Worker: PostMessage RPC
    Worker-->>PyodideBridge: RPC Replies
    PyodideBridge-->>UI: Notify kernel messages
  end
```

Sources:  
- `frontend/src/core/network/requests-network.ts`  
- `frontend/src/core/runtime/runtime.ts`  
- `frontend/src/core/websocket/useWebSocket.tsx`  
- `frontend/src/core/websocket/useMarimoKernelConnection.tsx`  
- `frontend/src/core/wasm/bridge.ts`  
- `frontend/src/core/islands/bridge.ts`  

---

## 3.6.5 Code Entity Map Diagram

This diagram connects the natural language concepts involved in frontend networking and kernel connection to their corresponding codebase entities.

```mermaid
graph TD

  subgraph "Request Layer"
    RN["requests-network.ts"]
    RS["requests-static.ts"]
    RL["requests-lazy.ts / requests-toasting.tsx"]
    OT["OpenAPI Types (network/types.ts)"]
  end

  subgraph "Kernel Connection Lifecycle"
    RM["RuntimeManager (runtime/runtime.ts)"]
    WS["useConnectionTransport (websocket/useWebSocket.tsx)"]
    MKC["useMarimoKernelConnection (websocket/useMarimoKernelConnection.tsx)"]
  end

  subgraph "WASM & Islands Bridges"
    PB["PyodideBridge (wasm/bridge.ts)"]
    IB["IslandsPyodideBridge (islands/bridge.ts)"]
  end

  UI["React Components / Hooks"] --> RN
  UI --> RS
  UI --> RL
  RN --> OT
  RS --> OT
  RL --> OT

  RN --> RM
  RM --> WS
  WS --> MKC
  MKC --> UI

  UI --> PB
  PB --> UI
  UI --> IB
  IB --> UI
```

- React UI components and hooks interact primarily with the request layer and kernel connection hooks.
- The request layer includes multiple implementations (`requests-network`, `requests-static`, and wrappers) typed by OpenAPI types.
- `RuntimeManager` governs endpoint and auth URL generation.
- The WebSocket connection is managed by `useConnectionTransport` and `useMarimoKernelConnection`.
- WASM/notebook execution modes use `PyodideBridge` or `IslandsPyodideBridge` to run kernels in local workers.

Sources:  
- `frontend/src/core/network/requests-network.ts`  
- `frontend/src/core/network/requests-static.ts`  
- `frontend/src/core/network/types.ts`  
- `frontend/src/core/runtime/runtime.ts`  
- `frontend/src/core/websocket/useWebSocket.tsx`  
- `frontend/src/core/websocket/useMarimoKernelConnection.tsx`  
- `frontend/src/core/wasm/bridge.ts`  
- `frontend/src/core/islands/bridge.ts`

---

## 3.6.6 Kernel Message Handling

The frontend receives kernel updates as `NotificationMessageData` objects over the WebSocket connection or local WASM workers.

Core notification types include:

- **CellNotification**: Provides granular updates for individual cell execution status, outputs, console logs, and metadata on run state changes.
- **RemoveUIElementsNotification**: Directs the removal of UI elements or widgets associated with a cell or output node, typically after cell deletion or re-execution.
- **FunctionCallResultNotification**: Contains results or errors produced by invoking kernel functions from the frontend.
- **UIElementMessageNotification**: Updates reactive UI widgets with new values or events.

The kernel connection hook dispatches these notifications to handlers that update Jotai atoms and internal frontend registries:

- Cell updates update the notebook cell state graph and rendering.
- UI element messages propagate changes to the registered widget instances.
- Removal notifications clear stale UI elements.
- Banners and error outputs are displayed reactively.
- Debugger and breakpoint-related messages synchronize IDE state.

Kernel messages are encoded to handle raw buffers embedded as base64 strings, which are decoded before processing.

This pipeline ensures frontend UI consistency with kernel state, enabling reactive notebook execution and widget interaction.

Sources:  
- `frontend/src/core/kernel/messages.ts`  
- `frontend/src/core/websocket/useMarimoKernelConnection.tsx:10-60`  
- `marimo/_messaging/notification.py` (message schema)

---

# Summary

This section detailed the full frontend networking and kernel connection stack in marimo:

- Strongly typed request interfaces powered by OpenAPI-generated types.
- Multiple request implementations for live networked, static, and lazy modes.
- A centralized runtime manager for auth and URL handling.
- A React hook managing the WebSocket transport lifecycle with robust close reason classification and automatic reconnection.
- Integration of WASM kernel bridges for Pyodide and Islands execution modes.
- Comprehensive handling of kernel notifications to update notebook UI and internal state.

Together, these components enable seamless, reactive communication between frontend UI and backend kernel, supporting editing, execution, and interactive notebook features.

---

# References

- `frontend/src/core/network/types.ts:1-136`  
- `frontend/src/core/network/requests-network.ts:1-228`  
- `frontend/src/core/network/requests-static.ts:1-110`  
- `frontend/src/core/runtime/runtime.ts:12-204`  
- `frontend/src/core/websocket/useWebSocket.tsx:1-88`  
- `frontend/src/core/websocket/useMarimoKernelConnection.tsx:1-188`  
- `frontend/src/core/wasm/bridge.ts:51-193`  
- `frontend/src/core/islands/bridge.ts:40-193`  
- `marimo/_messaging/notification.py:1-199`

---

# Page: Plugin and UI System

# Plugin and UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/plugins/impl/CheckboxPlugin.tsx](frontend/src/plugins/impl/CheckboxPlugin.tsx)
- [frontend/src/plugins/impl/RadioPlugin.tsx](frontend/src/plugins/impl/RadioPlugin.tsx)
- [frontend/src/plugins/impl/RefreshPlugin.tsx](frontend/src/plugins/impl/RefreshPlugin.tsx)
- [frontend/src/plugins/impl/SwitchPlugin.tsx](frontend/src/plugins/impl/SwitchPlugin.tsx)
- [marimo/_plugins/ui/_core/ui_element.py](marimo/_plugins/ui/_core/ui_element.py)
- [marimo/_plugins/ui/_impl/array.py](marimo/_plugins/ui/_impl/array.py)
- [marimo/_plugins/ui/_impl/batch.py](marimo/_plugins/ui/_impl/batch.py)
- [marimo/_plugins/ui/_impl/dictionary.py](marimo/_plugins/ui/_impl/dictionary.py)
- [marimo/_plugins/ui/_impl/microphone.py](marimo/_plugins/ui/_impl/microphone.py)
- [marimo/_plugins/ui/_impl/refresh.py](marimo/_plugins/ui/_impl/refresh.py)
- [marimo/_plugins/ui/_impl/run_button.py](marimo/_plugins/ui/_impl/run_button.py)
- [marimo/_plugins/ui/_impl/switch.py](marimo/_plugins/ui/_impl/switch.py)
- [marimo/_smoke_tests/arrays_and_dicts.py](marimo/_smoke_tests/arrays_and_dicts.py)
- [marimo/_smoke_tests/inputs.py](marimo/_smoke_tests/inputs.py)
- [marimo/_smoke_tests/refresh.py](marimo/_smoke_tests/refresh.py)
- [tests/_plugins/ui/_core/test_ui_element.py](tests/_plugins/ui/_core/test_ui_element.py)
- [tests/_plugins/ui/_impl/test_array.py](tests/_plugins/ui/_impl/test_array.py)
- [tests/_plugins/ui/_impl/test_batch.py](tests/_plugins/ui/_impl/test_batch.py)
- [tests/_plugins/ui/_impl/test_dictionary.py](tests/_plugins/ui/_impl/test_dictionary.py)
- [tests/_plugins/ui/_impl/test_refresh.py](tests/_plugins/ui/_impl/test_refresh.py)
- [tests/_plugins/ui/_impl/test_run_button.py](tests/_plugins/ui/_impl/test_run_button.py)

</details>





## Purpose and Scope

This document provides a high-level overview of marimo’s extensible UI plugin architecture. It enables interactive, reactive elements such as sliders, buttons, tables, dropdowns, and more, defined in Python and synchronized bidirectionally with a React-based frontend. The system underpins marimo’s interactive notebooks by delivering reactive value binding, dynamic updates, and a flexible connection between kernel and UI.

The architecture comprises several key layers:

- **Backend Core:**  
  The `UIElement` base class manages UI state, performs JSON-to-Python value conversions, and handles interaction callbacks. The `UIElementRegistry` maintains mappings from element IDs to instances and manages bindings to cells for reactive execution [marimo/_plugins/ui/_core/ui_element.py:85-143](), [marimo/_plugins/ui/_core/registry.py:21-172]().

- **Composite UI Elements:**  
  Higher-order elements like `array`, `dictionary`, and `batch` encapsulate collections of UI elements, offering composite state and nested views with update propagation [marimo/_plugins/ui/_impl/array.py:19-178](), [marimo/_plugins/ui/_impl/batch.py:52-161](), [marimo/_plugins/ui/_impl/dictionary.py:19-161]().

- **Frontend React Plugins:**  
  Each UI element has a corresponding React component implemented as a custom web component. These are registered via `registerReactComponent` and bootstrapped on the frontend with `initializeUIElement` for synchronized state and event handling [frontend/src/plugins/core/registerReactComponent.tsx:1-202]().

This page introduces the key components and their relationships at a conceptual level. For detailed documentation, API references, and implementation details, see the dedicated child pages:

- [UI Element Architecture](#4.1) — Core base class, element registry, reactive binding, form and batch wrappers, lens support, and input plugin implementations  
- [Table and DataFrame System](#4.2) — Table/dataframe abstractions, frontend data grid plugin, column summaries, filtering, sorting, and selection modes  
- [Output System](#4.3) — Output rendering, formatter registry, media plugins, progress reporting, and output serialization  
- [Visualization Plugins](#4.4) — Altair/Vega-Lite, Plotly, Matplotlib integration, Panel/HoloViews, and interactive data explorer  
- [Data Sources and SQL Integration](#4.5) — SQL execution engines, dataset discovery, connection UIs, cloud storage browsing, and SQL cells in the reactive graph  

---

## UIElement Architecture and Reactive Value Binding

At the core of marimo’s plugin system is the generic abstract base class:

```python
class UIElement[S, T](Html):
    ...
```

- `S` is the JSON-serializable value type exchanged with the frontend (e.g., `bool`, `str`, `dict`).
- `T` is the Python-side value type after converting from `S`.

The class extends a generic `Html` output element with reactive state and event callbacks. Its key responsibilities include:

- Maintaining a unique object ID to identify UI elements across kernel/frontend boundaries.
- Bridging frontend JSON values to Python semantics via the `_convert_value` method.
- Allowing callback hooks (`on_change`) executed server-side when the frontend value changes.
- Managing lenses for nested views of higher-order elements, enabling composite UI interactions.

This abstraction allows various input widgets and layouts (e.g., sliders, switches, forms) to implement custom conversion and behavior while aligning with marimo’s reactive execution model [marimo/_plugins/ui/_core/ui_element.py:85-143]().

### Reactive Update Flow

The value update workflow typically proceeds as follows:

1. The user interacts with a widget in the frontend React UI; this emits a new JSON value snapshot `S`.
2. The frontend transmits the element’s update, identified by its unique object ID, back to the marimo kernel.
3. The kernel’s `UIElementRegistry` resolves the ID to a `UIElement` instance and applies `_convert_value` to decode the new Python value `T`.
4. It triggers reactive re-execution of all notebook cells that bind to the element’s state.
5. The kernel pushes updated values downstream, leading to UI refresh and continued synchronization.

### Higher-Order Elements and Lensing

Marimo supports composite UI elements that wrap collections of child `UIElement`s with integrated value propagation:

- `array`: an ordered sequence of UIElements, exposing a list-like value [marimo/_plugins/ui/_impl/array.py:19-178]().
- `dictionary`: a mapping of named UIElements, providing dict-like access and reactive updates [marimo/_plugins/ui/_impl/dictionary.py:19-161]().
- `batch`: encapsulates named UI elements composed within a templated HTML or markdown string, merging values in one cohesive batch object [marimo/_plugins/ui/_impl/batch.py:52-161]().

Complex updates to nested elements are managed with a **Lens** abstraction that tracks parent-child relationships via element IDs and keys. This enables updates to propagate correctly from child views back to parent containers and ultimately to the reactive notebook graph [marimo/_plugins/ui/_core/ui_element.py:53-67](), [marimo/_plugins/ui/_core/registry.py:129-153]().

### Backend & Frontend UI Plugin Relationship

```mermaid
graph TD

  subgraph "Backend (Python / marimo/_plugins/ui/)"
    UIElement["UIElement[S, T]"]
    Registry["UIElementRegistry"]
    Array["array (UIElement subclass)"]
    Dictionary["dictionary (extends batch)"]
    Batch["_batch_base (UIElement container)"]
    Refresh["refresh UIElement (auto refresh-triggering)"]
  end

  subgraph "Frontend (React Components)"
    Register["registerReactComponent()"]
    Initialize["initializeUIElement()"]
    RadioPlugin["RadioPlugin (marimo-radio)"]
    CheckboxPlugin["CheckboxPlugin (marimo-checkbox)"]
    RefreshPlugin["RefreshPlugin (marimo-refresh)"]
    DataTablePlugin["DataTablePlugin"]
  end

  UIElement --> Registry
  Batch --> UIElement
  Array --> UIElement
  Dictionary --> Batch
  Refresh --> UIElement

  Registry --> Initialize
  Initialize --> Register
  Register --> RadioPlugin
  Register --> CheckboxPlugin
  Register --> RefreshPlugin
  Register --> DataTablePlugin

  UIElement -- "syncs values/events" --> Register
```

This diagram illustrates the split between backend Python UIElement instances managing reactive dataflow and the frontend React plugin components registered as custom web components that render UI and send updates.

**Sources:**  
[marimo/_plugins/ui/_core/ui_element.py:53-143](), [marimo/_plugins/ui/_core/registry.py:21-172](), [marimo/_plugins/ui/_impl/array.py:19-178](), [marimo/_plugins/ui/_impl/batch.py:52-161](), [marimo/_plugins/ui/_impl/dictionary.py:19-161](), [frontend/src/plugins/core/registerReactComponent.tsx:1-202](), [frontend/src/plugins/impl/RadioPlugin.tsx:1-81](), [frontend/src/plugins/impl/CheckboxPlugin.tsx:1-59](), [marimo/_plugins/ui/_impl/refresh.py:14-111]()

---

## Table and DataFrame System

Marimo’s UI plugin system includes a comprehensive facility for tabular data exploration:

- `mo.ui.table` and `mo.ui.dataframe` expose interactive data grids backed by a Python TableManager abstraction.
- The frontend DataTablePlugin enables features like sorting, filtering, pagination, and cell selection.
- These plugins tightly integrate with marimo’s reactive dataflow, allowing data transforms and selections to trigger kernel recalculations.
- The Data Editor plugin supports inline editing of data frames with reactive synchronization.

This subsystem empowers creating rich data exploration and manipulation panels directly within notebooks, tightly integrated with SQL engines and dataframe backends.

Refer to [Table and DataFrame System](#4.2) for in-depth coverage including transform handlers, code printing, column summaries, and selection modes.

**Sources:**  
[marimo/_plugins/ui/_impl/table.py:88-107](), [marimo/_plugins/ui/_impl/data_editor.py:51-54](), [frontend/src/plugins/plugins.ts:63-97]()

---

## Output and Layout System

Marimo distinguishes between **Stateful UIElements** with reactive values and **Stateless UI Layouts** that structure content:

- Stateless layout components like `mo.hstack`, `mo.vstack`, `mo.accordion`, and `mo.tabs` are implemented as pure output elements arranging children without reactive state [marimo/__init__.py:118-140]().
- Output formatting functions like `mo.md`, `mo.Html`, and `mo.as_html` handle Markdown and HTML serialization for rich outputs.
- The output system supports media plugins (images, downloads), progress/status reporting, console output capturing, and output serialization for notebook display.

This layered output architecture enables flexible UI layouts and extensible output formats alongside reactive widgets.

See [Output System](#4.3) for technical details on formatting, serialization, layout functions, and plugin integration.

**Sources:**  
[marimo/_plugins/ui/_core/ui_element.py:85-112](), [marimo/_plugins/stateless/flex.py:123-140](), [marimo/__init__.py:109-140]()

---

## Visualization and Specialized Plugins

Marimo’s ecosystem features specialized plugins for interactive data visualization and utility:

- **Altair/Vega-Lite** plugin provides interactive chart specification, transformation, and selection [frontend/src/plugins/plugins.ts:60-97]().
- **Plotly** plugin allows dynamic, interactive charts in outputs.
- **Matplotlib** integration renders static and animated figures bound to notebook cells.
- The lightweight **refresh** plugin triggers automatic periodic re-execution of notebook cells for dynamic updates [marimo/_plugins/ui/_impl/refresh.py:14-58]().

These plugins extend marimo’s reactive UI capabilities with rich visual and automated behaviors.

For complete documentation, see the [Visualization Plugins](#4.4) page.

**Sources:**  
[frontend/src/plugins/plugins.ts:60-97](), [marimo/_plugins/ui/_impl/refresh.py:14-58]()

---

## Data Sources and SQL Integration

Marimo integrates SQL execution deeply into its UI and reactive kernel:

- SQL statement execution uses DuckDB internally, with an abstraction layer supporting multiple SQL engines like SQLAlchemy, Ibis, ClickHouse, and DBAPI drivers [marimo/_plugins/ui/__init__.py:50-89]().
- Dataset discovery and connection forms are exposed as UI panels, enabling seamless browsing and targeting of data sources.
- External cloud storage browsing and dataset registration extend the data sources panel.
- SQL cells link into the reactive execution graph, triggering downstream updates.

For technical details on SQL execution, data source management, connection UIs, and SQL cells, see [Data Sources and SQL Integration](#4.5).

**Sources:**  
[marimo/_plugins/ui/__init__.py:50-89]()

---

# Summary

The marimo plugin and UI system implements a robust, extensible framework for interactive notebook user interfaces with seamless synchronization between Python kernel state and React frontend components. The `UIElement` base class defines the core widget contract of reactive value binding with comprehensive type conversion and nested views via lenses. Composite elements like arrays, dictionaries, and batches enable complex UI layouts and state grouping.

In conjunction, the system includes sophisticated table/dataframe support, a flexible output rendering pipeline, rich visualization plugins, and integrated SQL data sources. Together these subsystems empower building rich, reactive data-driven notebooks with an interactive user experience.

For extensive in-depth details on each subsystem, API, and implementation, please refer to the corresponding child pages.

---

**Sources:**  
- [marimo/_plugins/ui/_core/ui_element.py:53-143]()  
- [marimo/_plugins/ui/_core/registry.py:21-172]()  
- [marimo/_plugins/ui/_impl/array.py:19-178]()  
- [marimo/_plugins/ui/_impl/batch.py:52-161]()  
- [marimo/_plugins/ui/_impl/dictionary.py:19-161]()  
- [frontend/src/plugins/core/registerReactComponent.tsx:1-202]()  
- [frontend/src/plugins/impl/RadioPlugin.tsx:1-81]()  
- [frontend/src/plugins/impl/CheckboxPlugin.tsx:1-59]()  
- [marimo/_plugins/ui/_impl/refresh.py:14-111]()  
- [marimo/_plugins/ui/_impl/table.py:88-107]()  
- [marimo/_plugins/ui/_impl/data_editor.py:51-54]()  
- [marimo/__init__.py:109-140]()  
- [marimo/_plugins/stateless/flex.py:123-140]()  
- [marimo/_plugins/ui/__init__.py:50-89]()

---

# Page: UI Element Architecture

# UI Element Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/inputs/anywidget.md](docs/api/inputs/anywidget.md)
- [examples/ui/file_browser.py](examples/ui/file_browser.py)
- [frontend/e2e-tests/py/components.py](frontend/e2e-tests/py/components.py)
- [frontend/src/__tests__/main.test.tsx](frontend/src/__tests__/main.test.tsx)
- [frontend/src/components/data-table/__tests__/column_formatting.test.ts](frontend/src/components/data-table/__tests__/column_formatting.test.ts)
- [frontend/src/components/data-table/__tests__/pagination.test.tsx](frontend/src/components/data-table/__tests__/pagination.test.tsx)
- [frontend/src/components/data-table/cell-selection/__tests__/feature.test.ts](frontend/src/components/data-table/cell-selection/__tests__/feature.test.ts)
- [frontend/src/components/data-table/column-formatting/feature.ts](frontend/src/components/data-table/column-formatting/feature.ts)
- [frontend/src/components/data-table/column-formatting/types.ts](frontend/src/components/data-table/column-formatting/types.ts)
- [frontend/src/components/editor/file-tree/file-name-input.tsx](frontend/src/components/editor/file-tree/file-name-input.tsx)
- [frontend/src/components/editor/file-tree/file-operations.tsx](frontend/src/components/editor/file-tree/file-operations.tsx)
- [frontend/src/components/editor/header/filename-input.tsx](frontend/src/components/editor/header/filename-input.tsx)
- [frontend/src/components/editor/output/TextOutput.tsx](frontend/src/components/editor/output/TextOutput.tsx)
- [frontend/src/components/editor/output/useWrapText.ts](frontend/src/components/editor/output/useWrapText.ts)
- [frontend/src/components/forms/form-utils.ts](frontend/src/components/forms/form-utils.ts)
- [frontend/src/components/forms/form.tsx](frontend/src/components/forms/form.tsx)
- [frontend/src/components/forms/switchable-multi-select.tsx](frontend/src/components/forms/switchable-multi-select.tsx)
- [frontend/src/components/home/state.ts](frontend/src/components/home/state.ts)
- [frontend/src/components/ui/combobox.tsx](frontend/src/components/ui/combobox.tsx)
- [frontend/src/components/ui/input.tsx](frontend/src/components/ui/input.tsx)
- [frontend/src/components/ui/number-field.tsx](frontend/src/components/ui/number-field.tsx)
- [frontend/src/components/ui/slider.tsx](frontend/src/components/ui/slider.tsx)
- [frontend/src/components/ui/textarea.tsx](frontend/src/components/ui/textarea.tsx)
- [frontend/src/core/dom/__tests__/htmlUtils.test.ts](frontend/src/core/dom/__tests__/htmlUtils.test.ts)
- [frontend/src/core/dom/ui-element.css](frontend/src/core/dom/ui-element.css)
- [frontend/src/hooks/useIsDragging.tsx](frontend/src/hooks/useIsDragging.tsx)
- [frontend/src/plugins/core/__test__/registerReactComponent.test.ts](frontend/src/plugins/core/__test__/registerReactComponent.test.ts)
- [frontend/src/plugins/core/builder.ts](frontend/src/plugins/core/builder.ts)
- [frontend/src/plugins/core/registerReactComponent.tsx](frontend/src/plugins/core/registerReactComponent.tsx)
- [frontend/src/plugins/core/rpc.ts](frontend/src/plugins/core/rpc.ts)
- [frontend/src/plugins/impl/CheckboxPlugin.tsx](frontend/src/plugins/impl/CheckboxPlugin.tsx)
- [frontend/src/plugins/impl/DatePickerPlugin.tsx](frontend/src/plugins/impl/DatePickerPlugin.tsx)
- [frontend/src/plugins/impl/DropdownPlugin.tsx](frontend/src/plugins/impl/DropdownPlugin.tsx)
- [frontend/src/plugins/impl/FileBrowserPlugin.tsx](frontend/src/plugins/impl/FileBrowserPlugin.tsx)
- [frontend/src/plugins/impl/FileUploadPlugin.tsx](frontend/src/plugins/impl/FileUploadPlugin.tsx)
- [frontend/src/plugins/impl/FormPlugin.tsx](frontend/src/plugins/impl/FormPlugin.tsx)
- [frontend/src/plugins/impl/MultiselectPlugin.tsx](frontend/src/plugins/impl/MultiselectPlugin.tsx)
- [frontend/src/plugins/impl/RadioPlugin.tsx](frontend/src/plugins/impl/RadioPlugin.tsx)
- [frontend/src/plugins/impl/RangeSliderPlugin.tsx](frontend/src/plugins/impl/RangeSliderPlugin.tsx)
- [frontend/src/plugins/impl/RefreshPlugin.tsx](frontend/src/plugins/impl/RefreshPlugin.tsx)
- [frontend/src/plugins/impl/SearchableSelect.tsx](frontend/src/plugins/impl/SearchableSelect.tsx)
- [frontend/src/plugins/impl/SliderPlugin.tsx](frontend/src/plugins/impl/SliderPlugin.tsx)
- [frontend/src/plugins/impl/SwitchPlugin.tsx](frontend/src/plugins/impl/SwitchPlugin.tsx)
- [frontend/src/plugins/impl/TextAreaPlugin.tsx](frontend/src/plugins/impl/TextAreaPlugin.tsx)
- [frontend/src/plugins/impl/TextInputPlugin.tsx](frontend/src/plugins/impl/TextInputPlugin.tsx)
- [frontend/src/plugins/impl/__tests__/DropdownPlugin.test.tsx](frontend/src/plugins/impl/__tests__/DropdownPlugin.test.tsx)
- [frontend/src/plugins/impl/__tests__/FileBrowserPlugin.test.tsx](frontend/src/plugins/impl/__tests__/FileBrowserPlugin.test.tsx)
- [frontend/src/plugins/impl/__tests__/MultiSelectPlugin.test.ts](frontend/src/plugins/impl/__tests__/MultiSelectPlugin.test.ts)
- [frontend/src/plugins/impl/__tests__/SliderPlugin.test.tsx](frontend/src/plugins/impl/__tests__/SliderPlugin.test.tsx)
- [frontend/src/plugins/impl/anywidget/AnyWidgetPlugin.tsx](frontend/src/plugins/impl/anywidget/AnyWidgetPlugin.tsx)
- [frontend/src/plugins/impl/anywidget/__tests__/AnyWidgetPlugin.test.tsx](frontend/src/plugins/impl/anywidget/__tests__/AnyWidgetPlugin.test.tsx)
- [frontend/src/plugins/impl/anywidget/__tests__/model.test.ts](frontend/src/plugins/impl/anywidget/__tests__/model.test.ts)
- [frontend/src/plugins/impl/anywidget/model.ts](frontend/src/plugins/impl/anywidget/model.ts)
- [frontend/src/plugins/impl/anywidget/types.ts](frontend/src/plugins/impl/anywidget/types.ts)
- [frontend/src/plugins/impl/data-frames/forms/__tests__/__snapshots__/form.test.tsx.snap](frontend/src/plugins/impl/data-frames/forms/__tests__/__snapshots__/form.test.tsx.snap)
- [frontend/src/plugins/impl/data-frames/forms/__tests__/form.test.tsx](frontend/src/plugins/impl/data-frames/forms/__tests__/form.test.tsx)
- [frontend/src/plugins/impl/data-frames/forms/renderers.tsx](frontend/src/plugins/impl/data-frames/forms/renderers.tsx)
- [frontend/src/plugins/types.ts](frontend/src/plugins/types.ts)
- [frontend/src/stories/file-upload.stories.tsx](frontend/src/stories/file-upload.stories.tsx)
- [frontend/src/utils/__tests__/numbers.test.ts](frontend/src/utils/__tests__/numbers.test.ts)
- [frontend/src/utils/errors.ts](frontend/src/utils/errors.ts)
- [frontend/src/utils/json/__tests__/base64.test.ts](frontend/src/utils/json/__tests__/base64.test.ts)
- [frontend/src/utils/json/base64.ts](frontend/src/utils/json/base64.ts)
- [frontend/src/utils/numbers.ts](frontend/src/utils/numbers.ts)
- [frontend/src/utils/pathUtils.test.ts](frontend/src/utils/pathUtils.test.ts)
- [frontend/src/utils/pathUtils.ts](frontend/src/utils/pathUtils.ts)
- [frontend/src/utils/repl.ts](frontend/src/utils/repl.ts)
- [marimo/_cli/export/cloudflare.py](marimo/_cli/export/cloudflare.py)
- [marimo/_output/formatters/anywidget_formatters.py](marimo/_output/formatters/anywidget_formatters.py)
- [marimo/_plugins/ui/_core/registry.py](marimo/_plugins/ui/_core/registry.py)
- [marimo/_plugins/ui/_core/ui_element.py](marimo/_plugins/ui/_core/ui_element.py)
- [marimo/_plugins/ui/_impl/anywidget/comm_provider.py](marimo/_plugins/ui/_impl/anywidget/comm_provider.py)
- [marimo/_plugins/ui/_impl/anywidget/init.py](marimo/_plugins/ui/_impl/anywidget/init.py)
- [marimo/_plugins/ui/_impl/array.py](marimo/_plugins/ui/_impl/array.py)
- [marimo/_plugins/ui/_impl/batch.py](marimo/_plugins/ui/_impl/batch.py)
- [marimo/_plugins/ui/_impl/comm.py](marimo/_plugins/ui/_impl/comm.py)
- [marimo/_plugins/ui/_impl/dictionary.py](marimo/_plugins/ui/_impl/dictionary.py)
- [marimo/_plugins/ui/_impl/file_browser.py](marimo/_plugins/ui/_impl/file_browser.py)
- [marimo/_plugins/ui/_impl/from_anywidget.py](marimo/_plugins/ui/_impl/from_anywidget.py)
- [marimo/_plugins/ui/_impl/input.py](marimo/_plugins/ui/_impl/input.py)
- [marimo/_plugins/ui/_impl/microphone.py](marimo/_plugins/ui/_impl/microphone.py)
- [marimo/_plugins/ui/_impl/refresh.py](marimo/_plugins/ui/_impl/refresh.py)
- [marimo/_plugins/ui/_impl/run_button.py](marimo/_plugins/ui/_impl/run_button.py)
- [marimo/_plugins/ui/_impl/switch.py](marimo/_plugins/ui/_impl/switch.py)
- [marimo/_plugins/validators.py](marimo/_plugins/validators.py)
- [marimo/_runtime/kernel_request_handlers.py](marimo/_runtime/kernel_request_handlers.py)
- [marimo/_smoke_tests/ansi.py](marimo/_smoke_tests/ansi.py)
- [marimo/_smoke_tests/arrays_and_dicts.py](marimo/_smoke_tests/arrays_and_dicts.py)
- [marimo/_smoke_tests/debounce_input.py](marimo/_smoke_tests/debounce_input.py)
- [marimo/_smoke_tests/inputs.py](marimo/_smoke_tests/inputs.py)
- [marimo/_smoke_tests/inputs/sliders.py](marimo/_smoke_tests/inputs/sliders.py)
- [marimo/_smoke_tests/issues/3962-anywidget-partial-state-2.py](marimo/_smoke_tests/issues/3962-anywidget-partial-state-2.py)
- [marimo/_smoke_tests/issues/3962-anywidget-partial-state.py](marimo/_smoke_tests/issues/3962-anywidget-partial-state.py)
- [marimo/_smoke_tests/issues/5129.py](marimo/_smoke_tests/issues/5129.py)
- [marimo/_smoke_tests/nested.py](marimo/_smoke_tests/nested.py)
- [marimo/_smoke_tests/quak-demo.py](marimo/_smoke_tests/quak-demo.py)
- [marimo/_smoke_tests/refresh.py](marimo/_smoke_tests/refresh.py)
- [marimo/_smoke_tests/third_party/pandas/int_column_names.py](marimo/_smoke_tests/third_party/pandas/int_column_names.py)
- [marimo/_utils/paths.py](marimo/_utils/paths.py)
- [tests/_cli/snapshots/export/ipynb/ipynb_with_errors.txt](tests/_cli/snapshots/export/ipynb/ipynb_with_errors.txt)
- [tests/_cli/snapshots/export/ipynb/ipynb_with_media_outputs.txt](tests/_cli/snapshots/export/ipynb/ipynb_with_media_outputs.txt)
- [tests/_cli/snapshots/export/md/async.txt](tests/_cli/snapshots/export/md/async.txt)
- [tests/_cli/snapshots/export/md/broken.txt](tests/_cli/snapshots/export/md/broken.txt)
- [tests/_cli/snapshots/export/md/export_markdown_with_errors.txt](tests/_cli/snapshots/export/md/export_markdown_with_errors.txt)
- [tests/_plugins/ui/_core/test_registry.py](tests/_plugins/ui/_core/test_registry.py)
- [tests/_plugins/ui/_core/test_ui_element.py](tests/_plugins/ui/_core/test_ui_element.py)
- [tests/_plugins/ui/_impl/anywidget/test_comm_provider.py](tests/_plugins/ui/_impl/anywidget/test_comm_provider.py)
- [tests/_plugins/ui/_impl/test_anywidget.py](tests/_plugins/ui/_impl/test_anywidget.py)
- [tests/_plugins/ui/_impl/test_array.py](tests/_plugins/ui/_impl/test_array.py)
- [tests/_plugins/ui/_impl/test_batch.py](tests/_plugins/ui/_impl/test_batch.py)
- [tests/_plugins/ui/_impl/test_comm.py](tests/_plugins/ui/_impl/test_comm.py)
- [tests/_plugins/ui/_impl/test_dictionary.py](tests/_plugins/ui/_impl/test_dictionary.py)
- [tests/_plugins/ui/_impl/test_file_browser.py](tests/_plugins/ui/_impl/test_file_browser.py)
- [tests/_plugins/ui/_impl/test_input.py](tests/_plugins/ui/_impl/test_input.py)
- [tests/_plugins/ui/_impl/test_refresh.py](tests/_plugins/ui/_impl/test_refresh.py)
- [tests/_plugins/ui/_impl/test_run_button.py](tests/_plugins/ui/_impl/test_run_button.py)
- [tests/_runtime/test_functions.py](tests/_runtime/test_functions.py)
- [tests/_runtime/test_trace.py](tests/_runtime/test_trace.py)
- [tests/_utils/test_paths.py](tests/_utils/test_paths.py)
- [tests/fixtures/notebook_with_media.py](tests/fixtures/notebook_with_media.py)
- [tests/mocks.py](tests/mocks.py)

</details>



**Purpose and Scope**: This document elaborates on marimo's UI element architecture, detailing the design and implementation of the `UIElement` base class, including its registration, reactive binding mechanisms, support for form and batch operations, hierarchical lensed children, frontend web component registration, and input plugin implementations. It covers the data flow, key classes and functions, and interactions between frontend and backend components.

---

## UIElement Base Class Design

The `UIElement` class is the core abstraction for interactive UI components in marimo. It represents an HTML element wrapped with a value that syncs bidirectionally between Python and the frontend, enabling reactive updates and integration into marimo's reactive execution model.

It inherits from `Html`, allowing UI elements to be rendered inside notebooks seamlessly as HTML custom elements [marimo/_plugins/ui/_core/ui_element.py:85-205]().

### Generic Type Parameters

- **S (Frontend Value)**: The JSON-serializable type sent between frontend and backend (e.g., primitive types, dict, list). Bound to `JSONType` [marimo/_plugins/ui/_core/ui_element.py:39-42]().

- **T (Python Value)**: The type of the `.value` property exposed to Python users after conversion from `S`. The transformation is done by `_convert_value()` [marimo/_plugins/ui/_core/ui_element.py:44-47]().

### Construction and Initialization

UIElements follow a carefully structured initialization pattern to support cloning, stable identity across kernel runs, and reactive updates. The constructor captures all element parameters inside an `InitializationArgs` data class, which includes:

- `component_name`: the frontend custom element tag name
- `initial_value`: the initial frontend value sent to the browser
- `label`: optional markdown label
- `on_change`: Python callback on value changes
- `args`: dict of additional JSON-serializable arguments configuring frontend behavior
- `slotted_html`: for nested HTML content inside the custom element
- `functions`: UIElement-specific registered functions callable from frontend RPC

During construction, a new stable id is allocated via the current `RuntimeContext`. Each UIElement is assigned:

- `_random_id` — a random token regenerated on each cell run, used to invalidate cached UI and force re-render.
- `_id` — a stable unique identifier across runs issued via `RuntimeContext.take_id()` ensuring consistent identity for kernel/frontend syncing.

After construction, the element registers itself with the `UIElementRegistry` (accessible via the current runtime context), which manages all active UI elements and coordinates reactivity [marimo/_plugins/ui/_core/ui_element.py:125-230]().

#### Initialization Flow Diagram

```mermaid
graph TB
  User["User creates UIElement (e.g. number picker)"] --> Constructor["UIElement.__init__"]
  Constructor --> InitArgs["Create InitializationArgs instance"]
  Constructor --> RandomId["Generate _random_id (random token)"]
  Constructor --> Context["RuntimeContext.get_context()"]
  Context --> IdAssignment["Assign stable _id via take_id()"]
  Constructor --> Registry["Register in UIElementRegistry"]
```

---

## Reactive Value Conversion and Updates

The core mechanism for handling UI element values is the `_convert_value` method, which converts the frontend value (type S) into the Python-side value (type T). This function is abstract in `UIElement` and implemented by subclasses to handle type-specific conversions and validations [marimo/_plugins/ui/_core/ui_element.py:314-316]().

On the frontend, user interactions trigger value changes, which produce JSON value updates sent over the WebSocket kernel connection. These updates are parsed by the kernel runtime, which resolves any lensed views back to their root UI element before invoking the `_update()` method to set the Python value [marimo/_plugins/ui/_core/registry.py:129-152]().

Updating a UIElement's value normally triggers reactive kernel re-execution of dependent cells according to marimo's reactive model.

### Conversion Examples

- **Primitive UIElements** (e.g., `number`) convert frontend numeric values directly or pass through `None` for blank inputs. The `number` UIElement validates bounds, ensures initial values consistence with start/stop, and applies value changes from the frontend [marimo/_plugins/ui/_impl/input.py:41-143]().

- **Complex elements** like arrays or batch UI elements convert dictionaries of indexed child values into lists or aggregated objects, propagating child element updates upwards and eventually to the root element [marimo/_plugins/ui/_impl/array.py:108-122]().

- **Refresh elements** send interval and tick counts as strings to force reactive invalidation downstream, triggering dependent active cells to update [marimo/_plugins/ui/_impl/refresh.py:100-111]().

### Reactive Value Update Flow Diagram

```mermaid
sequenceDiagram
  participant FE as Frontend (React Web Component)
  participant WS as WebSocket Kernel
  participant Reg as UIElementRegistry
  participant UI as UIElement

  FE->>WS: Send JSON value update on user input
  WS->>Reg: resolve_lens(object_id, new_value)
  Reg-->>WS: Return root UIElement id and resolved value
  WS->>UI: UIElement._update(resolved_value)
  UI->>UI: UIElement._convert_value(resolved_value)
  UI-->>WS: Update Python UIElement.value
  WS->>WS: Trigger reactive re-execution of dependent cells
```

---

## Form and Batch Wrapping

To enable composed user interactions without triggering repeated re-execution, marimo supports wrapping UIElements inside forms or batch containers.

### Form Wrapping (`form` method)

The `UIElement.form()` method enables wrapping any UIElement in a submittable form container element that defers reactive updates until explicit submission, batching multiple changes atomically [marimo/_plugins/ui/_core/ui_element.py:330-344]().

Forms delay `on_change` propagation on individual inputs, instead activating the form's submission event to synchronize all aggregated values at once. This prevents re-executing dependent kernels unnecessarily during intermediate edits.

### Batch Elements

Marimo's `batch` UI element collects several child UIElements to aggregate their states and manipulate them as one atomic value, facilitating grouped reactivity [marimo/_plugins/ui/_impl/batch.py:60-96]().

---

## Lensed Children and Hierarchical UI Elements

UIElements can form hierarchical structures where children act as "views" (lensed children) of a parent element. Interaction with a child UI element affects the parent state.

### Lens Metadata

The `Lens` dataclass stores metadata connecting child views to their parents:

- `parent_id`: The stable UIElementId of the parent element.
- `key`: The key or index at which the child is stored inside the parent's value [marimo/_plugins/ui/_core/ui_element.py:53-68]().

### Resolving Lensed Updates

When a nested UIElement sends a value update, the `UIElementRegistry` recursively resolves the lens chain back to the root UIElement using `resolve_lens`. It applies the update at the appropriate nested path in the root element's value, producing a new composite value that integrates the change.

The updated root UIElement then reacts and may trigger dependent re-execution [marimo/_plugins/ui/_core/registry.py:129-152]().

This lensing mechanism supports complex UIElements like arrays, dictionaries, and batch forms by propagating changes from nested views to the root state seamlessly [marimo/_plugins/ui/_impl/array.py:108-109](), [marimo/_plugins/ui/_impl/batch.py:75-76]().

---

## Frontend Web Component Registration and Plugins

The frontend framework maps marimo UIElements to custom HTML elements registered as Web Components, implemented using React.

### `registerReactComponent.tsx`

This file provides a factory function for defining React-based custom web components. It supports:

- Registering a Web Component with lifecycle methods.
- Using a `MutationObserver` to watch attribute changes and update React props accordingly.
- Dispatching custom DOM events (`MarimoValueUpdateEvent`) when React state changes propagate to the kernel.
- Proxying plugin function calls from React components to backend RPC commands with retry logic.

This provides the bi-directional linking between React rendering and marimo kernel UIElement state [frontend/src/plugins/core/registerReactComponent.tsx:100-202]().

### Plugin Implementations

UI element plugins implement the React rendering logic, schemas for data attributes validation (using Zod), internal React state mirroring, and synchronization with kernel values.

Example: **SliderPlugin**

- Supports numeric sliders with optional discrete step lists.
- Handles debouncing, orientation (horizontal/vertical).
- Maintains internal React state synchronized with kernel UIElement value.
- Provides converters that keep typed value consistency [frontend/src/plugins/impl/SliderPlugin.tsx:33-162]().

Other plugins include inputs such as number pickers, file browsers, and integration wrappers for external widget frameworks (AnyWidget) as UIElements.

---

## Input Plugins: Number and AnyWidget

### Number Input Plugin

The `number` class is a UIElement specializing as a numeric input over an interval [marimo/_plugins/ui/_impl/input.py:41-143]().

- Accepts optional bounds `start`, `stop`, and an optional `step`.
- Validates that values remain within bounds.
- Defaults initial value to `start` or `stop` if not explicitly provided.
- Supports construction from dataframe series to derive sensible bounds automatically.
- Converts `None` from frontend (empty input) to Python `None`.

### AnyWidget Integration Plugin

The `anywidget` class wraps existing AnyWidget Python instances as UIElements, allowing seamless integration with marimo's UI system [marimo/_plugins/ui/_impl/from_anywidget.py:150-213]().

- Maintains a weak reference cache so each widget wraps to one UIElement.
- Synchronizes widget state using AnyWidget's comm and traitlets system.
- Initial frontend value is merely a `model_id` reference; actual state syncing occurs with message passing.
- Enables accessing widget attributes and updating traits from Python via the UIElement interface.
- Implements proxy setters and getters on the UIElement to underlying AnyWidget traits.

---

## Summary

Marimo's UI element architecture provides a generic, extensible, and reactive framework tying Python UI objects with frontend Web Components. The system relies on:

- A base class `UIElement` capturing typed value state and initialization parameters.
- A `UIElementRegistry` managing identity, reactive updates, and hierarchical lensed children.
- Frontend React components registered as custom elements to bridge UI events back to the kernel.
- Multiple input plugins implementing specialized UI elements (number pickers, sliders, file browsers, and AnyWidgets).
- Support for batching via forms and batch wrapping to improve user interaction experience.

The architecture ensures bidirectional synchronization, consistent identity, and seamless integration into marimo's reactive dataflow model.

---

# Diagrams Connecting Natural Language Concepts to Code Entities

### Diagram: UI Element Core Components and Data Flow

```mermaid
graph TD
  UIElement["UIElement (marimo/_plugins/ui/_core/ui_element.py)"]
  Registry["UIElementRegistry (registry.py)"]
  RuntimeCtx["RuntimeContext (runtime/context.py)"]
  FrontendFE["Frontend React Web Components (registerReactComponent.tsx)"]
  KernelWS["Kernel WebSocket Connection (kernel/runtime.py)"]
  InputPlugins["Input Plugins (input.py, SliderPlugin.tsx)"]
  AnyWidget["AnyWidget Wrapper (from_anywidget.py)"]

  User --> UIElement
  UIElement --> RuntimeCtx
  RuntimeCtx --> Registry
  Registry <--> KernelWS
  KernelWS <--> FrontendFE
  UIElement <--> InputPlugins
  UIElement <--> AnyWidget
```

### Diagram: Lensing and Reactive Update Resolution

```mermaid
sequenceDiagram
  participant FE as Frontend Plugin (Child UIElement)
  participant WS as Kernel WebSocket
  participant Reg as UIElementRegistry
  participant ParentUI as Parent UIElement
  participant RootUI as Root UIElement

  FE->>WS: Send partial value update with lens info
  WS->>Reg: resolve_lens(child_object_id, child_value)
  Reg->>Reg: Recursively resolve lens chain to root object
  Reg->>RootUI: Send full updated root value to RootUI._update()
  RootUI->>RootUI: _convert_value and update .value
  RootUI->>KernelWS: Trigger reactive re-execution of dependent cells
```

---

# Tables of Key Classes and Functions

| Entity                  | Location                                       | Description                                                               |
|-------------------------|------------------------------------------------|---------------------------------------------------------------------------|
| `UIElement`             | `marimo/_plugins/ui/_core/ui_element.py`       | Abstract base class for all UI components, handles value, lensing, events |
| `InitializationArgs`    | `marimo/_plugins/ui/_core/ui_element.py`       | Data class capturing UIElement initialization parameters                   |
| `Lens`                  | `marimo/_plugins/ui/_core/ui_element.py`       | Metadata for child-to-parent relationship in lensed UIElements            |
| `UIElementRegistry`     | `marimo/_plugins/ui/_core/registry.py`         | Registry for tracking active UIElements, resolving lenses and updates     |
| `resolve_lens`          | `marimo/_plugins/ui/_core/registry.py`         | Resolve updates from lensed UIElements to root element state              |
| `registerReactComponent`| `frontend/src/plugins/core/registerReactComponent.tsx` | Factory for React-based Web Component registration & synchronization       |
| `SliderPlugin`          | `frontend/src/plugins/impl/SliderPlugin.tsx`   | Implementation of slider input UI plugin with React                       |
| `number` (UIElement)    | `marimo/_plugins/ui/_impl/input.py`             | Number input element subclass of UIElement                                |
| `anywidget`             | `marimo/_plugins/ui/_impl/from_anywidget.py`   | Wrapper UIElement adapting AnyWidget instances                            |
| `form` method           | `marimo/_plugins/ui/_core/ui_element.py`       | Wraps UIElements in batch-submittable container                           |
| `batch` UIElement       | `marimo/_plugins/ui/_impl/batch.py`             | Aggregates multiple UIElements for atomic state management                |

---

Sources:  
- [marimo/_plugins/ui/_core/ui_element.py:1-205, 314-316, 330-344]()  
- [marimo/_plugins/ui/_core/registry.py:21-62, 129-152]()  
- [marimo/_plugins/ui/_impl/input.py:41-143]()  
- [marimo/_plugins/ui/_impl/array.py:100-122, 178]()  
- [marimo/_plugins/ui/_impl/batch.py:60-96]()  
- [marimo/_plugins/ui/_impl/refresh.py:100-111]()  
- [marimo/_plugins/ui/_impl/from_anywidget.py:150-213]()  
- [frontend/src/plugins/core/registerReactComponent.tsx:100-202]()  
- [frontend/src/plugins/impl/SliderPlugin.tsx:33-162]()

---

# Page: Table and DataFrame System

# Table and DataFrame System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/sql/histograms.py](examples/sql/histograms.py)
- [examples/ui/table.py](examples/ui/table.py)
- [frontend/src/components/data-table/TableBottomBar.tsx](frontend/src/components/data-table/TableBottomBar.tsx)
- [frontend/src/components/data-table/__tests__/TableBottomBar.test.tsx](frontend/src/components/data-table/__tests__/TableBottomBar.test.tsx)
- [frontend/src/components/data-table/__tests__/__snapshots__/chart-spec-model.test.ts.snap](frontend/src/components/data-table/__tests__/__snapshots__/chart-spec-model.test.ts.snap)
- [frontend/src/components/data-table/__tests__/chart-spec-model.test.ts](frontend/src/components/data-table/__tests__/chart-spec-model.test.ts)
- [frontend/src/components/data-table/__tests__/column-explorer.test.tsx](frontend/src/components/data-table/__tests__/column-explorer.test.tsx)
- [frontend/src/components/data-table/__tests__/column-header.test.tsx](frontend/src/components/data-table/__tests__/column-header.test.tsx)
- [frontend/src/components/data-table/__tests__/column-visibility-dropdown.test.tsx](frontend/src/components/data-table/__tests__/column-visibility-dropdown.test.tsx)
- [frontend/src/components/data-table/__tests__/columns.test.tsx](frontend/src/components/data-table/__tests__/columns.test.tsx)
- [frontend/src/components/data-table/__tests__/data-table.test.tsx](frontend/src/components/data-table/__tests__/data-table.test.tsx)
- [frontend/src/components/data-table/__tests__/filter-by-values-picker.test.tsx](frontend/src/components/data-table/__tests__/filter-by-values-picker.test.tsx)
- [frontend/src/components/data-table/__tests__/filter-pill-editor.test.tsx](frontend/src/components/data-table/__tests__/filter-pill-editor.test.tsx)
- [frontend/src/components/data-table/__tests__/header-items.test.tsx](frontend/src/components/data-table/__tests__/header-items.test.tsx)
- [frontend/src/components/data-table/__tests__/sentinel-cell.test.tsx](frontend/src/components/data-table/__tests__/sentinel-cell.test.tsx)
- [frontend/src/components/data-table/__tests__/useColumnVisibility.test.ts](frontend/src/components/data-table/__tests__/useColumnVisibility.test.ts)
- [frontend/src/components/data-table/__tests__/utils.test.ts](frontend/src/components/data-table/__tests__/utils.test.ts)
- [frontend/src/components/data-table/cell-hover-template/feature.ts](frontend/src/components/data-table/cell-hover-template/feature.ts)
- [frontend/src/components/data-table/cell-hover-template/types.ts](frontend/src/components/data-table/cell-hover-template/types.ts)
- [frontend/src/components/data-table/column-explorer-panel/column-explorer.tsx](frontend/src/components/data-table/column-explorer-panel/column-explorer.tsx)
- [frontend/src/components/data-table/column-header.tsx](frontend/src/components/data-table/column-header.tsx)
- [frontend/src/components/data-table/column-summary/chart-spec-model.tsx](frontend/src/components/data-table/column-summary/chart-spec-model.tsx)
- [frontend/src/components/data-table/column-summary/column-summary.tsx](frontend/src/components/data-table/column-summary/column-summary.tsx)
- [frontend/src/components/data-table/column-summary/legacy-chart-spec.ts](frontend/src/components/data-table/column-summary/legacy-chart-spec.ts)
- [frontend/src/components/data-table/column-summary/utils.ts](frontend/src/components/data-table/column-summary/utils.ts)
- [frontend/src/components/data-table/column-visibility-dropdown.tsx](frontend/src/components/data-table/column-visibility-dropdown.tsx)
- [frontend/src/components/data-table/columns.tsx](frontend/src/components/data-table/columns.tsx)
- [frontend/src/components/data-table/data-table.tsx](frontend/src/components/data-table/data-table.tsx)
- [frontend/src/components/data-table/date-filter-inputs.tsx](frontend/src/components/data-table/date-filter-inputs.tsx)
- [frontend/src/components/data-table/filter-by-values-picker.tsx](frontend/src/components/data-table/filter-by-values-picker.tsx)
- [frontend/src/components/data-table/filter-pill-editor.tsx](frontend/src/components/data-table/filter-pill-editor.tsx)
- [frontend/src/components/data-table/filter-pills.tsx](frontend/src/components/data-table/filter-pills.tsx)
- [frontend/src/components/data-table/filters/types.ts](frontend/src/components/data-table/filters/types.ts)
- [frontend/src/components/data-table/header-items.tsx](frontend/src/components/data-table/header-items.tsx)
- [frontend/src/components/data-table/hooks/use-column-visibility.ts](frontend/src/components/data-table/hooks/use-column-visibility.ts)
- [frontend/src/components/data-table/mime-cell.tsx](frontend/src/components/data-table/mime-cell.tsx)
- [frontend/src/components/data-table/pagination.tsx](frontend/src/components/data-table/pagination.tsx)
- [frontend/src/components/data-table/range-focus/__tests__/cell-selection-stats.test.tsx](frontend/src/components/data-table/range-focus/__tests__/cell-selection-stats.test.tsx)
- [frontend/src/components/data-table/range-focus/cell-selection-stats.tsx](frontend/src/components/data-table/range-focus/cell-selection-stats.tsx)
- [frontend/src/components/data-table/renderers.tsx](frontend/src/components/data-table/renderers.tsx)
- [frontend/src/components/data-table/row-viewer-panel/__tests__/row-viewer.test.tsx](frontend/src/components/data-table/row-viewer-panel/__tests__/row-viewer.test.tsx)
- [frontend/src/components/data-table/row-viewer-panel/row-viewer.tsx](frontend/src/components/data-table/row-viewer-panel/row-viewer.tsx)
- [frontend/src/components/data-table/sentinel-cell.tsx](frontend/src/components/data-table/sentinel-cell.tsx)
- [frontend/src/components/data-table/show-only-column-button.tsx](frontend/src/components/data-table/show-only-column-button.tsx)
- [frontend/src/components/data-table/types.ts](frontend/src/components/data-table/types.ts)
- [frontend/src/components/data-table/utils.ts](frontend/src/components/data-table/utils.ts)
- [frontend/src/components/editor/chrome/panels/context-aware-panel/context-aware-panel.tsx](frontend/src/components/editor/chrome/panels/context-aware-panel/context-aware-panel.tsx)
- [frontend/src/components/editor/file-tree/renderers.tsx](frontend/src/components/editor/file-tree/renderers.tsx)
- [frontend/src/plugins/impl/DataEditorPlugin.tsx](frontend/src/plugins/impl/DataEditorPlugin.tsx)
- [frontend/src/plugins/impl/DataTablePlugin.tsx](frontend/src/plugins/impl/DataTablePlugin.tsx)
- [frontend/src/plugins/impl/__tests__/DataEditorPlugin.test.ts](frontend/src/plugins/impl/__tests__/DataEditorPlugin.test.ts)
- [frontend/src/plugins/impl/__tests__/DataTablePlugin.test.tsx](frontend/src/plugins/impl/__tests__/DataTablePlugin.test.tsx)
- [frontend/src/plugins/impl/data-editor/__tests__/data-utils.test.ts](frontend/src/plugins/impl/data-editor/__tests__/data-utils.test.ts)
- [frontend/src/plugins/impl/data-editor/__tests__/editor-state.test.ts](frontend/src/plugins/impl/data-editor/__tests__/editor-state.test.ts)
- [frontend/src/plugins/impl/data-editor/__tests__/glide-utils.test.ts](frontend/src/plugins/impl/data-editor/__tests__/glide-utils.test.ts)
- [frontend/src/plugins/impl/data-editor/data-utils.ts](frontend/src/plugins/impl/data-editor/data-utils.ts)
- [frontend/src/plugins/impl/data-editor/editor-state.ts](frontend/src/plugins/impl/data-editor/editor-state.ts)
- [frontend/src/plugins/impl/data-editor/glide-data-editor.tsx](frontend/src/plugins/impl/data-editor/glide-data-editor.tsx)
- [frontend/src/plugins/impl/data-editor/glide-utils.ts](frontend/src/plugins/impl/data-editor/glide-utils.ts)
- [frontend/src/plugins/impl/data-editor/types.ts](frontend/src/plugins/impl/data-editor/types.ts)
- [frontend/src/plugins/impl/data-frames/DataFramePlugin.tsx](frontend/src/plugins/impl/data-frames/DataFramePlugin.tsx)
- [frontend/src/plugins/impl/data-frames/panel.tsx](frontend/src/plugins/impl/data-frames/panel.tsx)
- [frontend/src/plugins/impl/data-frames/schema.ts](frontend/src/plugins/impl/data-frames/schema.ts)
- [frontend/src/stories/dataframe.stories.tsx](frontend/src/stories/dataframe.stories.tsx)
- [marimo/_ast/scanner.py](marimo/_ast/scanner.py)
- [marimo/_messaging/msgspec_encoder.py](marimo/_messaging/msgspec_encoder.py)
- [marimo/_plugins/ui/_impl/data_editor.py](marimo/_plugins/ui/_impl/data_editor.py)
- [marimo/_plugins/ui/_impl/dataframes/dataframe.py](marimo/_plugins/ui/_impl/dataframes/dataframe.py)
- [marimo/_plugins/ui/_impl/dataframes/transforms/apply.py](marimo/_plugins/ui/_impl/dataframes/transforms/apply.py)
- [marimo/_plugins/ui/_impl/dataframes/transforms/handlers.py](marimo/_plugins/ui/_impl/dataframes/transforms/handlers.py)
- [marimo/_plugins/ui/_impl/dataframes/transforms/print_code.py](marimo/_plugins/ui/_impl/dataframes/transforms/print_code.py)
- [marimo/_plugins/ui/_impl/dataframes/transforms/types.py](marimo/_plugins/ui/_impl/dataframes/transforms/types.py)
- [marimo/_plugins/ui/_impl/table.py](marimo/_plugins/ui/_impl/table.py)
- [marimo/_plugins/ui/_impl/tables/default_table.py](marimo/_plugins/ui/_impl/tables/default_table.py)
- [marimo/_plugins/ui/_impl/tables/ibis_table.py](marimo/_plugins/ui/_impl/tables/ibis_table.py)
- [marimo/_plugins/ui/_impl/tables/narwhals_table.py](marimo/_plugins/ui/_impl/tables/narwhals_table.py)
- [marimo/_plugins/ui/_impl/tables/pandas_table.py](marimo/_plugins/ui/_impl/tables/pandas_table.py)
- [marimo/_plugins/ui/_impl/tables/polars_table.py](marimo/_plugins/ui/_impl/tables/polars_table.py)
- [marimo/_plugins/ui/_impl/tables/table_manager.py](marimo/_plugins/ui/_impl/tables/table_manager.py)
- [marimo/_plugins/ui/_impl/utils/dataframe.py](marimo/_plugins/ui/_impl/utils/dataframe.py)
- [marimo/_smoke_tests/dataframes/dicts_vs_dfs.py](marimo/_smoke_tests/dataframes/dicts_vs_dfs.py)
- [marimo/_smoke_tests/pandas_smoke_tests/pandas_nan.py](marimo/_smoke_tests/pandas_smoke_tests/pandas_nan.py)
- [marimo/_smoke_tests/primitives/_decimal.py](marimo/_smoke_tests/primitives/_decimal.py)
- [marimo/_smoke_tests/tables/big_ints.py](marimo/_smoke_tests/tables/big_ints.py)
- [marimo/_smoke_tests/tables/column-header-chart.py](marimo/_smoke_tests/tables/column-header-chart.py)
- [marimo/_smoke_tests/tables/complex_types.py](marimo/_smoke_tests/tables/complex_types.py)
- [marimo/_smoke_tests/tables/images.py](marimo/_smoke_tests/tables/images.py)
- [marimo/_smoke_tests/tables/milliseconds.py](marimo/_smoke_tests/tables/milliseconds.py)
- [marimo/_smoke_tests/tables/nans.py](marimo/_smoke_tests/tables/nans.py)
- [marimo/_smoke_tests/tables/rich_elements.py](marimo/_smoke_tests/tables/rich_elements.py)
- [marimo/_smoke_tests/tables/whitespace_sentinel_rendering.py](marimo/_smoke_tests/tables/whitespace_sentinel_rendering.py)
- [tests/_messaging/test_enc_hook.py](tests/_messaging/test_enc_hook.py)
- [tests/_plugins/core/test_json_encoder.py](tests/_plugins/core/test_json_encoder.py)
- [tests/_plugins/stateless/test_icon.py](tests/_plugins/stateless/test_icon.py)
- [tests/_plugins/ui/_impl/dataframes/test_dataframe.py](tests/_plugins/ui/_impl/dataframes/test_dataframe.py)
- [tests/_plugins/ui/_impl/dataframes/test_handlers.py](tests/_plugins/ui/_impl/dataframes/test_handlers.py)
- [tests/_plugins/ui/_impl/dataframes/test_print_code.py](tests/_plugins/ui/_impl/dataframes/test_print_code.py)
- [tests/_plugins/ui/_impl/tables/snapshots/narwhals.json](tests/_plugins/ui/_impl/tables/snapshots/narwhals.json)
- [tests/_plugins/ui/_impl/tables/snapshots/pandas.csv](tests/_plugins/ui/_impl/tables/snapshots/pandas.csv)
- [tests/_plugins/ui/_impl/tables/snapshots/pandas.field_types.json](tests/_plugins/ui/_impl/tables/snapshots/pandas.field_types.json)
- [tests/_plugins/ui/_impl/tables/snapshots/pandas.json](tests/_plugins/ui/_impl/tables/snapshots/pandas.json)
- [tests/_plugins/ui/_impl/tables/snapshots/polars.csv](tests/_plugins/ui/_impl/tables/snapshots/polars.csv)
- [tests/_plugins/ui/_impl/tables/snapshots/polars.field_types.json](tests/_plugins/ui/_impl/tables/snapshots/polars.field_types.json)
- [tests/_plugins/ui/_impl/tables/snapshots/polars.json](tests/_plugins/ui/_impl/tables/snapshots/polars.json)
- [tests/_plugins/ui/_impl/tables/test_default_table.py](tests/_plugins/ui/_impl/tables/test_default_table.py)
- [tests/_plugins/ui/_impl/tables/test_ibis_table.py](tests/_plugins/ui/_impl/tables/test_ibis_table.py)
- [tests/_plugins/ui/_impl/tables/test_narwhals.py](tests/_plugins/ui/_impl/tables/test_narwhals.py)
- [tests/_plugins/ui/_impl/tables/test_pandas_table.py](tests/_plugins/ui/_impl/tables/test_pandas_table.py)
- [tests/_plugins/ui/_impl/tables/test_polars_table.py](tests/_plugins/ui/_impl/tables/test_polars_table.py)
- [tests/_plugins/ui/_impl/test_data_editor.py](tests/_plugins/ui/_impl/test_data_editor.py)
- [tests/_plugins/ui/_impl/test_table.py](tests/_plugins/ui/_impl/test_table.py)
- [tests/_plugins/ui/_impl/utils/test_dataframe_utils.py](tests/_plugins/ui/_impl/utils/test_dataframe_utils.py)

</details>



## Purpose and Scope

The Table and DataFrame System forms marimo’s core interface for interactive visualization and manipulation of tabular data. It provides two main user-facing APIs:

- `mo.ui.table()`: A flexible UIElement for rendering tables from general tabular data (e.g., lists, dicts).
- `mo.ui.dataframe()`: Focused on dataframes, providing transformation pipelines and lazy execution with backend support.

The system supports multiple dataframe libraries (Pandas, Polars, PyArrow, Ibis, Narwhals) via a unified abstraction — the `TableManager`. Key features include sorting, filtering, searching, pagination, selection modes (row/cell, single/multi), column summaries and statistics, as well as robust frontend React components built on TanStack Table.

This document provides an in-depth technical exploration of core classes, data flow, extensibility, and frontend-backend integration for table and dataframe features in marimo.

---

## System Architecture Overview

### High-Level Component Interaction

```mermaid
graph TB
    subgraph "Python Backend"
        TableUI["table class<br/>marimo/_plugins/ui/_impl/table.py"]
        TMFactory["TableManagerFactory"]
        TM["TableManager&lt;T&gt;<br/>Abstract base class"]
        
        PandasTM["PandasTableManager"]
        PolarsTM["PolarsTableManager"]
        NarwhalsTM["NarwhalsTableManager"]
        IbisTM["IbisTableManager"]
        DefaultTM["DefaultTableManager"]
        
        TableUI --> TMFactory
        TMFactory --> TM
        TM --> PandasTM
        TM --> PolarsTM
        TM --> NarwhalsTM
        TM --> IbisTM
        TM --> DefaultTM
        
        NarwhalsTM -.base for.-> PolarsTM
        NarwhalsTM -.base for.-> IbisTM
    end
    
    subgraph "Frontend React"
        Plugin["DataTablePlugin"]
        LoadingTable["LoadingTable"]
        DataTable["DataTable component"]
        Columns["generateColumns()"]
        
        Plugin --> LoadingTable
        LoadingTable --> DataTable
        DataTable --> Columns
    end
    
    subgraph "Communication"
        RPC["RPC Functions"]
        Search["search()"]
        Download["download_as()"]
        Summaries["get_column_summaries()"]
        
        RPC --> Search
        RPC --> Download
        RPC --> Summaries
    end
    
    TableUI --> RPC
    Plugin --> RPC
    
    DataTable -.renders.-> User["User Browser"]
```

**Sources:**  
- [marimo/_plugins/ui/_impl/table.py:329-432]()  
- [marimo/_plugins/ui/_impl/tables/table_manager.py:53-180]()  
- [frontend/src/plugins/impl/DataTablePlugin.tsx:83-129]()  
- [frontend/src/plugins/impl/DataTablePlugin.tsx:207-224]()

---

## TableManager Abstraction Layer

### TableManager Class Hierarchy

Marimo implements a generalized `TableManager<T>` abstraction that provides a consistent API for interacting with tabular data, regardless of the underlying library or format. The hierarchy includes:

```mermaid
graph TB
    TM["TableManager&lt;T&gt;<br/>Abstract Base Class"]
    
    TM --> PandasTM["PandasTableManager<br/>pandas.DataFrame"]
    TM --> NarwhalsTM["NarwhalsTableManager&lt;IntoDataFrameT&gt;<br/>Narwhals wrapper"]
    TM --> DefaultTM["DefaultTableManager<br/>dict/list data"]
    
    NarwhalsTM --> PolarsTM["PolarsTableManager<br/>polars.DataFrame/LazyFrame"]
    NarwhalsTM --> IbisTM["IbisTableManager<br/>ibis.Table"]
```

- `DefaultTableManager` handles basic Python dict/list data, ideal for simple use cases.
- `NarwhalsTableManager` encapsulates Narwhals API, serving as the foundation for Polars and Ibis managers.
- `PandasTableManager` adapts pandas.DataFrame specifically.

This design allows seamless support for multiple dataframe backends with minimal changes in upper layers.

**Sources:**  
- [marimo/_plugins/ui/_impl/tables/table_manager.py:53-180]()  
- [marimo/_plugins/ui/_impl/tables/narwhals_table.py:63-130]()  
- [marimo/_plugins/ui/_impl/tables/pandas_table.py:196-210]()  
- [marimo/_plugins/ui/_impl/tables/polars_table.py:33-45]()

### Core TableManager Interface

The `TableManager` base class defines the interface for all concrete implementations. These key methods include:

| Method                | Purpose                                             | Return Type          |
|-----------------------|-----------------------------------------------------|----------------------|
| `sort_values(by)`     | Sort data by specified columns                       | `TableManager[Any]`  |
| `select_rows(indices)`| Select rows by stable IDs or positions               | `TableManager[Any]`  |
| `select_columns(cols)`| Select subset of columns                             | `TableManager[Any]`  |
| `select_cells(cells)` | Select individual cells by coordinate                | `list[TableCell]`    |
| `search(query)`       | Full-text search combined with filters               | `TableManager[Any]`  |
| `take(count, offset)` | Pagination slice                                     | `TableManager[Any]`  |
| `get_stats(column)`   | Compute statistics like min, max, mean, median       | `ColumnStats`        |
| `get_value_counts(col)`| Get frequency counts for column                      | `list[ValueCount]`   |
| `get_bins(col, bins)` | Compute histogram bin values                          | `list[BinValue]`     |
| `to_csv_str()`        | Export data to CSV string                             | `str`                |
| `to_json_str()`       | Export data to JSON string                            | `str`                |
| `to_parquet()`        | Export data as Parquet bytes                          | `bytes`              |

**Sources:**  
- [marimo/_plugins/ui/_impl/tables/table_manager.py:82-165]()

### Factory Pattern for Manager Creation

The utility function `get_table_manager(data)` chooses the best `TableManager` implementation depending on the input data type:

```mermaid
graph LR
    Data["Input Data"] --> Check{Type Check}
    
    Check -->|"isinstance(pd.DataFrame)"| Pandas["PandasTableManagerFactory"]
    Check -->|"isinstance(pl.DataFrame)"| Polars["PolarsTableManagerFactory"]
    Check -->|"can_narwhalify()"| Narwhals["NarwhalsTableManager"]
    Check -->|"dict or list"| Default["DefaultTableManager"]
    
    Pandas --> PM["PandasTableManager"]
    Polars --> PLM["PolarsTableManager"]
    Narwhals --> NM["NarwhalsTableManager"]
    Default --> DM["DefaultTableManager"]
```

This automatic routing ensures optimal backend compatibility with minimal user intervention.

**Sources:**  
- [marimo/_plugins/ui/_impl/tables/utils.py:10-51]()  
- [marimo/_plugins/ui/_impl/tables/pandas_table.py:88-92]()  
- [marimo/_plugins/ui/_impl/tables/polars_table.py:20-22]()

---

## Backend Table Implementation

### `table` UIElement Class

The primary UIElement for table rendering is the class `table` defined in `marimo/_plugins/ui/_impl/table.py`. It is responsible for:

- Storing the original input data.
- Holding a cached `TableManager` instance to interact with data.
- Managing search/filter, sorting, paging, and selection states.
- Coordinating formatting callbacks and styles.
- Exposing RPC functions used by the frontend: `search()`, `download_as()`, `get_column_summaries()`, `get_row_ids()`, `preview_column()`.

```mermaid
graph TB
    subgraph "table UIElement"
        Init["__init__()<br/>Sets config options"]
        Data["_data<br/>Original tabular input"]
        Manager["_manager<br/>Cached TableManager"]
        SearchedManager["_searched_manager<br/>Filtered and searched data"]
        SelectedManager["_selected_manager<br/>After row/cell selection"]
        
        Init --> Data
        Init --> Manager
        Manager --> SearchedManager
        SearchedManager --> SelectedManager
    end
    
    subgraph "RPC Endpoints"
        Search["_search()<br/>handles search/filter/sort"]
        Download["_download_as()<br/>exports data"]
        Summaries["_get_column_summaries()<br/>computes column stats"]
        GetRowIds["_get_row_ids()"]
        PreviewColumn["_preview_column()"]
    end
    
    SearchedManager --> Search
    SelectedManager --> Download
    Manager --> Summaries
    
    Init --> RPCRegistry["RPC function registry"]
    RPCRegistry --> Search
    RPCRegistry --> Download
    RPCRegistry --> Summaries
    RPCRegistry --> GetRowIds
    RPCRegistry --> PreviewColumn
```

The class constructor accepts configuration arguments such as pagination enablement, page size, selection mode (`single`, `multi`, `single-cell`, `multi-cell`), display options for column summaries, column formatting mappings, hover templates, and maximum columns to render.

**Sources:**  
- [marimo/_plugins/ui/_impl/table.py:329-432]()  
- [marimo/_plugins/ui/_impl/table.py:733-769]()

### Key Configuration Options

| Parameter               | Type                                      | Description                                  |
|------------------------|-------------------------------------------|----------------------------------------------|
| `pagination`            | `bool`                                   | Enable or disable pagination                  |
| `selection`             | `"single"` / `"multi"` / `"single-cell"` / `"multi-cell"` | Selection mode for rows or cells |
| `page_size`             | `int`                                    | Number of rows per page                        |
| `show_column_summaries` | `bool` or `"stats"` or `"chart"`          | Show column summary stats and/or charts       |
| `format_mapping`        | `dict[str, Callable]`                      | Per-column formatting functions               |
| `style_cell`            | `Callable`                                | Callback for cell style                        |
| `hover_template`        | `str` or `Callable`                       | Hover text template for cells                  |
| `max_columns`           | `int` or `None`                          | Limit on max columns to render                  |

**Sources:**  
- [marimo/_plugins/ui/_impl/table.py:329-375]()

### Search and Filter Pipeline

When the frontend sends search/filter requests, the backend method `_search()` processes the inputs:

```mermaid
graph TB
    Request["SearchTableArgs<br/>page_size, page_number, query, sort, filters"]
    
    Request --> ApplyFilters["Apply Filters<br/>FilterRowsTransform"]
    ApplyFilters --> ApplySearch["Apply Search<br/>TableManager.search()"]
    ApplySearch --> ApplySort["Apply Sorting<br/>TableManager.sort_values()"]
    ApplySort --> Paginate["Pagination<br/>TableManager.take()"]
    
    Paginate --> Format["Apply Formatting<br/>format_mapping"]
    Format --> StyleCells["Apply Style Callback<br/>style_cell()"]
    StyleCells --> HoverText["Generate Hover Text<br/>hover_template"]
    
    HoverText --> Response["SearchTableResponse<br/>data, total_rows, styles, hovers"]
```

- Filters are applied first using `FilterRowsTransform`.
- Free-text search (if any) applies next via `TableManager.search()`.
- Then sorting is applied.
- Pagination slices data based on requested page.
- Finally, optional formatting and styling callbacks are applied.
- Hover texts for cells are generated using the `hover_template` callback if provided.

Errors during search are caught and raised as `TableSearchError` providing user feedback.

**Sources:**  
- [marimo/_plugins/ui/_impl/table.py:1085-1239]()  
- [marimo/_plugins/ui/_impl/dataframes/transforms/apply.py:33-35]()

---

## Selection System

### Selection Column Strategy

To maintain stable row selections across sorts and filters, the system adds a hidden index column `_marimo_row_id` (symbol `INDEX_COLUMN_NAME`) if not already present:

```mermaid
graph TB
    InputData["Input Data"]
    Check["Has stable row IDs?"]
    AddColumn["add_selection_column()"]
    UseExisting["Use existing index column"]
    IndexCol["_marimo_row_id column (0,1,2,...)"]
    UserOps["User sorting, filtering"]
    Selection["User row selection (indices)"]
    SelectRows["select_rows(indices)"]
    DropSelCol["drop_selection_column()"]
    ReturnData["Return filtered selection"]
    
    InputData --> Check
    Check -->|No| AddColumn
    Check -->|Yes| UseExisting
    
    AddColumn --> IndexCol
    UseExisting --> IndexCol
    
    IndexCol --> UserOps --> Selection
    Selection --> SelectRows --> DropSelCol --> ReturnData
```

- This index column is used internally to identify rows uniquely through transformations.
- The system then filters/selects data based on stable IDs ensuring consistent selection behavior.

**Sources:**  
- [marimo/_plugins/ui/_impl/tables/selection.py:40]()  
- [marimo/_plugins/ui/_impl/table.py:502-505]()  
- [marimo/_plugins/ui/_impl/table.py:814-823]()

### Selection Modes

The table supports four selection modes, affecting user interaction and data passed back and forth:

| Mode           | Description                    | Value Type                          |
|----------------|-------------------------------|-----------------------------------|
| `"single"`     | Single row selection           | `list[int]` (row indices)          |
| `"multi"`      | Multiple row selection         | `list[int]` (row indices)          |
| `"single-cell"`| Single cell selection          | `list[TableCell]` (row, column, value)  |
| `"multi-cell"` | Multiple cell selection        | `list[TableCell]`                  |

The backend state holds the selected rows or cells reflecting the current interactive mode.

**Sources:**  
- [marimo/_plugins/ui/_impl/table.py:339-341]()  
- [frontend/src/plugins/impl/DataTablePlugin.tsx:25-33]()

---

## Column Summaries and Statistics

### Column Summary Generation

The backend method `_get_column_summaries()` calculates summary statistics and histogram data for each column to support frontend display and charting:

```mermaid
graph TB
    Request["ColumnSummariesArgs"]
    CheckEnabled["show_column_summaries enabled?"]
    DisabledResponse["Return is_disabled=True (show banner)"]
    ComputeStats["Compute stats using TableManager.get_stats()"]
    Stats["ColumnStats (min, max, nulls, mean, median, std)"]
    CheckCharts["Rows < Chart Max Rows?"]
    ComputeBins["Compute histogram bins & value counts"]
    Response["Return ColumnSummaries"]
    
    Request --> CheckEnabled
    CheckEnabled -->|No| DisabledResponse
    CheckEnabled -->|Yes| ComputeStats
    ComputeStats --> Stats --> CheckCharts
    CheckCharts -->|Yes| ComputeBins --> Response
    CheckCharts -->|No| Response
```

- If the total row count exceeds a configured limit (e.g., 20,000), chart data is disabled to preserve performance.
- Statistics include counts of nulls, unique values, min/max, mean, median, std deviation.
- Histogram bin and value count data may be returned if row count is manageable.
- The response feeds the frontend for visualization in column summary panels.

**Sources:**  
- [marimo/_plugins/ui/_impl/table.py:870-1034]()  
- [marimo/_plugins/ui/_impl/table.py:127]()  
- [marimo/_plugins/ui/_impl/tables/table_manager.py:119-156]()

---

## Frontend Table Component

### DataTablePlugin Architecture

The main frontend plugin is `DataTablePlugin.tsx`, which:

- Defines backend RPC functions for `search`, `download_as`, and `get_column_summaries`.
- Uses the `LoadingTable` component for asynchronous data fetching and loading states.
- Renders the main `DataTable` React component using TanStack Table for tabular UI and interactions.
- Manages states such as sorting, pagination, filtering, and row/cell selection via React hooks.
- Supports advanced features such as column pinning, hiding, wrapping, and custom cell rendering.

```mermaid
graph TB
    Plugin["DataTablePlugin"]
    Plugin --> RPCFuncs["Defines RPC functions"]
    Plugin --> Renderer["Renderer component"]
    
    Renderer --> Loading["LoadingTable component"]
    Loading --> StateHooks["React state: sorting, pagination, filters, selection"]
    StateHooks --> DataTableComp["DataTable component"]
    DataTableComp --> TanStackTable["@tanstack/react-table"]
```

**Sources:**  
- [frontend/src/plugins/impl/DataTablePlugin.tsx:232-376]()  
- [frontend/src/components/data-table/data-table.tsx:184-212]()

### Column Generation and Type Inference

Columns used by the frontend table are generated dynamically using `generateColumns()` which leverages `inferFieldTypes()`:

- The system samples data rows (with uniform sampling) to infer data types: string, number, datetime, boolean, unknown.
- Column metadata carries information such as data type, associated filter type, format functions, and UI options.
- Specialized cell renderers exist for types like dates (with popovers), URLs (hyperlinks), and rich media (MIME types).

| Data Type | Rendering Strategy                     | Components Used              |
|-----------|-------------------------------------|-----------------------------|
| `datetime`| Formatted date with popover          | `DatePopover`                |
| `number`  | Locale-aware numeric formatting      | `useNumberFormatter`         |
| `string`  | URL detection and hyperlink rendering| `UrlDetector`, `MarkdownUrlDetector` |
| `mimetype`| Rich media rendering                  | `MimeCell`                   |

**Sources:**  
- [frontend/src/components/data-table/columns.tsx:71-108]()  
- [frontend/src/components/data-table/columns.tsx:110-315]()  
- [frontend/src/components/data-table/columns.tsx:471-621]()

---

## DataFrames Plugin

The `mo.ui.dataframe` UIElement and plugin provide a reactive interface focused on dataframe transformations:

```mermaid
graph LR
    DF["Original DataFrame"] --> UI["DataFrame UI Panel"]
    UI --> TransformDef["Transformations: filter, groupby, sort"]
    TransformDef --> Backend["apply_transforms_to_df()"]
    Backend --> NewDF["Transformed DataFrame"]
    NewDF --> UI
```

- Users define sequences of transformations via a panel.
- Backend applies transformations through handlers registered for various dataframe types.
- Supports lazy evaluation to optimize performance with large or remote datasets.
- Includes code printing of applied transforms, enhancing transparency and reproducibility.

**Sources:**  
- [marimo/_plugins/ui/_impl/dataframes/dataframe.py:107-193]()  
- [marimo/_plugins/ui/_impl/dataframes/transforms/apply.py:33-40]()  
- [frontend/src/plugins/impl/data-frames/DataFramePlugin.tsx:94-170]()

---

## Table and DataFrame Entity Mapping

This diagram bridges natural language concepts to concrete code implementations across the backend and frontend:

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        Visualization["Table Visualization"]
        DataManagement["Data Abstraction and Access"]
        Interaction["Grid Interaction and Selection"]
        Transformation["Data Transformation and Filtering"]
    end

    subgraph "Code Entity Space"
        Visualization --> TableUI["table class<br/>marimo/_plugins/ui/_impl/table.py"]
        DataManagement --> TMBase["TableManager base class<br/>marimo/_plugins/ui/_impl/tables/table_manager.py"]
        DataManagement --> NarwhalsTM["NarwhalsTableManager<br/>marimo/_plugins/ui/_impl/tables/narwhals_table.py"]
        Interaction --> FEPlugin["DataTablePlugin<br/>frontend/src/plugins/impl/DataTablePlugin.tsx"]
        Interaction --> TanStackTable["DataTable component<br/>frontend/src/components/data-table/data-table.tsx"]
        Transformation --> DFUI["dataframe UIElement<br/>marimo/_plugins/ui/_impl/dataframes/dataframe.py"]
        Transformation --> ApplyTrans["apply_transforms_to_df() handlers<br/>marimo/_plugins/ui/_impl/dataframes/transforms/apply.py"]
    end
```

This conceptual map assists developers in locating and understanding relevant parts of the system.

**Sources:**  
- [marimo/_plugins/ui/_impl/table.py:329]()  
- [marimo/_plugins/ui/_impl/tables/table_manager.py:58]()  
- [frontend/src/plugins/impl/DataTablePlugin.tsx:83]()  
- [marimo/_plugins/ui/_impl/dataframes/dataframe.py:107]()

---

# Summary

Marimo's Table and DataFrame system is a modular, extensible feature set combining backend data abstraction, reactive transformations, and sophisticated frontend rendering. The central `TableManager` abstraction supports multiple dataframe backends with a unified interface, while the `table` UIElement integrates data operations with user interaction state. The frontend React plugin leverages TanStack Table to deliver a rich, performant user experience with sorting, filtering, searching, paging, and selection.

The `dataframe` UIElement extends this foundation by providing a dedicated reactive transformation pipeline for dataframes, allowing complex data manipulation with lazy evaluation and code generation in a seamless user interface. This architecture enables Marimo to support a variety of tabular data sources with interactive, scalable, and transparent data exploration features.

# End of Section 4.2

---

**Note:** This documentation focuses on describing these features as implemented in the provided source files. The reader is encouraged to refer to the cited source code locations for detailed implementation specifics.

---

# Page: Output System

# Output System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/layouts/justify.md](docs/api/layouts/justify.md)
- [docs/api/markdown.md](docs/api/markdown.md)
- [docs/api/media/download.md](docs/api/media/download.md)
- [docs/api/media/video.md](docs/api/media/video.md)
- [docs/guides/integrating_with_marimo/displaying_objects.md](docs/guides/integrating_with_marimo/displaying_objects.md)
- [examples/ui/download.py](examples/ui/download.py)
- [examples/ui/layout.py](examples/ui/layout.py)
- [frontend/e2e-tests/py/kitchen_sink.py](frontend/e2e-tests/py/kitchen_sink.py)
- [frontend/postcss.config.cjs](frontend/postcss.config.cjs)
- [frontend/src/components/data-table/__tests__/filters.test.ts](frontend/src/components/data-table/__tests__/filters.test.ts)
- [frontend/src/components/data-table/charts/lazy-chart.tsx](frontend/src/components/data-table/charts/lazy-chart.tsx)
- [frontend/src/components/datasources/__tests__/column-preview.test.tsx](frontend/src/components/datasources/__tests__/column-preview.test.tsx)
- [frontend/src/components/datasources/__tests__/install-package-button.test.tsx](frontend/src/components/datasources/__tests__/install-package-button.test.tsx)
- [frontend/src/components/datasources/column-preview.tsx](frontend/src/components/datasources/column-preview.tsx)
- [frontend/src/components/datasources/install-package-button.tsx](frontend/src/components/datasources/install-package-button.tsx)
- [frontend/src/components/editor/Output.tsx](frontend/src/components/editor/Output.tsx)
- [frontend/src/components/editor/__tests__/Output.test.tsx](frontend/src/components/editor/__tests__/Output.test.tsx)
- [frontend/src/components/editor/actions/__tests__/pdf-export.test.ts](frontend/src/components/editor/actions/__tests__/pdf-export.test.ts)
- [frontend/src/components/editor/actions/pdf-export.ts](frontend/src/components/editor/actions/pdf-export.ts)
- [frontend/src/components/editor/file-tree/__tests__/file-explorer-navigation.test.tsx](frontend/src/components/editor/file-tree/__tests__/file-explorer-navigation.test.tsx)
- [frontend/src/components/ui/__tests__/badge.test.ts](frontend/src/components/ui/__tests__/badge.test.ts)
- [frontend/src/components/ui/__tests__/fullscreen.test.tsx](frontend/src/components/ui/__tests__/fullscreen.test.tsx)
- [frontend/src/components/ui/fullscreen.tsx](frontend/src/components/ui/fullscreen.tsx)
- [frontend/src/core/MarimoApp.tsx](frontend/src/core/MarimoApp.tsx)
- [frontend/src/core/ai/context/providers/__tests__/error.test.ts](frontend/src/core/ai/context/providers/__tests__/error.test.ts)
- [frontend/src/core/cells/__tests__/pending-delete-service.test.tsx](frontend/src/core/cells/__tests__/pending-delete-service.test.tsx)
- [frontend/src/core/codemirror/find-replace/__tests__/navigate.test.ts](frontend/src/core/codemirror/find-replace/__tests__/navigate.test.ts)
- [frontend/src/core/codemirror/language/embedded/__tests__/embedded-python.test.ts](frontend/src/core/codemirror/language/embedded/__tests__/embedded-python.test.ts)
- [frontend/src/core/constants.ts](frontend/src/core/constants.ts)
- [frontend/src/core/export/__tests__/hooks.test.ts](frontend/src/core/export/__tests__/hooks.test.ts)
- [frontend/src/core/export/hooks.ts](frontend/src/core/export/hooks.ts)
- [frontend/src/core/islands/islands.css](frontend/src/core/islands/islands.css)
- [frontend/src/core/layout/useTogglePresenting.ts](frontend/src/core/layout/useTogglePresenting.ts)
- [frontend/src/core/static/__tests__/export-context.test.ts](frontend/src/core/static/__tests__/export-context.test.ts)
- [frontend/src/core/static/__tests__/static-state.test.ts](frontend/src/core/static/__tests__/static-state.test.ts)
- [frontend/src/css/app/reset.css](frontend/src/css/app/reset.css)
- [frontend/src/css/codehilite.css](frontend/src/css/codehilite.css)
- [frontend/src/css/md-tooltip.css](frontend/src/css/md-tooltip.css)
- [frontend/src/css/md.css](frontend/src/css/md.css)
- [frontend/src/css/table.css](frontend/src/css/table.css)
- [frontend/src/hooks/useEventListener.ts](frontend/src/hooks/useEventListener.ts)
- [frontend/src/plugins/core/RenderHTML.tsx](frontend/src/plugins/core/RenderHTML.tsx)
- [frontend/src/plugins/core/__test__/RenderHTML.test.ts](frontend/src/plugins/core/__test__/RenderHTML.test.ts)
- [frontend/src/plugins/impl/data-explorer/ConnectedDataExplorerComponent.tsx](frontend/src/plugins/impl/data-explorer/ConnectedDataExplorerComponent.tsx)
- [frontend/src/plugins/layout/AccordionPlugin.tsx](frontend/src/plugins/layout/AccordionPlugin.tsx)
- [frontend/src/plugins/layout/DownloadPlugin.tsx](frontend/src/plugins/layout/DownloadPlugin.tsx)
- [frontend/src/theme/__tests__/useTheme.test.ts](frontend/src/theme/__tests__/useTheme.test.ts)
- [frontend/src/theme/useTheme.ts](frontend/src/theme/useTheme.ts)
- [frontend/src/utils/__tests__/download.test.tsx](frontend/src/utils/__tests__/download.test.tsx)
- [frontend/src/utils/__tests__/iframe.test.ts](frontend/src/utils/__tests__/iframe.test.ts)
- [frontend/src/utils/download.ts](frontend/src/utils/download.ts)
- [frontend/src/utils/html-to-image.ts](frontend/src/utils/html-to-image.ts)
- [frontend/src/utils/iframe.ts](frontend/src/utils/iframe.ts)
- [frontend/test_retina.py](frontend/test_retina.py)
- [marimo/_messaging/thread_local_streams.py](marimo/_messaging/thread_local_streams.py)
- [marimo/_output/data/data.py](marimo/_output/data/data.py)
- [marimo/_output/doc.py](marimo/_output/doc.py)
- [marimo/_output/formatters/ai_formatters.py](marimo/_output/formatters/ai_formatters.py)
- [marimo/_output/formatters/df_formatters.py](marimo/_output/formatters/df_formatters.py)
- [marimo/_output/formatters/formatter_factory.py](marimo/_output/formatters/formatter_factory.py)
- [marimo/_output/formatters/formatters.py](marimo/_output/formatters/formatters.py)
- [marimo/_output/formatters/iframe.py](marimo/_output/formatters/iframe.py)
- [marimo/_output/formatters/ipython_formatters.py](marimo/_output/formatters/ipython_formatters.py)
- [marimo/_output/formatters/matplotlib_formatters.py](marimo/_output/formatters/matplotlib_formatters.py)
- [marimo/_output/formatters/repr_formatters.py](marimo/_output/formatters/repr_formatters.py)
- [marimo/_output/formatting.py](marimo/_output/formatting.py)
- [marimo/_output/hypertext.py](marimo/_output/hypertext.py)
- [marimo/_output/justify.py](marimo/_output/justify.py)
- [marimo/_output/md.py](marimo/_output/md.py)
- [marimo/_output/md_extensions/breakless_lists.py](marimo/_output/md_extensions/breakless_lists.py)
- [marimo/_output/md_extensions/display_math.py](marimo/_output/md_extensions/display_math.py)
- [marimo/_output/md_extensions/flexible_indent.py](marimo/_output/md_extensions/flexible_indent.py)
- [marimo/_output/md_extensions/iconify.py](marimo/_output/md_extensions/iconify.py)
- [marimo/_output/mpl.py](marimo/_output/mpl.py)
- [marimo/_output/utils.py](marimo/_output/utils.py)
- [marimo/_plugins/core/media.py](marimo/_plugins/core/media.py)
- [marimo/_plugins/core/web_component.py](marimo/_plugins/core/web_component.py)
- [marimo/_plugins/stateless/download.py](marimo/_plugins/stateless/download.py)
- [marimo/_plugins/stateless/image.py](marimo/_plugins/stateless/image.py)
- [marimo/_plugins/stateless/nav_menu.py](marimo/_plugins/stateless/nav_menu.py)
- [marimo/_plugins/stateless/plain_text.py](marimo/_plugins/stateless/plain_text.py)
- [marimo/_plugins/stateless/status/__init__.py](marimo/_plugins/stateless/status/__init__.py)
- [marimo/_plugins/stateless/status/_progress.py](marimo/_plugins/stateless/status/_progress.py)
- [marimo/_plugins/stateless/style.py](marimo/_plugins/stateless/style.py)
- [marimo/_plugins/stateless/video.py](marimo/_plugins/stateless/video.py)
- [marimo/_runtime/_wasm/_concurrency/_mp_pool.py](marimo/_runtime/_wasm/_concurrency/_mp_pool.py)
- [marimo/_runtime/capture.py](marimo/_runtime/capture.py)
- [marimo/_runtime/executor/evaluator.py](marimo/_runtime/executor/evaluator.py)
- [marimo/_runtime/runner/scheduler.py](marimo/_runtime/runner/scheduler.py)
- [marimo/_server/utils.py](marimo/_server/utils.py)
- [marimo/_smoke_tests/_transformers/text_streamer.py](marimo/_smoke_tests/_transformers/text_streamer.py)
- [marimo/_smoke_tests/ai/gemini_responses.py](marimo/_smoke_tests/ai/gemini_responses.py)
- [marimo/_smoke_tests/ai/openai_responses.py](marimo/_smoke_tests/ai/openai_responses.py)
- [marimo/_smoke_tests/compat/ipython_display.py](marimo/_smoke_tests/compat/ipython_display.py)
- [marimo/_smoke_tests/display_math_lists.py](marimo/_smoke_tests/display_math_lists.py)
- [marimo/_smoke_tests/formatters/ibis_opinionated_formatters.py](marimo/_smoke_tests/formatters/ibis_opinionated_formatters.py)
- [marimo/_smoke_tests/ibis_formatting.py](marimo/_smoke_tests/ibis_formatting.py)
- [marimo/_smoke_tests/icons.py](marimo/_smoke_tests/icons.py)
- [marimo/_smoke_tests/img_rerender.py](marimo/_smoke_tests/img_rerender.py)
- [marimo/_smoke_tests/ipython/img_mimebundle.py](marimo/_smoke_tests/ipython/img_mimebundle.py)
- [marimo/_smoke_tests/justify.py](marimo/_smoke_tests/justify.py)
- [marimo/_smoke_tests/markdown/latex_display_math.py](marimo/_smoke_tests/markdown/latex_display_math.py)
- [marimo/_smoke_tests/markdown/sane_lists.py](marimo/_smoke_tests/markdown/sane_lists.py)
- [marimo/_smoke_tests/media.py](marimo/_smoke_tests/media.py)
- [marimo/_smoke_tests/pdf_export/basic_example.py](marimo/_smoke_tests/pdf_export/basic_example.py)
- [marimo/_smoke_tests/slides.py](marimo/_smoke_tests/slides.py)
- [marimo/_smoke_tests/third_party/_treescope.py](marimo/_smoke_tests/third_party/_treescope.py)
- [marimo/_smoke_tests/toast.py](marimo/_smoke_tests/toast.py)
- [marimo/_smoke_tests/tooltips.py](marimo/_smoke_tests/tooltips.py)
- [marimo/_utils/background_task.py](marimo/_utils/background_task.py)
- [marimo/_utils/exiting.py](marimo/_utils/exiting.py)
- [marimo/_utils/file_watcher.py](marimo/_utils/file_watcher.py)
- [marimo/_utils/methods.py](marimo/_utils/methods.py)
- [tests/_code_mode/test_plan_building.py](tests/_code_mode/test_plan_building.py)
- [tests/_environments/test_environment.py](tests/_environments/test_environment.py)
- [tests/_export/test_pdf_raster.py](tests/_export/test_pdf_raster.py)
- [tests/_islands/snapshots/island-no-code.txt](tests/_islands/snapshots/island-no-code.txt)
- [tests/_islands/snapshots/island.txt](tests/_islands/snapshots/island.txt)
- [tests/_mcp/code_server/test_code_server.py](tests/_mcp/code_server/test_code_server.py)
- [tests/_mcp/server/test_mcp_server.py](tests/_mcp/server/test_mcp_server.py)
- [tests/_messaging/test_thread_local_proxy.py](tests/_messaging/test_thread_local_proxy.py)
- [tests/_output/formatters/test_ai_formatters.py](tests/_output/formatters/test_ai_formatters.py)
- [tests/_output/formatters/test_formatters.py](tests/_output/formatters/test_formatters.py)
- [tests/_output/formatters/test_ibis_formatters.py](tests/_output/formatters/test_ibis_formatters.py)
- [tests/_output/formatters/test_iframe.py](tests/_output/formatters/test_iframe.py)
- [tests/_output/formatters/test_ipython_formatters.py](tests/_output/formatters/test_ipython_formatters.py)
- [tests/_output/formatters/test_ipython_update.py](tests/_output/formatters/test_ipython_update.py)
- [tests/_output/formatters/test_matplotlib.py](tests/_output/formatters/test_matplotlib.py)
- [tests/_output/test_formatter_registry.py](tests/_output/test_formatter_registry.py)
- [tests/_output/test_hypertext.py](tests/_output/test_hypertext.py)
- [tests/_output/test_md.py](tests/_output/test_md.py)
- [tests/_output/test_output_utils.py](tests/_output/test_output_utils.py)
- [tests/_output/test_try_format.py](tests/_output/test_try_format.py)
- [tests/_plugins/core/test_media.py](tests/_plugins/core/test_media.py)
- [tests/_plugins/stateless/status/test_progress.py](tests/_plugins/stateless/status/test_progress.py)
- [tests/_plugins/stateless/test_image.py](tests/_plugins/stateless/test_image.py)
- [tests/_plugins/stateless/test_plain_text.py](tests/_plugins/stateless/test_plain_text.py)
- [tests/_plugins/stateless/test_style.py](tests/_plugins/stateless/test_style.py)
- [tests/_plugins/stateless/test_video.py](tests/_plugins/stateless/test_video.py)
- [tests/_plugins/test_download.py](tests/_plugins/test_download.py)
- [tests/_plugins/ui/_impl/dataframes/test_filter_model.py](tests/_plugins/ui/_impl/dataframes/test_filter_model.py)
- [tests/_runtime/test_executor_evaluator.py](tests/_runtime/test_executor_evaluator.py)
- [tests/_runtime/test_scheduler.py](tests/_runtime/test_scheduler.py)
- [tests/_smoke_tests/run_all.py](tests/_smoke_tests/run_all.py)
- [tests/_utils/test_background_task.py](tests/_utils/test_background_task.py)
- [tests/_utils/test_file_watcher.py](tests/_utils/test_file_watcher.py)
- [tests/_utils/test_methods.py](tests/_utils/test_methods.py)

</details>



## Purpose and Scope

This document explains marimo's output system, responsible for capturing, serializing, and rendering cell outputs in the frontend. It covers:

- Output rendering helpers such as `mo.md`, `mo.Html`, and `mo.as_html`.
- Formatter registry architecture with dynamic third-party formatter registration.
- Layout utilities for organizing output (e.g., horizontal/vertical stacks, accordions).
- Media/image/download support via virtual file lifecycles and plugins.
- Progress and status components including spinners and progress bars.
- Console output capturing and rich traceback display.
- Output serialization into MIME bundles and React frontend rendering.
  
For related UI plugin details, see pages on UI Element Architecture (4.1) and Table/DataFrame System (4.2).

---

## Output System Architecture

marimo's output system transforms cell results into rich displays with a MIME-based flexible formatting pipeline. Cell executions produce output values which are processed into MIME bundles and dispatched to the frontend for rendering via React components.

### Output Flow Diagram

```mermaid
graph TB
  subgraph Cell_Execution["Cell Execution Space"]
    CellCode["Cell Code (source)"]
    OutputCalls["Output Append / Replace / Clear calls"]
    LastExpr["Last Expression (cell result)"]
  end

  subgraph Output_Logic["Output Logic"]
    Append["output.append()"]
    Replace["output.replace()"]
    Clear["output.clear()"]
    BatchedOutput["BatchedOutput class"]
  end

  subgraph Formatting["Formatting Space"]
    MIMEDetection["_mime_ method or get_formatter()"]
    FormatterRegistry["FormatterRegistry (maps types → formatters)"]
    Formatters["Various Formatters (built-in/third-party)"]
    MDRenderer["_md() Markdown renderer"]
    HtmlWrapper["Html class wrapping (marimo._output.hypertext)"]
  end

  subgraph Frontend["Frontend Display Space"]
    OutputArea["Output Area UI region"]
    OutputRenderer["OutputRenderer React component (Output.tsx)"]
    ConsoleOutput["Console / Logs / Status plugins"]
  end

  CellCode --> LastExpr
  CellCode --> OutputCalls
  OutputCalls --> Append
  OutputCalls --> Replace
  OutputCalls --> Clear
  Append --> BatchedOutput
  Replace --> BatchedOutput
  LastExpr --> MIMEDetection
  BatchedOutput --> MIMEDetection
  MIMEDetection --> FormatterRegistry
  FormatterRegistry --> Formatters
  FormatterRegistry --> HtmlWrapper
  HtmlWrapper --> OutputRenderer
  MDRenderer --> HtmlWrapper
  OutputRenderer --> OutputArea
  ConsoleOutput --> OutputArea
```

---

## Formatter Registry and Third-Party Integration

### Registry Design

Marimo uses the `FormatterRegistry` class to associate Python types with formatting functions producing `(mime, data)` tuples consumable by the frontend. 

- `FORMATTERS` holds native/basic formatters for built-in types.
- `OPINIONATED_FORMATTERS` maintains rich formatters for libraries like pandas, polars, Altair, etc., enabling advanced interactive rendering.
- Formatters can also be implemented inside a type via `_mime_()` or `_display_()` methods, which have highest precedence.

### Dynamic Third-Party Formatter Registration via Import Patching

To avoid startup overhead registering formatters for large optional dependencies, marimo patches Python's module import system:

- `patch_finder()` wraps `MetaPathFinder.find_spec()`.
- When an import request matches a registered third-party package name (e.g., `"pandas"`, `"polars"`), the system hooks the module loader.
- After loading the module, the corresponding `FormatterFactory.register()` is called to add formatters.
- This lazy registration ensures only used libraries impose formatting costs.
- The patch is idempotent per module to avoid multiple registrations.

### Patch Finder Flow Diagram

```mermaid
graph TD
  ImportCall["import pandas or polars module"]
  Finder["Patched MetaPathFinder.find_spec() (patch_finder)"]
  Loader["Loader.exec_module() hooked"]
  FormatterFactory["FormatterFactory.register() invoked"]
  Registry["FormatterRegistry.add_formatter()"]

  ImportCall --> Finder
  Finder --> Loader
  Loader --> FormatterFactory
  FormatterFactory --> Registry
```

---

## Output Rendering Functions and Classes

### Markdown Rendering: `mo.md`

Marimo provides markdown rendering with rich extensions via `mo.md()`, backed by the `_md()` function:

- Utilizes the Python `markdown` library with extensions:
  - Syntax highlighting (`pymdownx.highlight`)
  - Mathematical expressions (`DisplayMathExtension`, `pymdownx.arithmatex`)
  - Python console prompt detection to style `pycon` blocks (`PyconDetectorExtension`)
  - Iconify icon inline syntax (`::icon-name::`)
  - Breakless lists to suppress excessive paragraphs in list items
  - External links open in new tabs with secure `rel` attributes
  - Tabs, admonitions, details, and caption blocks
- When running in Pyodide/WASM, images are converted to base64 inline due to virtual FS
- Supports customizable markdown class application and output size variants

Example usage:

```python
md_output = mo.md("""
# Header

- List item 1
- List item 2

Math inline: ||(E = mc^2||)
""")
```

### `Html` Class for HTML Outputs

The `Html` class wraps rich HTML text for output rendering:

- Implements the `_mime_()` method returning `("text/html", html_text)`.
- Maintains references to virtual files embedded within content for lifecycle management.
- If no kernel context exists, attempts fallbacks such as `_repr_png_` or `_repr_markdown_`.
- Supports layout helpers, e.g., `batch()`, `center()`, `right()`, and callout stylings.

Example:

```python
html_output = mo.Html("<h1>Hello World</h1>")
```

### Layout Functions

Supporting composable output layout, marimo includes:

- Horizontal stack: `mo.hstack()`
- Vertical stack: `mo.vstack()`
- Collapsible UI: `mo.accordion()`

These functions output collections of child HTML or UI elements arranged per the desired layout semantics.

---

## Media, Image, and Download Plugins

Media output, including images, audio, video, CSV, and other downloadable content, is managed as "virtual files" in `marimo._output.data.data`:

- `VirtualFileLifecycleItem` controls file creation and lifecycle reference counting to ensure files exist only as long as needed by cell outputs.
- Supported media types include PNG, JPEG, GIF, SVG, MP4 video, PDF, CSV, JSON, HTML, JavaScript, and more.
- Functions like `image()`, `pdf()`, `csv()`, `json()`, and `html()` produce a virtual file wrapper around raw data bytes or URLs.
- External URLs or base64 data URLs are also supported transparently.
- Virtual file references are embedded in output HTML or MIME bundles. When output is removed, references are decremented, releasing resources.
- Download functionality is implemented in the frontend utility `download.ts` which hooks into UI elements to trigger file downloads from virtual files or raw sources.

Example:

```python
from marimo._output.data.data import image

img = image(b"<png data bytes>", ext="png")
```

---

## Progress and Status Plugins

Marimo enables asynchronous progress reporting in cell outputs using:

- `_Progress` base class: internal thread-safe mutable HTML output representing progress state.
- `ProgressBar`: extends `_Progress` to display incremental progress counts with optional rate and ETA.
- `Spinner`: displays spinning loading UI with mutable titles and subtitles.
- These use a debounced flush mechanism to efficiently update frontend output.
- Typical usage involves context managers or explicit updates from async tasks.
- Frontend renders these through specialized stateless web components under the `marimo-progress` plugin.

---

## Console Output and Stream Redirection

- Output from `stdout`, `stderr`, and error tracebacks are captured during cell execution.
- Text outputs are wrapped and styled to distinguish normal output, errors, and tracebacks.
- Errors support rich traceback rendering integrated with frontend AI refactoring buttons.
- Styles for output consoles are managed via `Outputs.css`.
- Console and status outputs appear below cells in the output area alongside regular outputs.

---

## Output Serialization and Frontend Display

### MIME Types and Serialization

All output objects produce (mime, data) tuples for serialization:

- `text/html` for rich HTML fragments.
- `application/json` for structured data.
- Image types: `image/png`, `image/jpeg`, `image/svg+xml`.
- Video types: `video/mp4`, `video/mpeg`.
- Custom types like `application/vnd.marimo+error`, `application/vnd.marimo+traceback`.
- Vega and Vega-Lite charts via specialized MIME types (`application/vnd.vegalite.v5+json`).

Virtual files URLs are embedded carefully for frontend retrieval.

### React `OutputRenderer` Component

Located in `frontend/src/components/editor/Output.tsx`, `OutputRenderer` chooses rendering strategy based on MIME type:

- HTML outputs are rendered using `HtmlOutput` component with sanitization control.
- JSON data is rendered by `JsonOutput` with collapsible viewers.
- Images render through `ImageOutput`, videos through `VideoOutput`.
- Special MIME types utilize dedicated components for error stack traces and AI-refactor integration.
- Fallback content can be rendered if no known MIME handler is available.

This provides a modular extension point for future output plugins.

---

## Bridging Natural Language Concepts to Code Entities

### Diagram: Output System Components and Code Classes

```mermaid
graph TD
  CellExecution["Cell Execution"]
  CellCode["Cell code executed"]
  LastExpr["Last expression / result"]

  OutputCalls["marimo._runtime.output._output calls (append/replace/clear)"]
  BatchedOutput["BatchedOutput class managing output state"]
  OutputMgmt["Output management functions"]

  MimeProtocol["_mime_ and _display_ methods"]
  FormatterRegistry["FormatterRegistry class (marimo._output.formatting.FormatterRegistry)"]
  FormatterFactories["FormatterFactory classes for third-party libs"]
  PatchFinder["patch_finder import hook (marimo._output.formatters.formatters)"]

  HtmlClass["Html class (marimo._output.hypertext.Html)"]
  MarkdownRenderer["_md() function (marimo._output.md)"]

  FrontendOutput["React OutputRenderer (frontend/src/components/editor/Output.tsx)"]
  MediaPlugins["Media / VirtualFile Plugins (marimo._output.data.data)"]
  StatusPlugins["Progress & Spinner plugin (_plugins/stateless/status/_progress.py)"]
  ConsoleHandling["Console and traceback output handling"]

  CellExecution --> LastExpr
  CellExecution --> OutputCalls
  OutputCalls --> OutputMgmt
  OutputMgmt --> BatchedOutput
  LastExpr --> MimeProtocol
  BatchedOutput --> MimeProtocol
  MimeProtocol --> FormatterRegistry
  FormatterRegistry --> FormatterFactories
  FormatterRegistry --> HtmlClass
  MimeProtocol --> MarkdownRenderer
  PatchFinder --> FormatterFactories
  MimeProtocol --> FrontendOutput
  FrontendOutput --> MediaPlugins
  FrontendOutput --> StatusPlugins
  FrontendOutput --> ConsoleHandling
```

---

### Diagram: Formatter and Renderer Key Classes and Files

```mermaid
graph LR
  FormatterRegistry["marimo._output.formatting.FormatterRegistry"]
  FormattersModule["marimo._output.formatters.formatters"]
  FormattersDF["marimo._output.formatters.df_formatters"]
  PatchFinderFunc["patch_finder() in formatters.py"]
  HtmlOutput["Html class (marimo._output.hypertext.Html)"]
  MarkdownModule["_md() function (marimo._output.md)"]
  StatusModule["_Progress, Spinner, ProgressBar (_plugins/stateless/status/_progress.py)"]
  OutputRendererFrontend["OutputRenderer React component (frontend/src/components/editor/Output.tsx)"]
  MediaDataModule["Virtual file data plugins (marimo._output.data.data)"]

  FormattersModule --> FormatterRegistry
  PatchFinderFunc --> FormattersModule
  FormatterRegistry --> FormattersDF
  FormatterRegistry --> HtmlOutput
  FormatterRegistry --> MarkdownModule
  OutputRendererFrontend --> HtmlOutput
  OutputRendererFrontend --> MediaDataModule
  OutputRendererFrontend --> StatusModule
```

---

# Summary

The marimo output system provides a coherent, extensible pipeline from code execution producing Python objects to rich, interactive frontend visualization. Core features include:

- Protocol-based and registry-driven formatting supporting native and third-party object types.
- Lazy third-party formatter registration via import patching to optimize performance.
- Markdown and HTML rendering with advanced extensions supporting rich text, math, icons, and UI controls.
- Virtual file management for media, downloads, and lifecycle-aware assets.
- Progress and spinner plugins for interactive cell status displays.
- Capturing and rendering console output and error tracebacks with frontend integration.
- MIME bundle serialization driving React component dispatch for output rendering.

The system balances flexibility, performance, and usability, enabling powerful notebook UI experiences in marimo.

---

**Sources:**  
- [marimo/_output/formatting.py:1-137]()  
- [marimo/_output/formatters/formatters.py:1-154]()  
- [marimo/_output/md.py:1-200]()  
- [marimo/_output/hypertext.py:40-157]()  
- [marimo/_output/formatters/df_formatters.py:28-145]()  
- [marimo/_plugins/stateless/status/_progress.py:37-210]()  
- [marimo/_output/data/data.py:1-202]()  
- [tests/_output/formatters/test_formatters.py:28-42,71-178]()  
- [frontend/src/components/editor/Output.tsx:64-213]()

---

# Page: Visualization Plugins

# Visualization Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/inputs/data_explorer.md](docs/api/inputs/data_explorer.md)
- [docs/api/inputs/dataframe.md](docs/api/inputs/dataframe.md)
- [docs/api/inputs/nav_menu.md](docs/api/inputs/nav_menu.md)
- [docs/api/plotting.md](docs/api/plotting.md)
- [docs/guides/working_with_data/plotting.md](docs/guides/working_with_data/plotting.md)
- [examples/third_party/plotly/area_chart.py](examples/third_party/plotly/area_chart.py)
- [examples/third_party/plotly/box_chart.py](examples/third_party/plotly/box_chart.py)
- [examples/third_party/plotly/funnel_chart.py](examples/third_party/plotly/funnel_chart.py)
- [examples/third_party/plotly/line_chart.py](examples/third_party/plotly/line_chart.py)
- [examples/third_party/plotly/strip_chart.py](examples/third_party/plotly/strip_chart.py)
- [examples/third_party/plotly/violin_chart.py](examples/third_party/plotly/violin_chart.py)
- [frontend/src/components/data-table/__tests__/url-detector.test.tsx](frontend/src/components/data-table/__tests__/url-detector.test.tsx)
- [frontend/src/components/data-table/charts/__tests__/chart-panel.test.tsx](frontend/src/components/data-table/charts/__tests__/chart-panel.test.tsx)
- [frontend/src/components/data-table/charts/charts.tsx](frontend/src/components/data-table/charts/charts.tsx)
- [frontend/src/components/data-table/url-detector.tsx](frontend/src/components/data-table/url-detector.tsx)
- [frontend/src/components/editor/renderMimeIcon.tsx](frontend/src/components/editor/renderMimeIcon.tsx)
- [frontend/src/core/static/export-context.ts](frontend/src/core/static/export-context.ts)
- [frontend/src/hooks/useRecentCommands.ts](frontend/src/hooks/useRecentCommands.ts)
- [frontend/src/plugins/core/__test__/trusted-url.test.ts](frontend/src/plugins/core/__test__/trusted-url.test.ts)
- [frontend/src/plugins/core/trusted-url.ts](frontend/src/plugins/core/trusted-url.ts)
- [frontend/src/plugins/impl/mpl-interactive/MplInteractivePlugin.tsx](frontend/src/plugins/impl/mpl-interactive/MplInteractivePlugin.tsx)
- [frontend/src/plugins/impl/mpl-interactive/__tests__/MplInteractivePlugin.test.tsx](frontend/src/plugins/impl/mpl-interactive/__tests__/MplInteractivePlugin.test.tsx)
- [frontend/src/plugins/impl/mpl-interactive/__tests__/mpl-websocket-shim.test.ts](frontend/src/plugins/impl/mpl-interactive/__tests__/mpl-websocket-shim.test.ts)
- [frontend/src/plugins/impl/mpl-interactive/mpl-websocket-shim.ts](frontend/src/plugins/impl/mpl-interactive/mpl-websocket-shim.ts)
- [frontend/src/plugins/impl/panel/PanelPlugin.tsx](frontend/src/plugins/impl/panel/PanelPlugin.tsx)
- [frontend/src/plugins/impl/panel/__tests__/PanelPlugin.test.ts](frontend/src/plugins/impl/panel/__tests__/PanelPlugin.test.ts)
- [frontend/src/plugins/impl/panel/__tests__/utils.test.ts](frontend/src/plugins/impl/panel/__tests__/utils.test.ts)
- [frontend/src/plugins/impl/panel/utils.ts](frontend/src/plugins/impl/panel/utils.ts)
- [frontend/src/plugins/impl/plotly/PlotlyPlugin.tsx](frontend/src/plugins/impl/plotly/PlotlyPlugin.tsx)
- [frontend/src/plugins/impl/plotly/__tests__/PlotlyPlugin.test.tsx](frontend/src/plugins/impl/plotly/__tests__/PlotlyPlugin.test.tsx)
- [frontend/src/plugins/impl/plotly/__tests__/selection.test.ts](frontend/src/plugins/impl/plotly/__tests__/selection.test.ts)
- [frontend/src/plugins/impl/plotly/selection.ts](frontend/src/plugins/impl/plotly/selection.ts)
- [frontend/src/plugins/impl/vega/VegaPlugin.tsx](frontend/src/plugins/impl/vega/VegaPlugin.tsx)
- [frontend/src/plugins/impl/vega/__tests__/__snapshots__/make-selectable.test.ts.snap](frontend/src/plugins/impl/vega/__tests__/__snapshots__/make-selectable.test.ts.snap)
- [frontend/src/plugins/impl/vega/__tests__/encodings.test.ts](frontend/src/plugins/impl/vega/__tests__/encodings.test.ts)
- [frontend/src/plugins/impl/vega/__tests__/make-selectable.test.ts](frontend/src/plugins/impl/vega/__tests__/make-selectable.test.ts)
- [frontend/src/plugins/impl/vega/__tests__/params.test.ts](frontend/src/plugins/impl/vega/__tests__/params.test.ts)
- [frontend/src/plugins/impl/vega/__tests__/utils.test.ts](frontend/src/plugins/impl/vega/__tests__/utils.test.ts)
- [frontend/src/plugins/impl/vega/__tests__/vega.test.ts](frontend/src/plugins/impl/vega/__tests__/vega.test.ts)
- [frontend/src/plugins/impl/vega/encodings.ts](frontend/src/plugins/impl/vega/encodings.ts)
- [frontend/src/plugins/impl/vega/loader.ts](frontend/src/plugins/impl/vega/loader.ts)
- [frontend/src/plugins/impl/vega/make-selectable.ts](frontend/src/plugins/impl/vega/make-selectable.ts)
- [frontend/src/plugins/impl/vega/marks.ts](frontend/src/plugins/impl/vega/marks.ts)
- [frontend/src/plugins/impl/vega/params.ts](frontend/src/plugins/impl/vega/params.ts)
- [frontend/src/plugins/impl/vega/utils.ts](frontend/src/plugins/impl/vega/utils.ts)
- [frontend/src/plugins/impl/vega/vega-component.tsx](frontend/src/plugins/impl/vega/vega-component.tsx)
- [frontend/src/plugins/impl/vega/vega.css](frontend/src/plugins/impl/vega/vega.css)
- [frontend/src/utils/objects.ts](frontend/src/utils/objects.ts)
- [marimo/_messaging/mimetypes.py](marimo/_messaging/mimetypes.py)
- [marimo/_output/formatters/altair_formatters.py](marimo/_output/formatters/altair_formatters.py)
- [marimo/_output/formatters/holoviews_formatters.py](marimo/_output/formatters/holoviews_formatters.py)
- [marimo/_output/formatters/panel_formatters.py](marimo/_output/formatters/panel_formatters.py)
- [marimo/_output/mime.py](marimo/_output/mime.py)
- [marimo/_plugins/stateless/mpl/_mpl.py](marimo/_plugins/stateless/mpl/_mpl.py)
- [marimo/_plugins/ui/_impl/altair_chart.py](marimo/_plugins/ui/_impl/altair_chart.py)
- [marimo/_plugins/ui/_impl/charts/altair_transformer.py](marimo/_plugins/ui/_impl/charts/altair_transformer.py)
- [marimo/_plugins/ui/_impl/data_explorer.py](marimo/_plugins/ui/_impl/data_explorer.py)
- [marimo/_plugins/ui/_impl/from_mpl_interactive.py](marimo/_plugins/ui/_impl/from_mpl_interactive.py)
- [marimo/_plugins/ui/_impl/from_panel.py](marimo/_plugins/ui/_impl/from_panel.py)
- [marimo/_plugins/ui/_impl/plotly.py](marimo/_plugins/ui/_impl/plotly.py)
- [marimo/_server/api/router.py](marimo/_server/api/router.py)
- [marimo/_smoke_tests/altair_examples/altair_svg_rendering.py](marimo/_smoke_tests/altair_examples/altair_svg_rendering.py)
- [marimo/_smoke_tests/altair_examples/binning.py](marimo/_smoke_tests/altair_examples/binning.py)
- [marimo/_smoke_tests/altair_examples/container_charts.py](marimo/_smoke_tests/altair_examples/container_charts.py)
- [marimo/_smoke_tests/altair_examples/hconcat_vconcat.py](marimo/_smoke_tests/altair_examples/hconcat_vconcat.py)
- [marimo/_smoke_tests/iplot.py](marimo/_smoke_tests/iplot.py)
- [marimo/_smoke_tests/issues/4746_altair_hstacks.py](marimo/_smoke_tests/issues/4746_altair_hstacks.py)
- [marimo/_smoke_tests/issues/7668_altair_concat_interactions.py](marimo/_smoke_tests/issues/7668_altair_concat_interactions.py)
- [marimo/_smoke_tests/issues/8527-holoviews-dynamicmap.py](marimo/_smoke_tests/issues/8527-holoviews-dynamicmap.py)
- [marimo/_smoke_tests/plotly/scattermap_selection.py](marimo/_smoke_tests/plotly/scattermap_selection.py)
- [marimo/_smoke_tests/sql/duckdb_tokenize.py](marimo/_smoke_tests/sql/duckdb_tokenize.py)
- [marimo/_smoke_tests/table_urls.py](marimo/_smoke_tests/table_urls.py)
- [marimo/_smoke_tests/third_party/holoviews_output_options.py](marimo/_smoke_tests/third_party/holoviews_output_options.py)
- [marimo/_smoke_tests/third_party/panel_example.py](marimo/_smoke_tests/third_party/panel_example.py)
- [marimo/_utils/narwhals_utils.py](marimo/_utils/narwhals_utils.py)
- [tests/_output/formatters/test_altair.py](tests/_output/formatters/test_altair.py)
- [tests/_output/formatters/test_altair_formatters.py](tests/_output/formatters/test_altair_formatters.py)
- [tests/_plugins/stateless/test_mpl.py](tests/_plugins/stateless/test_mpl.py)
- [tests/_plugins/ui/_impl/charts/test_altair_transformers.py](tests/_plugins/ui/_impl/charts/test_altair_transformers.py)
- [tests/_plugins/ui/_impl/test_altair_chart.py](tests/_plugins/ui/_impl/test_altair_chart.py)
- [tests/_plugins/ui/_impl/test_data_explorer.py](tests/_plugins/ui/_impl/test_data_explorer.py)
- [tests/_plugins/ui/_impl/test_from_mpl_interactive.py](tests/_plugins/ui/_impl/test_from_mpl_interactive.py)
- [tests/_plugins/ui/_impl/test_panel.py](tests/_plugins/ui/_impl/test_panel.py)
- [tests/_plugins/ui/_impl/test_plotly.py](tests/_plugins/ui/_impl/test_plotly.py)
- [tests/_utils/test_narwhals_utils.py](tests/_utils/test_narwhals_utils.py)

</details>



marimo offers a comprehensive visualization plugin system that integrates both interactive web-based visualization libraries and traditional Python plotting tools. This system allows rich interaction in notebooks, including chart selections that propagate back reactively to Python code.

This page covers the technical details of the following visualization plugins:

- Altair/Vega-Lite plugin (including custom data transformers and interactive selection)
- Plotly plugin
- Matplotlib integration with interactive WebAgg
- Panel/HoloViews integration (brief mention)
- Data Explorer plugin

---

## Altair and Vega-Lite Integration

The Altair plugin is the most feature-rich and complex visualization system in marimo, enabling fully reactive charts that support interactive user selections (e.g., interval brushes, multi-point selection) reflected reactively as filtered data in Python.

### Key Implementation

- **UIElement:** `altair_chart` in `marimo/_plugins/ui/_impl/altair_chart.py` is a subclass of `UIElement` that manages Altair chart objects and selection filtering.
- **Selection Types:** Supports `point`, `interval` selections, and automatically adds default selections for user interaction unless disabled.
- **Data Filtering:** Uses Narwhals lazy frames (`narwhals.stable.v2`) to filter the original data frame based on frontend selection messages.
- The filtering handles:
  - Single and multi-point selections (including exact point combinations via Vega-Lite’s `vlPoint.or` structure)
  - Interval selections as numeric/range filters
  - Detection of binned fields to adjust filtering logic accordingly
- Filtering expression construction uses the Narwhals expression DSL (`nw.Expr`), combining conditions logically with AND/OR.
- Data selection messages from frontend are dictionaries mapping signal channels to field-to-values mappings, i.e.,

  ```python
  ChartSelection = { signal_channel: { field_name: [values...] } }
  ```

- Supports integration with VegaFusion data transformer if active.
- Automatic sanitization of NaN/Inf values in data is done before passing to Altair.

### Data Transformers

Altair’s default data transformers serialize data embedded in the chart JSON, limited by Altair’s default max rows (5,000). marimo provides custom transformers:

| Transformer | Description | Implementation |
|-------------|-------------|----------------|
| `marimo_csv` (default) | Serializes data to CSV and supplies a VirtualFile URL, improving transmission size and can handle very large datasets (400k+ rows) | `_to_marimo_csv` function [altair_transformer.py:60-68]() |
| `marimo_json` | JSON serialization to a VirtualFile URL | `_to_marimo_json` [altair_transformer.py:49-57]() |
| `marimo_arrow` | Arrow IPC serialization with fallback to CSV if unsupported | `_to_marimo_arrow` [altair_transformer.py:71-87]() |
| `marimo_inline_csv` | Inlines CSV data as a base64 data URL, useful for static exports | `_to_marimo_inline_csv` [altair_transformer.py:96-107]() |

These transformers replace Altair's built-in data transformers and are registered globally when the formatter is registered [altair_transformer.py:187-203]().

### Interactive Selection Logic Flow

- The frontend Vega plugin (`VegaPlugin.tsx`) captures user interactions (brushes, clicks).
- These interactions are transmitted as selection dictionaries (`ChartSelection`) via WebSocket to the kernel.
- The kernel's `altair_chart` `update_value` method receives the selection and filters the chart's original data using Narwhals lazy filtering.
- The filtered result holds only the rows matching the selection and updates the reactive value for downstream cell re-execution.
- When selections involve multi-points specified with `vlPoint.or`, the filtering logic applies exact point combination filters to avoid Cartesian product mismatches [altair_chart.py:175-222]().

### Altair Selection Flow Diagram

```mermaid
sequenceDiagram
    participant FE as "Frontend (VegaPlugin.tsx)"
    participant VL as "Vega-Lite Engine"
    participant BE as "marimo Kernel (altair_chart.py)"
    
    FE->>VL: User performs brush or point selection
    VL->>FE: Emits selection signals (vlPoint, interval ranges)
    FE->>BE: update_value(ChartSelection)
    BE->>BE: _filter_dataframe(original_data, selection)
    note right of BE: Uses narwhals.LazyFrame filters
    BE->>BE: Apply _try_apply_multipoint_filter or field-wise filtering
    BE->>BE: Update UIElement.value with filtered data
    BE->>FE: Trigger reactive re-execution of dependent cells
```

---

## Plotly Plugin

marimo integrates the Plotly.js library with support for reactive selection in multiple chart types including scatter, line, bar, box, violin, histogram, funnel, waterfall, heatmap, treemap, and sunburst charts.

### Backend - `plotly` UIElement

- Located in `marimo/_plugins/ui/_impl/plotly.py`.
- Extends `UIElement` with generic selection type `PlotlySelection` capturing points, indices, ranges, lasso selections.
- Performs conversion of frontend selection JSON into a normalized list of data points for use in Python.
- Handles datetime parsing of selection bounds, category ordering, and coordinate normalization.
- Provides properties exposing extracted points, selected indices, and range filters.
- Robust fallback extraction algorithms for extracting selected points from various Plotly trace types.
- Selection data is updated reactively via `_convert_value`.

### Frontend - `PlotlyPlugin` React Component

- Implemented in `frontend/src/plugins/impl/plotly/PlotlyPlugin.tsx`.
- Lazy-loads the main Plotly rendering component.
- Synchronizes Plotly events (`relayout`, `deselect`, `click`, sunburst/treemap clicks) with reactive selection state.
- Provides mode bar buttons for interaction modes including selection reset.
- Exports all selection changes to the backend reactive store.

### Plotly Data Flow Diagram

```mermaid
sequenceDiagram
    participant FE as "Frontend (PlotlyComponent.tsx)"
    participant BE as "marimo Kernel (plotly.py)"
    
    FE->>FE: User interacts (clicks, selects, zooms)
    FE->>BE: update_value({points, indices, range, lasso})
    BE->>BE: _convert_value(selection_data)
    BE->>BE: Update UIElement.value with selected points
    BE->>FE: Trigger reactive compute for dependent cells
```

---

## Matplotlib Integration

marimo supports Matplotlib plots in two modes: static image rendering and interactive figures.

### Static Rendering

- Matplotlib figures can be converted to PNG images by saving into an in-memory buffer converted to a base64 data URI.
- This is encapsulated in the `NonInteractiveMplHtml` class [mpl/_mpl.py:63-90]().
- Used primarily when interactive features are not supported or during static exports.

### Interactive Rendering with WebAgg

- The `interactive` function (decorated by `@mddoc`) produces interactive Matplotlib figures using the WebAgg backend.
- The backend uses a custom `FigureManagerWebAgg` and `FigureCanvasWebAgg` classes that render to in-memory Agg buffers and communicate events over a WebSocket.
- Rendering is fully interactive: users can pan, zoom, and get hover coordinate feedback.
- Includes patched JavaScript to prevent stealing keyboard focus in marimo UI from Matplotlib canvas [mpl/_mpl.py:32-60, 195-206]().

---

## Panel and HoloViews Integration

While not detailed in the provided files, marimo supports integration with HoloViews and Panel for rich interactive visualization and dashboards.

- Data structures from Panel/HoloViews are serialized and transmitted via compatible data formats.
- Integration leverages reactive data models to provide seamless user interactions.

---

## Data Explorer Plugin

The Data Explorer plugin in marimo provides an automated, integrated system for exploring and visualizing tabular datasets.

### Architecture

- Uses `TableManager` classes to abstract over different dataframe backends (Pandas, Polars, etc.).
- The Python backend (`marimo/_plugins/ui/_impl/data_explorer.py`) serializes schema and data information.
- The frontend React component `ConnectedDataExplorerComponent.tsx` consumes schema and data props for rendering.
- Combines interactive Vega-Lite charts, data tables, and filtering UIs.
- Enables users to visualize datasets without writing explicit plotting code.

### Entity Mapping Diagram

```mermaid
graph TD
    subgraph Python_Code_Entity_Space
        DF["DataFrame (Pandas/Polars)"]
        TM["TableManager (marimo/_plugins/ui/_impl/tables/utils.py)"]
        DX["Data Explorer (marimo/_plugins/ui/_impl/data_explorer.py)"]
    end

    subgraph Frontend_UI_Space
        DXP["ConnectedDataExplorerComponent.tsx"]
        VP["Vega-Lite Plugin (VegaPlugin.tsx)"]
        DTP["DataTable Plugin"]
    end

    DF --> TM
    TM --> DX
    DX -- "Serialized Schema & Data" --> DXP
    DXP --> VP
    DXP --> DTP
```

---

## Summary Table of Visualization Plugins

| Plugin         | Backend Class / Function                              | Frontend Component                 | Key Features                                   | Data Transfer Format                  |
|----------------|-------------------------------------------------------|----------------------------------|-----------------------------------------------|-------------------------------------|
| Altair         | `altair_chart` (`_impl/altair_chart.py`)              | `VegaPlugin` (`VegaPlugin.tsx`)  | Interactive selections, custom serializers     | Vega/Vega-Lite JSON + VirtualFile URLs (CSV/Arrow) |
| Plotly         | `plotly` (`_impl/plotly.py`)                           | `PlotlyPlugin` (`PlotlyPlugin.tsx`) | Reactive scatter, bar, heatmap, treemap, etc. | Plotly JSON with selection payloads |
| Matplotlib     | `interactive` (`stateless/mpl/_mpl.py`)                | JS-based WebAgg Plugin (UI)       | Interactive pan/zoom, hover, export as image   | WebAgg signals + PNG/SVG images      |
| Data Explorer  | `data_explorer` (`_impl/data_explorer.py`) (not shown) | `ConnectedDataExplorerComponent` (TSX) | Automated chart & table generation, schema mapping | JSON + schema + reactive filters     |

---

# End of Visualization Plugins

---

### Sources

- marimo/_plugins/ui/_impl/altair_chart.py:1-245
- marimo/_plugins/ui/_impl/charts/altair_transformer.py:1-204
- marimo/_output/formatters/altair_formatters.py:1-172
- marimo/_plugins/ui/_impl/plotly.py:1-240
- frontend/src/plugins/impl/plotly/PlotlyPlugin.tsx:1-214
- marimo/_plugins/stateless/mpl/_mpl.py:1-207
- marimo/_plugins/ui/_impl/data_explorer.py (general context)
- marimo/_plugins/ui/_impl/charts/altair_transformer.py:13-16,109-111

---

# Page: Data Sources and SQL Integration

# Data Sources and SQL Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/docs-sql-discovery-settings.png](docs/_static/docs-sql-discovery-settings.png)
- [docs/guides/working_with_data/sql.md](docs/guides/working_with_data/sql.md)
- [docs/integrations/motherduck.md](docs/integrations/motherduck.md)
- [frontend/src/components/databases/display.tsx](frontend/src/components/databases/display.tsx)
- [frontend/src/components/databases/icon.tsx](frontend/src/components/databases/icon.tsx)
- [frontend/src/components/datasources/__tests__/utils.test.ts](frontend/src/components/datasources/__tests__/utils.test.ts)
- [frontend/src/components/datasources/datasources.tsx](frontend/src/components/datasources/datasources.tsx)
- [frontend/src/components/datasources/utils.ts](frontend/src/components/datasources/utils.ts)
- [frontend/src/components/editor/chrome/panels/datasources-panel.tsx](frontend/src/components/editor/chrome/panels/datasources-panel.tsx)
- [frontend/src/components/storage/__tests__/storage-inspector.test.ts](frontend/src/components/storage/__tests__/storage-inspector.test.ts)
- [frontend/src/components/storage/__tests__/storage-snippets.test.ts](frontend/src/components/storage/__tests__/storage-snippets.test.ts)
- [frontend/src/components/storage/components.tsx](frontend/src/components/storage/components.tsx)
- [frontend/src/components/storage/storage-file-viewer.tsx](frontend/src/components/storage/storage-file-viewer.tsx)
- [frontend/src/components/storage/storage-inspector.tsx](frontend/src/components/storage/storage-inspector.tsx)
- [frontend/src/components/storage/storage-snippets.ts](frontend/src/components/storage/storage-snippets.ts)
- [frontend/src/core/codemirror/__tests__/format.test.ts](frontend/src/core/codemirror/__tests__/format.test.ts)
- [frontend/src/core/codemirror/extensions.ts](frontend/src/core/codemirror/extensions.ts)
- [frontend/src/core/codemirror/format.ts](frontend/src/core/codemirror/format.ts)
- [frontend/src/core/codemirror/language/__tests__/sql.test.ts](frontend/src/core/codemirror/language/__tests__/sql.test.ts)
- [frontend/src/core/codemirror/language/languages/sql/completion-builder.ts](frontend/src/core/codemirror/language/languages/sql/completion-builder.ts)
- [frontend/src/core/codemirror/language/languages/sql/completion-sources.tsx](frontend/src/core/codemirror/language/languages/sql/completion-sources.tsx)
- [frontend/src/core/codemirror/language/languages/sql/completion-store.ts](frontend/src/core/codemirror/language/languages/sql/completion-store.ts)
- [frontend/src/core/codemirror/language/languages/sql/sql.ts](frontend/src/core/codemirror/language/languages/sql/sql.ts)
- [frontend/src/core/codemirror/language/languages/sql/utils.ts](frontend/src/core/codemirror/language/languages/sql/utils.ts)
- [frontend/src/core/codemirror/language/panel/panel.tsx](frontend/src/core/codemirror/language/panel/panel.tsx)
- [frontend/src/core/codemirror/language/utils.ts](frontend/src/core/codemirror/language/utils.ts)
- [frontend/src/core/datasets/__tests__/all-tables.test.ts](frontend/src/core/datasets/__tests__/all-tables.test.ts)
- [frontend/src/core/datasets/__tests__/data-source.test.ts](frontend/src/core/datasets/__tests__/data-source.test.ts)
- [frontend/src/core/datasets/data-source-connections.ts](frontend/src/core/datasets/data-source-connections.ts)
- [frontend/src/core/datasets/state.ts](frontend/src/core/datasets/state.ts)
- [frontend/src/core/storage/__tests__/state.test.ts](frontend/src/core/storage/__tests__/state.test.ts)
- [frontend/src/core/storage/__tests__/useStorageEntries.test.tsx](frontend/src/core/storage/__tests__/useStorageEntries.test.tsx)
- [frontend/src/core/storage/state.ts](frontend/src/core/storage/state.ts)
- [frontend/src/core/storage/types.ts](frontend/src/core/storage/types.ts)
- [marimo/_cli/files/file_path.py](marimo/_cli/files/file_path.py)
- [marimo/_data/_external_storage/get_storage.py](marimo/_data/_external_storage/get_storage.py)
- [marimo/_data/_external_storage/models.py](marimo/_data/_external_storage/models.py)
- [marimo/_data/_external_storage/storage.py](marimo/_data/_external_storage/storage.py)
- [marimo/_data/charts.py](marimo/_data/charts.py)
- [marimo/_data/get_datasets.py](marimo/_data/get_datasets.py)
- [marimo/_data/models.py](marimo/_data/models.py)
- [marimo/_data/preview_column.py](marimo/_data/preview_column.py)
- [marimo/_data/sql_summaries.py](marimo/_data/sql_summaries.py)
- [marimo/_smoke_tests/datasources.py](marimo/_smoke_tests/datasources.py)
- [marimo/_smoke_tests/sql/catalog_children.py](marimo/_smoke_tests/sql/catalog_children.py)
- [marimo/_smoke_tests/sql/duckdb_discovery.py](marimo/_smoke_tests/sql/duckdb_discovery.py)
- [marimo/_smoke_tests/sql/explain.py](marimo/_smoke_tests/sql/explain.py)
- [marimo/_sql/engines/adbc.py](marimo/_sql/engines/adbc.py)
- [marimo/_sql/engines/clickhouse.py](marimo/_sql/engines/clickhouse.py)
- [marimo/_sql/engines/dbapi.py](marimo/_sql/engines/dbapi.py)
- [marimo/_sql/engines/duckdb.py](marimo/_sql/engines/duckdb.py)
- [marimo/_sql/engines/ibis.py](marimo/_sql/engines/ibis.py)
- [marimo/_sql/engines/pyiceberg.py](marimo/_sql/engines/pyiceberg.py)
- [marimo/_sql/engines/redshift.py](marimo/_sql/engines/redshift.py)
- [marimo/_sql/engines/sqlalchemy.py](marimo/_sql/engines/sqlalchemy.py)
- [marimo/_sql/engines/types.py](marimo/_sql/engines/types.py)
- [marimo/_sql/get_engines.py](marimo/_sql/get_engines.py)
- [marimo/_sql/sql.py](marimo/_sql/sql.py)
- [marimo/_sql/utils.py](marimo/_sql/utils.py)
- [marimo/_utils/versions.py](marimo/_utils/versions.py)
- [tests/_data/_external_storage/test_get_storage.py](tests/_data/_external_storage/test_get_storage.py)
- [tests/_data/_external_storage/test_storage_models.py](tests/_data/_external_storage/test_storage_models.py)
- [tests/_data/mocks.py](tests/_data/mocks.py)
- [tests/_data/snapshots/charts-complex.txt](tests/_data/snapshots/charts-complex.txt)
- [tests/_data/snapshots/charts_bad_characters.txt](tests/_data/snapshots/charts_bad_characters.txt)
- [tests/_data/test_charts.py](tests/_data/test_charts.py)
- [tests/_data/test_get_datasets.py](tests/_data/test_get_datasets.py)
- [tests/_data/test_mocks.py](tests/_data/test_mocks.py)
- [tests/_data/test_preview_column.py](tests/_data/test_preview_column.py)
- [tests/_data/test_sql_summaries.py](tests/_data/test_sql_summaries.py)
- [tests/_runtime/test_runtime_datasets.py](tests/_runtime/test_runtime_datasets.py)
- [tests/_runtime/test_runtime_external_storage.py](tests/_runtime/test_runtime_external_storage.py)
- [tests/_sql/test_adbc.py](tests/_sql/test_adbc.py)
- [tests/_sql/test_clickhouse.py](tests/_sql/test_clickhouse.py)
- [tests/_sql/test_dbapi.py](tests/_sql/test_dbapi.py)
- [tests/_sql/test_duckdb.py](tests/_sql/test_duckdb.py)
- [tests/_sql/test_engines.py](tests/_sql/test_engines.py)
- [tests/_sql/test_get_engines.py](tests/_sql/test_get_engines.py)
- [tests/_sql/test_ibis.py](tests/_sql/test_ibis.py)
- [tests/_sql/test_pyiceberg.py](tests/_sql/test_pyiceberg.py)
- [tests/_sql/test_sql.py](tests/_sql/test_sql.py)
- [tests/_sql/test_sqlalchemy.py](tests/_sql/test_sqlalchemy.py)

</details>



marimo provides a first-class SQL experience by treating SQL as a reactive element within the Python ecosystem. Users can execute SQL queries that reference Python dataframes, and the results are automatically returned as dataframes (Pandas or Polars), allowing for seamless transitions between SQL and Python. This integration is powered by a robust abstraction layer supporting multiple SQL engines and a frontend data discovery panel.

## SQL Execution and `mo.sql()`

The core of marimo's SQL integration is the `mo.sql()` function. While it can be called directly in Python, it is primarily used by marimo's "SQL cells" which are transformed into `mo.sql()` calls during execution [marimo/_sql/sql.py:80-107]().

### DuckDB as the Default Engine

By default, marimo uses **DuckDB** for SQL execution [marimo/_sql/sql.py:112-118](). DuckDB is chosen for its ability to query Python objects (like Pandas or Polars DataFrames) directly from the global namespace using replacement scans [marimo/_sql/utils.py:109-144]().

When a query is executed via the default DuckDB engine:

1. marimo ensures that the `duckdb` and `sqlglot` dependencies are installed and available via the `DependencyManager` [marimo/_sql/sql.py:113-117]().
2. The `DuckDBEngine` instance is created with an optional connection (often None for default) [marimo/_sql/engines/duckdb.py:10-70]().
3. The SQL query is executed via `DuckDBEngine.execute(query)` [marimo/_sql/engines/duckdb.py:45-70]().
4. For EXPLAIN queries, marimo extracts and renders the explain plan as plain text retaining formatting [marimo/_sql/sql.py:184-187]().

The `sql()` function adapts output based on configured output type (e.g., Polars, Pandas, native DuckDB relation) with a default limit on row counts to avoid memory issues [marimo/_sql/sql.py:149-188]().

### SQL Engine Abstraction

marimo supports multiple backends through a `QueryEngine` abstraction [marimo/_sql/engines/types.py:17-30](). Supported engine implementations include:

- **DuckDBEngine**: In-memory or file-based DuckDB connections, leveraging DuckDB Python API.
- **SQLAlchemyEngine**: Supports any database with a SQLAlchemy dialect (e.g., Postgres, SQLite, Snowflake) providing schema introspection and execution via SQLAlchemy sessions [marimo/_sql/engines/sqlalchemy.py:109-225]().
- **IbisEngine**: Uses Ibis backends for portable SQL across different systems [marimo/_sql/engines/ibis.py:17-30]().
- **ClickHouseEngine**: For embedded local ClickHouse clusters [marimo/_sql/engines/clickhouse.py:16-24]().
- **DBAPIEngine**: A generic DB-API 2.0 wrapper to support any compliant database driver [marimo/_sql/engines/dbapi.py:14-33]().

The engine abstraction encapsulates:

- Connection handling
- Query execution and result conversion
- Metadata discovery (databases, schemas, tables, columns)
- Output type handling (Pandas, Polars, native relations)

### Data Flow: Query to DataFrame

The following diagram illustrates the data flow from a SQL cell in the frontend through marimo's kernel backend, using the appropriate SQL engine to produce the resulting dataframe output.

```mermaid
graph TD
    subgraph "Frontend (CodeMirror)"
        A["SQLLanguageAdapter"] -->|"transformOut()"| B["Python Code: mo.sql(...)"]
    end

    subgraph "Kernel (marimo/_sql/sql.py)"
        B --> C{"engine parameter None?"}
        C -- "Yes" --> D["DuckDBEngine (default)"]
        C -- "No" --> E["SUPPORTED_ENGINES iteration"]
        D --> F["sql_engine.execute(query)"]
        E --> F
        F --> G["convert_to_output()"]
    end

    subgraph "Data Conversion (marimo/_sql/utils.py)"
        G --> H{"Configured Output Format"}
        H -- "polars / lazy-polars" --> I["pl.DataFrame / pl.LazyFrame"]
        H -- "pandas" --> J["pd.DataFrame"]
        H -- "native" --> K["DuckDB Relation or Raw Result"]
    end
```

Sources: [marimo/_sql/sql.py:80-188](), [marimo/_sql/utils.py:203-218](), [frontend/src/core/codemirror/language/languages/sql/sql.ts:126-143]()

## Data Sources Panel

marimo's sidebar includes a **Data Sources panel** that helps users browse and discover available data sources:

- **Local Variables:** Variables in the global namespace that represent tables or dataframes (Pandas, Polars, PyArrow, etc.) are introspected and converted into `DataTable` abstractions for display [marimo/_data/get_datasets.py:24-33]().

- **External Connections:** Registered database connection variables (DuckDB connections, SQLAlchemy engines, etc.) are automatically discovered and their schema/tables enumerated using each engine's reflection APIs [marimo/_sql/get_engines.py:19-25]() and [frontend/src/components/datasources/datasources.tsx:20-140]().

### Dataset Discovery and Schema Browsing

Each SQL engine implements methods to enumerate its databases, schemas, tables, and table columns to populate the tree:

- **DuckDB:** Uses SQL queries such as `SHOW ALL TABLES` with fallback aggregate queries for catalogs that do not support `SHOW ALL TABLES` explicitly. Table metadata including column names and types is assembled from DuckDB results [marimo/_data/get_datasets.py:158-193]().

- **SQLAlchemy:** Utilizes the `Inspector` interface to query schemas, tables and column metadata. Handles dialect-specific behaviors for database switching and quoting [marimo/_sql/engines/sqlalchemy.py:109-180]().

- **Ibis:** Iterates over backend tables provided by Ibis for discovery [marimo/_sql/engines/ibis.py:17-30]().

The frontend uses this metadata to render an expandable tree with databases, schemas, tables, and columns [frontend/src/components/datasources/datasources.tsx:117-141]().

### Column Previews and Statistics

Clicking a column in the Data Sources panel triggers a backend command to fetch preview details [marimo/_data/preview_column.py:11-162]():

- **Statistics:** Metrics like min, max, mean, median, NULL count are computed per column.
- **Charts:** Using Altair, histograms or bar charts are generated for a visual representation of column distributions.
- **Error Handling:** Missing dependencies (Altair) or invalid column names result in informative error messages rather than failures.

The data is sent back as a `DataColumnPreviewNotification` and rendered in the UI.

```mermaid
graph LR
    subgraph "Frontend UI (marimo/frontend/src/components/datasources/)"
        UI_PANEL["DataSources Component"]
        UI_TREE["CommandList Tree View"]
    end

    subgraph "State Management (Jotai)"
        ATOM_CONN["connectionsAtom"]
        ATOM_TABLES["datasetTablesAtom"]
        ATOM_VARS["variablesAtom"]
    end

    subgraph "Backend Logic (marimo/_data/)"
        GET_VARS["get_datasets_from_variables()"]
        GET_DB["get_databases_from_duckdb()"]
        MGR_TABLE["get_table_manager_or_none()"]
    end

    UI_PANEL --> UI_TREE
    UI_TREE --> ATOM_CONN
    UI_TREE --> ATOM_TABLES
    ATOM_TABLES --> ATOM_VARS
    ATOM_TABLES --> GET_VARS
    ATOM_CONN --> GET_DB
    GET_VARS --> MGR_TABLE
```

Sources: [frontend/src/components/datasources/datasources.tsx:117-141](), [marimo/_data/get_datasets.py:24-33, 158-193](), [marimo/_data/preview_column.py:11-162]()

## External Cloud Storage Browser

marimo supports browsing external cloud storage services (S3, Google Cloud Storage, Azure Blob Storage) via its Storage Inspector UI. Internally, this relies on:

- Backend adapters using `obstore` and `fsspec` abstractions [marimo/_data/_external_storage/storage.py:1-20]().
- Frontend React components (`StorageInspector`) that allow users to expand folders and browse files on demand, leveraging hooks like `useStorageEntries` that fetch directory contents lazily [frontend/src/components/storage/storage-inspector.tsx:60-160]().

Users can perform operations such as:

- Copying full file or directory paths.
- Downloading files.
- Generating Python snippets to interact with storage programmatically.

This facilitates querying external files with SQL (e.g., `SELECT * FROM 's3://bucket/file.parquet'`).

Sources: [marimo/_data/_external_storage/storage.py:1-20](), [frontend/src/components/storage/storage-inspector.tsx:60-160]()

## Reactive Dependency Graph Integration of SQL Cells

SQL cells in marimo are fully integrated with the reactive execution engine via:

### 1. Input Dependencies (References)

- The `SQLVisitor` component in marimo's AST analysis parses SQL queries to extract referenced table names.
- If a table name corresponds to a Python variable (such as a Pandas DataFrame), it is added as a reference (`ref`) dependency to the SQL cell.
- Thus, changes to that variable trigger re-execution of dependent SQL cells [marimo/_sql/sql.py:86-90]().

### 2. Output Definitions (Defs)

- SQL cells define output variables, typically `_df` or a user-named variable.
- This output variable is declared as a `def` for the cell.
- Other Python or SQL cells can depend on this variable, forming a reactive DAG edge linking SQL output to downstream cells [marimo/_sql/sql.py:199-202]().

### 3. Schema Update Detection

- Some SQL queries modify database schemas or data sources (e.g., `CREATE TABLE`, `ATTACH`).
- These are detected by the `has_updates_to_datasource` function which parses SQL statements for commands that change sources [marimo/_data/get_datasets.py:91-103]().
- This signal can trigger re-discovery for the Data Sources panel and data reloading to keep the UI consistent with the current database state.

### Summary Diagram: SQL Cells in Dependency Graph

```mermaid
graph TD
    subgraph "User Code"
        CELL_SQL["SQL Cell: mo.sql() Query"]
        CELL_PY_VAR["Python Variable (DataFrame)"]
        CELL_SQL_OUTPUT["_df Variable (SQL output)"]
    end

    subgraph "Dependency Analysis"
        SQLVisitor["SQLVisitor - parse SQL"]
    end

    CELL_SQL -->|defines| CELL_SQL_OUTPUT
    CELL_SQL -->|refs| CELL_PY_VAR
    SQLVisitor -->|extracts refs & defs| CELL_SQL

    CELL_PY_VAR -->|change triggers| CELL_SQL
    CELL_SQL_OUTPUT -->|used by| downstream_cells["Dependent downstream cells"]
```

Sources: [marimo/_sql/sql.py:80-107, 199-202](), [marimo/_sql/utils.py:52-64](), [marimo/_data/get_datasets.py:75-103]()

---

This layered architecture of reactive SQL integration, multiple backend support, dataset discovery, and cloud storage browsing makes marimo a versatile platform for interactive data exploration combining Python and SQL with reactive re-execution.

# Summary Table: SQL Engine Abstractions

| Engine Type | Code Entity | Description |
|-------------|-------------|-------------|
| DuckDB | `DuckDBEngine` ([_sql/engines/duckdb.py]) | Default in-memory SQL engine. Supports direct querying of Python dataframes. |
| SQLAlchemy | `SQLAlchemyEngine` ([_sql/engines/sqlalchemy.py]) | Integrates any SQL database with a SQLAlchemy dialect (Postgres, MySQL, SQLite). |
| Ibis | `IbisEngine` ([_sql/engines/ibis.py]) | Uses Ibis expression backends for SQL portability. |
| ClickHouse | `ClickhouseEmbedded` ([_sql/engines/clickhouse.py]) | Embedded ClickHouse engine support. |
| DBAPI 2.0 | `DBAPIEngine` ([_sql/engines/dbapi.py]) | Generic wrapper for PEP 249 compliant database connections. |

# Summary of Key Functions and Classes

| Name | Location | Role |
|-------|----------|------|
| `mo.sql()` | `marimo/_sql/sql.py:80-107` | Main SQL execution entry point, dispatches queries to engines |
| `DuckDBEngine` | `marimo/_sql/engines/duckdb.py:10-70` | Executes SQL queries via DuckDB connection |
| `SQLAlchemyEngine` | `marimo/_sql/engines/sqlalchemy.py:109-225` | SQLAlchemy-based engine with schema introspection |
| `get_datasets_from_variables()` | `marimo/_data/get_datasets.py:24-33` | Extract local variable-based datasets for Data Sources panel |
| `get_databases_from_duckdb()` | `marimo/_data/get_datasets.py:130-193` | DuckDB schema and table introspection |
| `PreviewDatasetColumnCommand` | `marimo/_data/preview_column.py:25` | Backend command for requesting column statistics and preview charts |
| `storageEntryKey()` | `frontend/src/components/storage/storage-inspector.tsx:106-112` | Compute stable keys for storage entries for UI rendering |

# References to Relevant Source Files

- SQL execution and engine abstractions:  
  - `marimo/_sql/sql.py` (80-188)  
  - `marimo/_sql/engines/duckdb.py` (10-70)  
  - `marimo/_sql/engines/sqlalchemy.py` (109-225)  
  - `marimo/_sql/engines/ibis.py`  
  - `marimo/_sql/engines/clickhouse.py`  
  - `marimo/_sql/engines/dbapi.py`  

- Dataset and schema discovery:  
  - `marimo/_data/get_datasets.py` (24-33, 130-193)  
  - `frontend/src/components/datasources/datasources.tsx` (117-141)  

- Column preview and statistics:  
  - `marimo/_data/preview_column.py` (11-162)  

- External storage browser:  
  - `marimo/_data/_external_storage/storage.py` (1-20)  
  - `frontend/src/components/storage/storage-inspector.tsx` (60-160)  

- SQL parsing and AST integration for dependencies:  
  - `marimo/_sql/sql.py` (80-107, 199-202)  
  - `marimo/_sql/utils.py` (52-64)  
  - `marimo/_data/get_datasets.py` (75-103)  

---

This page details marimo's SQL integration architecture and data sources management, providing a foundation for advanced reactive data querying and exploration workflows.

---

# Page: AI Integration

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marimo/_server/ai/config.py](marimo/_server/ai/config.py)
- [marimo/_server/ai/providers.py](marimo/_server/ai/providers.py)
- [marimo/_server/api/endpoints/ai.py](marimo/_server/api/endpoints/ai.py)
- [marimo/_server/models/completion.py](marimo/_server/models/completion.py)
- [tests/_server/ai/test_ai_config.py](tests/_server/ai/test_ai_config.py)
- [tests/_server/ai/test_providers.py](tests/_server/ai/test_providers.py)
- [tests/_server/api/endpoints/test_ai.py](tests/_server/api/endpoints/test_ai.py)

</details>



## Purpose and Scope

This document provides a high-level overview of marimo’s AI capabilities, which unify multiple large language model (LLM) providers through a common abstraction layer. marimo supports OpenAI, Anthropic, Google, Bedrock, custom providers, and more. Key features include interactive chat, code generation and refactoring, inline completions, agent-driven workflows, and AI-powered tool invocation. The architecture enables streaming responses using the Vercel AI SDK format and integrates AI processing seamlessly across backend and frontend layers.

This page is a parent overview linking to detailed child pages that cover providers and streaming (#5.1), chat interface and tools (#5.2), the MCP server (#5.3), and model metadata with AI configuration UI (#5.4).

---

## System Architecture

marimo’s AI integration system consists of several interconnected layers:

- **Configuration Layer**: Contains user and session AI configuration (`AiConfig`), normalized provider config (`AnyProviderConfig`), and model identification (`AiModelId`).
- **API Layer**: HTTP endpoints handle AI completion, chat, inline completions, tool invocation, and Model Context Protocol (MCP) status.
- **Provider Abstraction**: `PydanticProvider` is a generic abstract base class wrapping underlying AI providers (e.g., OpenAIProvider, AnthropicProvider).
- **Message Conversion**: Converts from marimo’s internal message format into provider-specific request formats supporting streaming.
- **Tool System**: Manages AI tools and their invocation across backend, frontend, and MCP tools.
- **Frontend Components**: React components that provide chat UI, AI completion editors, and inline completions integrated into notebook UI.

```mermaid
graph TB
    subgraph "Configuration Layer"
        AiConfig["AiConfig<br/>(from marimo.toml)"]
        AnyProviderConfig["AnyProviderConfig<br/>(Normalizes per-provider config)"]
        ModelId["AiModelId<br/>(provider:model)"]
    end
    
    subgraph "API Layer"
        CompletionEndpoint["/api/ai/completion<br/>ai_completion()"]
        ChatEndpoint["/api/ai/chat<br/>ai_chat()"]
        InlineEndpoint["/api/ai/inline_completion<br/>ai_inline_completion()"]
        ToolEndpoint["/api/ai/invoke_tool<br/>invoke_ai_tool()"]
        MCPStatus["/api/ai/mcp/status<br/>mcp_status()"]
    end
    
    subgraph "Provider Abstraction"
        Factory["get_completion_provider()"]
        BaseProvider["PydanticProvider[ProviderT]<br/>(Abstract Base)"]
        OpenAI["OpenAIProvider"]
        Anthropic["AnthropicProvider"]
        Google["GoogleProvider"]
        Bedrock["BedrockProvider"]
        Custom["CustomProvider"]
    end
    
    subgraph "Message Conversion"
        ConvertAI["convert_to_ai_sdk_messages()"]
        ConvertOpenAI["convert_to_openai_messages()"]
        ConvertAnthropic["convert_to_anthropic_messages()"]
        ConvertGoogle["convert_to_google_messages()"]
    end
    
    subgraph "Tool System"
        ToolManager["ToolManager<br/>get_tool_manager()"]
        ToolDefinition["ToolDefinition"]
        FormToolsets["form_toolsets()"]
        InvokeTool["invoke_ai_tool()"]
    end
    
    AiConfig --> AnyProviderConfig
    AnyProviderConfig --> Factory
    
    CompletionEndpoint --> Factory
    ChatEndpoint --> Factory
    InlineEndpoint --> Factory
    ToolEndpoint --> ToolManager
    
    Factory --> BaseProvider
    BaseProvider --> OpenAI
    BaseProvider --> Anthropic
    BaseProvider --> Google
    BaseProvider --> Bedrock
    BaseProvider --> Custom
    
    OpenAI --> ConvertOpenAI
    Anthropic --> ConvertAnthropic
    Google --> ConvertGoogle
    
    BaseProvider --> FormToolsets
    FormToolsets --> ToolDefinition
    ToolManager --> InvokeTool
    
    CompletionEndpoint -.streaming.-> ConvertAI
    ChatEndpoint -.streaming.-> ConvertAI
```

**Sources:** [marimo/_server/ai/providers.py:1-112](), [marimo/_server/api/endpoints/ai.py:110-222](), [marimo/_ai/_convert.py:10-190](), [marimo/_server/ai/tools/tool_manager.py:30-100]()

---

## Provider Abstraction Layer

marimo abstracts AI providers via a generic abstract base class `PydanticProvider[ProviderT]` that wraps different backend SDKs, allowing consistent interfaces for tasks like completions, chat, and creating agents.

### Provider Class Hierarchy

```mermaid
graph TB
    ABC["ABC + Generic[ProviderT]"]
    PydanticProvider["PydanticProvider[ProviderT]<br/>create_provider()<br/>create_model()<br/>create_agent()<br/>stream_completion()"]
    
    OpenAIProvider["OpenAIProvider<br/>PydanticProvider[PydanticOpenAI]"]
    
    AzureOpenAIProvider["AzureOpenAIProvider<br/>extends OpenAIProvider"]
    
    AnthropicProvider["AnthropicProvider<br/>PydanticProvider[PydanticAnthropic]"]
    
    GoogleProvider["GoogleProvider<br/>PydanticProvider[PydanticGoogle]"]
    
    BedrockProvider["BedrockProvider<br/>PydanticProvider[PydanticBedrock]"]
    
    CustomProvider["CustomProvider<br/>PydanticProvider[Provider[Any]]"]
    
    ABC --> PydanticProvider
    PydanticProvider --> OpenAIProvider
    PydanticProvider --> AnthropicProvider
    PydanticProvider --> GoogleProvider
    PydanticProvider --> BedrockProvider
    PydanticProvider --> CustomProvider
    
    OpenAIProvider --> AzureOpenAIProvider
```

Each provider subclass implements provider-specific message conversions and API calls while exposing a uniform interface.

**Sources:** [marimo/_server/ai/providers.py:130-210, 700-800]()

### Provider Factory and Model Selection

The function `get_completion_provider()` selects the appropriate provider based on the `AiModelId`. Model name prefixes or patterns dictate which provider is instantiated.

| Model Pattern       | Provider Class         |
|---------------------|-----------------------|
| `gpt-*`, `o1-*`     | `OpenAIProvider`      |
| `azure/*`           | `AzureOpenAIProvider` |
| `claude-*`          | `AnthropicProvider`   |
| `gemini-*`          | `GoogleProvider`      |
| `bedrock/*`         | `BedrockProvider`     |
| `<custom>/*`        | `CustomProvider`      |

**Sources:** [marimo/_server/ai/providers.py:700-799](), [marimo/_server/ai/ids.py:1-32]()

---

## Configuration System

AI integration configuration is layered and extensible:

- `AiConfig`: Holds AI-specific config within `marimo.toml`, including global parameters, model selections, and rules.
- `AnyProviderConfig`: Normalizes per-provider config such as API keys, base URLs, SSL verification, client certificates, headers, and available tool declarations.
- Secret resolution can extract values from environment variables or `.env` files.

### Configuration Structure Diagram

```mermaid
graph TB
    MarimoConfig["MarimoConfig"]
    AiConfig["AiConfig<br/>rules: str<br/>max_tokens: int<br/>models: AiModelConfig"]
    
    AiModelConfig["AiModelConfig<br/>chat_model: str<br/>edit_model: str"]
    
    ProviderConfigs["Provider Configs"]
    OpenAiConfig["open_ai: OpenAiConfig"]
    AnthropicConfig["anthropic: AnthropicConfig"]
    
    MarimoConfig --> AiConfig
    AiConfig --> AiModelConfig
    AiConfig --> ProviderConfigs
    ProviderConfigs --> OpenAiConfig
    ProviderConfigs --> AnthropicConfig
```

The config also supports various AI providers like Azure, Ollama, WandB, OpenRouter, and custom gateways, each handled in `AnyProviderConfig` with appropriate secret resolution and fallback.

**Sources:** [marimo/_server/ai/config.py:10-200](), [marimo/_server/api/endpoints/ai.py:94-109]()

---

## API Endpoints

marimo exposes AI capabilities via authenticated HTTP endpoints under `/api/ai/`:

| Endpoint                  | Handler Function         | Description                                  |
|---------------------------|--------------------------|----------------------------------------------|
| `/api/ai/completion`       | `ai_completion()`        | Code generation, insertion, and refactoring |
| `/api/ai/chat`             | `ai_chat()`              | Conversational AI chat interface             |
| `/api/ai/inline_completion`| `ai_inline_completion()` | Inline AI code completion                     |
| `/api/ai/invoke_tool`      | `invoke_ai_tool()`        | Invocation of AI tools                        |
| `/api/ai/mcp/status`       | `mcp_status()`           | Status reporting for MCP server               |

Each endpoint parses request payloads (such as `AiCompletionRequest`, `ChatRequest`), validates session and config, constructs system prompts, resolves provider and model, and streams responses through the provider.

**Sources:** [marimo/_server/api/endpoints/ai.py:110-357]()

---

## Message Conversion System

marimo internally represents chat and completion messages as generic `UIMessage` structures. However, distinct LLM providers expect different message formats in API requests:

- **OpenAI**: Transforms to OpenAI chat completion message format.
- **Anthropic**: Transforms to Claude-like message format.
- **Google**: Converts to Google's chat message format.
- **AI SDK**: Converts streaming data to Vercel AI SDK event streams with partial JSON updates suitable for frontend consumption.

Conversion functions ensure message compatibility for each provider while supporting streaming partial tokens, error fragments, and structured outputs.

---

## Tool Invocation System

marimo integrates an extensible AI tool system including:

- **Backend tools**: Python functions callable from AI requests.
- **Frontend tools**: React/TypeScript components invoked by AI agents.
- **MCP tools**: Notebook-exposed tools accessible over the Model Context Protocol.

The `ToolManager` manages registration and lookup of available tools described by `ToolDefinition` metadata. The AI agent's toolsets enable invocation within prompts or workflow agents.

```mermaid
graph TB
    subgraph "Tool Invocation"
        Agent["PydanticAI Agent"]
        Toolset["FunctionToolset"]
        ToolManager["ToolManager (get_tool_manager())"]
        
        BackendTools["Backend Tools"]
        FrontendTools["Frontend Tools"]
        MCPTools["MCP Tools"]
    end
    
    Agent --> Toolset
    Toolset --> ToolManager
    ToolManager --> BackendTools
    ToolManager --> FrontendTools
    ToolManager --> MCPTools
```

**Sources:** [marimo/_server/ai/tools/tool_manager.py:30-100](), [marimo/_ai/_pydantic_ai_utils.py:120-160]()

---

## System Prompt Construction

Special system prompts steer model behavior for notebook tasks:

- **Notebook cell refactor/insert prompts:** Used in code completions requesting detailed refactoring or insertion with support for custom lint rules.
- **Chat system prompts:** Provide context and persona for conversational AI workflows.
- **Inline completion prompts:** Employ Fill-In-Middle (FIM) tagging to insert code inline between prefix and suffix.

These prompts embed domain knowledge and conventions critical for notebook-aware AI assistance.

**Sources:** [marimo/_server/ai/prompts.py:20-60](), [marimo/_server/ai/prompts.py:100-150](), [marimo/_server/ai/prompts.py:220-260]()

---

## Frontend Integration

AI features are exposed in the notebook frontend via React components and hooks from `@ai-sdk/react` and custom marimo extensions:

| Component             | Description                                                             | Source File and Lines                         |
|-----------------------|-------------------------------------------------------------------------|----------------------------------------------|
| **ChatPanel**         | Chat interface managing message streaming, conversation state           | `frontend/src/components/chat/chat-panel.tsx:1-150` |
| **AiCompletionEditor**| AI-powered code editor supporting staged cells and refactoring view     | `frontend/src/components/editor/ai/ai-completion-editor.tsx:1-150` |
| **AddCellWithAI**     | UI for adding new AI-generated notebook cells with prompt & attachments | `frontend/src/components/editor/ai/add-cell-with-ai.tsx:1-215` |

These components interact with the backend AI API, render streamed partial responses, and manage integration into the reactive notebook state.

---

## Bridging Natural Language Space to Code Entity Space

This diagram illustrates how user input and system architecture bridge from natural language concepts to concrete code entities inside marimo:

```mermaid
graph LR
    NL["Natural Language Space"]
    ProviderFactory["get_completion_provider()"]
    PydanticProvider["PydanticProvider<br/>(ProviderT)"]
    APIEndpoints["API Endpoints<br/>(ai_completion, ai_chat, invoke_ai_tool)"]
    MessageConversion["Message Conversion System<br/>(convert_to_*_messages)"]
    ToolSystem["ToolManager & Tools"]
    FrontendUI["Frontend Components<br/>(ChatPanel, AiCompletionEditor)"]

    NL --> ProviderFactory
    ProviderFactory --> PydanticProvider
    PydanticProvider --> APIEndpoints
    APIEndpoints --> MessageConversion
    APIEndpoints --> ToolSystem
    APIEndpoints --> FrontendUI
```

This view shows natural language inputs entering provider selection, mapped to API endpoints that convert messages, invoke tools, and present AI-generated results in the UI.

---

## Summary

marimo’s AI integration platform features:

- **Unified provider abstraction** supporting multiple AI providers through `PydanticProvider` and a provider factory.
- **Extensible configuration** normalized via `AnyProviderConfig` with environment secret resolution.
- **Robust API endpoints** enabling completions, chat, inline editing, and AI tool invocation.
- **Flexible message conversion** for cross-provider compatibility and streaming support.
- **Agent and tool systems** for powerful extensions and interaction within notebooks.
- **Rich frontend UI integrations** delivering chat, code generation, and AI-assisted editing.
- **The Model Context Protocol (MCP)** allowing external AI clients to interface with notebook tools.

For detailed documentation, visit the specific child pages:

- [AI Providers and Streaming](#5.1)
- [Chat Interface, Agents, and Tool System](#5.2)
- [MCP Server](#5.3)
- [Model Metadata and AI Configuration UI](#5.4)

---

**Sources:**  
[marimo/_server/ai/providers.py:1-140, 700-800](),  
[marimo/_server/api/endpoints/ai.py:110-357](),  
[marimo/_server/ai/config.py:10-200](),  
[marimo/_ai/_convert.py:10-190](),  
[marimo/_server/ai/tools/tool_manager.py:30-100](),  
[marimo/_server/ai/prompts.py:20-60, 100-150, 220-260](),  
[frontend/src/components/chat/chat-panel.tsx:1-150](),  
[frontend/src/components/editor/ai/ai-completion-editor.tsx:1-150](),  
[frontend/src/components/editor/ai/add-cell-with-ai.tsx:1-215]()

---

# Page: AI Providers and Streaming

# AI Providers and Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [development_docs/adding_backend_and_mcp_tools.md](development_docs/adding_backend_and_mcp_tools.md)
- [docs/api/inputs/dates.md](docs/api/inputs/dates.md)
- [marimo/AGENTS.md](marimo/AGENTS.md)
- [marimo/_plugins/__init__.py](marimo/_plugins/__init__.py)
- [marimo/_plugins/ui/_impl/chat/__init__.py](marimo/_plugins/ui/_impl/chat/__init__.py)
- [marimo/_plugins/ui/_impl/dataframes/__init__.py](marimo/_plugins/ui/_impl/dataframes/__init__.py)
- [marimo/_server/ai/config.py](marimo/_server/ai/config.py)
- [marimo/_server/ai/prompts.py](marimo/_server/ai/prompts.py)
- [marimo/_server/ai/providers.py](marimo/_server/ai/providers.py)
- [marimo/_server/ai/skills/marimo-pair/SKILL.md](marimo/_server/ai/skills/marimo-pair/SKILL.md)
- [marimo/_server/ai/skills/marimo-pair/references/gotchas.md](marimo/_server/ai/skills/marimo-pair/references/gotchas.md)
- [marimo/_server/ai/skills/marimo-pair/references/notebook-improvements.md](marimo/_server/ai/skills/marimo-pair/references/notebook-improvements.md)
- [marimo/_server/ai/skills/marimo-pair/references/rich-representations.md](marimo/_server/ai/skills/marimo-pair/references/rich-representations.md)
- [marimo/_server/ai/skills/utils.py](marimo/_server/ai/skills/utils.py)
- [marimo/_server/api/endpoints/ai.py](marimo/_server/api/endpoints/ai.py)
- [marimo/_server/models/completion.py](marimo/_server/models/completion.py)
- [marimo/_utils/docs.py](marimo/_utils/docs.py)
- [tests/_server/ai/skills/test_skills_utils.py](tests/_server/ai/skills/test_skills_utils.py)
- [tests/_server/ai/snapshots/chat_system_prompts.txt](tests/_server/ai/snapshots/chat_system_prompts.txt)
- [tests/_server/ai/snapshots/system_prompts.txt](tests/_server/ai/snapshots/system_prompts.txt)
- [tests/_server/ai/test_ai_config.py](tests/_server/ai/test_ai_config.py)
- [tests/_server/ai/test_prompts.py](tests/_server/ai/test_prompts.py)
- [tests/_server/ai/test_providers.py](tests/_server/ai/test_providers.py)
- [tests/_server/api/endpoints/test_ai.py](tests/_server/api/endpoints/test_ai.py)
- [tests/_utils/snapshots/docstring_complex.md](tests/_utils/snapshots/docstring_complex.md)
- [tests/_utils/snapshots/docstring_one_liner.md](tests/_utils/snapshots/docstring_one_liner.md)
- [tests/_utils/snapshots/docstring_summary.md](tests/_utils/snapshots/docstring_summary.md)
- [tests/_utils/snapshots/docstring_summary.txt](tests/_utils/snapshots/docstring_summary.txt)
- [tests/_utils/test_docs.py](tests/_utils/test_docs.py)

</details>



This document describes the AI provider abstraction layer and streaming protocol implementation in marimo. It details how marimo interacts with multiple Large Language Model (LLM) providers—including OpenAI, Anthropic, Google, Bedrock, and OpenAI-compatible services—through a unified interface. It also covers message format conversion between marimo and different AI SDKs, streaming response handling, prompt construction strategies, AI skills integration, and AI configuration management.

For details on chat UI components, agent systems, and tool invocation, see [5.2](). For prompt system information, see `marimo/_server/ai/prompts.py`.

---

## Purpose and Scope

The system covered here enables marimo to:

- Support multiple AI providers via the `PydanticProvider` abstraction and factory pattern to instantiate the correct provider implementation using normalized configuration (`AnyProviderConfig`).
- Convert marimo internal UI message format (`UIMessage`) to and from various AI SDK message formats.
- Stream large completion responses incrementally using the AI SDK streaming protocol with support for partial updates, reasoning deltas, and structured tool call outputs.
- Construct system prompts enriched with notebook context and AI "skills".
- Manage AI provider configuration including API keys, base URLs, SSL and environment variable integration.

---

## Provider Architecture

### The `PydanticProvider` Abstraction

At the heart of the AI provider system is the `PydanticProvider` abstract base class defined in `marimo/_server/ai/providers.py`. It provides a unified API for AI providers and supports:

- Initialization with a model name and normalized provider config (`AnyProviderConfig`).
- Abstract methods to create the underlying provider client and AI model.
- Methods to create AI agents with tool and capability support.
- Streaming methods for structured completions and text completions.

The class is generic over the provider type (`ProviderT_co`) and ensures a consistent interface for different backends.

#### Class Overview

```mermaid
classDiagram
    class PydanticProvider {
      <<abstract>>
      +model: str
      +config: AnyProviderConfig
      +create_provider(config) ProviderT_co
      +create_model() Model
      +create_agent(name, max_tokens, tools, toolsets, extra_capabilities, enable_capabilities, system_prompt) Agent
      +stream_structured_completion(...)
      +stream_text(...)
    }

    class AnthropicProvider {
      +create_provider(config) PydanticAnthropicProvider
      +is_extended_thinking_model(model) bool
    }

    class GoogleProvider {
      +create_provider(config) PydanticGoogleProvider
    }

    class CompletionProvider {
      <<abstract>>
      +model: str
      +config: AnyProviderConfig
      +stream_completion(...)
      +as_stream_response(...)
    }

    class OpenAIProvider {
      +get_client(config) AsyncOpenAI
      +_is_reasoning_model(model) bool
    }

    class BedrockProvider {
      +get_bedrock_client(config) BedrockRuntime
    }

    PydanticProvider <|-- AnthropicProvider
    PydanticProvider <|-- GoogleProvider
    CompletionProvider <|-- OpenAIProvider
    OpenAIProvider <|-- BedrockProvider
```

- **AnthropicProvider** and **GoogleProvider** adapt the `pydantic-ai` clients via `PydanticProvider`.
- **OpenAIProvider** and **BedrockProvider** implement streaming and API calls directly with the respective SDK clients.
- Common streaming, agent creation, and model management logic is abstracted.

Sources: [marimo/_server/ai/providers.py:134-204, 317-614]().

---

### Provider Factory and Configuration Normalization

marimo manages AI provider configurations in a normalized form via the `AnyProviderConfig` dataclass (`marimo/_server/ai/config.py`). This class consolidates properties like API key, base URL, SSL options, headers, project IDs, and tool definitions across all types of providers.

Provider instances are then created through a factory function `get_completion_provider` which selects the appropriate provider class based on the model prefix (e.g., `"openai/"`, `"anthropic/"`, `"google/"`).

```mermaid
graph LR
  ConfigFactory["AnyProviderConfig.for_model(model, ai_config)"]
  ConfigFactory -->|anthropic/*| Anthropic["AnthropicProvider"]
  ConfigFactory -->|openai/*| OpenAI["OpenAIProvider"]
  ConfigFactory -->|google/*| Google["GoogleProvider"]
  ConfigFactory -->|bedrock/*| Bedrock["BedrockProvider"]
  ConfigFactory -->|azure/*| Azure["AzureOpenAIProvider"]
  ConfigFactory -->|ollama/*| Ollama["OpenAIProvider (Ollama)"]

  OpenAI --> AsyncOpenAI["openai.AsyncOpenAI Client"]
  Anthropic --> PydanticAnthropic["pydantic_ai.providers.anthropic.Provider"]
  Google --> PydanticGoogle["pydantic_ai.providers.google.Provider"]
  Bedrock --> BedrockRuntime["AWS Bedrock boto3 client"]
```

Environment variable overrides using the prefix `env:` are resolved during this configuration building, and missing environment variables raise errors immediately to prevent runtime issues.

This abstraction allows switching between providers transparently without changing request handling code.

Sources: [marimo/_server/ai/config.py:31-183](), [marimo/_server/ai/providers.py:1000-1145]().

---

### Pydantic AI Adapter for Vercel AI SDK Streaming

Providers based on the `pydantic-ai` library (e.g., Anthropic, Google) integrate via a streaming adapter (`pydantic_ai.ui.vercel_ai.VercelAIAdapter`). They run their agents asynchronously and translate partial results into server-sent events (SSE) following the AI SDK streaming protocol used by the frontend chat UI.

Sequence:

```mermaid
sequenceDiagram
    participant Endpoint as /api/ai/chat (marimo/_server/api/endpoints/ai.py)
    participant Provider as PydanticProvider (marimo/_server/ai/providers.py)
    participant VercelAdapter as pydantic_ai.ui.vercel_ai.VercelAIAdapter
    participant Agent as pydantic_ai.Agent

    Endpoint ->> Provider: stream_structured_completion(...)
    Provider ->> Provider: create_agent(...)
    Provider ->> VercelAdapter: run_stream(agent, run_input)
    VercelAdapter ->> Agent: agent.run_stream(...)
    Agent -->> VercelAdapter: Completion chunks / Tool call events
    VercelAdapter -->> Endpoint: StreamingResponse (SSE events)
```

This adapter abstracts complexity like partial tool call events, finish reasons, and structured outputs, providing a uniform streaming response for multiple backends.

Sources: [marimo/_server/ai/providers.py:165-200](), [marimo/_server/api/endpoints/ai.py:115-200]().

---

## Streaming Protocol

### AI SDK Stream Format and Chunk Types

marimo employs the Vercel AI SDK streaming protocol over Server-Sent Events (SSE). The backend sends chunked JSON events with typed message parts, enabling incremental UI updates.

| Chunk Type         | Format          | Description                                   |
|--------------------|-----------------|-----------------------------------------------|
| `text-delta`       | `0:"text"`      | Streaming textual content fragment               |
| `reasoning-delta`   | `0:"thinking"`  | Streaming reasoning or "thinking" output      |
| `tool-call-start`  | `9:{...}`       | Start of a tool call invocation                |
| `tool-call-delta`  | `a:{...}`       | Partial updates to tool call arguments         |
| `tool-call-end`    | `b:{...}`       | Completion of tool call, with results          |
| `error`            | `3:"message"`   | Error messages                                |

This fine-grained stream supports:

- Partial tool call argument accumulation.
- Streaming reasoning output, distinct from final text.
- Incremental updates for better frontend UX.

Sources: [marimo/_ai/_convert.py:400-475](), [marimo/_server/api/endpoints/ai.py:72-100]().

---

### Manual Stream Processing Pipeline for Non-Pydantic Providers

For providers like `OpenAIProvider` that do not use `pydantic-ai`, marimo manually processes the low-level SDK stream (e.g., `openai.AsyncOpenAI` chat stream) to format into the AI SDK SSE protocol.

```mermaid
graph TB
    subgraph ProviderOutput["Provider Stream (e.g. openai.AsyncOpenAI)"]
        CC["ChatCompletionChunk"]
    end

    subgraph BackendStream["marimo Backend (marimo/_server/ai/providers.py)"]
        Extract["extract_text(chunk)"]
        Track["ActiveToolCall tracking"]
        Format["format_stream()"]
    end

    CC --> Extract
    Extract --> Track
    Track --> Format
    Format --> SSE["AI SDK SSE Stream Events"]
    SSE --> Frontend["Frontend (useChat or @ai-sdk/react)"]
```

The process:

- **extract_text:** Extracts textual content or tool call parts from the chunk.
- **ActiveToolCall:** Tracks ongoing tool calls to accumulate partial arguments and results.
- **format_stream:** Formats and emits streaming SSE events representing text and structured outputs.

This pipeline aligns output from native SDKs to the single frontend streaming format.

Sources: [marimo/_server/ai/providers.py:433-614]().

---

## Message Conversion Between marimo UIMessage and SDK Formats

marimo uses an internal `UIMessage` format that is a structured dict with message `parts`, which can include text, files, or tool invocations. These messages need conversion to/from the backend AI SDK message formats.

- Located in `marimo/_ai/_convert.py`, with multiple conversion helpers.
- Handles media types (images, CSV files) and tool call encoding.
- Converts to OpenAI messages, Anthropic format, or Google Gemini messages depending on provider.

### OpenAI Conversion Highlights

- `TextPart` becomes OpenAI `text` role message parts.
- `FilePart`: images sent as `image_url`, other files embed text content.
- Tool invocation split into:
  - Assistant message with tool call metadata.
  - Tool role message with invocation results.

### Anthropic Conversion Highlights

- `ReasoningPart` maps to Anthropic's `thinking` message fragments.
- File content is base64 encoded for images or plain text otherwise.

### Google Conversion Highlights

- `ReasoningPart` marked with `thought: True` in message parts.
- Files sent as `inline_data` blobs.

This conversion ensures consistent application of features and streaming across heterogeneous provider SDKs.

Sources: [marimo/_ai/_convert.py:90-475]().

---

## Provider-Specific Features and Model Handling

### OpenAI Reasoning Models (o1, o3)

Certain OpenAI "reasoning" models identified by regex pattern (e.g. `gpt-4o`) are handled specially:

- Use `reasoning_effort` parameter instead of temperature.
- Different max token limits for completion.
- Convert system messages to user because some lack system role support.

These behaviors are encapsulated within `OpenAIProvider` for consistency.

### Anthropic Extended Thinking Models

Models like Claude 3.7+ enable extended "thinking" phase before textual output:

- Detected by `is_extended_thinking_model(model:str)` in `AnthropicProvider`.
- Allocate a token budget (`budget_tokens`) for thinking.
- Use `temperature=1.0` as required by the Anthropic API for extended thinking.

This allows complex reasoning processes handled transparently by the provider class.

Sources: [marimo/_server/ai/providers.py:1000-1145]().

---

## Prompt Construction and AI Skills

Prompt construction for AI completions uses functions in `marimo/_server/ai/prompts.py` to generate system prompts tailored for notebook and language contexts:

- Incorporates programming language hints (`python`, `sql`, `markdown`).
- Adjusts based on operation: new cell creation or insert mode.
- Supports multi-cell outputs with clear variable naming conventions.
- Injects user-customized rules and code context from notebook.
- Includes schema and variable descriptions for richer context.

Skills loaded from `marimo._server.ai.skills` extend or augment prompt templates with specialized reasoning or domain knowledge.

Example prompt construction snippet for refactor/insert operation:

```python
get_refactor_or_insert_notebook_cell_system_prompt(
    language="python",
    is_insert=False,
    support_multiple_cells=True,
    custom_rules="Always use type hints.",
    cell_code=None,
    selected_text=None,
    other_cell_codes=None,
    context=AiCompletionContext(...)
)
```

The system prompts guide AI towards generating valid code cell content consistent with marimo's reactive notebook semantics.

Sources: [marimo/_server/ai/prompts.py:90-154]().

---

## AI Configuration Management

AI provider configuration is represented by the `AiConfig` and normalized to `AnyProviderConfig`, handling:

- API keys, base URLs for each provider.
- SSL settings, certificate paths, extra headers.
- Tool definitions to be passed to agents.
- Support for environment variable substitution in keys and base URLs, using prefix `env:`. Missing env keys generate explicit HTTP 400 errors.
- Default fallbacks for providers like GitHub Copilot, Ollama, OpenRouter, and Weights & Biases—enabling smooth user setup.
- Provider-specific config loaders `AnyProviderConfig.for_openai()`, `.for_azure()`, `.for_custom_provider()`, etc.

Configuration is retrieved from marimo's config system on each request and validated before use.

```mermaid
graph LR
  MarimoConfig["MarimoConfig (user settings)"] -.->|AiConfig section| AiConfig["AiConfig (AI user config)"]
  AiConfig --> AnyProviderConfig["AnyProviderConfig (normalized config)"]
  AnyProviderConfig --> ProviderFactory["get_completion_provider() Factory"]
  ProviderFactory --> SpecificProvider["Specific PydanticProvider instance"]
```

This mechanism centralizes managing multiple APIs and ensures robustness and security.

Sources: [marimo/_server/ai/config.py:30-180](), [marimo/_server/api/endpoints/ai.py:94-110]().

---

## Summary Diagram: Natural Language Systems to Code Entities

This diagram bridges natural language AI systems involved in AI provider handling to relevant core code entities in marimo's backend:

```mermaid
graph TD
    NL_System["Natural Language AI Systems"] -->|Uses| AI_Providers["PydanticProvider & CompletionProvider (marimo/_server/ai/providers.py)"]
    AI_Providers -->|Implements Streaming| Streaming["StreamingResponse via AI SDK events"]
    AI_Providers -->|Create Agents| Agents["pydantic_ai.Agent instances"]
    Streaming -->|Supports| Protocol["AI SDK Streaming Protocol (SSE marimo/_ai/_convert.py)"]
    
    Config["AI Config (AiConfig, AnyProviderConfig) marimo/_server/ai/config.py"] -->|Factory| AI_Providers
    Prompt["Prompt Construction (marimo/_server/ai/prompts.py)"] -->|Input to| AI_Providers
    Endpoint["API Endpoints (marimo/_server/api/endpoints/ai.py)"] -->|Calls| AI_Providers
    Endpoint -->|Uses| Config
    Endpoint -->|Returns| Streaming
    
    subgraph "Backend AI System"
        AI_Providers
        Streaming
        Agents
        Config
        Prompt
    end

    subgraph "Frontend Interface"
        SSE_Client["AI SDK Streaming Client Frontend (useChat, @ai-sdk/react)"]
        SSE_Client --> Streaming
    end
```

---

## Summary Diagram: Provider Factory to Provider Implementations

```mermaid
graph LR
    UserConfig["User AI Config (AiConfig)"] --> AnyConfig["AnyProviderConfig.for_model()"]
    
    AnyConfig -->|prefix 'openai/'| OpenAIProv["OpenAIProvider"]
    AnyConfig -->|prefix 'anthropic/'| AnthropicProv["AnthropicProvider"]
    AnyConfig -->|prefix 'google/'| GoogleProv["GoogleProvider"]
    AnyConfig -->|prefix 'bedrock/'| BedrockProv["BedrockProvider"]
    AnyConfig -->|prefix 'azure/'| AzureProv["AzureOpenAIProvider"]
    AnyConfig -->|prefix 'ollama/'| OllamaProv["OpenAIProvider (Ollama)"]

    OpenAIProv --> AsyncOpenAI["openai.AsyncOpenAI client"]
    AnthropicProv --> PydanticAnthropic["pydantic_ai.providers.anthropic.Provider"]
    GoogleProv --> PydanticGoogle["pydantic_ai.providers.google.Provider"]
    BedrockProv --> BedrockClient["AWS Bedrock boto3 client"]

    AnyConfig -.-> CustomProv["CustomProvider (supports any openai-compatible API)"]
```

---

# References

- `marimo/_server/ai/providers.py` [lines 1-209, 317-614, 625-1000, 1617-1735]()
- `marimo/_server/api/endpoints/ai.py` [lines 70-225]()
- `marimo/_ai/_convert.py` [lines 96-475, 518-630]()
- `marimo/_server/ai/config.py` [lines 31-180]()
- `marimo/_server/ai/prompts.py` [lines 90-154]()
- `docs/guides/configuration/llm_providers.md` [full]()
- Tests for provider and config integrity: `tests/_server/ai/test_providers.py` [partial](), `tests/_server/api/endpoints/test_ai.py` [partial]()

This page is a leaf node and does not have child pages. For further learning, see adjacent AI pages in the documentation.

---

# Page: Chat Interface, Agents, and Tool System

# Chat Interface, Agents, and Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/docs-mcp-server.mp4](docs/_static/docs-mcp-server.mp4)
- [docs/guides/editor_features/agents.md](docs/guides/editor_features/agents.md)
- [docs/guides/editor_features/ai_completion.md](docs/guides/editor_features/ai_completion.md)
- [docs/guides/editor_features/mcp.md](docs/guides/editor_features/mcp.md)
- [docs/guides/editor_features/tools.md](docs/guides/editor_features/tools.md)
- [examples/ai/chat/pydantic-ai-chat.py](examples/ai/chat/pydantic-ai-chat.py)
- [frontend/src/__tests__/chat-utils.test.ts](frontend/src/__tests__/chat-utils.test.ts)
- [frontend/src/__tests__/fixtures/pair-preview.ts](frontend/src/__tests__/fixtures/pair-preview.ts)
- [frontend/src/__tests__/mount.test.ts](frontend/src/__tests__/mount.test.ts)
- [frontend/src/components/chat/acp/__tests__/agent-panel-initialization.test.tsx](frontend/src/components/chat/acp/__tests__/agent-panel-initialization.test.tsx)
- [frontend/src/components/chat/acp/__tests__/agent-panel.test.tsx](frontend/src/components/chat/acp/__tests__/agent-panel.test.tsx)
- [frontend/src/components/chat/acp/__tests__/state.test.ts](frontend/src/components/chat/acp/__tests__/state.test.ts)
- [frontend/src/components/chat/acp/agent-docs.tsx](frontend/src/components/chat/acp/agent-docs.tsx)
- [frontend/src/components/chat/acp/agent-panel.tsx](frontend/src/components/chat/acp/agent-panel.tsx)
- [frontend/src/components/chat/acp/agent-selector.tsx](frontend/src/components/chat/acp/agent-selector.tsx)
- [frontend/src/components/chat/acp/blocks.tsx](frontend/src/components/chat/acp/blocks.tsx)
- [frontend/src/components/chat/acp/model-selector.tsx](frontend/src/components/chat/acp/model-selector.tsx)
- [frontend/src/components/chat/acp/state.ts](frontend/src/components/chat/acp/state.ts)
- [frontend/src/components/chat/acp/thread.tsx](frontend/src/components/chat/acp/thread.tsx)
- [frontend/src/components/chat/acp/types.ts](frontend/src/components/chat/acp/types.ts)
- [frontend/src/components/chat/chat-panel.tsx](frontend/src/components/chat/chat-panel.tsx)
- [frontend/src/components/chat/chat-utils.ts](frontend/src/components/chat/chat-utils.ts)
- [frontend/src/components/editor/actions/__tests__/pair-with-agent-commands.test.ts](frontend/src/components/editor/actions/__tests__/pair-with-agent-commands.test.ts)
- [frontend/src/components/editor/actions/__tests__/pair-with-agent-modal.test.tsx](frontend/src/components/editor/actions/__tests__/pair-with-agent-modal.test.tsx)
- [frontend/src/components/editor/actions/pair-with-agent-commands.ts](frontend/src/components/editor/actions/pair-with-agent-commands.ts)
- [frontend/src/components/editor/actions/pair-with-agent-modal.tsx](frontend/src/components/editor/actions/pair-with-agent-modal.tsx)
- [frontend/src/components/editor/ai/add-cell-with-ai.tsx](frontend/src/components/editor/ai/add-cell-with-ai.tsx)
- [frontend/src/components/editor/ai/ai-completion-editor.tsx](frontend/src/components/editor/ai/ai-completion-editor.tsx)
- [frontend/src/components/terminal/__tests__/state.test.ts](frontend/src/components/terminal/__tests__/state.test.ts)
- [frontend/src/components/terminal/state.ts](frontend/src/components/terminal/state.ts)
- [frontend/src/core/ai/chat-utils.ts](frontend/src/core/ai/chat-utils.ts)
- [frontend/src/core/ai/state.ts](frontend/src/core/ai/state.ts)
- [frontend/src/core/config/pair.ts](frontend/src/core/config/pair.ts)
- [frontend/src/mount.tsx](frontend/src/mount.tsx)
- [frontend/src/plugins/impl/chat/ChatPlugin.tsx](frontend/src/plugins/impl/chat/ChatPlugin.tsx)
- [frontend/src/plugins/impl/chat/chat-ui.tsx](frontend/src/plugins/impl/chat/chat-ui.tsx)
- [frontend/src/plugins/impl/chat/types.ts](frontend/src/plugins/impl/chat/types.ts)
- [marimo/_ai/_convert.py](marimo/_ai/_convert.py)
- [marimo/_ai/_tools/tools/dependency_graph.py](marimo/_ai/_tools/tools/dependency_graph.py)
- [marimo/_ai/_types.py](marimo/_ai/_types.py)
- [marimo/_ai/llm/_impl.py](marimo/_ai/llm/_impl.py)
- [marimo/_cli/pair/commands.py](marimo/_cli/pair/commands.py)
- [marimo/_cli/pair/prompt.json](marimo/_cli/pair/prompt.json)
- [marimo/_cli/pair/prompts.py](marimo/_cli/pair/prompts.py)
- [marimo/_plugins/ui/_impl/chat/chat.py](marimo/_plugins/ui/_impl/chat/chat.py)
- [marimo/_plugins/ui/_impl/chat/utils.py](marimo/_plugins/ui/_impl/chat/utils.py)
- [marimo/_smoke_tests/ai/chat-variations.py](marimo/_smoke_tests/ai/chat-variations.py)
- [marimo/_smoke_tests/chat/chatbot.py](marimo/_smoke_tests/chat/chatbot.py)
- [marimo/_templates.py](marimo/_templates.py)
- [marimo/_utils/dataclass_to_openapi.py](marimo/_utils/dataclass_to_openapi.py)
- [marimo/_utils/msgspec_basestruct.py](marimo/_utils/msgspec_basestruct.py)
- [marimo/_utils/parse_dataclass.py](marimo/_utils/parse_dataclass.py)
- [packages/llm-info/icons/cursor.svg](packages/llm-info/icons/cursor.svg)
- [packages/llm-info/icons/opencode-logo-light.svg](packages/llm-info/icons/opencode-logo-light.svg)
- [tests/_ai/llm/test_impl.py](tests/_ai/llm/test_impl.py)
- [tests/_ai/test_ai_types.py](tests/_ai/test_ai_types.py)
- [tests/_ai/test_chat_convert.py](tests/_ai/test_chat_convert.py)
- [tests/_ai/tools/tools/test_dependency_graph.py](tests/_ai/tools/tools/test_dependency_graph.py)
- [tests/_cli/test_cli_pair.py](tests/_cli/test_cli_pair.py)
- [tests/_plugins/ui/_impl/chat/test_chat.py](tests/_plugins/ui/_impl/chat/test_chat.py)
- [tests/_plugins/ui/_impl/chat/test_chat_delta_streaming.py](tests/_plugins/ui/_impl/chat/test_chat_delta_streaming.py)
- [tests/_server/templates/test_templates_api.py](tests/_server/templates/test_templates_api.py)
- [tests/_utils/test_dataclass_to_openapi.py](tests/_utils/test_dataclass_to_openapi.py)
- [tests/_utils/test_msgspec_basestruct.py](tests/_utils/test_msgspec_basestruct.py)
- [tests/_utils/test_parse_dataclass.py](tests/_utils/test_parse_dataclass.py)

</details>



This section provides a detailed technical overview of marimo's AI integration, focusing on the chat UI components, the `mo.ui.chat` plugin, the AI completion editor and staged cells, the ACP agent panel, the tool invocation architecture spanning backend, frontend, and MCP tools, and how AI-generated code is integrated within the notebook environment.

---

## 1. Chat UI Components and mo.ui.chat Plugin

### 1.1 Overview

The core chat interface in marimo is implemented as a UI plugin called `mo.ui.chat`. This plugin provides a reactive chatbot UI Element that supports synchronous, asynchronous, and streaming AI model calls. It handles complex response formats, including multi-part text, reasoning streams, tool call invocation, and file attachments.

---

### 1.2 Implementation Details

- **Backend Chat UI Plugin Class: `chat`**

  The `chat` class, defined in `marimo/_plugins/ui/_impl/chat/chat.py` (lines 72-199), is the main backend UIElement implementing the chat interface. It:

  - Takes an AI model function which processes a list of `ChatMessage` objects and a configuration object, and returns a response synchronously, asynchronously, or as an async generator for streaming.
  - Manages chat history state within `_chat_history`.
  - Handles streaming message dispatch to the frontend, including text deltas and reasoning chunks.
  - Supports user cancellation of in-flight requests.
  - Integrates tool invocation messages (`ToolInvocationPart`) allowing the AI to request notebook tools.
  - Supports file attachments within chat messages.
  - Automatically serializes and deserializes streamed response chunks for frontend consumption.

- The plugin defines data classes such as `SendMessageRequest`, `DeleteChatMessageRequest`, and `CancelPromptRequest` to represent client requests.

- The `_send_prompt` coroutine method routes the message to the model function, handles different response types (sync, async, generator), and streams chunks to the UI.

- Streaming uses Python async generators to yield partial data updates, allowing real-time UI progress.

- The plugin emits custom chunk types to support advanced chat UI features like reasoning start/end, tool calls, and finish reasons.

- Detailed usage examples show how to wrap various AI models and integrate with the plugin, including via the built-in Pydantic AI wrapper with streaming support.

---

### 1.3 Frontend Chat UI React Component

- The main React component rendering the chat UI is `Chatbot` found in `frontend/src/plugins/impl/chat/chat-ui.tsx` (lines 141-207).

- Features include:

  - Rendering the conversation as a list of UI messages, including user, assistant, and tool-generated messages.
  - Supporting streaming partial message updates with chunked rendering.
  - Managing message input with a rich toolbar (file attachments, add context, send button).
  - Handling message editing, tool call approval, and cancellation.
  - Integrating with AI configuration UI for model selection and parameters.
  - Popovers for chat history and capabilities.
  - Scroll-to-bottom management.

- It consumes the backend streamed messages and unpacks tool invocation prompts for user approval.

- Utilities handle safe validation of UI messages, converting message parts (text, files), detecting tool invocation status, and managing message queue for tool calls.

---

### Diagram: Chat Interface Data Flow and Components

```mermaid
flowchart TB
  subgraph Backend
    direction TB
    ChatPlugin[mo.plugins.ui.chat (class chat)]
    ChatModel[AI Model Function<br/>(sync/async/generator)]
    ChatHistory[(Chat History State)]
    ChatPlugin --> ChatModel
    ChatModel --> ChatPlugin
    ChatPlugin --> ChatHistory
  end

  subgraph Frontend
    direction TB
    ChatbotReact["Chatbot React Component<br/>(chat-ui.tsx)"]
    MessageQueue[(UI Message Queue)]
    ChatDisplay["Chat Display Renderer"]
    Toolbar["Chat Toolbar & Input"]
    ChatbotReact --> MessageQueue
    MessageQueue --> ChatDisplay
    Toolbar --> ChatbotReact
  end

  ChatPlugin --streamed messages--> ChatbotReact
  ChatbotReact --send message--> ChatPlugin
```

**Sources:**  
`marimo/_plugins/ui/_impl/chat/chat.py:72-199`  
`frontend/src/plugins/impl/chat/chat-ui.tsx:141-207`  

---

## 2. AI Completion Editor and Staged Cells

### 2.1 AI Completion Editor UI

The AI completion editor is a specialized React component providing inline AI-powered code completions above notebook cells using a side-by-side merge editor. It shows:

- Original cell code (left panel).
- AI-generated completion code (right panel) streamed progressively.

Users can accept or reject completions and run updated code directly from the UI.

Key implementation points:

- Uses `react-codemirror-merge` for displaying diff views ([frontend/src/components/editor/ai/ai-completion-editor.tsx:85-212]()).
- Uses the `useChat` hook from `@ai-sdk/react` to send AI completion requests and stream incremental code snippets.
- Supports configuration options including whether to include other cells' code for context.
- Displays loading progress, errors, and completion text interactively.
- Tracks staged cell changes via the `useStagedAICell` hook, which holds AI-generated cell edits before committing to the main notebook code.

---

### 2.2 Staged Cells for Incremental Code Generation

- Staged cells represent proposed AI-generated cell edits that are not immediately applied but batched for review.
- Managed in the frontend state under `frontend/src/core/ai/staged-cells.ts`.
- Actions provided allow accepting, rejecting, or discarding staged cells.
- This staging mechanism preserves notebook consistency by requiring user approval before code modification.
- The AI completion editor monitors staged cell state and updates its UI accordingly, allowing smooth user workflows.

---

## 3. ACP Agent Panel

The ACP (Agent Client Protocol) Agent Panel provides an interface to connect and interact with external AI agents via ACP.

Implementation overview:

- React component `AgentPanel` in `frontend/src/components/chat/acp/agent-panel.tsx` (lines 1-216) manages:

  - Selecting an external agent.
  - Managing WebSocket connection state.
  - Handling permission requests and user approval via UI.
  - Showing session tabs and managing multiple agent conversations.
  - Threaded message display and input.
  - Support for adding context, attaching files, and sending messages.

- Integrates with the ACP client (`use-acp`) for JSON-RPC communication.

- Provides UI controls for connection, disconnection, and restarting agent sessions.

---

## 4. Tool Invocation Architecture

Marimo provides an extensible system to enable AI model agents to invoke notebook tools during chat interaction, enabling powerful notebook manipulation and context extraction.

---

### 4.1 Backend Tool Integration

- Tool calls are represented by `ToolInvocationPart` objects defined in `marimo/_ai/_types.py`.

- The backend converts chat messages containing these tool parts into OpenAI-compatible function call messages, managing tool call IDs, names, and input arguments ([marimo/_ai/_convert.py:55-179]()).

- The backend registers tools that can be called by the chat model, executes them, and returns their output serialized into chat messages.

---

### 4.2 Frontend Tool Handling

- The frontend chat UI intercepts tool invocation messages and manages their lifecycle through approval prompts or automatic execution.

- The frontend tool registry (`FRONTEND_TOOL_REGISTRY` in `frontend/src/core/ai/tools/registry.ts`) maps tool identifiers to implementations available in the UI.

- The chat component (`frontend/src/components/chat/chat-panel.tsx`) monitors for pending tool calls and prompts the user for approval or acts automatically based on the conversation state.

- Tool results are rendered inline, and tool calls can chain with reasoning messages and subsequent tool calls.

---

### 4.3 MCP (Model Context Protocol) Tools

- Marimo's MCP server exposes notebook tools via a JSON-RPC service in the `marimo/_mcp/` directory.

- This server bridges notebook internals with external AI clients, enabling integration with external LLM-based agents that can query and manipulate notebook state.

- Custom backend or MCP tools can be registered to expand AI agent capabilities.

---

### Diagram: Natural Language to Code Entity Mapping in Tool System

```mermaid
flowchart LR
  subgraph "AI Model Layer"
    A["AI Natural Language Query"]
    B["ChatMessage with ToolInvocationPart"]
    C["Structured Tool Call Data"]
  end

  subgraph "Backend Tool Layer"
    D["ToolInvocationPart Class\n(marimo._ai._types.ToolInvocationPart)"]
    E["Tool Handlers / Executors"]
    F["Tool Results"]
  end

  subgraph "Frontend Layer"
    G["Chat UI Tool Handling\n(chat-panel.tsx, chat-utils.ts)"]
    H["Frontend Tool Registry\n(FRONTEND_TOOL_REGISTRY)"]
    I["UI Tool Approval & Rendering"]
  end

  subgraph "MCP Server Layer"
    J["MCP JSON-RPC Tool Server\n(marimo/_mcp/)"]
    K["External Client AI Agents"]
  end

  A --> B --> C
  C --> D --> E --> F
  F --> G --> I
  G --> H
  K --> J --> E
```

---

## 5. Integration of AI-Generated Code Into Notebook

- AI-generated code completions from chat or completion editors are integrated via staged cells.

- The frontend state (`frontend/src/core/ai/staged-cells.ts`) manages this transient editing state, enabling review and acceptance of AI code before mutating the notebook.

- The `AiCompletionEditor` React component ([frontend/src/components/editor/ai/ai-completion-editor.tsx]) offers UI to inspect the original vs AI-generated code side-by-side, and merge changes.

- Acceptance commits the modified code cell back to the main notebook state and optionally runs the cell.

- This mechanism ensures controlled, user-approved integration of AI-assisted code into the reactive notebook environment.

---

## Summary

- `mo.ui.chat` is a comprehensive backend chat UIElement supporting synchronous, async, and streaming AI models, with tool invocation and attachment capabilities.

- The frontend React chat UI (`Chatbot`) manages full-featured chat interaction including streaming responses, tool invocation approval, attachments, and message editing.

- AI completion editors provide incremental code completion inline with staged cell workflows to allow user review and acceptance.

- ACP agent panels support external AI agents via standardized JSON-RPC sessions for versatile agent integration.

- The tool invocation architecture spans backend, frontend, and MCP layers, enabling rich AI tooling and notebook manipulation.

- The staged cell system ensures safe, user-controlled integration of AI-generated code changes into notebooks.

---

# Technical References

| Concept                     | Relevant Files/Lines                                           |
|----------------------------|----------------------------------------------------------------|
| Chat UI Backend             | `marimo/_plugins/ui/_impl/chat/chat.py:72-199`                |
| Frontend Chat UI            | `frontend/src/plugins/impl/chat/chat-ui.tsx:141-207`          |
| AI Completion Editor        | `frontend/src/components/editor/ai/ai-completion-editor.tsx:85-212` |
| Add Cell with AI & Staged   | `frontend/src/components/editor/ai/add-cell-with-ai.tsx:90-215`|
| ACP Agent Panel             | `frontend/src/components/chat/acp/agent-panel.tsx:1-216`       |
| Tool Invocation Conversion  | `marimo/_ai/_convert.py:55-179`                               |
| Frontend Tool Handling      | `frontend/src/components/chat/chat-utils.ts`                   |
| Tool Registry & Dispatch    | `frontend/src/core/ai/tools/registry.ts`                       |
| Staged AI Cell State        | `frontend/src/core/ai/staged-cells.ts`                         |
| MCP Server Tools            | `marimo/_mcp/`                                                |

---

# Mermaid Diagram: Chat Interface Class and Function Mapping

```mermaid
classDiagram
  class chat {
    <<UIElement>>
    - _model: Callable[[List[ChatMessage], ChatModelConfig], Any]
    - _chat_history: List[ChatMessage]
    - _send_prompt(request: SendMessageRequest) coroutine
    + _send_message(message: dict)
  }

  class ChatMessage {
    +role: str
    +content: str
    +parts: List[ChatPart]
  }

  class SendMessageRequest {
    +messages: List[ChatMessage]
    +config: ChatModelConfig
    +request_id: Optional[str]
  }

  chat "1" --> "*" ChatMessage : manages
  chat "1" --> "1" SendMessageRequest : sends

  class useChat {
    +sendMessage()
    +stop()
    +status
  }

  useChat <.. ChatbotReact : used by

  class AiCompletionEditor {
    +acceptChange()
    +declineChange()
    +complete(prompt: str)
  }

  AiCompletionEditor --> useChat : calls

  chat <.. BackendAIModel : invokes
```

---

This completes the detailed technical documentation for the marimo Chat Interface, Agents, and Tool System.

# End of Document

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/docs-mcp-server.mp4](docs/_static/docs-mcp-server.mp4)
- [docs/guides/editor_features/ai_completion.md](docs/guides/editor_features/ai_completion.md)
- [docs/guides/editor_features/mcp.md](docs/guides/editor_features/mcp.md)
- [docs/guides/editor_features/tools.md](docs/guides/editor_features/tools.md)
- [marimo/_ai/_tools/tools/dependency_graph.py](marimo/_ai/_tools/tools/dependency_graph.py)
- [marimo/_code_mode/_context.py](marimo/_code_mode/_context.py)
- [marimo/_code_mode/screenshot.py](marimo/_code_mode/screenshot.py)
- [marimo/_code_mode/screenshot_meta.py](marimo/_code_mode/screenshot_meta.py)
- [marimo/_mcp/code_server/main.py](marimo/_mcp/code_server/main.py)
- [marimo/_messaging/notebook/outputs.py](marimo/_messaging/notebook/outputs.py)
- [marimo/_server/api/endpoints/execution.py](marimo/_server/api/endpoints/execution.py)
- [marimo/_server/scratchpad.py](marimo/_server/scratchpad.py)
- [marimo/_utils/dataclass_to_openapi.py](marimo/_utils/dataclass_to_openapi.py)
- [marimo/_utils/msgspec_basestruct.py](marimo/_utils/msgspec_basestruct.py)
- [marimo/_utils/parse_dataclass.py](marimo/_utils/parse_dataclass.py)
- [tests/_ai/tools/tools/test_dependency_graph.py](tests/_ai/tools/tools/test_dependency_graph.py)
- [tests/_code_mode/test_cells_view.py](tests/_code_mode/test_cells_view.py)
- [tests/_code_mode/test_code_mode_context.py](tests/_code_mode/test_code_mode_context.py)
- [tests/_code_mode/test_screenshot.py](tests/_code_mode/test_screenshot.py)
- [tests/_code_mode/test_screenshot_integration.py](tests/_code_mode/test_screenshot_integration.py)
- [tests/_server/api/endpoints/test_execution.py](tests/_server/api/endpoints/test_execution.py)
- [tests/_server/test_scratchpad.py](tests/_server/test_scratchpad.py)
- [tests/_utils/test_dataclass_to_openapi.py](tests/_utils/test_dataclass_to_openapi.py)
- [tests/_utils/test_msgspec_basestruct.py](tests/_utils/test_msgspec_basestruct.py)
- [tests/_utils/test_parse_dataclass.py](tests/_utils/test_parse_dataclass.py)

</details>



The Model Context Protocol (MCP) server in marimo exposes notebook tools to external AI clients, enabling rich interaction via a standardized protocol. This server allows AI agents (e.g., Claude Desktop) and other external clients to query, manipulate, and execute notebook content programmatically, closely integrating AI capabilities with the marimo reactive notebook environment.

This page documents the implementation of the marimo MCP server located in `marimo/_mcp/`, focusing on how it exposes notebook tools, the tool registration system, the code server component, and instructions on adding new backend/MCP tools.

---

## Overview and Purpose

The MCP server in marimo is designed to:

- **Expose Notebook Tools**: It provides remote access to marimo notebook features including querying cell content, executing arbitrary Python code snippets within an isolated scratchpad environment, listing active sessions, and retrieving notebook metadata.
- **Enable AI Integration**: External AI clients, such as language model agents, can interact programmatically with the current marimo notebook session state using a unified interface.
- **Support Bi-directional Tool Usage**: marimo can serve both as a host exposing tools through MCP, and as a client consuming external MCP tools.

This makes marimo an ideal platform for powerful AI-native notebook workflows, enabling external AI actors to interact with and control notebooks through well-defined APIs.

The MCP server runs as a lightweight HTTP + streaming server, mounted under the `/mcp` route, exposing MCP tools with full access to marimo's kernel and session manager state.

---

## Tool Registration System

marimo employs a structured tool registration and execution mechanism to manage the MCP-exposed tools as well as those used internally by AI providers.

### Core Classes and Interfaces

| Class / Entity    | Description                                                                               | Source File                                                  |
|-------------------|-------------------------------------------------------------------------------------------|--------------------------------------------------------------|
| `ToolBase`        | Abstract base class for MCP tools; defines interface for tool execution and metadata.    | `marimo/_server/ai/tools/types.py`                           |
| `ToolDefinition`  | Typed dict representing a tool's JSON schema — includes name, description, and params.  | `marimo/_server/ai/tools/types.py`                           |
| `ToolContext`     | Provides notebook session, kernel, and internal app state to tools for execution context.| `marimo/_server/ai/tools/types.py`                           |
| `ToolManager`     | Manages tool registration, discovery, and invocation. Provides API to list and call tools.| `marimo/_server/ai/tools/tool_manager.py`                   |

The singleton `ToolManager` instance (retrieved by `get_tool_manager()`) is the central registry managing all registered tools. Tools must implement the asynchronous `execute()` method to define their logic.

---

### Data Flow: From Natural Language to Tool Execution

The following Mermaid diagram illustrates how a natural language prompt from the frontend ultimately executes backend MCP tools:

```mermaid
graph TD
    subgraph "Natural Language Space (Frontend)"
        ChatUI["frontend/src/components/chat/chat-panel.tsx"]
        UserPrompt["User input prompt (e.g., 'List variables')"]
    end

    subgraph "marimo AI Server Interface"
        API["marimo/_server/api/endpoints/ai.py"]
        PydanticProvider["marimo/_server/ai/providers.py"]
        ToolManager["marimo/_server/ai/tools/tool_manager.py"]
    end

    subgraph "Code Entity Space (Backend)"
        ToolBase["marimo/_server/ai/tools/types.py:ToolBase"]
        Kernel["marimo/_runtime/kernel.py:Kernel"]
        Session["marimo/_session/session.py:Session"]
    end

    ChatUI -- POST /api/ai/chat --> API
    API -->|stream_completion()| PydanticProvider
    PydanticProvider -->|creates agent with available tools| ToolManager
    ToolManager -->|calls execute(name, args)| ToolBase
    ToolBase -->|interacts with| Kernel
    Kernel -->|returns results| ToolBase
    ToolBase -->|returns ToolCallResult| PydanticProvider
    PydanticProvider -->|StreamingResponse| ChatUI
```

This flow enables external prompts to invoke registered tools by name and parameters, with marimo managing execution context and response streaming robustly.

Sources: [marimo/_server/api/endpoints/ai.py:193-230](), [marimo/_server/ai/providers.py:122-139](), [marimo/_server/ai/tools/tool_manager.py:35-40](), [marimo/_server/ai/tools/types.py:1-40]()

---

## MCP Server Implementation Details

The MCP server implementation focuses mainly on the code server module located at `marimo/_mcp/code_server/main.py`.

### Setup and Mounting

- The MCP server is instantiated using the `MCPServer` class from the external `mcp.server` package.
- It is mounted on the main Starlette app under the `/mcp` HTTP path.
- By default, only two tools are exposed through the code mode MCP server:
  - `list_sessions`: Lists currently active marimo notebook sessions, returning names, file paths, and session IDs.
  - `execute_code`: Executes Python code snippets in the notebook kernel's **scratchpad** environment, isolated from permanent notebook state.

The server optionally allows disabling DNS rebinding protection to enable remote access behind proxies (default is secure local-only).

### Tools Provided

#### 1. list_sessions

- Returns a list of active notebook sessions that are either open or orphaned.
- Each session record contains `name` (filename or "new notebook"), full path, and `session_id`.

#### 2. execute_code

- Runs arbitrary Python code in the scratchpad environment of a notebook kernel.
- The scratchpad is a temporary execution context with access to all notebook variables but without modifying notebook cells or the dependency graph.
- Execution is tracked with a unique UUID run ID and times out after 30 seconds by default.
- Captures outputs and errors, returning success status and results.

### Scratchpad Execution Lifecycle

- Upon `execute_code` invocation, a unique `run_id` (UUID4) is generated.
- A `ScratchCellListener` is created to asynchronously receive kernel outputs and notifications filtered by this `run_id`.
- Execution occurs under `session.scratchpad_lock` to avoid concurrency issues.
- The current notebook snapshot (cells and outputs) is collected and passed to the `ExecuteScratchpadCommand`.
- The command is enqueued in the session for execution.
- The listener waits asynchronously for completion or timeout.
- Upon completion, results are gathered and returned to the MCP caller.

### HTTP / Streamable HTTP Application

- The MCP server exposes a streamable HTTP endpoint at `/mcp/server` using `MCPServer.streamable_http_app`.
- It uses Starlette middleware (`RequiresEditMiddleware`) to require "edit" capability scope on requests.
- The streaming interface supports asynchronous, long-lived connection semantics, ideal for AI agents sending tool commands and receiving responses continuously.

---

## Code Server to Kernel Data Flow

This diagram visualizes the key MCP server-related code objects and their interaction flow with marimo internal kernel and session objects:

```mermaid
graph LR
    MCPServer["MCPServer (marimo/_mcp/code_server/main.py)"]
    ListSessions["list_sessions tool"]
    ExecuteCode["execute_code tool"]
    AppState["AppState (marimo._server.api.deps)"]
    SessionManager["SessionManager"]
    Session["Session (marimo._session.session.py)"]
    ScratchpadLock["session.scratchpad_lock (asyncio.Lock)"]
    ScratchCellListener["ScratchCellListener (marimo/_server/scratchpad.py)"]
    ExecuteScratchpadCmd["ExecuteScratchpadCommand (marimo/_runtime/commands.py)"]
    Kernel["Kernel (Session.kernel)"]

    MCPServer -->|calls| ListSessions
    MCPServer -->|calls| ExecuteCode
    ExecuteCode --> AppState
    AppState --> SessionManager
    SessionManager --> Session
    Session --> ScratchpadLock
    ExecuteCode --> ScratchCellListener
    ExecuteCode --> ExecuteScratchpadCmd
    ExecuteScratchpadCmd --> Kernel
    Kernel --> ScratchCellListener
```

This architecture keeps user code execution safely sandboxed in the scratchpad, allowing non-destructive ad hoc code execution via MCP clients.

Sources: [marimo/_mcp/code_server/main.py:37-172](), [marimo/_server/scratchpad.py:83-181](), [marimo/_runtime/commands.py:32-33]()

---

## Adding New Backend / MCP Tools

To extend marimo’s MCP toolset with new backend tools exposing fresh capabilities:

1. **Define a New Tool Class:**

   - Create a subclass of `ToolBase` in `marimo/_server/ai/tools/`.
   - Implement the static method `get_definition()` returning a Pydantic or JSON schema describing the tool:
     - Name (unique string)
     - Description
     - Input parameters schema
   - Implement the asynchronous `execute(self, context: ToolContext, **args)` method which performs the tool’s logic accessing notebook/kernel state through the given context.

2. **Register the Tool:**

   - Add your tool class to the tool registry inside `marimo/_server/ai/tools/tool_manager.py`.
   - The `ToolManager` automatically discovers and exposes registered tools to callers.

3. **Expose the Tool via MCP Server (optional):**

   - If you want to expose the tool over the MCP server, decorate your tool method inside the MCP server setup function (`setup_code_mcp_server`) with `@mcp.tool()`.
   - Ensure it is asynchronous and follows MCP calling conventions.
   - Implement middleware or permission checks as needed for state-mutating tools.

4. **Expose to Frontend / AI Providers (optional):**

   - For AI chat panel or other frontend usage, update AI provider configurations to include new tool definitions.
   - Expose any additional UI or client-side integration if required.

---

## Summary Diagrams Bridging Natural Language to Code Entities

### 1. Natural Language Chat UI to Backend Tool Invocation

```mermaid
graph TD
    ChatPanel["ChatPanel (frontend/src/components/chat/chat-panel.tsx)"]
    AIEndpoint["API /api/ai/chat (marimo/_server/api/endpoints/ai.py)"]
    PydanticProvider["PydanticProvider (marimo/_server/ai/providers.py)"]
    ToolManager["ToolManager (marimo/_server/ai/tools/tool_manager.py)"]
    ToolBase["ToolBase (marimo/_server/ai/tools/types.py)"]
    Kernel["Kernel (marimo/_runtime/kernel.py)"]

    ChatPanel -->|user prompt| AIEndpoint
    AIEndpoint --> PydanticProvider
    PydanticProvider --> ToolManager
    ToolManager --> ToolBase
    ToolBase --> Kernel
    Kernel --> ToolBase
```

### 2. MCP Code Server Tool Execution Flow

```mermaid
graph LR
    MCPServer["MCPServer (/mcp endpoint)"]
    ListSessions["list_sessions tool"]
    ExecuteCode["execute_code tool"]
    AppState["AppState (marimo._server.api.deps)"]
    SessionManager["SessionManager"]
    Session["Session"]
    ScratchpadLock["session.scratchpad_lock"]
    ScratchCellListener["ScratchCellListener (marimo/_server/scratchpad.py)"]
    ExecuteScratchpadCmd["ExecuteScratchpadCommand (marimo/_runtime/commands.py)"]
    Kernel["Kernel (Session.kernel)"]

    MCPServer -->|calls| ListSessions
    MCPServer -->|calls| ExecuteCode
    ExecuteCode --> AppState
    AppState --> SessionManager
    SessionManager --> Session
    Session --> ScratchpadLock
    ExecuteCode --> ScratchCellListener
    ExecuteCode --> ExecuteScratchpadCmd
    ExecuteScratchpadCmd --> Kernel
    Kernel --> ScratchCellListener
```

---

## References

- [marimo/_mcp/code_server/main.py:1-172]()
- [marimo/_server/scratchpad.py:80-181]()
- [marimo/_server/api/endpoints/ai.py:180-230]()
- [marimo/_server/ai/tools/types.py:1-40]()
- [marimo/_server/ai/tools/tool_manager.py:30-50]()
- [marimo/_server/ai/providers.py:120-165]()

---

This documentation details the role and architecture of the marimo MCP Server, explains the tool registration and execution system, shows the code server’s integration with the kernel scratchpad, and guides on extending marimo with new backend tools accessible via the MCP protocol. Through this framework, marimo provides advanced AI interactivity and automation for Python notebooks via both internal and external AI clients.

---

# Page: Model Metadata and AI Configuration UI

# Model Metadata and AI Configuration UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-frontend/action.yaml](.github/actions/build-frontend/action.yaml)
- [.github/actions/install/action.yaml](.github/actions/install/action.yaml)
- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [.github/workflows/sync-llm-info.yml](.github/workflows/sync-llm-info.yml)
- [docs/guides/configuration/llm_providers.md](docs/guides/configuration/llm_providers.md)
- [frontend/src/components/ai/__tests__/ai-utils.test.ts](frontend/src/components/ai/__tests__/ai-utils.test.ts)
- [frontend/src/components/ai/ai-model-dropdown.tsx](frontend/src/components/ai/ai-model-dropdown.tsx)
- [frontend/src/components/ai/ai-utils.ts](frontend/src/components/ai/ai-utils.ts)
- [frontend/src/components/app-config/ai-config.tsx](frontend/src/components/app-config/ai-config.tsx)
- [frontend/src/core/ai/__tests__/model-registry.test.ts](frontend/src/core/ai/__tests__/model-registry.test.ts)
- [frontend/src/core/ai/config.ts](frontend/src/core/ai/config.ts)
- [frontend/src/core/ai/model-registry.ts](frontend/src/core/ai/model-registry.ts)
- [packages/llm-info/AGENTS.md](packages/llm-info/AGENTS.md)
- [packages/llm-info/README.md](packages/llm-info/README.md)
- [packages/llm-info/data/models.yml](packages/llm-info/data/models.yml)
- [packages/llm-info/skills/SKILL.md](packages/llm-info/skills/SKILL.md)
- [packages/llm-info/src/__tests__/json-structure.test.ts](packages/llm-info/src/__tests__/json-structure.test.ts)
- [packages/llm-info/src/__tests__/schema.test.ts](packages/llm-info/src/__tests__/schema.test.ts)
- [packages/llm-info/src/__tests__/sync-models.test.ts](packages/llm-info/src/__tests__/sync-models.test.ts)
- [packages/llm-info/src/generate.ts](packages/llm-info/src/generate.ts)
- [packages/llm-info/src/index.ts](packages/llm-info/src/index.ts)
- [packages/llm-info/src/sources/merge.ts](packages/llm-info/src/sources/merge.ts)
- [packages/llm-info/src/sources/models-dev.ts](packages/llm-info/src/sources/models-dev.ts)
- [packages/llm-info/src/sync-models.ts](packages/llm-info/src/sync-models.ts)

</details>



This page documents the implementation and integration of the model metadata management and AI configuration user interface within Marimo. It covers the core package `@marimo-team/llm-info` responsible for storing LLM model definitions and providers, the syncing mechanism to keep data up-to-date from external sources, the frontend model registry that manages model instances in the UI, and the AI configuration interface that allows users to select and configure AI models and providers.

---

## 1. The `@marimo-team/llm-info` Package

The `@marimo-team/llm-info` package is central to managing metadata about large language models (LLMs) and AI providers available in Marimo. It maintains curated YAML files describing models and providers, provides type-safe schema definitions, tooling for synchronizing data from external APIs, and generates JSON artifacts consumed by the frontend.

### 1.1 Data Storage

- **Models YAML (`data/models.yml`):** Maintains a curated, human-edited catalog of AI models grouped by provider. Each model entry contains fields such as:
  - `name`: Friendly display name.
  - `model`: Model ID string.
  - `description`: Concise user-facing description.
  - `roles`: Array of roles supported (`chat`, `edit`, etc.).
  - `capabilities`: AI capabilities like `thinking`, `tool_calling`.
  - `input_types` / `output_types`: Supported input and output data types (`text`, `image`, `pdf`).
  - `release_date`: Release date in `YYYY-MM-DD` format.
  - `cost`: Estimated cost structure with `input` and `output` token cost.

- **Providers YAML (`data/providers.yml`):** Metadata about AI service providers such as OpenAI, Anthropic, Google, and others.

Example snippet highlighting model fields:
```yaml
anthropic:
  - name: Claude Opus 5
    model: claude-opus-5
    description: "Anthropic's flagship model for demanding reasoning..."
    roles: [chat, edit]
    capabilities: [thinking, tool_calling]
    input_types: [text, image, pdf]
    output_types: [text]
    release_date: 2026-07-24
    cost: {input: 5, output: 25}
```

### 1.2 Internal Types and Validation

The package defines strict types for AI models and providers to ensure data consistency. The main interface `AiModel` corresponds to the shape of the model YAML entries. All data is validated and normalized at codegen time, producing reliable JSON artifacts for frontend consumption.

### 1.3 Syncing and Updating Models Programmatically

To keep the model catalog current, the package includes scripts that synchronize data from [models.dev](https://models.dev/api.json), merging newer models into `models.yml` without overwriting manual edits.

- The CLI command `pnpm sync-models` fetches model lists by provider, merges them into `models.yml` while respecting existing entries, denylist, cost constraints, and maximum per-provider model counts.
- Fields such as `release_date` are normalized to `YYYY-MM-DD`, input/output modalities filtered to supported types.
- After syncing, running `pnpm codegen` regenerates JSON files for the frontend.
- Tests verify data integrity after merges.

### 1.4 GitHub Actions Workflow

A scheduled GitHub workflow `.github/workflows/sync-llm-info.yml` runs every Monday at 08:30 UTC. Its tasks include:

- Fetching secrets securely via Doppler.
- Checking out the repo and installing dependencies.
- Running the sync script and generating code artifacts.
- Running front-end tests on the `llm-info` package.
- Detecting changes and opening or updating a pull request with updated models.

This automation maintains an evergreen and curated LLM model data set for Marimo.

---

## 2. Frontend Model Registry

### 2.1 Overview

On the frontend, `AiModelRegistry` manages the set of AI models available for configuration and selection:

- Loads models and providers from JSON artifacts generated from the `llm-info` package.
- Supports adding user-defined custom models.
- Allows filtering and grouping models by provider.
- Provides fast lookup by qualified model ID strings of the form `<provider>/<model>`.
- Exposes methods to retrieve models by provider or as a flat map.

### 2.2 Key Class: `AiModelRegistry`

Defined in `frontend/src/core/ai/model-registry.ts`, key details include:

- **Construction:**
  - Accepts arrays of custom model IDs and displayed model IDs from the user config.
  - Builds internal maps combining known models from generated JSON with custom models.
  - Ensures custom models do not overwrite known models.
- **Core Methods:**
  - `getModelsByProvider(providerId: ProviderId): AiModel[]` — Get models filtered by provider.
  - `getModel(modelId: QualifiedModelId): AiModel | undefined` — Retrieve info for a specific qualified model.
  - `getCustomModels() / getDisplayedModels()` — Access sets of configured custom and displayed models.

- **Identity:**
  - Uses `AiModelId` and related classes to parse and validate model and provider IDs.

---

## 3. AI Configuration User Interface

### 3.1 Overview

The AI Configuration UI allows users to select models for distinct AI roles, configure provider credentials, and set advanced options.

### 3.2 Primary Components

#### 3.2.1 `AiProviderTitle`

A simple React component that displays a provider icon alongside a textual title, aiding consistent UI branding in settings.

#### 3.2.2 `AIModelDropdown`

Main model selection dropdown component (`frontend/src/components/ai/ai-model-dropdown.tsx`):

- Lists models grouped by provider.
- Filters models supporting the role in context (`chat`, `autocomplete`, or `edit`).
- Displays descriptive names, provider icons, and role badges with tooltips.
- Supports custom models defined by the user.
- Handles disabled states and optional callbacks.
- Integrates tightly with `AiModelRegistry` data.

#### 3.2.3 `AiConfig` Component

Built in `frontend/src/components/app-config/ai-config.tsx`, this sophisticated form allows:

- Selection and configuration of AI models by role.
- Input of API keys, base URLs, and other provider-specific settings.
- Display of form validation, overrides indication, and error messages.
- Use of advanced React form hooks and atomic state (`jotai`).
- Controls to enable or disable providers with appropriate user feedback.

#### 3.2.4 Supporting Helper Components

- `ApiKey` — Controlled input masked for security and supporting config override state.
- `BaseUrl` — Controlled input for specifying endpoint URLs.
- Accordion panels, tabs, switches, checkboxes, and buttons organize complex settings cleanly.

### 3.3 Integration with Configuration and Backend

- The AI configuration UI reads from and writes to the global user config atom.
- Updates to selected models invoke API calls via the hook `useAIConfigActions` which patches backend config.
- Successful backend PATCH requests update frontend state, providing responsive UX.
- Model registry instances are rebuilt on config changes to reflect current custom models and displayed model filters.

---

## 4. Data Flow and Synchronization

The overall system connecting the model metadata, sync tooling, frontend registry, and config UI can be summarized as follows:

```mermaid
flowchart TD
  A[models.dev External API JSON] -->|sync-models script| B[sync-models.ts]
  B -->|merge and update| C[packages/llm-info/data/models.yml]
  C -->|pnpm codegen| D[Generated JSON: models.json, providers.json]
  D -->|import by frontend| E[frontend/core/ai/model-registry.ts (AiModelRegistry)]
  E -->|provides models| F[AIModelDropdown & AiConfig UI Components]
  F -->|user selects model| G[useAIConfigActions (config PATCH API)]
  G -->|persist and update| F
  F <-- user interaction -- User
```

- Upstream JSON is merged with existing curated YAML by `sync-models.ts`.
- YAML is the source of truth edited manually or updated by sync.
- Codegen produces front-end readable JSON.
- Frontend builds and queries model registry for UI display.
- User edits in UI update backend config via API hooks.
- Backend persisted config drives UI state on reload.

---

## 5. Key Implementation Details

### 5.1 Model Merging and Filtering Logic

- Located in `packages/llm-info/src/sources/merge.ts`.
- Preserves manual entries in `models.yml` matched by provider/model.
- Filters out denylisted models or those above cost thresholds.
- Normalizes complex fields such as release dates to YYYY-MM-DD.
- Supports merging models exposed under multiple providers.
- Limits per-provider synced models by configuration.

### 5.2 Registry Construction and Usage

- `AiModelRegistry` uses known static JSON data from `models.json` and `providers.json`.
- Custom models can be added and merged without overwriting defaults.
- Models and providers are keyed by provider and model IDs.
- Provides safe accessors for consumption by UI components.

### 5.3 AI Model Dropdown UI Behavior

- Renders model entries with provider icons and role tags.
- Filters options based on AI role context (chat/edit/autocomplete).
- Offers fallback display of active configured model or placeholder.
- Supports explicit onSelect callbacks or auto-saving to the config store.
- Handles disabled/read-only states gracefully.

### 5.4 AI Configuration Save Actions

- Exposed via the `useAIConfigActions` hook in `frontend/src/core/ai/config.ts`.
- Provides `saveModelChange(modelId, role)` to patch user config with new model selection.
- Also exposes `saveModeChange` to toggle copilot modes.
- Internally calls backend API, then merges config state on success.

---

## 6. Summary

Marimo's model metadata and AI configuration system harmonizes a curated, up-to-date LLM catalog with an intuitive UI allowing flexible model and provider selection. The `@marimo-team/llm-info` package maintains authoritative data, while a GitHub Actions workflow automates synchronization, ensuring that users have access to the newest, validated models. The frontend consumes this data through a robust `AiModelRegistry` abstraction and exposes comprehensive UI dialogs for managing AI integrations seamlessly.

This integration encapsulates model metadata, configuration persistence, and user experience into a coherent system vital for extending Marimo's AI capabilities.

---

# Appendix: Model Metadata and AI Configuration Mapping Diagram

```mermaid
graph TD
  subgraph Natural_Language_Space
    extAPI[models.dev External API]
    humanCSV[Manual YAML Editing: models.yml]
    userC[User AI Config UI]
  end

  subgraph Code_Entity_Space
    syncScript["packages/llm-info/src/sync-models.ts"]
    modelYAML["packages/llm-info/data/models.yml"]
    codegen["pnpm codegen (JSON artifacts)"]
    modelsJSON["@marimo-team/llm-info/models.json"]
    modelRegistry["frontend/src/core/ai/model-registry.ts (AiModelRegistry)"]
    aiConfigUI["frontend/src/components/app-config/ai-config.tsx"]
    dropdownUI["frontend/src/components/ai/ai-model-dropdown.tsx"]
    userConfigAPI["frontend/src/core/ai/config.ts (useAIConfigActions)"]
  end

  extAPI -->|Fetched weekly| syncScript
  humanCSV -->|Edited manually| modelYAML
  syncScript -->|Merges data| modelYAML
  modelYAML -->|Codegen JSON| codegen --> modelsJSON
  modelsJSON -->|Imported by| modelRegistry
  modelRegistry -->|Models data| dropdownUI
  dropdownUI -->|Used by| aiConfigUI
  aiConfigUI -->|Saves config| userConfigAPI
  userC -->|User interaction| aiConfigUI
```

---

# References

| Component/Concept                  | Location/Files                                                        |
|----------------------------------|---------------------------------------------------------------------|
| Model YAML dataset                | `packages/llm-info/data/models.yml`                                 |
| Model metadata merge & validation | `packages/llm-info/src/sync-models.ts`, `packages/llm-info/src/sources/merge.ts` |
| GitHub sync workflow              | `.github/workflows/sync-llm-info.yml`                               |
| AiModelRegistry class             | `frontend/src/core/ai/model-registry.ts`                            |
| AI Model Dropdown UI              | `frontend/src/components/ai/ai-model-dropdown.tsx`                  |
| AI Config UI component            | `frontend/src/components/app-config/ai-config.tsx`                  |
| AI Config API save actions        | `frontend/src/core/ai/config.ts`                                    |

---

# End of Section 5.4: Model Metadata and AI Configuration UI

---

**Sources:**  
`packages/llm-info/data/models.yml`,  
`packages/llm-info/src/sync-models.ts`,  
`.github/workflows/sync-llm-info.yml`,  
`frontend/src/core/ai/model-registry.ts`,  
`frontend/src/components/ai/ai-model-dropdown.tsx`,  
`frontend/src/components/app-config/ai-config.tsx`,  
`frontend/src/core/ai/config.ts`,  
`packages/llm-info/src/sources/merge.ts`

---

# Page: Specialized Features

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

# Page: Real-Time Collaboration

# Real-Time Collaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/editor/alerts/connecting-alert.tsx](frontend/src/components/editor/alerts/connecting-alert.tsx)
- [frontend/src/components/editor/alerts/floating-alert.tsx](frontend/src/components/editor/alerts/floating-alert.tsx)
- [frontend/src/components/editor/alerts/stdin-blocking-alert.tsx](frontend/src/components/editor/alerts/stdin-blocking-alert.tsx)
- [frontend/src/components/editor/cell/code/__tests__/cell-editor-activity-lifecycle.test.ts](frontend/src/components/editor/cell/code/__tests__/cell-editor-activity-lifecycle.test.ts)
- [frontend/src/components/editor/chrome/wrapper/footer-items/ai-status.tsx](frontend/src/components/editor/chrome/wrapper/footer-items/ai-status.tsx)
- [frontend/src/components/editor/chrome/wrapper/footer-items/backend-status.tsx](frontend/src/components/editor/chrome/wrapper/footer-items/backend-status.tsx)
- [frontend/src/components/editor/chrome/wrapper/footer-items/copilot-status.tsx](frontend/src/components/editor/chrome/wrapper/footer-items/copilot-status.tsx)
- [frontend/src/components/editor/chrome/wrapper/footer-items/rtc-status.tsx](frontend/src/components/editor/chrome/wrapper/footer-items/rtc-status.tsx)
- [frontend/src/components/editor/stdin-blocking-alert.tsx](frontend/src/components/editor/stdin-blocking-alert.tsx)
- [frontend/src/components/icons/loading-ellipsis.tsx](frontend/src/components/icons/loading-ellipsis.tsx)
- [frontend/src/core/codemirror/copilot/__tests__/copilot.test.ts](frontend/src/core/codemirror/copilot/__tests__/copilot.test.ts)
- [frontend/src/core/codemirror/copilot/__tests__/language-server.test.ts](frontend/src/core/codemirror/copilot/__tests__/language-server.test.ts)
- [frontend/src/core/codemirror/copilot/__tests__/transport.test.ts](frontend/src/core/codemirror/copilot/__tests__/transport.test.ts)
- [frontend/src/core/codemirror/copilot/client.ts](frontend/src/core/codemirror/copilot/client.ts)
- [frontend/src/core/codemirror/copilot/copilot-config.tsx](frontend/src/core/codemirror/copilot/copilot-config.tsx)
- [frontend/src/core/codemirror/copilot/extension.ts](frontend/src/core/codemirror/copilot/extension.ts)
- [frontend/src/core/codemirror/copilot/language-server.ts](frontend/src/core/codemirror/copilot/language-server.ts)
- [frontend/src/core/codemirror/copilot/state.ts](frontend/src/core/codemirror/copilot/state.ts)
- [frontend/src/core/codemirror/copilot/transport.ts](frontend/src/core/codemirror/copilot/transport.ts)
- [frontend/src/core/codemirror/copilot/types.ts](frontend/src/core/codemirror/copilot/types.ts)
- [frontend/src/core/network/connection.ts](frontend/src/core/network/connection.ts)
- [frontend/src/core/rtc/state.ts](frontend/src/core/rtc/state.ts)
- [frontend/src/core/websocket/connection-utils.ts](frontend/src/core/websocket/connection-utils.ts)
- [frontend/tailwind.config.cjs](frontend/tailwind.config.cjs)
- [marimo/_server/api/endpoints/ws/ws_connection_validator.py](marimo/_server/api/endpoints/ws/ws_connection_validator.py)
- [marimo/_server/api/endpoints/ws/ws_kernel_ready.py](marimo/_server/api/endpoints/ws/ws_kernel_ready.py)
- [marimo/_server/api/endpoints/ws/ws_rtc_handler.py](marimo/_server/api/endpoints/ws/ws_rtc_handler.py)
- [marimo/_server/api/endpoints/ws/ws_session_connector.py](marimo/_server/api/endpoints/ws/ws_session_connector.py)
- [marimo/_server/api/endpoints/ws_endpoint.py](marimo/_server/api/endpoints/ws_endpoint.py)
- [marimo/_server/app_defaults.py](marimo/_server/app_defaults.py)
- [marimo/_server/files/path_validator.py](marimo/_server/files/path_validator.py)
- [marimo/_server/rtc/doc.py](marimo/_server/rtc/doc.py)
- [tests/_server/api/endpoints/test_auto_instantiate.py](tests/_server/api/endpoints/test_auto_instantiate.py)
- [tests/_server/api/endpoints/test_kiosk.py](tests/_server/api/endpoints/test_kiosk.py)
- [tests/_server/api/endpoints/test_resume_session.py](tests/_server/api/endpoints/test_resume_session.py)
- [tests/_server/api/endpoints/test_ws.py](tests/_server/api/endpoints/test_ws.py)
- [tests/_server/api/endpoints/test_ws_rtc.py](tests/_server/api/endpoints/test_ws_rtc.py)
- [tests/_server/api/endpoints/ws_helpers.py](tests/_server/api/endpoints/ws_helpers.py)
- [tests/_server/rtc/test_rtc_doc.py](tests/_server/rtc/test_rtc_doc.py)
- [tests/_server/test_path_validator.py](tests/_server/test_path_validator.py)

</details>



## Purpose and Scope

This document describes marimo's Real-Time Collaboration (RTC) system, focusing on the integration between the frontend CodeMirror editor, the Loro CRDT-based collaborative editing state, and the Python backend. The RTC features enable multiple users to simultaneously edit the same notebook cells, with automatic conflict resolution, transparent synchronization, and session state resumption.

Key technical areas covered:  
- The frontend RTC extension for CodeMirror using LoroDoc and awareness.  
- The Loro-based collaborative editing state model and document transaction flow.  
- Server-side RTC endpoints and WebSocket handlers managing multi-user editing sessions.  
- Session and consumer management enabling viewers and editors with takeover capabilities.  
- Interaction patterns for connection validation, resumption, and merging of edits.

**Sources:**  
[frontend/src/core/codemirror/rtc/extension.ts:1-218](),  
[marimo/_server/api/endpoints/ws_endpoint.py:51-207](),  
[tests/_server/api/endpoints/test_ws.py:40-90](),  
[tests/_server/api/endpoints/test_resume_session.py:39-114](),  
[marimo/_messaging/notebook/document.py:1-197](),  
[tests/_server/api/endpoints/test_ws_rtc.py:25-198]()

---

## System Architecture

The RTC architecture bridges three main layers:  
**Frontend (React + CodeMirror), Backend (Python async services), and Loro CRDT state synchronization.**

### Mapping Natural Language Concepts to Code Entities

```mermaid
graph TD
  subgraph "Frontend (React + CodeMirror)"
    CellEditor["CellEditor Component"]
    LoroExtension["loro-codemirror extension\n(frontend/src/core/codemirror/rtc/extension.ts)"]
    Awareness["Awareness State and Plugin\n(frontend/src/core/codemirror/rtc/loro/awareness.ts)"]
    JotaiStore["notebookAtom (Jotai)"]
  end

  subgraph "Backend (Python/Starlette)"
    WS_Endpoint["WebSocket Endpoint\nws_sync (marimo/_server/api/endpoints/ws_endpoint.py)"]
    RTCHandler["RTCWebSocketHandler\n(marimo/_server/api/endpoints/ws/ws_rtc_handler.py)"]
    DocManager["LoroDocManager\n(marimo/_server/rtc/doc.py)"]
    SessionManager["SessionManager\n(marimo/_server/session_manager.py)"]
    SessionImpl["SessionImpl\n(marimo/_session/session.py)"]
    KernelManager["KernelManagerImpl\n(marimo/_session/managers/ipc.py)"]
  end

  CellEditor -->|local edits| LoroExtension
  LoroExtension -->|binary diff| WS_Endpoint
  WS_Endpoint --> RTCHandler
  RTCHandler --> DocManager
  DocManager --> SessionManager
  SessionManager --> SessionImpl
  SessionImpl --> KernelManager
  KernelManager -->|executes cells| JotaiStore
```

**Description:**  
- The frontend CodeMirror extension integrates the LoroDoc CRDT to track real-time text changes and user awareness states.  
- Binary diffs are sent via the `/ws_sync` WebSocket backend endpoint, routed by `RTCWebSocketHandler` to the server-side `LoroDocManager`.  
- The backend Session Manager matches file keys to editing sessions (`SessionImpl`), which manages the notebook kernel and broadcasts updates to multiple connected consumers.  
- The kernel execution and reactive runtime connect back to the frontend state via Jotai stores and notification mechanisms.

**Sources:**  
[frontend/src/core/codemirror/rtc/extension.ts](),  
[marimo/_server/api/endpoints/ws_endpoint.py:51-207](),  
[marimo/_server/rtc/doc.py](),  
[marimo/_session/session.py:81-110]()

---

## Frontend RTC Extension (CodeMirror Integration)

### Overview

The frontend uses a `LoroDoc` instance per notebook, managing a collaborative CRDT document with these key components:

- **LoroDoc:** Represents the entire CRDT document shared among clients.  
- **LoroText:** CRDT-based string containers representing each cell's text content.  
- **Awareness:** Maintains user presence information such as cursors and selections across multiple collaborators.

The CodeMirror extension establishes a dedicated WebSocket connection (`/ws_sync`) to synchronize document changes as binary CRDT messages with the server.

### Key Implementation Details

- On extension initialization, a `LoroDoc` and an associated `Awareness` instance are created and set up.  
- A `ReconnectingWebSocket` connection is created to `/ws_sync`, but it only connects once the main app WebSocket is open and the application mode is "edit".  
- Incoming WebSocket messages are handled as either awareness updates (string messages prefixed by `"awareness:"`) or binary Loro CRDT update blobs.  
- Local changes to the `LoroDoc` emit binary updates that are sent over the WebSocket to the backend. Awareness state changes are encoded and sent with a special prefix.  
- The extension also registers a CodeMirror plugin to track cell language metadata changes and other cell-specific updates.

```typescript
// Partial snippet from realTimeCollaboration extension
const loroText = doc
  .getMap("codes")
  .getOrCreateContainer(cellId, new LoroText());

if (!hasPath) {
  // Initialize document content for new cell
  loroText.insert(0, initialCode);
}

doc.subscribeLocalUpdates(update => {
  ws.send(update);
});

awareness.addListener((updates, origin) => {
  if (origin === "local") {
    ws.send(prefixMessage("awareness:", awareness.encode(updates)));
  }
});
```

**Sources:**  
[frontend/src/core/codemirror/rtc/extension.ts:55-170]()

---

## Loro-Based Collaborative Editing State Model

### NotebookDocument and Document Transactions

The backend maintains an authoritative canonical notebook state via the `NotebookDocument` class:

- Contains a list of `NotebookCell`s, each with an `id`, `code`, `name`, `config`, and a `version` number.  
- Modifications are expressed as `Transaction`s, each comprising a batch of `DocumentChange`s such as creating/deleting cells, changing code, reordering cells, or updating cell config.  
- Transactions are applied atomically to ensure state consistency across all connected users.  

### Supported Document Change Types

| Change Type    | Description                                           |
|----------------|-------------------------------------------------------|
| `CreateCell`   | Insert a new cell at a specified location.            |
| `DeleteCell`   | Remove an existing cell by its identifier.             |
| `SetCode`      | Replace the entire code content of a cell.             |
| `ReorderCells` | Change the order of cells in the notebook editor.      |
| `SetConfig`    | Update UI-related configuration specific to a cell.    |

### Transaction Application Mechanism

Transactions are validated to avoid conflicting edits within the same batch. The `_apply_change` function applies each individual change step-by-step to a working copy before finalizing.

Python example of applying a transaction:

```python
def apply(self, tx: Transaction) -> Transaction:
    _validate(tx.changes, self._cells)
    staged = NotebookDocument(self._cells)
    for change in tx.changes:
        staged._apply_change(change)
    self._cells = staged._cells
    self._version += 1
    return structs_replace(tx, version=self._version)
```

This ensures the backend's notebook state remains consistent and versioned for clients.

**Sources:**  
[marimo/_messaging/notebook/document.py:45-197]()

---

## Backend Real-Time Collaboration Functionality

### WebSocket Endpoints

Two main WebSocket endpoints serve the collaboration features (defined in `ws_endpoint.py`):

- `/ws`: Primary WebSocket endpoint handling kernel communication, command routing, and consumer session interaction.  
- `/ws_sync`: Dedicated WebSocket endpoint for Loro CRDT synchronization relating exclusively to real-time document edits.

### RTC Session Flow

When a client connects to `/ws_sync`, the system:

- Authenticates the connection using `WebSocketConnectionValidator`.  
- Checks for Python 3.11+ runtime and the presence of the Loro library (guarded by `LORO_ALLOWED` and dependency checks).  
- Extracts the `file_key` identifying the notebook and locates the corresponding `Session`.  
- Rejects the connection if no valid session exists for that file.  
- Hands control over to the `RTCWebSocketHandler`, which manages bidirectional synchronization of the `LoroDoc` CRDT state between client and server for that session.

**Sources:**  
[marimo/_server/api/endpoints/ws_endpoint.py:51-205]()

---

## Document State Synchronization and Transaction Flow

### Frontend Document Transaction Conversion

The frontend translates user cell actions (add, delete, rename, reorder, edit code) into atomic document `Transaction`s composed of `DocumentChange`s that the backend consumes.

- The helper function `toDocumentChanges` converts high-level `CellAction`s into these transaction change lists using anchors for positions.  
- Anchors represent cell positions relative to other cells, enabling concurrent edits to maintain a consistent order on the backend.  

Example of anchor calculation in TypeScript:

```typescript
function anchorOf(cellId: string, beforeId?: string, afterId?: string) {
  if (afterId) return { after: afterId };
  if (beforeId) return { before: beforeId };
  return {};
}
```

### CRDT Synchronization with LoroDoc

- Text editing inside cells is managed with Loro-based CRDT objects (`LoroDoc` and `LoroText`).  
- Clients send binary update messages representing text changes to the server via the `/ws_sync` WebSocket.  
- The `RTCWebSocketHandler` applies updates to the server's `LoroDocManager` and broadcasts changes to other clients.  
- This approach ensures conflict-free, convergent edits from multiple users without explicit locking or merge conflicts.

**Sources:**  
[frontend/src/core/cells/document-changes.ts:69-191](),  
[frontend/src/core/codemirror/rtc/extension.ts:60-190]()  

---

## Session Consumers and Multi-User Editing

### Consumer Roles and Editing Capabilities

| Role    | Editing Capability | Description                                        |
|---------|--------------------|--------------------------------------------------|
| Editor  | Full edit          | The primary connected client with edit rights.   |
| Viewer  | Read-only (kiosk)  | Secondary connections auto-assigned read-only mode.|

- The first WebSocket connection to a session is treated as the editor with full interaction capabilities.  
- Additional connections join as viewers (kiosk mode), receiving state updates but unable to modify content.  

### Takeover Mechanism

- A connected viewer can request a takeover to become the editor by calling the `takeover` API.  
- This triggers a change of capabilities: the new editor gains edit rights, and the previous editor is downgraded to viewer.  
- All clients receive notifications reflecting changes in each consumer's editing capabilities.  

### Multi-Connection and Session Persistence

- The system supports multiple clients editing/viewing the same notebook simultaneously via separate WebSocket connections.  
- The backend `SessionManager` retains sessions and their states even if all WebSocket connections close, allowing clients to reconnect/resume sessions within a TTL window.  
- Test coverage ensures proper handling of websocket disconnects, reconnections, and persistent document state.

**Sources:**  
[tests/_server/api/endpoints/test_ws.py:40-150](),  
[tests/_server/api/endpoints/test_kiosk.py:20-180](),  
[marimo/_session/session.py:75-86]()

---

## Summary of Key Functions and Classes

| Function / Class                | Location                                     | Description                                                                                 |
|-------------------------------|----------------------------------------------|---------------------------------------------------------------------------------------------|
| `realTimeCollaboration`         | `frontend/src/core/codemirror/rtc/extension.ts` | CodeMirror extension integrating LoroDoc and WebSocket syncing for real-time editing.       |
| `RTCWebSocketHandler`            | `marimo/_server/api/endpoints/ws/ws_rtc_handler.py` | Backend handler managing `/ws_sync` real-time CRDT sync connections.                        |
| `LoroDocManager`                 | `marimo/_server/rtc/doc.py`                    | Server-side manager mapping files to LoroDoc instances and orchestrating updates.           |
| `SessionImpl`                    | `marimo/_session/session.py`                    | Session abstraction managing consumers, kernels, and orchestrating multi-user interactions.  |
| `WebSocketConnectionValidator`  | `marimo/_server/api/endpoints/ws/ws_connection_validator.py` | Parses and validates websocket connection parameters and authentication.                     |
| `toDocumentChanges`              | `frontend/src/core/cells/document-changes.ts` | Converts frontend cell actions to backend document transaction changes.                      |
| `NotebookDocument`               | `marimo/_messaging/notebook/document.py`      | Canonical backend notebook state modeling transactions and conflict-free editing.            |

---

# End of 6.1 Real-Time Collaboration

---

# Page: Pyodide, WASM, and Islands

# Pyodide, WASM, and Islands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/exporting/webassembly_html.md](docs/guides/exporting/webassembly_html.md)
- [docs/guides/island_example.md](docs/guides/island_example.md)
- [frontend/islands/__demo__/index.html](frontend/islands/__demo__/index.html)
- [frontend/islands/__demo__/output.html](frontend/islands/__demo__/output.html)
- [frontend/islands/generate.py](frontend/islands/generate.py)
- [frontend/src/core/islands/__tests__/bootstrap.test.ts](frontend/src/core/islands/__tests__/bootstrap.test.ts)
- [frontend/src/core/islands/__tests__/bridge.test.ts](frontend/src/core/islands/__tests__/bridge.test.ts)
- [frontend/src/core/islands/__tests__/parse.test.ts](frontend/src/core/islands/__tests__/parse.test.ts)
- [frontend/src/core/islands/__tests__/test-utils.tsx](frontend/src/core/islands/__tests__/test-utils.tsx)
- [frontend/src/core/islands/bootstrap.ts](frontend/src/core/islands/bootstrap.ts)
- [frontend/src/core/islands/components/__tests__/web-components.test.tsx](frontend/src/core/islands/components/__tests__/web-components.test.tsx)
- [frontend/src/core/islands/components/output-wrapper.tsx](frontend/src/core/islands/components/output-wrapper.tsx)
- [frontend/src/core/islands/components/web-components.tsx](frontend/src/core/islands/components/web-components.tsx)
- [frontend/src/core/islands/constants.ts](frontend/src/core/islands/constants.ts)
- [frontend/src/core/islands/parse.ts](frontend/src/core/islands/parse.ts)
- [frontend/src/core/islands/state.ts](frontend/src/core/islands/state.ts)
- [frontend/src/core/islands/worker/controller.ts](frontend/src/core/islands/worker/controller.ts)
- [frontend/src/core/islands/worker/worker.tsx](frontend/src/core/islands/worker/worker.tsx)
- [frontend/src/core/wasm/__tests__/bootstrap.test.ts](frontend/src/core/wasm/__tests__/bootstrap.test.ts)
- [frontend/src/core/wasm/__tests__/bridge.test.ts](frontend/src/core/wasm/__tests__/bridge.test.ts)
- [frontend/src/core/wasm/__tests__/runtime-config.test.ts](frontend/src/core/wasm/__tests__/runtime-config.test.ts)
- [frontend/src/core/wasm/rpc.ts](frontend/src/core/wasm/rpc.ts)
- [frontend/src/core/wasm/runtime-config.ts](frontend/src/core/wasm/runtime-config.ts)
- [frontend/src/core/wasm/worker/bootstrap.ts](frontend/src/core/wasm/worker/bootstrap.ts)
- [frontend/src/core/wasm/worker/constants.ts](frontend/src/core/wasm/worker/constants.ts)
- [frontend/src/core/wasm/worker/getController.ts](frontend/src/core/wasm/worker/getController.ts)
- [frontend/src/core/wasm/worker/save-worker.ts](frontend/src/core/wasm/worker/save-worker.ts)
- [frontend/src/core/wasm/worker/types.ts](frontend/src/core/wasm/worker/types.ts)
- [frontend/src/core/wasm/worker/worker.ts](frontend/src/core/wasm/worker/worker.ts)
- [frontend/src/css/katex.min.css](frontend/src/css/katex.min.css)
- [marimo/_ast/app.py](marimo/_ast/app.py)
- [marimo/_ast/cell.py](marimo/_ast/cell.py)
- [marimo/_ast/compiler.py](marimo/_ast/compiler.py)
- [marimo/_ast/sql_visitor.py](marimo/_ast/sql_visitor.py)
- [marimo/_ast/visitor.py](marimo/_ast/visitor.py)
- [marimo/_internal/templates.py](marimo/_internal/templates.py)
- [marimo/_islands/_island_generator.py](marimo/_islands/_island_generator.py)
- [marimo/_pyodide/pyodide_session.py](marimo/_pyodide/pyodide_session.py)
- [marimo/_runtime/app/kernel_runner.py](marimo/_runtime/app/kernel_runner.py)
- [marimo/_runtime/app/script_runner.py](marimo/_runtime/app/script_runner.py)
- [marimo/_runtime/context/kernel_context.py](marimo/_runtime/context/kernel_context.py)
- [marimo/_runtime/context/script_context.py](marimo/_runtime/context/script_context.py)
- [marimo/_runtime/context/types.py](marimo/_runtime/context/types.py)
- [marimo/_runtime/packages/module_name_to_conda_name.py](marimo/_runtime/packages/module_name_to_conda_name.py)
- [marimo/_runtime/runtime.py](marimo/_runtime/runtime.py)
- [marimo/_schemas/islands.py](marimo/_schemas/islands.py)
- [marimo/_utils/asyncio_utils.py](marimo/_utils/asyncio_utils.py)
- [tests/_ast/test_app.py](tests/_ast/test_app.py)
- [tests/_ast/test_compiler.py](tests/_ast/test_compiler.py)
- [tests/_ast/test_sql_visitor.py](tests/_ast/test_sql_visitor.py)
- [tests/_ast/test_visitor.py](tests/_ast/test_visitor.py)
- [tests/_islands/snapshots/body-dependencies.txt](tests/_islands/snapshots/body-dependencies.txt)
- [tests/_islands/snapshots/header.txt](tests/_islands/snapshots/header.txt)
- [tests/_islands/snapshots/html-payload.txt](tests/_islands/snapshots/html-payload.txt)
- [tests/_islands/snapshots/html.txt](tests/_islands/snapshots/html.txt)
- [tests/_islands/snapshots/notebook-dependencies.txt](tests/_islands/snapshots/notebook-dependencies.txt)
- [tests/_islands/test_island_generator.py](tests/_islands/test_island_generator.py)
- [tests/_pyodide/test_pyodide_session.py](tests/_pyodide/test_pyodide_session.py)
- [tests/_runtime/test_context.py](tests/_runtime/test_context.py)
- [tests/_runtime/test_dataflow.py](tests/_runtime/test_dataflow.py)
- [tests/_runtime/test_dataflow_cases.py](tests/_runtime/test_dataflow_cases.py)
- [tests/_runtime/test_runtime.py](tests/_runtime/test_runtime.py)
- [tests/_utils/test_asyncio_utils.py](tests/_utils/test_asyncio_utils.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_api.py](tests/test_api.py)
- [tests/utils.py](tests/utils.py)

</details>



## Purpose and Scope

This page documents marimo's browser-based kernel execution leveraging [Pyodide](https://pyodide.org) and WebAssembly (WASM), enabling fully client-side Python notebook execution without a backend server. It details the core classes `PyodideSession` and `PyodideBridge`, runtime patches applied to adapt Python and the kernel for WASM, use of the `micropip` package manager in the browser, and the "islands" embedding runtime that allows marimo notebooks to be embedded into arbitrary web pages with persistent WASM workers. It also briefly covers standalone WASM HTML export for offline sharing.

## Overview

Marimo's WASM execution mode uses Pyodide, a CPython port compiled to WebAssembly, to run notebooks entirely in the client browser. This:

- Provides a **serverless environment** for interactive notebooks with no backend Python server needed.
- Enables **WASM exports** where a notebook plus Pyodide runtime is bundled into a single HTML file that runs anywhere.
- Integrates with **micropip**, the Pyodide package installer, for runtime package management.
- Supports reactive dataflow kernel execution with marimo's standard `Kernel` class patched for WASM constraints.
- Implements a robust asynchronous command queuing system inside the browser runtime.
- Offers the **islands embedding runtime** for integrating notebooks as interactive web components preserving Pyodide workers across page navigation.

Sources:  
[marimo/_pyodide/pyodide_session.py:1-140](), [marimo/_pyodide/pyodide_session.py:167-194](), [frontend/src/core/wasm/worker/bootstrap.ts:33-187](), [frontend/src/core/islands/main.ts:1-95]()

---

## 1. PyodideSession: Browser-based Kernel Session

### Key Responsibilities

The `PyodideSession` class orchestrates a kernel session running inside Pyodide within the browser WASM environment. It manages lifecycle, incoming requests, message serialization, and adapts kernel internals to the constraints of WASM.

- Contains multiple asynchronous queues wrapped in `AsyncQueueManager` for handling different command types concurrently and with priority.
- Parses JSON-encoded control commands from the frontend UI, deserializing them into typed marimo command objects.
- Routes kernel output and notifications asynchronously back to frontend consumers.
- Supports runtime user configuration changes.
- Provides a way to discover package dependencies from notebook code metadata for installing via micropip at runtime.

### Internal Architecture and Data Flow:

```mermaid
graph TB
  subgraph Browser Runtime (Pyodide WASM)
    PSession[PyodideSession]
    AsyncQMgr["AsyncQueueManager<br/>control_queue, set_ui_element_queue,<br/>completion_queue, input_queue"]
    Kernel["Kernel (marimo/_runtime/runtime.py)"]
    PStreams["I/O Streams:<br/>PyodideStdout, PyodideStderr, PyodideStdin"]
    FileSys["OSFileSystem (pyodide adapted)"]
  end

  subgraph Frontend JS
    Frontend["React frontend & PyodideBridge"]
  end

  Frontend -->|JSON commands| PSession
  PSession --> AsyncQMgr
  AsyncQMgr --> Kernel
  Kernel --> PStreams
  Kernel --> FileSys
  PStreams --> Frontend
  PSession --> Frontend
```

- The frontend sends JSON commands via `PyodideBridge.put_control_request`.  
- `PyodideSession` deserializes these and places them into the appropriate command queue inside `AsyncQueueManager`.  
- Concurrent async loops pull commands and invoke the kernel's handler logic.  
- Kernel I/O streams (`PyodideStdout`, etc.) are patched to forward stdout/stderr to the frontend.  
- A virtual filesystem `OSFileSystem` adapted for Pyodide supports file persistence.

Sources: [marimo/_pyodide/pyodide_session.py:83-140](), [marimo/_pyodide/pyodide_session.py:156-163]()  

### Command Processing and Queue Management

`PyodideSession` organizes commands into four queues:

| Queue Name            | Purpose                                                       |
|-----------------------|---------------------------------------------------------------|
| `control_queue`        | Primary command queue for kernel control commands (exec, UI) |
| `set_ui_element_queue` | Batched UI element update commands for optimized dispatch     |
| `completion_queue`     | Handles code completion requests and other out-of-band cmds   |
| `input_queue`          | Queue for input strings when Python code requests user input  |

Commands flow from the frontend to these queues, then the kernel processes them asynchronously.

**Example Sequence: Command Dispatch**

```mermaid
sequenceDiagram
  participant FE as Frontend JS
  participant Sess as PyodideSession
  participant QMgr as AsyncQueueManager
  participant K as Kernel 

  FE->>Sess: put_control_request(JSON string)
  Sess->>QMgr: enqueue command into control_queue
  QMgr->>K: await handle_message(command)
  K->>K: Evaluate code or take action
  K->>FE: kernelMessage output or notification
```

### Runtime Modes

- **EDIT Mode:** Interactive with `stdin` enabled (supports Python `input()`), `MarimoPdb` debugger enabled.  
- **RUN Mode:** Non-interactive, no input, no debugger (suited for executed notebooks with hidden code).  

This mode selection controls stream wiring and kernel behavior.

Sources: [marimo/_pyodide/pyodide_session.py:33-44](), [marimo/_pyodide/pyodide_session.py:156-163]()

---

## 2. PyodideBridge API: JS-Python Kernel Bridge

`PyodideBridge` is the JavaScript-exposed interface into the Pyodide kernel environment. It allows frontend UI components to communicate with the running Python kernel inside the browser.

### Main Methods and Their Roles

| Method Name           | Description                            | Inputs                             | Outputs                        |
|-----------------------|------------------------------------|----------------------------------|-------------------------------|
| `put_control_request`  | Submit kernel control commands       | JSON string of marimo commands    | None                          |
| `put_input`            | Deliver user input to kernel          | String input                     | None                          |
| `read_code`            | Read notebook source code             | None                            | JSON string of `ReadCodeResponse` |
| `save`                 | Save notebook data                   | JSON string `SaveNotebookRequest`| None                          |
| `format`               | Request code formatting              | JSON string `FormatCellsRequest` | JSON string `FormatResponse`   |
| `list_files`           | Get list of virtual files            | JSON string `FileListRequest`    | JSON string `FileListResponse`|
| `export_html`          | Export notebook as standalone HTML   | JSON string `ExportAsHTMLRequest`| HTML string                   |

All communication uses the `msgspec` encoder/decoder for efficient type-safe JSON serialization.

Sources: [marimo/_pyodide/pyodide_session.py:246-412]()

---

## 3. Package Management in WASM Using Micropip

### Dependency Discovery via PEP 723 Inline Metadata

Since Pyodide runs in a browser sandbox with no pip available traditionally, packages are installed at runtime using micropip. `PyodideSession.find_packages()` extracts dependencies declared in the notebook code by:

- Parsing inline PEP 723 script metadata (comments starting with `# [script]`) via `PyProjectReader.from_script()`.
- Filtering and selecting only dependencies compatible with the WASM environment (e.g. entries with the platform `emscripten`).
- Stripping extras and version specifications to produce simple package names.

```mermaid
graph LR
  NotebookCode["Notebook code with PEP 723 script metadata"]
  PyProjectReader["PyProjectReader.from_script()"]
  FilterDeps["Filter platform-specific dependencies for WASM"]
  StripName["strip_requirement_name()"]
  PackageList["Clean package names for micropip installation"]

  NotebookCode --> PyProjectReader --> FilterDeps --> StripName --> PackageList
```

### Runtime Package Installation using Micropip

At runtime, the JavaScript environment calls micropip's Python API to install these packages inside Pyodide. This allows users to import many PyPI packages compatible with Pyodide for WASM notebooks.

Sources: [marimo/_pyodide/pyodide_session.py:167-194](), [marimo/_utils/inline_script_metadata.py:1-50]()

---

## 4. WASM Kernel Initialization and Runtime Patching

### Initialization Flow

The private function `_launch_pyodide_kernel()` bootstraps the marimo kernel inside the Pyodide WASM environment:

1. **Runtime Patches:** Applies WASM-specific patches via functions:
   - `patch_pyodide_networking()` to enable HTTP support inside WASM using `pyodide-http`.
   - `patch_recursion_limit(1000)` to increase recursion limits suitable for WASM stack constraints.
   - `patch_main_module()` patches `__main__` module attributes and wraps input handling.

2. **Stream Setup:** Creates `PyodideStdout`, `PyodideStderr`, and `PyodideStdin` streams to capture output and input asynchronously, routed to frontend.

3. **Kernel Instantiation:** Constructs the marimo `Kernel` (`marimo/_runtime/runtime.py`), which retains reactive execution and handles command processing.

4. **Async Processing Loops:** Runs two main concurrent tasks inside a `RestartableTask`:
   - **listen_messages:** Continuously dequeues commands from `control_queue` and processes them, with batching for UI update commands.
   - **listen_completion:** Processes `completion_queue` commands asynchronously, fetching code completions.

```mermaid
graph TB
  Launch["_launch_pyodide_kernel()"]
  Patches["Runtime patches:<br/>patch_pyodide_networking(), patch_recursion_limit(), patch_main_module()"]
  Streams["Setup I/O Streams:<br/>PyodideStdout, PyodideStderr, PyodideStdin"]
  KernelInit["Kernel initialization (marimo/_runtime/runtime.py)"]
  AsyncLoops["RestartableTask managing async loops:<br/>listen_messages(), listen_completion()"]

  Launch --> Patches --> Streams --> KernelInit --> AsyncLoops
```

### Patch Details

- **Networking Patch:** Enables HTTP(s) support through `pyodide-http` polyfill.
- **Recursion Limit:** Set to 1000 to prevent stack overflow in deep recursions.
- **Input Redirection:** `input()` calls in Python are overridden to asynchronously await inputs from the browser input queue.

These patches adapt Python and the kernel to function smoothly in the WASM environment.

Sources: [marimo/_pyodide/pyodide_session.py:415-508](), [marimo/_runtime/patches.py:25-75]()

---

## 5. Islands Embedding Runtime

### Purpose

The **islands runtime** allows marimo notebooks to be embedded as interactive widgets ("islands") inside arbitrary web applications. The runtime preserves the Pyodide WASM kernel session across page navigations, enabling efficient reuse without full reloads.

### Architecture

```mermaid
graph TB
  subgraph Browser Sandbox
    IslandsBridge["IslandsPyodideBridge (bridge.tsx)"]
    IslandsWorker["Web Worker running <br> Pyodide + Kernel"]
    IslandsComponents["Marimo Islands Components"]
  end

  subgraph Host Webpage
    EmbeddedIslands["<marimo-island> custom elements on the page"]
  end

  EmbeddedIslands --> IslandsBridge
  IslandsBridge --> IslandsWorker

  IslandsWorker --> IslandsBridge
  IslandsBridge --> IslandsComponents
```

- The bridge (`IslandsPyodideBridge`) handles communication between embedded islands in the host page and the Pyodide kernel running inside a Web Worker.
- Each `<marimo-island>` corresponds to a notebook app instance, which can be payload-backed (loaded fully from embedded data) or code-backed (loading notebook code).
- The runtime manages lifecycle: initialization, session creation, stopping apps, and replacing with new apps for dynamic navigation.

### Isolation and Persistence Features

- Pyodide worker is persistent across page navigation events, reducing overhead.
- Messages flow bidirectionally between islands in the DOM and the running kernel.
- Islands runtime enables integration with static site generators or SPAs to embed notebook fragments seamlessly.

Sources: [frontend/src/core/islands/main.ts:1-95](), [frontend/src/core/islands/worker/worker.tsx:1-226]()

---

## 6. Standalone WASM HTML Export

Marimo can export notebooks as fully self-contained HTML files that include:

- Notebook code as Python cells.
- Embedded Pyodide WASM runtime and Python environment loader.
- Virtual file sources inlined as Base64 blobs.
- Bundled required packages.
- Export configuration metadata.

### Export Workflow

```mermaid
graph TB
  Notebook[".py notebook file"]
  ExportRequest["ExportAsHTMLRequest (config, metadata)"]
  Exporter["Exporter (marimo/_server/export/exporter.py)"]

  Exporter --> PyodideRuntimeBundle["Bundle Pyodide WASM runtime and dependencies"]
  Exporter --> Dependencies["Extract and inline package dependencies"]
  Exporter --> InlineVirtualFiles["Inline virtual files as Base64 blobs"]
  Exporter --> HTMLTemplate["Render self-contained WASM HTML output"]

  Notebook --> Exporter
  ExportRequest --> Exporter
  Exporter --> HTMLFile["Standalone WASM HTML notebook file"]
```

- The generated HTML can be opened offline in any modern browser.
- Data files (e.g. CSV, Parquet) can be packaged by placing them nearby in a `public` folder before export.
- Enables static hosting and sharing interactive notebooks without backend support.

Sources: [marimo/_pyodide/pyodide_session.py:392-401](), [marimo/_server/models/export.py:30-38]()

---

## Summary

Marimo's Pyodide, WASM, and islands integration allows:

- Fully interactive notebooks running entirely in browser WASM environments with no server.
- Dynamic package management during runtime inside Pyodide using micropip and dependency metadata discovery.
- A reactive kernel that works with asynchronous command queues compatible with browser event loops.
- Embedding notebooks as interactive islands inside arbitrary web pages, with persistent WASM workers.
- Exporting notebooks to standalone HTML files, bundling all code, dependencies, and data for offline use.

This architecture makes marimo a flexible reactive Python notebook system suitable for serverless environments, client-side interactivity, and versatile embedding scenarios.

---

# References and Sources

- marimo/_pyodide/pyodide_session.py:1-140  
- marimo/_pyodide/pyodide_session.py:156-163  
- marimo/_pyodide/pyodide_session.py:167-194  
- marimo/_pyodide/pyodide_session.py:415-508  
- marimo/_runtime/patches.py:1-75  
- frontend/src/core/wasm/worker/bootstrap.ts:33-187  
- frontend/src/core/islands/main.ts:1-95  
- frontend/src/core/islands/worker/worker.tsx:1-226  
- marimo/_utils/inline_script_metadata.py:1-50  
- marimo/_server/export/exporter.py:1-50  
- marimo/_server/models/export.py:30-38

---

# Page: Static HTML Export

# Static HTML Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/query_params.md](docs/api/query_params.md)
- [docs/guides/deploying/programmatically.md](docs/guides/deploying/programmatically.md)
- [frontend/src/components/debugger/__tests__/debugger-code.test.tsx](frontend/src/components/debugger/__tests__/debugger-code.test.tsx)
- [frontend/src/components/debugger/debugger-code.tsx](frontend/src/components/debugger/debugger-code.tsx)
- [frontend/src/components/editor/output/console/ConsoleOutput.tsx](frontend/src/components/editor/output/console/ConsoleOutput.tsx)
- [frontend/src/components/editor/output/console/__tests__/ConsoleOutput.test.tsx](frontend/src/components/editor/output/console/__tests__/ConsoleOutput.test.tsx)
- [frontend/src/core/config/feature-flag.tsx](frontend/src/core/config/feature-flag.tsx)
- [frontend/src/hooks/__tests__/useInputHistory.test.tsx](frontend/src/hooks/__tests__/useInputHistory.test.tsx)
- [frontend/src/hooks/useInputHistory.ts](frontend/src/hooks/useInputHistory.ts)
- [marimo/_cli/cli.py](marimo/_cli/cli.py)
- [marimo/_cli/export/commands.py](marimo/_cli/export/commands.py)
- [marimo/_cli/sandbox.py](marimo/_cli/sandbox.py)
- [marimo/_convert/common/dom_traversal.py](marimo/_convert/common/dom_traversal.py)
- [marimo/_export/_limits.py](marimo/_export/_limits.py)
- [marimo/_export/_nbconvert.py](marimo/_export/_nbconvert.py)
- [marimo/_export/exporter.py](marimo/_export/exporter.py)
- [marimo/_export/file.py](marimo/_export/file.py)
- [marimo/_export/requests.py](marimo/_export/requests.py)
- [marimo/_schemas/export.py](marimo/_schemas/export.py)
- [marimo/_server/api/deps.py](marimo/_server/api/deps.py)
- [marimo/_server/api/endpoints/assets.py](marimo/_server/api/endpoints/assets.py)
- [marimo/_server/api/endpoints/export.py](marimo/_server/api/endpoints/export.py)
- [marimo/_server/api/endpoints/files.py](marimo/_server/api/endpoints/files.py)
- [marimo/_server/api/lifespans.py](marimo/_server/api/lifespans.py)
- [marimo/_server/asgi.py](marimo/_server/asgi.py)
- [marimo/_server/models/models.py](marimo/_server/models/models.py)
- [marimo/_server/print.py](marimo/_server/print.py)
- [marimo/_server/start.py](marimo/_server/start.py)
- [marimo/_session/state/serialize.py](marimo/_session/state/serialize.py)
- [marimo/_session/state/session_view.py](marimo/_session/state/session_view.py)
- [marimo/_smoke_tests/_matplotlib/with_slider.py](marimo/_smoke_tests/_matplotlib/with_slider.py)
- [marimo/_smoke_tests/custom_server/my_server.py](marimo/_smoke_tests/custom_server/my_server.py)
- [marimo/_smoke_tests/inline_theme_dark.py](marimo/_smoke_tests/inline_theme_dark.py)
- [marimo/_utils/inline_script_metadata.py](marimo/_utils/inline_script_metadata.py)
- [marimo/_utils/requests.py](marimo/_utils/requests.py)
- [tests/_cli/test_cli.py](tests/_cli/test_cli.py)
- [tests/_cli/test_cli_export.py](tests/_cli/test_cli_export.py)
- [tests/_cli/test_sandbox.py](tests/_cli/test_sandbox.py)
- [tests/_convert/common/test_dom_traversal.py](tests/_convert/common/test_dom_traversal.py)
- [tests/_export/test_export_images.py](tests/_export/test_export_images.py)
- [tests/_export/test_exporter.py](tests/_export/test_exporter.py)
- [tests/_runtime/watch/test_watch.py](tests/_runtime/watch/test_watch.py)
- [tests/_server/api/endpoints/test_assets.py](tests/_server/api/endpoints/test_assets.py)
- [tests/_server/api/endpoints/test_export.py](tests/_server/api/endpoints/test_export.py)
- [tests/_server/api/endpoints/test_files.py](tests/_server/api/endpoints/test_files.py)
- [tests/_server/api/endpoints/test_requires_decorator.py](tests/_server/api/endpoints/test_requires_decorator.py)
- [tests/_server/mocks.py](tests/_server/mocks.py)
- [tests/_server/test_asgi.py](tests/_server/test_asgi.py)
- [tests/_server/test_session_manager.py](tests/_server/test_session_manager.py)
- [tests/_session/state/test_serialize_session.py](tests/_session/state/test_serialize_session.py)
- [tests/_session/state/test_serialize_session_missing_type.py](tests/_session/state/test_serialize_session_missing_type.py)
- [tests/_session/state/test_session_view.py](tests/_session/state/test_session_view.py)
- [tests/_utils/test_inline_script_metadata.py](tests/_utils/test_inline_script_metadata.py)

</details>



## Purpose and Scope

This page documents marimo's static HTML export subsystem, which is responsible for generating standalone HTML files representing notebooks with all their code, outputs, configuration, and embedded assets. These static exports can serve as read-only snapshots of notebook results or fully interactive notebooks powered by WASM-enabled Python execution in the browser. This document details the implementation of the `Exporter` class, supported export formats (HTML, IPYNB, Script, Markdown, PDF, WASM), export API endpoints, virtual file inlining techniques, the run-then-export procedure, and background auto-export tasks.

---

## System Overview

The static HTML export system centers on the `Exporter` class defined in `marimo/_server/export/exporter.py` ([93-420]()), which encapsulates logic to generate complete standalone HTML files for marimo notebooks.

### `Exporter` Class Responsibilities

- **Serialization**:  
  - `serialize_session_view()` serializes the current session's cell outputs and console logs [exporter.py:115-119]().  
  - `serialize_notebook()` serializes notebook code, cell metadata, and layout [exporter.py:120]().

- **Configuration merging**: Embeds user display and application configuration into the export for consistent frontend rendering [exporter.py:112]().

- **Virtual file inlining**: Uses `_inline_virtual_files()` to base64-encode and embed virtual files (images, audio, video) as data URIs within HTML [exporter.py:123-125]().

- **Reference Frontend Assets**: Uses external assets typically served from a CDN or packaged with marimo [exporter.py:69]().

- **Includes Custom CSS and Head HTML** using template mechanisms [templates.py:214-250]().

### Important Constants in `Exporter`

| Constant Name              | Value                          | Description                                         |
|---------------------------|--------------------------------|-----------------------------------------------------|
| `VIRTUAL_FILE_ALLOWED_TAGS`  | `{"img", "audio", "video"}`    | HTML tags eligible for virtual file inlining        |
| `VIRTUAL_FILE_ALLOWED_ATTRS` | `{"src"}`                      | Attributes inspected for virtual file URLs          |
| `VIRTUAL_FILE_URL_PREFIX`    | `"/@file/"`                    | URL prefix to identify virtual files in HTML output |
| `VIRTUAL_FILE_URL_PATTERN`   | `"./@file/"`                   | URL pattern searched within HTML to inline files    |
| `MAX_INLINE_FILE_BYTES`      | 10 * 1024 * 1024 (10 MB)       | Maximum file size allowed for inlining as data URI  |

---

### Supported Export Formats

| Format       | Description                                                                                       |
|--------------|-------------------------------------------------------------------------------------------------|
| **HTML**     | Static standalone HTML snapshot including pre-computed outputs                                  |
| **IPYNB**    | Jupyter notebook `.ipynb` export                                                               |
| **Script**   | Export as pure Python `.py` script                                                              |
| **Markdown** | Export notebook as Markdown with code blocks                                                    |
| **PDF**      | Export to PDF either via nbconvert or browser-based WebPDF method                               |
| **WASM**     | Interactive WASM-powered notebook embeddable in HTML with in-browser Python execution (Pyodide) |

---

### Static Export Architecture Diagram

```mermaid
graph TB
    subgraph "Export Types"
        ExportHTML["export_as_html()"]
        ExportWASM["export_as_wasm()"]
        ExportIPYNB["export_as_ipynb()"]
        ExportPDF["export_as_pdf()"]
        ExportScript["export_as_script()"]
        ExportMD["export_as_md()"]
    end
    
    subgraph "Core Components"
        Exporter["Exporter<br/>marimo/_server/export/exporter.py:93-420"]
        SessionView["SessionView<br/>cell outputs & state"]
        InternalApp["InternalApp<br/>Notebook definition"]
        Templates["Template Functions<br/>static_notebook_template() / wasm_notebook_template()"]
    end
    
    subgraph "Support Systems"
        VirtualFiles["Virtual File Inlining<br/>_inline_virtual_files()"]
        Serialization["serialize_session_view() & serialize_notebook()"]
        ConfigMerge["Config Merging<br/>_prepare_display_config()"]
    end
    
    Exporter --> ExportHTML
    Exporter --> ExportWASM
    Exporter --> ExportIPYNB
    Exporter --> ExportPDF
    Exporter --> ExportScript
    Exporter --> ExportMD
    
    ExportHTML --> SessionView
    ExportHTML --> InternalApp
    ExportHTML --> Templates
    ExportHTML --> VirtualFiles
    ExportHTML --> Serialization
    ExportHTML --> ConfigMerge
    
    ExportWASM --> InternalApp
    ExportWASM --> Templates
    ExportWASM --> ConfigMerge
```

**Sources**: [marimo/_server/export/exporter.py:93-420](), [marimo/_server/export/__init__.py:94-186](), [marimo/_server/templates/templates.py:214-250](), [marimo/_convert/common/dom_traversal.py:53-124]()

---

## Run-Then-Export Flow

For export formats that embed executed cell outputs (HTML, IPYNB, PDF), marimo internally runs the entire notebook before generating the export to ensure that outputs are fully captured and included.

This is managed by `run_app_until_completion()` ([marimo/_server/export/__init__.py:385-485]()), which:

- Launches the notebook session with autorun configuration.  
- Consumes execution notification events in a headless manner.  
- Collects outputs and console logs.  
- Detects execution errors.

### Run-Until-Completion Notification Consumer

The `RunUntilCompletionSessionConsumer` ([marimo/_server/export/__init__.py:397-453]()) listens to session notifications during execution:

- Prints cell stdout and stderr directly to the terminal unless `quiet=True`.
- Watches for unexpected errors (`UnexpectedErrorNotification`).
- Sets an internal event when a `CompletedRunNotification` is received.
- Returns a final immutable `SessionView` capturing the post-run session state.

### Sequence Diagram: Run-Then-Export Flow

```mermaid
sequenceDiagram
    participant CLI as "marimo export html"
    participant Export as "run_app_then_export_as_html"
    participant Runner as "run_app_until_completion"
    participant Session as "SessionImpl"
    participant Consumer as "RunUntilCompletionSessionConsumer"
    participant Exporter as "Exporter.export_as_html"
    
    CLI->>Export: Start export
    Export->>Runner: Execute notebook
    
    Runner->>Session: Create session with autorun config
    Runner->>Consumer: Attach consumer
    Session->>Session: instantiate() - run all cells
    
    loop Cell Execution
        Session->>Consumer: notify(CellNotification)
        Consumer->>Consumer: Print console logs to stderr
    end
    
    Session->>Consumer: notify(CompletedRunNotification)
    Consumer->>Runner: Set completion event
    
    Runner->>Export: Return (session_view, did_error)
    Export->>Exporter: Generate HTML export
    Exporter->>CLI: Return final static HTML string
```

**Sources**: [marimo/_server/export/__init__.py:385-520](), [marimo/_cli/export/commands.py:233-241]()

---

## Virtual Files Inlining

Notebooks often generate virtual files during execution, such as dynamically generated images, audio, or video. To produce fully standalone static exports, these files must be embedded directly inside the exported HTML.

### Inlining Implementation

- The method `_inline_virtual_files(session_view, internal_app)` ([exporter.py:123-125]()) processes the notebook's HTML output.
- It searches for virtual file URLs prefixed with `./@file/` which indicate virtual files.
- Using `replace_virtual_files_with_data_uris()` from `marimo/_convert/common/dom_traversal.py`, it traverses the HTML DOM, detects tags like `img`, `audio`, and `video`, and replaces their `src` attributes pointing to virtual files with embedded base64 data URIs.
- Enforces a maximum inline file size of 10 MB (`MAX_INLINE_FILE_BYTES`) to prevent bloating the output.
- Virtual files not referenced explicitly as DOM nodes are serialized in a fallback dictionary `files` and injected as a JSON object under the global `window.__MARIMO_STATIC__.files` in the HTML to support programmatic access or dynamic use [templates.py:245-249]().

### Allowed HTML Tags and Attributes

| Parameter              | Value                 |
|------------------------|-----------------------|
| Allowed Tags           | `img`, `audio`, `video` |
| Allowed Attributes     | `src`                 |
| Virtual File URL Prefix| `./@file/`            |
| Max Inline File Size   | 10 MB                 |

### Result

Exports become independent of any external asset files, improving portability and ease of sharing.

**Sources**: [marimo/_server/export/exporter.py:72-125](), [marimo/_convert/common/dom_traversal.py:53-124](), [marimo/_server/templates/templates.py:245-249]()

---

## Export API Endpoints

The export functionality is exposed via backend HTTP API endpoints implemented in `marimo/_server/api/endpoints/export.py`. These endpoints provide the following:

- **Export routes** such as `/api/export/html`, `/api/export/ipynb`, `/api/export/pdf`, `/api/export/script`, `/api/export/markdown`, and `/api/export/html-wasm`.
- Each export endpoint processes input requests with options, executes or serializes the notebook accordingly, and returns the export result as a downloadable file.
- Virtual files are served through `/@file/{filename_and_length}` routes, which provide virtual file content on demand [openapi/src/api.ts:10-54]().

**Sources**: [marimo/_server/api/endpoints/export.py:115-190](), [marimo/_cli/export/commands.py:63-637]()

---

## Auto-Export Background Tasks

Marimo supports automatic background export, enabling notebook snapshots to be updated automatically on file saving or changes. This feature is managed by the `AutoExporter` class located in [marimo/_server/export/exporter.py:422-481]().

### `AutoExporter` Class

- Runs export operations asynchronously via a `ThreadPoolExecutor`.
- Checks whether exports contain changes before overwriting files (deduplication).
- Creates auxiliary directories `.marimo/` next to notebooks for storing related static assets.
- Supports continuous exporting to static HTML or other formats.

### Background Task Data Flow

```mermaid
graph LR
    subgraph "Server Process"
        Session["SessionImpl"]
        SessionView["SessionView"]
        AutoExporter["AutoExporter"]
    end
    
    subgraph "File System"
        NotebookFile["notebook.py"]
        ExportDir[".marimo/"]
        StaticHTMLFile["notebook.html"]
    end
    
    Session -- triggers --> AutoExporter
    AutoExporter -- checks --> SessionView
    AutoExporter -- reads --> NotebookFile
    AutoExporter -- creates --> ExportDir
    AutoExporter -- writes --> StaticHTMLFile
```

This architecture allows efficient, automated export workflows integrated with saving and editing workflows.

**Sources**: [marimo/_server/export/exporter.py:422-481](), [marimo/_server/api/endpoints/export.py:119-190]()

---

## Export Formats and Commands

Marimo supports a range of export formats accessible through CLI commands (`marimo export`) and backend server APIs.

| Format     | CLI Command                  | Exporter Method or Function              | Description                                        |
|------------|-----------------------------|-----------------------------------------|--------------------------------------------------|
| HTML       | `marimo export html`         | `run_app_then_export_as_html()`           | Full notebook with embedded cell outputs and optional code inclusion [commands.py:172]() |
| WASM       | `marimo export html-wasm`    | `export_as_wasm()`                        | Interactive HTML with embedded WASM Python runtime including Pyodide-based execution [commands.py:481]() |
| IPYNB      | `marimo export ipynb`        | `export_as_ipynb()`                       | Export compatible Jupyter `.ipynb` notebook format [commands.py:363]() |
| Script     | `marimo export script`       | `export_as_script()`                      | Export pure Python script file (.py) [commands.py:255]() |
| Markdown   | `marimo export md`           | `export_as_md()`                         | Export notebook to Markdown including code and text [commands.py:285]() |
| PDF        | `marimo export pdf`           | `run_app_then_export_as_pdf()`             | Exports PDF via nbconvert with fallback WebPDF render through Chromium [commands.py:537]() |

### PDF Export Strategies

PDF generation tries several methods to maximize compatibility and output quality:

1. **Standard PDF**: uses Jupyter nbconvert with Pandoc and LaTeX if installed.
2. **WebPDF**: renders notebook HTML inside Chromium (via Playwright), printing to PDF.
3. **Presets**: supports different PDF layout presets as enumerated by `ExportPDFPreset` (document, slides) [export.py:38-39]().

---

## Summary Table: Important Classes and Functions

| Name                              | Role/Description                                               | Location                                  |
|----------------------------------|----------------------------------------------------------------|-------------------------------------------|
| `Exporter`                       | Core HTML export logic including serialization and virtual file inlining | [marimo/_server/export/exporter.py:93-420]() |
| `run_app_until_completion`       | Runs notebook headlessly and returns `SessionView` with outputs | [marimo/_server/export/__init__.py:385-485]() |
| `RunUntilCompletionSessionConsumer` | Headless session consumer capturing outputs during run          | [marimo/_server/export/__init__.py:397-453]() |
| `_inline_virtual_files`           | Inlines virtual files as base64 data URIs inside exported HTML  | [marimo/_server/export/exporter.py:123-125]() |
| `AutoExporter`                   | Runs background export tasks to update static exports            | [marimo/_server/export/exporter.py:422-481]() |
| `static_notebook_template`       | Template function rendering full static HTML export              | [marimo/_server/templates/templates.py:318]() |

---

## Detailed Data Flow

```mermaid
flowchart TD
    A[User CLI: `marimo export html`] --> B[run_app_then_export_as_html()]
    B --> C[run_app_until_completion()]
    C --> D[SessionImpl: Runs notebook cells]
    D --> E[RunUntilCompletionSessionConsumer: Captures outputs, logs]
    E --> C
    C --> F[(SessionView with outputs and states)]
    F --> G[Exporter: export_as_html()]
    G --> H[_inline_virtual_files()]
    H --> I[HTML with embedded base64 virtual files]
    G --> J[Invoke static_notebook_template() for final HTML]
    J --> K[Output static HTML string]
    K --> L[CLI returns/exported file]
```

---

## Summary

The static HTML export module empowers marimo to generate portable snapshots or interactive WASM-enabled notebook HTML artifacts. It serializes notebook states, inlines virtual assets efficiently, merges user configuration, and supports versatile export formats via CLI and API. The run-then-export flow ensures exports reflect up-to-date execution results, and the background auto-export capability facilitates seamless continuous export integrations ideal for publishing and sharing.

**Sources**:  
- [marimo/_server/export/exporter.py:93-481]()  
- [marimo/_server/export/__init__.py:385-520]()  
- [marimo/_server/templates/templates.py:210-320]()  
- [marimo/_convert/common/dom_traversal.py:53-124]()  
- [marimo/_server/api/endpoints/export.py:115-190]()  
- [marimo/_cli/export/commands.py:63-637]()

---

# Page: Module Auto-Reloading and File Watching

# Module Auto-Reloading and File Watching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [docs/guides/testing/pytest.md](docs/guides/testing/pytest.md)
- [examples/ui/button.py](examples/ui/button.py)
- [frontend/src/plugins/plugins.ts](frontend/src/plugins/plugins.ts)
- [marimo/__init__.py](marimo/__init__.py)
- [marimo/_ast/pytest.py](marimo/_ast/pytest.py)
- [marimo/_output/builder.py](marimo/_output/builder.py)
- [marimo/_plugins/ui/__init__.py](marimo/_plugins/ui/__init__.py)
- [marimo/_runtime/context/filename.py](marimo/_runtime/context/filename.py)
- [marimo/_runtime/pytest.py](marimo/_runtime/pytest.py)
- [marimo/_runtime/reload/autoreload.py](marimo/_runtime/reload/autoreload.py)
- [marimo/_runtime/reload/manager.py](marimo/_runtime/reload/manager.py)
- [marimo/_runtime/reload/module_watcher.py](marimo/_runtime/reload/module_watcher.py)
- [marimo/_runtime/runner/by_refs.py](marimo/_runtime/runner/by_refs.py)
- [marimo/_runtime/watch/__init__.py](marimo/_runtime/watch/__init__.py)
- [marimo/_runtime/watch/_directory.py](marimo/_runtime/watch/_directory.py)
- [marimo/_runtime/watch/_file.py](marimo/_runtime/watch/_file.py)
- [marimo/_runtime/watch/_path.py](marimo/_runtime/watch/_path.py)
- [marimo/_smoke_tests/run_button.py](marimo/_smoke_tests/run_button.py)
- [tests/_ast/cell_data/named_cells.py](tests/_ast/cell_data/named_cells.py)
- [tests/_ast/test_cell.py](tests/_ast/test_cell.py)
- [tests/_ast/test_pytest.py](tests/_ast/test_pytest.py)
- [tests/_ast/test_pytest_scoped.py](tests/_ast/test_pytest_scoped.py)
- [tests/_output/test_builder.py](tests/_output/test_builder.py)
- [tests/_runtime/reload/reload_test_utils.py](tests/_runtime/reload/reload_test_utils.py)
- [tests/_runtime/reload/test_autoreload.py](tests/_runtime/reload/test_autoreload.py)
- [tests/_runtime/reload/test_module_watcher.py](tests/_runtime/reload/test_module_watcher.py)
- [tests/_runtime/script_data/contains_tests.py](tests/_runtime/script_data/contains_tests.py)
- [tests/_runtime/test_notebook_filename.py](tests/_runtime/test_notebook_filename.py)
- [tests/_runtime/test_pytest_runtime.py](tests/_runtime/test_pytest_runtime.py)
- [tests/snapshots/api.txt](tests/snapshots/api.txt)

</details>



marimo provides two distinct but complementary mechanisms to react to external changes in the filesystem and imported Python modules:

- **Module Auto-Reloading**: Automatically detects changes in Python modules imported by notebook cells and marks dependent cells as stale, optionally triggering re-execution.

- **Filesystem Reactivity (`mo.watch`)**: Enables explicit reactive tracking of user-specified files or directories, facilitating cell re-execution based on fine-grained file or directory state changes.

This page documents the implementation details, data flow, and integration of these systems.

---

## 1. Module Auto-Reloading

When a user edits an external `.py` file imported by a marimo notebook, module auto-reloading ensures the notebook reflects those changes without manual reloads or kernel restarts.

### Architecture Overview

The auto-reloading system is orchestrated by the `AutoreloadManager` owned by the `Kernel`. It manages two key entities:

- **`ModuleReloader`**: Detects file changes by checking module modification times, reloads changed modules using `importlib.reload`, and intelligently patches live functions, classes, and properties within those modules to update their code objects.

- **`ModuleWatcher`**: Runs as a background thread, periodically polling the Python interpreter's `sys.modules` to detect changed modules. It uses dependency analysis to find which modules depend on changed ones, associates those modules with notebook cells, and marks those cells as stale or triggers re-execution depending on configuration.

Together they maintain notebook-module synchronization through the following lifecycle steps:

1. `ModuleWatcher` polls `sys.modules` at intervals to detect changed files using the `ModuleReloader`.

2. When changes are detected, `ModuleWatcher` determines which notebook cells imported or depend on those modified modules.

3. Cells depending on changed modules are marked as stale in the reactive execution graph (`DirectedGraph`).

4. In `autorun` mode, stale cells are queued for immediate re-execution.

5. The user configuration option `runtime.auto_reload` controls behavior: `off`, `lazy` (only mark stale), or `autorun` (also re-execute).

### Key Components

| Component               | Description                                                                                              | Location                              |
|-------------------------|----------------------------------------------------------------------------------------------------------|------------------------------------|
| `AutoreloadManager`     | Coordinates reloader and watcher lifecycles, installs hooks to track modules imported by cells.        | `marimo/_runtime/reload/manager.py`[24-82]()  |
| `ModuleReloader`        | Thread-safe reloader; reloads modules and patches objects; caches module dependencies.                   | `marimo/_runtime/reload/autoreload.py`[10-216]() |
| `ModuleWatcher`          | Background thread polling `sys.modules`, detecting changed modules, mapping to cells, marking stale.    | `marimo/_runtime/reload/module_watcher.py`[168-201]()|
| `ModuleDependencyFinder`| Finds module dependencies recursively via `modulefinder.ModuleFinder`.                                  | Part of `ModuleReloader` implementation [autoreload.py:134-174]()|

### Module Dependency Detection

The `_depends_on` function determines if a source module depends on any modified target modules or files by recursively querying module dependencies discovered by the `ModuleDependencyFinder`. It also handles submodule relationships to properly mark packages when nested files change.

This function is used to identify which notebook-imported modules have been impacted transitively by changes to other modules [module_watcher.py:44-77]().

### Configuration Modes

The module watcher behavior depends on the user configuration `runtime.auto_reload` with values:

| Mode      | Behavior                                                                                                     |
|-----------|--------------------------------------------------------------------------------------------------------------|
| `off`     | Disable module watching and reloading entirely.                                                              |
| `lazy`    | Detects changed modules, marks affected cells as stale but does not re-execute automatically.                  |
| `autorun` | Marks affected cells as stale and enqueues them for automatic re-execution immediately.                        |

This lets users balance automatic reactivity with control over execution [manager.py:63-82]().

### Data Flow Diagram: Module Change to Cell Stale Marking

```mermaid
flowchart TD
  subgraph Background Thread
    MW["ModuleWatcher.watch_modules loop"]
    MW -- "1. Polls sys.modules to get current modules" --> Reloader
    Reloader["ModuleReloader.check(sys.modules)"]
    Reloader -- "2. Detect modules with changed .py files" --> MW
  end

  MW -- "3. For each changed module, check dependencies with _depends_on()" --> DependencyCheck[_depends_on(...)]

  DependencyCheck -- "4. Find notebook cells importing or depending on modules" --> Graph["Kernel.DirectedGraph (execution graph)"]

  Graph -- "5. Mark corresponding cells 'stale' for re-execution" --> State["Cell States Stale"]

  State -- "6. If autorun mode, enqueue run for stale cells" --> KernelExec["Kernel.run_stale_cells()"]

  KernelExec -- "7. Notebook frontend notified of stale/rerun state" --> Frontend["Frontend update (via Stream)"]
```

This reactive loop ensures notebook cells referencing any updated external module are flagged for updated execution, maintaining correctness and avoiding stale results.

---

## 2. Filesystem Reactivity (`mo.watch`)

Beyond automatic module reloads, `mo.watch` exposes a reactive API to explicitly track the state of arbitrary files or directories. This allows notebook code to react to changes in datasets, configuration files, or other resources by re-executing dependent notebook cells.

### Core Classes and API

The core abstraction is the `PathState`, a reactive state representation bound to a filesystem path:

| Class             | Usage                                 | Description                                                                                  | Location                          |
|-------------------|-------------------------------------|----------------------------------------------------------------------------------------------|---------------------------------|
| `PathState`       | Internal base class                   | Abstract base for file/directory path watchers; tracks state, uses polling for changes.      | `marimo/_runtime/watch/_path.py`[46-52]() |
| `FileState`       | `watch.file(path: str)`                | Tracks a single file's modification time and content; triggers state update when changed.   | `marimo/_runtime/watch/_path.py`[62-81]() |
| `DirectoryState`  | `watch.directory(path: str)`           | Tracks directory contents; detects added/removed/modified files reactively.                 | `marimo/_runtime/watch/_directory.py` (not shown but referenced) |

These classes emit reactive updates by calling `_set_value()` internally when the filesystem changes, integrating with marimo's reactive cell model.

### Polling and Threading Model

To detect changes, each `PathState` runs a background polling loop inside a `marimo._runtime.threads.Thread`. The threads regularly check the file or directory metadata at a default interval (1 second). Upon detecting any difference from cached snapshots (modification times, directory listings), the reactive state updates trigger re-execution of dependent code.

> Note: This filesystem polling and threading is disabled in Pyodide/WebAssembly environments due to lack of concurrency and filesystem thread support [watch/_path.py:89-94]().

---

### API to Internal Class Mapping Diagram

```mermaid
flowchart LR
    subgraph "Public API (marimo.watch)"
        watch_file["watch.file(path: str)"]
        watch_dir["watch.directory(path: str)"]
    end

    subgraph "Internal State Classes"
        watch_file --> FS["class FileState"]
        watch_dir --> DS["class DirectoryState"]
        FS --> PS["class PathState (base)"]
        DS --> PS
    end

    subgraph "Execution Threads & Polling"
        PS --> Thread["marimo._runtime.threads.Thread"]
        Thread --> PollLoop["_target poll_loop()"]
        PollLoop --> StateUpdate["State._set_value() (reactive state update)"]
    end
```

Users interact with `mo.watch.file()` or `.directory()` to get reactive state objects that drive notebook reactivity on external file changes.

---

## 3. Additional Implementation Details

### Module Reloader Behavior

- The `ModuleReloader` is responsible for safely reloading user code modules while preserving live references through in-place patching. This includes updating function `__code__`, class dictionaries, property getter/setters, and class instances without requiring kernel restarts.

- It uses `modulefinder.ModuleFinder` to discover module dependencies recursively for accurate impact analysis.

- Failed reload attempts are tracked to avoid repeated failures (e.g., syntax errors).

- Caches normalized file paths and exclusion lists to optimize repeated checks [autoreload.py:10-216]().

### File Watching Details

- `PathState` internally manages snapshots of file modification times or directory listings. File changes detected trigger `_set_value()` calls which inform dependent reactive computations.

- Polling is implemented using a thread that sleeps for a configured interval then wakes to poll for changes; thread safety and synchronization are handled internally.

- There is explicit exclusion of module watching in third-party or internal marimo modules to optimize performance [module_watcher.py:79-119]().

### File Change Handlers and Triggers

- The `ModuleWatcher.watch_modules` loop periodically wakes, runs the `ModuleReloader` checks, identifies changed modules/files, maps these to notebook cells, and marks them stale.

- The stale marking triggers notebook scheduling logic — in `autorun` mode, cells are re-run automatically; in `lazy` mode, cells await manual run command.

- Filesystem `mo.watch` states upon detecting change notify the reactive engine to re-evaluate dependent cells immediately.

---

## Summary Table

| Feature                      | Description                                                                                      | Core Classes / Functions                           |
|------------------------------|------------------------------------------------------------------------------------------------|---------------------------------------------------|
| **Module Auto-Reloading**     | Watches imported `.py` files, reloads modules on change, patches live objects, marks cells stale | `AutoreloadManager`, `ModuleReloader`, `ModuleWatcher`, `_depends_on()` |
| **Filesystem Reactivity**     | Provides explicit reactive file/directory state tracking via `mo.watch`                         | `FileState` (`watch.file()`), `DirectoryState` (`watch.directory()`), `PathState` |
| **Threaded Polling**          | Background threads poll filesystem and modules for changes, with debounce and cache management  | `marimo._runtime.threads.Thread`                   |
| **Configurable Auto-Reload** | Supports `off`, `lazy`, `autorun` modes via `runtime.auto_reload` user config                    | Config key and `AutoreloadManager`                 |

Together, these mechanisms ensure marimo notebooks stay in sync seamlessly with changes to external user code modules and arbitrary external files/folders.

---

# References

- **Module watching and reloading:** [marimo/_runtime/reload/module_watcher.py:1-201](), [marimo/_runtime/reload/autoreload.py:10-216](), [marimo/_runtime/reload/manager.py:24-82]()  
- **Filesystem reactive state:** [marimo/_runtime/watch/_path.py:1-112](), [marimo/__init__.py:101-103](), [marimo/_runtime/threads.py:150-170]()  
- **Module watcher tests:** [tests/_runtime/reload/test_module_watcher.py:1-231]()

---

# Page: Embedding in ASGI Apps and Deployment

# 6.5 Embedding in ASGI Apps and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/cli_args.md](docs/api/cli_args.md)
- [docs/api/query_params.md](docs/api/query_params.md)
- [docs/guides/apps.md](docs/guides/apps.md)
- [docs/guides/deploying/programmatically.md](docs/guides/deploying/programmatically.md)
- [docs/guides/scripts.md](docs/guides/scripts.md)
- [examples/running_as_a_script/with_argparse.py](examples/running_as_a_script/with_argparse.py)
- [examples/running_as_a_script/with_simple_parsing.py](examples/running_as_a_script/with_simple_parsing.py)
- [frontend/src/core/config/feature-flag.tsx](frontend/src/core/config/feature-flag.tsx)
- [marimo/_cli/cli_validators.py](marimo/_cli/cli_validators.py)
- [marimo/_cli/envinfo.py](marimo/_cli/envinfo.py)
- [marimo/_cli/tips.py](marimo/_cli/tips.py)
- [marimo/_output/formatters/leafmap_formatters.py](marimo/_output/formatters/leafmap_formatters.py)
- [marimo/_output/formatters/pandas_formatters.py](marimo/_output/formatters/pandas_formatters.py)
- [marimo/_schemas/export.py](marimo/_schemas/export.py)
- [marimo/_server/api/deps.py](marimo/_server/api/deps.py)
- [marimo/_server/api/endpoints/export.py](marimo/_server/api/endpoints/export.py)
- [marimo/_server/api/endpoints/files.py](marimo/_server/api/endpoints/files.py)
- [marimo/_server/api/endpoints/health.py](marimo/_server/api/endpoints/health.py)
- [marimo/_server/api/lifespans.py](marimo/_server/api/lifespans.py)
- [marimo/_server/asgi.py](marimo/_server/asgi.py)
- [marimo/_server/config.py](marimo/_server/config.py)
- [marimo/_server/models/models.py](marimo/_server/models/models.py)
- [marimo/_server/print.py](marimo/_server/print.py)
- [marimo/_server/start.py](marimo/_server/start.py)
- [marimo/_smoke_tests/custom_server/my_server.py](marimo/_smoke_tests/custom_server/my_server.py)
- [marimo/_smoke_tests/series_formatting.py](marimo/_smoke_tests/series_formatting.py)
- [marimo/_utils/health.py](marimo/_utils/health.py)
- [tests/_cli/test_envinfo.py](tests/_cli/test_envinfo.py)
- [tests/_cli/test_tips.py](tests/_cli/test_tips.py)
- [tests/_output/formatters/test_pandas.py](tests/_output/formatters/test_pandas.py)
- [tests/_runtime/watch/test_watch.py](tests/_runtime/watch/test_watch.py)
- [tests/_server/api/endpoints/test_export.py](tests/_server/api/endpoints/test_export.py)
- [tests/_server/api/endpoints/test_files.py](tests/_server/api/endpoints/test_files.py)
- [tests/_server/api/endpoints/test_health.py](tests/_server/api/endpoints/test_health.py)
- [tests/_server/mocks.py](tests/_server/mocks.py)
- [tests/_server/test_asgi.py](tests/_server/test_asgi.py)
- [tests/_server/test_print.py](tests/_server/test_print.py)
- [tests/_server/test_session_manager.py](tests/_server/test_session_manager.py)
- [tests/_server/test_startup_url.py](tests/_server/test_startup_url.py)
- [tests/_utils/test_health_utils.py](tests/_utils/test_health_utils.py)
- [tests/_utils/test_repr.py](tests/_utils/test_repr.py)

</details>



This page documents how marimo notebooks can be embedded within ASGI applications such as FastAPI or Flask, covering the creation of ASGI apps with `create_asgi_app`, mounting notebooks inside existing web frameworks, authentication middleware suitable for embedded deployments, health monitoring endpoints, and best practices for deployment.

---

## 6.5.1 Creating ASGI Applications with `create_asgi_app`

marimo provides a modular and extensible facility to create ASGI applications programmatically using the `create_asgi_app` function. This function returns an instance of `ASGIAppBuilder`, an abstract builder interface designed for flexible composition of multiple notebook apps within a single ASGI application.

### Key Concepts and API

- **`ASGIAppBuilder` Abstract Class:**

  Defined in `marimo/_server/asgi.py`, this class offers the following essential methods:

  - `with_app(path: str, root: str, middleware: list[MiddlewareFactory] | None = None) -> ASGIAppBuilder`  
    Mounts a static notebook app file (e.g., a `.py` notebook) located at the filesystem path `root` on the ASGI app under the URL prefix `path`. Optional middleware can be applied specifically to this app mount.

  - `with_dynamic_directory(path: str, directory: str, validate_callback: ValidateCallback | None = None, middleware: list[MiddlewareFactory] | None = None) -> ASGIAppBuilder`  
    Mounts a dynamic directory containing multiple notebook files served under the route `path`. This allows hosting multiple notebooks dynamically, with an optional `validate_callback` used to authorize or authenticate requests based on the app path and request scope. Middleware can also be applied here.

  - `build() -> ASGIApp`  
    Finalizes and returns the composed ASGI application as a callable.

- **`DynamicDirectoryMiddleware`:**

  This middleware supports dynamic dispatch of requests to notebook applications found in a directory at runtime. It safely checks requested paths to prevent directory traversal attacks and caches instantiated notebook apps for performance. It also implements redirection to trailing-slash URLs for consistency.

### Data Flow

```mermaid
flowchart TD
  create["create_asgi_app()"] --> builder["ASGIAppBuilder"]
  builder --> mount_static["with_app(path, root, middleware)"]
  builder --> mount_dynamic["with_dynamic_directory(path, directory, validate_callback, middleware)"]
  mount_static --> static_app["Static Notebook ASGI App"]
  mount_dynamic --> dynamic_mw["DynamicDirectoryMiddleware"]
  dynamic_mw --> dynamic_apps["Multiple notebook ASGI apps from directory files"]
  static_app & dynamic_apps --> build["ASGIAppBuilder.build()"]
  build --> final_app["Final ASGIApp"]
  final_app --> server["Starlette/Uvicorn or Parent ASGI App Mount"]
```

### Usage Example

```python
from marimo._server.asgi import create_asgi_app

# Create builder with desired options
builder = create_asgi_app(quiet=True, include_code=True)

# Mount a single static notebook app at /notebook1
builder = builder.with_app(path="/notebook1", root="/path/to/notebook1.py")

# Mount a directory of notebooks dynamically at /notebooks
builder = builder.with_dynamic_directory(
    path="/notebooks",
    directory="/path/to/notebooks/",
    validate_callback=custom_auth_validation
)

# Build the final ASGI app
app = builder.build()
```

Refer to the tests in `tests/_server/test_asgi.py` for detailed usage scenarios and verification of behavior.

---

## 6.5.2 Mounting Notebooks in FastAPI or Flask

Because marimo produces standard ASGI apps, it can be embedded inside other ASGI-compatible frameworks, including FastAPI or Flask (via ASGI adapters). Embedding is done by mounting the ASGI app under a URL sub-path in the parent app.

### Mounting Mechanics

- The marimo ASGI app is mounted under a dedicated path to avoid route conflicts.
- All requests to that path prefix are routed to the marimo app, including static assets, APIs, and WebSocket connections.
- This enables integrating marimo's notebook UI and backend kernel seamlessly into larger web services.

Example mounting in FastAPI:

```python
from fastapi import FastAPI
from marimo._server.asgi import create_asgi_app

parent_app = FastAPI()
marimo_builder = create_asgi_app(quiet=True, include_code=True)
marimo_app = marimo_builder.with_app(path="/notebook", root="/path/to/notebook.py").build()

parent_app.mount("/notebook", marimo_app)
```

This setup allows hosting marimo notebooks as interactive apps embedded within a custom web application.

---

## 6.5.3 Authentication Middleware for Embedded Deployments

Security is essential, especially for embedded or multi-tenant deployments. marimo provides authentication middleware based on Starlette's authentication framework, integrating with session middleware and token validation.

### Core Authentication Components

- **AuthBackend** (in `marimo/_server/api/middleware.py`)  
  Implements authentication based on notebook session mode:
  
  - **EDIT mode**: grants `read` and `edit` permissions.
  - **RUN mode**: grants only `read` permission.
  
  It performs token validation through the `validate_auth` function and supports token storage and permission checks.

- **CustomAuthenticationMiddleware / CustomSessionMiddleware**  
  Manage user sessions and handle authentication cookies.

- **SkewProtectionMiddleware**  
  Guards against client-server version mismatches by requiring a valid server token header on POST requests, preventing unauthorized write operations or actions with outdated clients. It excludes certain endpoints (like login and kernel execution) from this check.

### Middleware Stack Overview

The middleware stack in `create_starlette_app` (used internally by `create_asgi_app`) typically includes:

- `CustomSessionMiddleware`
- `CustomAuthenticationMiddleware`
- `AuthBackend`
- `CORSMiddleware` (to allow frontend-backend cross-origin requests)
- `SkewProtectionMiddleware`

This stack can be extended or overridden by passing additional middleware when building the app.

### Authentication Flow Diagram

```mermaid
flowchart LR
  ClientRequest["Client HTTP Request"] -->|Check Token| SkewProtection["SkewProtectionMiddleware"]
  SkewProtection -->\Pass/ CustomSession["CustomSessionMiddleware"]
  CustomSession --> CustomAuth["CustomAuthenticationMiddleware"]
  CustomAuth --> AuthBackend["AuthBackend (validate_auth)"]
  AuthBackend -->|Valid| GrantAccess["Grant Permissions (read/edit)"]
  AuthBackend -->|Invalid| AuthError["Trigger on_auth_error Handler"]
  GrantAccess --> MarimoApp["Serve marimo API & UI Routes"]
```

---

## 6.5.4 Health Endpoint for Monitoring

marimo exposes several health & status endpoints for operational monitoring, useful in deployment scenarios.

### Important Health Endpoints (in `marimo/_server/api/endpoints/health.py`)

- **`GET /health` and `/healthz`**  
  Lightweight endpoints returning a JSON payload `{"status": "healthy"}` — common convention for liveness probes.
  
- **`GET /api/status`** (requires `edit` auth)  
  Returns detailed status information about the marimo app including:
  - Open notebook filenames
  - Current session mode (`RUN` or `EDIT`)
  - Active session count
  - marimo version
  - Python and Node.js versions
  - LSP server running status

- **`GET /api/version`** (requires `read` auth)  
  Returns the marimo version as plain text.

- **`GET /api/environment`** (requires `edit`)  
  Returns a JSON dump of detailed environment diagnostics useful for issue reporting.

These endpoints are protected by authentication middleware to restrict access in secure deployments.

---

## 6.5.5 Deployment Guidelines and Best Practices

### Standalone Server

- Use `marimo run` CLI or API to launch a single-notebook server.
- Internally uses Starlette and Uvicorn for performant ASGI serving.
- Always enable authentication and skew protection for production.
- Customize middleware (e.g., CORS) based on your deployment environment.

### Embedding Inside Existing ASGI Apps

- Retrieve ASGI app via `create_asgi_app()` and mount it at a sub-path of your parent app.
- Ensure parent app forwards static, WebSocket, and API routes correctly.
- Use `with_dynamic_directory` for serving multiple notebooks dynamically.
- Supply authentication middleware or validate notebook access using `validate_callback`.

### Authentication Considerations

- Always enable authentication if exposing notebooks publicly or in multi-user contexts.
- Employ `validate_callback` in dynamic directory mounts to implement fine-grained access control.
- Use `SkewProtectionMiddleware` to protect from client-server code version mismatches causing unwanted behavior.

### Health Monitoring and Load Balancing

- Expose `/health` and `/healthz` endpoints for container platform or load balancer liveness probes.
- Use `/api/status` for richer monitoring, alerting, or operational dashboards.

---

## 6.5.6 ASGI App Creation to Deployment Conceptual Diagram

```mermaid
flowchart TD
  subgraph Natural Language Space
    A["User calls create_asgi_app()"] --> B["mount notebooks via with_app() or with_dynamic_directory()"]
  end

  subgraph Code Entity Space
    B --> C["ASGIAppBuilder (marimo/_server/asgi.py)"]
    C --> D["DynamicDirectoryMiddleware (marimo/_server/asgi.py)"]
    D --> E["Notebook apps loaded dynamically"]
    C --> F["Static notebook mount apps"]
    E & F --> G["build() → ASGIApp"]
    G --> H["Starlette/Uvicorn Server or Parent ASGI mount"]
  end
```

---

## 6.5.7 Authentication and Middleware Data Flow Diagram

```mermaid
flowchart LR
  Client["Client Request"] -->|HTTP Request| MiddlewareStack["Middleware Stack"]
  MiddlewareStack --> Session["CustomSessionMiddleware"]
  Session --> Auth["CustomAuthenticationMiddleware"]
  Auth --> Backend["AuthBackend - validate_auth"]
  Backend --> Permission["Grant read/edit permissions based on SessionMode"]
  Permission --> Application["marimo API and UI"]

  Backend -->|Failure| AuthError["Authentication Error Handler"]
  MiddlewareStack --> SkewProtection["SkewProtectionMiddleware (on POST requests)"]
```

---

## 6.5.8 Summary of Key Classes and Functions

| Name                     | Description                                                          | Location                           |
|--------------------------|----------------------------------------------------------------------|----------------------------------|
| `create_asgi_app`         | Creates an ASGI app builder for mounting notebooks and building apps.| `marimo/_server/asgi.py:20-51`   |
| `ASGIAppBuilder`          | Abstract builder for ASGI app creation, supports mounting notebooks. | `marimo/_server/asgi.py:30-87`   |
| `DynamicDirectoryMiddleware` | Middleware for serving notebooks dynamically from a directory.      | `marimo/_server/asgi.py:93-186`  |
| `AuthBackend`             | Authentication backend enforcing session mode permissions.          | `marimo/_server/api/middleware.py:84-113` |
| `SkewProtectionMiddleware`| Middleware to enforce server token on POST requests.                | `marimo/_server/api/middleware.py:115-176` |
| `create_starlette_app`    | Creates a Starlette app with middleware stack and API routers.       | `marimo/_server/main.py:49-135`  |
| Health Endpoints          | `/health`, `/healthz`, `/api/status`, `/api/version`, `/api/environment`| `marimo/_server/api/endpoints/health.py:30-197` |
| Tests for ASGI app        | Tests covering ASGI app creation, mounting, and requests.           | `tests/_server/test_asgi.py:1-180` |

---

## 6.5.9 Additional Notes and Recommendations

- The dynamic directory mount requires a non-root path (cannot mount at `/`) to avoid routing conflicts.

- Middleware chains on mounted notebook apps enable inserting custom authentication, telemetry, or modification layers on a per-app basis.

- The marimo server internally manages sessions, notebook loading, and kernel lifecycle; embedding apps should configure cookie secrets and session policies securely.

- Health endpoints can be restricted by authentication to prevent information leaks.

- When building for production, consider configuring an external proxy (e.g., Nginx) in front of Uvicorn with proper TLS termination and access control.

---

# References and Sources

- `marimo/_server/asgi.py:1-186`  
- `marimo/_server/api/middleware.py:1-176`  
- `marimo/_server/main.py:1-135`  
- `marimo/_server/api/endpoints/health.py:1-197`  
- `tests/_server/test_asgi.py:1-180`

---

# Page: Development and Operations

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/discord-release.yml](.github/workflows/discord-release.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/link-check.yml](.github/workflows/link-check.yml)
- [.github/workflows/notify-readme-owners.yml](.github/workflows/notify-readme-owners.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/publish-docker.yml](.github/workflows/publish-docker.yml)
- [.github/workflows/release-dev.yml](.github/workflows/release-dev.yml)
- [.github/workflows/release-marimo-base.yml](.github/workflows/release-marimo-base.yml)
- [.github/workflows/release-prod.yml](.github/workflows/release-prod.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test_be.yaml](.github/workflows/test_be.yaml)
- [.github/workflows/test_cli.yaml](.github/workflows/test_cli.yaml)
- [.github/workflows/test_fe.yaml](.github/workflows/test_fe.yaml)
- [.github/workflows/test_marimo_lsp.yaml](.github/workflows/test_marimo_lsp.yaml)
- [.github/workflows/test_no_build.yaml](.github/workflows/test_no_build.yaml)
- [.github/workflows/test_schemas.yaml](.github/workflows/test_schemas.yaml)
- [.github/workflows/test_typos.yaml](.github/workflows/test_typos.yaml)
- [packages/pytest_changed/__init__.py](packages/pytest_changed/__init__.py)
- [tests/_sql/test_engine_utils.py](tests/_sql/test_engine_utils.py)

</details>



## Purpose and Scope

This page presents a high-level overview of marimo's development and operations ecosystem. It summarizes the development practices, testing methodology, continuous integration and deployment (CI/CD) workflows, and the software release process. The goal is to show the interconnected workflow from writing code to shipping releases while maintaining quality and stability.

For exact commands, configurations, and technical details, please follow the child pages:

- [Development Workflow](#7.1) — Setup, tooling, code quality measures, and code generation  
- [Testing Infrastructure](#7.2) — Details on backend/frontend tests, fixtures, and e2e testing  
- [CI/CD Pipeline](#7.3) — GitHub Actions workflows, test filtering, and matrices  
- [Release and Distribution](#7.4) — Release workflows, packaging, Docker, and versioning  
- [Documentation, Tutorials, and Examples](#7.5) — MkDocs, tutorials, and examples management  

---

## Testing Strategy

Marimo employs a comprehensive testing framework to verify correctness across components and environments. Different builds and tests target backend Python code, frontend TypeScript, CLI commands, and browser-based scenarios.

- **Backend Python Tests:** Run on Ubuntu, macOS, and Windows platforms supporting Python 3.10 to 3.14. Tests consider both core and optional dependencies to maximize compatibility coverage.  
- **Frontend Tests:** TypeScript unit tests use Vitest along with linting and type checking in the Node.js environment on Ubuntu.  
- **CLI Tests:** Cover the command-line interface functionality and packaging. Executed across Linux, macOS 14, and Windows for Python 3.12.  
- **Playwright End-to-End Tests:** Run UI tests and visual regression testing in a dedicated Docker container (Playwright image) on Ubuntu.  
- **Pyodide Acceptance Tests:** Validate WebAssembly-based Python runtime compatibility in Node.js environments.

Testing is organized by groups in `uv` to isolate features, and tests are conditionally executed based on code changes for optimized CI duration.

### Test Matrix Configuration

| Test Type   | Operating Systems           | Python Versions             | Dependencies                     |
|-------------|----------------------------|-----------------------------|---------------------------------|
| Backend     | ubuntu, macos, windows      | 3.10, 3.11, 3.12, 3.13, 3.14| `core`, `core,optional`, `minimal` |
| Frontend    | ubuntu                     | N/A (Node.js 22+)            | pnpm workspaces                 |
| CLI         | ubuntu, macos-14, windows  | 3.12                        | `test-optional`, `dev`          |
| Playwright  | ubuntu                     | 3.12                        | `test-optional`                 |
| Pyodide     | ubuntu (Node.js 24)         | N/A                         | WASM wheel                     |

### Path-Based Test Filtering

To prevent redundant CI executions, workflows use path filters implemented via the `dorny/paths-filter` GitHub Action. This enables tests to run selectively based on which code areas have changed, reducing build time and resource consumption.

Example filter definitions:

```yaml
backend:
  - 'marimo/**'
  - 'tests/**'
  - 'pyproject.toml'

frontend:
  - 'frontend/**'
  - 'packages/**'

cli:
  - 'marimo/**'
  - 'tests/_cli/**'
  - '.github/workflows/test_cli.yaml'
```

This approach enhances CI efficiency by skipping unrelated workflow jobs when non-pertinent files change.

**Sources:**  
[`.github/workflows/test_be.yaml:1-150`](), [`.github/workflows/test_cli.yaml:1-192`](), [`.github/workflows/test_fe.yaml:1-178`]()

---

## CI/CD Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["git push<br/>(main branch)"]
        PR["Pull Request"]
        Tag["Tag Push<br/>(X.Y.Z)"]
        Comment["Issue Comment<br/>(/marimo command)"]
    end
    
    subgraph "Quality Gates"
        PathFilter["Path Filter<br/>(dorny/paths-filter@v3)"]
        Changes["changes job<br/>outputs: backend/frontend/cli"]
    end
    
    subgraph "Test Workflows"
        TestBE["test_be.yaml<br/>test_python job"]
        TestFE["test_fe.yaml<br/>lint/test/build jobs"]
        TestCLI["test_cli.yaml<br/>build_wheel/test_cli jobs"]
        Playwright["playwright.yml<br/>test job"]
    end
    
    subgraph "Build Artifacts"
        BuildWheel["uv build --wheel"]
        BuildFrontend["./scripts/buildfrontend.sh"]
        BuildDocs["uv run mkdocs build"]
    end
    
    subgraph "Release Workflows"
        ReleaseProd["release-prod.yml<br/>(on tag)"]
        ReleaseDev["release-dev.yml<br/>(on main)"]
        ReleaseBase["release-marimo-base.yml<br/>(on tag)"]
        MarimoBot["marimo-bot.yml<br/>(test releases)"]
    end
    
    subgraph "Deployment Targets"
        PyPI["PyPI<br/>(production)"]
        TestPyPI["TestPyPI<br/>(dev/test releases)"]
        NPM["npm<br/>(@marimo-team/frontend)"]
        GHCR["ghcr.io<br/>(Docker images)"]
    end
    
    Push --> PathFilter
    PR --> PathFilter
    PathFilter --> Changes
    
    Changes -->|backend==true| TestBE
    Changes -->|frontend==true| TestFE
    Changes -->|cli==true| TestCLI
    Changes -->|frontend==true| Playwright
    
    TestCLI --> BuildWheel
    TestBE --> BuildFrontend
    TestFE --> BuildFrontend
    
    Tag --> ReleaseProd
    Push --> ReleaseDev
    Tag --> ReleaseBase
    Comment --> MarimoBot
    
    ReleaseProd --> PyPI
    ReleaseProd --> NPM
    ReleaseProd --> GHCR
    ReleaseDev --> TestPyPI
    ReleaseBase --> PyPI
    MarimoBot --> TestPyPI
```

The CI/CD system is implemented with GitHub Actions. Key points:

- **Triggering:** CI runs on pushes to `main`, pull requests, and tag pushes. Issue comments may trigger test builds.  
- **Path Filters:** Selectively run jobs according to changed components (backend, frontend, CLI).  
- **Testing Workflows:** Include backend, frontend, CLI, and Playwright workflows with their respective jobs and matrices.  
- **Build Artifacts:** The system builds frontend assets and Python wheels for distribution.  
- **Release Workflows:** Separate workflows for production tag releases, main branch dev releases, and minimal base release (`marimo-base`).  
- **Deployment:** Releases publish to PyPI, TestPyPI, npm, and GitHub Container Registry (GHCR) for Docker images.  

This architecture ensures efficient validation and automated promotion from development to stable releases.

**Sources:**  
[`.github/workflows/release.yml:1-180`](), [`.github/workflows/test_be.yaml:1-146`](), [`.github/workflows/test_fe.yaml:1-178`](), [`.github/workflows/test_cli.yaml:1-192`]()

---

## Core Testing Workflows

### Backend Testing (`test_be.yaml`)

```mermaid
graph LR
    subgraph "test_be.yaml Jobs"
        Changes["changes"]
        TestCheck["test_check<br/>(lint/typecheck)"]
        TestPython["test_python<br/>(matrix)"]
    end
    
    Changes -->|backend==true| TestCheck
    Changes -->|backend==true| TestPython
    
    TestCheck --> Lint["uv run ruff check"]
    TestCheck --> Typecheck["uv run mypy marimo"]
    
    TestPython --> CoreDeps["uv run pytest --group core"]
    TestPython --> OptionalDeps["uv run pytest --group core,optional"]
```

- The `changes` job determines if backend code has been modified.  
- `test_check` runs static code analysis with `ruff` and type checking with `mypy`.  
- `test_python` runs pytest suites under varied Python versions and dependency sets (`core`, `core,optional`, `minimal`).  
- Documentation build is also incorporated in backend validation.

**Sources:**  
[`.github/workflows/test_be.yaml:38-100`]()

### Frontend Testing (`test_fe.yaml`)

```mermaid
graph TB
    subgraph "test_fe.yaml Jobs"
        LintFE["lint_frontend"]
        TestFE["test_frontend"]
        BuildFE["build_frontend"]
    end
    
    LintFE --> TurboLint["pnpm turbo lint"]
    TestFE --> Typecheck["pnpm turbo typecheck"]
    TestFE --> UnitTests["pnpm turbo test"]
    BuildFE --> TurboBuild["pnpm turbo build"]
```

- Frontend jobs perform linting (ESLint), type checking (TypeScript), and unit testing (Vitest).  
- The `pnpm turbo` task runner manages the monorepo pipeline.  
- Tests run on Ubuntu with Node.js (v22+).

**Sources:**  
[`.github/workflows/test_fe.yaml:1-178`]()

### CLI Testing (`test_cli.yaml`)

```mermaid
graph TB
    subgraph "test_cli.yaml Jobs"
        BuildWheel["build_wheel"]
        TestPyodide["test_pyodide"]
        TestCLI["test_cli"]
    end
    
    BuildWheel --> BuildFE["Build frontend"]
    BuildFE --> UVBuild["uv build --wheel"]
    UVBuild --> ValidateWheel["Verify _static/, _lsp/ in wheel"]
    
    ValidateWheel --> TestPyodide
    TestPyodide --> PyodideAcceptance["node test_pyodide_acceptance.mjs"]
    
    ValidateWheel --> TestCLI
    TestCLI --> RunCLITests["uv run pytest tests/_cli/"]
```

- CLI workflow builds a Python wheel containing frontend static assets and language server files for all platforms.  
- Wheel validation checks presence of critical resources like `marimo/_static/` and `marimo/_lsp/`.  
- Pyodide acceptance tests run to check WASM compatibility.  
- CLI command tests run on Ubuntu, macOS-14, and Windows.

**Sources:**  
[`.github/workflows/test_cli.yaml:34-136`]()

---

## Automated Test Release System

A specialized GitHub Actions workflow `marimo-bot.yml` enables maintainers to trigger test releases by commenting `/marimo create-test-release` on issues or pull requests.

```mermaid
sequenceDiagram
    participant Maintainer
    participant Bot as "marimo-bot.yml"
    participant TestPyPI
    participant NPM
    
    Maintainer->>Bot: Comment "/marimo create-test-release"
    Bot->>Bot: Patch version: X.Y.Z-dev9{random}
    Bot->>Bot: uv build
    Bot->>TestPyPI: Upload marimo wheel
    Bot->>NPM: Publish @marimo-team/frontend (dev tag)
    Bot->>Maintainer: Post PR comment with link
```

This process pushes a development build to TestPyPI and publishes frontend packages with a dev tag to npm, supporting quick feedback loops for review builds without affecting stable channels.

**Sources:**  
[`.github/workflows/marimo-bot.yml:1-188`]()

---

## Release Orchestration

The top-level workflow `release.yml` orchestrates stable and development releases:

- **Production Releases:** Triggered by semver tag pushes (e.g., `1.2.3`), they invoke the `release-prod.yml` workflow which builds marimo and publishes to PyPI, npm, and Docker registries on GHCR.  
- **Development Releases:** Triggered on pushes to `main`, these invoke `release-dev.yml` to produce development builds with patched versions (appending `-dev{n}` suffix) published to TestPyPI and npm under the `dev` tag.  
- **Marimo-base Releases:** A minimal marimo distribution is built and published in `release-marimo-base.yml` on tag pushes.  
- The release process includes Slack notifications to alert maintainers of release results.

Versioning logic adapts build metadata dynamically to prevent conflicts and ensure stable version management.

**Sources:**  
[`.github/workflows/release.yml:1-180`](), [`.github/workflows/release-marimo-base.yml:1-86`]()

---

## Build and Setup Reference

### Development Prerequisites

- **uv:** Used for dependency management, building wheels, running tests, and other Python environment tasks [Makefile:19-43]()  
- **Node.js:** Minimum version 22+ for frontend build and test environments [Makefile:34-35]()  
- **pnpm:** Manages JavaScript monorepo workspace and task orchestration [Makefile:32-33]()  

### Key Development Makefile Commands

| Command           | Category     | Description                                               |
| ----------------- | ------------| ---------------------------------------------------------|
| `make install-all`  | Setup       | Installs all Python and frontend dependencies [Makefile:26-27]() |
| `make check-prereqs`| Setup       | Validates presence of required development tools [Makefile:30-37]() |
| `make py`           | Setup       | Installs Python dependencies in editable mode [Makefile:41-43]() |
| `make fe`           | Build       | Builds frontend assets [Makefile:54-59]() |
| `make dev`          | Development | Runs backend and frontend dev servers concurrently [Makefile:61-67]() |
| `make test`         | Testing     | Runs backend, frontend, and e2e tests [Makefile:81-82]() |
| `make check`        | Quality     | Runs lint and typecheck on backend and frontend code [Makefile:85-86]() |

Pre-commit hooks are configured to enforce code quality and standards automatically on commits.

**Sources:**  
[Makefile:19-138](), [CONTRIBUTING.md:1-143]()

---

By following these structured practices for development, testing, integration, and releases, marimo continuously maintains code quality, cross-platform stability, and streamlined deployment pipelines.

For actionable details, please consult the child pages:

- [Development Workflow](#7.1)  
- [Testing Infrastructure](#7.2)  
- [CI/CD Pipeline](#7.3)  
- [Release and Distribution](#7.4)  
- [Documentation, Tutorials, and Examples](#7.5)  

---

**Sources:**  
- `.github/workflows/test_be.yaml:1-150`  
- `.github/workflows/test_cli.yaml:1-192`  
- `.github/workflows/test_fe.yaml:1-178`  
- `.github/workflows/playwright.yml:1-158`  
- `.github/workflows/release.yml:1-180`  
- `.github/workflows/marimo-bot.yml:1-188`  
- `.github/workflows/release-marimo-base.yml:1-86`  
- `Makefile:19-138`  
- `CONTRIBUTING.md:1-143`

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_design_md.yaml](.github/workflows/test_design_md.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DESIGN.md](DESIGN.md)
- [Makefile](Makefile)
- [frontend/e2e-tests/playwright-container-proxy.cjs](frontend/e2e-tests/playwright-container-proxy.cjs)
- [frontend/e2e-tests/visual-regression.container.config.ts](frontend/e2e-tests/visual-regression.container.config.ts)
- [frontend/islands/vite.config.mts](frontend/islands/vite.config.mts)
- [frontend/package.json](frontend/package.json)
- [frontend/src/__mocks__/requests.ts](frontend/src/__mocks__/requests.ts)
- [frontend/src/__tests__/__snapshots__/CellStatus.test.tsx.snap](frontend/src/__tests__/__snapshots__/CellStatus.test.tsx.snap)
- [frontend/src/components/data-table/cell-utils.ts](frontend/src/components/data-table/cell-utils.ts)
- [frontend/src/components/data-table/charts/__tests__/renderer.test.ts](frontend/src/components/data-table/charts/__tests__/renderer.test.ts)
- [frontend/src/components/data-table/context-menu.tsx](frontend/src/components/data-table/context-menu.tsx)
- [frontend/src/components/data-table/range-focus/__tests__/atoms.test.ts](frontend/src/components/data-table/range-focus/__tests__/atoms.test.ts)
- [frontend/src/components/data-table/range-focus/__tests__/test-utils.ts](frontend/src/components/data-table/range-focus/__tests__/test-utils.ts)
- [frontend/src/components/data-table/range-focus/__tests__/use-cell-range-selection.test.ts](frontend/src/components/data-table/range-focus/__tests__/use-cell-range-selection.test.ts)
- [frontend/src/components/data-table/range-focus/__tests__/utils.test.ts](frontend/src/components/data-table/range-focus/__tests__/utils.test.ts)
- [frontend/src/components/data-table/range-focus/atoms.ts](frontend/src/components/data-table/range-focus/atoms.ts)
- [frontend/src/components/data-table/range-focus/use-cell-range-selection.ts](frontend/src/components/data-table/range-focus/use-cell-range-selection.ts)
- [frontend/src/components/data-table/range-focus/utils.ts](frontend/src/components/data-table/range-focus/utils.ts)
- [frontend/src/components/tracing/tracing-spec.ts](frontend/src/components/tracing/tracing-spec.ts)
- [frontend/src/components/tracing/tracing.test.tsx](frontend/src/components/tracing/tracing.test.tsx)
- [frontend/src/core/islands/bridge.ts](frontend/src/core/islands/bridge.ts)
- [frontend/src/core/islands/main.ts](frontend/src/core/islands/main.ts)
- [frontend/src/core/islands/utils.ts](frontend/src/core/islands/utils.ts)
- [frontend/src/core/kernel/messages.ts](frontend/src/core/kernel/messages.ts)
- [frontend/src/core/network/__tests__/requests-network.test.ts](frontend/src/core/network/__tests__/requests-network.test.ts)
- [frontend/src/core/network/requests-lazy.ts](frontend/src/core/network/requests-lazy.ts)
- [frontend/src/core/network/requests-network.ts](frontend/src/core/network/requests-network.ts)
- [frontend/src/core/network/requests-static.ts](frontend/src/core/network/requests-static.ts)
- [frontend/src/core/network/requests-toasting.tsx](frontend/src/core/network/requests-toasting.tsx)
- [frontend/src/core/network/requests.ts](frontend/src/core/network/requests.ts)
- [frontend/src/core/network/types.ts](frontend/src/core/network/types.ts)
- [frontend/src/core/wasm/bridge.ts](frontend/src/core/wasm/bridge.ts)
- [frontend/vite.config.mts](frontend/vite.config.mts)
- [marimo/_cli/development/commands.py](marimo/_cli/development/commands.py)
- [package.json](package.json)
- [packages/llm-info/package.json](packages/llm-info/package.json)
- [packages/lsp/package.json](packages/lsp/package.json)
- [packages/smart-cells/package.json](packages/smart-cells/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/generate-design-md.ts](scripts/generate-design-md.ts)

</details>



## Purpose and Scope

This document details the local development lifecycle for the marimo codebase. It covers environment setup, the Makefile-driven commands, contribution guidelines, utility scripts, code quality tools (like `oxlint`, `ruff`, and `eslint`), pre-commit hooks, code generation workflows (OpenAPI, design docs), and internal development guides. It aims to bridge the natural language understanding of the development process with specific code entities and commands that execute these steps, serving as a comprehensive technical onboarding resource.

---

## 1. Local Development Setup

### 1.1 Prerequisites and Installation

marimo leverages a modern and performant toolchain for both Python and frontend development. The prerequisites include:

| Tool    | Purpose                                  | Version Required            | Verification Command       |
|---------|------------------------------------------|------------------------------|----------------------------|
| `uv`    | Python dependency management, testing, building | Latest (3.12 recommended)   | `command -v uv`            |
| `pnpm`  | Frontend package manager, build orchestration | v10+                       | `pnpm -v`                  |
| `Node.js` | JavaScript runtime for frontend tooling     | v20+                       | `node -v`                  |

These are validated by the `make check-prereqs` target with error hints if missing or incorrect [Makefile:26-37](), [CONTRIBUTING.md:80-93]().

To install all dependencies at once, run:

```bash
make install-all
```

This command triggers:

- Frontend builds and installs via `pnpm`
- Python editable installation including development and test groups via `uv pip install --group=dev -e .`

### 1.2 Development Server Startup

To launch live development servers for frontend and backend simultaneously:

```bash
make dev
```

This runs:

- The Python backend with `uv run marimo edit --no-token --headless /tmp --port 2718`
- The Vite-powered frontend dev server via `pnpm dev`

Sandbox mode for safer code testing is available via:

```bash
make dev-sandbox
```

which runs marimo with the `--sandbox` flag [Makefile:60-73]().

---

## 2. Makefile Commands Overview

The `Makefile` centralizes common tasks for development productivity and orchestration of multi-language builds and tests.

```mermaid
graph LR
    User["Developer"] -->|Run targets| Makefile[Makefile Targets]

    subgraph Setup
        InstallAll["install-all"]
        CheckPrereqs["check-prereqs"]
        PyDeps["py (Python dependencies install)"]
    end

    subgraph Build
        FrontendBuild["fe (frontend build)"]
        LSPBuild["lsp (language server build)"]
        FrontendCodegen["fe-codegen (frontend API codegen)"]
        DesignMd["design-md (generate DESIGN.md)"]
        PythonWheel["wheel (Python wheel build)"]
    end

    subgraph Development
        DevStart["dev (start dev servers)"]
        DevSandbox["dev-sandbox (start dev servers in sandbox mode)"]
    end

    subgraph Testing
        TestAll["test (run all tests)"]
        FrontendCheck["fe-check (frontend lint + typecheck)"]
        FrontendTest["fe-test (frontend test)"]
        EndToEnd["e2e (end-to-end tests)"]
        PyTest["py-test (pytest and lint)"]
        CheckAll["check (overall lint checks)"]
    end

    subgraph Docs
        BuildDocs["docs (build docs)"]
        ServeDocs["docs-serve (serve docs)"]
        DocsLlms["docs-llms (generate docs + llms.txt index)"]
    end

    subgraph Packaging
        WheelBuild["wheel (package build)"]
    end

    User --> Setup --> InstallAll
    User --> Setup --> CheckPrereqs
    User --> Setup --> PyDeps

    User --> Build --> FrontendBuild 
    User --> Build --> LSPBuild 
    User --> Build --> FrontendCodegen 
    User --> Build --> DesignMd 
    User --> Build --> PythonWheel

    User --> Development --> DevStart
    User --> Development --> DevSandbox

    User --> Testing --> TestAll
    User --> Testing --> FrontendCheck
    User --> Testing --> FrontendTest
    User --> Testing --> EndToEnd
    User --> Testing --> PyTest
    User --> Testing --> CheckAll

    User --> Docs --> BuildDocs
    User --> Docs --> ServeDocs
    User --> Docs --> DocsLlms

    User --> Packaging --> WheelBuild
```

Example details of some key commands:

- `make fe-codegen`: Generates the OpenAPI schema via the backend CLI command `uv run marimo development openapi > packages/openapi/api.yaml`, then runs `pnpm run codegen` to produce TypeScript clients for frontend API access, followed by formatting output with `pnpm format` [Makefile:121-126]().
- `make check`: Runs frontend lint/typecheck and Python lint/format/typecheck (via `fe-check` and `py-check`) [Makefile:83-90]().
- `make test`: Runs the full tests suite across frontend, Python, and end-to-end [Makefile:78-81]().

---

## 3. Contribution Guidelines

Contributors should adhere to the guidelines detailed in `CONTRIBUTING.md` to ensure code quality and team coordination:

- **Maintainer approval is required** before substantial pull requests, especially for changes affecting public API, dependencies, CI configuration, large internal refactoring, UI/UX, runtime semantics, or file format [CONTRIBUTING.md:18-77]().
- Run linters, typechecks, formatting, and tests locally before submitting PRs [CONTRIBUTING.md:12-15]().
- Recommended setup commands: `make fe` (frontend build), `make py` (python dependency install), then `make dev` to start dev servers [CONTRIBUTING.md:75-115]().
- Pre-commit hooks for automated validation are strongly encouraged:

```bash
uvx pre-commit install
```

This installs hooks that run linters, formatters, spellcheckers, and custom checks on commit.

- Windows users are advised to use WSL and clone within WSL environment for compatibility [CONTRIBUTING.md:79-109]().

---

## 4. Code Quality Tooling

marimo integrates state-of-the-art tooling for code style, linting, formatting, and correctness checks in both Python and frontend TypeScript/JavaScript.

### 4.1 Pre-commit Hooks Configuration

The `.pre-commit-config.yaml` file defines hooks that run automatically on `git commit`:

- **YAML syntax** checking (check-yaml)
- **GitHub Actions workflow** syntax validation (actionlint)
- **Pyproject.toml** validation
- **Markdown linting**, skipping tutorial docs (`marimo/_tutorials/`)
- **Typo detection** with the `typos` tool, runs over all text [\.pre-commit-config.yaml:1-74]()
- **Python linting and formatting** with `ruff` configured to autofix violations
- **JavaScript/TypeScript formatting** with `oxfmt` (currently `oxlint` hooks are disabled due to upstream errors)
- Custom local hooks:
  - No double backticks in Python docstrings (`scripts/check_docstring_backticks.py`)
  - Enforce unique Python test filenames to prevent pytest discovery issues (`scripts/check_test_filenames.py`)

### 4.2 Python Quality Tools

- `ruff` is the main linter and formatter for Python code, run through pre-commit and via `make py-check` [Makefile:153-166]().
- `uvx` runs lint, tests, and formatting consistently across Python packages.

### 4.3 Frontend Linting and Formatting

- Frontend linting is performed with `oxlint` (although disabled in pre-commit currently) and formatting with `oxfmt` for TypeScript/JavaScript source under `frontend/src` and `packages/`.
- Typo detection also runs against frontend source.
- `vitest` is used for frontend testing [frontend/package.json, Makefile:111-118]().

---

## 5. Pre-commit Hooks Execution Flow

The lifecycle of pre-commit hooks when committing changes is:

```mermaid
flowchart TD
    Commit[Local Git Commit] --> PreCommit[Run pre-commit hooks]
    PreCommit -->|YAML syntax check| CheckYAML[YAML Lint]
    PreCommit -->|GitHub workflow lint| ActionLint[Actionlint]
    PreCommit -->|Pyproject validation| ValidatePyProject[Validate pyproject]
    PreCommit -->|Markdown lint| MarkdownLint[Markdownlint fix]
    PreCommit -->|Spelling check| Typos[Typos spellcheck]
    PreCommit -->|Python lint and format| Ruff[Ruff]
    PreCommit -->|JS/TS format| OxFmt[Oxfmt]
    PreCommit -->|Custom checks| Custom[Docstring & test filenames checks]

    PreCommit --> CommitPass{All checks pass?}
    CommitPass -- Yes --> CommitOk[Allow commit]
    CommitPass -- No --> CommitFail[Block commit; fix issues]
```

This enforces quality before code enters the repository, ensuring consistent style and correctness.

---

## 6. Code Generation and Design Documents

### 6.1 OpenAPI Schema and Frontend Client Generation

The backend API exposes an OpenAPI 3 schema generated by running:

```bash
uv run marimo development openapi > packages/openapi/api.yaml
```

This command outputs the full schema describing the REST API endpoints, request bodies, and response models, enriched with branded types for better type safety [marimo/_cli/development/commands.py:27-183]().

Frontend TypeScript API clients are then generated from this schema using:

```bash
pnpm run codegen
```

which produces fully typed API accessors ensuring seamless communication between frontend and backend [Makefile:123-127]().

### 6.2 DESIGN.md Generation

The `Makefile` provides targets for generating a `DESIGN.md` file that compiles design-related notes, particularly CSS and theming configuration defined in the frontend:

```bash
make design-md
```

This runs a Deno script `scripts/generate-design-md.ts` with carefully controlled read access to frontend CSS and TS files for embedded documentation [Makefile:134-150]().

Verification is possible through:

```bash
make design-md-check
```

for linting and consistency checks on the design docs.

### 6.3 Auxiliary Scripts and Utilities

The `scripts/` folder contains various helper scripts for maintenance and enforcement:

- `buildfrontend.sh`: Builds frontend assets and outputs to `marimo/_static`
- `buildlsp.sh`: Builds the language server for Python/TypeScript integration
- `check_docstring_backticks.py`: Enforces no double backticks in Python docstrings
- `check_test_filenames.py`: Ensures there are no filename clashes in pytest tests for stable test discovery

These scripts are invoked by `Makefile` targets or pre-commit as needed.

---

## 7. Code Quality Integration Into Development

Quality tooling is integrated in the local developer experience via these flows:

- Running `make check` triggers `fe-check` (frontend lint/typecheck) and `py-check` (Python lint/format/typecheck) ensuring overall code health before commits [Makefile:84-90]().
- The pre-commit framework runs the same checks automatically on commit, providing early feedback.
- Developers run `make test` to execute the full test suite including vitest (frontend), pytest (backend), and Playwright (end-to-end) with coverage [Makefile:78-81]().
- CI pipelines are configured to run these same checks ensuring no regressions on PRs.

---

## 8. Bridging Natural Language Commands to Code Entities

The development workflow can be visualized as developer actions triggering tool invocations and code execution:

```mermaid
flowchart TD
    Developer["Developer"] -->|runs| MakefileTargets[Makefile Targets]
    MakefileTargets -->|invoke| PythonScripts["Python CLI commands (`uv run marimo ...`)"]
    MakefileTargets -->|execute| ShellScripts["Utility shell scripts (`buildfrontend.sh`, `buildlsp.sh`)"]
    MakefileTargets -->|run| FrontendTooling["pnpm, Vite, Turbo, ESLint, oxlint"]
    
    PythonScripts -->|generate| OpenAPISchema["OpenAPI schema (api.yaml)"]
    PythonScripts -->|run| Pytest["pytest (backend tests)"]
    PythonScripts -->|run| CodeQuality["ruff (Python lint/format)"]
    
    FrontendTooling -->|generate| FrontendDist["Compiled frontend assets (marimo/_static)"]
    FrontendTooling -->|lint/format| FrontendSource["TypeScript/JavaScript source"]
    FrontendTooling -->|run| Vitest["vitest (frontend tests)"]
    
    PreCommitHooks["pre-commit hooks"] -->|run on commit| CodeQuality
    PreCommitHooks -->|run on commit| TypoChecks["typos spellcheck"]
    PreCommitHooks -->|run on commit| CustomScripts["Custom Python script checks"]
```

This diagram highlights the mapping between natural language commands and the key code or tooling entities they trigger.

---

## 9. Development Documentation and Guides

Internal documentation resides in the repository root and `development_docs/` folder. Key guides include:

- `CONTRIBUTING.md`: Contributor expectations, setup steps, approval process, and coding standards.
- Pre-commit usage and maintenance scripts for quality enforcement.
- Instructions for running tests and building frontend/backend.
- Recommendations on environment configurations and workflows, including Windows WSL advice [CONTRIBUTING.md:1-143]().

---

# Summary

The marimo development workflow is designed for a clear, consistent developer experience:

- Unified `Makefile` commands bridge setup, build, dev, testing, linting, codegen, and docs generation.
- Modern multi-language toolchain with Python, pnpm, Node.js, and TypeScript.
- Code quality enforced via `ruff`, `oxlint`, pre-commit hooks, and consistent CI.
- Code generation pipelines for API schema and frontend clients from definitive backend OpenAPI spec.
- Dedicated utility scripts automating cumbersome tasks and repository health checks.
- Comprehensive documentation and contributor guidelines supporting community involvement and onboarding.

---

**Sources:**

- `Makefile` [Makefile:1-213]()
- `CONTRIBUTING.md` [CONTRIBUTING.md:1-143]()
- `.pre-commit-config.yaml` [.pre-commit-config.yaml:1-73]()
- `marimo/_cli/development/commands.py` [marimo/_cli/development/commands.py:1-195]()
- `frontend/package.json` [frontend/package.json:1-193]()
- `package.json` [package.json:1-23]()
- `pnpm-lock.yaml` [pnpm-lock.yaml:1-197]()
- `pnpm-workspace.yaml` [pnpm-workspace.yaml:1-54]()
- `frontend/vite.config.mts` [frontend/vite.config.mts:1-195]()
- Scripts referenced in pre-commit config: `scripts/check_docstring_backticks.py`, `scripts/check_test_filenames.py`

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/renovate.json5](.github/renovate.json5)
- [docs/guides/testing/pytest.md](docs/guides/testing/pytest.md)
- [frontend/e2e-tests/badButton.spec.ts](frontend/e2e-tests/badButton.spec.ts)
- [frontend/e2e-tests/bugs.spec.ts](frontend/e2e-tests/bugs.spec.ts)
- [frontend/e2e-tests/cells.spec.ts](frontend/e2e-tests/cells.spec.ts)
- [frontend/e2e-tests/components.spec.ts](frontend/e2e-tests/components.spec.ts)
- [frontend/e2e-tests/disabled.spec.ts](frontend/e2e-tests/disabled.spec.ts)
- [frontend/e2e-tests/global-setup.ts](frontend/e2e-tests/global-setup.ts)
- [frontend/e2e-tests/global-teardown.ts](frontend/e2e-tests/global-teardown.ts)
- [frontend/e2e-tests/helper.ts](frontend/e2e-tests/helper.ts)
- [frontend/e2e-tests/kitchen-sink-wasm.spec.ts](frontend/e2e-tests/kitchen-sink-wasm.spec.ts)
- [frontend/e2e-tests/kitchen-sink.spec.ts](frontend/e2e-tests/kitchen-sink.spec.ts)
- [frontend/e2e-tests/layout-grid.spec.ts](frontend/e2e-tests/layout-grid.spec.ts)
- [frontend/e2e-tests/mode.spec.ts](frontend/e2e-tests/mode.spec.ts)
- [frontend/e2e-tests/shutdown.spec.ts](frontend/e2e-tests/shutdown.spec.ts)
- [frontend/e2e-tests/stdin.spec.ts](frontend/e2e-tests/stdin.spec.ts)
- [frontend/playwright.config.ts](frontend/playwright.config.ts)
- [frontend/src/components/app-config/optional-features.tsx](frontend/src/components/app-config/optional-features.tsx)
- [marimo/_ast/pytest.py](marimo/_ast/pytest.py)
- [marimo/_dependencies/dependencies.py](marimo/_dependencies/dependencies.py)
- [marimo/_messaging/variables.py](marimo/_messaging/variables.py)
- [marimo/_plugins/ui/_impl/tables/utils.py](marimo/_plugins/ui/_impl/tables/utils.py)
- [marimo/_runtime/context/filename.py](marimo/_runtime/context/filename.py)
- [marimo/_runtime/pytest.py](marimo/_runtime/pytest.py)
- [marimo/_runtime/reload/autoreload.py](marimo/_runtime/reload/autoreload.py)
- [marimo/_runtime/reload/manager.py](marimo/_runtime/reload/manager.py)
- [marimo/_runtime/reload/module_watcher.py](marimo/_runtime/reload/module_watcher.py)
- [marimo/_runtime/runner/by_refs.py](marimo/_runtime/runner/by_refs.py)
- [marimo/_runtime/runner/hooks_lens.py](marimo/_runtime/runner/hooks_lens.py)
- [marimo/_server/errors.py](marimo/_server/errors.py)
- [pyproject.toml](pyproject.toml)
- [tests/_ast/cell_data/named_cells.py](tests/_ast/cell_data/named_cells.py)
- [tests/_ast/test_cell.py](tests/_ast/test_cell.py)
- [tests/_ast/test_pytest.py](tests/_ast/test_pytest.py)
- [tests/_ast/test_pytest_scoped.py](tests/_ast/test_pytest_scoped.py)
- [tests/_dependencies/test_dependencies.py](tests/_dependencies/test_dependencies.py)
- [tests/_messaging/test_notifications.py](tests/_messaging/test_notifications.py)
- [tests/_messaging/test_variables.py](tests/_messaging/test_variables.py)
- [tests/_output/test_doc.py](tests/_output/test_doc.py)
- [tests/_runtime/reload/reload_test_utils.py](tests/_runtime/reload/reload_test_utils.py)
- [tests/_runtime/reload/test_autoreload.py](tests/_runtime/reload/test_autoreload.py)
- [tests/_runtime/reload/test_module_watcher.py](tests/_runtime/reload/test_module_watcher.py)
- [tests/_runtime/script_data/contains_tests.py](tests/_runtime/script_data/contains_tests.py)
- [tests/_runtime/test_lens_autoload.py](tests/_runtime/test_lens_autoload.py)
- [tests/_runtime/test_notebook_filename.py](tests/_runtime/test_notebook_filename.py)
- [tests/_runtime/test_pytest_runtime.py](tests/_runtime/test_pytest_runtime.py)
- [tests/_server/test_errors.py](tests/_server/test_errors.py)
- [tests/snapshots/dependencies.txt](tests/snapshots/dependencies.txt)
- [tests/snapshots/optional-dependencies-recommended.txt](tests/snapshots/optional-dependencies-recommended.txt)

</details>



This page provides a comprehensive technical overview of the testing infrastructure in the marimo codebase. It covers the design and implementation of pytest test suites and fixtures, marimo’s integration with pytest through a specialized AST plugin, the vitest-based frontend testing, Playwright end-to-end and visual regression testing, and conventions for snapshot testing.

---

## 1. Pytest Suites and `conftest.py` Fixtures

### 1.1 Pytest Test Suites

marimo's backend Python code is tested extensively using pytest. Test modules are organized primarily within the `tests/` directory, structured to mirror the source code layout (e.g., `_runtime`, `_ast`). These tests include unit tests, integration tests, and runtime execution tests for kernels, dependency graphs, and AST processing.

Key features of pytest tests include:

- Use of `async def` test functions to handle async runtime components such as the kernel, reload watcher, and session management.
- Assertions validating kernel execution results, state transitions in the dependency graph (e.g., stale flags), and error propagation.
- Mocks for standard I/O streams (`stdin`, `stdout`, `stderr`) to simulate kernel interactions.
- Conditional skips based on external dependency presence, using a custom pytest marker `@pytest.mark.requires`.
- Fixtures scoped appropriately (function, module, session) to manage setup/teardown of virtual environments, mocked kernel instances, and shared resources.

For example, runtime execution tests verify how kernel cells run and propagate changes, along with handling cell deletion and UI element state preservation [tests/_runtime/test_runtime.py:71-206](), [tests/conftest.py:54-81]().

### 1.2 `conftest.py` Pytest Fixtures

The file `tests/conftest.py` contains shared pytest fixtures and hooks used throughout the test suite:

- **Dependency-based Skipping**: Uses `pytest_collection_modifyitems` hook and a custom `@pytest.mark.requires` decorator to automatically skip tests if dependencies are missing. The dependency check queries `DependencyManager` to detect presence and version correctness of packages like DuckDB, Polars, or others [tests/conftest.py:54-81]().
- **Session-wide Canary Fixture**: The `_venv_canary_path` fixture detects if the shared virtual environment has been polluted by destructive package manager operations. It checks for the presence of a known installed package (`hypothesis`) before and after tests, warning if integrity is broken [tests/conftest.py:108-180]().
- **I/O Stream Mocks**: Fixtures provide mocked `stdin`, `stdout`, and `stderr` streams to simulate kernel I/O in tests.
- **Kernel Mocks**: Fixtures produce mocked Kernel instances (`MockedKernel`) to test reactive runtime behavior without full process startup overhead.

This infrastructure ensures test isolation, environmental sanity, and streamlined dependency handling across the backend pytest suites.

---

## 2. marimo’s Pytest Integration: `marimo/_ast/pytest.py`

marimo extends pytest to comprehensively support testing of reactive notebooks through deep AST integration.

### Key Concepts and Components

- **AST Test Stubs and Wrappers**: The `marimo/_ast/pytest.py` module defines ways to transform notebook cell functions decorated with `@app.cell` into pytest-recognizable test functions. This uses AST manipulation to build pytest stub functions dynamically from cell function AST nodes. These stubs serve as fake pytest functions that forward fixture arguments and maintain pytest's expected function signatures [marimo/_ast/pytest.py:41-128]().

- **Test Block Naming and Collection**: A unique test stub naming pattern (`MarimoTestBlock_<id>`) is used to identify synthetic pytest test blocks corresponding to notebook cell tests. This enables pytest to discover and collect notebook tests alongside regular tests naturally [marimo/_runtime/pytest.py:12-21]().

- **Fixture and Decorator Analysis**: Functions like `is_pytest_decorator` and `has_fixture_decorator` analyze AST to detect if a function is decorated with pytest fixtures or marks. Fixture decorator evaluation is performed to produce actual pytest fixture decorators at runtime [marimo/_ast/pytest.py:131-202]().

- **Live Module Collection**: Marimo defines a custom live `pytest.Module` subclass (`_LiveModule`) that loads tests from the kernel's live global namespace instead of static source files. This allows unsaved edits in notebook cells to be captured and tested without writing intermediate files. The live module is generated lazily at runtime [marimo/_runtime/pytest.py:148-174]().

- **Test Result Aggregation**: The `MarimoPytestResult` dataclass collects pass/fail/error counts across runs, facilitating summary reporting. This is used by integration test runners to programmatically validate test outcomes [marimo/_runtime/pytest.py:34-68]().

### Dataflow of marimo pytest AST integration

```mermaid
flowchart LR
    A[pytest Collect] --> B[marimo/_ast/pytest.py AST Visitor]
    B --> C[Identify @app.cell decorated functions]
    B --> D[Build marimo test items]
    C --> E[Compile cell to bytecode]
    E --> F[Add to pytest test collection]
    F --> G[pytest runner executes tests respecting dependency graph]
```

This flow captures the transformation from notebook cells to pytest test nodes and runtime execution.

---

## 3. Vitest Frontend Tests

The frontend React and TypeScript codebase uses [vitest](https://vitest.dev/) for unit and integration tests. Vitest is chosen for its native Vite integration and Jest-compatible API.

Features:

- Unit tests focus on React components, state management with Jotai atoms, utilities, and plugin system behavior.
- Snapshot testing validates rendered component trees to detect unintended UI changes.
- Mocks exist for making HTTP requests and WebSocket connections, enabling frontend tests to simulate backend kernel talks in isolation.
- Vitest tests reside in frontend packages, with conventions `.spec.ts` or `.test.ts` for test filenames, integrated into `pnpm test` commands.

Vitest provides fast incremental runs, detailed assertion failures, and source-map-supported debugging for frontend development.

---

## 4. Playwright End-to-End and Visual Regression Testing

Playwright tests enable full-stack, end-to-end validation by launching real browser instances and interacting as a user would.

### Features and Workflow

- **Location:** Tests are stored in `frontend/e2e-tests/`.
- **Test Coverage:** Includes testing cell lifecycle states (queued, running, idle), file loading/saving, UI panels, hotkey workflows, WebSocket-based kernel connections, and kernel backend responses.
- **Browser Support:** Configured to run on Chromium primarily; WebKit and iOS projects are partially disabled or deferred due to flaky tests.
- **Visual Regression:** Captures screenshots for UI states, comparing against baselines to detect visual changes, stored under `e2e-tests/screenshots`.
- **Helper Utilities:** The `frontend/e2e-tests/helper.ts` provides reusable functions for common workflows (cell creation, running, UI navigation, screenshotting, hotkey triggering).
- **Configuration:** Playwright is configured via `frontend/playwright.config.ts` with per-app server commands (edit, run), ports, base URLs, and concurrency settings. A test runner manages server lifecycle and test isolation parameters [frontend/playwright.config.ts:1-208]().

### Playwright Flow Diagram

```mermaid
flowchart LR
    Y[Playwright Test Runner] --> Z[Browser Instance]
    Z --> A[Notebook UI React Web App]
    A --> B[WebSocket Kernel Connection]
    B --> C[Python Kernel / Backend Server]
    C --> D[Kernel Runs Cells & Executes Commands]
    D --> E[Kernel Sends Updates via WebSocket]
    E --> A
    A --> F[UI Output Renders Changes]
    Y --> G[Snapshot Visual Regression Check]
```

This diagram illustrates the interaction between the Playwright test harness, the browser, the React frontend, and the backend kernel.

---

## 5. Snapshot Testing Conventions

Marimo employs snapshot testing across backend and frontend to ensure regression safety and test clarity.

- **Backend pytest snapshots:**
  - Uses pytest snapshot extensions (e.g., `inline-snapshot`).
  - Snapshot files are housed alongside tests or in dedicated `snapshots/` folders.
  - Snapshots capture kernel execution logs, AST transformations, or complex runtime states.
  - Run failures with snapshot mismatches signal that test output has changed and may require snapshot updates.
  
- **Frontend vitest snapshots:**
  - Captures React Virtual DOM serialized output for component tests.
  - Snapshots named according to test file and stored in standard `.snap` files.
  - Developers validate and update snapshots proactively during frontend development.
  
- **Playwright visual snapshots:**
  - Screenshot images for UI states are saved in `e2e-tests/screenshots/`.
  - Visual regression detects unexpected UI changes on screen, an effective guard for UI stability.
  - Helper functions handle screenshot capturing and naming conventions [frontend/e2e-tests/helper.ts:60-75]().

Conventions ensure easy traceability from test code to snapshot files, with clear failure feedback for developers.

---

## 6. Summary Diagram: From Natural Language Testing to Code Entities

```mermaid
graph TD
    NL[ "Natural Language Testing" ] --> PYTEST[ "Pytest Suites" ]
    NL --> VITEST[ "Vitest Frontend Tests" ]
    NL --> PLAYWRIGHT[ "Playwright E2E & Visual Tests" ]
    
    PYTEST --> CONFTST[ "conftest.py Fixtures" ]
    PYTEST --> AST_PYTEST[ "marimo/_ast/pytest.py" ]
    
    VITEST --> FE_COMP[ "React Components" ]
    VITEST --> FE_STATE[ "Frontend State (Jotai)" ]
    
    PLAYWRIGHT --> FE_UI[ "Notebook UI React App" ]
    PLAYWRIGHT --> WS_KERNEL[ "WebSocket Kernel Connection" ]
    PLAYWRIGHT --> BACKEND[ "Python Kernel" ]
    
    AST_PYTEST --> AST_COMP[ "marimo/_ast/compiler.py" ]
    AST_PYTEST --> AST_VISITOR[ "marimo/_ast/visitor.py" ]
    
    BACKEND --> RUNTIME[ "marimo/_runtime/runtime.py" ]
    RUNTIME --> KERNEL[ "Kernel Execution" ]
```

This diagram connects the different test types to their key code entities for better traceability and understanding of test flow within marimo.

---

# References (Sources)

- `tests/_runtime/test_runtime.py:71-206`  
- `tests/conftest.py:28-34`, `54-81`, `108-180`  
- `marimo/_ast/pytest.py:1-203`  
- `marimo/_runtime/pytest.py:1-201`  
- `frontend/playwright.config.ts:1-208`  
- `frontend/e2e-tests/helper.ts:60-75`  
- `tests/_runtime/test_pytest_runtime.py:1-198`  
- `marimo/_ast/compiler.py:29-38`  
- `marimo/_ast/visitor.py:4-30`  

---

This concludes the detailed documentation of marimo's testing infrastructure covering Python backend pytest frameworks with AST integration, frontend vitest tests, Playwright full-stack UI testing, and snapshot testing strategies.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/discord-release.yml](.github/workflows/discord-release.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/link-check.yml](.github/workflows/link-check.yml)
- [.github/workflows/notify-readme-owners.yml](.github/workflows/notify-readme-owners.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/publish-docker.yml](.github/workflows/publish-docker.yml)
- [.github/workflows/release-dev.yml](.github/workflows/release-dev.yml)
- [.github/workflows/release-marimo-base.yml](.github/workflows/release-marimo-base.yml)
- [.github/workflows/release-prod.yml](.github/workflows/release-prod.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test_be.yaml](.github/workflows/test_be.yaml)
- [.github/workflows/test_cli.yaml](.github/workflows/test_cli.yaml)
- [.github/workflows/test_fe.yaml](.github/workflows/test_fe.yaml)
- [.github/workflows/test_marimo_lsp.yaml](.github/workflows/test_marimo_lsp.yaml)
- [.github/workflows/test_no_build.yaml](.github/workflows/test_no_build.yaml)
- [.github/workflows/test_schemas.yaml](.github/workflows/test_schemas.yaml)
- [.github/workflows/test_typos.yaml](.github/workflows/test_typos.yaml)
- [packages/pytest_changed/__init__.py](packages/pytest_changed/__init__.py)
- [tests/_sql/test_engine_utils.py](tests/_sql/test_engine_utils.py)

</details>





## Purpose and Scope

This document details the CI/CD pipeline implemented using GitHub Actions for the marimo codebase. It explains the various workflows responsible for testing (CLI, backend, frontend, Playwright E2E, documentation), their path filtering optimizations, test matrix strategy, and the specialized **marimo-bot** system that enables test releases from pull requests.

The pipeline ensures marimo's code correctness, artifact quality, and reliable releases to various package registries and hosting environments.

## Workflow Organization

The CI/CD ecosystem uses dedicated GitHub Actions workflows targeting distinct parts of the codebase and release processes.

| Workflow Name        | Purpose                                       | Trigger                        | Main Artifacts / Outputs                                            |
|----------------------|-----------------------------------------------|--------------------------------|--------------------------------------------------------------------|
| **test_cli.yaml**     | CLI tests with wheel build & validation        | Push or PR on `main` branch    | Python wheel artifacts; CLI integration test reports               |
| **test_be.yaml**      | Backend Python tests, linting, type checks     | Push or PR on `main` branch    | Python test reports, lint/typecheck results                        |
| **test_fe.yaml**      | Frontend TypeScript lint and unit tests        | Push or PR on `main` branch    | Frontend test coverage reports, linting results                    |
| **playwright.yml**    | End-to-end browser tests with Playwright       | Push or PR on `main` branch    | Playwright screenshot artifacts, test reports                      |
| **docs.yml**          | Documentation build and deployment to Vercel  | Push to `main`, manual dispatch| Built docs site, markdown exports                                  |
| **pages.yml**         | WASM notebook exports to GitHub Pages          | Scheduled weekly, manual dispatch| Exported static notebook HTML/WASM artifacts                       |
| **release.yml**       | Orchestration for production & dev releases    | Push to `main` or tags         | PyPI/TestPyPI packages, npm publish triggers, Docker images        |
| **marimo-bot.yml**    | PR-triggered test releases on comment command  | Issue comments                 | TestPyPI test releases, npm dev-package published, PR comment updates |

Sources:  
[.github/workflows/test_cli.yaml:1-192](),  
[.github/workflows/test_be.yaml:1-190](),  
[.github/workflows/test_fe.yaml:1-199](),  
[.github/workflows/playwright.yml:1-155](),  
[.github/workflows/docs.yml:1-110](),  
[.github/workflows/pages.yml:1-69](),  
[.github/workflows/release.yml:1-182](),  
[.github/workflows/marimo-bot.yml:1-210]()

---

## Path-Based Workflow Optimization

To reduce unnecessary runs and optimize CI minutes, each test workflow uses **dorny/paths-filter** to determine if relevant files changed. This conditional triggering ensures workflows run only when matching files are modified.

### Path Filters Configuration

| Workflow       | Filter Name | Globs Matched                                                  |
|----------------|-------------|----------------------------------------------------------------|
| test_be.yaml   | backend     | `marimo/**`, `tests/**`, `pyproject.toml`                      |
| test_be.yaml   | docs        | `docs/**`                                                      |
| test_fe.yaml   | frontend    | `frontend/**`, `packages/**`, `pnpm-workspace.yaml`           |
| test_cli.yaml  | cli         | `marimo/**`, `tests/_cli/**`, `.github/workflows/test_cli.yaml` |
| playwright.yml | playwright  | `frontend/**`, `marimo/**`, `.github/workflows/playwright.yml`|

### Workflow Path-Filtering Data Flow

```mermaid
graph TB
    subgraph "Workflow path filters"
        TB["test_be.yaml"]
        TF["test_fe.yaml"]
        TC["test_cli.yaml"]
        PW["playwright.yml"]
    end

    TB -->|backend| P_BE["marimo/**, tests/**, pyproject.toml"]
    TB -->|docs| P_DOCS["docs/**"]

    TF -->|frontend| P_FE["frontend/**, packages/**, pnpm-workspace.yaml"]

    TC -->|cli| P_CLI["marimo/**, tests/_cli/**, .github/workflows/test_cli.yaml"]

    PW -->|playwright| P_PW["frontend/**, marimo/**, .github/workflows/playwright.yml"]

    P_BE --> TEST_BE["test_python, test_check jobs"]
    P_DOCS --> TEST_DOCS["test_docs job"]

    P_FE --> TEST_FE["lint_frontend, test_frontend jobs"]

    P_CLI --> TEST_CLI["build_wheel, test_cli jobs"]

    P_PW --> TEST_PW["test Playwright job"]

    style TEST_BE stroke-dasharray: 5 5
    style TEST_FE stroke-dasharray: 5 5
    style TEST_CLI stroke-dasharray: 5 5
    style TEST_PW stroke-dasharray: 5 5
```

Sources:  
[.github/workflows/test_be.yaml:20-37](),  
[.github/workflows/test_fe.yaml:20-34](),  
[.github/workflows/test_cli.yaml:20-33](),  
[.github/workflows/playwright.yml:20-33]()

---

## Backend Test Strategy (OS × Python × Dependencies)

The backend testing workflow (`test_be.yaml`) implements a matrix strategy to cover supported platforms and dependency variants.

### Matrix Dimensions

| Dimension       | Values                                                |
|-----------------|-------------------------------------------------------|
| OS              | `ubuntu-latest`, `macos-latest`, `windows-latest`    |
| Python Versions | 3.10, 3.11, 3.12, 3.13, 3.14                         |
| Dependencies    | - `minimal`: minimal core deps <br> - `core`: standard deps <br> - `core,optional`: full UI & integrations |

This expansive matrix ensures marimo runs correctly in different configurations and dependency sets.

### Selective Testing on PRs

- For **pull requests**, only tests related to files changed in the PR are executed, using a custom `pytest_changed` plugin.
- If the PR has a `"test-all"` label, full tests run regardless of paths.
- On the `main` branch, all tests run unconditionally.

### Test Flags Setup

The workflow determines `changed_from` git baseline and `include_unchanged` flag dynamically for matrix rows. It defaults to:

- `changed_from`: `origin/main` for PRs, or `HEAD~1` for push.
- `include_unchanged`: false for PRs, true otherwise.

This logic reduces CI time by skipping tests for unchanged parts.

### The `pytest_changed` Plugin

This pytest plugin selectively runs tests impacted by code changes relative to a given git reference. It uses `ruff analyze graph` to build the dependency graph of Python files and performs BFS traversal to find affected tests.

#### Key Functions and Flow

- **`get_changed_files(ref, repo_root)`**: Uses `git diff --name-only` to identify Python files changed relative to `ref`. Additionally, marks if any critical config files (e.g., `pyproject.toml`) changed to trigger full tests.
- **`get_dependency_graph(repo_root, direction)`**: Runs `uvx ruff@0.15.18 analyze graph` command to get JSON dependency graph of Python files, mapping files to their dependents or dependencies.
- **`find_affected_files(changed_files, dependency_graph)`**: Uses a breadth-first search to find all files transitively affected by changes based on the dependency graph.
- **Filtering**: Filters the set to test files under the test base directory.

This enables efficient selective test execution reducing unnecessary test runs, especially useful when the backend test matrix is large.

Sources:  
[.github/workflows/test_be.yaml:103-181](),  
[packages/pytest_changed/__init__.py:1-222]()

---

## CLI and Wheel Validation

The CLI test workflow (`test_cli.yaml`) includes:

### Wheel Build and Validation

1. **Frontend Build**: Invokes a composable GitHub Action `build-frontend` to install and build frontend assets with secrets securely fetched via OIDC.  
2. **Wheel Build**: Runs `uv build --wheel` to produce the Python package wheel.  
3. **Wheel Content Check**: Validates that critical directories and files (`marimo/_static/`, `marimo/_lsp/`, `marimo/_tutorials/`, `third_party.txt`, `third_party_licenses.txt`) exist inside the wheel by inspecting its ZIP contents using `unzip -l`.  
4. **LSP Binary Test**: Runs a shell script (`./scripts/test-lsp.sh`) to verify that the Language Server Protocol binaries packaged in the wheel function properly.

### CLI Integration Testing

- Runs on matrix of Ubuntu, macOS, and Windows, all with Python 3.12.
- Disables `xdist` parallelization because tests spawn subprocesses and bind network ports; hence they must run serially.
- Uses the `UV_FIND_LINKS` environment variable to resolve the local wheel instead of PyPI, ensuring tests use the newly built wheel.
- Installs the wheel into a virtualenv and runs pytest on CLI integration tests under `tests/_cli/`.
- Also includes a Pyodide acceptance test — installs the wheel in a Node.js environment with specific Pyodide version and runs a Node-based acceptance script.

Sources:  
[.github/workflows/test_cli.yaml:48-105](),  
[.github/workflows/test_cli.yaml:127-136](),  
[.github/workflows/test_cli.yaml:174-184]()

---

## Playwright End-to-End Pipeline

The Playwright E2E testing workflow automates browser interaction tests covering user flows with the following features:

- Dynamically creates a `.marimo.toml` file and patches `pyproject.toml` to enable **auto-instantiation** of cells, so notebook cells run automatically during playback tests.
- Uses a prebuilt Docker container `mcr.microsoft.com/playwright:v1.62.1-noble` with Playwright 1.62.1 installed.
- Caches Playwright browser artifacts keyed by browser version and OS to speed future runs.
- Runs Playwright tests using `pnpm playwright test` in the `frontend` directory.
- After tests, uploads Playwright report artifacts for analysis.

The workflow tightly integrates with the frontend ecosystem using pnpm and runs under node.js 24.

Sources:  
[.github/workflows/playwright.yml:52-130]()

---

## Testing Docs Build

The `test_be.yaml` workflow also includes a `test_docs` job which:

- Runs when files in `docs/**` change.
- Checks out the codebase with full commit history.
- Builds the documentation using `mkdocs` with strict error checking.
- On failure, posts a summarized PR comment with failure output.

This prevents broken docs deployments and enforces quality.

Sources:  
[.github/workflows/test_be.yaml:38-62](),  
[.github/workflows/test_be.yaml:56-59]()

---

## Release System and marimo-bot

marimo has a robust release system supporting production and development releases, plus special test releases triggered by PR comments.

### Release Types

| Release Class     | Workflow          | Trigger                         | Versioning Scheme                                         |
|-------------------|-------------------|---------------------------------|-----------------------------------------------------------|
| **Production**    | `release.yml` & `release-prod.yml` | Git tag push (e.g. `0.1.0`)     | Semantic version directly from tag                        |
| **Development**   | `release.yml` & `release-dev.yml`  | Push to `main` branch            | Patch version increment + `-dev{n_commits_since_tag}`    |
| **Test Releases** | `marimo-bot.yml`                  | PR comment `/marimo create-test-release` | Patch version appended with `-dev9XXXX` for uniqueness |

### marimo-bot Test Release Flow

The **marimo-bot** workflow enables developers to create on-demand test releases from pull requests by commenting `/marimo create-test-release`. This workflow:

1. Validates the PR commit and comment timestamps to avoid races.
2. Checks out the PR commit SHA.
3. Posts a status comment indicating start.
4. Builds frontend assets using the `build-frontend` action.
5. Modifies `pyproject.toml` to build `marimo-base` variant.
6. Patches version to `X.Y.Z-dev9{random4digits}` for uniqueness.
7. Runs `uv build` to generate Python wheels.
8. Validates wheel size constraints.
9. Uploads wheel and frontend artifacts as GitHub artifacts.
10. Uses `twine` to publish the wheel to TestPyPI.
11. Publishes frontend npm packages with `dev` tag.
12. Updates PR comment with a link pointing to the test release version on marimo.app.

This process provides immediate feedback to developers with an isolated test deployment and reusable packages.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Bot as marimo-bot.yml
    participant TPyPI as TestPyPI
    participant NPM as npm Registry

    Dev->>Bot: Comment "/marimo create-test-release"
    Bot->>Bot: Validate PR commit and comment timestamp
    Bot->>Bot: Post "Starting test release process..." comment
    Bot->>Bot: Build frontend assets with build-frontend action
    Bot->>Bot: Modify pyproject.toml for marimo-base
    Bot->>Bot: Patch version: X.Y.Z-dev9XXXX
    Bot->>Bot: uv build wheels
    Bot->>Bot: Validate wheel size < 2MB
    Bot->>Bot: Upload wheel & frontend artifacts
    Bot->>TPyPI: Publish wheel to TestPyPI
    Bot->>NPM: Publish frontend package with tag "dev"
    Bot->>Dev: Update PR comment with marimo.app?v=VERSION link
```

### Atomic Release Verification

Both official release workflows (`release.yml` and `docs.yml`) perform checks ensuring the current commit SHA is still the latest tip of the `main` branch before proceeding with publishing or deployment. This prevents older CI runs from overwriting newer releases or deploys due to queue delays.

Sources:  
[.github/workflows/marimo-bot.yml:22-135](),  
[.github/workflows/marimo-bot.yml:178-210](),  
[.github/workflows/release.yml:78-99](),  
[.github/workflows/release-dev.yml:58-72]()

---

## Deployment Channels Summary

| Target            | Workflow           | Trigger                        | Description                                                       |
|-------------------|--------------------|-------------------------------|-------------------------------------------------------------------|
| **PyPI**          | `release.yml`      | Tag push                      | Production Python package release to PyPI                         |
| **TestPyPI**      | `release.yml`      | Push to `main` branch         | Development/test Python package release to TestPyPI              |
| **npm Registry**  | `release-prod.yml` & `release-dev.yml` | Workflow calls from release workflows | Publishes `@marimo-team/frontend` and `@marimo-team/islands` npm packages |
| **Docker Images** | `publish-docker.yml`| Workflow call from release    | Docker container images for marimo variants                       |
| **Vercel**        | `docs.yml`         | Push to `main` or manual dispatch | Deploy official documentation site to Vercel                      |
| **GitHub Pages**  | `pages.yml`        | Scheduled weekly, manual trigger | Deploy static WASM notebook demos and exports                     |

Sources:  
[.github/workflows/release.yml:34-75](),  
[.github/workflows/docs.yml:101-110](),  
[.github/workflows/pages.yml:65-69]()

---

# Summary

Marimo's CI/CD pipeline is carefully designed for efficiency, coverage, and robustness. It uses targeted path-based filters to optimize workflows and a comprehensive test matrix for backend Python tests. The CI builds and validates Python wheels with frontend artifacts for multiple platforms, runs Playwright end-to-end tests for UI validation, deploys documentation and static exports, and manages a coordinated multi-channel release workflow. The **marimo-bot** provides PR-level testing releases on demand, enhancing developer feedback and stability before pushing to mainline releases.

This architecture promotes high code quality, stable artifact delivery, and rapid iteration in development.

# References

- See `.github/workflows/test_cli.yaml:1-192`  
- See `.github/workflows/test_be.yaml:1-190`  
- See `.github/workflows/test_fe.yaml:1-199`  
- See `.github/workflows/playwright.yml:1-156`  
- See `.github/workflows/docs.yml:1-111`  
- See `.github/workflows/pages.yml:1-70`  
- See `.github/workflows/release.yml:1-182`  
- See `.github/workflows/marimo-bot.yml:1-210`  
- See `packages/pytest_changed/__init__.py:1-222`

---

# Page: Release and Distribution

# Release and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/discord-release.yml](.github/workflows/discord-release.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/link-check.yml](.github/workflows/link-check.yml)
- [.github/workflows/notify-readme-owners.yml](.github/workflows/notify-readme-owners.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/publish-docker.yml](.github/workflows/publish-docker.yml)
- [.github/workflows/release-dev.yml](.github/workflows/release-dev.yml)
- [.github/workflows/release-marimo-base.yml](.github/workflows/release-marimo-base.yml)
- [.github/workflows/release-prod.yml](.github/workflows/release-prod.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test_be.yaml](.github/workflows/test_be.yaml)
- [.github/workflows/test_cli.yaml](.github/workflows/test_cli.yaml)
- [.github/workflows/test_fe.yaml](.github/workflows/test_fe.yaml)
- [.github/workflows/test_marimo_lsp.yaml](.github/workflows/test_marimo_lsp.yaml)
- [.github/workflows/test_no_build.yaml](.github/workflows/test_no_build.yaml)
- [.github/workflows/test_schemas.yaml](.github/workflows/test_schemas.yaml)
- [.github/workflows/test_typos.yaml](.github/workflows/test_typos.yaml)
- [frontend/src/plugins/impl/DateRangePlugin.tsx](frontend/src/plugins/impl/DateRangePlugin.tsx)
- [frontend/src/plugins/impl/DateTimePickerPlugin.tsx](frontend/src/plugins/impl/DateTimePickerPlugin.tsx)
- [frontend/src/plugins/impl/__tests__/DateTimePickerPlugin.test.tsx](frontend/src/plugins/impl/__tests__/DateTimePickerPlugin.test.tsx)
- [marimo/_ai/text_to_notebook.py](marimo/_ai/text_to_notebook.py)
- [marimo/_cli/upgrade.py](marimo/_cli/upgrade.py)
- [marimo/_config/cli_state.py](marimo/_config/cli_state.py)
- [marimo/_plugins/ui/_impl/dates.py](marimo/_plugins/ui/_impl/dates.py)
- [marimo/_server/recents.py](marimo/_server/recents.py)
- [marimo/_utils/log_formatter.py](marimo/_utils/log_formatter.py)
- [marimo/_utils/xdg.py](marimo/_utils/xdg.py)
- [packages/pytest_changed/__init__.py](packages/pytest_changed/__init__.py)
- [tests/_cli/test_upgrade.py](tests/_cli/test_upgrade.py)
- [tests/_plugins/ui/_impl/test_dates.py](tests/_plugins/ui/_impl/test_dates.py)
- [tests/_sql/test_engine_utils.py](tests/_sql/test_engine_utils.py)

</details>



This document describes marimo's release and distribution infrastructure, covering how packages are built, versioned, and distributed across multiple channels (PyPI, npm, Docker). It details the CI/CD workflows that automate production releases, development releases, and test releases.

For information about the development workflow and testing, see [7.1 Development Workflow](). For CI/CD pipeline details, see [7.3 CI/CD Pipeline]().

## Overview

marimo distributes through three primary channels:

- **PyPI/TestPyPI**: Python packages (`marimo` and `marimo-base`)
- **npm**: Frontend packages (`@marimo-team/frontend` and `@marimo-team/islands`)
- **Docker Hub (ghcr.io)**: Multi-architecture container images

Release workflows are triggered by version tags for production releases or main branch pushes for development releases. A special `marimo-base` variant provides a lightweight (<2MB) distribution without frontend assets.

## Release Types and Triggers

### Release Workflow Triggers

The following diagram maps the high-level release triggers to their corresponding GitHub Actions workflow files and final distribution destinations.

```mermaid
graph TB
    subgraph "Release Triggers"
        TagPush["Git Tag Push<br/>Pattern: [0-9]+.[0-9]+.[0-9]+"]
        MainPush["Main Branch Push"]
        BotComment["PR Comment:<br/>/marimo create-test-release"]
        ManualDispatch["workflow_dispatch"]
    end
    
    subgraph "Workflows (Code Entities)"
        ProdRelease["release.yml<br/>Production Orchestrator"]
        ProdSub["release-prod.yml<br/>Production Builder"]
        DevRelease["release-dev.yml<br/>Development Release Builder"]
        BaseRelease["release-marimo-base.yml<br/>marimo-base Release Builder"]
        TestRelease["marimo-bot.yml<br/>Test Release"]
    end
    
    TagPush --> ProdRelease
    TagPush --> BaseRelease
    MainPush --> ProdRelease
    BotComment --> TestRelease
    ManualDispatch --> ProdRelease
    ManualDispatch --> BaseRelease
    
    ProdRelease --> ProdSub
    ProdSub --> PyPI["PyPI<br/>marimo==X.Y.Z"]
    ProdRelease --> DevRelease
    DevRelease --> TestPyPI["TestPyPI<br/>marimo==X.Y.Z-devN"]
    BaseRelease --> PyPIBase["PyPI<br/>marimo-base==X.Y.Z"]
    TestRelease --> TestPyPITest["TestPyPI<br/>marimo-base==X.Y.Z-dev9NNNN"]
```

This orchestration ensures distinct paths for production, development, and test releases with defined workflow files responsible for building and publishing.

**Sources**:  
- `.github/workflows/release.yml:7-13`  
- `.github/workflows/release-marimo-base.yml:4-8`  
- `.github/workflows/marimo-bot.yml:1-32`  

### Version Patching Strategies

| Release Type  | Version Format          | Example           | Workflow                          |
| ------------- | ----------------------- | ----------------- | -------------------------------- |
| Production    | `X.Y.Z`                 | `0.24.0`          | `release.yml` → `release-prod.yml` |
| Development   | `X.Y.Z-devN`            | `0.24.1-dev42`    | `release.yml` → `release-dev.yml`  |
| Test (Bot)    | `X.Y.Z-dev9NNNN`        | `0.24.0-dev91234` | `marimo-bot.yml`                 |

- The **Production version** is taken directly from the git tag or current `pyproject.toml` version using the `uv version --short` command [pyproject.toml:7-7]().

- The **Development version** appends a `-devN` suffix for intermediate builds on main.

- The **Test version** appends a `-dev9` plus random 4-digit number suffix to ensure uniqueness on TestPyPI. Version patching logic is implemented in the `marimo-bot.yml` workflow:

```bash
current_version=`uv version --short`
random_digits=`shuf -i 1000-9999 -n 1`
MARIMO_VERSION="${current_version}-dev9${random_digits}"
```

This ensures test releases do not clash and can coexist for preview and validation.

**Sources**:  
- `.github/workflows/marimo-bot.yml:102-125`  

## Build Process

### Frontend Build

The frontend build is based on a monorepo managed by `pnpm` and orchestrated by `turbo` build pipelines. The reusable GitHub Action `.github/actions/build-frontend` handles the multi-package build.

```mermaid
graph LR
    subgraph "Frontend Build Steps"
        Install["pnpm install"]
        Build["pnpm turbo build"]
        StaticAssets["marimo/_static/<br/>includes index.html, assets"]
        LSPBuild["marimo/_lsp/<br/>language server components"]
    end
    
    Install --> Build
    Build --> StaticAssets
    Build --> LSPBuild
    
    subgraph "Distribution Variants"
        Standard["Standard Build:<br/>@marimo-team/frontend"]
        Islands["Islands Build:<br/>with VITE_MARIMO_ISLANDS=true"]
    end
    
    Build --> Standard
    Build --> Islands
```

The frontend build outputs static assets bundled as part of the Python package wheel under `marimo/_static/` for the full frontend, and `marimo/_lsp/` for language server protocol components.

**Sources**:  
- `.github/workflows/test_fe.yaml:144-145`  
- `.github/workflows/test_cli.yaml:65-70`  

### Backend Build

The backend is built using the `uv_build` backend per the configuration in `pyproject.toml`:

- The build creates a Python wheel packaging the backend, frontend static assets, LSP assets, and tutorials.

- The wheel is validated to include expected directories and to be under 2MB for the `marimo-base` variant.

```mermaid
graph TB
    subgraph "uv build process"
        PyProject["pyproject.toml"]
        UvBuild["uv build --wheel"]
        Wheel["marimo-*.whl"]
        
        PyProject --> UvBuild
        UvBuild --> Wheel
    end
    
    subgraph "Wheel Validation"
        CheckStatic["Check marimo/_static/"]
        CheckLSP["Check marimo/_lsp/"]
        CheckTutorials["Check marimo/_tutorials/"]
        CheckLicenses["Check third_party.txt"]
        
        Wheel --> CheckStatic
        Wheel --> CheckLSP
        Wheel --> CheckTutorials
        Wheel --> CheckLicenses
    end
```

The build process uses minimal dependencies defined in `pyproject.toml` with optional dependency groups for SQL, sandboxing, AI features etc.

**Sources**:  
- `.github/workflows/test_cli.yaml:71-96`  
- `pyproject.toml:1-59`  

### marimo-base Build

`marimo-base` is a lightweight variant of the main Python package excluding frontend assets, designed to stay below 2MB in wheel size.

The build steps are:

1. Modify `pyproject.toml` to exclude frontend assets by running:

```bash
uv run ./scripts/modify_pyproject_for_marimo_base.py
```

2. Build the package with `uv build`:

```bash
uv build
```

3. Validate the wheel size is under 2MB:

```bash
./scripts/validate_base_wheel_size.sh
```

This `marimo-base` package is then published to PyPI and TestPyPI separately from the full `marimo` package.

**Sources**:  
- `.github/workflows/release-marimo-base.yml:54-61`  
- `.github/workflows/marimo-bot.yml:95-133`  

## Distribution Channels

### PyPI and TestPyPI

marimo uses GitHub Actions for publishing to PyPI and TestPyPI via the trusted publisher OIDC workflow.

- **Production releases**: Upload to PyPI using the `pypi` environment in GitHub Actions [release.yml:34-54]().

- **Development releases**: Upload to TestPyPI on main branch builds using the `testpypi` environment [release.yml:135-154]().

The top-level `release.yml` orchestrates builds and uploads because PyPI trusted publishing does not support reusable workflows directly.

**Sources**:  
- `.github/workflows/release.yml:4-6`  
- `.github/workflows/release.yml:34-54`  
- `.github/workflows/release.yml:135-154`  

### npm Distribution

Frontend JavaScript packages are published to the npm registry using a reusable workflow (`publish-npm.yml`) triggered by test releases (`marimo-bot.yml`).

- The main frontend package is `@marimo-team/frontend`.

- Test releases trigger publishing of dev-tagged npm packages for WASM frontend previews.

**Sources**:  
- `.github/workflows/marimo-bot.yml:166-175`  

### Docker Distribution

Docker container images are built as multi-architecture images targeting `linux/amd64` and `linux/arm64` and published to GitHub Container Registry (`ghcr.io`).

```mermaid
graph TB
    subgraph "Docker Publish Workflow (publish-docker.yml)"
        WaitPyPI["Wait for PyPI release availability"]
        BuildMultiArch["docker buildx build --platform linux/amd64,linux/arm64"]
        PushGHCR["Push images to ghcr.io"]
    end
    
    WaitPyPI --> BuildMultiArch
    BuildMultiArch --> PushGHCR
```

This process runs following successful PyPI production releases ensuring synchronization.

**Sources**:  
- `.github/workflows/release.yml:64-75`  
- `.github/workflows/publish-docker.yml:1-69`  

## Release Workflows

### Production Release (`release.yml`)

Triggered by a git tag push matching the semver pattern (e.g., `0.24.0`).

Steps:

1. Calls the `release-prod.yml` workflow to build the Python wheel and frontend assets.

2. Downloads the built artifacts and uploads the `marimo` package to PyPI.

3. Initiates the Docker image publishing job after PyPI upload completes.

```mermaid
sequenceDiagram
    participant TagPush as Git Tag Push
    participant ReleaseYml as release.yml
    participant ProdRelease as release-prod.yml
    participant PyPI as PyPI
    participant Docker as Docker Publish

    TagPush->>ReleaseYml: Trigger
    ReleaseYml->>ProdRelease: Start Build
    ProdRelease->>ReleaseYml: Artifacts Ready
    ReleaseYml->>PyPI: Upload marimo wheels
    ReleaseYml->>Docker: Trigger docker publish
    Docker->>ghcr: Push multi-arch images
```

**Sources**:  
- `.github/workflows/release.yml:25-75`  

### Development Release

Triggered by a push to the `main` branch (only if the commit is the latest to avoid stale releases).

Steps:

1. Check if the pushed commit is still the main branch tip to avoid wasteful builds.

2. Runs the `release-dev.yml` workflow to build dev versions.

3. Publish `marimo` and `marimo-base` wheels to TestPyPI for development validation.

```mermaid
sequenceDiagram
    participant MainPush as Main Branch Push
    participant ReleaseYml as release.yml
    participant DevRelease as release-dev.yml
    participant TestPyPI as TestPyPI

    MainPush->>ReleaseYml: Trigger
    ReleaseYml->>ReleaseYml: Check if commit is tip
    ReleaseYml->>DevRelease: Build dev packages
    DevRelease->>TestPyPI: Publish marimo & marimo-base dev wheels
```

**Sources**:  
- `.github/workflows/release.yml:81-176`  

### marimo-bot Test Release

Triggered by a `/marimo create-test-release` comment on a Pull Request.

Steps:

1. Patches the version number with a unique suffix (`-dev9NNNN`).

2. Builds frontend assets and a Python wheel.

3. Publishes the wheel to TestPyPI and the frontend package to npm with a `dev` tag.

4. Updates the PR comment with a link to the test release for WASM preview.

```mermaid
sequenceDiagram
    participant PRComment as PR Comment
    participant MarimoBot as marimo-bot.yml
    participant TestPyPI as TestPyPI
    participant NPM as npm Registry
    participant GitHubPR as GitHub PR

    PRComment->>MarimoBot: Trigger test release
    MarimoBot->>MarimoBot: Patch version for uniqueness
    MarimoBot->>MarimoBot: Build frontend & Python wheel
    MarimoBot->>TestPyPI: Publish marimo wheel
    MarimoBot->>NPM: Publish frontend npm package with dev tag
    MarimoBot->>GitHubPR: Comment test release links and info
```

**Sources**:  
- `.github/workflows/marimo-bot.yml:21-197`  

---

# Summary Table: Release Workflow Roles

| Workflow File                      | Role                                            | Invoked By                           | Publishes                                                       |
|----------------------------------|------------------------------------------------|------------------------------------|-----------------------------------------------------------------|
| `.github/workflows/release.yml`           | Main orchestrator for production and development releases | Git tag push, main branch, manual dispatch | Calls prod/dev build workflows and manages uploads               |
| `.github/workflows/release-prod.yml`      | Build production release artifacts             | Called by `release.yml`             | Outputs wheel for PyPI                                           |
| `.github/workflows/release-dev.yml`       | Build development release artifacts            | Called by `release.yml` on main     | Outputs wheel for TestPyPI                                       |
| `.github/workflows/release-marimo-base.yml` | Build and publish lightweight marimo-base wheel | Tag push, manual dispatch           | Publishes `marimo-base` wheel to PyPI/TestPyPI                  |
| `.github/workflows/marimo-bot.yml`        | Manages test releases triggered by PR comments | PR comment "/marimo create-test-release" | Publishes test wheels and frontend npm packages                  |
| `.github/workflows/publish-docker.yml`    | Build and push multi-architecture Docker images| Called by `release.yml` on production | Pushes Docker images to GitHub Container Registry (ghcr.io)    |

---

This orchestration provides a robust, automated pipeline for building, validating, and publishing marimo packages and container images across various distribution platforms ensuring quality, version control, and availability of releases.

# Additional Details on Version Management and Release Differences

- **Versioning is centrally managed** via `uv version` and patched dynamically during workflow runs to generate consistent, semver-compliant versions.

- **Production releases remove any `-dev` suffix** to prevent versions that are non-final.

- **Development releases** have the `-devN` suffix indicating forward progress in the main branch before official version bump.

- **Test releases** add a randomized suffix for uniqueness in PRs, allowing concurrent test deployments without collision.

- **marimo-base** serves as a minimal backend Python package variant excluding frontend bundles for environments where a slim package is preferred.

- **Docker images** wrap the full production release, supporting multi-architecture platforms with buildx.

### Version Check and Upgrade Assistant (CLI)

marimo's CLI includes a periodic version check feature that queries an endpoint (`https://marimo.io/api/oss/latest-version`) to determine if a new release is available. It caches this information daily to avoid excess network calls and prints upgrade instructions when a newer version is found. This is implemented in `marimo/_cli/upgrade.py` which:

- Fetches the latest version from a custom marimo endpoint or PyPI (in test).

- Compares with the current version.

- If a newer version exists, it prints upgrade commands (e.g., `pip install -U marimo`).

- Displays recent update notices fetched from the same API endpoint.

This system ensures users are informed of new stable releases in their CLI environment.

**Sources**:  
- `marimo/_cli/upgrade.py:21-182`  

---

# Key Files and Their Roles

| File Path                            | Role/Description                                              |
|------------------------------------|---------------------------------------------------------------|
| `pyproject.toml`                    | Project metadata, versioning, dependency and build config     |
| `.github/workflows/release.yml`    | Main release orchestration workflow                            |
| `.github/workflows/release-prod.yml` | Production release build workflow                              |
| `.github/workflows/release-dev.yml` | Development release build workflow                             |
| `.github/workflows/release-marimo-base.yml` | Lightweight base package release workflow                |
| `.github/workflows/marimo-bot.yml` | Test releases triggered from PR comments                      |
| `.github/workflows/publish-docker.yml` | Docker build and push workflow                                |
| `scripts/modify_pyproject_for_marimo_base.py` | Script to transform pyproject for marimo-base             |
| `scripts/validate_base_wheel_size.sh` | Validates wheel size for marimo-base                         |

---

# Summary Mermaid Diagram: Release Distribution Artifact Flow

```mermaid
flowchart TD
  GitHubPush(["GitHub Event<br/>(Tag / Main Push / PR Comment)"])
  ReleaseYML["release.yml"]
  ProdBuild["release-prod.yml<br/>Build Production Artifacts"]
  DevBuild["release-dev.yml<br/>Build Development Artifacts"]
  BaseBuild["release-marimo-base.yml<br/>Build marimo-base Artifacts"]
  TestRelease["marimo-bot.yml<br/>Build Test Artifacts"]
  
  PyPI["PyPI<br/>Production marimo"]
  TestPyPI["TestPyPI<br/>Development marimo / marimo-base"]
  PyPIBase["PyPI & TestPyPI marimo-base"]
  NPMPublish["npm Publish<br/>(@marimo-team/frontend & islands)"]
  DockerPublish["Docker Publish<br/>Multi-arch images ghcr.io"]
  
  GitHubPush -->|Tag Push| ReleaseYML
  GitHubPush -->|Main Push| ReleaseYML
  GitHubPush -->|PR Comment| TestRelease
  ReleaseYML --> ProdBuild
  ReleaseYML --> DevBuild
  ReleaseYML --> BaseBuild
  
  ProdBuild --> PyPI
  DevBuild --> TestPyPI
  BaseBuild --> PyPIBase
  TestRelease --> TestPyPI
  TestRelease --> NPMPublish
  ProdBuild --> DockerPublish
```

---

# Conclusion

marimo's release and distribution system incorporates carefully designed workflows for multi-channel delivery. It differentiates production, development, and test releases by versioning and targets multiple package ecosystems and container registries. This system leverages GitHub Actions, Monorepo frontend builds, Python wheel builds, and Docker multiplatform publishing to streamline consistent and reliable deployments.

---

**Sources**:  
- `.github/workflows/release.yml`  
- `.github/workflows/release-prod.yml`  
- `.github/workflows/release-dev.yml`  
- `.github/workflows/release-marimo-base.yml`  
- `.github/workflows/marimo-bot.yml`  
- `.github/workflows/publish-docker.yml`  
- `pyproject.toml`  
- `.github/workflows/test_cli.yaml`  
- `.github/workflows/test_fe.yaml`  
- `marimo/_cli/upgrade.py`

---

# Page: Documentation, Tutorials, and Examples

# Documentation, Tutorials, and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_Chinese.md](README_Chinese.md)
- [README_Japanese.md](README_Japanese.md)
- [README_Spanish.md](README_Spanish.md)
- [README_Traditional_Chinese.md](README_Traditional_Chinese.md)
- [docs/_static/js/page_actions.js](docs/_static/js/page_actions.js)
- [docs/faq.md](docs/faq.md)
- [docs/getting_started/index.md](docs/getting_started/index.md)
- [docs/getting_started/installation.md](docs/getting_started/installation.md)
- [docs/getting_started/key_concepts.md](docs/getting_started/key_concepts.md)
- [docs/getting_started/quickstart.md](docs/getting_started/quickstart.md)
- [docs/guides/coming_from/jupyter.md](docs/guides/coming_from/jupyter.md)
- [docs/guides/coming_from/jupytext.md](docs/guides/coming_from/jupytext.md)
- [docs/guides/deploying/deploying_kubernetes.md](docs/guides/deploying/deploying_kubernetes.md)
- [docs/guides/deploying/deploying_skypilot.md](docs/guides/deploying/deploying_skypilot.md)
- [docs/guides/editor_features/watching.md](docs/guides/editor_features/watching.md)
- [docs/guides/exporting/quarto.md](docs/guides/exporting/quarto.md)
- [docs/guides/generate_with_ai/customize_your_agent.md](docs/guides/generate_with_ai/customize_your_agent.md)
- [docs/guides/generate_with_ai/index.md](docs/guides/generate_with_ai/index.md)
- [docs/guides/generate_with_ai/marimo_pair.md](docs/guides/generate_with_ai/marimo_pair.md)
- [docs/guides/generate_with_ai/text_to_notebook.md](docs/guides/generate_with_ai/text_to_notebook.md)
- [docs/guides/index.md](docs/guides/index.md)
- [docs/guides/interactivity.md](docs/guides/interactivity.md)
- [docs/guides/molab.md](docs/guides/molab.md)
- [docs/guides/outputs.md](docs/guides/outputs.md)
- [docs/guides/publishing/embedding.md](docs/guides/publishing/embedding.md)
- [docs/guides/publishing/github.md](docs/guides/publishing/github.md)
- [docs/guides/publishing/index.md](docs/guides/publishing/index.md)
- [docs/guides/publishing/mkdocs.md](docs/guides/publishing/mkdocs.md)
- [docs/guides/publishing/playground.md](docs/guides/publishing/playground.md)
- [docs/guides/reactivity.md](docs/guides/reactivity.md)
- [docs/guides/reusing_functions.md](docs/guides/reusing_functions.md)
- [docs/guides/wasm.md](docs/guides/wasm.md)
- [docs/guides/working_with_data/dataframes.md](docs/guides/working_with_data/dataframes.md)
- [docs/index.md](docs/index.md)
- [docs/reading.md](docs/reading.md)
- [docs/recipes.md](docs/recipes.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [docs/vercel.json](docs/vercel.json)
- [examples/misc/colliding_blocks_and_pi.py](examples/misc/colliding_blocks_and_pi.py)
- [examples/misc/notebook_dir.py](examples/misc/notebook_dir.py)
- [examples/outputs/plots.py](examples/outputs/plots.py)
- [examples/running_cells/multiple_definitions.py](examples/running_cells/multiple_definitions.py)
- [examples/third_party/chroma/multimodal_retrieval.py](examples/third_party/chroma/multimodal_retrieval.py)
- [examples/ui/dataframe.py](examples/ui/dataframe.py)
- [frontend/src/components/editor/KernelStartupErrorModal.tsx](frontend/src/components/editor/KernelStartupErrorModal.tsx)
- [frontend/src/components/editor/renderers/cell-array.tsx](frontend/src/components/editor/renderers/cell-array.tsx)
- [marimo/_tutorials/__init__.py](marimo/_tutorials/__init__.py)
- [marimo/_tutorials/dataflow.py](marimo/_tutorials/dataflow.py)
- [marimo/_tutorials/external_dependencies.py](marimo/_tutorials/external_dependencies.py)
- [marimo/_tutorials/fileformat.py](marimo/_tutorials/fileformat.py)
- [marimo/_tutorials/for_jupyter_users.py](marimo/_tutorials/for_jupyter_users.py)
- [marimo/_tutorials/intro.py](marimo/_tutorials/intro.py)
- [marimo/_tutorials/layout.py](marimo/_tutorials/layout.py)
- [marimo/_tutorials/markdown.py](marimo/_tutorials/markdown.py)
- [marimo/_tutorials/markdown_format.md](marimo/_tutorials/markdown_format.md)
- [marimo/_tutorials/plots.py](marimo/_tutorials/plots.py)
- [marimo/_tutorials/sql.py](marimo/_tutorials/sql.py)
- [marimo/_tutorials/ui.py](marimo/_tutorials/ui.py)
- [mkdocs.yml](mkdocs.yml)
- [tests/_convert/markdown/snapshots/dataflow.md.txt](tests/_convert/markdown/snapshots/dataflow.md.txt)
- [tests/_convert/markdown/snapshots/marimo_for_jupyter_users.md.txt](tests/_convert/markdown/snapshots/marimo_for_jupyter_users.md.txt)
- [tests/_convert/markdown/snapshots/sql.md.txt](tests/_convert/markdown/snapshots/sql.md.txt)
- [tests/snapshots/optional-dependencies-sql.txt](tests/snapshots/optional-dependencies-sql.txt)

</details>



This section provides an in-depth technical overview of the documentation ecosystem, tutorial infrastructure, and example galleries in the marimo codebase. It explains the implementation and design of the mkdocs documentation site, the script-based tutorial system located in `marimo/_tutorials/`, the use of code snippets and smoke tests, and the example notebooks gallery. Additionally, it covers the documentation generation tooling related to AI model metadata (`llms.txt`), formatting, and usage within marimo's broader ecosystem.

---

## 1. MkDocs Documentation Site Structure

Marimo's official documentation website is built using [MkDocs](https://www.mkdocs.org/), a static site generator specifically designed for writing project documentation in markdown format.

### Implementation Details

- The core configuration is defined in the root `mkdocs.yml` file.
- The `edit_uri` is configured as `edit/main/docs/` to generate GitHub "Edit" links for each documentation page.
- The `watch` setting includes both the `docs/` directory (where markdown files live) and the main `marimo/` source directory, enabling automatic rebuilds when source code or documentation changes.
- The navigation bar (`nav`) is extensively structured to include:
  - The root marimo index (`docs/index.md`)
  - Getting Started section (`docs/getting_started/`) with installation, quickstart, and core concepts
  - User Guide (`docs/guides/`) containing detailed guides on reactivity, interactivity, AI integration, apps, scripts, exporting, deploying, configuration, and much more.
- A suite of markdown extensions is enabled, including:
  - `MarimoBlocksExtension` (likely custom for marimo-specific callouts)
  - Multiple `pymdownx` extensions for callouts, emoji, better emphasis, task lists, inline code, snippets, superfences (for Mermaid), and math via KaTeX.
- Social links and icons are defined under `extra.social` pointing to GitHub, Discord, Mastodon, Twitter, PyPI, YouTube, and Reddit, enhancing community and support access.
- Mermaid diagrams are supported via custom markdown fences, allowing rich diagrams to be embedded in docs.

This setup enables authors to easily write rich documentation that includes interactive callouts, diagrams, and cross-references, facilitating onboarding and deep technical insights.

### Directory and Navigation Diagram

```mermaid
flowchart TB
    MkDocs["mkdocs.yml configuration"]

    MkDocs --> DocsFolder["docs/ (markdown source)"]
    MkDocs --> MarimoSrc["marimo/ (source code)"]
    MkDocs --> Nav["nav section in mkdocs.yml"]
    Nav --> IndexPage["marimo: index.md"]
    Nav --> GettingStarted["Getting Started (docs/getting_started/)"]
    GettingStarted --> Install["Installation (docs/getting_started/installation.md)"]
    GettingStarted --> Quickstart["Quickstart (docs/getting_started/quickstart.md)"]
    GettingStarted --> KeyConcepts["Key Concepts (docs/getting_started/key_concepts.md)"]

    Nav --> UserGuide["User Guide (docs/guides/)"]
    UserGuide --> Reactivity["Running cells (guides/reactivity.md)"]
    UserGuide --> Interactivity["Interactive elements (guides/interactivity.md)"]
    UserGuide --> Data["Working with data (guides/working_with_data/)"]
    UserGuide --> AI["Generate with AI (guides/generate_with_ai/)"]
    UserGuide --> Editor["Editor features (guides/editor_features/)"]
    UserGuide --> Apps["Apps (guides/apps.md)"]
    UserGuide --> Scripts["Scripts (guides/scripts.md)"]
```

Sources:  
`mkdocs.yml:1-160`  
`docs/index.md:1-154`  

---

## 2. Tutorial System in `marimo/_tutorials/`

Marimo bundles a set of built-in interactive tutorials implemented as marimo notebooks saved as Python scripts in the `marimo/_tutorials/` directory. These tutorials serve as executable learning materials demonstrating marimo's reactive capabilities, UI elements, markdown integrations, and more.

### Implementation Overview

- Each tutorial is a standalone Python script marked with inline metadata annotations to specify script characteristics, Python version requirements, and dependencies, e.g.:

  ```python
  # /// script
  # requires-python = ">=3.12"
  # dependencies = [
  #     "marimo",
  # ]
  # ///
  ```

- Tutorials instantiate a `marimo.App()` object, which is the core container for reactive notebook cells.
- Notebook cells are defined using the `@app.cell` decorator, each representing a reactive unit of code or markdown.
- Tutorials utilize `mo.md()` to generate markdown content rendered in the frontend.
- Interactive UI elements such as sliders, dropdowns, accordions are used for user engagement via `mo.ui.*`.
- Cells can be marked with flags like `hide_code=True` to hide internals and focus on outputs or instructions.

### Reactive Execution in Tutorials

- Tutorials demonstrate how modifying a UI element or code triggers automatic reactive re-execution of dependent cells.
- Users learn by interacting with live UI widgets embedded in the tutorial which showcase marimo's dataflow model.
- Example: A slider controlling the number of leaf emojis displayed dynamically updates a markdown heading.

### Example: Tutorial Structure Flow

```mermaid
flowchart TB
    ImportMO["import marimo as mo"]
    AppInstance["Create marimo.App() (app)"]
    DefineCells["@app.cell decorators define reactive cells"]
    MarkdownCells["Use mo.md() for tutorial text and formatting"]
    UIElements["Insert interactive UI elements via mo.ui (slider, dropdown)"]
    UserInteraction["User interacts with UI elements"]
    ReactiveUpdate["marimo reactive engine re-runs dependent cells"]
    UIUpdate["Rendered UI updates with new outputs"]

    ImportMO --> AppInstance --> DefineCells
    DefineCells --> MarkdownCells
    DefineCells --> UIElements
    UIElements --> UserInteraction --> ReactiveUpdate --> UIUpdate
```

### Key Classes and Functions

| Name           | Role                                            | Location/Example                                      |
|----------------|-------------------------------------------------|------------------------------------------------------|
| `App`          | Main reactive application container             | `marimo.App()` (tutorial scripts)                    |
| `@app.cell`    | Decorator to define a reactive notebook cell    | `marimo/_tutorials/intro.py` lines 15-230            |
| `mo.md()`      | Render markdown content as HTML                  | Used in tutorial cells, e.g. `marimo/_tutorials/markdown.py` |
| `mo.ui.slider()` | Interactive slider UI element                   | Used for reactive interactivity demo                  |
| `mo.ui.dropdown()` | Select/dropdown UI element                     | Used in tutorials for interactive choices             |

Sources:  
`marimo/_tutorials/intro.py:1-257`  
`marimo/_tutorials/markdown.py:1-285`  
`marimo/_tutorials/dataflow.py:1-253`  

---

## 3. Documentation Generation Scripts (`llms.txt`)

While `llms.txt` contents are not fully shown, it is part of the documentation generation tooling pipeline related to AI integration in marimo.

- It serves as a script or configuration file used to generate or sync AI model metadata, such as provider definitions, supported models, and prompt templates.
- This metadata informs the AI provider abstraction layer inside marimo, powering features like the chat interface, AI code completions, and agent panels.
- Integration points exist between this generation output and the frontend UI components (dropdowns to pick AI providers/models) and backend MCP server modules.
- This tooling supports keeping the AI-related documentation and runtime configurations current and consistent.

Sources:  
- Indirect references in AI integration docs and `README.md`  
- References from `docs/guides/editor_features/ai_completion.md` and AI server sections  

---

## 4. Code Snippets and Smoke Tests

Marimo provides a variety of reusable code snippets and "recipes" for common notebook tasks. These promote best practices and rapid notebook development.

### Snippets and Recipes

- Located primarily in `docs/recipes.md`.
- Each snippet represents a marimo cell or sequence of cells implementing:
  - Conditional display of outputs
  - Timers and periodic execution (`mo.ui.refresh`)
  - Forms requiring submission (`.form()`)
  - Grouping UI elements into arrays or dictionaries (`mo.ui.array`, `mo.ui.dictionary`)
  - Techniques for controlling execution flow (`mo.stop()`)
- Snippets are intended as drop-in building blocks or learning aids for users.

### Smoke Tests

- Although not explicitly detailed here, smoke tests validate core functionality such as:
  - Reactive execution correctness
  - UI element interaction and data binding
  - Markdown rendering accuracy
- These tests ensure tutorials and docs examples remain correct as the codebase evolves.
- Likely implemented using pytest with marimo’s pytest integration, running against tutorial and example notebooks in CI.

Sources:  
`docs/recipes.md:1-253`  
Testing references are hinted throughout but not directly shown.

---

## 5. Examples Gallery (`examples/` directory)

Marimo includes a curated gallery of example notebooks in the `examples/` directory, exemplifying capabilities and use cases.

### Notable Examples

- `examples/misc/colliding_blocks_and_pi.py`: A physics simulation combining cell interactions.
- `examples/third_party/chroma/multimodal_retrieval.py`: Example of third-party integration with Chroma vector DB.
- `examples/outputs/plots.py`: Demonstrates plotting and display integration.
- Other examples likely showcase reactive execution edge cases, UI element usage, AI integration, and data visualization.

### Role in the Ecosystem

- These examples serve both as documentation supplements and reference projects.
- They are executable, enabling users & developers to explore marimo’s full feature set practically.
- Accessible from the public docs site and the GitHub repo under `examples/`.
- Provide diverse scenarios including scientific computing, data science, and AI-enhanced notebooks.

Sources:  
`README.md:38-107`  
Indirect references from docs navigation and folder listings.

---

## 6. Bridging Natural Language Concepts and Code Entities in marimo Documentation and Tutorials

Marimo’s documentation and tutorial infrastructure is designed such that user-facing natural language concepts correspond closely with explicit code entities and runtime constructs. This relationship is critical for understanding and extending marimo’s reactive notebook system.

### Diagram 1: Mapping User Concepts in Tutorials to Code Entities

```mermaid
flowchart LR
    subgraph Natural_Language_Space
        UItext["User reads tutorial text"]
        UIactions["User interacts with UI elements (slider, dropdown)"]
        DocsSite["User browses MkDocs documentation site"]
        ExampleGallery["User explores example notebooks gallery"]
    end

    subgraph Code_Entity_Space
        TutorialScripts["marimo/_tutorials/*.py (tutorial scripts)"]
        AppInstance["marimo.App instance (app)"]
        CellDecorator["@app.cell decorator"]
        MoMdFunction["mo.md() for markdown output"]
        MoUIElements["mo.ui.* for interactive UI elements"]
        MkDocsConfig["mkdocs.yml config"]
        DocsMarkdownFiles["docs/*.md markdown files"]
        ExamplesDir["examples/*.py example notebooks"]
    end

    UItext --> MoMdFunction
    UIactions --> MoUIElements
    TutorialScripts --> AppInstance
    TutorialScripts --> CellDecorator
    DocsSite --> MkDocsConfig
    DocsSite --> DocsMarkdownFiles
    ExampleGallery --> ExamplesDir
```

### Diagram 2: Reactive Execution Flow Bridging User Interaction to Code Runtime

```mermaid
flowchart TD
    UserUI["User modifies UI element (e.g., slider)"] -->|triggers| ReactiveEngine["marimo reactive execution engine"]
    ReactiveEngine --> ReRunCell["Execute changed @app.cell cell"]
    ReRunCell --> StaticAnalysis["Static analysis: detect cell defs/refs"]
    StaticAnalysis --> DAGGraph["Directed Acyclic Graph of cells"]
    DAGGraph --> PropagateRuns["Automatically run dependent cells"]
    PropagateRuns --> UpdateOutputs["Update UI and markdown outputs"]
    UpdateOutputs --> UserUI
```

This diagram demonstrates how changes in the tutorial UI propagate through marimo's reactive engine, triggering code execution and output updates seamlessly.

Sources:  
`marimo/_tutorials/intro.py:15-230`  
`docs/index.md:94-154 (reactive execution explanation)`  
`marimo/_tutorials/dataflow.py:1-253`  

---

## Summary and Best Practices

Marimo’s documentation, tutorial, and example infrastructure represents a comprehensive, integrated ecosystem:

- **mkdocs.yml** configures a rich documentation website with extended markdown capabilities and social/community integrations.
- **Tutorials** are shipped as executable marimo notebooks inside `marimo/_tutorials/`, embodying best practices and leveraging the reactive model with interactive UI bindings.
- **Documentation scripts** such as `llms.txt` support AI metadata syncing, enabling AI-assisted coding and learning features.
- **Code snippets** and **smoke tests** in the docs provide reusable patterns and ensure correctness of tutorials as marimo evolves.
- **Examples gallery** offers practical demos spanning diverse domains and usage scenarios.
- All layers connect clearly from natural language concepts in docs/tutorials to matching concrete code entities (`App`, `@app.cell`, `mo.md`, `mo.ui.*`).

**For developers and contributors:**

- Place tutorial content in `marimo/_tutorials/` as reactive notebook scripts for ease of execution and testing.
- Update `mkdocs.yml` and markdown files under `docs/` to maintain coherent user guides.
- Enhance snippets in `docs/recipes.md` for common patterns.
- Add or update examples in `examples/` to showcase new features or best practices.
- Use diagrams to illustrate the mapping between user concepts and code architecture, reinforcing understanding.

---

**Additional Resources:**

- Launch tutorials locally with CLI commands such as `marimo tutorial intro`.
- Explore examples by running or editing files under `examples/`.
- Deepen understanding of reactive execution by studying `marimo/_tutorials/dataflow.py` or the `guides/reactivity.md` documentation.

---

### Sources

- `README.md:1-107`  
- `mkdocs.yml:1-160`  
- `docs/index.md:1-154`  
- `marimo/_tutorials/intro.py:1-257`  
- `marimo/_tutorials/markdown.py:1-285`  
- `marimo/_tutorials/dataflow.py:1-253`  
- `docs/recipes.md:1-253`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [examples/ui/button.py](examples/ui/button.py)
- [frontend/src/components/data-table/data-table.tsx](frontend/src/components/data-table/data-table.tsx)
- [frontend/src/components/editor/actions/useCellActionButton.tsx](frontend/src/components/editor/actions/useCellActionButton.tsx)
- [frontend/src/components/editor/cell/CellStatus.tsx](frontend/src/components/editor/cell/CellStatus.tsx)
- [frontend/src/components/editor/cell/code/cell-editor.tsx](frontend/src/components/editor/cell/code/cell-editor.tsx)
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
- [frontend/src/plugins/impl/DataTablePlugin.tsx](frontend/src/plugins/impl/DataTablePlugin.tsx)
- [frontend/src/plugins/impl/data-frames/DataFramePlugin.tsx](frontend/src/plugins/impl/data-frames/DataFramePlugin.tsx)
- [frontend/src/plugins/plugins.ts](frontend/src/plugins/plugins.ts)
- [frontend/src/stories/cell.stories.tsx](frontend/src/stories/cell.stories.tsx)
- [frontend/src/stories/dataframe.stories.tsx](frontend/src/stories/dataframe.stories.tsx)
- [marimo/__init__.py](marimo/__init__.py)
- [marimo/_ast/app.py](marimo/_ast/app.py)
- [marimo/_ast/cell.py](marimo/_ast/cell.py)
- [marimo/_ast/compiler.py](marimo/_ast/compiler.py)
- [marimo/_ast/sql_visitor.py](marimo/_ast/sql_visitor.py)
- [marimo/_ast/visitor.py](marimo/_ast/visitor.py)
- [marimo/_output/builder.py](marimo/_output/builder.py)
- [marimo/_plugins/ui/__init__.py](marimo/_plugins/ui/__init__.py)
- [marimo/_plugins/ui/_impl/dataframes/dataframe.py](marimo/_plugins/ui/_impl/dataframes/dataframe.py)
- [marimo/_plugins/ui/_impl/table.py](marimo/_plugins/ui/_impl/table.py)
- [marimo/_plugins/ui/_impl/tables/default_table.py](marimo/_plugins/ui/_impl/tables/default_table.py)
- [marimo/_plugins/ui/_impl/tables/ibis_table.py](marimo/_plugins/ui/_impl/tables/ibis_table.py)
- [marimo/_plugins/ui/_impl/tables/narwhals_table.py](marimo/_plugins/ui/_impl/tables/narwhals_table.py)
- [marimo/_plugins/ui/_impl/tables/pandas_table.py](marimo/_plugins/ui/_impl/tables/pandas_table.py)
- [marimo/_plugins/ui/_impl/tables/polars_table.py](marimo/_plugins/ui/_impl/tables/polars_table.py)
- [marimo/_plugins/ui/_impl/tables/table_manager.py](marimo/_plugins/ui/_impl/tables/table_manager.py)
- [marimo/_plugins/ui/_impl/utils/dataframe.py](marimo/_plugins/ui/_impl/utils/dataframe.py)
- [marimo/_pyodide/pyodide_session.py](marimo/_pyodide/pyodide_session.py)
- [marimo/_runtime/app/kernel_runner.py](marimo/_runtime/app/kernel_runner.py)
- [marimo/_runtime/app/script_runner.py](marimo/_runtime/app/script_runner.py)
- [marimo/_runtime/context/kernel_context.py](marimo/_runtime/context/kernel_context.py)
- [marimo/_runtime/context/script_context.py](marimo/_runtime/context/script_context.py)
- [marimo/_runtime/context/types.py](marimo/_runtime/context/types.py)
- [marimo/_runtime/runtime.py](marimo/_runtime/runtime.py)
- [marimo/_runtime/watch/__init__.py](marimo/_runtime/watch/__init__.py)
- [marimo/_runtime/watch/_directory.py](marimo/_runtime/watch/_directory.py)
- [marimo/_runtime/watch/_file.py](marimo/_runtime/watch/_file.py)
- [marimo/_runtime/watch/_path.py](marimo/_runtime/watch/_path.py)
- [marimo/_smoke_tests/run_button.py](marimo/_smoke_tests/run_button.py)
- [marimo/_utils/asyncio_utils.py](marimo/_utils/asyncio_utils.py)
- [tests/_ast/test_app.py](tests/_ast/test_app.py)
- [tests/_ast/test_compiler.py](tests/_ast/test_compiler.py)
- [tests/_ast/test_sql_visitor.py](tests/_ast/test_sql_visitor.py)
- [tests/_ast/test_visitor.py](tests/_ast/test_visitor.py)
- [tests/_output/test_builder.py](tests/_output/test_builder.py)
- [tests/_plugins/ui/_impl/dataframes/test_dataframe.py](tests/_plugins/ui/_impl/dataframes/test_dataframe.py)
- [tests/_plugins/ui/_impl/tables/test_default_table.py](tests/_plugins/ui/_impl/tables/test_default_table.py)
- [tests/_plugins/ui/_impl/tables/test_ibis_table.py](tests/_plugins/ui/_impl/tables/test_ibis_table.py)
- [tests/_plugins/ui/_impl/tables/test_narwhals.py](tests/_plugins/ui/_impl/tables/test_narwhals.py)
- [tests/_plugins/ui/_impl/tables/test_pandas_table.py](tests/_plugins/ui/_impl/tables/test_pandas_table.py)
- [tests/_plugins/ui/_impl/tables/test_polars_table.py](tests/_plugins/ui/_impl/tables/test_polars_table.py)
- [tests/_plugins/ui/_impl/test_table.py](tests/_plugins/ui/_impl/test_table.py)
- [tests/_plugins/ui/_impl/utils/test_dataframe_utils.py](tests/_plugins/ui/_impl/utils/test_dataframe_utils.py)
- [tests/_pyodide/test_pyodide_session.py](tests/_pyodide/test_pyodide_session.py)
- [tests/_runtime/test_context.py](tests/_runtime/test_context.py)
- [tests/_runtime/test_dataflow.py](tests/_runtime/test_dataflow.py)
- [tests/_runtime/test_dataflow_cases.py](tests/_runtime/test_dataflow_cases.py)
- [tests/_runtime/test_runtime.py](tests/_runtime/test_runtime.py)
- [tests/_utils/test_asyncio_utils.py](tests/_utils/test_asyncio_utils.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/snapshots/api.txt](tests/snapshots/api.txt)

</details>



This glossary defines terms, jargon, abbreviations, and domain-specific concepts used throughout the marimo codebase. It is intended for engineers onboarding to the project, explaining system components, designs, and their corresponding code implementations with references for easy lookup.

---

## Reactive Execution & Dataflow

### Directed Acyclic Graph (DAG)
The DAG is the central data structure representing dependencies between notebook cells. Every cell is a node; edges encode variable dependencies from one cell to others. This graph model enables marimo's reactive execution and dependency tracking.

- **Implementation**: Managed by `DirectedGraph` class in `marimo/_runtime/dataflow.py`.
- **Static Analysis**: Uses `ScopedVisitor` for Python AST analysis (`marimo/_ast/visitor.py`) and `SQLVisitor` for embedded SQL (`marimo/_ast/sql_visitor.py`).
- **Change Propagation**: Updates to definitions in one cell mark dependent cells as stale via this graph structure.

### Reactive Re-execution
When a cell changes, the kernel triggers re-execution of that cell and all downstream dependent cells, ensuring notebook state stays consistent.

- **Trigger**: Controlled in `Kernel.run()` and related methods in `marimo/_runtime/runtime.py`.
- **Execution**: The `cell_runner` function in `marimo/_runtime/runner/cell_runner.py` handles per-cell execution, capturing outputs and updating state flags.
- **Stale Flag**: Cells have a `stale` boolean indicating if they need re-execution due to upstream dependency changes.

### Stale Cell
A cell flagged as "stale" means its inputs have changed but it has not been re-executed with those changes yet.

- **Representation**: Stored as part of the `RuntimeStateType` in `CellImpl` objects (`marimo/_ast/cell.py`).
- **Frontend Model**: Reflected in `cellRuntime` data in the frontend's central state atom (`frontend/src/core/cells/cells.ts`).

### Definitions (defs) and References (refs)
- **defs**: Variables assigned in a cell (definitions).
- **refs**: Variables used (read) in a cell (references).
- **Extraction**: Extracted during cell compilation by static AST visitors (`compile_cell` in `marimo/_ast/compiler.py`).
- **Runtime Access**: User code can query their current cell's defs and refs via runtime functions `marimo.defs()` and `marimo.refs()` (`marimo/_runtime/runtime.py`).

---

## System Architecture Entities

The following diagram maps natural language system concepts to code entities:

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["Notebook App"]
    B["Execution Kernel"]
    C["UI Element"]
    D["Web Server"]
  end

  subgraph "Code Entity Space"
    A1["App (marimo/_ast/app.py)"]
    B1["Kernel (marimo/_runtime/runtime.py)"]
    C1["UIElement (marimo/_plugins/ui/_core/ui_element.py)"]
    D1["create_asgi_app (marimo/_server/asgi.py)"]
  end

  A --> A1
  B --> B1
  C --> C1
  D --> D1
```

---

## UI Plugin System

### UIElement
`UIElement` forms the base class for creating reactive, Python-embedded UI widgets that synchronize frontend state with the backend kernel.

- **Implementation**: `UIElement` in `marimo/_plugins/ui/_core/ui_element.py`.
- **Reactive Model**: Changes to UIElement values propagate from frontend → backend, triggering re-execution of dependent cells.
- **Widgets**: Includes sliders, buttons, input fields, tables, and more.

### TableManager
An abstraction for managing tables and dataframes inside UI elements supporting multiple backends (e.g., Pandas, Polars, Narwhals). It provides APIs for sorting, filtering, searching, and transformation.

- **Interface**: Base `TableManager` class implemented in `marimo/_plugins/ui/_impl/tables/table_manager.py`.
- **Backend Implementations**: Varying by data engine (Pandas, Narwhals, Polars) with polymorphic behavior.
- **Frontend Widget**: Represented in the React `DataTablePlugin` (`frontend/src/plugins/impl/DataTablePlugin.tsx`).

---

## Frontend State Management

### notebookAtom
The central Jotai atom managing the entire notebook state in the frontend.

- **Definition**: `notebookAtom` in `frontend/src/core/cells/cells.ts`.
- **Data Stored**:
  - Ordered multi-column cell IDs.
  - Static cell data (code, config).
  - Runtime cell state (status, outputs).
  - React refs to cell editors.
  - Undo/redo history.
  - Scroll target and logs.

### NotebookState Structure

| Property           | Type                          | Description                                                 |
|--------------------|-------------------------------|-------------------------------------------------------------|
| `cellIds`          | `MultiColumn<CellId>`          | Ordered layout of cells by column                           |
| `cellData`         | `Record<CellId, CellData>`     | Static code and config per cell                             |
| `cellRuntime`      | `Record<CellId, CellRuntimeState>` | Execution status and outputs                                |
| `cellHandles`      | `Record<CellId, React.Ref>`    | Editor component references                                 |
| `history`          | `HistoryEntry[]`               | Undo history for deletes and moves                          |
| `scrollKey`        | `CellId | null`                | Cell to scroll viewport to                                  |
| `cellLogs`         | `CellLog[]`                    | Message logs from execution                                 |
| `untouchedNewCells`| `Set<CellId>`                  | Cells created with hidden code enabled temporarily         |

- A special internal scratch cell exists with ID `SCRATCH_CELL_ID`.
- See source for details: `frontend/src/core/cells/cells.ts` [lines 60-160]().

---

## Server & CLI Terminology

### Session
A notebook execution context.

- **Backend Session**: Represented as `SessionImpl` in server middleware/session management code (`marimo/_server/sessions.py`).
- **Pyodide Session**: In-browser WASM-based execution context, implemented as `PyodideSession` (`marimo/_pyodide/pyodide_session.py`).

### Export Modes

- **Static HTML Export**: Produces fully standalone HTML documents capturing notebook output without live execution.
- **WASM Export**: Outputs notebooks packaged for client-side Pyodide execution (in-browser Python kernel).

### Sandbox (uv)
An isolated Python environment used for safe notebook execution with explicit package management.

- **Package Metadata**: Declared via PEP 723 inline script metadata.
- **Implementation**: CLI sandbox mode (`marimo/_cli/sandbox.py`) and package managers like `PypiPackageManager` (`marimo/_runtime/packages/pypi_package_manager.py`).

---

## Data Flow Diagram: Frontend to Kernel Execution

```mermaid
graph LR
  subgraph Frontend [TypeScript Frontend]
    CE["CellEditor (frontend/src/components/editor/cell/code/cell-editor.tsx)"] -->|runCell()| REQ["Request Client (core/network/requests.ts)"]
  end

  subgraph Server [Python Backend]
    REQ -->|WebSocket/HTTP request| SESS["PyodideSession (marimo/_pyodide/pyodide_session.py)"]
    SESS -->|passes commands| KERN["Kernel (marimo/_runtime/runtime.py)"]
    KERN -->|ExecuteCellCommand| RUN["cell_runner (marimo/_runtime/runner/cell_runner.py)"]
  end

  subgraph Execution
    RUN -->|Executes Python code| CELL["CellImpl (marimo/_ast/cell.py)"]
  end
```

This flow illustrates how the frontend UI sends cell execution commands leading to kernel execution and reactive updates.

---

## Abbreviations and Terminology

| Abbreviation  | Meaning                                                   |
|---------------|-----------------------------------------------------------|
| **AST**       | Abstract Syntax Tree (via Python `ast` module)            |
| **LSP**       | Language Server Protocol (autocompletion, linting support)|
| **RTC**       | Real-Time Collaboration                                   |
| **WASM**      | WebAssembly; Pyodide used for in-browser notebook runtime |
| **MB / MR / MF** | Lint rule categories: Marimo Breaking, Runtime, Formatting |

---

## Summary Table: Key Classes and Their Roles

| Term              | Code Entity                                        | Role / Description                                               |
|-------------------|----------------------------------------------------|-----------------------------------------------------------------|
| App               | `App` (`marimo/_ast/app.py`)                       | Core notebook model; manages cell lifecycle and reactive graph  |
| Kernel            | `Kernel` (`marimo/_runtime/runtime.py`)            | Main execution engine; manages cell runs and dependency graph   |
| UIElement         | `UIElement` (`marimo/_plugins/ui/_core/ui_element.py`) | Base reactive widget object for UI plugin system               |
| DirectedGraph     | `DirectedGraph` (`marimo/_runtime/dataflow.py`)    | Reactive DAG of cell dependencies and change propagation        |
| ScopedVisitor     | `ScopedVisitor` (`marimo/_ast/visitor.py`)         | Static AST visitor extracting cell defs and refs                 |
| notebookAtom      | `notebookAtom` (`frontend/src/core/cells/cells.ts`) | Central frontend state store for cells and runtime              |
| PyodideSession    | `PyodideSession` (`marimo/_pyodide/pyodide_session.py`) | Browser-side Python kernel via WASM                             |
| create_asgi_app   | `create_asgi_app` (`marimo/_server/asgi.py`)       | Builds the ASGI HTTP server application                          |

---

Sources:  
[marimo/_runtime/runtime.py:1-214](), [marimo/_ast/visitor.py:1-245](), [marimo/_plugins/ui/_core/ui_element.py:1-80](), [frontend/src/core/cells/cells.ts:60-160](), [marimo/_ast/app.py:1-215](), [marimo/_pyodide/pyodide_session.py:90-196](), [marimo/_server/asgi.py:150-170](), [marimo/_cli/sandbox.py:25-45](), [marimo/_runtime/packages/pypi_package_manager.py:90-130](), [frontend/src/components/editor/cell/code/cell-editor.tsx:90-180]()