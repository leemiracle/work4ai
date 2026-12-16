<!-- source: DeepWiki mcp.deepwiki.com · repo Acly/krita-ai-diffusion · page 2 Plugin Architecture and Root Orchestration · fetched 2026-11-19 -->

# Plugin Architecture and Root Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ai_diffusion/__init__.py](ai_diffusion/__init__.py)
- [ai_diffusion/ai_diffusion.action](ai_diffusion/ai_diffusion.action)
- [ai_diffusion/backend/server.py](ai_diffusion/backend/server.py)
- [ai_diffusion/eventloop.py](ai_diffusion/eventloop.py)
- [ai_diffusion/extension.py](ai_diffusion/extension.py)
- [ai_diffusion/ui/__init__.py](ai_diffusion/ui/__init__.py)
- [ai_diffusion/ui/actions.py](ai_diffusion/ui/actions.py)
- [ai_diffusion/util.py](ai_diffusion/util.py)
- [ai_diffusion/win32.py](ai_diffusion/win32.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [scripts/images.py](scripts/images.py)
- [scripts/package.py](scripts/package.py)
- [scripts/translation.py](scripts/translation.py)
- [tests/test_util.py](tests/test_util.py)

</details>



This page documents the plugin's integration with Krita, the Root singleton's role in coordinating all subsystems, and the document-to-model mapping architecture. It covers the entry point, the extension lifecycle, and the event loop integration required for asynchronous communication.

## Overview

The `krita-ai-diffusion` plugin uses a centralized orchestration pattern where a single `Root` singleton manages all major subsystems and coordinates per-document state. The plugin integrates with Krita through the extension system and Dock widgets, maintaining separate `Model` instances for each open document while sharing common resources like the server connection and model libraries.

**Key Architectural Principles:**

| Principle | Implementation |
|-----------|----------------|
| **Single Root Orchestrator** | `root.py` manages all subsystem lifecycles and provides access to shared resources. |
| **Per-Document Isolation** | One `Model` instance per Krita document to ensure independent generation states. |
| **Asynchronous Integration** | A custom event loop bridge (`eventloop.py`) allows `asyncio` to run within Krita's Qt event loop. |
| **Lazy Initialization** | Models are created on-demand when a document becomes active or is accessed. |
| **Signal-Driven State** | Extensive use of `pyqtSignal` and `ObservableProperties` for reactive UI updates. |

Sources: [ai_diffusion/extension.py:18-23](), [ai_diffusion/model/root.py:28-30]()

## Plugin Entry Point and Lifecycle

The plugin follows the standard Krita Python plugin structure, using an `Extension` class to initialize logic and a `DockWidgetFactory` to provide the UI.

### Extension Initialization

The `AIToolsExtension` class in `ai_diffusion/extension.py` is the primary entry point. It is registered with Krita at the bottom of the file.

Title: Extension Initialization and Registration
```mermaid
graph TD
    Krita["Krita Instance"] -->|loads| Extension["AIToolsExtension<br/>(extension.py)"]
    Extension -->|1. setup loop| EventLoop["eventloop.setup()"]
    Extension -->|2. load config| Settings["settings.load()"]
    Extension -->|3. init root| Root["root.init()"]
    Extension -->|4. setup actions| Actions["createActions()"]
    
    Krita -->|registers| Dock["DockWidgetFactory<br/>'imageDiffusion'"]
    Dock -->|instantiates| UI["ImageDiffusionWidget<br/>(ui/diffusion.py)"]
```

**Key Lifecycle Methods:**
- **`__init__`**: Sets up the Python environment, initializes the `eventloop`, loads settings, and calls `root.init()` [ai_diffusion/extension.py:19-51](). It also starts a `debugpy` server if the module is present for developer mode [ai_diffusion/extension.py:27-35]().
- **`setup`**: Triggers the `root.autostart()` sequence to begin server connection attempts and UI updates [ai_diffusion/extension.py:53-54]().
- **`shutdown`**: Ensures the local server is terminated via `root.server.terminate()` and the event loop is stopped when Krita closes [ai_diffusion/extension.py:56-58]().
- **`createActions`**: Registers global Krita actions (e.g., "generate", "settings", "cancel") that can be bound to shortcuts or menus [ai_diffusion/extension.py:65-87]().

Sources: [ai_diffusion/extension.py:18-93](), [ai_diffusion/__init__.py:15-23]()

### Actions System

The `extension.py` defines actions that map Krita UI commands to plugin logic. Most of these actions are routed through `ai_diffusion/ui/actions.py`, which determines the correct model behavior based on the current workspace.

| Action Name | Function in `ui/actions.py` | Behavior |
|-------------|---------------------------|----------|
| `ai_diffusion_generate` | `generate()` | Routes to `model.generate()`, `upscale_image()`, or `generate_live()` based on active workspace [ai_diffusion/ui/actions.py:5-16](). |
| `ai_diffusion_cancel` | `cancel_active()` | Cancels the currently running job for the active document [ai_diffusion/ui/actions.py:19-21](). |
| `ai_diffusion_apply` | `apply()` | Applies the selected generated result or live preview to the document [ai_diffusion/ui/actions.py:39-45](). |

Sources: [ai_diffusion/extension.py:60-87](), [ai_diffusion/ui/actions.py:1-87]()

## Root Singleton Architecture

The `Root` class (instantiated as the `root` singleton in `ai_diffusion/model/root.py`) serves as the central orchestrator, maintaining exactly one instance of each major subsystem and managing the lifecycle of per-document `Model` instances.

### Root Components and Responsibilities

Title: Root Orchestrator and Subsystems
```mermaid
graph TB
    Root["Root Singleton<br/>(model/root.py)"]
    
    subgraph "Shared Subsystems"
        Connection["Connection<br/>(backend/connection.py)"]
        Server["Server<br/>(backend/server.py)"]
        Files["FileLibrary<br/>(backend/resources.py)"]
        Workflows["WorkflowCollection<br/>(model/custom_workflow.py)"]
        Update["AutoUpdate<br/>(backend/updates.py)"]
    end
    
    subgraph "Document Management"
        ModelsList["_models: list[PerDocument]"]
        NullModel["_null_model<br/>(Fallback)"]
    end
    
    Root --> Connection
    Root --> Server
    Root --> Files
    Root --> Workflows
    Root --> Update
    Root --> ModelsList
    Root --> NullModel
```

**Shared Subsystem Roles:**
- **`Connection`**: Manages the WebSocket/HTTP client and connection state machine [ai_diffusion/model/root.py:44]().
- **`Server`**: Manages the lifecycle (install, start, stop) of the local ComfyUI process [ai_diffusion/model/root.py:43]().
- **`FileLibrary`**: A registry of available checkpoints, LoRAs, and other resources [ai_diffusion/model/root.py:45]().
- **`WorkflowCollection`**: Manages custom ComfyUI graphs imported from files or the document [ai_diffusion/model/root.py:46]().

Sources: [ai_diffusion/model/root.py:28-55]()

## Event Loop Integration

Krita runs on a Qt event loop, but the plugin requires `asyncio` for non-blocking network communication (WebSockets) and server management. `ai_diffusion/eventloop.py` provides the bridge.

### Implementation Detail

The integration uses a `QTimer` to periodically drive the `asyncio` event loop.

Title: Qt and Asyncio Event Loop Integration
```mermaid
sequenceDiagram
    participant Qt as Qt Event Loop
    participant Timer as QTimer (20ms)
    participant Bridge as eventloop.py
    participant Async as asyncio Loop
    
    Qt->>Timer: Timeout
    Timer->>Bridge: process_python_events()
    Bridge->>Async: run_forever() until stop
    Async->>Async: Execute pending tasks
    Async-->>Bridge: stop()
    Bridge-->>Qt: Return control
```

**Key Functions:**
- **`setup()`**: Initializes a `QTimer` with a 20ms interval that calls `process_python_events` [ai_diffusion/eventloop.py:16-20]().
- **`process_python_events()`**: Briefly runs the `asyncio` loop to process any pending network or background tasks [ai_diffusion/eventloop.py:10-13]().
- **`run(future)`**: Schedules a coroutine on the loop and ensures it starts immediately by calling `_loop.stop()` to yield back to the timer loop [ai_diffusion/eventloop.py:23-37]().
- **`stop()`**: Cleans up the `QTimer` and closes the `asyncio` loop during plugin shutdown [ai_diffusion/eventloop.py:40-49]().

Sources: [ai_diffusion/eventloop.py:1-50]()

## Summary of Key Classes

| Class | File | Role |
|-------|------|------|
| `AIToolsExtension` | `ai_diffusion/extension.py` | Krita plugin entry point; manages high-level setup/shutdown and action registration. |
| `Root` | `ai_diffusion/model/root.py` | Singleton orchestrator; manages subsystems and per-document models. |
| `Server` | `ai_diffusion/backend/server.py` | Manages local ComfyUI installation and process lifecycle [ai_diffusion/backend/server.py:69-82](). |
| `ImageDiffusionWidget` | `ai_diffusion/ui/diffusion.py` | The main Krita DockWidget that hosts the UI [ai_diffusion/extension.py:90-92](). |
| `eventloop` | `ai_diffusion/eventloop.py` | Provides the bridge between Qt's event loop and Python's `asyncio`. |

Sources: [ai_diffusion/extension.py:18-93](), [ai_diffusion/model/root.py:28-55](), [ai_diffusion/eventloop.py:1-20]()

---

