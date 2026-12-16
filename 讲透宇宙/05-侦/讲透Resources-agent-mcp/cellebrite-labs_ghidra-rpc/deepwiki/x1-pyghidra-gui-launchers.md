<!-- source: DeepWiki mcp.deepwiki.com · repo cellebrite-labs/ghidra-rpc · extra page PyGhidra & GUI Launchers · fetched 2026-11-16 -->

# PyGhidra & GUI Launchers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [ghidra_rpc/server/_gui_launcher.py](ghidra_rpc/server/_gui_launcher.py)
- [ghidra_rpc/server/context.py](ghidra_rpc/server/context.py)
- [ghidra_rpc/server/launcher.py](ghidra_rpc/server/launcher.py)
- [ghidra_rpc/server/tools/version_tracking.py](ghidra_rpc/server/tools/version_tracking.py)

</details>



## Purpose and Scope

This page documents the server-side launcher architecture in `ghidra-rpc`, specifically covering `ghidra_rpc/server/launcher.py` and `ghidra_rpc/server/_gui_launcher.py`. It details how the Java Virtual Machine (JVM) is initialized via `pyghidra`, how headless and GUI execution contexts are instantiated, platform-specific re-execution constraints (such as macOS framework Python), and project pre-creation requirements for GUI mode.

Sources:
- `ghidra_rpc/server/launcher.py:1-141`
- `ghidra_rpc/server/_gui_launcher.py:1-83`

---

## Environment Validation

Before any interaction with PyGhidra or Ghidra internals occurs, the launcher verifies the host environment configuration. The core validation function `_validate_ghidra_install()` checks the presence and validity of the `GHIDRA_INSTALL_DIR` environment variable [ghidra_rpc/server/launcher.py:15-31]().

```python
def _validate_ghidra_install() -> str:
    ghidra_dir = os.environ.get("GHIDRA_INSTALL_DIR")
    if not ghidra_dir:
        raise RuntimeError("GHIDRA_INSTALL_DIR environment variable is not set...")
    ...
```

If unset or pointing to an invalid directory, a `RuntimeError` is raised with configuration instructions.

Sources:
- `ghidra_rpc/server/launcher.py:15-31`

---

## Headless Initialization

Headless context creation relies on `create_headless_context(session)`, which validates the installation, initializes the global PyGhidra runtime, and instantiates the `HeadlessContext` container [ghidra_rpc/server/launcher.py:33-42]() [ghidra_rpc/server/context.py:175-201]().

```mermaid
graph TD
    A["create_headless_context"] --> B["_validate_ghidra_install"]
    B --> C["pyghidra.start"]
    C --> D["HeadlessContext(session)"]
    D --> E["GhidraProject.openProject / createProject"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Headless Context Initialization Flow*

Sources:
- `ghidra_rpc/server/launcher.py:33-42`
- `ghidra_rpc/server/context.py:175-201`

---

## GUI Launch Sequence & `GuiRpcLauncher`

GUI mode requires a specialized lifecycle manager because Ghidra's Swing User Interface (GUI) must run concurrently on its own event thread while interacting with daemon control structures. 

### GUI Context Creation Flow

`create_gui_context(session)` orchestrates several prerequisite steps before handing off control to `GuiRpcLauncher`:
1. Validates the Ghidra installation path [ghidra_rpc/server/launcher.py:52]().
2. Invokes macOS framework Python re-execution if applicable [ghidra_rpc/server/launcher.py:55]().
3. Ensures the target `.gpr` project exists on disk using a short-lived headless subprocess (`_ensure_project_exists`) [ghidra_rpc/server/launcher.py:69,93-113]().
4. Instantiates and starts `GuiRpcLauncher` [ghidra_rpc/server/launcher.py:71-72]().

```mermaid
graph TD
    A["create_gui_context"] --> B["_validate_ghidra_install"]
    B --> C["_ensure_macos_framework_python"]
    C --> D["_ensure_project_exists"]
    D --> E["GuiRpcLauncher(session.project_gpr)"]
    E --> F["GuiRpcLauncher.start"]
    F --> G["GuiContext(session, launcher)"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 2: GUI Context Initialization Data Flow*

Sources:
- `ghidra_rpc/server/launcher.py:44-76`

---

## `GuiRpcLauncher` Implementation

`GuiRpcLauncher` subclasses `PyGhidraLauncher` from the `pyghidra` package [ghidra_rpc/server/_gui_launcher.py:12-15](). It handles process arguments, application model IDs on Windows, shutdown hooks, and Swing EDT dispatching.

```mermaid
graph TD
    A["GuiRpcLauncher._launch"] --> B["Runtime.getRuntime.addShutdownHook"]
    B --> C["Ghidra.main"]
    C --> D["GuiRpcLauncher.run_gui_event_loop"]
    D --> E["_is_exiting.wait"]
    
    F["GuiRpcLauncher.request_shutdown"] --> G["Swing.runLater(do_close)"]
    G --> H["front_end_tool.close"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 3: GUI Event Loop and Shutdown Lifecycle*

### Key Methods in `GuiRpcLauncher`

- `_launch(self)`: Disables auto-restoration behavior by passing the `.gpr` path directly to `ghidra.GhidraRun`. Registers a JVM shutdown hook (`_is_exiting.set`) and executes `Ghidra.main` on a worker thread with redirected standard streams [ghidra_rpc/server/_gui_launcher.py:26-52]().
- `run_gui_event_loop(self)`: Blocks the calling thread until a JVM exit or shutdown event is triggered (`self._is_exiting.wait()`), handling macOS application loops if necessary [ghidra_rpc/server/_gui_launcher.py:53-59]().
- `request_shutdown(self)`: Requests a clean close by scheduling `front_end_tool.close()` on the Swing Event Dispatch Thread (EDT) via `Swing.runLater()` [ghidra_rpc/server/_gui_launcher.py:60-74]().
- `wait_for_shutdown(self, timeout)`: Polls the exit event flag up to the specified timeout duration [ghidra_rpc/server/_gui_launcher.py:76-82]().

Sources:
- `ghidra_rpc/server/_gui_launcher.py:15-83`

---

## Platform-Specific Constraints & Import-Order Rules

### macOS Framework Python Re-Execution
On macOS, starting the JVM via PyGhidra requires the Python interpreter to run inside a framework application bundle (`Python.app`). If `sys.executable` does not point to the framework Python, `_ensure_macos_framework_python()` intercepts startup, sets the `GHIDRA_RPC_REEXEC` environment flag, and re-executes the process via `os.execve()` [ghidra_rpc/server/launcher.py:115-140]().

### Project Pre-Creation Rationale
Ghidra's `GhidraRun` runner accepts an existing project path as a command-line parameter to open it directly on startup [ghidra_rpc/server/_gui_launcher.py:27-34](). However, `GhidraRun` cannot *create* non-existent projects. Because initializing the full GUI launcher process prevents subsequent headless initialization in the same process, `_ensure_project_exists()` runs a short-lived headless subprocess (`_CREATE_PROJECT_SNIPPET`) to guarantee the `.gpr` file and directory structure exist before `GuiRpcLauncher` starts [ghidra_rpc/server/launcher.py:63-70,78-113]().

Sources:
- `ghidra_rpc/server/launcher.py:63-140`
- `ghidra_rpc/server/_gui_launcher.py:26-52`

---

