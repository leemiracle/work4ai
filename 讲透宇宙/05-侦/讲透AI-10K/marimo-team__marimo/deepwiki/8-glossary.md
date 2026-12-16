<!-- source: DeepWiki mcp.deepwiki.com · repo marimo-team/marimo · page 8 Glossary · fetched 2026-11-19 -->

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