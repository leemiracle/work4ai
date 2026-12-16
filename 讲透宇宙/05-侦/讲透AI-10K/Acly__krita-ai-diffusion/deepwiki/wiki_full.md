# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [ai_diffusion/__init__.py](ai_diffusion/__init__.py)
- [ai_diffusion/backend/server.py](ai_diffusion/backend/server.py)
- [docs/src/assets/custom-graph/export.png](docs/src/assets/custom-graph/export.png)
- [docs/src/assets/installation/local-install.png](docs/src/assets/installation/local-install.png)
- [docs/src/assets/installation/server-options.png](docs/src/assets/installation/server-options.png)
- [docs/src/assets/installation/sign-in.png](docs/src/assets/installation/sign-in.png)
- [docs/src/content/docs/installation.mdx](docs/src/content/docs/installation.mdx)
- [docs/src/icons/bootstrap/windows.svg](docs/src/icons/bootstrap/windows.svg)
- [docs/src/icons/simple/intel.svg](docs/src/icons/simple/intel.svg)
- [media/screenshot-1.png](media/screenshot-1.png)
- [media/screenshot-2.png](media/screenshot-2.png)
- [media/screenshot-3.png](media/screenshot-3.png)
- [media/screenshot-5.png](media/screenshot-5.png)
- [media/screenshot-6.png](media/screenshot-6.png)
- [media/screenshot-installation.png](media/screenshot-installation.png)
- [media/screenshot-style.png](media/screenshot-style.png)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [scripts/images.py](scripts/images.py)
- [scripts/package.py](scripts/package.py)
- [scripts/translation.py](scripts/translation.py)

</details>



## Purpose and Scope

This wiki documents the internal architecture, systems, and implementation details of the Krita AI Diffusion plugin. It is intended for developers who need to understand, modify, or extend the plugin codebase. For user-facing documentation, refer to the project README and user guide at docs.interstice.cloud.

This overview provides a high-level introduction to the plugin's architecture, core components, and data flow. For detailed information about specific subsystems, see:
- Plugin orchestration: [Plugin Architecture and Root Orchestration](#2)
- Workflow execution: [Core Workflow Execution System](#3)
- Document state management: [Document and Model System](#4)
- User interface: [User Interface System](#5)
- Resource handling: [Resource and Model Management](#6)
- Server management: [Server Management](#7)

## What is Krita AI Diffusion?

Krita AI Diffusion is a Python plugin for Krita (digital painting application) that integrates generative AI capabilities into image editing workflows. The plugin enables users to generate, inpaint, upscale, and modify images using diffusion models (Stable Diffusion 1.5, SDXL, Illustrious, Flux) without leaving Krita.

**Primary Design Goals** [README.md:9-20]():
- **Precision and Control**: Restrict generation to selections, use control layers (ControlNet, IP-Adapter), and define regional prompts.
- **Workflow Integration**: Seamless integration with Krita's painting tools, automatic resolution handling, and minimal AI-specific UI clutter.
- **Local and Open**: Run locally on user hardware with open-source models, with an optional cloud service for a quick start.

**Key Capabilities**:
- **Inpainting**: Use selections for generative fill, expansion, or object removal [README.md:26]().
- **Live Painting**: Real-time canvas interpretation [README.md:27]().
- **Upscaling**: Tiled processing for 4k/8k+ resolutions [README.md:28]().
- **ControlNet & IP-Adapter**: Guidance via sketches, poses, depth, or reference images [README.md:31-32]().
- **Regions**: Area-specific text descriptions defined by layers [README.md:33]().

**Sources**: [README.md:1-129](), [ai_diffusion/__init__.py:1-3]()

## System Architecture

The plugin follows a layered architecture with separation between UI, orchestration, workflow logic, and backend execution:

### Architecture Overview Diagram
Title: High-Level Architecture
```mermaid
graph TB
    subgraph Krita["Krita Application Layer"]
        KritaApp["Krita Instance"]
        KritaDoc["KritaDocument"]
        KritaCanvas["Canvas/Layers"]
    end
    
    subgraph Plugin["Plugin Core Layer"]
        Root["Root Singleton<br/>(root.py)"]
        Connection["Connection<br/>(connection.py)"]
        Model["Model instances<br/>(model.py)"]
        FileLibrary["FileLibrary<br/>(files.py)"]
        WorkflowCollection["WorkflowCollection<br/>(custom_workflow.py)"]
    end
    
    subgraph UI["User Interface Layer"]
        ImageDiffusionWidget["ImageDiffusionWidget<br/>(ui/diffusion.py)"]
        Workspaces["Workspace Panels:<br/>Generation, Upscale,<br/>Live, Animation, Custom"]
        Settings["Settings Dialogs"]
    end
    
    subgraph Workflow["Workflow Engine Layer"]
        WorkflowInput["WorkflowInput API<br/>(api.py)"]
        WorkflowFunctions["workflow.generate()<br/>workflow.inpaint()<br/>workflow.refine()"]
        ComfyWorkflow["ComfyWorkflow<br/>node graph builder"]
    end
    
    subgraph Backend["Backend Layer"]
        Server["Server Manager<br/>(server.py)"]
        ComfyClient["ComfyClient<br/>(comfy_client.py)"]
        CloudClient["CloudClient<br/>(cloud_client.py)"]
        ComfyUI["ComfyUI Process"]
    end
    
    KritaApp -->|"hosts plugin"| Root
    KritaDoc -->|"wrapped by"| Model
    Root -->|"creates per document"| Model
    Root -->|"manages"| Connection
    Root -->|"provides"| FileLibrary
    Root -->|"provides"| WorkflowCollection
    
    ImageDiffusionWidget -->|"observes"| Root
    ImageDiffusionWidget -->|"displays"| Workspaces
    Workspaces -->|"interact with"| Model
    
    Model -->|"prepares"| WorkflowInput
    WorkflowInput -->|"processed by"| WorkflowFunctions
    WorkflowFunctions -->|"builds"| ComfyWorkflow
    
    Connection -->|"uses"| ComfyClient
    Connection -->|"uses"| CloudClient
    ComfyClient -->|"communicates with"| ComfyUI
    Server -->|"manages lifecycle of"| ComfyUI
    
    ComfyWorkflow -->|"sent via"| Connection
    ComfyUI -->|"executes"| ComfyWorkflow
```

The **Root singleton** (found in `ai_diffusion/root.py`) serves as the central coordinator, maintaining all plugin instances. Each open Krita document receives its own **Model** instance [ai_diffusion/model.py:126-130](), managing per-document state like generation parameters and job queues. 

The **Connection** class (found in `ai_diffusion/connection.py`) abstracts backend communication, supporting managed (local ComfyUI), external, and cloud modes. The **Workflow Engine** transforms high-level user intent into executable ComfyUI node graphs via the `WorkflowInput` API [ai_diffusion/api.py:31]().

**Sources**: [ai_diffusion/model.py:126-178](), [README.md:84-90]()

## Plugin Lifecycle and State Management

The plugin follows a lifecycle from initialization through document management to generation execution:

### Lifecycle State Machine
Title: Plugin and Document Lifecycle
```mermaid
stateDiagram-v2
    [*] --> PluginInit: "Krita starts"
    
    PluginInit --> RootInit: "extension.init()"
    RootInit --> ServerCheck: "Root.init()"
    
    state ServerCheck {
        [*] --> CheckMode
        CheckMode --> ManagedMode: "ServerMode.managed"
        CheckMode --> CloudMode: "ServerMode.cloud"
        CheckMode --> ExternalMode: "ServerMode.external"
        
        ManagedMode --> ServerStopped: "check Server.state"
        ServerStopped --> ServerInstalling: "ServerState.stopped"
        ServerInstalling --> ServerStarting: "Server.start()"
        ServerStarting --> Connecting: "server running"
        
        CloudMode --> AuthCheck: "check settings.access_token"
        AuthCheck --> AuthMissing: "token empty"
        AuthCheck --> Connecting: "token present"
        
        ExternalMode --> Connecting: "use settings.server_url"
        
        Connecting --> DiscoverModels: "Connection._connect()"
        DiscoverModels --> Connected: "models loaded"
        
        Connected --> [*]
        AuthMissing --> [*]
    }
    
    Connected --> WaitForDoc: "ConnectionState.connected"
    
    WaitForDoc --> DocOpened: "user opens/creates document"
    
    DocOpened --> ModelCreate: "Root.create_model()"
    ModelCreate --> ModelSync: "ModelSync._load()"
    ModelSync --> WorkspaceReady: "restore persisted state"
    
    state WorkspaceReady {
        [*] --> UIActive
        UIActive --> JobPrepare: "user clicks generate"
        JobPrepare --> JobQueue: "Model.generate()"
        JobQueue --> JobExecute: "Connection.client.enqueue()"
        JobExecute --> JobFinished: "results received"
        JobFinished --> UIActive: "update display"
    }
    
    WorkspaceReady --> DocClosed: "user closes document"
    DocClosed --> ModelDestroy: "ModelSync._save()"
    ModelDestroy --> WaitForDoc: "Model removed from Root"
    
    WaitForDoc --> [*]: "Krita exits"
```

**Initialization Sequence**:
1. Krita calls the extension's `init()` method via `AIToolsExtension` [ai_diffusion/extension.py:46]().
2. `Root.init()` creates singleton instances: `Server`, `Connection`, `FileLibrary`, and `WorkflowCollection`.
3. The plugin attempts to auto-connect based on `ServerMode` settings [ai_diffusion/backend/server.py:90-91]().

**Document Lifecycle**:
- `ModelSync` [ai_diffusion/persistence.py:117-125]() loads persisted state from document annotations (e.g., `ui.json`).
- Each `Model` maintains an independent `JobQueue` [ai_diffusion/model.py:171]().
- On document close, `ModelSync._save()` persists state back to document annotations [ai_diffusion/persistence.py:144-164]().

**Sources**: [ai_diffusion/model.py:165-187](), [ai_diffusion/persistence.py:117-175](), [ai_diffusion/backend/server.py:47-56]()

## Data Flow: From User Input to Generated Image

Title: Generation Data Flow
```mermaid
flowchart LR
    subgraph UserInput["User Input Space"]
        UserAction["User Actions:<br/>brush strokes, prompts,<br/>parameter adjustments"]
        KritaLayers["Krita Layers:<br/>paint, selection,<br/>control images"]
    end
    
    subgraph ModelState["Model State Management"]
        ModelInstance["Model instance<br/>(model.py)"]
        Regions["RootRegion + Region<br/>(region.py)"]
        JobQueue["JobQueue<br/>(jobs.py)"]
    end
    
    subgraph WorkflowPrep["Workflow Preparation"]
        PrepareWorkflow["Model._generate()"]
        ExtractImages["extract images/masks<br/>from KritaDocument"]
        ProcessRegions["process_regions()"]
        BuildInput["construct WorkflowInput"]
    end
    
    subgraph WorkflowExecution["Workflow Construction"]
        WorkflowInput["WorkflowInput dataclass"]
        WorkflowFuncs["workflow.generate() or<br/>workflow.inpaint()"]
        ComfyWorkflowBuilder["ComfyWorkflow builder"]
        NodeGraph["ComfyUI JSON graph"]
    end
    
    subgraph Communication["Client-Server Communication"]
        ConnectionEnqueue["Connection.client.enqueue()"]
        ClientImpl["ComfyClient or<br/>CloudClient"]
    end
    
    subgraph BackendExecution["Backend Execution"]
        ComfyUIServer["ComfyUI server process"]
        GeneratedImage["Generated image data"]
    end
    
    subgraph ResultHandling["Result Processing"]
        ClientMessage["ClientMessage events"]
        JobResult["Job.results<br/>ImageCollection"]
        UIUpdate["HistoryWidget update"]
    end
    
    UserAction --> ModelInstance
    KritaLayers --> ModelInstance
    ModelInstance --> Regions
    
    ModelInstance --> PrepareWorkflow
    KritaLayers --> ExtractImages
    ExtractImages --> PrepareWorkflow
    Regions --> ProcessRegions
    ProcessRegions --> PrepareWorkflow
    PrepareWorkflow --> BuildInput
    
    BuildInput --> WorkflowInput
    WorkflowInput --> WorkflowFuncs
    WorkflowFuncs --> ComfyWorkflowBuilder
    ComfyWorkflowBuilder --> NodeGraph
    
    NodeGraph --> ConnectionEnqueue
    ConnectionEnqueue --> ClientImpl
    
    ClientImpl --> ComfyUIServer
    ComfyUIServer --> GeneratedImage
    
    GeneratedImage --> ClientMessage
    ClientMessage --> JobResult
    JobResult --> JobQueue
    JobQueue --> UIUpdate
```

**Workflow Preparation Phase**:
1. User interaction triggers `Model.generate()` [ai_diffusion/model.py:207-209]().
2. Images/masks are extracted from the Krita canvas.
3. Regional prompts are processed via `process_regions()` [ai_diffusion/model.py:60]().
4. A `WorkflowInput` [ai_diffusion/api.py:31]() is constructed.

**Result Handling Phase**:
5. Server sends `ClientMessage` events (progress, final results).
6. `Model` updates `Job` state and stores results in `ImageCollection` [ai_diffusion/jobs.py:191-193]().

**Sources**: [ai_diffusion/model.py:207-220](), [ai_diffusion/jobs.py:141-206]()

## Key Components

### Model (Per Document)
The `Model` class [ai_diffusion/model.py:126]() is the central state holder for a specific Krita document. It manages properties like `style`, `seed`, and `batch_count` [ai_diffusion/model.py:132-143](), as well as specialized sub-models for `upscale`, `live`, and `custom` workspaces [ai_diffusion/model.py:175-178]().

### Server Management
The `Server` class [ai_diffusion/backend/server.py:69]() manages the local ComfyUI lifecycle. It handles installation, resource verification, and process execution. It tracks states such as `not_installed`, `missing_resources`, and `running` [ai_diffusion/backend/server.py:47-56]().

### Build and Deployment
The plugin is packaged using `scripts/package.py`, which aggregates source files, converts `README.md` to HTML [scripts/package.py:25-30](), and generates platform-specific server requirements using `uv` [scripts/package.py:33-72]().

**Sources**: [ai_diffusion/model.py:126-178](), [ai_diffusion/backend/server.py:69-178](), [scripts/package.py:1-101]()

---

# Page: Plugin Architecture and Root Orchestration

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

# Page: Core Workflow Execution System

# Core Workflow Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/backend/comfy_client.py](ai_diffusion/backend/comfy_client.py)
- [ai_diffusion/backend/comfy_workflow.py](ai_diffusion/backend/comfy_workflow.py)
- [ai_diffusion/backend/resources.py](ai_diffusion/backend/resources.py)
- [ai_diffusion/backend/workflow.py](ai_diffusion/backend/workflow.py)
- [ai_diffusion/icons/sd-version-krea2-dark.svg](ai_diffusion/icons/sd-version-krea2-dark.svg)
- [ai_diffusion/icons/sd-version-krea2-light.svg](ai_diffusion/icons/sd-version-krea2-light.svg)
- [ai_diffusion/image.py](ai_diffusion/image.py)
- [ai_diffusion/model/control.py](ai_diffusion/model/control.py)
- [ai_diffusion/styles/krea2-turbo.json](ai_diffusion/styles/krea2-turbo.json)
- [tests/config.py](tests/config.py)
- [tests/test_image.py](tests/test_image.py)
- [tests/test_resources.py](tests/test_resources.py)
- [tests/test_workflow.py](tests/test_workflow.py)

</details>



## Purpose and Scope

The Core Workflow Execution System orchestrates the complete pipeline for AI image generation, from user input to final results. This system transforms high-level generation parameters into executable workflows, manages their execution on backend services, and delivers results back to the user.

This page provides an overview of the workflow execution architecture and how its major components interact. For detailed information about specific subsystems:
- Workflow input structures and API contracts: see [Workflow API and Input Structures](#3.1)
- ComfyUI graph construction and node types: see [Workflow Building and Node Graphs](#3.2)
- Text prompt encoding and regional conditioning: see [Conditioning and Prompt Processing](#3.3)
- Backend communication and job queue management: see [Client Communication and Job Execution](#3.4)

**Sources:** [ai_diffusion/backend/workflow.py:1-46](), [ai_diffusion/backend/api.py:14-27](), [ai_diffusion/backend/comfy_workflow.py:59-71]()

## System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI["UI Widgets<br/>(GenerationWidget, etc)"]
    end
    
    subgraph "Document State Layer"
        Model["Model<br/>(Per-document state)"]
        DocState["Document State<br/>(layers, selections, regions)"]
    end
    
    subgraph "Workflow Preparation"
        PrepPrompts["workflow.prepare_prompts()"]
        Prepare["workflow.prepare()"]
        PrepWorkflow["Model._prepare_workflow()"]
    end
    
    subgraph "Workflow Building"
        WorkflowInput["WorkflowInput<br/>(API structure)"]
        Create["workflow.create()"]
        ComfyWorkflow["ComfyWorkflow<br/>(node graph)"]
        Builders["Builder Functions<br/>generate() inpaint()<br/>refine() upscale_tiled()"]
    end
    
    subgraph "Backend Execution"
        Client["Client<br/>(abstract interface)"]
        ComfyClient["ComfyClient<br/>(local/remote server)"]
        CloudClient["CloudClient<br/>(cloud service)"]
        JobQueue["ClientJobQueue"]
    end
    
    subgraph "Results Processing"
        Images["ImageCollection"]
        ResultHandler["Result Handler"]
    end
    
    UI -->|"user action"| Model
    Model -->|"gather state"| DocState
    Model --> PrepWorkflow
    PrepWorkflow --> PrepPrompts
    PrepWorkflow --> Prepare
    PrepPrompts -->|"PromptResult"| Prepare
    Prepare -->|"creates"| WorkflowInput
    
    WorkflowInput --> Create
    Create --> Builders
    Builders -->|"constructs"| ComfyWorkflow
    
    ComfyWorkflow -->|"enqueue()"| Client
    Client -.implements.-> ComfyClient
    Client -.implements.-> CloudClient
    ComfyClient --> JobQueue
    CloudClient --> JobQueue
    
    Client -->|"ClientMessage"| ResultHandler
    ResultHandler -->|"finished event"| Images
    Images --> Model
    Model --> UI
```

The system follows a clear separation of concerns across five major phases:

1. **State Gathering**: Collect current document state (canvas image, selection mask, regions, control layers).
2. **Workflow Preparation**: Transform user parameters and document state into `WorkflowInput` [ai_diffusion/backend/api.py:188-202]().
3. **Graph Construction**: Convert `WorkflowInput` into a `ComfyWorkflow` node graph [ai_diffusion/backend/comfy_workflow.py:59-71]().
4. **Backend Execution**: Submit workflow to backend service and monitor progress.
5. **Result Delivery**: Receive generated images and integrate them back into the document.

**Sources:** [ai_diffusion/backend/workflow.py:852-870](), [ai_diffusion/backend/api.py:188-224](), [ai_diffusion/backend/comfy_workflow.py:59-116](), [ai_diffusion/backend/client.py:128-165]()

## Workflow Execution Pipeline

```mermaid
sequenceDiagram
    participant UI as "UI Layer"
    participant Model as "Model"
    participant WF as "workflow module"
    participant CW as "ComfyWorkflow"
    participant Client as "Client"
    participant Backend as "Backend Service"
    
    UI->>Model: generate() / inpaint() / refine()
    
    Note over Model: Phase 1: State Gathering
    Model->>Model: _prepare_workflow()
    
    Note over Model,WF: Phase 2: Workflow Preparation
    Model->>WF: prepare_prompts(cond, style, seed)
    WF-->>Model: PromptResult(conditioning, loras, metadata)
    Model->>WF: prepare(kind, extent, cond, style, ...)
    WF-->>Model: WorkflowInput
    
    Note over Model,CW: Phase 3: Graph Construction
    Model->>WF: create(WorkflowInput, models)
    WF->>CW: add nodes to graph
    WF-->>Model: ComfyWorkflow
    
    Note over Model,Backend: Phase 4: Backend Execution
    Model->>Client: enqueue(workflow)
    Client->>Client: JobQueue.put(job)
    Client->>Backend: POST /prompt (ComfyUI)
    Backend-->>Client: job_id / prompt_id
    Client-->>Model: job_id
    
    loop Progress Updates
        Backend-->>Client: WebSocket messages
        Client-->>Model: ClientMessage(progress)
    end
    
    Backend-->>Client: execution complete + images
    Client-->>Model: ClientMessage(finished, images)
    
    Note over Model,UI: Phase 5: Result Delivery
    Model-->>UI: update result view
```

**Sources:** [ai_diffusion/backend/workflow.py:852-1150](), [ai_diffusion/backend/comfy_client.py:282-327](), [ai_diffusion/backend/cloud_client.py:165-224]()

## Key Components

### workflow Module

The `workflow` module [ai_diffusion/backend/workflow.py]() serves as the central orchestrator for workflow preparation and graph construction.

**Primary Entry Points:**

| Function | Purpose | Returns |
|----------|---------|---------|
| `prepare_prompts()` | Process text prompts, extract LoRAs, evaluate wildcards [ai_diffusion/backend/workflow.py:223]() | `PromptResult` |
| `prepare()` | Create WorkflowInput from generation parameters [ai_diffusion/backend/workflow.py:341]() | `WorkflowInput` |
| `create()` | Build ComfyWorkflow graph from WorkflowInput [ai_diffusion/backend/workflow.py:852]() | `ComfyWorkflow` |

**Builder Functions:**

| Function | WorkflowKind | Description |
|----------|--------------|-------------|
| `generate()` | `generate` | Text-to-image generation from scratch [ai_diffusion/backend/workflow.py:873]() |
| `inpaint()` | `inpaint` | Masked image editing with context [ai_diffusion/backend/workflow.py:1002]() |
| `refine()` | `refine` | Image-to-image refinement (img2img) [ai_diffusion/backend/workflow.py:943]() |
| `upscale_tiled()` | `upscale_tiled` | Tiled upscaling for large images [ai_diffusion/backend/workflow.py:1333]() |

**Sources:** [ai_diffusion/backend/workflow.py:223-1550]()

### WorkflowInput Data Structure

`WorkflowInput` [ai_diffusion/backend/api.py:188-202]() is the central API contract that defines a complete generation task. It is serializable to JSON via `to_dict()` [ai_diffusion/backend/api.py:219]().

**Core Fields:**
- `kind`: `WorkflowKind` (Type of operation)
- `images`: `ImageInput` (Input images and resolution info)
- `models`: `CheckpointInput` (Checkpoint, LoRAs, VAE)
- `sampling`: `SamplingInput` (Sampler, steps, CFG, seed)
- `conditioning`: `ConditioningInput` (Prompts, regions, control layers)

**Sources:** [ai_diffusion/backend/api.py:188-254]()

### ComfyWorkflow Graph Builder

`ComfyWorkflow` [ai_diffusion/backend/comfy_workflow.py:59-71]() is a builder class that constructs executable node graphs for the ComfyUI backend.

**Key Methods:**
- `add(class_type, output_count, **inputs)`: Add a node to the graph [ai_diffusion/backend/comfy_workflow.py:186]().
- `add_cached()`: Add node with result caching [ai_diffusion/backend/comfy_workflow.py:239]().
- `load_checkpoint()`: Load model resources [ai_diffusion/backend/comfy_workflow.py:276]().
- `sampler_custom_advanced()`: Main sampling node [ai_diffusion/backend/comfy_workflow.py:443]().

Nodes are connected using `Output(node_id, output_index)` tuples [ai_diffusion/backend/comfy_workflow.py:22-25]().

**Sources:** [ai_diffusion/backend/comfy_workflow.py:22-443]()

### Client Interface

The `Client` abstract base class [ai_diffusion/backend/client.py]() defines the interface for backend communication.

**ComfyClient** [ai_diffusion/backend/comfy_client.py:140]():
- Connects to local/remote ComfyUI via HTTP + WebSocket [ai_diffusion/backend/comfy_client.py:164]().
- Manages real-time execution progress via WebSocket [ai_diffusion/backend/comfy_client.py:172]().

**CloudClient** [ai_diffusion/backend/cloud_client.py:81]():
- Connects to cloud service via HTTPS REST API [ai_diffusion/backend/cloud_client.py:86]().
- Manages user authentication and credit tracking [ai_diffusion/backend/cloud_client.py:115]().

**Sources:** [ai_diffusion/backend/client.py:407-473](), [ai_diffusion/backend/comfy_client.py:140-237](), [ai_diffusion/backend/cloud_client.py:81-163]()

## Workflow Data Transformation

```mermaid
graph LR
    subgraph "Input Phase"
        UserParams["User Parameters"]
        DocState["Document State"]
    end
    
    subgraph "Preparation Phase"
        PromptResult["PromptResult"]
        WI["WorkflowInput"]
    end
    
    subgraph "Construction Phase"
        CWG["ComfyWorkflow Graph"]
    end
    
    subgraph "Execution Phase"
        JSON["JSON Prompt"]
        Result["ImageCollection"]
    end
    
    UserParams --> PromptResult
    DocState --> WI
    PromptResult --> WI
    
    WI --> CWG
    CWG --> JSON
    JSON -->|"Backend Execution"| Result
```

### Transformation Steps

1. **Prompt Processing**: Extract LoRAs and evaluate wildcards [ai_diffusion/backend/workflow.py:223-340]().
2. **Workflow Preparation**: Compute resolution scaling and gather control layers [ai_diffusion/backend/workflow.py:341-448]().
3. **Graph Construction**: Load checkpoints and encode prompts into the graph [ai_diffusion/backend/workflow.py:852-1550]().
4. **Serialization**: Convert graph to JSON for the backend [ai_diffusion/backend/comfy_workflow.py:127-173]().

**Sources:** [ai_diffusion/backend/workflow.py:223-1550](), [ai_diffusion/backend/comfy_workflow.py:127-173]()

## Job Lifecycle and State Management

### Job Tracking Structures

- **ComfyClient JobInfo** [ai_diffusion/backend/comfy_client.py:66](): Tracks local job ID and workflow.
- **CloudClient JobInfo** [ai_diffusion/backend/cloud_client.py:49](): Tracks remote ID and job state (send/generate/receive) [ai_diffusion/backend/cloud_client.py:40-45]().
- **ClientJobQueue** [ai_diffusion/backend/client.py:128](): Unbounded single-producer/single-consumer queue for client-side job management.

**Sources:** [ai_diffusion/backend/comfy_client.py:66-77](), [ai_diffusion/backend/cloud_client.py:49-70](), [ai_diffusion/backend/client.py:128-165]()

## Execution Modes

### Local/Remote ComfyUI Mode
- Established via WebSocket for real-time messages [ai_diffusion/backend/comfy_client.py:172]().
- Discovers models via `/object_info` [ai_diffusion/backend/comfy_client.py:183]().
- Tracks progress by counting nodes and sampling steps [ai_diffusion/backend/comfy_client.py:113-138]().

### Cloud Service Mode
- Uses three concurrent executors: `_exec_send`, `_exec_generate`, `_exec_receive` [ai_diffusion/backend/cloud_client.py:101-104]().
- Supports LoRA upload for custom models [ai_diffusion/backend/cloud_client.py:29]().
- Handles credit tracking and user info [ai_diffusion/backend/cloud_client.py:153-155]().

**Sources:** [ai_diffusion/backend/comfy_client.py:113-237](), [ai_diffusion/backend/cloud_client.py:101-305]()

## Client Message Events

`ClientMessage` [ai_diffusion/backend/client.py:74]() carries status updates via `ClientEvent` [ai_diffusion/backend/client.py:31]():
- `progress`: Execution progress update.
- `finished`: Generation completed with `ImageCollection`.
- `interrupted`: Job cancelled by user.
- `error`: Execution or network error.

**Sources:** [ai_diffusion/backend/client.py:31-81]()

---

# Page: Workflow API and Input Structures

# Workflow API and Input Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/backend/comfy_client.py](ai_diffusion/backend/comfy_client.py)
- [ai_diffusion/backend/comfy_workflow.py](ai_diffusion/backend/comfy_workflow.py)
- [ai_diffusion/backend/resources.py](ai_diffusion/backend/resources.py)
- [ai_diffusion/backend/workflow.py](ai_diffusion/backend/workflow.py)
- [ai_diffusion/icons/sd-version-krea2-dark.svg](ai_diffusion/icons/sd-version-krea2-dark.svg)
- [ai_diffusion/icons/sd-version-krea2-light.svg](ai_diffusion/icons/sd-version-krea2-light.svg)
- [ai_diffusion/image.py](ai_diffusion/image.py)
- [ai_diffusion/model/control.py](ai_diffusion/model/control.py)
- [ai_diffusion/styles/krea2-turbo.json](ai_diffusion/styles/krea2-turbo.json)
- [tests/config.py](tests/config.py)
- [tests/test_image.py](tests/test_image.py)
- [tests/test_resources.py](tests/test_resources.py)
- [tests/test_workflow.py](tests/test_workflow.py)

</details>



## Purpose and Scope

This page documents the core API data structures that define generation parameters for the workflow execution system. The `WorkflowInput` class and its component structures form the contract between the UI layer, workflow preparation logic, and workflow execution. These structures are serializable for network transfer to local ComfyUI servers or cloud services.

For information about how these structures are processed and prepared, see [Workflow Building and Node Graphs](3.2). For details on the overall workflow system, see [Core Workflow Execution System](3).

## WorkflowInput Overview

The `WorkflowInput` dataclass [ai_diffusion/backend/api.py:188-202]() is the primary container that encapsulates all parameters needed to execute an AI generation workflow. It serves as the interface between the plugin's high-level logic and the low-level ComfyUI workflow construction.

```mermaid
flowchart TB
    subgraph "Input Sources"
        UI["UI Layer<br/>(widgets, settings)"]
        Prep["Preparation Functions<br/>(workflow.py)"]
        Model["Model Layer<br/>(document state)"]
    end
    
    subgraph "WorkflowInput Structure"
        WI["WorkflowInput"]
        Kind["kind: WorkflowKind"]
        Images["images: ImageInput"]
        Models["models: CheckpointInput"]
        Sampling["sampling: SamplingInput"]
        Cond["conditioning: ConditioningInput"]
        Inpaint["inpaint: InpaintParams"]
        Other["+ upscale, control_mode,<br/>batch_count, nsfw_filter,<br/>custom_workflow"]
    end
    
    subgraph "Consumers"
        Create["workflow.create()<br/>[ai_diffusion/backend/workflow.py:1277]"]
        Client["Client.enqueue()<br/>[ai_diffusion/backend/client.py:416]"]
        Serialize["Serializer.run()<br/>[ai_diffusion/backend/api.py:263]"]
    end
    
    UI --> Prep
    Model --> Prep
    Prep --> WI
    
    WI --> Kind
    WI --> Images
    WI --> Models
    WI --> Sampling
    WI --> Cond
    WI --> Inpaint
    WI --> Other
    
    WI --> Create
    WI --> Client
    WI --> Serialize
```

**Diagram: WorkflowInput in the System Architecture**

Sources: [ai_diffusion/backend/api.py:188-202](), [ai_diffusion/backend/workflow.py:1277-1461]()

## WorkflowKind Enumeration

The `WorkflowKind` enum [ai_diffusion/backend/api.py:14-22]() specifies the type of generation workflow to execute:

| Kind | Purpose | Typical Use Case |
|------|---------|------------------|
| `generate` | Text-to-image generation | Create new images from scratch |
| `inpaint` | Fill or expand masked regions | Modify specific areas of an image |
| `refine` | Image-to-image refinement | Apply style or adjust entire image |
| `refine_region` | Masked region refinement | Modify region with differential diffusion |
| `upscale_simple` | Single-pass upscaling | Quick upscale with model |
| `upscale_tiled` | Tiled upscaling with refinement | High-quality large upscales |
| `control_image` | Generate control/preprocessor image | Create depth maps, poses, etc. |
| `custom` | User-defined custom workflow | Execute arbitrary ComfyUI graphs |

The workflow kind determines which workflow building function is invoked in `workflow.create` [ai_diffusion/backend/workflow.py:1277-1335]() and which parameters are required.

Sources: [ai_diffusion/backend/api.py:14-22](), [ai_diffusion/backend/workflow.py:1277-1335]()

## Image Input Structures

### ImageInput

The `ImageInput` dataclass [ai_diffusion/backend/api.py:33-40]() encapsulates all image data and resolution information:

```python
@dataclass
class ImageInput:
    extent: ExtentInput              # Resolution specifications
    initial_image: Image | None      # Source image for img2img/inpaint
    hires_image: Image | None        # Upscaled image for refinement
    hires_mask: Image | None         # Mask for upscaled refinement
    layer_count: int = 1             # Number of layers (for Qwen Layered)
```

The `initial_image` is used for img2img workflows, while `hires_image` and `hires_mask` are used during high-resolution refinement passes. The `layer_count` field supports models that generate multiple output layers simultaneously [ai_diffusion/backend/api.py:39]().

Sources: [ai_diffusion/backend/api.py:33-40]()

### ExtentInput

The `ExtentInput` dataclass [ai_diffusion/backend/api.py:25-30]() defines resolution at four stages of the generation pipeline:

```python
@dataclass
class ExtentInput:
    input: Extent     # Original canvas/image resolution
    initial: Extent   # Resolution for initial generation (aligned to 8/16)
    desired: Extent   # Resolution for high-res refinement pass
    target: Extent    # Final output resolution (may not be aligned)
```

```mermaid
flowchart LR
    Input["input<br/>(canvas)"]
    Initial["initial<br/>(aligned for SD)"]
    Desired["desired<br/>(refinement)"]
    Target["target<br/>(final output)"]
    
    Input -->|"align to latent compression"| Initial
    Initial -->|"scale up for quality"| Desired
    Desired -->|"final resize"| Target
```

**Diagram: ExtentInput Resolution Stages**

These four resolutions allow the workflow system to:
1. Accept arbitrary canvas sizes (`input`)
2. Align to model requirements (`initial`) [ai_diffusion/backend/resolution.py:126-135]()
3. Perform high-resolution passes (`desired`)
4. Return results at exact canvas size (`target`)

Sources: [ai_diffusion/backend/api.py:25-30](), [ai_diffusion/backend/resolution.py:126-135]()

## Model Configuration Structures

### CheckpointInput

The `CheckpointInput` dataclass [ai_diffusion/backend/api.py:58-69]() specifies model and architecture configuration:

```python
@dataclass
class CheckpointInput:
    checkpoint: str                    # Model filename
    version: Arch                      # Architecture (SD1.5, SDXL, Flux, etc.)
    vae: str = ""                      # Optional VAE override
    loras: list[LoraInput] = []        # LoRA models to apply
    clip_skip: int = 0                 # Number of CLIP layers to skip
    v_prediction_zsnr: bool = False    # V-prediction with zero SNR
    rescale_cfg: float = 0.7           # CFG rescaling multiplier
    self_attention_guidance: bool = False  # Self-attention guidance
    dynamic_caching: bool = False      # FBC (Flux Block Caching)
    tiled_vae: bool = False            # Use tiled VAE encoding
```

| Field | Purpose | Notes |
|-------|---------|-------|
| `checkpoint` | Base model filename | Must exist on server |
| `version` | Model architecture | See `Arch` enum [ai_diffusion/backend/resources.py:81-101]() |
| `vae` | Custom VAE | Empty string uses default |
| `loras` | LoRA models | Applied via `load_checkpoint_with_lora` [ai_diffusion/backend/workflow.py:118]() |
| `clip_skip` | Skip last N CLIP layers | Handled in `load_checkpoint_with_lora` [ai_diffusion/backend/workflow.py:183]() |
| `dynamic_caching` | Cache model blocks | For Flux models [ai_diffusion/backend/workflow.py:132]() |
| `tiled_vae` | Tile VAE operations | Prevents OOM on large images [ai_diffusion/backend/workflow.py:187]() |

Sources: [ai_diffusion/backend/api.py:58-69](), [ai_diffusion/backend/workflow.py:118-187]()

### LoraInput

The `LoraInput` dataclass [ai_diffusion/backend/api.py:47-51]() specifies a single LoRA model application:

```python
@dataclass
class LoraInput:
    name: str           # LoRA filename
    strength: float     # Application strength (typically 0.0-1.5)
    storage_id: str     # Base64-encoded SHA256 hash for upload tracking
```

The `storage_id` field is used by the cloud client to deduplicate LoRA uploads [ai_diffusion/backend/cloud_client.py:29-30]().

Sources: [ai_diffusion/backend/api.py:47-51](), [ai_diffusion/backend/cloud_client.py:29-30]()

### SamplingInput

The `SamplingInput` dataclass [ai_diffusion/backend/api.py:72-79]() configures the sampling algorithm:

```python
@dataclass
class SamplingInput:
    sampler: str          # Sampler algorithm (e.g., "euler", "dpmpp_2m_sde_gpu")
    scheduler: str        # Scheduler (e.g., "normal", "karras", "exponential")
    cfg_scale: float      # Classifier-free guidance scale
    total_steps: int      # Total sampling steps
    start_step: int = 0   # Step to start from (for img2img)
    seed: int = 0         # Random seed
```

The `actual_steps` property [ai_diffusion/backend/api.py:81-82]() returns `total_steps - start_step`, representing the number of denoising steps that will execute. The `denoise_strength` property [ai_diffusion/backend/api.py:85-86]() returns this as a fraction of total steps.

Sources: [ai_diffusion/backend/api.py:72-86]()

## Conditioning Structures

### ConditioningInput

The `ConditioningInput` dataclass [ai_diffusion/backend/api.py:107-115]() encapsulates text prompts and control layers:

```python
@dataclass
class ConditioningInput:
    positive: str                      # Positive prompt
    negative: str = ""                 # Negative prompt
    style: str = ""                    # Style prompt template
    control: list[ControlInput] = []   # Global control layers
    regions: list[RegionInput] = []    # Regional prompts
    language: str = ""                 # Language for translation
    edit_reference: bool = False       # Use input image as conditioning
```

```mermaid
flowchart TB
    Cond["ConditioningInput"]
    
    subgraph "Text Prompts"
        Pos["positive: str"]
        Neg["negative: str"]
        Style["style: str"]
        Lang["language: str"]
    end
    
    subgraph "Global Controls"
        Control1["ControlInput<br/>(depth)"]
        Control2["ControlInput<br/>(pose)"]
        ControlN["..."]
    end
    
    subgraph "Regional Prompts"
        Region1["RegionInput<br/>(mask, prompt, controls)"]
        Region2["RegionInput<br/>(mask, prompt, controls)"]
        RegionN["..."]
    end
    
    Cond --> Pos
    Cond --> Neg
    Cond --> Style
    Cond --> Lang
    Cond --> Control1
    Cond --> Control2
    Cond --> ControlN
    Cond --> Region1
    Cond --> Region2
    Cond --> RegionN
```

**Diagram: ConditioningInput Structure**

The `edit_reference` flag [ai_diffusion/backend/api.py:114]() enables reference-based editing for models like Flux Kontext and Qwen Edit, where the input image is encoded as a conditioning latent [ai_diffusion/backend/workflow.py:445-450]().

Sources: [ai_diffusion/backend/api.py:107-115](), [ai_diffusion/backend/workflow.py:445-450]()

### ControlInput

The `ControlInput` dataclass [ai_diffusion/backend/api.py:90-95]() defines a single control layer:

```python
@dataclass
class ControlInput:
    mode: ControlMode           # Control type (depth, pose, reference, etc.)
    image: Image | None = None  # Control image
    strength: float = 1.0       # Control strength
    range: tuple[float, float] = (0.0, 1.0)  # Timestep range
```

The `mode` uses the `ControlMode` enum [ai_diffusion/backend/resources.py:291-407](). The `range` field allows controls to only influence specific portions of the denoising process.

Sources: [ai_diffusion/backend/api.py:90-95](), [ai_diffusion/backend/resources.py:291-407]()

### RegionInput

The `RegionInput` dataclass [ai_diffusion/backend/api.py:98-104]() enables spatial composition:

```python
@dataclass
class RegionInput:
    mask: Image                        # Region mask (white = region)
    bounds: Bounds                     # Bounding box of mask
    positive: str                      # Region-specific prompt
    control: list[ControlInput] = []   # Region-specific controls
    loras: list[LoraInput] = []        # Region-specific LoRAs
```

Regions enable complex compositions where different parts of the image have different prompts and controls. Regional LoRAs are handled during conditioning construction in `apply_regional_conditioning` [ai_diffusion/backend/workflow.py:377-383]().

Sources: [ai_diffusion/backend/api.py:98-104](), [ai_diffusion/backend/workflow.py:377-383]()

## Complete Data Flow

```mermaid
flowchart TB
    subgraph "User Interface Layer"
        UI["UI Widget\n(GenerationWidget, etc)"]
        UserInputs["User Inputs:\n- Prompts\n- Images\n- Settings"]
    end
    
    subgraph "Preparation Phase Entry Points"
        PrepPrompts["prepare_prompts()\n[ai_diffusion/backend/workflow.py:1019]"]
        Prepare["prepare()\n[ai_diffusion/backend/workflow.py:1128]"]
    end
    
    subgraph "Text Processing [ai_diffusion/text.py]"
        StripComments["strip_prompt_comments()"]
        EvalWildcards["eval_wildcards()"]
        ExtractLoras["extract_loras()"]
        ExtractLayers["extract_layers()"]
        MergePrompt["merge_prompt()"]
    end
    
    subgraph "Resolution Processing [ai_diffusion/backend/resolution.py]"
        ScaledExtent["ScaledExtent.from_input()"]
        GetInpaintRef["get_inpaint_reference()"]
        DetectMode["detect_inpaint_mode()"]
    end
    
    subgraph "Parameter Construction [ai_diffusion/backend/workflow.py, ai_diffusion/backend/api.py]"
        SamplingFromStyle["sampling_from_style()"]
        ApplyStrength["apply_strength()"]
        DetectInpaint["detect_inpaint()"]
    end
    
    subgraph "Output Construction"
        PreparedPrompts["PreparedPrompts\n(conditioning, loras, metadata)"]
        ImageInput["ImageInput\n(extent, images)"]
        WorkflowInput["WorkflowInput\n[ai_diffusion/backend/api.py:188]"]
    end
    
    subgraph "Next Phase"
        WorkflowCreation["Workflow Creation\nSee page 3.2"]
    end
    
    UI --> UserInputs
    UserInputs --> PrepPrompts
    UserInputs --> Prepare
    
    PrepPrompts --> StripComments
    StripComments --> EvalWildcards
    EvalWildcards --> ExtractLoras
    ExtractLoras --> ExtractLayers
    ExtractLayers --> MergePrompt
    MergePrompt --> PreparedPrompts
    
    Prepare --> ScaledExtent
    Prepare --> DetectMode
    DetectMode --> DetectInpaint
    DetectInpaint --> GetInpaintRef
    
    Prepare --> SamplingFromStyle
    SamplingFromStyle --> ApplyStrength
    
    ScaledExtent --> ImageInput
    PreparedPrompts --> WorkflowInput
    ImageInput --> WorkflowInput
    ApplyStrength --> WorkflowInput
    DetectInpaint --> WorkflowInput
    
    WorkflowInput --> WorkflowCreation
```

**Diagram: Complete Workflow Input Preparation Data Flow**

Sources: [ai_diffusion/backend/workflow.py:1019-1274](), [ai_diffusion/text.py:1-312](), [ai_diffusion/backend/resolution.py:34-214](), [ai_diffusion/backend/api.py:188-202]()

---

# Page: Workflow Building and Node Graphs

# Workflow Building and Node Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/backend/comfy_client.py](ai_diffusion/backend/comfy_client.py)
- [ai_diffusion/backend/comfy_workflow.py](ai_diffusion/backend/comfy_workflow.py)
- [ai_diffusion/backend/resources.py](ai_diffusion/backend/resources.py)
- [ai_diffusion/backend/workflow.py](ai_diffusion/backend/workflow.py)
- [ai_diffusion/icons/sd-version-krea2-dark.svg](ai_diffusion/icons/sd-version-krea2-dark.svg)
- [ai_diffusion/icons/sd-version-krea2-light.svg](ai_diffusion/icons/sd-version-krea2-light.svg)
- [ai_diffusion/model/control.py](ai_diffusion/model/control.py)
- [ai_diffusion/styles/krea2-turbo.json](ai_diffusion/styles/krea2-turbo.json)
- [tests/config.py](tests/config.py)
- [tests/data/object_info.json](tests/data/object_info.json)
- [tests/data/workflow-api.json](tests/data/workflow-api.json)
- [tests/data/workflow-ui.json](tests/data/workflow-ui.json)
- [tests/test_comfy_workflow.py](tests/test_comfy_workflow.py)
- [tests/test_resources.py](tests/test_resources.py)

</details>



This document explains how the plugin constructs executable ComfyUI node graphs from high-level workflow requests. It covers the `ComfyWorkflow` class that builds node graphs, the main workflow construction functions (`generate()`, `inpaint()`, `refine()`), and how `backend/workflow.py` transforms `WorkflowInput` into architecture-specific branches.

## ComfyWorkflow: The Node Graph Builder

The `ComfyWorkflow` class provides a programmatic interface for building ComfyUI workflow graphs. It maintains an internal dictionary representation of the graph and provides typed methods for adding nodes.

**Core Structure**

```mermaid
graph TB
    subgraph "ComfyWorkflow Instance [ai_diffusion/backend/comfy_workflow.py]"
        Root["root: dict[str, dict]<br/>Node ID → Node Definition"]
        Images["images: dict[str, Image]<br/>For runtime injection"]
        ImageData["image_data: dict[str, bytes]<br/>For server transfer"]
        NodeDefs["node_defs: ComfyObjectInfo<br/>Available node types"]
        Cache["_cache: dict[str, Output]<br/>Deduplication"]
    end
    
    subgraph "Node Addition"
        Add["add(class_type, output_count, **inputs)<br/>→ Output | Output2 | Output3"]
        AddCached["add_cached()<br/>Reuse existing nodes"]
        SpecificMethods["load_checkpoint()<br/>ksampler()<br/>vae_encode()<br/>..."]
    end
    
    subgraph "Output Representation"
        OutputTuple["Output(node: int, output: int)<br/>Reference to node output"]
    end
    
    Add --> Root
    AddCached --> Cache
    Cache --> Add
    SpecificMethods --> Add
    Add --> OutputTuple
```

Sources: [ai_diffusion/backend/comfy_workflow.py:59-71](), [ai_diffusion/backend/comfy_workflow.py:186-220]()

**Key Methods**

The `ComfyWorkflow` class provides several categories of methods:

1.  **Generic Node Addition**: `add()` and `add_cached()` accept arbitrary node types [ai_diffusion/backend/comfy_workflow.py:186-220]().
2.  **Specific Node Constructors**: Type-safe methods for common nodes like `load_checkpoint()`, `ksampler()`, and `vae_encode()` [ai_diffusion/backend/comfy_workflow.py:493-623]().
3.  **Graph Manipulation**: `remove()`, `find()`, and `find_connected()` for graph inspection [ai_diffusion/backend/comfy_workflow.py:273-302]().
4.  **Serialization**: `dump()` for debugging and `embed_images()` for converting image references into base64 for standalone execution [ai_diffusion/backend/comfy_workflow.py:127-184]().

Each node addition returns an `Output` tuple containing `(node_id, output_index)` which can be passed as input to subsequent nodes [ai_diffusion/backend/comfy_workflow.py:22-25]().

Sources: [ai_diffusion/backend/comfy_workflow.py:22-302](), [ai_diffusion/backend/comfy_workflow.py:493-623]()

## Architecture-Specific Branching

The plugin supports a wide variety of diffusion architectures. The `load_checkpoint_with_lora` function in `backend/workflow.py` implements branching logic based on the `Arch` enum to load the correct text encoders and diffusion models.

**Architecture-to-Node Mapping**

| Architecture | Text Encoder Nodes | Node Type Argument |
| :--- | :--- | :--- |
| `sd15` | `load_clip` | `stable_diffusion` |
| `sdxl` | `load_dual_clip` | `sdxl` |
| `sd3` | `load_triple_clip` (if T5) or `load_dual_clip` | `sd3` |
| `flux` | `load_dual_clip` | `flux` |
| `flux2_4b` | `load_clip` | `flux2` |
| `qwen` | `load_clip` | `qwen_image` |
| `anima` | `load_clip` | `omnigen2` |

Sources: [ai_diffusion/backend/workflow.py:118-181](), [ai_diffusion/backend/resources.py:81-101]()

**Quantization Handling**
The builder also branches based on model quantization. For `svdq` (SVD-Quantized) models, it uses specific loaders like `nunchaku_load_flux_diffusion_model` or `nunchaku_load_qwen_diffusion_model` instead of standard loaders [ai_diffusion/backend/workflow.py:128-143]().

Sources: [ai_diffusion/backend/workflow.py:125-147]()

## Workflow Construction Functions

Three primary functions in `backend/workflow.py` construct complete workflows for different use cases.

### generate(): Text-to-Image Workflow

The `generate()` function builds a complete text-to-image workflow from scratch. It handles the integration of regional conditioning, IP-Adapters, and sampling.

**Generation Pipeline**

```mermaid
graph TB
    Start["generate() Entry [ai_diffusion/backend/workflow.py]"]
    
    LoadModels["load_checkpoint_with_lora()<br/>→ model, clip, vae"]
    
    ApplyIPAdapter["apply_ip_adapter()<br/>Apply IP-Adapter to model"]
    
    AttentionMask["apply_attention_mask()<br/>Setup regional attention"]
    
    EmptyLatent["w.empty_latent_image()<br/>Create initial noise"]
    
    EncodePrompt["encode_prompt()<br/>Encode text to conditioning"]
    
    ApplyControl["apply_control()<br/>Apply ControlNet/IP-Adapter"]
    
    ApplyRef["apply_reference_conditioning()<br/>Add reference images"]
    
    Sample["w.sampler_custom_advanced()<br/>Denoise latent"]
    
    ScaleRefine["scale_refine_and_decode()<br/>Optional upscale + refine"]
    
    ScaleTarget["scale_to_target()<br/>Final resize"]
    
    Send["w.send_image()<br/>Mark as output"]
    
    Start --> LoadModels
    LoadModels --> ApplyIPAdapter
    ApplyIPAdapter --> AttentionMask
    AttentionMask --> EmptyLatent
    LoadModels --> EncodePrompt
    AttentionMask --> EncodePrompt
    EncodePrompt --> ApplyControl
    ApplyControl --> ApplyRef
    ApplyRef --> Sample
    EmptyLatent --> Sample
    AttentionMask --> Sample
    Sample --> ScaleRefine
    ScaleRefine --> ScaleTarget
    ScaleTarget --> Send
```

Sources: [ai_diffusion/backend/workflow.py:833-861]()

### inpaint(): Region Filling Workflow

The `inpaint()` function handles masked region generation. It supports specialized inpaint models and complex compositing to blend generated pixels back into the original image.

**Inpaint-Specific Features**:

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **Fill Modes** | Pre-fill masked area (fill, expand, latent noise) | [ai_diffusion/backend/workflow.py:864-883]() |
| **Mask Operations** | Shrink/Grow and feathering via `apply_grow_feather` | [ai_diffusion/backend/workflow.py:886-889]() |
| **Inpaint Models** | Branches to `INPAINT_LoadFooocusInpaint` for supported archs | [ai_diffusion/backend/workflow.py:975-982]() |
| **Compositing** | Uses `denoise_to_compositing_mask` to blend results | [ai_diffusion/backend/workflow.py:892-896]() |

Sources: [ai_diffusion/backend/workflow.py:961-1080]()

### refine(): Image Refinement Workflow

The `refine()` function applies img2img transformation to existing images. It uses the `apply_strength` utility to calculate the `start_at_step` for the sampler, determining how much of the original image is preserved [ai_diffusion/backend/workflow.py:81-88]().

For architectures that support editing (like `flux_k` or `qwen_e`), the refinement workflow treats the input image as a conditioning reference rather than just a latent starting point [ai_diffusion/backend/workflow.py:1108-1111]().

Sources: [ai_diffusion/backend/workflow.py:1082-1136](), [ai_diffusion/backend/workflow.py:75-82]()

## Node Composition Patterns

### Conditioning and Control Application
The `apply_control()` function orchestrates the application of spatial guidance. It iterates through `ControlInput` objects and branches based on the `ControlMode`:
*   **ControlNet**: Uses `w.controlnet_apply` [ai_diffusion/backend/workflow.py:610-618]().
*   **IP-Adapter**: Uses `w.ipadapter_apply` with architecture-specific weight types [ai_diffusion/backend/workflow.py:621-654]().
*   **InstantID**: Specific handling for face keypoints and styles [ai_diffusion/backend/workflow.py:657-677]().

Sources: [ai_diffusion/backend/workflow.py:528-677]()

### Resolution and Scaling
Workflows utilize `ScaledExtent` to manage generation at resolutions optimized for specific models. The `scale_refine_and_decode` pattern handles multi-pass generation, where an initial low-res latent is decoded, upscaled using a model (like OmniSR), and then refined at a higher resolution [ai_diffusion/backend/workflow.py:774-817]().

Sources: [ai_diffusion/backend/workflow.py:774-817](), [ai_diffusion/backend/resolution.py:50]()

---

# Page: Conditioning and Prompt Processing

# Conditioning and Prompt Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/image.py](ai_diffusion/image.py)
- [ai_diffusion/model/connection.py](ai_diffusion/model/connection.py)
- [ai_diffusion/model/custom_workflow.py](ai_diffusion/model/custom_workflow.py)
- [ai_diffusion/model/jobs.py](ai_diffusion/model/jobs.py)
- [ai_diffusion/model/model.py](ai_diffusion/model/model.py)
- [ai_diffusion/model/region.py](ai_diffusion/model/region.py)
- [ai_diffusion/model/root.py](ai_diffusion/model/root.py)
- [ai_diffusion/model/updates.py](ai_diffusion/model/updates.py)
- [ai_diffusion/text.py](ai_diffusion/text.py)
- [ai_diffusion/ui/autocomplete.py](ai_diffusion/ui/autocomplete.py)
- [tests/test_image.py](tests/test_image.py)
- [tests/test_text.py](tests/test_text.py)
- [tests/test_workflow.py](tests/test_workflow.py)

</details>



## Purpose and Scope

This page documents the text prompt processing and conditioning pipeline that transforms user text inputs into CLIP/T5/Qwen embeddings and applies them to the diffusion model. This includes text preprocessing, prompt merging, LoRA extraction, regional conditioning, and integration with control layers.

For information about the workflow API data structures that contain conditioning data, see [Workflow API and Input Structures](#3.1). For information about how conditioning is integrated into the ComfyUI node graph, see [Workflow Building and Node Graphs](#3.2). For information about the region and control layer systems, see [Control and Regional Conditioning](#8).

## Text Preprocessing Pipeline

### Comment Stripping

[ai_diffusion/text.py:55-60]() implements `strip_prompt_comments()` which removes text after `#` characters unless escaped with backslash or identified as a hex color code [ai_diffusion/text.py:48]():

```python
"Hello # this is a comment"         → "Hello"
"Hello \\# this is no comment"   → "Hello # this is no comment"
"A color #FF5733"                   → "A color #FF5733"
```

### LoRA Extraction

[ai_diffusion/text.py:75-108]() implements `extract_loras()` which parses `<lora:name:strength>` syntax:

1. Matches LoRA names against files in `FileCollection` [ai_diffusion/text.py:82-88]().
2. Supports case-insensitive matching with or without `.safetensors` extension [ai_diffusion/text.py:86]().
3. Uses default strength from file metadata (`lora_strength`) if not specified in syntax [ai_diffusion/text.py:95-103]().
4. Returns cleaned prompt text and list of `LoraInput` objects.

Example: `"a cat <lora:style:0.8>"` → `("a cat", [LoraInput("style.safetensors", 0.8)])`

### Layer Reference Extraction

[ai_diffusion/text.py:111-124]() implements `_extract_layers()` for architectures supporting layer-based conditioning (e.g., Qwen Layered):

- Parses `<layer:name>` syntax using `pattern_layer` [ai_diffusion/text.py:50]().
- Replaces with placeholder text (e.g., "Picture 1", "Picture 2") via `replace_layers()` [ai_diffusion/text.py:135-139]().
- Returns a mapping of layer names to indices for later image resolution [ai_diffusion/text.py:122]().

### Wildcard Evaluation

[ai_diffusion/text.py:142-156]() implements `eval_wildcards()`:

- Evaluates `{option1|option2|option3}` syntax [ai_diffusion/text.py:52]().
- Uses seeded random selection for reproducibility [ai_diffusion/text.py:143-148]().
- Supports nested wildcards up to 10 levels deep [ai_diffusion/text.py:150-154]().

### Prompt Merging

[ai_diffusion/text.py:63-72]() implements `merge_prompt()` which combines user prompt with style prompt:

- Supports `{prompt}` placeholder in style prompts [ai_diffusion/text.py:68-69]().
- Adds language directives (e.g., `lang:zh`) if a source language is specified [ai_diffusion/text.py:64-65]().
- Falls back to comma concatenation if no placeholder is found [ai_diffusion/text.py:72]().

Sources: [ai_diffusion/text.py:48-156](), [tests/test_text.py:71-154]()

## Prompt Preparation Flow

```mermaid
graph TB
    UserInput["User Input Text"]
    StripComments["strip_prompt_comments()"]
    EvalWildcards["eval_wildcards(seed)"]
    ExtractLoras["extract_loras(FileCollection)"]
    ExtractLayers["extract_layers()"]
    MergePrompt["merge_prompt(style, language)"]
    
    UserInput --> StripComments
    StripComments --> EvalWildcards
    EvalWildcards --> ExtractLoras
    ExtractLoras --> ExtractLayers
    ExtractLayers --> MergePrompt
    
    MergePrompt --> FinalText["Final Prompt Text"]
    ExtractLoras --> LoraList["List[LoraInput]"]
    ExtractLayers --> LayerNames["Layer Names"]
    
    StylePrompt["Style Prompt"] --> MergePrompt
    Seed["Random Seed"] --> EvalWildcards
    FileLibrary["FileLibrary.loras"] --> ExtractLoras
```

Sources: [ai_diffusion/text.py:48-156](), [ai_diffusion/model/model.py:208-230]()

## Conditioning Data Structures

### ConditioningInput (API)

[ai_diffusion/backend/api.py:107-115]() defines the input structure passed from the UI/API to workflow preparation:

| Field | Type | Purpose |
|-------|------|---------|
| `positive` | `str` | Main positive prompt |
| `negative` | `str` | Negative prompt |
| `style` | `str` | Style prompt to merge |
| `control` | `list[ControlInput]` | Global control layers |
| `regions` | `list[RegionInput]` | Regional prompts with masks |
| `language` | `str` | Language code for translation |
| `edit_reference` | `bool` | Use input image as conditioning reference |

### Conditioning (Internal Workflow)

[ai_diffusion/backend/workflow.py:417-444]() defines the processed internal structure used during graph building:

| Field | Type | Purpose |
|-------|------|---------|
| `positive` | `TextPrompt` | Processed positive prompt object |
| `negative` | `TextPrompt` | Processed negative prompt object |
| `control` | `list[Control]` | Global control layers |
| `regions` | `list[Region]` | Regional conditioning with masks |
| `style_prompt` | `str` | Style prompt for later merging |
| `edit_reference` | `bool` | Use input image as conditioning |

### TextPrompt Class

[ai_diffusion/backend/workflow.py:334-371]() implements cached prompt encoding:

```python
class TextPrompt:
    text: str              # Processed prompt text
    language: str          # Language code for translation
    _output: Output | None  # Cached CLIP encoding output
    _clip: Clip | None      # Cached CLIP model reference
```

The `encode()` method [ai_diffusion/backend/workflow.py:345-371]():
1. Merges with `style_prompt` if provided.
2. Translates text if `language` is set via `w.translate()` [ai_diffusion/backend/workflow.py:356-359]().
3. Dispatches to architecture-specific encoding (e.g., `clip_text_encode` or `text_encode_qwen_image_edit`).
4. Caches result to avoid redundant encoding across multiple regions or passes.

### Region Class

[ai_diffusion/backend/workflow.py:375-413]() defines per-region conditioning:

| Field | Type | Purpose |
|-------|------|---------|
| `mask` | `ImageOutput` | Region mask image |
| `bounds` | `Bounds` | Bounding box of region |
| `positive` | `TextPrompt` | Text prompt for this region |
| `control` | `list[Control]` | Region-specific control layers |
| `loras` | `list[LoraInput]` | Region-specific LoRAs |
| `is_background` | `bool` | Whether this is the background region |
| `clip` | `Clip \| None` | CLIP model with LoRA patches applied |

The `patch_clip()` method [ai_diffusion/backend/workflow.py:397-403]() applies region-specific LoRAs using hook-based patching (`w.set_clip_hooks`).

Sources: [ai_diffusion/backend/api.py:107-115](), [ai_diffusion/backend/workflow.py:334-444]()

## Text Encoding Architecture

### CLIP Model Loading and Architecture Dispatch

[ai_diffusion/backend/workflow.py:112-209]() implements `load_checkpoint_with_lora()` which loads checkpoint and CLIP models based on architecture:

**Architecture-to-CLIP mapping:**

| Architecture | Text Encoder(s) | Loading Method |
|--------------|----------------|----------------|
| SD 1.5 | CLIP-L | `w.load_clip(te["clip_l"], "stable_diffusion")` |
| SDXL, Illustrious | CLIP-G + CLIP-L | `w.load_dual_clip(te["clip_g"], te["clip_l"], type="sdxl")` |
| SD3 | CLIP-L + CLIP-G + T5 (optional) | `w.load_triple_clip()` or `w.load_dual_clip()` |
| Flux, Flux-K | CLIP-L + T5 | `w.load_dual_clip(te["clip_l"], te["t5"], type="flux")` |
| Flux2-4b | Qwen-3-4B | `w.load_clip(te["qwen_3_4b"], type="flux2")` |
| Flux2-9b | Qwen-3-8B | `w.load_clip(te["qwen_3_8b"], type="flux2")` |
| Chroma | T5 | `w.load_clip(te["t5"], type="chroma")` |
| Qwen variants | Qwen | `w.load_clip(te["qwen"], type="qwen_image")` |
| Z-Image | Qwen-3-4B | `w.load_clip(te["qwen_3_4b"], type="lumina2")` |

### Architecture-Specific Encoding

[ai_diffusion/backend/workflow.py:345-371]() implements `TextPrompt.encode()` with architecture-specific dispatch:

```mermaid
graph TB
    Encode["TextPrompt.encode()"]
    CacheCheck{Cached output<br/>with same CLIP?}
    
    Encode --> CacheCheck
    CacheCheck -->|Yes| ReturnCached["Return cached output"]
    CacheCheck -->|No| MergeStyle["Merge with style_prompt"]
    
    MergeStyle --> Translate{language set?}
    Translate -->|Yes| TranslateNode["w.translate(text)"]
    Translate -->|No| ArchDispatch
    TranslateNode --> ArchDispatch
    
    ArchDispatch{Architecture Type}
    
    ArchDispatch -->|qwen_e| QwenEdit["w.text_encode_qwen_image_edit()"]
    ArchDispatch -->|qwen_e_p| QwenEditPlus["w.text_encode_qwen_image_edit_plus()"]
    ArchDispatch -->|Other| StandardCLIP["w.clip_text_encode()"]
    
    QwenEdit --> Cache
    QwenEditPlus --> Cache
    
    StandardCLIP --> ZeroCheck{Empty text +<br/>SDXL-like?}
    ZeroCheck -->|Yes| ZeroOut["w.conditioning_zero_out()"]
    ZeroCheck -->|No| Cache
    ZeroOut --> Cache
    
    Cache["Cache output and CLIP"] --> ReturnOutput["Return Output"]
```

Sources: [ai_diffusion/backend/workflow.py:112-209](), [ai_diffusion/backend/workflow.py:345-371](), [ai_diffusion/backend/resources.py:81-145]()

## Regional Conditioning System

### Overview

Regional conditioning applies different text prompts to spatial areas of the image through attention masking or masked conditioning combination in the ComfyUI node graph.

### Prompt Encoding with Regions

[ai_diffusion/backend/workflow.py:480-512]() implements `encode_prompt()` with two distinct paths:

**Simple path (≤1 region or uniform LoRAs):**
1. Encode positive prompt with `cond.positive.encode()`.
2. Encode negative prompt or use `w.conditioning_zero_out()` if empty.
3. Return single `ConditioningOutput(positive, negative)`.

**Complex path (multiple regions with different LoRAs):**
1. Create list of region masks: `region_masks = w.list_region_masks(regions)`.
2. For each region `i`:
   - Encode region positive: `region.encode_prompt(w, clip, cond.style_prompt)`.
   - Encode region negative: `cond.negative.encode(w, region.patch_clip(w, clip))`.
   - Extract mask: `mask = w.mask_batch_element(region_masks, i)`.
   - Combine: `w.combine_masked_conditioning(pos, neg, prev_pos, prev_neg, mask)`.
3. Return combined `ConditioningOutput`.

### Attention Mask Application

[ai_diffusion/backend/workflow.py:515-545]() implements `apply_attention_mask()` for architectures supporting spatial attention guidance (SD 1.5, SDXL, Illustrious, Anima):

```mermaid
graph TB
    Input["apply_attention_mask(model, cond, clip, shape)"]
    CountCheck{len cond.regions}
    
    Input --> CountCheck
    
    CountCheck -->|0| Return0["Return (model, None)"]
    CountCheck -->|1| Merge1["Merge region into global"]
    CountCheck -->|2+| CheckBG{regions[0]<br/>is_background?}
    
    CheckBG -->|Yes| CreateBG["regions = w.background_region()"]
    CheckBG -->|No| CreateGlobal["regions = w.background_region()"]
    
    CreateBG --> IterateRegions["For region in remaining:"]
    CreateGlobal --> IterateRegions
    
    IterateRegions --> LoadMask["mask = region.mask.load()"]
    LoadMask --> EncodeRegion["prompt = region.encode_prompt()"]
    EncodeRegion --> DefineRegion["regions = w.define_region()"]
    
    DefineRegion --> MoreRegions{More regions?}
    MoreRegions -->|Yes| IterateRegions
    MoreRegions -->|No| ApplyMask["model = w.attention_mask(model, regions)"]
    
    ApplyMask --> Return2["Return (model, regions)"]
```

Sources: [ai_diffusion/backend/workflow.py:480-545](), [ai_diffusion/backend/resources.py:195-197]()

## Control Layer Integration

### ControlNet Application

[ai_diffusion/backend/workflow.py:548-613]() implements `apply_control()`:

1. Load control image: `image = control.image.load(w, shape)`.
2. Preprocess if needed:
   - Inpaint mode: `w.inpaint_preprocessor(image, mask)`.
   - Line art: `w.invert_image(image)`.
3. Load model with fallback chain (Specific → Universal → LoRA).
4. Apply to conditioning:
   - Flux inpaint: `w.apply_controlnet_inpainting()`.
   - Standard: `w.apply_controlnet(prompt, controlnet, image, vae, strength, range)`.

### IP-Adapter Application

[ai_diffusion/backend/workflow.py:636-696]() implements IP-Adapter (image prompt) control:

**Face IP-Adapter** [ai_diffusion/backend/workflow.py:649-664]():
- Uses InsightFace for face detection.
- `w.apply_ip_adapter_face(model, ip_adapter, clip_vision, insight_face, image, ...)`

**Reference/Style/Composition IP-Adapter** [ai_diffusion/backend/workflow.py:667-694]():
1. Load CLIP Vision and IP-Adapter models.
2. Encode each image: `w.encode_ip_adapter()`.
3. Combine if multiple: `w.combine_ip_adapter_embeds()`.
4. Apply with weight type mapping (e.g., `ControlMode.style` → `"style transfer"`).

Sources: [ai_diffusion/backend/workflow.py:548-696]()

## Special Prompt Syntax

### Attention Weighting Syntax

[ai_diffusion/text.py:214-256]() implements attention syntax parsing using `ExprNode`:

- `(text:weight)` or `<text:weight>` formats.
- Supports nested expressions via `ExprNode` children [ai_diffusion/text.py:215-225]().
- `edit_attention()` [ai_diffusion/text.py:259-289]() increments/decrements weights by 0.1 for the current cursor selection by parsing and rebuilding the expression tree.

### PNG Metadata Embedding

[ai_diffusion/text.py:293-334]() implements `create_img_metadata()` which formats metadata for PNG embedding in the standard "A1111" style string:

```
{prompt}
Negative prompt: {negative_prompt}
Steps: {steps}, Sampler: {sampler}, CFG scale: {cfg}, Seed: {seed}, Size: {width}x{height}, Model: {model}
```

Sources: [ai_diffusion/text.py:214-334](), [tests/test_text.py:329-391]()

---

# Page: Client Communication and Job Execution

# Client Communication and Job Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/backend/comfy_client.py](ai_diffusion/backend/comfy_client.py)
- [ai_diffusion/backend/comfy_workflow.py](ai_diffusion/backend/comfy_workflow.py)
- [ai_diffusion/backend/resources.py](ai_diffusion/backend/resources.py)
- [ai_diffusion/backend/workflow.py](ai_diffusion/backend/workflow.py)
- [ai_diffusion/icons/sd-version-krea2-dark.svg](ai_diffusion/icons/sd-version-krea2-dark.svg)
- [ai_diffusion/icons/sd-version-krea2-light.svg](ai_diffusion/icons/sd-version-krea2-light.svg)
- [ai_diffusion/model/control.py](ai_diffusion/model/control.py)
- [ai_diffusion/styles/krea2-turbo.json](ai_diffusion/styles/krea2-turbo.json)
- [scripts/file_server.py](scripts/file_server.py)
- [tests/config.py](tests/config.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/mock/client.py](tests/mock/client.py)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_client.py](tests/test_client.py)
- [tests/test_connection.py](tests/test_connection.py)
- [tests/test_image_transfer.py](tests/test_image_transfer.py)
- [tests/test_resources.py](tests/test_resources.py)
- [tests/test_server.py](tests/test_server.py)
- [tests/test_service.py](tests/test_service.py)
- [tests/test_updates.py](tests/test_updates.py)

</details>



## Purpose and Scope

This document covers the client abstraction layer that handles communication between the plugin and AI generation backends (ComfyUI servers or cloud service). It explains how `WorkflowInput` objects are transmitted to backend services, how jobs are queued and executed, and how results and progress updates flow back to the plugin.

For information about workflow preparation and building, see [3.2 Workflow Building and Node Graphs](). For job management within the Model and UI layers, see [4.2 Job Queue and State Management]().

---

## System Architecture Overview

The client communication system uses an abstract `Client` interface with two concrete implementations: `ComfyClient` for ComfyUI servers (local or remote) and `CloudClient` for the cloud service. Both implementations share a common job queue pattern and event-based message flow.

### Client Entity Association

The following diagram bridges the conceptual system components to the specific classes and files implementing them.

```mermaid
graph TB
    subgraph "Plugin Layer [ai_diffusion/model/]"
        Model["DocumentModel (model.py)"]
        JobQueue["JobQueue (jobs.py)"]
    end
    
    subgraph "Client Abstraction [ai_diffusion/backend/]"
        Client["Client (client.py)"]
        ClientJobQueue["ClientJobQueue (client.py)"]
        ClientModels["ClientModels (client.py)"]
    end
    
    subgraph "ComfyClient Implementation [ai_diffusion/backend/]"
        ComfyClient["ComfyClient (comfy_client.py)"]
        ComfyWS["websocket_url (comfy_client.py)"]
        QueuedJob["QueuedJob (comfy_client.py)"]
    end
    
    subgraph "CloudClient Implementation [ai_diffusion/backend/]"
        CloudClient["CloudClient (cloud_client.py)"]
        JobExecutor["JobExecutor (cloud_client.py)"]
    end
    
    Model -->|"enqueue(WorkflowInput)"| Client
    Client -->|"implements"| ComfyClient
    Client -->|"implements"| CloudClient
    Client --> ClientJobQueue
    Client --> ClientModels
    
    ComfyClient --> QueuedJob
    ComfyClient --> ComfyWS
    
    CloudClient --> JobExecutor
    
    Client -.ClientEvent.-> Model
    Model --> JobQueue
```

**Sources:** [ai_diffusion/backend/client.py:407-473](), [ai_diffusion/backend/comfy_client.py:139-237](), [ai_diffusion/backend/cloud_client.py:81-108]()

---

## Abstract Client Interface

The `Client` abstract base class defines the contract for all backend communication. It provides methods for job submission, cancellation, and listening to server events.

### Core Client API

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `connect(url, access_token)` | Establish connection to backend | `Client` |
| `enqueue(work, front)` | Submit job for execution | `str` (job ID) |
| `listen()` | Stream of server messages | `AsyncGenerator[ClientEvent]` |
| `interrupt()` | Cancel active job | `None` |
| `cancel(job_ids)` | Cancel queued jobs | `None` |
| `discover_models(refresh)` | Scan for available models | `AsyncGenerator` |

### Client Properties and Entities

```mermaid
classDiagram
    class Client {
        <<abstract>>
        +str url
        +ClientModels models
        +DeviceInfo device_info
        +User user
        +ClientFeatures features
        +PerformanceSettings performance_settings
        +connect(url, token)* Client
        +enqueue(work, front)* str
        +listen()* AsyncGenerator
    }
    
    class ClientModels {
        +dict checkpoints
        +list vae
        +list loras
        +list upscalers
        +dict resources
        +ComfyObjectInfo node_inputs
        +resource(kind, identifier, arch) str
        +find(ResourceId) str
    }
    
    class ClientEvent {
        <<enumeration>>
        progress
        finished
        interrupted
        error
        connected
        disconnected
        queued
        upload
        published
        output
        payment_required
    }
    
    Client --> ClientModels
    Client ..> ClientEvent : emits
```

**Sources:** [ai_diffusion/backend/client.py:407-473](), [ai_diffusion/backend/client.py:224-282](), [ai_diffusion/backend/client.py:74-81](), [ai_diffusion/backend/client.py:31-43]()

---

## Client Job Queue

The `ClientJobQueue` is an unbounded single-producer/single-consumer queue used to hold jobs on the client side before they are sent to the server. This allows jobs to be enqueued immediately from the UI thread while an async task processes them sequentially.

### ClientJobQueue Implementation

```mermaid
graph LR
    subgraph "ClientJobQueue (client.py)"
        Jobs["_jobs: deque"]
        Event["_event: asyncio.Event"]
    end
    
    Producer["Producer"] -->|"put(job, front)"| Jobs
    Jobs -->|"get() await"| Consumer["Consumer"]
    
    Producer -->|"set()"| Event
    Event -->|"wait()"| Consumer
```

The queue supports prioritization: jobs can be added to the front (high priority) or back (normal priority) of the queue.

**Key Methods:**
- **`put(job, front=False)`**: Add job to queue. If `front=True`, prepends to `deque` for immediate execution [ai_diffusion/backend/client.py:137-142]().
- **`get()`**: Async method that waits for jobs and returns them FIFO [ai_diffusion/backend/client.py:150-153]().
- **`remove_if(filter)`**: Remove jobs matching a predicate function [ai_diffusion/backend/client.py:155-158]().

**Sources:** [ai_diffusion/backend/client.py:128-165]()

---

## ComfyClient Implementation

`ComfyClient` communicates with ComfyUI servers using HTTP for API calls and WebSocket for real-time event streaming.

### Connection and Setup

The connection flow initializes the `DeviceInfo` and checks for required custom nodes:
1. Retrieves system stats via `_get("system_stats")` [ai_diffusion/backend/comfy_client.py:168]().
2. Establishes a WebSocket connection at `/ws?clientId={id}` using `websocket_url()` [ai_diffusion/backend/comfy_client.py:174]().
3. Inspects `object_info` to verify required nodes like `ETN_LoadImageCache` [ai_diffusion/backend/comfy_client.py:182-185]().
4. Populates `ClientModels` with available checkpoints, VAEs, and ControlNets [ai_diffusion/backend/comfy_client.py:195-225]().

**Sources:** [ai_diffusion/backend/comfy_client.py:162-237](), [ai_diffusion/backend/comfy_client.py:18-18]()

### Job Submission and Execution

The `ComfyClient` maintains two job slots:
- **`_active_job`**: Currently executing job [ai_diffusion/backend/comfy_client.py:149]().
- **`_waiting_job`**: Next job queued on server but not started (`QueuedJob` class) [ai_diffusion/backend/comfy_client.py:150]().

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Preparing: enqueue(WorkflowInput)
    Preparing --> Uploading: Upload images/masks
    Uploading --> Sending: POST /prompt
    Sending --> Queued: Job in server queue
    Queued --> Executing: WebSocket "executing"
    Executing --> Sampling: WebSocket "progress"
    Sampling --> Receiving: WebSocket "executed"
    Receiving --> Finished: Emit ClientEvent.finished
    Finished --> [*]
```

**Job Enqueueing Process:**
1. **Workflow Creation**: Converts `WorkflowInput` to `ComfyWorkflow` [ai_diffusion/backend/comfy_client.py:342-368]().
2. **Image Upload**: Uploads input images via `POST /upload/image` [ai_diffusion/backend/comfy_client.py:455-497]().
3. **Prompt Submission**: Sends the workflow graph to the ComfyUI prompt API [ai_diffusion/backend/comfy_client.py:370-398]().
4. **Execution Monitoring**: Listens to WebSocket messages in `_listen()` to track node execution and sampling steps [ai_diffusion/backend/comfy_client.py:499-596]().

**Sources:** [ai_diffusion/backend/comfy_client.py:64-110](), [ai_diffusion/backend/comfy_client.py:342-398](), [ai_diffusion/backend/comfy_client.py:455-596]()

---

## CloudClient Implementation

`CloudClient` communicates with a cloud service API that coordinates jobs across multiple worker instances. It uses a three-stage pipeline for job execution.

### Three-Stage Execution Pipeline

CloudClient uses three `JobExecutor` instances to pipeline job processing:

```mermaid
graph LR
    subgraph "Executors (cloud_client.py)"
        Send["JobExecutor: send"]
        Generate["JobExecutor: generate"]
        Receive["JobExecutor: receive"]
    end
    
    Queue1["ClientJobQueue"] -->|"job"| Send
    Send -->|"job.state = generate"| Queue2["Internal Queue"]
    Queue2 --> Generate
    Generate -->|"job.state = receive"| Queue3["Internal Queue"]
    Queue3 --> Receive
```

Each executor runs an independent async task `_run(executor)` that advances the `JobState` [ai_diffusion/backend/cloud_client.py:173-174]().

**Stages:**
1. **`send`**: Uploads required resources (LoRAs, images) and creates the job record via `POST /jobs/create` [ai_diffusion/backend/cloud_client.py:273-341]().
2. **`generate`**: Polls the API via `GET /jobs/{id}/status` for job completion [ai_diffusion/backend/cloud_client.py:343-383]().
3. **`receive`**: Downloads result images from the cloud and updates user stats [ai_diffusion/backend/cloud_client.py:385-431]().

### Image Transfer Strategies

CloudClient optimizes image transfers based on size:
- **Base64 Inline**: Small images are embedded directly in the JSON payload [tests/test_image_transfer.py:49-51]().
- **Cloud Storage (R2)**: Larger images are uploaded to a temporary cloud bucket and referenced by URL [tests/test_image_transfer.py:43-47]().

**Sources:** [ai_diffusion/backend/cloud_client.py:73-79](), [ai_diffusion/backend/cloud_client.py:191-271](), [tests/test_image_transfer.py:20-85]()

---

## Progress and Cost Computation

### Progress Tracking

Progress tracking provides user feedback during generation. Both implementations calculate progress differently based on available information.

**ComfyUI Progress Calculation:**
The `Progress` class calculates completion percentage based on node execution and sampling steps [ai_diffusion/backend/comfy_client.py:112-137]():
- **Node Execution**: 20% weight [ai_diffusion/backend/comfy_client.py:136]().
- **Sampling Steps**: 80% weight [ai_diffusion/backend/comfy_client.py:136]().

**Cloud Service Progress:**
`CloudClient` uses simpler progress based on job state and polling [ai_diffusion/backend/cloud_client.py:433-453](). It interpolates progress within the `generate` state based on worker status updates.

### Cost Computation

`CloudClient` computes the generation cost locally before submission to provide immediate feedback to the user. This is validated against the server's calculation [tests/test_service.py:165-195]().

Factors affecting cost include:
- **Architecture**: SDXL, Flux, and Illustrious have different base rates [tests/test_service.py:143-160]().
- **Resolution**: Pixel count of the target image [tests/test_service.py:167-174]().
- **Steps**: Total sampling steps [tests/test_service.py:166]().
- **Workflow Kind**: Inpainting or Tiled Upscaling adds complexity [tests/test_service.py:178-192]().

**Sources:** [ai_diffusion/backend/comfy_client.py:112-137](), [ai_diffusion/backend/cloud_client.py:433-453](), [tests/test_service.py:143-195]()

---

## Model Discovery and Resource Inspection

Both client implementations support discovering available models on the server through a unified interface.

### Model Discovery Flow

`ComfyClient.discover_models()` scans various folders (checkpoints, loras, vae, etc.) to build the `ClientModels` registry [ai_diffusion/backend/comfy_client.py:598-784]().

**Inspected Categories:**
- **Checkpoints**: Diffusion models, including GGUF and split diffusion models [ai_diffusion/backend/comfy_client.py:620-671]().
- **Text Encoders**: CLIP models, dual and triple clip configurations [ai_diffusion/backend/comfy_client.py:673-685]().
- **ControlNet**: Models for spatial guidance [ai_diffusion/backend/comfy_client.py:702-710]().
- **IP-Adapter**: Image-prompt adapter models [ai_diffusion/backend/comfy_client.py:717-724]().

Each file is inspected for architecture (`Arch`), format (`FileFormat`), and quantization level (`Quantization`) using the `/api/etn/model_info` endpoint provided by the external tooling nodes [ai_diffusion/backend/comfy_client.py:601]().

**Sources:** [ai_diffusion/backend/comfy_client.py:598-784](), [ai_diffusion/backend/client.py:192-222]()

---

# Page: Document and Model System

# Document and Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [ai_diffusion/layer.py](ai_diffusion/layer.py)
- [ai_diffusion/persistence.py](ai_diffusion/persistence.py)
- [ai_diffusion/ui/custom_workflow.py](ai_diffusion/ui/custom_workflow.py)
- [ai_diffusion/ui/diffusion.py](ai_diffusion/ui/diffusion.py)
- [scripts/design.py](scripts/design.py)
- [scripts/typeshed/krita.pyi](scripts/typeshed/krita.pyi)
- [tests/mock/krita.py](tests/mock/krita.py)
- [tests/test_custom_workflow.py](tests/test_custom_workflow.py)
- [tests/test_document.py](tests/test_document.py)
- [tests/test_layer.py](tests/test_layer.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_persistence.py](tests/test_persistence.py)

</details>



## Overview

The Document and Model System manages per-document AI generation state in the plugin. The `DocumentModel` class serves as the central data structure for each open Krita document, coordinating generation parameters, job queues, results, and persistence.

**Key Components:**
- **`DocumentModel`**: Per-document state manager with observable properties [ai_diffusion/model/model.py:143-181]().
- **`KritaDocument`**: Wrapper around Krita's document API for pixel access and polling [ai_diffusion/document.py:113-140]().
- **`JobQueue`**: Manages generation job lifecycle and memory [ai_diffusion/model/jobs.py:141-160]().
- **`ModelSync`**: Persists state to document annotations [ai_diffusion/persistence.py:117-135]().
- **Image primitives**: `Image`, `Bounds`, `Extent`, `Mask` for spatial operations [ai_diffusion/image.py:38-271]().

For detailed state management, see [Model State and Document Integration](#4.1). For job lifecycle, see [Job Queue and State Management](#4.2). For image operations, see [Image Processing and Layer Operations](#4.3). For storage details, see [Persistence and Synchronization](#4.4).

**Sources:** [ai_diffusion/model/model.py:143-200](), [ai_diffusion/document.py:30-111](), [ai_diffusion/model/jobs.py:141-160]()

---

## Model as Central Per-Document Hub

The `DocumentModel` class (defined at [ai_diffusion/model/model.py:143-181]()) is the central hub for each Krita document. The `Root` singleton creates one `DocumentModel` instance per open document.

### Model Creation and Lifecycle

**Diagram: Model Instance Management by Root**
```mermaid
graph TB
    Root["Root<br/>(singleton)"]
    KritaDocument["KritaDocument<br/>(document wrapper)"]
    DocumentModel["DocumentModel<br/>(per-document state)"]
    Connection["Connection<br/>(shared server connection)"]
    WorkflowCollection["WorkflowCollection<br/>(shared custom workflows)"]
    
    Root -->|"create_model(doc)"| DocumentModel
    Root -->|"provides"| Connection
    Root -->|"provides"| WorkflowCollection
    KritaDocument -->|"wrapped by"| DocumentModel
    DocumentModel -->|"_doc: Document"| KritaDocument
    DocumentModel -->|"_connection: Connection"| Connection
    DocumentModel -->|"workflows: WorkflowCollection"| WorkflowCollection
    
    ModelSync["ModelSync<br/>(persistence handler)"]
    DocumentModel -->|"instantiates"| ModelSync
    ModelSync -->|"document.annotate()"| KritaDocument
    
    User["Document closed"]
    User -->|"triggers"| Root
    Root -->|"prune_models()"| DocumentModel
    DocumentModel -->|"stops tracking"| KritaDocument
```

**Sources:** [ai_diffusion/model/root.py:16-50](), [ai_diffusion/persistence.py:120-136]()

### Model State Components

The `DocumentModel.__init__()` method ([ai_diffusion/model/model.py:183-210]()) initializes several sub-components:

**Diagram: Model State Initialization**
```mermaid
graph LR
    ModelInit["DocumentModel.__init__()"]
    
    jobs["jobs: JobQueue"]
    regions["regions: RootRegion"]
    edit_regions["edit_regions: RootRegion"]
    inpaint["inpaint: CustomInpaint"]
    upscale["upscale: UpscaleWorkspace"]
    live["live: LiveWorkspace"]
    animation["animation: AnimationWorkspace"]
    custom["custom: CustomWorkspace"]
    
    ModelInit -->|"self.jobs = JobQueue()"| jobs
    ModelInit -->|"self.regions = RootRegion(self)"| regions
    ModelInit -->|"self.edit_regions = RootRegion(self)"| edit_regions
    ModelInit -->|"self.inpaint = CustomInpaint()"| inpaint
    ModelInit -->|"self.upscale = UpscaleWorkspace(self)"| upscale
    ModelInit -->|"self.live = LiveWorkspace(self)"| live
    ModelInit -->|"self.animation = AnimationWorkspace(self)"| animation
    ModelInit -->|"self.custom = CustomWorkspace(...)"| custom
```

**Sources:** [ai_diffusion/model/model.py:189-197]()

---

## ObservableProperties Pattern

The `DocumentModel` class inherits from `ObservableProperties` ([ai_diffusion/model/properties.py:230]()) to provide reactive property management with automatic change notification.

### Property Declaration Syntax

Properties are declared using the `Property` descriptor at class level [ai_diffusion/model/properties.py:207]():

```python
class DocumentModel(QObject, ObservableProperties):
    workspace = Property(Workspace.generation, setter="set_workspace", persist=True)
    style = Property(Styles.list().default, setter="set_style", persist=True)
    strength = Property(1.0, persist=True)
    progress = Property(0.0)  # No persist flag, not saved
```

**Sources:** [ai_diffusion/model/model.py:149-165]()

### Signal Generation

Each `Property` automatically generates a PyQt signal. For example, setting `workspace` emits `workspace_changed` [ai_diffusion/model/properties.py:235-240]().

**Diagram: Property Signal Flow**
```mermaid
sequenceDiagram
    participant Code
    participant Model as "DocumentModel"
    participant Property as "Property Descriptor"
    participant Signal as "workspace_changed"
    participant UI as "UI Widget"
    
    Code->>Model: model.workspace = Workspace.live
    Model->>Property: __set__(model, value)
    Property->>Property: Check if value changed
    Property->>Model: _workspace = value
    Property->>Signal: emit(value)
    Signal->>UI: Update display
    Signal->>Model: modified.emit(self, "workspace")
```

**Sources:** [ai_diffusion/model/properties.py:230-265]()

---

## KritaDocument Integration

The `DocumentModel` stores a reference to a `Document` instance, which is typically a `KritaDocument` wrapper around Krita's native document API [ai_diffusion/document.py:113]().

**Diagram: Document Abstraction Hierarchy**
```mermaid
classDiagram
    class Document {
        <<abstract>>
        +extent: Extent
        +filename: str
        +layers: LayerManager
        +selection_bounds: Bounds|None
        +is_valid: bool
        +is_active: bool
        +annotate()
        +find_annotation()
    }
    
    class KritaDocument {
        -_doc: krita.Document
        -_id: str
        -_layers: LayerManager
        -_poller: QTimer
        -_selection_bounds: Bounds|None
        +active() KritaDocument
        -_poll()
    }
    
    class DocumentModel {
        -_doc: Document
        +document: Document
        +layers: LayerManager
    }
    
    Document <|-- KritaDocument : inherits
    DocumentModel --> Document : "_doc: Document"
    KritaDocument --> LayerManager : "_layers"
    
    note for KritaDocument "Polls selection_bounds and current_time\nevery 20ms via QTimer"
```

**Sources:** [ai_diffusion/document.py:30-111](), [ai_diffusion/document.py:113-140](), [ai_diffusion/model/model.py:185]()

### KritaDocument Singleton Pattern

`KritaDocument` uses a `WeakValueDictionary` cache to ensure one instance per document [ai_diffusion/document.py:118-131]().

**Sources:** [ai_diffusion/document.py:118-166]()

---

## Image Processing Primitives

The system provides fundamental classes for image manipulation and spatial calculations in `ai_diffusion/image.py`.

### Core Classes Hierarchy

```mermaid
classDiagram
    class Extent {
        +int width
        +int height
        +scale_to_pixel_count(count)
    }
    
    class Bounds {
        +int x
        +int y
        +int width
        +int height
        +pad(padding, min_size, multiple)
        +clamp(extent)
    }
    
    class Image {
        -_qimage: QImage
        +width: int
        +height: int
        +load(filepath)
        +create(extent, fill)
        +draw_image(image, offset)
    }
    
    class Mask {
        +bounds: Bounds
        +data: QByteArray
        +to_image(extent)
    }
    
    Bounds --> Extent : contains
    Mask --> Bounds : contains
    Mask --> Image : converts to
```

**Sources:** [ai_diffusion/image.py:38-271](), [ai_diffusion/image.py:343-620]()

---

## Persistence System Architecture

The persistence system saves and loads model state to Krita document annotations using `ModelSync` [ai_diffusion/persistence.py:117-135]().

### ModelSync Serialization Flow

1. **Property Serialization**: Uses `serialize()` to convert model properties to JSON [ai_diffusion/persistence.py:146-162]().
2. **Annotation Slot**: Saves the JSON state to the `ui.json` annotation slot [ai_diffusion/persistence.py:164]().
3. **Async Image Save**: Result images are stored as WebP data in numbered annotation slots [ai_diffusion/persistence.py:103]().

**Diagram: Persistence Flow**
```mermaid
sequenceDiagram
    participant Model as "DocumentModel"
    participant ModelSync
    participant Document as "KritaDocument"
    participant JobQueue
    
    Model->>ModelSync: property changed
    ModelSync->>ModelSync: _save()
    ModelSync->>Document: annotate("ui.json", state)
    
    JobQueue->>ModelSync: job_finished signal
    ModelSync->>ModelSync: _save_result_images() async
    ModelSync->>Document: annotate("result{slot}.webp", data)
```

**Sources:** [ai_diffusion/persistence.py:144-165](), [ai_diffusion/persistence.py:117-135]()

### RecentlyUsedSync: Cross-Document Defaults

The `RecentlyUsedSync` class tracks the most recent parameter values across all documents and applies them as defaults to new documents that don't have saved state [ai_diffusion/persistence.py:34-49]().

**Sources:** [ai_diffusion/persistence.py:34-98]()

---

# Page: Model State and Document Integration

# Model State and Document Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [ai_diffusion/layer.py](ai_diffusion/layer.py)
- [ai_diffusion/model/connection.py](ai_diffusion/model/connection.py)
- [ai_diffusion/model/custom_workflow.py](ai_diffusion/model/custom_workflow.py)
- [ai_diffusion/model/jobs.py](ai_diffusion/model/jobs.py)
- [ai_diffusion/model/model.py](ai_diffusion/model/model.py)
- [ai_diffusion/model/region.py](ai_diffusion/model/region.py)
- [ai_diffusion/model/root.py](ai_diffusion/model/root.py)
- [ai_diffusion/model/updates.py](ai_diffusion/model/updates.py)
- [ai_diffusion/text.py](ai_diffusion/text.py)
- [ai_diffusion/ui/autocomplete.py](ai_diffusion/ui/autocomplete.py)
- [scripts/design.py](scripts/design.py)
- [scripts/typeshed/krita.pyi](scripts/typeshed/krita.pyi)
- [tests/mock/krita.py](tests/mock/krita.py)
- [tests/test_document.py](tests/test_document.py)
- [tests/test_layer.py](tests/test_layer.py)
- [tests/test_properties.py](tests/test_properties.py)
- [tests/test_text.py](tests/test_text.py)

</details>



## Purpose and Scope

The Model system represents the per-document AI state and orchestrates all generation workflows for a specific Krita document. Each open document has its own `DocumentModel` instance that stores generation parameters (style, strength, prompts, regions), manages the job queue, prepares workflow inputs, and handles results.

This page covers the `DocumentModel` class architecture, its integration with `KritaDocument`, state persistence via `ModelSync`, and the job queue system.

Sources: [ai_diffusion/model/model.py:127-131]()

## Model Class Architecture

### Core Responsibilities

The `DocumentModel` class (defined in [ai_diffusion/model/model.py:127]()) serves as the central per-document state manager with the following responsibilities:

| Responsibility | Description | Key Methods/Properties |
|---|---|---|
| **State Storage** | Stores all generation parameters (style, strength, seed, workspace, etc.) | `style`, `strength`, `workspace`, `seed`, `fixed_seed` |
| **Workflow Preparation** | Prepares `WorkflowInput` from current state | `_prepare_workflow()`, `_prepare_upscale_image()`, `_prepare_live_workflow()` |
| **Job Management** | Enqueues jobs and tracks their lifecycle | `enqueue_jobs()`, `generate()`, `jobs` (JobQueue) |
| **Document Integration** | Reads/writes document pixels, manages layers | `_get_current_image()`, `apply_result()` |
| **Region Management** | Manages regional prompts and control layers | `regions` (RootRegion), `edit_regions` |
| **Result Handling** | Receives results and applies them to document | `handle_message()`, `apply_generated_result()` |
| **Persistence** | Saves/loads state to document annotations | Handled by `ModelSync` |

Sources: [ai_diffusion/model/model.py:127-186]()

### Model Properties and Reactive System

The Model uses PyQt's property system via `ObservableProperties` [ai_diffusion/model/properties.py]() to enable UI binding. Properties are categorized by persistence:

```mermaid
graph TB
    subgraph "Persistent Properties (persist=True)"
        workspace["workspace: Workspace"]
        style["style: Style"]
        strength["strength: float"]
        seed["seed: int"]
        fixed_seed["fixed_seed: bool"]
        batch_count["batch_count: int"]
        resolution_multiplier["resolution_multiplier: float"]
        queue_mode["queue_mode: QueueMode"]
    end
    
    subgraph "Transient Properties"
        progress["progress: float"]
        progress_kind["progress_kind: ProgressKind"]
        error["error: Error"]
    end
    
    subgraph "Child State Objects"
        jobs["jobs: JobQueue"]
        regions["regions: RootRegion"]
        edit_regions["edit_regions: RootRegion"]
        inpaint["inpaint: CustomInpaint"]
        upscale["upscale: UpscaleWorkspace"]
        live["live: LiveWorkspace"]
        animation["animation: AnimationWorkspace"]
        custom["custom: CustomWorkspace"]
    end
    
    workspace --> ModelSync["ModelSync persists to<br/>document annotations"]
    style --> ModelSync
    strength --> ModelSync
    seed --> ModelSync
    
    progress --> UI["UI observes and displays"]
    error --> UI
    
    jobs --> JobHandling["Job lifecycle management"]
    regions --> WorkflowPrep["Workflow preparation"]
```

**Persistent Properties** (marked with `persist=True`) are automatically saved to document annotations by `ModelSync` and restored when the document is reopened.

**Transient Properties** reflect runtime state (like progress bars or current errors) and are not persisted.

**Child State Objects** are complex objects with their own state that is persisted via custom serialization in `ModelSync._save()` [ai_diffusion/persistence.py:279]().

Sources: [ai_diffusion/model/model.py:133-147](), [ai_diffusion/persistence.py:144-164]()

## Document Integration

### Model-Document Relationship

```mermaid
graph LR
    Root["root (Root)"] -->|"active_model"| Model["DocumentModel instance"]
    Model -->|"_doc"| Document["Document (interface)"]
    KritaDoc["KritaDocument"] -.->|"implements"| Document
    
    Model -->|"reads pixels via"| doc_get_image["document.get_image()"]
    Model -->|"writes layers via"| layers["document.layers (LayerManager)"]
    Model -->|"stores state via"| annotations["document.annotate()"]
    
    KritaDoc -->|"_doc"| KritaAPI["krita.Document"]
    
    doc_get_image --> ProjectionData["Pixel Data"]
    layers --> LayerOps["LayerManager operations"]
    annotations --> KRAFile["Document Annotations"]
```

The `DocumentModel` is instantiated with a `Document` reference, which is typically a `KritaDocument` wrapping Krita's native document object:

- **Pixel Reading**: Model calls `document.get_image(bounds)` [ai_diffusion/model/model.py:557]() to capture current canvas state for img2img workflows.
- **Layer Management**: Model uses `document.layers` [ai_diffusion/document.py:85]() (a `LayerManager`) to create preview layers and apply results.
- **Selection Handling**: Model calls `document.create_mask_from_selection()` [ai_diffusion/document.py:198]() to incorporate user selections into workflows.
- **State Persistence**: Model state is persisted to the document via `document.annotate(key, value)` [ai_diffusion/document.py:69]() by `ModelSync`.

Sources: [ai_diffusion/model/model.py:166-179](), [ai_diffusion/document.py:30-111](), [ai_diffusion/document.py:113-224]()

### Extent and Bounds Management

The Model manages coordinate spaces and bounds throughout the workflow pipeline:

```mermaid
graph TB
    DocExtent["document.extent<br/>Full canvas size"] --> WorkflowPrep["_prepare_workflow()"]
    Selection["User selection<br/>(from document)"] --> CreateMask["create_mask_from_selection()"]
    CreateMask --> Mask["Mask with bounds"]
    
    WorkflowPrep --> ComputeBounds["compute_bounds()"]
    Mask --> ComputeBounds
    ComputeBounds --> WorkflowBounds["Workflow processing bounds"]
    
    WorkflowBounds --> GetImage["_get_current_image(bounds)"]
    GetImage --> ImageInput["ImageInput with image<br/>at specific bounds"]
    
    WorkflowBounds --> JobParams["JobParams stores bounds"]
    JobParams --> ApplyResult["apply_result() uses bounds<br/>to place layers"]
```

Key methods:
- `_prepare_workflow()` at [ai_diffusion/model/model.py:202-291]() computes bounds based on selection, regions, and workflow type using `compute_bounds` [ai_diffusion/backend/resolution.py:45]().
- `_get_current_image(bounds)` at [ai_diffusion/model/model.py:557-572]() captures the document projection within specified bounds.
- `apply_result()` at [ai_diffusion/model/model.py:714-742]() applies generated images back to the document using stored bounds.

Sources: [ai_diffusion/model/model.py:202-291](), [ai_diffusion/model/model.py:557-572](), [ai_diffusion/model/model.py:714-742]()

## Model Lifecycle

### Creation and Initialization

```mermaid
sequenceDiagram
    participant Root
    participant Document as KritaDocument
    participant Model
    participant Connection
    participant ModelSync
    participant RecentlyUsed as RecentlyUsedSync
    
    Root->>Document: KritaDocument.active()
    Document-->>Root: document instance
    Root->>Model: DocumentModel(document, connection, workflows)
    activate Model
    Model->>Model: Initialize properties
    Model->>Model: jobs = JobQueue()
    Model->>Model: regions = RootRegion(self)
    Model->>Model: inpaint = CustomInpaint()
    Model->>Model: upscale = UpscaleWorkspace(self)
    Model->>Model: live/animation/custom workspaces
    
    Model->>Connection: connection.state_changed.connect()
    
    alt Connection is connected
        Model->>Model: _init_on_connect()
        Model->>Connection: Get client_if_connected
        Model->>Model: Filter supported styles
    end
    
    Root->>ModelSync: ModelSync(model)
    activate ModelSync
    ModelSync->>Document: find_annotation("ui.json")
    
    alt Annotation exists
        ModelSync->>ModelSync: _load(model, state_bytes)
        ModelSync->>Model: Restore all persisted state
    else No annotation (new document)
        Root->>RecentlyUsed: RecentlyUsedSync.from_settings()
        RecentlyUsed->>Model: track(model) - apply default values
    end
    
    ModelSync->>Model: _track(model) - observe changes
    deactivate ModelSync
    deactivate Model
```

**Model creation flow:**

1. **Root** creates the `DocumentModel` instance when a document is opened or activated [ai_diffusion/model/root.py:61-69]().
2. **DocumentModel.__init__()** [ai_diffusion/model/model.py:166-187]() initializes core properties and child objects (JobQueue, RootRegion, workspaces).
3. **ModelSync** [ai_diffusion/persistence.py:120-135]() checks for saved state in document annotations.
   - If found: loads complete state via `_load()` [ai_diffusion/persistence.py:166]().
   - If not found: `RecentlyUsedSync` [ai_diffusion/persistence.py:34]() applies cross-document defaults.
4. **Model** connects to connection state to initialize client-dependent values like supported styles [ai_diffusion/model/model.py:189-198]().

Sources: [ai_diffusion/model/model.py:166-198](), [ai_diffusion/model/root.py:61-69](), [ai_diffusion/persistence.py:120-135](), [ai_diffusion/persistence.py:58-82]()

### State Persistence via ModelSync

The `ModelSync` class bridges the Model's runtime state with persistent document storage:

1. **Debounced Save**: Changes trigger `_save_later()` [ai_diffusion/persistence.py:274-277]() which debounces writes using an async task.
2. **Property Serialization**: `_serialize()` [ai_diffusion/persistence.py:297-303]() converts properties to JSON.
3. **Image Storage**: Job results are compressed and stored in separate annotation slots [ai_diffusion/persistence.py:237-256]().
4. **Memory Management**: `_prune()` [ai_diffusion/persistence.py:288-294]() removes old results when storage limit is exceeded.

Sources: [ai_diffusion/persistence.py:117-303]()

## Job Queue Integration

### JobQueue Architecture

The `JobQueue` [ai_diffusion/model/jobs.py:141]() manages the lifecycle of all generation jobs for a single Model:

- **Job Kinds**: `diffusion`, `control_layer`, `upscaling`, `live_preview`, `animation` [ai_diffusion/model/jobs.py:28-36]().
- **Job States**: `queued`, `executing`, `finished`, `cancelled` [ai_diffusion/model/jobs.py:39-44]().
- **Selection**: Tracks which job results are currently selected in the UI [ai_diffusion/model/jobs.py:147]().

Sources: [ai_diffusion/model/jobs.py:141-222](), [ai_diffusion/model/jobs.py:28-44]()

### Job Enqueueing Flow

Key methods:
- `enqueue_jobs()` [ai_diffusion/model/model.py:300-332](): Creates `Job` instances and submits to server via `client.enqueue()`.
- `handle_message()` [ai_diffusion/model/model.py:620-659](): Processes server events (progress, results) and updates job state.
- `JobQueue.set_results()` [ai_diffusion/model/jobs.py:191-196](): Stores images and manages memory.

Sources: [ai_diffusion/model/model.py:300-332](), [ai_diffusion/model/model.py:620-659](), [ai_diffusion/model/jobs.py:141-222]()

## Workflow Preparation

### Generation Workflow Preparation

The `_prepare_workflow()` method [ai_diffusion/model/model.py:202-291]() transforms Model state into `WorkflowInput`:

1. **Determine Workflow Kind**: Standard generation, refinement, or inpainting [ai_diffusion/model/model.py:203-209]().
2. **Selection and Bounds**: Computes the bounding box for processing [ai_diffusion/model/model.py:218-230]().
3. **Region Processing**: `process_regions()` merges regional prompts and extracts masks [ai_diffusion/model/model.py:234-237]().
4. **Prompt Preparation**: Merges style prompts and evaluates wildcards [ai_diffusion/model/model.py:239-245]().
5. **Image Capture**: Captures canvas projection within bounds [ai_diffusion/model/model.py:247-248]().
6. **Inpaint Detection**: Configures inpainting context and fill modes [ai_diffusion/model/model.py:258-264]().

Sources: [ai_diffusion/model/model.py:202-291]()

### Specialized Workflow Preparation

| Workflow Type | Method | Key Differences |
|---|---|---|
| **Upscale** | `_prepare_upscale_image()` [ai_diffusion/model/model.py:340-388]() | Uses `WorkflowKind.upscale_tiled`, handles region scaling. |
| **Live Preview** | `_prepare_live_workflow()` [ai_diffusion/model/model.py:422-477]() | Optimized for speed, uses live sampling quality settings. |
| **Custom Workflow** | `_generate_custom()` [ai_diffusion/model/model.py:483-555]() | Uses `CustomWorkflowInput`, collects parameters from custom graph. |

Sources: [ai_diffusion/model/model.py:340-555]()

## Result Handling

### Applying Results to Document

When a job finishes, results are applied back to the document via `apply_generated_result()` [ai_diffusion/model/model.py:808]().

- **Preview Mode**: Creates a temporary locked layer showing the selected result [ai_diffusion/model/model.py:685-704]().
- **Apply to Regions**: Creates layers inside appropriate groups for regional prompts [ai_diffusion/model/model.py:733-806]().
- **Simple Apply**: Creates a single layer with the result image [ai_diffusion/model/model.py:726-732]().

Sources: [ai_diffusion/model/model.py:620-659](), [ai_diffusion/model/model.py:714-806](), [ai_diffusion/model/model.py:808-844]()

### Preview Layer Management

The Model maintains a single preview layer (`_layer: Layer | None`) [ai_diffusion/model/model.py:170]() that shows the currently selected result.

Key methods:
- `show_preview()` [ai_diffusion/model/model.py:685-704](): Creates or updates preview layer.
- `hide_preview()` [ai_diffusion/model/model.py:706-712](): Hides or deletes preview layer.
- `update_preview()` [ai_diffusion/model/model.py:679-683](): Triggered by `jobs.selection_changed`.

Sources: [ai_diffusion/model/model.py:679-712]()

---

# Page: Job Queue and State Management

# Job Queue and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/model/connection.py](ai_diffusion/model/connection.py)
- [ai_diffusion/model/custom_workflow.py](ai_diffusion/model/custom_workflow.py)
- [ai_diffusion/model/jobs.py](ai_diffusion/model/jobs.py)
- [ai_diffusion/model/model.py](ai_diffusion/model/model.py)
- [ai_diffusion/model/region.py](ai_diffusion/model/region.py)
- [ai_diffusion/model/root.py](ai_diffusion/model/root.py)
- [ai_diffusion/model/updates.py](ai_diffusion/model/updates.py)
- [ai_diffusion/persistence.py](ai_diffusion/persistence.py)
- [ai_diffusion/text.py](ai_diffusion/text.py)
- [ai_diffusion/ui/autocomplete.py](ai_diffusion/ui/autocomplete.py)
- [ai_diffusion/ui/custom_workflow.py](ai_diffusion/ui/custom_workflow.py)
- [ai_diffusion/ui/diffusion.py](ai_diffusion/ui/diffusion.py)
- [tests/test_custom_workflow.py](tests/test_custom_workflow.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_persistence.py](tests/test_persistence.py)
- [tests/test_text.py](tests/test_text.py)

</details>



This page documents the `JobQueue` system that manages the lifecycle of AI generation tasks. The job queue handles job creation, state transitions, enqueueing to the backend server, progress tracking, and result storage. For information about workflow preparation that precedes job creation, see page 3.2.

## Architecture Overview

The `JobQueue` class manages a collection of `Job` instances for a single document. Each `DocumentModel` instance owns one `JobQueue` that tracks all jobs from creation through completion.

**Core Components Architecture**
```mermaid
graph TB
    DocumentModel["DocumentModel (ai_diffusion/model/model.py)"]
    JobQueue["JobQueue (ai_diffusion/model/jobs.py)<br/>_entries: deque[Job]"]
    Job["Job (ai_diffusion/model/jobs.py)<br/>id, kind, state, params, results"]
    
    DocumentModel --> |"jobs"| JobQueue
    JobQueue --> |"add_job()<br/>notify_started()<br/>notify_finished()"| Job
    
    Job --> JobState["JobState (ai_diffusion/model/jobs.py)<br/>queued/executing/finished/cancelled"]
    Job --> JobKind["JobKind (ai_diffusion/model/jobs.py)<br/>diffusion/upscaling/live_preview/etc"]
    Job --> JobParams["JobParams (ai_diffusion/model/jobs.py)<br/>bounds, seed, metadata"]
    Job --> Results["results: ImageCollection (ai_diffusion/image.py)"]
    
    DocumentModel --> |"enqueue_jobs()<br/>_enqueue_job()"| Connection["Connection (ai_diffusion/model/connection.py)"]
    Connection --> |"enqueue(WorkflowInput)"| Client["Client (ai_diffusion/backend/client.py)"]
    
    Client -.-> |"ClientMessage<br/>(queued/progress/finished)"| DocumentModel
    DocumentModel -.-> |"handle_message()"| JobQueue
```

The `DocumentModel` creates jobs via `enqueue_jobs()`, adds them to the `JobQueue`, and sends them to the server. Server messages are handled by `DocumentModel.handle_message()`, which updates job states in the queue.

Sources: [ai_diffusion/model/jobs.py:142-161](), [ai_diffusion/model/model.py:127-180](), [ai_diffusion/model/model.py:208-230]()

## Job and JobQueue Structure

**Job Class**
```mermaid
classDiagram
    class Job {
        +id: str | None
        +kind: JobKind
        +state: JobState
        +params: JobParams
        +control: ControlLayer | None
        +timestamp: datetime
        +results: ImageCollection
        +in_use: dict[int, bool]
        +result_was_used(index): bool
    }
    
    class JobKind {
        <<enumeration>>
        diffusion
        control_layer
        upscaling
        live_preview
        animation_batch
        animation_frame
        animation
    }
    
    class JobState {
        <<flag>>
        queued = 0
        executing = 1
        finished = 2
        cancelled = 3
    }
    
    class JobParams {
        +bounds: Bounds
        +name: str
        +regions: list[JobRegion]
        +metadata: dict[str, Any]
        +seed: int
        +has_mask: bool
        +is_layered: bool
        +inpaint_mode: InpaintMode | None
        +frame: tuple[int, int, int]
        +animation_id: str
        +resize_canvas: bool
        +set_style(style, checkpoint)
        +set_control(control)
    }
    
    Job o-- JobKind
    Job o-- JobState
    Job o-- JobParams
```

- `id`: Assigned by the server when the job is enqueued; `None` before that [ai_diffusion/model/jobs.py:121]().
- `kind`: Determines job type (diffusion, upscaling, live preview, etc.) [ai_diffusion/model/jobs.py:28-36]().
- `state`: Current lifecycle state (queued → executing → finished/cancelled) [ai_diffusion/model/jobs.py:21-26]().
- `params`: All parameters needed to recreate or apply the job results [ai_diffusion/model/jobs.py:52-64]().
- `results`: Images generated by the job (empty until finished) [ai_diffusion/model/jobs.py:135]().
- `in_use`: Tracks which result images have been applied to the document [ai_diffusion/model/jobs.py:136]().

**JobQueue Class**
```mermaid
classDiagram
    class JobQueue {
        -_entries: deque[Job]
        -_selection: list[Item]
        -_previous_selection: Item | None
        -_memory_usage: float
        
        +add(kind, params): Job
        +add_control(control, bounds): Job
        +add_job(job): Job
        +remove(job)
        +find(id): Job
        +count(state): int
        +has_item(item): bool
        
        +set_results(job, results)
        +notify_started(job)
        +notify_finished(job)
        +notify_cancelled(job)
        +notify_used(job_id, index)
        
        +select(job_id, index)
        +toggle_selection()
        +discard(job_id, index)
        +clear()
        +prune(keep)
        
        +any_executing(): bool
        +selection: list[Item]
        +memory_usage: float
        
        count_changed~
        selection_changed~
        job_finished~
        job_discarded~
        result_used~
        result_discarded~
    }
    
    class Item {
        <<NamedTuple>>
        +job: str
        +image: int
    }
    
    JobQueue o-- Job
    JobQueue o-- Item
```

The `JobQueue` stores jobs in a `deque` and provides:
- **Job creation**: `add()`, `add_control()`, `add_job()` [ai_diffusion/model/jobs.py:163-174]().
- **State notifications**: `notify_started()`, `notify_finished()`, `notify_cancelled()` [ai_diffusion/model/jobs.py:198-215]().
- **Result management**: `set_results()`, which also prunes old jobs to stay under memory limits [ai_diffusion/model/jobs.py:192-196]().
- **Selection tracking**: `selection` property and related methods for UI preview [ai_diffusion/model/jobs.py:223-247]().
- **Memory management**: `prune()` removes oldest jobs when `_memory_usage` exceeds `settings.history_size` [ai_diffusion/model/jobs.py:269-281]().

Sources: [ai_diffusion/model/jobs.py:142-292](), [ai_diffusion/model/jobs.py:120-141](), [ai_diffusion/model/jobs.py:52-118]()

## Job State Transitions

**State Lifecycle**
```mermaid
stateDiagram-v2
    [*] --> Queued: Job created<br/>JobQueue.add()
    
    Queued --> Executing: Server processes job<br/>notify_started()
    
    Executing --> Finished: Job completes successfully<br/>notify_finished()
    Executing --> Cancelled: User cancels or server error<br/>notify_cancelled()
    
    Finished --> [*]: Job remains in queue<br/>(pruned based on memory)
    Cancelled --> [*]: Job removed or kept<br/>(depends on kind)
    
    note right of Queued
        JobState.queued = 0
        id is None (not yet sent)
    end note
    
    note right of Executing
        JobState.executing = 1
        id assigned by server
        progress tracked (0.0-1.0)
    end note
    
    note right of Finished
        JobState.finished = 2
        results populated
        kept for history
    end note
    
    note right of Cancelled
        JobState.cancelled = 3
        no results
        may be removed
    end note
```

State transitions are triggered by:
- **Queued → Executing**: First server message (`ClientEvent.queued` or `ClientEvent.progress`) handled in `DocumentModel.handle_message()` [ai_diffusion/model/model.py:613-631]().
- **Executing → Finished**: `ClientEvent.finished` with results [ai_diffusion/model/model.py:654-670]().
- **Executing → Cancelled**: `ClientEvent.interrupted`, `ClientEvent.error`, or user cancellation [ai_diffusion/model/model.py:633-652]().

**Enqueueing Process**
```mermaid
sequenceDiagram
    participant Model as DocumentModel
    participant JobQueue
    participant Connection
    participant Server
    
    Note over Model: User initiates generation
    Model->>Model: _prepare_workflow()<br/>create WorkflowInput
    Model->>Model: enqueue_jobs(input, kind, params, count)
    
    loop For each batch item
        Model->>JobQueue: add(kind, params)
        JobQueue->>JobQueue: Create Job(None, kind, params)
        JobQueue->>JobQueue: _entries.append(job)
        JobQueue-->>Model: Return job
        
        Model->>Model: _enqueue_job(job, input)
        Model->>Connection: await client.enqueue(input)
        Connection->>Server: POST workflow JSON
        Server-->>Connection: Return job_id
        Connection-->>Model: Return job_id
        Model->>Model: job.id = job_id
    end
    
    JobQueue->>JobQueue: count_changed.emit()
```

The `enqueue_jobs()` method creates multiple jobs when `batch_count > 1`, each with a different seed [ai_diffusion/model/model.py:293-317](). The `_enqueue_job()` method sends the workflow to the server via the `Connection` and assigns the returned `job_id` to the job [ai_diffusion/model/model.py:327-331]().

Sources: [ai_diffusion/model/jobs.py:21-26](), [ai_diffusion/model/model.py:293-331](), [ai_diffusion/model/model.py:613-670]()

## Progress Tracking

The `DocumentModel` tracks job progress via server messages and updates its `progress` and `progress_kind` properties.

**Progress Message Flow**
```mermaid
sequenceDiagram
    participant Server
    participant Client
    participant Model as DocumentModel
    participant UI
    
    Note over Server: Job starts processing
    Server->>Client: ClientMessage(ClientEvent.queued)
    Client->>Model: handle_message(message)
    Model->>JobQueue: notify_started(job)
    Model->>Model: progress = -1
    Model->>UI: progress_changed.emit(-1)
    Note over UI: Shows "queued" indicator
    
    loop During generation
        Server->>Client: ClientMessage(ClientEvent.progress, progress=0.X)
        Client->>Model: handle_message(message)
        Model->>Model: progress_kind = ProgressKind.generation
        Model->>Model: progress = message.progress
        Model->>UI: progress_changed.emit(progress)
        Note over UI: Updates progress bar (0.0-1.0)
    end
    
    opt Cloud client uploading
        Server->>Client: ClientMessage(ClientEvent.upload, progress=0.X)
        Client->>Model: handle_message(message)
        Model->>Model: progress_kind = ProgressKind.upload
        Model->>Model: progress = message.progress
        Model->>UI: progress_changed.emit(progress)
        Note over UI: Shows upload progress
    end
    
    Server->>Client: ClientMessage(ClientEvent.finished, images)
    Client->>Model: handle_message(message)
    Model->>Model: progress = 1.0
    Model->>UI: progress_changed.emit(1.0)
```

Progress tracking in `DocumentModel.handle_message()`:
- `ClientEvent.queued`: Sets `progress = -1` (indeterminate/queued state) [ai_diffusion/model/model.py:614]().
- `ClientEvent.progress`: Updates `progress` (0.0 to 1.0) with `progress_kind = ProgressKind.generation` [ai_diffusion/model/model.py:623-625]().
- `ClientEvent.upload`: Updates `progress` with `progress_kind = ProgressKind.upload` (cloud only) [ai_diffusion/model/model.py:627-629]().
- `ClientEvent.finished`: Sets `progress = 1.0` [ai_diffusion/model/model.py:666]().

Sources: [ai_diffusion/model/model.py:613-670](), [ai_diffusion/model/model.py:91-94]()

## Result Handling

When a job finishes, `DocumentModel.handle_message()` processes the result:

**Result Storage and Memory Management**
```mermaid
graph TD
    Finished["ClientEvent.finished"] --> SetResults["JobQueue.set_results(job, images)"]
    SetResults --> StoreImages["job.results = images"]
    SetResults --> UpdateMemory["_memory_usage += size"]
    SetResults --> Prune["prune(keep=job)"]
    
    Prune --> CheckLimit{"_memory_usage ><br/>settings.history_size?"}
    CheckLimit --> |"Over limit"| RemoveOldest["Remove oldest job<br/>from _entries[0]"]
    RemoveOldest --> UpdateMemory2["_memory_usage -= size"]
    RemoveOldest --> CheckLimit
    CheckLimit --> |"Under limit"| Done["Done"]
    
    Done --> NotifyFinished["notify_finished(job)"]
    NotifyFinished --> JobFinishedSignal["job_finished.emit(job)"]
    
    JobFinishedSignal --> CheckJobKind{"job.kind in<br/>[diffusion, animation]?"}
    CheckJobKind --> |"Yes"| KeepInQueue["Keep in queue for history"]
    CheckJobKind --> |"No"| RemoveJob["remove(job)"]
```

`JobQueue.set_results()` stores images and manages memory:
1. Assigns `results` to the job [ai_diffusion/model/jobs.py:193]().
2. Updates `_memory_usage` (in MB) [ai_diffusion/model/jobs.py:195]().
3. Calls `prune()` to remove oldest jobs if over `settings.history_size` [ai_diffusion/model/jobs.py:196]().
4. Only diffusion and animation jobs are kept for history; others are removed immediately [ai_diffusion/model/jobs.py:209-210]().

**Automatic Result Handling**
```mermaid
graph TD
    Finished["Job finished"] --> CheckKind{"job.kind?"}
    
    CheckKind --> |"control_layer"| AddControl["add_control_layer(job)"]
    CheckKind --> |"upscaling"| AddUpscale["add_upscale_layer(job)"]
    CheckKind --> |"diffusion/animation"| CheckAction{"settings.generation_<br/>finished_action?"}
    
    CheckAction --> |"preview"| ShowPreview["jobs.select(job.id, 0)"]
    ShowPreview --> UpdatePreview["update_preview()<br/>show_preview()"]
    
    CheckAction --> |"apply"| ApplyResult["apply_generated_result(job.id, 0)"]
    ApplyResult --> ApplyToDoc["apply_result()<br/>Create layers in document"]
    
    AddControl --> SetLayerId["control.layer_id = layer.id"]
    AddUpscale --> CreateLayer["Create '[Upscale]' layer"]
```

The `_finish_job()` method in `DocumentModel` handles job completion:
- Sets `job.state = JobState.finished` via `JobQueue.notify_finished()` [ai_diffusion/model/jobs.py:204]().
- For diffusion/animation jobs, either previews or applies based on `settings.generation_finished_action` [ai_diffusion/model/model.py:661-665]().
- For control layer jobs, creates the control layer and stores its ID [ai_diffusion/model/model.py:680-683]().
- For upscaling jobs, creates the upscaled layer [ai_diffusion/model/model.py:685-687]().

Sources: [ai_diffusion/model/jobs.py:192-211](), [ai_diffusion/model/model.py:654-687]()

## Queue Management Operations

**Cancellation**
```mermaid
graph TD
    Cancel["DocumentModel.cancel(active, queued)"] --> CheckQueued{"queued=True?"}
    CheckQueued --> |"Yes"| GetQueued["Get queued jobs<br/>clear_queued()"]
    GetQueued --> RemoveJobs["JobQueue.remove(job)<br/>for each queued job"]
    GetQueued --> CancelServer["connection.cancel(job_ids)"]
    
    CheckQueued --> |"No"| CheckActive{"active=True?"}
    CheckActive --> |"Yes"| CheckExecuting{"jobs.any_executing()?"}
    CheckExecuting --> |"Yes"| Interrupt["connection.interrupt()"]
```

The `DocumentModel.cancel()` method handles cancellation [ai_diffusion/model/model.py:589-600]():
- `queued=True`: Removes queued jobs from the queue and cancels them on the server.
- `active=True`: Interrupts the currently executing job via the connection.

**Queue Modes**
```mermaid
graph TD
    Enqueue["enqueue_jobs()"] --> CheckMode{"queue_mode?"}
    
    CheckMode --> |"QueueMode.replace"| ClearQueue["clear_queued()<br/>Cancel all queued jobs"]
    ClearQueue --> AddBack["Add jobs to back<br/>(QueueMode.back)"]
    
    CheckMode --> |"QueueMode.front"| AddFront["Add jobs to front<br/>_enqueue_job(front=True)"]
    
    CheckMode --> |"QueueMode.back"| AddBack
```

The `QueueMode` enum controls where new jobs are added [ai_diffusion/model/model.py:77-80]():
- `back`: Jobs added to the end of the queue (default).
- `front`: Jobs added to the front, processed before existing jobs [ai_diffusion/model/model.py:321]().
- `replace`: Clears all queued jobs before adding new ones [ai_diffusion/model/model.py:302]().

Sources: [ai_diffusion/model/model.py:589-600](), [ai_diffusion/model/model.py:293-325](), [ai_diffusion/model/model.py:77-80]()

## Persistence and History

`ModelSync` handles persisting the job queue and history to document annotations.

**ModelSync Structure**
```mermaid
classDiagram
    class ModelSync {
        -_model: DocumentModel
        -_history: list[_HistoryResult]
        -_memory_used: dict[int, int]
        -_slot_index: int
        +_save()
        +_load(model, state_bytes)
        +_save_results(job)
    }
    
    class _HistoryResult {
        +id: str
        +slot: int
        +offsets: list[int]
        +params: JobParams
        +kind: JobKind
        +in_use: dict[int, bool]
    }
    
    ModelSync o-- _HistoryResult
```

- **Storage**: State is saved to `ui.json` annotation slot [ai_diffusion/persistence.py:164]().
- **History Results**: Individual generation results are stored in WebP format across multiple annotation slots [ai_diffusion/persistence.py:101-114]().
- **Restoration**: On initialization, `ModelSync` reads `ui.json` and reconstructs the `JobQueue` history [ai_diffusion/persistence.py:166-218]().
- **Recently Used**: `RecentlyUsedSync` tracks settings like `style`, `batch_count`, and `inpaint_mode` across documents via global settings [ai_diffusion/persistence.py:34-49]().

Sources: [ai_diffusion/persistence.py:117-165](), [ai_diffusion/persistence.py:166-218](), [ai_diffusion/persistence.py:34-49]()

## Error Handling

Errors during job execution are categorized and reported through the `DocumentModel.error` property.

**ErrorKind Taxonomy**
| Kind | Description |
| :--- | :--- |
| `none` | No active error state. |
| `plugin_error` | Internal plugin failure. |
| `server_error` | Error returned by ComfyUI or backend. |
| `insufficient_funds` | Cloud service credit exhaustion. |
| `warning` | Non-fatal execution warning. |
| `incompatible_lora` | Architecture mismatch for LoRA. |
| `validation_warning` | Workflow parameter validation failed. |

Errors are reported via `report_error()` which updates the observable property [ai_diffusion/model/model.py:200](). UI components like `ErrorBox` bind to this property to display messages to the user [ai_diffusion/ui/widget.py:56]().

Sources: [ai_diffusion/model/model.py:96-125](), [ai_diffusion/model/model.py:200-207]()

---

# Page: Image Processing and Layer Operations

# Image Processing and Layer Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [ai_diffusion/image.py](ai_diffusion/image.py)
- [ai_diffusion/layer.py](ai_diffusion/layer.py)
- [ai_diffusion/pose.py](ai_diffusion/pose.py)
- [scripts/design.py](scripts/design.py)
- [scripts/typeshed/krita.pyi](scripts/typeshed/krita.pyi)
- [tests/mock/krita.py](tests/mock/krita.py)
- [tests/test_document.py](tests/test_document.py)
- [tests/test_image.py](tests/test_image.py)
- [tests/test_layer.py](tests/test_layer.py)
- [tests/test_pose.py](tests/test_pose.py)
- [tests/test_workflow.py](tests/test_workflow.py)

</details>



This document covers the low-level image processing and layer manipulation systems that form the foundation for AI generation workflows. It details the `Image` and `Mask` classes, the `Layer` abstraction over Krita's layer system, and the `Document` interface for reading and writing pixel data.

---

## Core Data Structures

The plugin uses several fundamental geometric and image data types to represent image areas, pixel data, and layer information.

### Geometric Primitives

```mermaid
classDiagram
    class Extent {
        +int width
        +int height
        +longest_side int
        +shortest_side int
        +pixel_count int
        +at_least(min_size) Extent
        +multiple_of(multiple) Extent
        +scale_keep_aspect(target) Extent
    }
    
    class Point {
        +int x
        +int y
        +clamp(bounds) Point
    }
    
    class Bounds {
        +int x
        +int y
        +int width
        +int height
        +extent Extent
        +offset tuple
        +is_zero bool
        +pad(padding, min_size, multiple, square)$ Bounds
        +clamp(extent)$ Bounds
        +restrict(within)$ Bounds
        +expand(include)$ Bounds
        +intersection(a, b)$ Bounds
        +relative_to(reference) Bounds
    }
    
    Bounds --> Extent : "has"
```

**Sources:** [ai_diffusion/image.py:39-271]()

The `Extent` class represents a width and height pair, providing utilities for aspect-ratio-aware scaling and ensuring dimensions are multiples of a specific number (often 8 or 64 as required by diffusion models) [ai_diffusion/image.py:39-113](). The `Point` class represents an x,y coordinate [ai_diffusion/image.py:115-142](). The `Bounds` class combines offset and extent to represent a rectangular region, with extensive static methods for bounds manipulation, padding, and clamping [ai_diffusion/image.py:144-271]().

### Image and Mask Classes

```mermaid
classDiagram
    class Image {
        -QImage _qimage
        +width int
        +height int
        +extent Extent
        +is_rgba bool
        +is_mask bool
        +load(filepath)$ Image
        +create(extent, fill)$ Image
        +from_packed_bytes(data, extent, channels)$ Image
        +from_base64(data)$ Image
        +from_pil(pil_image)$ Image
        +scale(img, target)$ Image
        +crop(img, bounds)$ Image
        +pixel(x, y) tuple
        +to_bytes(format) QByteArray
        +to_base64(format) str
        +to_array() ndarray
        +write(buffer, format, quality)
        +draw_image(image, offset, keep_alpha)
        +make_opaque(background)
        +invert()
    }
    
    class Mask {
        +Bounds bounds
        -Image _image
        +load(filepath)$ Mask
        +from_image(image, bounds)$ Mask
        +to_image(extent) Image
        +to_qimage() QImage
        +erode(pixels) Mask
        +dilate(pixels) Mask
        +blur(pixels) Mask
        +feather(pixels) Mask
        +floor(threshold) Mask
        +ceil(threshold) Mask
    }
    
    class ImageCollection {
        -list~Image~ _images
        +size int
        +add(image)
        +remove(index) Image
        +each(fn)
        +to_bytes() QByteArray
        +from_bytes(data, offsets)$ ImageCollection
    }
    
    Image --> Extent : "has"
    Mask --> Bounds : "has"
    Mask --> Image : "wraps"
    ImageCollection --> Image : "contains"
```

**Sources:** [ai_diffusion/image.py:287-573](), [ai_diffusion/image.py:575-748](), [ai_diffusion/image.py:766-841]()

The `Image` class wraps Qt's `QImage` to provide a consistent interface for RGBA images and grayscale masks [ai_diffusion/image.py:287-573](). The `Mask` class represents an alpha channel mask with associated bounds, providing morphological operations like erosion, dilation, and blurring using `QPainter` and `QImage` effects [ai_diffusion/image.py:575-748](). The `ImageCollection` class manages multiple images with efficient serialization, storing images as WebP in a single byte array with an offset table for random access [ai_diffusion/image.py:766-841]().

---

## Image Operations

### Image Format Conversions

The `Image` class handles conversion between different pixel formats internally to bridge Krita, Numpy, and AI backends:

```mermaid
graph TD
    "InputSources" --> "FromFile[Image.load()]"
    "InputSources" --> "FromBase64[Image.from_base64()]"
    "InputSources" --> "FromPIL[Image.from_pil()]"
    "InputSources" --> "FromBytes[Image.from_packed_bytes()]"
    
    "FromFile" --> "QImage[QImage internal]"
    "FromBase64" --> "QImage"
    "FromPIL" --> "QImage"
    "FromBytes" --> "QImage"
    
    "QImage" --> "Krita[to_krita_format(): ARGB32]"
    "QImage" --> "Numpy[to_numpy_format(): RGBA8888]"
    
    "Krita" --> "KritaOps[Krita API: setPixelData()]"
    "Numpy" --> "NumpyOps[numpy operations: to_array()]"
    
    "QImage" --> "OutputFormats"
    "OutputFormats" --> "ToFile[save()]"
    "OutputFormats" --> "ToBytes[to_bytes()]"
    "OutputFormats" --> "ToBase64[to_base64()]"
```

**Sources:** [ai_diffusion/image.py:521-573]()

The internal `QImage` can be in different formats. The `to_krita_format()` method ensures `Format_ARGB32` for Krita API compatibility [ai_diffusion/image.py:542-545](), while `to_numpy_format()` ensures `Format_RGBA8888` for numpy operations [ai_diffusion/image.py:547-550]().

### Scaling and Transformation

```mermaid
graph LR
    "Original[Original Image Extent(w, h)]" --> "Scale[Image.scale()]"
    "Original" --> "ScaleFit[Image.scale_to_fit()]"
    "Original" --> "Crop[Image.crop()]"
    
    "Scale" --> "Target[target: Extent SmoothTransformation]"
    "ScaleFit" --> "Fit[keeps aspect ratio fits within target]"
    "Crop" --> "Bounds[bounds: Bounds extract region]"
    
    "Target" --> "Scaled[Scaled Image]"
    "Fit" --> "Scaled"
    "Bounds" --> "Cropped[Cropped Image]"
```

**Sources:** [ai_diffusion/image.py:376-411]()

Scaling uses Qt's `SmoothTransformation` for high-quality results [ai_diffusion/image.py:382](). The `scale_to_fit()` variant preserves aspect ratio by calculating the appropriate scale factor based on the target extent [ai_diffusion/image.py:394-400](). Cropping extracts a rectangular region specified by `Bounds` using `QImage.copy()` [ai_diffusion/image.py:402-411]().

---

## Layer Abstraction System

The plugin provides a comprehensive abstraction over Krita's layer system to enable consistent layer manipulation across different layer types.

### Layer Types and Hierarchy

```mermaid
classDiagram
    class LayerType {
        <<enumeration>>
        paint
        group
        vector
        filter
        fill
        file
        clone
        transparency
        selection
        filtermask
        transform
        colorize
        is_mask bool
        is_image bool
    }
    
    class Layer {
        +krita.Node node
        +QUuid id
        +str id_string
        +str name
        +LayerType type
        +Bounds bounds
        +bool is_visible
        +bool is_locked
        +Layer parent_layer
        +list~Layer~ child_layers
        +bool was_removed
        +write_pixels(image, bounds)
        +get_pixels(bounds) Image
        +get_mask(bounds) Mask
        +hide()
        +show()
        +move_to_top()
    }
    
    class LayerManager {
        -krita.Document _doc
        +Layer root
        +Layer active
        +list~Layer~ images
        +list~Layer~ masks
        +create(name, image, bounds, parent, above) Layer
        +create_group(name, parent, above) Layer
        +create_mask(name, mask, bounds, parent) Layer
        +update_layer_image(layer, image, bounds, keep_alpha) Layer
        +find(id) Layer | None
        +update()
    }
    
    Layer --> LayerType : "has"
    LayerManager --> Layer : "manages"
    LayerManager --> Layer : "active"
    Layer --> Layer : "parent/children"
```

**Sources:** [ai_diffusion/layer.py:17-152](), [ai_diffusion/layer.py:215-304]()

The `Layer` class wraps Krita's `Node` objects, providing a type-safe interface with UUID-based identification [ai_diffusion/layer.py:58-214](). The `LayerType` enum classifies Krita nodes into image-containing or mask-containing categories [ai_diffusion/layer.py:32-55](). The `LayerManager` provides factory methods for creating different layer types and utilities for finding layers by ID [ai_diffusion/layer.py:215-304]().

### Polling-based Update Mechanism

Krita's Python API does not provide signals for all document changes (like layer removal or structural moves). `LayerManager` implements a polling-based system.

```mermaid
sequenceDiagram
    participant Timer as "QTimer (20ms)"
    participant LM as "LayerManager"
    participant Krita as "krita.Document"
    
    Timer->>LM: update()
    LM->>Krita: rootNode().childNodes()
    LM->>LM: Flatten node tree
    LM->>LM: Compare with cached _layers
    LM-->>LM: Detect Added/Removed/Moved
    alt Structural Change
        LM->>LM: Emit changed signal
    end
    LM->>Krita: activeNode()
    alt Active Changed
        LM->>LM: Emit active_changed signal
    end
```

**Sources:** [ai_diffusion/layer.py:306-397]()

The `update()` method is called periodically via a `QTimer` [ai_diffusion/layer.py:222-223](). It traverses the Krita node tree to detect additions, removals, and parent-child changes, emitting signals like `changed`, `removed`, and `parent_changed` accordingly [ai_diffusion/layer.py:306-397]().

---

## Document Interface

The `KritaDocument` class provides an abstraction for accessing canvas data and managing document-level operations.

### Selection and Geometry

```mermaid
graph TD
    "Selection[krita.Selection]" --> "Check{Selection covers entire document?}"
    
    "Check" -->|No| "Duplicate[selection.duplicate()]"
    
    "Duplicate" --> "Modifiers[Apply SelectionModifiers]"
    
    "Modifiers" --> "Feather[feather_px = max(feather_rel * size, feather_min_px)]"
    
    "Feather" --> "PadBounds[Bounds.pad(pad_px, min_size, multiple, square)]"
    
    "PadBounds" --> "Extract[selection.pixelData(bounds)]"
    
    "Extract" --> "CreateMask[Mask(bounds, data)]"
```

**Sources:** [ai_diffusion/document.py:198-224]()

The `create_mask_from_selection()` method converts Krita's active selection into a `Mask` object. It applies `SelectionModifiers` for padding and size constraints, ensuring the resulting bounds are suitable for diffusion models [ai_diffusion/document.py:198-224]().

### Pixel Operations and Image Transfer

```mermaid
sequenceDiagram
    participant Client as "Caller"
    participant Layer as "Layer"
    participant KritaNode as "krita.Node"
    
    Client->>Layer: write_pixels(image, bounds)
    Layer->>Layer: to_krita_format() (ARGB32)
    alt keep_alpha is True
        Layer->>Layer: get_pixels() + draw_image(blend=keep)
    end
    Layer->>KritaNode: setPixelData(img.data, bounds)
    Layer->>Layer: show() / refresh()
```

**Sources:** [ai_diffusion/layer.py:162-187]()

The `write_pixels()` method handles the transfer of `Image` data back into a Krita `Node`. It converts the image to the required `ARGB32` format and can optionally preserve the existing alpha channel of the layer during the write [ai_diffusion/layer.py:162-187]().

### DummyImage for Workflow Preparation

The `DummyImage` class is a placeholder used during workflow dry-runs to avoid expensive pixel processing when only metadata or graph validation is needed.

**Sources:** [ai_diffusion/image.py:750-764]()

`DummyImage` inherits the `Image` interface but returns a minimal 1x1 transparent PNG when written to bytes, allowing for cost estimation without full image processing [ai_diffusion/image.py:750-764]().

---

# Page: Persistence and Synchronization

# Persistence and Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/persistence.py](ai_diffusion/persistence.py)
- [ai_diffusion/ui/custom_workflow.py](ai_diffusion/ui/custom_workflow.py)
- [ai_diffusion/ui/diffusion.py](ai_diffusion/ui/diffusion.py)
- [tests/test_custom_workflow.py](tests/test_custom_workflow.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_persistence.py](tests/test_persistence.py)

</details>



This document describes the system that saves and restores plugin state within Krita document files, enabling users to preserve their generation settings, job history, and results when closing and reopening documents. The persistence layer uses Krita's document annotation system to store data as key-value pairs embedded in the `.kra` file format.

---

## Overview and Architecture

The persistence system consists of three main components:

1.  **ModelSync**: Per-document synchronization of model state and job history.
2.  **RecentlyUsedSync**: Cross-document tracking of recently used settings to initialize new documents.
3.  **Annotation Storage**: Krita's native annotation system used for data persistence.

The system automatically saves state changes with debouncing to avoid excessive writes, stores result images efficiently using WebP format, and manages memory by pruning old results according to storage limits.

**Persistence Architecture**

```mermaid
graph TB
    subgraph "Plugin State Space"
        Model["DocumentModel class<br/>ai_diffusion/model/model.py"]
        Jobs["JobQueue class<br/>ai_diffusion/model/jobs.py"]
        Inpaint["Inpaint class<br/>ai_diffusion/model/model.py"]
        Regions["RootRegion class<br/>ai_diffusion/model/region.py"]
    end
    
    subgraph "Persistence Logic"
        ModelSync["ModelSync class<br/>ai_diffusion/persistence.py"]
        RecentlyUsed["RecentlyUsedSync class<br/>ai_diffusion/persistence.py"]
        Serialize["_serialize() / _deserialize()<br/>ai_diffusion/persistence.py"]
    end
    
    subgraph "Krita Document Space"
        KDoc["KritaDocument class<br/>ai_diffusion/document.py"]
        UIJson["Annotation: 'ui.json'<br/>(JSON State)"]
        Results["Annotation: 'result{N}.webp'<br/>(Binary Images)"]
    end

    Model --"modified signals"--> ModelSync
    Jobs --"job_finished signal"--> ModelSync
    ModelSync --"calls"--> Serialize
    Serialize --"writes to"--> UIJson
    ModelSync --"calls annotate()"--> KDoc
    KDoc --"stores in .kra"--> UIJson
    KDoc --"stores in .kra"--> Results
    RecentlyUsed --"tracks"--> Model
    RecentlyUsed --"saves to"--> Settings["settings.json"]

    style ModelSync fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [ai_diffusion/persistence.py:117-135](), [ai_diffusion/model/model.py:101-140](), [ai_diffusion/document.py:113-130]()

---

## RecentlyUsedSync: Cross-Document Defaults

The `RecentlyUsedSync` class [ai_diffusion/persistence.py:34-49]() stores the most recently used parameters for various settings across all models. This ensures that new documents created from scratch inherit the user's preferred generation context rather than resetting to hardcoded defaults.

### Tracked Parameters

The class stores the following settings in `settings.document_defaults` [ai_diffusion/persistence.py:96-97]():

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `style` | str | Filename of the last used style preset [ai_diffusion/persistence.py:40]() |
| `batch_count` | int | Number of images to generate per job [ai_diffusion/persistence.py:41]() |
| `translation_enabled` | bool | Global toggle for prompt translation [ai_diffusion/persistence.py:42]() |
| `inpaint_mode` | str | `InpaintMode` name (e.g., "automatic") [ai_diffusion/persistence.py:43]() |
| `inpaint_fill` | str | `FillMode` name (e.g., "neutral") [ai_diffusion/persistence.py:44]() |
| `upscale_model` | str | Last used upscale model identifier [ai_diffusion/persistence.py:48]() |

### Initialization Flow

When `RecentlyUsedSync.track(model)` is called [ai_diffusion/persistence.py:58-82]():
1.  It checks if the document already has a `ui.json` annotation using `_find_annotation` [ai_diffusion/persistence.py:60]().
2.  If not, it applies the stored defaults to the `DocumentModel` instance properties [ai_diffusion/persistence.py:61-70]().
3.  It connects to various property change signals (e.g., `style_changed`, `inpaint.mode_changed`) to update the global defaults via a setter wrapper [ai_diffusion/persistence.py:74-82]().

**Sources:** [ai_diffusion/persistence.py:34-98]()

---

## ModelSync: Per-Document State Persistence

`ModelSync` [ai_diffusion/persistence.py:117-135]() is responsible for the bidirectional synchronization between the `DocumentModel` and Krita's document annotations.

### Storage Layout

Data is partitioned into multiple annotations to keep the primary state file small and manageable:

*   **`ui.json`**: The primary slot containing serialized `DocumentModel` properties, sub-workspace states (Inpaint, Upscale, Live, Animation, Custom), region configurations, and job history metadata [ai_diffusion/persistence.py:144-164]().
*   **`result{slot}.webp`**: Binary WebP data containing the actual generated images for a specific job [ai_diffusion/persistence.py:240-259]().
*   **`document_id`**: A UUID string used to identify the document instance [ai_diffusion/document.py:123-130]().

### Serialization and Custom Workflows

`ModelSync` uses `_serialize()` and `_deserialize()` [ai_diffusion/persistence.py:300-319]() to bridge the gap between Python objects and JSON. It includes specialized handling for the custom workflow workspace:

*   **`_serialize_custom`**: Serializes `CustomWorkspace` parameters, ensuring complex types like `QUuid` (used for layer references) are converted to strings [ai_diffusion/persistence.py:330-344]().
*   **`_deserialize_custom`**: Restores custom workflow parameters and links them back to the UI widgets [ai_diffusion/persistence.py:346-357]().

**Synchronization Data Flow**

```mermaid
graph LR
    subgraph "Code Entity Space"
        M_Prop["DocumentModel properties"]
        M_Inp["InpaintContext state"]
        M_Reg["RootRegion hierarchy"]
        M_Custom["CustomWorkspace params"]
    end

    subgraph "Persistence Entities"
        MS_Save["ModelSync._save_later()"]
        MS_DSave["ModelSync._delayed_save()"]
        MS_Ser["_serialize() / _serialize_custom()"]
    end

    subgraph "Krita API Space"
        K_Ann["Krita.Document.annotate()"]
    end

    M_Prop --"property_changed"--> MS_Save
    M_Inp --"property_changed"--> MS_Save
    M_Reg --"modified"--> MS_Save
    M_Custom --"value_changed"--> MS_Save
    MS_Save --"schedules"--> MS_DSave
    MS_DSave --"calls"--> MS_Ser
    MS_Ser --"JSON bytes"--> K_Ann

    style MS_DSave fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [ai_diffusion/persistence.py:144-164](), [ai_diffusion/persistence.py:277-285](), [ai_diffusion/persistence.py:330-357]()

---

## Job History and Result Management

Job results are persisted to allow users to browse previous generations after restarting Krita.

### History Serialization

Each job in the history is represented by a `_HistoryResult` dataclass [ai_diffusion/persistence.py:101-108]():
*   `id`: The unique job ID.
*   `slot`: The index of the `result{slot}.webp` annotation where images are stored.
*   `offsets`: A list of byte offsets for individual images within the concatenated WebP data [ai_diffusion/persistence.py:104]().
*   `params`: A `JobParams` object containing the prompt, seed, and settings used.

### Image Persistence and Pruning

When a job completes, `ModelSync._save_results()` is triggered via the `job_finished` signal [ai_diffusion/persistence.py:214]().
1.  **Compression**: Images are converted to WebP format using `ImageCollection.to_bytes()` [ai_diffusion/image.py:641-667]().
2.  **Storage**: The binary data is written to a new annotation slot using `document.annotate()` [ai_diffusion/persistence.py:254]().
3.  **Memory Tracking**: `ModelSync` tracks `_memory_used` for each slot to enforce storage limits [ai_diffusion/persistence.py:257]().
4.  **Pruning**: `ModelSync._prune()` removes the oldest history entries and their associated annotations if the total size exceeds `settings.history_storage` [ai_diffusion/persistence.py:291-297]().

**Sources:** [ai_diffusion/persistence.py:234-259](), [ai_diffusion/persistence.py:291-297](), [ai_diffusion/image.py:641-667]()

---

## Change Tracking and Debouncing

To prevent performance degradation during frequent UI updates, `ModelSync` implements a debounced save mechanism.

*   **`_save_later()`**: Updates a `_last_change` timestamp and ensures an async task is scheduled if not already running [ai_diffusion/persistence.py:277-280]().
*   **`_delayed_save()`**: An asynchronous loop that waits for 1 second of inactivity (where `time() - self._last_change >= 1.0`) before executing the actual `_save()` call [ai_diffusion/persistence.py:282-285]().

This ensures that actions like dragging a strength slider or typing in a prompt box do not trigger dozens of expensive document annotation writes per second.

**Sources:** [ai_diffusion/persistence.py:277-285]()

---

## Document Identification and Cloning

The system must distinguish between different documents and copies of the same document to avoid state corruption.

1.  **Unique ID**: Upon first creation, `KritaDocument` generates a UUID and stores it in the `document_id` annotation [ai_diffusion/document.py:123-130]().
2.  **Instance Cache**: `KritaDocument` maintains a `WeakValueDictionary` of instances indexed by this ID to ensure only one `KritaDocument` object exists per physical file [ai_diffusion/document.py:118]().
3.  **Clone Detection**: In `KritaDocument.active()`, the plugin checks if the active Krita document's ID is already associated with another open document [ai_diffusion/document.py:155-160](). If a duplicate ID is found (indicating the user used "Save As" or "Duplicate"), a new ID is generated to prevent state collisions between the two files.

**Sources:** [ai_diffusion/document.py:113-166]()

---

# Page: User Interface System

# User Interface System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/document.py](ai_diffusion/document.py)
- [ai_diffusion/persistence.py](ai_diffusion/persistence.py)
- [ai_diffusion/ui/animation.py](ai_diffusion/ui/animation.py)
- [ai_diffusion/ui/control.py](ai_diffusion/ui/control.py)
- [ai_diffusion/ui/custom_workflow.py](ai_diffusion/ui/custom_workflow.py)
- [ai_diffusion/ui/diffusion.py](ai_diffusion/ui/diffusion.py)
- [ai_diffusion/ui/generation.py](ai_diffusion/ui/generation.py)
- [ai_diffusion/ui/live.py](ai_diffusion/ui/live.py)
- [ai_diffusion/ui/region.py](ai_diffusion/ui/region.py)
- [ai_diffusion/ui/upscale.py](ai_diffusion/ui/upscale.py)
- [ai_diffusion/ui/widget.py](ai_diffusion/ui/widget.py)
- [tests/test_custom_workflow.py](tests/test_custom_workflow.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_persistence.py](tests/test_persistence.py)

</details>



## Purpose and Scope

This document describes the user interface architecture of the Krita AI Diffusion plugin, covering the main docker widget, workspace-based panel switching system, property binding mechanisms, and common UI components. The UI is built using PyQt5 and integrates deeply with Krita's document system through the `DocumentModel` abstraction.

For workspace-specific UI implementations (generation, upscale, live, animation), see [Generation Workspaces](#5.2). For custom workflow UI, see [Custom Workflow UI](#5.3). For settings dialogs, see [Settings and Configuration UI](#5.4). For style and region management UI, see [Style Management UI](#5.5) and [Regions and Control UI](#5.6). For the Model layer that the UI observes and controls, see [Document and Model System](#4).

**Sources**: [ai_diffusion/ui/diffusion.py:1-354](), [ai_diffusion/model/model.py:1-550]()

## UI Architecture Overview

The plugin's UI is organized around a single main docker widget (`ImageDiffusionWidget`) that displays different workspace panels based on the current `Workspace` enum value [ai_diffusion/model/model.py:62-68](). Each document has its own `DocumentModel` instance, and the UI observes model properties through Qt's signal/slot mechanism and a custom property binding system implemented via the `bind()` function and `Binding` class [ai_diffusion/model/properties.py:1-120]().

### UI Component Hierarchy with Code Entities

```mermaid
graph TB
    subgraph "Krita Integration"
        DockWidget["krita.DockWidget"]
        KritaDocument["KritaDocument"]
    end
    
    subgraph "ImageDiffusionWidget (QStackedWidget)"
        IDW["ImageDiffusionWidget<br/>ai_diffusion/ui/diffusion.py"]
        Welcome["WelcomeWidget"]
        Gen["GenerationWidget"]
        Upscale["UpscaleWidget"]
        Live["LiveWidget"]
        Anim["AnimationWidget"]
        Custom["CustomWorkflowWidget"]
    end
    
    subgraph "Shared UI Components"
        StyleSelect["StyleSelectWidget"]
        Queue["QueueButton"]
        Generate["GenerateButton"]
        History["HistoryWidget"]
        Strength["StrengthWidget"]
        Prompt["TextPromptWidget"]
    end
    
    subgraph "Model Layer (per-document)"
        DModel["DocumentModel<br/>ai_diffusion/model/model.py"]
        JobQueue["JobQueue"]
        RootRegion["RootRegion"]
    end
    
    subgraph "Property Binding"
        BindFunc["bind(model, prop, widget, wprop)<br/>ai_diffusion/model/properties.py"]
        Binding["Binding"]
    end
    
    DockWidget --> IDW
    KritaDocument --> DModel
    
    IDW --> Welcome
    IDW --> Gen
    IDW --> Upscale
    IDW --> Live
    IDW --> Anim
    IDW --> Custom
    
    Gen --> StyleSelect
    Gen --> Queue
    Gen --> Generate
    Gen --> History
    Gen --> Strength
    Gen --> Prompt
    
    DModel --> JobQueue
    DModel --> RootRegion
    
    DModel -.->|"workspace_changed"| IDW
    DModel -.->|"property signals"| BindFunc
    BindFunc --> Gen
    
    Gen -.->|"user actions"| DModel
```

**Sources**: [ai_diffusion/ui/diffusion.py:268-354](), [ai_diffusion/model/model.py:125-250](), [ai_diffusion/model/properties.py:1-120]()

## ImageDiffusionWidget: Main Docker

The `ImageDiffusionWidget` is the root UI component, inheriting from Krita's `DockWidget` [ai_diffusion/ui/diffusion.py:268](). It uses a `QStackedWidget` to switch between different workspace panels and a welcome screen that displays connection status.

### Widget Structure and Instantiation

The `ImageDiffusionWidget.__init__()` instantiates all workspace widgets once at creation [ai_diffusion/ui/diffusion.py:268-315](). The `update_model()` method switches between them based on the active model's `workspace` property and connection state. Widget references are stored as instance variables (`_generation`, `_upscaling`, etc.).

**Sources**: [ai_diffusion/ui/diffusion.py:288-315](), [ai_diffusion/model/model.py:125-140]()

### Workspace Switching Logic

The `ImageDiffusionWidget.update_model()` method implements workspace switching:

| Condition | Displayed Widget | Implementation |
|-----------|------------------|----------------|
| No active document | `_welcome` | `root.active_model.document` is empty [ai_diffusion/ui/diffusion.py:328]() |
| Connection not ready | `_welcome` | `root.connection.state != connected` [ai_diffusion/ui/diffusion.py:330]() |
| `Workspace.generation` | `_generation` | Default workspace [ai_diffusion/model/model.py:63]() |
| `Workspace.upscaling` | `_upscaling` | Upscale workspace [ai_diffusion/model/model.py:64]() |
| `Workspace.live` | `_live` | Live preview workspace [ai_diffusion/model/model.py:65]() |
| `Workspace.animation` | `_animation` | Animation workspace [ai_diffusion/model/model.py:66]() |
| `Workspace.custom` | `_custom` | Custom workflow workspace [ai_diffusion/model/model.py:67]() |

**Sources**: [ai_diffusion/ui/diffusion.py:327-354](), [ai_diffusion/model/model.py:62-68]()

## Property Binding System

The UI uses a custom reactive binding system to synchronize model state with widget values. The `bind()` utility creates two-way connections between `DocumentModel` properties and Qt widget properties [ai_diffusion/model/properties.py:65-90]().

### Binding Mechanism with Code Entities

```mermaid
graph TB
    subgraph "Model (ai_diffusion/model/model.py)"
        Prop["Property(default, persist)"]
        Signal["property_changed = pyqtSignal()"]
    end
    
    subgraph "Binding Utility (ai_diffusion/model/properties.py)"
        Bind["bind(model, 'prop', widget, 'wprop')"]
        BindingObj["Binding class"]
        Disconnect["Binding.disconnect_all(connections)"]
    end
    
    subgraph "Widget (ai_diffusion/ui/widget.py)"
        QtWidget["QSlider / QSpinBox"]
        QtSignal["valueChanged signal"]
    end
    
    Prop --> Signal
    Bind --> BindingObj
    Signal -.->|"Update UI"| QtWidget
    QtSignal -.->|"Update Model"| Prop
    BindingObj --> Disconnect
```

### Common Binding Patterns

| Binding Function | Mode | Example Usage |
|------------------|------|---------------|
| `bind(model, prop, widget, wprop)` | Two-way | `bind(model, "strength", slider, "value")` [ai_diffusion/ui/generation.py:656]() |
| `bind_combo(model, prop, combo)` | Two-way | `bind_combo(model, "queue_mode", combo)` [ai_diffusion/ui/widget.py:199]() |
| `bind_toggle(model, prop, checkbox)` | Two-way | `bind_toggle(model, "fixed_seed", checkbox)` [ai_diffusion/ui/widget.py:197]() |

**Sources**: [ai_diffusion/model/properties.py:65-120](), [ai_diffusion/ui/widget.py:194-205]()

## Common UI Components

### QueueButton and QueuePopup
The `QueueButton` displays the current job queue status [ai_diffusion/ui/widget.py:250](). The `QueuePopup` provides controls for batch count, fixed seeds, resolution multiplier, and queue mode [ai_diffusion/ui/widget.py:87-247]().

### StyleSelectWidget
Provides a searchable dropdown for style presets with architecture compatibility icons (e.g., SD1.5, SDXL, Flux) [ai_diffusion/ui/widget.py:316-394]().

### TextPromptWidget
A specialized `QPlainTextEdit` for prompt entry [ai_diffusion/ui/widget.py:432](). It supports:
- **Autocomplete**: Integration with Danbooru/e621 tag databases [ai_diffusion/ui/autocomplete.py:1-50]().
- **Attention Editing**: Ctrl+Up/Down to adjust weight brackets `(word:1.1)` [ai_diffusion/text.py:72]().
- **LoRA Extraction**: Highlights and manages LoRA strings [ai_diffusion/text.py:75]().

### StrengthWidget
A synchronized slider and spinbox for controlling diffusion strength (denoising) [ai_diffusion/ui/widget.py:653](). It includes logic to snap values to specific sampler step percentages [ai_diffusion/ui/widget.py:628-651]().

**Sources**: [ai_diffusion/ui/widget.py:87-912](), [ai_diffusion/text.py:1-100]()

## Persistence and Model Synchronization

UI state is synchronized to the Krita document via `ModelSync` [ai_diffusion/persistence.py:117]().
- **Annotations**: State is serialized to JSON and stored in the `ui.json` annotation slot [ai_diffusion/persistence.py:128]().
- **Recently Used**: The `RecentlyUsedSync` class tracks global defaults for new documents (e.g., last used style, batch count) [ai_diffusion/persistence.py:34-98]().
- **History**: Generated results are stored in WebP format within annotation slots, with metadata preserved in the history list [ai_diffusion/persistence.py:101-115]().

**Sources**: [ai_diffusion/persistence.py:1-170]()

## Child Pages
- [Main Widget and Workspace Management](#5.1) — Details on `ImageDiffusionWidget` and workspace routing.
- [Generation Workspaces](#5.2) — UI for Generate, Inpaint, Live, and Animation.
- [Custom Workflow UI](#5.3) — Dynamic UI generation from ComfyUI graphs.
- [Settings and Configuration UI](#5.4) — Plugin and connection settings.
- [Style Management UI](#5.5) — Style presets and LoRA management.
- [Regions and Control UI](#5.6) — Regional prompting and ControlNet layers.
- [Text Processing and Autocomplete](#5.7) — Prompt input and tag completion.

---

# Page: Main Widget and Workspace Management

# Main Widget and Workspace Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/document.py](ai_diffusion/document.py)
- [ai_diffusion/persistence.py](ai_diffusion/persistence.py)
- [ai_diffusion/ui/animation.py](ai_diffusion/ui/animation.py)
- [ai_diffusion/ui/control.py](ai_diffusion/ui/control.py)
- [ai_diffusion/ui/custom_workflow.py](ai_diffusion/ui/custom_workflow.py)
- [ai_diffusion/ui/diffusion.py](ai_diffusion/ui/diffusion.py)
- [ai_diffusion/ui/generation.py](ai_diffusion/ui/generation.py)
- [ai_diffusion/ui/live.py](ai_diffusion/ui/live.py)
- [ai_diffusion/ui/region.py](ai_diffusion/ui/region.py)
- [ai_diffusion/ui/upscale.py](ai_diffusion/ui/upscale.py)
- [ai_diffusion/ui/widget.py](ai_diffusion/ui/widget.py)
- [tests/test_custom_workflow.py](tests/test_custom_workflow.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_persistence.py](tests/test_persistence.py)

</details>



## Purpose and Scope

This page documents the main user interface widget (`ImageDiffusionWidget`) and the workspace management system that controls which UI panel is displayed. It covers the workspace enumeration, panel switching logic, and the welcome/connection status screens. The system utilizes a `QStackedWidget` architecture to transition between different functional modes based on the plugin's connection state and the active document's configuration.

**Sources:** [ai_diffusion/ui/diffusion.py:268-327](), [ai_diffusion/model/model.py:62-62]()

---

## ImageDiffusionWidget Overview

`ImageDiffusionWidget` is the root UI component that serves as Krita's docker widget for the plugin. It extends `krita.DockWidget` and orchestrates all UI elements through a stack-based panel system. It is registered with Krita via the `DockWidgetFactory` during extension setup in `AIToolsExtension.setup`.

**Sources:** [ai_diffusion/ui/diffusion.py:268-270](), [ai_diffusion/extension.py:89-92]()

### Core Structure

The widget architecture separates the "Welcome/Status" phase from the "Active Generation" phase using a `QStackedWidget`.

**Widget Hierarchy Association**

```mermaid
graph TB
    subgraph "ImageDiffusionWidget [DockWidget]"
        FrameStack["QStackedWidget [_frame]"]
        
        subgraph "Welcome Layer"
            Welcome["WelcomeWidget [_welcome]"]
            AutoUpdate["AutoUpdateWidget"]
            News["NewsWidget"]
            ConnStatus["ConnectionWidget"]
        end
        
        subgraph "Workspace Layers"
            Generation["GenerationWidget [_generation]"]
            Upscale["UpscaleWidget [_upscaling]"]
            Live["LiveWidget [_live]"]
            Animation["AnimationWidget [_animation]"]
            Custom["CustomWorkflowWidget [_custom]"]
            CustomPH["CustomWorkflowPlaceholder [_custom_placeholder]"]
        end
    end
    
    RootModel["root.active_model"]
    RootConnection["root.connection"]
    
    FrameStack --> Welcome
    FrameStack --> Generation
    FrameStack --> Upscale
    FrameStack --> Live
    FrameStack --> Animation
    FrameStack --> Custom
    FrameStack --> CustomPH
    
    Welcome --> AutoUpdate
    Welcome --> News
    Welcome --> ConnStatus
    
    RootModel --> FrameStack
    RootConnection --> Welcome
```

The widget maintains references to all workspace panels and switches between them based on connection state and active document workspace.

**Sources:** [ai_diffusion/ui/diffusion.py:268-327](), [ai_diffusion/model/root.py:22-104]()

---

## Workspace Enumeration

The `Workspace` enum in `model/model.py` defines five distinct operating modes, each with its own UI panel:

| Workspace Value | Purpose | Widget Class |
|----------------|---------|--------------|
| `generation` | Text-to-image and img2img generation | `GenerationWidget` |
| `upscaling` | Image upscaling operations | `UpscaleWidget` |
| `live` | Live painting with real-time feedback | `LiveWidget` |
| `animation` | Frame-by-frame animation generation | `AnimationWidget` |
| `custom` | Custom ComfyUI workflow execution | `CustomWorkflowWidget` |

**Sources:** [ai_diffusion/model/model.py:62-62]()

### Workspace Persistence

Each `DocumentModel` instance (one per document) stores its active workspace. The workspace is defined as an `ObservableProperty` and is persisted in document annotations via `ModelSync` and restored when the document is reopened.

```python
# Model property definition
workspace = Property(Workspace.generation, setter="set_workspace", persist=True)
```

**Sources:** [ai_diffusion/model/model.py:132](), [ai_diffusion/persistence.py:146-162]()

---

## Panel Switching Logic

### State-Based Display

The `_update_stack()` method in `ImageDiffusionWidget` determines which panel to display based on three factors: connection state, document activity, and the workspace setting of the active model.

**Workspace Transition Flow**

```mermaid
stateDiagram-v2
    [*] --> CheckConnection
    
    CheckConnection --> WelcomeScreen: connection != connected
    CheckConnection --> CheckDocument: connection == connected
    
    WelcomeScreen --> [*]: Display WelcomeWidget
    
    CheckDocument --> NoDocument: !model.document.is_active
    CheckDocument --> CheckWorkspace: model.document.is_active
    
    NoDocument --> [*]: Display WelcomeWidget
    
    CheckWorkspace --> Generation: workspace == generation
    CheckWorkspace --> Upscale: workspace == upscaling
    CheckWorkspace --> Live: workspace == live
    CheckWorkspace --> Animation: workspace == animation
    CheckWorkspace --> CustomCheck: workspace == custom
    
    CustomCheck --> CustomWidget: custom.has_workflow
    CustomCheck --> CustomPlaceholder: !custom.has_workflow
    
    Generation --> [*]: Display GenerationWidget
    Upscale --> [*]: Display UpscaleWidget
    Live --> [*]: Display LiveWidget
    Animation --> [*]: Display AnimationWidget
    CustomWidget --> [*]: Display CustomWorkflowWidget
    CustomPlaceholder --> [*]: Display CustomWorkflowPlaceholder
```

**Sources:** [ai_diffusion/ui/diffusion.py:299-313]()

### Switching Implementation

The implementation relies on `QStackedWidget.setCurrentWidget()` to toggle visibility.

```python
def _update_stack(self):
    model = root.active_model
    if root.connection.state is not ConnectionState.connected or not model.document.is_active:
        self._frame.setCurrentWidget(self._welcome)
    elif model.workspace is Workspace.generation:
        self._frame.setCurrentWidget(self._generation)
    # ... other workspace checks ...
    elif model.workspace is Workspace.custom:
        if model.custom.has_workflow:
            self._frame.setCurrentWidget(self._custom)
        else:
            self._frame.setCurrentWidget(self._custom_placeholder)
```

**Sources:** [ai_diffusion/ui/diffusion.py:299-313]()

### Update Triggers

The stack updates in response to signals connected in `ImageDiffusionWidget.__init__`:

1. **Connection state changes**: `root.connection.state_changed` [ai_diffusion/ui/diffusion.py:287]()
2. **Workspace changes**: `model.workspace_changed` (connected inside `_update_widget`) [ai_diffusion/ui/diffusion.py:321]()
3. **Document activation**: `root.model_created` [ai_diffusion/ui/diffusion.py:286]()
4. **Custom workflow availability**: `model.custom.workflow_changed` [ai_diffusion/ui/diffusion.py:322]()

---

## WorkspaceSelectWidget

The workspace selector is a `QToolButton` with a popup menu that allows users to switch between workspaces. It is shared across multiple workspace panels.

**Sources:** [ai_diffusion/ui/widget.py:775-823]()

### Component Structure

```mermaid
graph LR
    WSWidget["WorkspaceSelectWidget [QToolButton]"]
    Menu["QMenu"]
    
    Action1["QAction: Generate [workspace-generation]"]
    Action2["QAction: Upscale [workspace-upscaling]"]
    Action3["QAction: Live [workspace-live]"]
    Action4["QAction: Animation [workspace-animation]"]
    Action5["QAction: Graph [workspace-custom]"]
    
    WSWidget --> Menu
    Menu --> Action1
    Menu --> Action2
    Menu --> Action3
    Menu --> Action4
    Menu --> Action5
    
    Action1 -.trigger.-> SetWorkspace["actions.set_workspace(Workspace.generation)"]
    Action2 -.trigger.-> SetWorkspace2["actions.set_workspace(Workspace.upscaling)"]
    Action3 -.trigger.-> SetWorkspace3["actions.set_workspace(Workspace.live)"]
    Action4 -.trigger.-> SetWorkspace4["actions.set_workspace(Workspace.animation)"]
    Action5 -.trigger.-> SetWorkspace5["actions.set_workspace(Workspace.custom)"]
```

**Sources:** [ai_diffusion/ui/widget.py:775-823](), [ai_diffusion/ui/actions.py:60-65]()

### Icon Mapping

The widget maintains a static mapping of workspace types to icons retrieved from the `theme` module:

```python
_icons = {
    Workspace.generation: theme.icon("workspace-generation"),
    Workspace.upscaling: theme.icon("workspace-upscaling"),
    Workspace.live: theme.icon("workspace-live"),
    Workspace.animation: theme.icon("workspace-animation"),
    Workspace.custom: theme.icon("workspace-custom"),
}
```

**Sources:** [ai_diffusion/ui/widget.py:777-783]()

---

## Connection Status Display

When no document is active or the connection is not established, the `WelcomeWidget` provides status information and configuration options.

### WelcomeWidget Composition

```mermaid
graph TB
    Welcome["WelcomeWidget"]
    
    subgraph "Conditional Display"
        Auto["AutoUpdateWidget"]
        News["NewsWidget"]
        Conn["ConnectionWidget"]
    end
    
    Logo["Logo + Title"]
    Links["Info Links"]
    
    Welcome --> Logo
    Welcome --> Auto
    Welcome --> News
    Welcome --> Conn
    Welcome --> Links
```

**Sources:** [ai_diffusion/ui/diffusion.py:206-267]()

### Priority Display Logic

The `WelcomeWidget.update_content()` method implements a priority system to decide which sub-widget to show:

1. **Highest priority:** If an update is available or installing, show `AutoUpdateWidget`. [ai_diffusion/ui/diffusion.py:250-252]()
2. **Medium priority:** If there are unread news items, show `NewsWidget`. [ai_diffusion/ui/diffusion.py:253-254]()
3. **Default:** Show `ConnectionWidget` to reflect the current `ConnectionState`. [ai_diffusion/ui/diffusion.py:255-257]()

---

## Model-Widget Binding

### Active Model Tracking

`ImageDiffusionWidget` observes `root.active_model`, which returns the `DocumentModel` instance for the currently active Krita document. If no document is active, it returns a `_null_model`.

**Sources:** [ai_diffusion/model/root.py:99-103](), [ai_diffusion/model/root.py:64-73]()

### Widget-Model Synchronization

When the active document changes, `ImageDiffusionWidget._update_widget()` is called. This function performs the following:
1. Disconnects signals from the previous model using `Binding.disconnect_all`. [ai_diffusion/ui/diffusion.py:317]()
2. Updates the `model_` property on all child workspace widgets (e.g., `self._generation.model_ = model`). [ai_diffusion/ui/diffusion.py:319-320]()
3. Re-establishes signal connections for the new model's `workspace_changed` and `error_changed` signals. [ai_diffusion/ui/diffusion.py:321-325]()
4. Calls `_update_stack()` to ensure the correct panel is visible. [ai_diffusion/ui/diffusion.py:327]()

**Sources:** [ai_diffusion/ui/diffusion.py:315-327]()

---

## Initialization Sequence

The plugin initialization follows this sequence:

```mermaid
sequenceDiagram
    participant Plugin as AIToolsExtension
    participant Root as root
    participant Docker as ImageDiffusionWidget
    participant Model
    
    Plugin->>Root: root.init()
    Root->>Root: Create Connection, Server, FileLibrary
    Plugin->>Docker: DockWidgetFactory("imageDiffusion", ...)
    Docker->>Docker: __init__()
    Docker->>Docker: Create all workspace widgets
    Docker->>Root: Observe root.connection.state_changed
    Docker->>Root: Observe root.model_created
    
    Note over Docker: Display WelcomeWidget (not connected)
    
    Plugin->>Root: autostart()
    Root->>Docker: state_changed signal
    Docker->>Docker: _update_stack()
    
    Note over Docker: Still showing WelcomeWidget (no document)
    
    User->>Krita: Open/Create Document
    Root->>Model: create_model(document)
    Root->>Docker: model_created signal
    Docker->>Docker: _update_widget()
    Docker->>Docker: Set model on all workspace widgets
    Docker->>Docker: _update_stack()
    
    Note over Docker: Switch to GenerationWidget (default workspace)
```

**Sources:** [ai_diffusion/extension.py:44-54](), [ai_diffusion/ui/diffusion.py:268-298](), [ai_diffusion/model/root.py:36-62]()

---

# Page: Generation Workspaces

# Generation Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/document.py](ai_diffusion/document.py)
- [ai_diffusion/ui/animation.py](ai_diffusion/ui/animation.py)
- [ai_diffusion/ui/control.py](ai_diffusion/ui/control.py)
- [ai_diffusion/ui/generation.py](ai_diffusion/ui/generation.py)
- [ai_diffusion/ui/live.py](ai_diffusion/ui/live.py)
- [ai_diffusion/ui/region.py](ai_diffusion/ui/region.py)
- [ai_diffusion/ui/upscale.py](ai_diffusion/ui/upscale.py)
- [ai_diffusion/ui/widget.py](ai_diffusion/ui/widget.py)

</details>



This page documents the primary generation workspaces: **Generation**, **Upscale**, **Live**, and **Animation**. These workspaces provide specialized UI layouts and generation workflows for different use cases. Each workspace combines specific UI controls with `DocumentModel` methods to prepare and execute workflows tailored to its purpose.

For information about the custom workflow workspace, see [Custom Workflow UI](#5.3). For the overall workspace management and switching mechanism, see [Main Widget and Workspace Management](#5.1).

---

## Workspace Architecture

The plugin organizes its functionality into distinct workspaces, each optimized for a specific task. The active workspace determines which UI panel is displayed and which generation methods are invoked.

### Workspace Enumeration

```mermaid
graph LR
    subgraph "Workspace Enum [ai_diffusion/model/model.py]"
        WS_GEN["generation (0)"]
        WS_UPS["upscaling (1)"]
        WS_LIVE["live (2)"]
        WS_ANIM["animation (3)"]
        WS_CUST["custom (4)"]
    end
    
    subgraph "Model Properties [ai_diffusion/model/model.py]"
        MODEL["DocumentModel.workspace"]
        GEN_DATA["DocumentModel (core properties)"]
        UPS_DATA["DocumentModel.upscale (UpscaleWorkspace)"]
        LIVE_DATA["DocumentModel.live (LiveWorkspace)"]
        ANIM_DATA["DocumentModel.animation (AnimationWorkspace)"]
        CUST_DATA["DocumentModel.custom (CustomWorkspace)"]
    end
    
    MODEL -->|"enum value"| WS_GEN
    MODEL -->|"enum value"| WS_UPS
    MODEL -->|"enum value"| WS_LIVE
    MODEL -->|"enum value"| WS_ANIM
    MODEL -->|"enum value"| WS_CUST
    
    WS_GEN -.->|"uses"| GEN_DATA
    WS_UPS -.->|"uses"| UPS_DATA
    WS_LIVE -.->|"uses"| LIVE_DATA
    WS_ANIM -.->|"uses"| ANIM_DATA
    WS_CUST -.->|"uses"| CUST_DATA
```

**Sources:** [ai_diffusion/model/model.py:62-67](), [ai_diffusion/model/model.py:165-165](), [ai_diffusion/model/model.py:228-232]()

The `Workspace` enum defines five workspace types. Each workspace has corresponding data and methods in the `DocumentModel` class:
- **generation**: Uses core properties like `strength`, `regions`, and `style`.
- **upscaling**: Managed via `DocumentModel.upscale`.
- **live**: Managed via `DocumentModel.live`.
- **animation**: Managed via `DocumentModel.animation`.
- **custom**: Managed via `DocumentModel.custom`.

### Workspace Switching State Machine

When switching workspaces, `DocumentModel.workspace` updates and emits signals. The Live workspace has special handling: it deactivates (`live.is_active = False`) when switching away to prevent continued background generation.

**Sources:** [ai_diffusion/model/model.py:165-165](), [ai_diffusion/model/model.py:229-231]()

---

## Common UI Components

All generation workspaces share several UI components that provide consistent functionality across the plugin.

### StyleSelectWidget

`StyleSelectWidget` displays available style presets filtered by the current server's capabilities. It includes:
- Main combo box showing style names with checkpoint icons. [ai_diffusion/ui/widget.py:300-330]()
- Optional quality selector (Fast/Quality) for sampling presets. [ai_diffusion/ui/widget.py:333-335]()
- Settings button to edit style parameters. [ai_diffusion/ui/widget.py:343-345]()
- Logic to filter styles by architecture (SD15, SDXL, etc.) via `filter_supported_styles`. [ai_diffusion/ui/widget.py:408-410]()

**Sources:** [ai_diffusion/ui/widget.py:300-430](), [ai_diffusion/backend/client.py:260-280]()

### StrengthWidget

`StrengthWidget` provides a slider and numeric input for controlling generation strength (0-100%).
- Snaps slider values to sampler step percentages via `snap_to_percent`. [ai_diffusion/ui/widget.py:680-685]()
- Updates suffix to show "(current_steps/total_steps)" when `settings.show_steps` is enabled. [ai_diffusion/ui/widget.py:705-710]()
- Converts internal percentage to float (0.0-1.0) for workflow APIs. [ai_diffusion/ui/widget.py:642-645]()

**Sources:** [ai_diffusion/ui/widget.py:637-722](), [ai_diffusion/backend/workflow.py:51-51]()

### QueueButton and QueuePopup

`QueueButton` shows job queue status and provides a dropdown `QueuePopup` for queue management.
- **Icon states**: inactive, waiting (queued), active (executing), and error. [ai_diffusion/ui/widget.py:255-275]()
- **Popup controls**:
  - Job counts for the current document and total across all documents. [ai_diffusion/ui/widget.py:108-122]()
  - Batch count slider (1-10) to enqueue multiple jobs at once. [ai_diffusion/ui/widget.py:124-139]()
  - Seed input with "Fixed" toggle and randomization. [ai_diffusion/ui/widget.py:141-161]()
  - Resolution multiplier slider (0.3x to 1.5x). [ai_diffusion/ui/widget.py:163-179]()
  - Queue mode (Back, Front, Replace) mapped to `QueueMode` enum. [ai_diffusion/ui/widget.py:180-186]()

**Sources:** [ai_diffusion/ui/widget.py:60-231](), [ai_diffusion/ui/widget.py:233-298]()

### HistoryWidget

`HistoryWidget` (in `ai_diffusion/ui/generation.py`) displays a grid of generated image thumbnails.
- **Thumbnail grouping**: Grouped by job parameters (prompt, strength). [ai_diffusion/ui/generation.py:160-173]()
- **Selection**: Single click selects for preview; double click applies the result. [ai_diffusion/ui/generation.py:111-113]()
- **Animation support**: Uses `AnimatedListItem` to cycle through frames in the history list. [ai_diffusion/ui/generation.py:181-185]()
- **Persistence**: Synchronizes with `JobQueue` to add/remove items as jobs finish or are discarded. [ai_diffusion/ui/generation.py:143-149]()

**Sources:** [ai_diffusion/ui/generation.py:72-195](), [ai_diffusion/model/jobs.py:50-50]()

---

## Generation Workspace

The default workspace for standard image generation, refinement, and inpainting.

### Generation Logic and Inpaint Resolution

The `GenerationWidget` coordinates with `DocumentModel` to trigger generation. The logic for determining the workflow kind depends on the selection and strength:

| Strength | Selection Mask | Workflow Kind |
| :--- | :--- | :--- |
| 1.0 | None | `generate` |
| < 1.0 | None | `refine` |
| 1.0 | Present | `inpaint` |
| < 1.0 | Present | `refine` (regional) |

**Sources:** [ai_diffusion/model/model.py:541-544](), [ai_diffusion/model/model.py:560-562]()

### CustomInpaintWidget

When inpainting, this widget provides specialized controls:
- **Fill Mode**: How the masked area is pre-filled (Original, Blur, Latent Noise, etc.). [ai_diffusion/ui/generation.py:550-565]()
- **Inpaint Mode**: Selection between standard diffusion and specialized "Inpaint Model" (ControlNet). [ai_diffusion/ui/generation.py:567-578]()
- **Context**: Determines the area used for reference (Selection, Image, or Document). [ai_diffusion/ui/generation.py:580-591]()

**Sources:** [ai_diffusion/ui/generation.py:532-628](), [ai_diffusion/backend/workflow.py:47-48]()

---

## Upscale Workspace

The `UpscaleWidget` allows enlarging images using AI upscaler models (like ESRGAN) combined with a diffusion refinement pass.

### Upscaler Model Selection

- Available upscaler models are fetched from the server and displayed in a `QComboBox`. [ai_diffusion/ui/upscale.py:126-130]()
- Users can choose a scaling factor (1.0x to 4.0x) via `FactorWidget`. [ai_diffusion/ui/upscale.py:36-110]()
- **Refinement**: If enabled, the upscaled image is processed through a tiled diffusion workflow (`upscale_tiled`) to add detail. [ai_diffusion/ui/upscale.py:136-144]()

**Sources:** [ai_diffusion/ui/upscale.py:111-185](), [ai_diffusion/model/model.py:19-19]()

---

## Live Workspace

`LiveWidget` provides a real-time generation loop where the AI output updates as the user paints in Krita.

### Live Preview Loop

- **Toggle**: Started via `active_button` which sets `live.is_active`. [ai_diffusion/ui/live.py:123-128]()
- **Performance**: Optimized for speed, often using lower resolution or fewer steps.
- **Recording**: The `record_button` allows capturing the live stream directly into Krita animation keyframes. [ai_diffusion/ui/live.py:130-137]()
- **Feedback**: A `SpinnerWidget` shows progress for each individual generation in the loop. [ai_diffusion/ui/live.py:32-88]()

**Sources:** [ai_diffusion/ui/live.py:102-210](), [ai_diffusion/model/model.py:177-177]()

---

## Animation Workspace

The `AnimationWidget` manages the generation of image sequences.

### Animation Keyframe Generation

- **Modes**: Supports "Full Animation" (batch) or "Single Frame" generation. [ai_diffusion/ui/animation.py:82-87]()
- **Targeting**: Users select a target layer for the animation results. [ai_diffusion/ui/animation.py:110-115]()
- **Workflow**:
    1. Collects keyframes from the Krita timeline.
    2. Enqueues a `JobKind.animation` job.
    3. Results are applied as keyframes to the selected layer via `import_animation`. [ai_diffusion/document.py:81-82]()

**Sources:** [ai_diffusion/ui/animation.py:35-153](), [ai_diffusion/model/model.py:151-153]()

---

## Component Data Flow

```mermaid
flowchart TD
    subgraph "UI Layer (Widgets)"
        W_GEN["GenerationWidget"]
        W_UPS["UpscaleWidget"]
        W_LIVE["LiveWidget"]
        W_ANIM["AnimationWidget"]
        HIST["HistoryWidget"]
    end
    
    subgraph "Model Layer"
        DOC_MODEL["DocumentModel"]
        JOB_Q["JobQueue"]
        PROP["ObservableProperties"]
    end
    
    subgraph "Execution"
        WORKFLOW["Workflow Builder"]
        CLIENT["ComfyClient"]
    end

    W_GEN -- "trigger generate()" --> DOC_MODEL
    W_UPS -- "trigger upscale()" --> DOC_MODEL
    W_LIVE -- "set live.is_active" --> DOC_MODEL
    W_ANIM -- "trigger animation.generate()" --> DOC_MODEL
    
    DOC_MODEL -- "create Job" --> JOB_Q
    JOB_Q -- "build graph" --> WORKFLOW
    WORKFLOW -- "JSON API" --> CLIENT
    
    CLIENT -- "Result Images" --> JOB_Q
    JOB_Q -- "job_finished signal" --> HIST
    HIST -- "thumbnail update" --> W_GEN
```

**Sources:** [ai_diffusion/ui/widget.py:65-66](), [ai_diffusion/model/model.py:534-540](), [ai_diffusion/model/jobs.py:50-50]()

---

# Page: Custom Workflow UI

# Custom Workflow UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/persistence.py](ai_diffusion/persistence.py)
- [ai_diffusion/ui/custom_workflow.py](ai_diffusion/ui/custom_workflow.py)
- [ai_diffusion/ui/diffusion.py](ai_diffusion/ui/diffusion.py)
- [docs/public/resources/krita-inpaint-workflow.json](docs/public/resources/krita-inpaint-workflow.json)
- [docs/src/assets/custom-graph/krita-output.png](docs/src/assets/custom-graph/krita-output.png)
- [docs/src/assets/custom-graph/krita-selection.png](docs/src/assets/custom-graph/krita-selection.png)
- [docs/src/assets/custom-graph/krita-style-prompt.png](docs/src/assets/custom-graph/krita-style-prompt.png)
- [docs/src/content/docs/custom-graph.mdx](docs/src/content/docs/custom-graph.mdx)
- [tests/test_custom_workflow.py](tests/test_custom_workflow.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_persistence.py](tests/test_persistence.py)

</details>



This page documents the Custom Workflow UI subsystem, which enables users to import, configure, and execute custom ComfyUI workflows within Krita. The system dynamically generates parameter controls based on workflow metadata and manages workflow execution with result handling.

For information about the underlying custom workflow data structures and execution logic, see [Custom Workflow System](#11). For the general workspace management system, see [Main Widget and Workspace Management](#5.1).

## Purpose and Scope

The Custom Workflow UI provides:

1.  **Workflow Management** - Import workflows from files, remote servers, or documents via `WorkflowCollection` [ai_diffusion/model/custom_workflow.py:60-63]().
2.  **Parameter Extraction** - Analyze workflow graphs to identify configurable parameters using `workflow_parameters` [ai_diffusion/model/custom_workflow.py:312-368]().
3.  **Dynamic UI Generation** - Create appropriate input controls for each parameter type via `WorkflowParamsWidget` [ai_diffusion/ui/custom_workflow.py:490-532]().
4.  **Workflow Execution** - Execute workflows with user-provided parameter values via `CustomWorkspace.generate` [ai_diffusion/model/custom_workflow.py:474-504]().
5.  **Output Handling** - Display generated images and text outputs via `WorkflowOutputsWidget` [ai_diffusion/ui/custom_workflow.py:557-603]().

The system bridges user-defined ComfyUI workflows with Krita's document system, allowing workflows to access layers, selections, and styles while producing results that integrate with Krita's layer stack.

Sources: [ai_diffusion/model/custom_workflow.py:1-694](), [ai_diffusion/ui/custom_workflow.py:1-357]()

## System Architecture

```mermaid
graph TB
    subgraph "UI Layer (ui/custom_workflow.py)"
        CWWidget["CustomWorkflowWidget<br/>Main Container"]
        WorkflowSelect["WorkspaceSelectWidget<br/>Workflow Selector"]
        ParamsWidget["WorkflowParamsWidget<br/>Dynamic Parameter UI"]
        GenButton["GenerateButton"]
        HistoryW["HistoryWidget"]
        LivePreview["LivePreviewArea"]
        OutputsW["WorkflowOutputsWidget<br/>Text Outputs"]
    end
    
    subgraph "State Layer (model/custom_workflow.py)"
        CustomWS["CustomWorkspace<br/>ObservableProperties"]
        WFCollection["WorkflowCollection<br/>QAbstractListModel"]
        SortedWF["SortedWorkflows<br/>QSortFilterProxyModel"]
    end
    
    subgraph "Data Structures"
        CustomWF["CustomWorkflow<br/>id, source, workflow, path"]
        CustomParam["CustomParam<br/>kind, name, default, min/max"]
        ParamKind["ParamKind Enum<br/>image_layer, number_int, etc."]
    end
    
    subgraph "Workflow Graph"
        ComfyWF["ComfyWorkflow<br/>Node graph"]
        ETNParams["ETN_Parameter Nodes<br/>ETN_KritaStyle<br/>ETN_KritaImageLayer"]
    end
    
    CWWidget --> WorkflowSelect
    CWWidget --> ParamsWidget
    CWWidget --> GenButton
    CWWidget --> HistoryW
    CWWidget --> LivePreview
    CWWidget --> OutputsW
    
    WorkflowSelect --> SortedWF
    SortedWF --> WFCollection
    WFCollection --> CustomWF
    
    CustomWS --> WFCollection
    CustomWS --> CustomParam
    
    ParamsWidget --> CustomParam
    CustomParam --> ParamKind
    
    CustomWF --> ComfyWF
    ComfyWF --> ETNParams
    ETNParams -.workflow_parameters.-> CustomParam
    
    CustomWS -.collect_parameters.-> GenButton
```

**Architecture Overview**

The Custom Workflow UI is composed of three main layers:

1.  **UI Layer** (`CustomWorkflowWidget`) - Qt widgets for user interaction defined in [ai_diffusion/ui/custom_workflow.py:668-833]().
2.  **State Layer** (`CustomWorkspace`, `WorkflowCollection`) - Observable state management defined in [ai_diffusion/model/custom_workflow.py:380-522]().
3.  **Data Layer** (`CustomWorkflow`, `CustomParam`) - Workflow definitions and parameter metadata defined in [ai_diffusion/model/custom_workflow.py:48-60]().

Sources: [ai_diffusion/ui/custom_workflow.py:668-833](), [ai_diffusion/model/custom_workflow.py:380-522](), [ai_diffusion/model/custom_workflow.py:48-60]()

## Workflow Collection and Management

### WorkflowCollection

`WorkflowCollection` is a `QAbstractListModel` that manages workflows from three sources defined in `WorkflowSource` [ai_diffusion/model/custom_workflow.py:42-45]():

| Source | Description | Storage | Icon |
| :--- | :--- | :--- | :--- |
| `WorkflowSource.document` | Embedded in Krita document | Document annotations | `_icon_document` [ai_diffusion/model/custom_workflow.py:63]() |
| `WorkflowSource.remote` | Published by server | `Connection.workflows` | `_icon_remote` [ai_diffusion/model/custom_workflow.py:62]() |
| `WorkflowSource.local` | User-imported files | `user_data_dir / "workflows"` | `_icon_local` [ai_diffusion/model/custom_workflow.py:61]() |

```mermaid
graph LR
    subgraph "Workflow Sources"
        LocalFiles["Local Files<br/>*.json in workflows/"]
        RemoteWF["Remote Workflows<br/>Connection.workflows"]
        DocWF["Document Workflows<br/>Model annotations"]
    end
    
    subgraph "WorkflowCollection"
        LoadLocal["_process_file()"]
        LoadRemote["_process_remote_workflow()"]
        LoadDoc["add_from_document()"]
        Store["_workflows: list[CustomWorkflow]"]
    end
    
    subgraph "Processing"
        ImportGraph["ComfyWorkflow.import_graph()"]
        NodeInputs["Connection.client.models.node_inputs"]
    end
    
    LocalFiles --> LoadLocal
    RemoteWF --> LoadRemote
    DocWF --> LoadDoc
    
    LoadLocal --> ImportGraph
    LoadRemote --> ImportGraph
    LoadDoc --> ImportGraph
    
    ImportGraph --> Store
    NodeInputs -.provides.-> ImportGraph
    
    Store --> SortedProxy["SortedWorkflows<br/>Proxy Model"]
```

**Workflow Loading Process**

The collection monitors `Connection.state_changed` signals [ai_diffusion/model/custom_workflow.py:74](). When the connection reaches `ConnectionState.connected`, it:

1.  Processes pending workflows from the `_pending_workflows` queue [ai_diffusion/model/custom_workflow.py:83-85]().
2.  Loads all `.json` files from the local workflows folder via `_process_file` [ai_diffusion/model/custom_workflow.py:87-91]().
3.  Imports published workflows from `Connection.workflows` via `_process_remote_workflow` [ai_diffusion/model/custom_workflow.py:93-94]().
4.  Emits `loaded` signal when complete [ai_diffusion/model/custom_workflow.py:96]().

Sources: [ai_diffusion/model/custom_workflow.py:60-233](), [tests/test_custom_workflow.py:90-155]()

### Workflow Import and Export

-   **Import**: `import_file(filepath)` reads a JSON workflow, validates it via `ComfyWorkflow.import_graph()`, and saves it locally [ai_diffusion/model/custom_workflow.py:197-208]().
-   **Save As**: `save_as(id, graph)` writes workflow to `workflows/{id}.json`, auto-renaming if duplicate [ai_diffusion/model/custom_workflow.py:173-185]().
-   **Overwrite**: `overwrite(id, graph)` updates an existing local workflow file [ai_diffusion/model/custom_workflow.py:186-196]().
-   **Remove**: `remove(id)` deletes the workflow file and removes it from the model [ai_diffusion/model/custom_workflow.py:152-161]().

Sources: [ai_diffusion/model/custom_workflow.py:152-208](), [ai_diffusion/ui/custom_workflow.py:683-705]()

## Parameter System

### Parameter Types and Extraction

The `workflow_parameters()` function analyzes a `ComfyWorkflow` to extract configurable parameters [ai_diffusion/model/custom_workflow.py:312]().

| Node Type | Condition | ParamKind | Widget Type |
| :--- | :--- | :--- | :--- |
| `ETN_Parameter` | `type="number (integer)"` | `number_int` | `IntParamWidget` |
| `ETN_Parameter` | `type="number"` | `number_float` | `FloatParamWidget` |
| `ETN_Parameter` | `type="toggle"` | `toggle` | `BoolParamWidget` |
| `ETN_Parameter` | `type="text"` | `text` | `TextParamWidget` |
| `ETN_Parameter` | `type="prompt (positive)"` | `prompt_positive` | `PromptParamWidget` |
| `ETN_Parameter` | `type="prompt (negative)"` | `prompt_negative` | `PromptParamWidget` |
| `ETN_Parameter` | `type="choice"` | `choice` | `ChoiceParamWidget` |
| `ETN_KritaStyle` | N/A | `style` | `StyleParamWidget` |
| `ETN_KritaImageLayer` | N/A | `image_layer` | `LayerSelect` |
| `ETN_KritaMaskLayer` | N/A | `mask_layer` | `LayerSelect` |

Parameters support hierarchical organization and ordering. `CustomParam.__lt__` handles sorting by order number prefix (e.g., "1. Name") then alphabetically [ai_diffusion/model/custom_workflow.py:273-286]().

Sources: [ai_diffusion/model/custom_workflow.py:236-368](), [tests/test_custom_workflow.py:292-356]()

### Parameter Value Coercion

When workflow parameters change, existing parameter values are validated and coerced via `_coerce_with_fallback` [ai_diffusion/model/custom_workflow.py:678](). This ensures type safety using `base_type_match` [ai_diffusion/model/custom_workflow.py:686]().

Sources: [ai_diffusion/model/custom_workflow.py:678-693](), [ai_diffusion/model/custom_workflow.py:436-439]()

## Dynamic UI Generation

### WorkflowParamsWidget

`WorkflowParamsWidget` dynamically creates UI controls based on a list of `CustomParam` objects [ai_diffusion/ui/custom_workflow.py:490]().

-   **Group Headers**: Uses `GroupHeader` with `ExpanderButton` and a reset button [ai_diffusion/ui/custom_workflow.py:452-488]().
-   **Widget Mapping**: `_create_param_widget` maps `ParamKind` to specific widget classes [ai_diffusion/ui/custom_workflow.py:534-555]().

Sources: [ai_diffusion/ui/custom_workflow.py:426-555]()

### Parameter Widget Implementations

-   **IntParamWidget**: `QSpinBox` with optional `QSlider` if range <= 200 [ai_diffusion/ui/custom_workflow.py:111-174]().
-   **FloatParamWidget**: `QDoubleSpinBox` with optional `QSlider` if range is 0.1 to 100 [ai_diffusion/ui/custom_workflow.py:175-243]().
-   **LayerSelect**: `QComboBox` filtering `root.active_model.layers` [ai_diffusion/ui/custom_workflow.py:59-109]().
-   **PromptParamWidget**: `TextPromptWidget` with adjustable line count [ai_diffusion/ui/custom_workflow.py:307-357]().

Sources: [ai_diffusion/ui/custom_workflow.py:59-357]()

## Workflow Execution Flow

1.  **Collection**: `CustomWorkspace.collect_parameters` resolves UI values into workflow inputs (pixels, masks, style inputs) [ai_diffusion/model/custom_workflow.py:523-574]().
2.  **Expansion**: `workflow.expand_custom` replaces `ETN` nodes with concrete ComfyUI nodes.
3.  **Enqueuing**: `CustomWorkspace.generate` enqueues the job via the client [ai_diffusion/model/custom_workflow.py:474]().

### Selection and Inpainting Context

`CustomWorkspace.prepare_mask` calculates bounds and masks based on `InpaintContext` (entire image, automatic, or mask bounds) [ai_diffusion/model/custom_workflow.py:576-619]().

Sources: [ai_diffusion/model/custom_workflow.py:523-619](), [tests/test_custom_workflow.py:359-394]()

## Output Handling

### Text Outputs

Workflows produce `TextOutput` via `ETN_KritaOutput` nodes. `WorkflowOutputsWidget` displays these using `QLabel` or `QTextEdit` depending on content length and MIME type (plain, HTML, or Markdown) [ai_diffusion/ui/custom_workflow.py:557-645]().

### Job Information Outputs

`JobInfoOutput` allows workflows to modify job metadata (name, batch mode, canvas resize, offset) mid-execution [ai_diffusion/model/custom_workflow.py:626-638]().

Sources: [ai_diffusion/model/custom_workflow.py:621-646](), [ai_diffusion/ui/custom_workflow.py:557-645](), [tests/test_custom_workflow.py:396-466]()

## Live Preview Mode

Custom workflows support real-time previews via `_continue_generating` loop [ai_diffusion/model/custom_workflow.py:650](). It uses a generator callback to check for input changes and schedules new jobs as needed [ai_diffusion/model/custom_workflow.py:656-671]().

Sources: [ai_diffusion/model/custom_workflow.py:650-671](), [ai_diffusion/ui/custom_workflow.py:861-863]()

## Widget Hierarchy and Data Binding

`CustomWorkflowWidget` uses `ai_diffusion.model.properties.bind` and `bind_combo` to synchronize UI state with the `CustomWorkspace` model [ai_diffusion/ui/custom_workflow.py:847-880]().

Sources: [ai_diffusion/ui/custom_workflow.py:847-880](), [ai_diffusion/model/properties.py:99-143]()

---

# Page: Settings and Configuration UI

# Settings and Configuration UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/settings.py](ai_diffusion/settings.py)
- [ai_diffusion/style.py](ai_diffusion/style.py)
- [ai_diffusion/ui/server.py](ai_diffusion/ui/server.py)
- [ai_diffusion/ui/settings.py](ai_diffusion/ui/settings.py)
- [ai_diffusion/ui/settings_widgets.py](ai_diffusion/ui/settings_widgets.py)
- [ai_diffusion/ui/style.py](ai_diffusion/ui/style.py)
- [ai_diffusion/ui/theme.py](ai_diffusion/ui/theme.py)
- [tests/test_settings.py](tests/test_settings.py)

</details>



## Purpose and Scope

This document describes the settings and configuration UI system, which provides user interfaces for configuring the plugin's behavior, server connections, performance parameters, and interface preferences. The settings UI is organized into a tabbed dialog with specialized widgets for different configuration categories.

For information about the underlying server management and installation processes, see [Server Installation and Lifecycle](#7.1). For details on the settings data model and persistence mechanisms, see [Persistence and Synchronization](#4.4).

---

## Settings Dialog Architecture

The settings system consists of a main dialog (`SettingsDialog`) that hosts multiple configuration tabs, each inheriting from `SettingsTab`. The dialog manages reading from and writing to the global `settings` singleton, providing automatic synchronization between UI widgets and persistent settings.

**Main Dialog Structure**

```mermaid
graph TB
    subgraph "SettingsDialog (QDialog) [ai_diffusion/ui/settings.py]"
        TabWidget["QTabWidget"]
        ButtonBox["Accept/Cancel Buttons"]
    end
    
    subgraph "Settings Tabs"
        ConnectionTab["ConnectionSettings"]
        DiffusionTab["DiffusionSettings"]
        InterfaceTab["InterfaceSettings"]
        PerformanceTab["PerformanceSettings"]
        AdvancedTab["AdvancedSettings"]
    end
    
    subgraph "Base Classes"
        SettingsTab["SettingsTab (QWidget)"]
        SettingsWidget["SliderSetting<br>SpinBoxSetting<br>ComboBoxSetting<br>SwitchSetting"]
    end
    
    subgraph "Global State"
        Settings["settings (singleton) [ai_diffusion/settings.py]"]
        SettingMetadata["Setting objects<br>(_server_url, _batch_size, etc)"]
    end
    
    TabWidget --> ConnectionTab
    TabWidget --> DiffusionTab
    TabWidget --> InterfaceTab
    TabWidget --> PerformanceTab
    TabWidget --> AdvancedTab
    
    ConnectionTab --> SettingsTab
    DiffusionTab --> SettingsTab
    InterfaceTab --> SettingsTab
    PerformanceTab --> SettingsTab
    AdvancedTab --> SettingsTab
    
    SettingsTab --> SettingsWidget
    SettingsTab --> Settings
    Settings --> SettingMetadata
    
    ButtonBox -.->|"apply()"| Settings
    ButtonBox -.->|"save()"| Settings
```

**Sources:** [ai_diffusion/ui/settings.py:783-853](), [ai_diffusion/ui/settings_widgets.py:66-153]()

The `SettingsTab` base class provides automatic reading/writing of settings values through the `add()` method, which registers setting widgets and their corresponding setting keys. Each tab's `_read()` and `_write()` methods are called to synchronize UI state with the settings singleton.

**SettingsTab Registration Pattern**

```mermaid
graph LR
    TabInit["Tab.__init__()"]
    AddMethod["add(key, widget)"]
    WidgetDict["_widgets[key] = widget"]
    ReadMethod["read()"]
    WriteMethod["write()"]
    SettingsObj["settings.key"]
    
    TabInit --> AddMethod
    AddMethod --> WidgetDict
    ReadMethod -.->|"widget.value = settings.key"| SettingsObj
    WriteMethod -.->|"settings.key = widget.value"| SettingsObj
    
    WidgetDict --> ReadMethod
    WidgetDict --> WriteMethod
```

**Sources:** [ai_diffusion/ui/settings_widgets.py:66-153](), [ai_diffusion/ui/settings.py:783-853]()

---

## Connection and Server Configuration

The `ConnectionSettings` tab manages server connections across three deployment modes: cloud service, managed local server, and external custom server. It uses a stacked widget architecture to display mode-specific UIs.

**Connection Settings Architecture**

```mermaid
graph TB
    subgraph "ConnectionSettings Tab [ai_diffusion/ui/settings.py]"
        ModeSelect["ServerModeSelect"]
        Stack["QStackedWidget"]
    end
    
    subgraph "Mode Selection"
        CloudButton["ServerModeButton<br>(ServerMode.cloud)"]
        ManagedButton["ServerModeButton<br>(ServerMode.managed)"]
        ExternalButton["ServerModeButton<br>(ServerMode.external)"]
    end
    
    subgraph "Mode-Specific Widgets"
        SetupWidget["InitialSetupWidget<br>(first-time setup)"]
        CloudWidget["CloudWidget<br>(login, user info)"]
        ServerWidget["ServerWidget<br>(install, packages)"]
        ExternalWidget["External server UI"]
    end
    
    subgraph "State Management"
        ConnectionState["root.connection.state"]
        ServerState["server.state"]
    end
    
    ModeSelect --> CloudButton
    ModeSelect --> ManagedButton
    ModeSelect --> ExternalButton
    
    Stack --> SetupWidget
    Stack --> CloudWidget
    Stack --> ServerWidget
    Stack --> ExternalWidget
    
    CloudButton -.->|"status"| ConnectionState
    ManagedButton -.->|"status"| ServerState
    ExternalButton -.->|"status"| ConnectionState
    
    ModeSelect -.->|"changed.emit()"| Stack
```

**Sources:** [ai_diffusion/ui/settings.py:470-659]()

### Server Mode Selection

The `ServerModeSelect` widget displays three buttons representing the available server modes. Each button (`ServerModeButton`) shows the current connection/server status with color-coded labels.

**Server Mode Status States**

| Mode | Possible States | Display Color |
|------|----------------|---------------|
| Cloud | signed_out, connecting, connected, error | grey, yellow, green, red |
| Managed | not_installed, not_running, connecting, connected, error | grey, yellow, green, red |
| External | not_connected, connecting, connected, error | grey, yellow, green, red |

**Sources:** [ai_diffusion/ui/settings.py:311-468]()

The status is determined by matching the current `ServerMode`, `ConnectionState`, and `ServerState` in `ServerModeButton._update_status` [ai_diffusion/ui/settings.py:432-468]().

### Cloud Service UI

The `CloudWidget` provides authentication and user account management for the cloud service. It displays user information (credits, images generated) and provides buttons for purchasing tokens and managing the account.

**Cloud Widget Components**

```mermaid
graph TB
    subgraph "CloudWidget [ai_diffusion/ui/settings.py]"
        ServiceLabel["Service URL Display"]
        ConnectionStatus["Connection Status Label"]
        ConnectButton["Login/Sign in Button"]
        SignOutButton["Sign out Button"]
        UserWidget["UserWidget"]
    end
    
    subgraph "UserWidget [ai_diffusion/ui/settings.py]"
        UserName["Account Name"]
        ImagesGenerated["Total Images Count"]
        TokensRemaining["Credits/Tokens"]
        BuyTokens["Buy Tokens Buttons"]
        ViewAccount["View Account Button"]
        Logout["Sign out Button"]
    end
    
    CloudWidget --> UserWidget
    UserWidget -.->|"observes"| User["root.connection.user"]
    ConnectButton -.->|"calls"| SignIn["connection.sign_in()"]
    SignOutButton -.->|"clears"| AccessToken["settings.access_token"]
```

**Sources:** [ai_diffusion/ui/settings.py:135-213](), [ai_diffusion/ui/settings.py:215-309]()

### Local Server Management UI

The `ServerWidget` (from `ui/server.py`) manages installation and configuration of the local ComfyUI server. It provides interfaces for backend hardware selection and model management.

**Server Widget Structure**

```mermaid
graph TB
    subgraph "ServerWidget [ai_diffusion/ui/server.py]"
        BackendSelect["Backend Selection<br>(CUDA/DirectML/CPU/etc)"]
        PathSelect["Installation Path"]
        TabWidget["Model Selection Tabs"]
        ActionButtons["Install/Download/Verify Buttons"]
        ProgressBar["Installation Progress"]
    end
    
    subgraph "Model Selection Tabs"
        WorkloadsTab["WorkloadsTab"]
        CustomTab["CustomPackageTab"]
    end
    
    TabWidget --> WorkloadsTab
    TabWidget --> CustomTab
    
    ActionButtons -.->|"install()"| Server["server.install()"]
    ActionButtons -.->|"download()"| Server
    ActionButtons -.->|"verify()"| Server
```

**Sources:** [ai_diffusion/ui/server.py:778-1052]()

**Package Group Widget**

The `PackageGroupWidget` displays a collapsible group of packages with installation status. It supports backend compatibility filtering via `_backend_supports` [ai_diffusion/ui/server.py:113-116]().

**Sources:** [ai_diffusion/ui/server.py:63-278]()

---

## Performance Settings

The `PerformanceSettings` tab configures generation parameters that affect speed and memory usage. It supports both preset configurations and custom settings.

**Performance Preset Configurations**

The presets are defined as `PerformancePresetSettings` named tuples, which map specific presets to technical parameters like batch size and resolution limits.

| Preset | Batch Size | Resolution | Max Pixels | Tiled VAE |
|--------|-----------|------------|------------|-----------|
| CPU | 1 | 1.0x | 2 MP | False |
| Low (6GB) | 2 | 1.0x | 2 MP | True |
| Medium (6-12GB) | 4 | 1.0x | 6 MP | False |
| High (>12GB) | 6 | 1.0x | 8 MP | False |
| Cloud | 8 | 1.0x | 6 MP | False |

**Sources:** [ai_diffusion/settings.py:126-130](), [ai_diffusion/model/connection.py:43-59]()

When a preset is selected, the corresponding values are automatically applied to the individual settings. Changing any individual setting switches the preset to "Custom". The `apply_performance_preset()` method handles the mapping logic [ai_diffusion/model/connection.py:43-59]().

---

## Interface Settings

The `InterfaceSettings` tab configures UI behavior, language, and result application behavior.

**Apply Behavior Options**

The interface provides granular control over how generated images are applied to the canvas via `ApplyBehavior` and `ApplyRegionBehavior` enums:

| Setting | Options | Description |
|---------|---------|-------------|
| Apply Behavior | Replace / New Layer / Layer Above Active | How result images are placed [ai_diffusion/settings.py:51-55]() |
| Apply Region Behavior | Don't Update / Replace / Layer Group / Group+Mask / Group (visible) | How regional results are organized [ai_diffusion/settings.py:57-63]() |

**Sources:** [ai_diffusion/settings.py:51-63](), [ai_diffusion/ui/settings.py:719-728]()

---

## Initial Setup Wizard

The `InitialSetupWidget` provides a first-time setup experience when `settings.server_mode` is `ServerMode.undefined`. It presents three options: Online Service, Local Managed Server, and Custom ComfyUI.

**Sources:** [ai_diffusion/ui/settings.py:62-134]()

---

## Settings Data Model

The `Settings` class (in `ai_diffusion/settings.py`) provides the data model for all configuration values. It uses a custom attribute system with metadata for each setting.

**Settings Class Architecture**

```mermaid
classDiagram
    class Settings {
        +dict~str,Any~ _values
        +Path default_path
        +restore()
        +save(path)
        +load(path)
        +signal changed(str, object)
    }
    
    class Setting {
        +str name
        +Any default
        +str desc
        +str help
        +items items
        +str_to_enum(s)
    }
    
    Settings "1" --> "*" Setting: declares as class attributes
    Setting --> ServerMode: used in _server_mode
    Setting --> ServerBackend: used in _server_backend
```

**Sources:** [ai_diffusion/settings.py:142-162](), [ai_diffusion/settings.py:163-551]()

**Settings Persistence**

Settings are stored as JSON in `user_data_dir/settings.json`. The `save()` method serializes values, and `load()` restores them, converting string enum names back to enum instances using `Setting.str_to_enum()` [ai_diffusion/settings.py:150-161]().

**Sources:** [ai_diffusion/settings.py:507-533]()

---

## Settings Widget Base Classes

The settings UI uses specialized widget classes that wrap Qt controls with setting-specific behavior.

| Widget Class | Wraps | Use Case |
|-------------|-------|----------|
| SliderSetting | QSlider + QLabel | Numeric ranges [ai_diffusion/ui/settings_widgets.py:152-192]() |
| SpinBoxSetting | QSpinBox | Integer inputs [ai_diffusion/ui/settings_widgets.py:208-226]() |
| ComboBoxSetting | QComboBox | Predefined options [ai_diffusion/ui/settings_widgets.py:229-239]() |
| SwitchSetting | SwitchWidget | Boolean toggles [ai_diffusion/ui/settings_widgets.py:282-311]() |
| FileListSetting | QWidget + QCheckBoxes | Multiple file selection [ai_diffusion/ui/settings_widgets.py:154-205]() |

**Sources:** [ai_diffusion/ui/settings_widgets.py:1-311]()

---

# Page: Style Management UI

# Style Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/presets/samplers.json](ai_diffusion/presets/samplers.json)
- [ai_diffusion/settings.py](ai_diffusion/settings.py)
- [ai_diffusion/style.py](ai_diffusion/style.py)
- [ai_diffusion/styles/anime-illustrious.json](ai_diffusion/styles/anime-illustrious.json)
- [ai_diffusion/styles/anime-noobai-xl.json](ai_diffusion/styles/anime-noobai-xl.json)
- [ai_diffusion/styles/cinematic-photo-xl.json](ai_diffusion/styles/cinematic-photo-xl.json)
- [ai_diffusion/styles/cinematic-photo-zimage.json](ai_diffusion/styles/cinematic-photo-zimage.json)
- [ai_diffusion/styles/cinematic-photo.json](ai_diffusion/styles/cinematic-photo.json)
- [ai_diffusion/styles/digital-artwork-xl.json](ai_diffusion/styles/digital-artwork-xl.json)
- [ai_diffusion/styles/digital-artwork.json](ai_diffusion/styles/digital-artwork.json)
- [ai_diffusion/styles/edit-flux2.json](ai_diffusion/styles/edit-flux2.json)
- [ai_diffusion/ui/server.py](ai_diffusion/ui/server.py)
- [ai_diffusion/ui/settings.py](ai_diffusion/ui/settings.py)
- [ai_diffusion/ui/settings_widgets.py](ai_diffusion/ui/settings_widgets.py)
- [ai_diffusion/ui/style.py](ai_diffusion/ui/style.py)
- [ai_diffusion/ui/theme.py](ai_diffusion/ui/theme.py)
- [tests/test_settings.py](tests/test_settings.py)

</details>



## Purpose and Scope

This document describes the Style Management UI system, which provides the user interface for creating, editing, and managing style presets. Style presets encapsulate all model-related configuration (checkpoint, LoRAs, sampler settings, prompts) that define how images are generated. The Style Management UI is primarily implemented in the **StylePresets** tab of the Settings dialog.

For information about the underlying Style data model and persistence, see [Style and Sampler Presets](#6.4). For the main Settings dialog structure, see [Settings and Configuration UI](#5.4).

## Architecture Overview

The Style Management UI is built around three major widget hierarchies centered on the `StylePresets` class defined in [ai_diffusion/ui/style.py:580-642]().

Title: Style Management UI Entity Association
```mermaid
graph TB
    SettingsDialog["SettingsDialog<br/>ai_diffusion.ui.settings.SettingsDialog"]
    StylePresets["StylePresets<br/>ai_diffusion.ui.style.StylePresets"]
    
    subgraph "Style Selection and Control"
        StyleList["_style_list<br/>QComboBox"]
        CreateBtn["_create_style_button"]
        DuplicateBtn["_duplicate_style_button"]
        DeleteBtn["_delete_style_button"]
    end
    
    subgraph "Checkpoint Configuration"
        CheckpointSelect["_checkpoint_select<br/>ComboBoxSetting"]
        CheckpointWarning["_checkpoint_warning<br/>QLabel"]
        CheckpointAdvanced["Advanced Section<br/>ai_diffusion.ui.settings_widgets.ExpanderButton"]
        ArchSelect["_arch_select"]
        VaeSelect["_vae"]
        ClipSkip["_clip_skip"]
        ResolutionSpin["_resolution_spin"]
    end
    
    subgraph "LoRA Management"
        LoraListWidget["LoraList<br/>ai_diffusion.ui.style.LoraList"]
        LoraItems["LoraItem<br/>ai_diffusion.ui.style.LoraItem"]
        AddBtn["_add_button"]
    end
    
    subgraph "Sampler Configuration"
        DefaultSampler["_default_sampler<br/>ai_diffusion.ui.style.SamplerWidget"]
        LiveSampler["_live_sampler<br/>ai_diffusion.ui.style.SamplerWidget"]
    end
    
    subgraph "Data Entities"
        StylesCollection["Styles<br/>ai_diffusion.style.Styles"]
        CurrentStyle["Style<br/>ai_diffusion.style.Style"]
        SamplerPresetsInstance["SamplerPresets<br/>ai_diffusion.style.SamplerPresets"]
    end
    
    SettingsDialog --> StylePresets
    StylePresets --> StyleList
    StylePresets --> CreateBtn
    StylePresets --> CheckpointSelect
    StylePresets --> LoraListWidget
    LoraListWidget --> LoraItems
    StylePresets --> DefaultSampler
    StylePresets --> LiveSampler
    
    StyleList -.reads.-> StylesCollection
    StylePresets -.binds.-> CurrentStyle
    DefaultSampler -.uses.-> SamplerPresetsInstance
```
**Sources:** [ai_diffusion/ui/style.py:580-977](), [ai_diffusion/ui/settings.py:917-925]()

## StylePresets Tab Structure

The `StylePresets` class extends `SettingsTab` and serves as the main container. It implements a read/write pattern where UI changes are persisted to the current style file.

### Style Selection Controls
The top section allows managing the active style. The list is populated from `Styles.list().filtered()`, which returns user-created styles and optionally built-in styles based on `settings.show_builtin_styles` [ai_diffusion/ui/style.py:813-826]().

| Widget | Type | Purpose |
|--------|------|---------|
| `_style_list` | `QComboBox` | Dropdown to select current style [ai_diffusion/ui/style.py:590]() |
| `_create_style_button` | `QToolButton` | Create new style from current checkpoint [ai_diffusion/ui/style.py:612]() |
| `_duplicate_style_button` | `QToolButton` | Duplicate current style [ai_diffusion/ui/style.py:618]() |
| `_delete_style_button` | `QToolButton` | Delete current style file [ai_diffusion/ui/style.py:623]() |

### Built-in Style Protection
Built-in styles (located in the plugin's `styles/` directory) are read-only. The UI displays a warning message and disables editing widgets when a built-in style is selected via `_show_builtin_info()` [ai_diffusion/ui/style.py:912-924]().

**Sources:** [ai_diffusion/ui/style.py:580-650](), [ai_diffusion/ui/style.py:912-924]()

## Checkpoint and Model Selection

### Checkpoint Selection Widget
The checkpoint selector uses `ComboBoxSetting` [ai_diffusion/ui/settings_widgets.py:236]() with a `FileFilter` model that displays available checkpoints from `root.files.checkpoints`.

### Checkpoint Validation and Warnings
The `_set_checkpoint_warning()` method validates the selected checkpoint and displays warnings for missing resources or unsupported architectures [ai_diffusion/ui/style.py:828-863](). It also handles specialized icons for different architectures like Flux, SDXL, and SD1.5 via `theme.checkpoint_icon` [ai_diffusion/ui/theme.py:56-95]().

```python
def _set_checkpoint_warning(self):
    self._checkpoint_warning.setVisible(False)
    if client := root.connection.client_if_connected:
        warn = []
        preferred_cp = self.current_style.preferred_checkpoint(client.models.checkpoints.keys())
        file = root.files.checkpoints.find(preferred_cp)
        if file is None:
            warn.append(_("The checkpoint used by this style is not installed."))
        # ... validation logic
```
**Sources:** [ai_diffusion/ui/style.py:828-863](), [ai_diffusion/ui/theme.py:56-95]()

### Advanced Checkpoint Settings
The advanced section contains architecture-specific configuration that is collapsed by default using an `ExpanderButton` [ai_diffusion/ui/settings_widgets.py:30]().

| Setting | Widget | Purpose |
|---------|--------|---------|
| `architecture` | `ComboBoxSetting` | Override auto-detected arch [ai_diffusion/ui/style.py:684]() |
| `vae` | `ComboBoxSetting` | Custom VAE model [ai_diffusion/ui/style.py:702]() |
| `clip_skip` | `SpinBoxSetting` | CLIP layers to skip [ai_diffusion/ui/style.py:705]() |
| `v_prediction_zsnr` | `SwitchSetting` | Enable zero terminal SNR [ai_diffusion/ui/style.py:709]() |
| `self_attention_guidance` | `SwitchSetting` | Enable SAG guidance [ai_diffusion/ui/style.py:714]() |

**Sources:** [ai_diffusion/ui/style.py:681-720](), [ai_diffusion/ui/style.py:925-945]()

## LoRA Management UI

### LoraList Container
`LoraList` manages a dynamic list of `LoraItem` widgets. It implements item reuse to avoid performance costs during frequent list updates [ai_diffusion/ui/style.py:330-478]().

Title: LoRA List Implementation Detail
```mermaid
graph LR
    LoraList["LoraList<br/>ai_diffusion.ui.style.LoraList"]
    AddButton["_add_button<br/>QPushButton"]
    FilterCombo["_filter_combo<br/>QComboBox"]
    ItemsList["_items<br/>list[LoraItem]"]
    LorasModel["_loras<br/>ai_diffusion.files.FileFilter"]
    
    LoraList --> AddButton
    LoraList --> FilterCombo
    LoraList --> ItemsList
    FilterCombo -.updates.-> LorasModel
    AddButton -.triggers.-> AddItem["_add_item()"]
    AddItem -.reuses or creates.-> LoraItem
```

### LoraItem Widget
Each `LoraItem` represents a single LoRA with configurable strength and metadata [ai_diffusion/ui/style.py:52-328](). It includes architecture compatibility warnings via `_warning_icon` [ai_diffusion/ui/style.py:91]().

| Component | Type | Purpose |
|-----------|------|---------|
| `_select` | `QComboBox` | LoRA file selection with autocomplete [ai_diffusion/ui/style.py:77]() |
| `_enabled` | `SwitchWidget` | Toggle LoRA usage [ai_diffusion/ui/style.py:93]() |
| `_strength` | `QSpinBox` | Strength percentage (-400% to 400%) [ai_diffusion/ui/style.py:97]() |
| `_trigger_edit` | `QLineEdit` | Optional trigger words [ai_diffusion/ui/style.py:127]() |

**Sources:** [ai_diffusion/ui/style.py:52-328](), [ai_diffusion/ui/style.py:330-478]()

## Sampler Configuration

### SamplerWidget
The `SamplerWidget` provides a unified interface for configuring sampler presets defined in `samplers.json` [ai_diffusion/presets/samplers.json:1-113](). It is used for both standard and live generation modes [ai_diffusion/ui/style.py:485-578]().

Title: Sampler Widget Data Flow
```mermaid
graph TB
    SamplerWidget["SamplerWidget<br/>ai_diffusion.ui.style.SamplerWidget"]
    PresetCombo["_preset<br/>QComboBox"]
    StepsSlider["_steps<br/>SliderSetting"]
    CfgSlider["_cfg<br/>SliderSetting"]
    
    SamplerPresets["SamplerPresets<br/>ai_diffusion.style.SamplerPresets"]
    
    SamplerWidget --> PresetCombo
    SamplerWidget --> StepsSlider
    SamplerWidget --> CfgSlider
    
    PresetCombo -.populates from.-> SamplerPresets
    PresetCombo -.triggers.-> SelectPreset["_select_preset()"]
    SelectPreset -.updates.-> StepsSlider
    SelectPreset -.updates.-> CfgSlider
```

**Sources:** [ai_diffusion/ui/style.py:485-578](), [ai_diffusion/style.py:314-347](), [ai_diffusion/presets/samplers.json:1-113]()

## Data Flow and Persistence

### Read/Write Cycle
The `StylePresets` tab uses a `SignalBlocker` [ai_diffusion/ui/theme.py:125-134]() and a `_write_guard` boolean to prevent feedback loops during UI updates.

1. **Read**: `_read_style(style)` iterates over `_style_widgets` and sets their `value` property from the `Style` object [ai_diffusion/ui/style.py:946-956]().
2. **Write**: `_write()` iterates over `_style_widgets`, sets attributes on the `Style` object, and calls `style.save()` [ai_diffusion/ui/style.py:958-968]().

### Style Lifecycle Operations
- **Creation**: `_create_style()` uses `Styles.list().create()` to initialize a new JSON file based on the currently selected checkpoint [ai_diffusion/ui/style.py:756-769]().
- **Duplication**: `_duplicate_style()` copies the current style's configuration into a new file [ai_diffusion/ui/style.py:771-779]().
- **Deletion**: `_delete_style()` removes the current style's JSON file via `Styles.list().delete()` [ai_diffusion/ui/style.py:781-789]().

**Sources:** [ai_diffusion/ui/style.py:756-789](), [ai_diffusion/ui/style.py:946-968](), [ai_diffusion/style.py:193-211](), [ai_diffusion/ui/theme.py:125-134]()

---

# Page: Regions and Control UI

# Regions and Control UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/document.py](ai_diffusion/document.py)
- [ai_diffusion/ui/animation.py](ai_diffusion/ui/animation.py)
- [ai_diffusion/ui/control.py](ai_diffusion/ui/control.py)
- [ai_diffusion/ui/generation.py](ai_diffusion/ui/generation.py)
- [ai_diffusion/ui/live.py](ai_diffusion/ui/live.py)
- [ai_diffusion/ui/region.py](ai_diffusion/ui/region.py)
- [ai_diffusion/ui/upscale.py](ai_diffusion/ui/upscale.py)
- [ai_diffusion/ui/widget.py](ai_diffusion/ui/widget.py)

</details>



This page documents the user interface components for managing **regions** and **control layers** within the plugin. Regions allow users to define sub-areas of the image with area-specific text prompts, while control layers provide spatial guidance through ControlNet and IP-Adapter. These UI components provide visual controls for creating, editing, and linking regions to Krita layers, and for configuring control layer parameters.

For the underlying region and control logic (including `process_regions` and workflow integration), see [Control and Regional Conditioning](#8). For the core Model system that manages region and control state, see [Model State and Document Integration](#4.1).

## System Overview

The Regions and Control UI system consists of two parallel subsystems:

1. **Region UI**: Manages text prompts for spatial areas linked to Krita layers.
2. **Control UI**: Manages ControlNet and IP-Adapter layers for spatial guidance.

Both systems share a common architectural pattern: a list-based model (`ControlLayerList`, `RootRegion`) with corresponding list widgets (`ControlListWidget`, `RegionPromptWidget`) that manage individual item widgets (`ControlWidget`, `ActiveRegionWidget`/`InactiveRegionWidget`).

### UI Architecture Diagram

Title: Regions and Control UI Architecture
```mermaid
graph TB
    subgraph "Model Layer"
        RootRegion["RootRegion<br/>(region.py)"]
        Region["Region<br/>(region.py)"]
        ControlLayerList["ControlLayerList<br/>(control.py)"]
        ControlLayer["ControlLayer<br/>(control.py)"]
        
        RootRegion -->|"contains list"| Region
        RootRegion -->|"has"| ControlLayerList
        Region -->|"has"| ControlLayerList
        ControlLayerList -->|"contains list"| ControlLayer
    end
    
    subgraph "UI Layer"
        RegionPromptWidget["RegionPromptWidget<br/>(ui/region.py)"]
        ActiveRegionWidget["ActiveRegionWidget<br/>(ui/region.py)"]
        InactiveRegionWidget["InactiveRegionWidget<br/>(ui/region.py)"]
        ControlListWidget["ControlListWidget<br/>(ui/control.py)"]
        ControlWidget["ControlWidget<br/>(ui/control.py)"]
    end
    
    subgraph "Krita Integration"
        Layer["Layer<br/>(layer.py)"]
        LayerManager["LayerManager<br/>(layer.py)"]
    end
    
    RegionPromptWidget -->|"displays"| RootRegion
    RegionPromptWidget -->|"creates"| ActiveRegionWidget
    RegionPromptWidget -->|"creates"| InactiveRegionWidget
    ActiveRegionWidget -->|"edits"| Region
    ActiveRegionWidget -->|"edits"| RootRegion
    ControlListWidget -->|"displays"| ControlLayerList
    ControlListWidget -->|"creates"| ControlWidget
    ControlWidget -->|"edits"| ControlLayer
    
    Region -->|"links via QUuid"| Layer
    ControlLayer -->|"references via layer_id"| Layer
    RootRegion -->|"accesses via _model"| LayerManager
```

**Sources:** [ai_diffusion/model/region.py:25-45](), [ai_diffusion/model/control.py:20-213](), [ai_diffusion/ui/region.py:33-486](), [ai_diffusion/ui/control.py:28-320]()

## Region System Architecture

### Core Region Classes

The region system is built on two primary classes that inherit from `ObservableProperties` to support reactive UI binding and persistence.

| Class | Purpose | Key Properties | Location |
|-------|---------|----------------|----------|
| `RootRegion` | Root container for all regions; provides global prompts and global control layers. | `positive`, `negative`, `control`, `active` | [ai_diffusion/model/region.py:149-170]() |
| `Region` | Individual region linked to layer(s); provides area-specific prompts and controls. | `positive`, `layer_ids`, `control` | [ai_diffusion/model/region.py:25-40]() |

**Sources:** [ai_diffusion/model/region.py:25-170]()

### Layer Linking Mechanism

Regions link to Krita layers via `QUuid` identifiers. These are persisted as comma-separated strings in the `layer_ids` property [ai_diffusion/model/region.py:33](). The linking supports three modes defined by the `RegionLink` enum: `direct`, `indirect` (via parent group), or `any` [ai_diffusion/model/region.py:19-22]().

**Key Methods:**

| Method | Class | Purpose | Location |
|--------|-------|---------|----------|
| `link(layer)` | `Region` | Add layer ID to region's internal list. | [ai_diffusion/model/region.py:84-86]() |
| `unlink(layer)` | `Region` | Remove layer ID from region's internal list. | [ai_diffusion/model/region.py:88-90]() |
| `is_linked(layer, mode)` | `Region` | Check if layer or its parent is linked. | [ai_diffusion/model/region.py:92-100]() |
| `link_target(layer)` | `Region` (static) | Determine if a layer or its parent group should be the link target. | [ai_diffusion/model/region.py:133-140]() |

**Sources:** [ai_diffusion/model/region.py:19-140]()

### Active Region Management

`RootRegion` tracks the currently active region based on Krita's active layer selection. It connects to `LayerManager.active_changed` to trigger updates [ai_diffusion/model/region.py:179]().

Title: Region Selection Data Flow
```mermaid
sequenceDiagram
    participant User
    participant Krita as "Krita (Node Selection)"
    participant LM as "LayerManager (layer.py)"
    participant RR as "RootRegion (region.py)"
    participant UI as "ActiveRegionWidget (ui/region.py)"
    
    User->>Krita: Selects Layer
    Krita->>LM: active_changed signal
    LM->>RR: _update_active()
    RR->>RR: find_linked(active_layer)
    RR->>RR: set active property
    RR->>UI: Update displayed content
```

**Sources:** [ai_diffusion/model/region.py:179-204](), [ai_diffusion/model/region.py:307-310]()

## Control Layer System Architecture

### ControlLayer and ControlLayerList

The control system manages spatial guidance through `ControlMode` types like `depth`, `canny`, or `reference` (IP-Adapter).

| Class | Purpose | Key Properties | Location |
|-------|---------|----------------|----------|
| `ControlLayer` | Single control layer configuration. | `mode`, `layer_id`, `strength`, `start`, `end` | [ai_diffusion/model/control.py:20-52]() |
| `ControlLayerList` | Container managing a list of `ControlLayer` objects. | `controls` (list) | [ai_diffusion/model/control.py:213-220]() |

**Sources:** [ai_diffusion/model/control.py:20-220]()

### Control Layer Validation

`ControlLayer` performs real-time validation to ensure the connected server supports the selected mode for the current model architecture.

Title: Control Support Validation Logic
```mermaid
flowchart TD
    Start["ControlLayer._update_is_supported()"] --> CheckConn{"Connected to Server?"}
    CheckConn -->|No| Default["is_supported = True"]
    CheckConn -->|Yes| CheckArch["Check model architecture (Arch)"]
    
    CheckArch --> IsIP{"mode.is_ip_adapter?"}
    IsIP -->|Yes| CheckClip["Check ClipVision model availability"]
    CheckClip -->|Missing| ErrorCV["error_text = 'Missing ClipVision'"]
    
    IsIP -->|No| IsCN{"mode.is_control_net?"}
    IsCN -->|Yes| CheckCN["Check ControlNet model availability"]
    CheckCN -->|Missing| ErrorCN["error_text = 'ControlNet not installed'"]
    
    ErrorCV --> Fail["is_supported = False"]
    ErrorCN --> Fail
```

**Sources:** [ai_diffusion/model/control.py:142-171]()

### Control Presets System

`ControlPresets` manages the interpolation of `strength` and `range` (denoising steps) based on a simple 0-4 slider value in the UI [ai_diffusion/model/control.py:86-98]().

| Method | Purpose | Location |
|--------|---------|----------|
| `interpolate(mode, arch, value)` | Computes exact strength/range from a 0.0-1.0 float. | [ai_diffusion/model/control.py:313-329]() |
| `_set_values_from_preset()` | Applies interpolated values to the `ControlLayer`. | [ai_diffusion/model/control.py:92-97]() |

**Sources:** [ai_diffusion/model/control.py:92-329]()

## UI Components

### RegionPromptWidget

This widget acts as the primary list manager for regions. It dynamically creates `ActiveRegionWidget` for the selected region and `InactiveRegionWidget` for others [ai_diffusion/ui/region.py:486-515](). It handles the recursive hierarchy by listening to `root.active_changed` and rebuilding the list to move the active region to the top [ai_diffusion/ui/region.py:532-545]().

**Sources:** [ai_diffusion/ui/region.py:486-571]()

### ActiveRegionWidget

The main editor for region prompts. It includes:
- **Positive Prompt**: `TextPromptWidget` for regional text [ai_diffusion/ui/region.py:133]().
- **Negative Prompt**: Only visible for the `RootRegion` [ai_diffusion/ui/region.py:137]().
- **Linking Controls**: Buttons to link/unlink the active Krita layer [ai_diffusion/ui/region.py:112-118]().
- **Validation Messages**: Displays a "No region" state when the active layer is not linked [ai_diffusion/ui/region.py:141-163]().
- **Translation**: Integration with the translation system for prompts via `_language_button` [ai_diffusion/ui/region.py:182-185]().

**Sources:** [ai_diffusion/ui/region.py:89-185]()

### ControlWidget

The UI for a single `ControlLayer`. It features a "Main Bar" for quick access and an "Extended Panel" for fine-tuning.

- **Mode Select**: `QComboBox` populated with `ControlMode` values and corresponding icons [ai_diffusion/ui/control.py:41-45]().
- **Layer Select**: Populated with available layers from the `Model` via `LayerManager` [ai_diffusion/ui/control.py:47-53]().
- **Preset Slider**: A `QSlider` (0 to `max_preset_value`) for quick strength adjustment [ai_diffusion/ui/control.py:55-64]().
- **Validation**: Displays `error_text` in yellow if the control mode is not supported by the current backend/architecture [ai_diffusion/ui/control.py:66-69]().
- **Generate Button**: Triggers the `generate()` method on `ControlLayer` to run preprocessors [ai_diffusion/ui/control.py:71-74]().
- **IntervalSlider**: Used for manual "Range" (start/end) configuration in the extended panel [ai_diffusion/ui/control.py:156-161]().

**Sources:** [ai_diffusion/ui/control.py:28-161]()

## Workspace Integration

The region and control UI is integrated across different generation modes:

- **Live Workspace**: Uses `ActiveRegionWidget` in "slim" mode (compact layout) and displays a `ControlListWidget` for real-time guidance [ai_diffusion/ui/live.py:21-22, 203-220]().
- **Animation Workspace**: Integrates `ControlListWidget` for managing guidance layers during video generation [ai_diffusion/ui/animation.py:79-80]().
- **Upscale Workspace**: Displays a summary of active regions and warnings if regional conditioning is missing for tiled upscaling [ai_diffusion/ui/upscale.py:306-322]().

**Sources:** [ai_diffusion/ui/live.py:203-220](), [ai_diffusion/ui/animation.py:79-80](), [ai_diffusion/ui/upscale.py:306-322]()

---

# Page: Text Processing and Autocomplete

# Text Processing and Autocomplete

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/document.py](ai_diffusion/document.py)
- [ai_diffusion/model/connection.py](ai_diffusion/model/connection.py)
- [ai_diffusion/model/custom_workflow.py](ai_diffusion/model/custom_workflow.py)
- [ai_diffusion/model/jobs.py](ai_diffusion/model/jobs.py)
- [ai_diffusion/model/model.py](ai_diffusion/model/model.py)
- [ai_diffusion/model/region.py](ai_diffusion/model/region.py)
- [ai_diffusion/model/root.py](ai_diffusion/model/root.py)
- [ai_diffusion/model/updates.py](ai_diffusion/model/updates.py)
- [ai_diffusion/tags/Danbooru NSFW.csv](ai_diffusion/tags/Danbooru NSFW.csv)
- [ai_diffusion/tags/Danbooru.csv](ai_diffusion/tags/Danbooru.csv)
- [ai_diffusion/tags/README.md](ai_diffusion/tags/README.md)
- [ai_diffusion/tags/e621 NSFW.csv](ai_diffusion/tags/e621 NSFW.csv)
- [ai_diffusion/tags/e621.csv](ai_diffusion/tags/e621.csv)
- [ai_diffusion/text.py](ai_diffusion/text.py)
- [ai_diffusion/ui/animation.py](ai_diffusion/ui/animation.py)
- [ai_diffusion/ui/autocomplete.py](ai_diffusion/ui/autocomplete.py)
- [ai_diffusion/ui/control.py](ai_diffusion/ui/control.py)
- [ai_diffusion/ui/generation.py](ai_diffusion/ui/generation.py)
- [ai_diffusion/ui/live.py](ai_diffusion/ui/live.py)
- [ai_diffusion/ui/region.py](ai_diffusion/ui/region.py)
- [ai_diffusion/ui/upscale.py](ai_diffusion/ui/upscale.py)
- [ai_diffusion/ui/widget.py](ai_diffusion/ui/widget.py)
- [tests/test_text.py](tests/test_text.py)

</details>



This document covers the text processing utilities and autocomplete system used for prompt handling in the plugin. It includes Unicode conversion for Qt integration, prompt syntax parsing (LoRAs, layers, wildcards, comments), attention weight editing, and the autocomplete UI for tags, LoRAs, and layers.

For information about how prompts are encoded and used in workflow generation, see [Conditioning and Prompt Processing](3.3). For the UI widgets that display prompt text fields, see [Generation Workspaces](5.2) and [Regions and Control UI](5.6).

---

## Text Encoding and Unicode Handling

The plugin must convert between Python's native UTF-8 string indices and Qt's UTF-16 `QString` character positions. This is necessary because Qt widgets like `QTextCursor` operate on UTF-16 code units, while Python string operations use Unicode code points. The conversion is critical for autocomplete cursor positioning and text manipulation.

```mermaid
graph LR
    ["Python str<br/>(UTF-8/Unicode)"] -- "char16_index_to_str_index" --> ["QString<br/>(UTF-16)"]
    ["QString<br/>(UTF-16)"] -- "str_index_to_char16_index" --> ["Python str<br/>(UTF-8/Unicode)"]
    
    ["QTextCursor"] -- ".position()" --> ["QString<br/>(UTF-16)"]
    ["QString<br/>(UTF-16)"] -- ".setPosition()" --> ["QTextCursor"]
```

**Text Encoding Conversion Functions**

| Function | Purpose | Example |
|----------|---------|---------|
| `char16_len(text)` | Calculate UTF-16 length of string | `char16_len("😀")` → `2` [ai_diffusion/text.py:19-20]() |
| `char16_index_to_str_index(text, c16_index)` | Convert UTF-16 index to Python str index | For `"a😀b"`, index 3 → 2 [ai_diffusion/text.py:23-27]() |
| `str_index_to_char16_index(text, index)` | Convert Python str index to UTF-16 index | For `"a😀b"`, index 2 → 3 [ai_diffusion/text.py:30-31]() |

The functions handle multi-byte characters like emojis and CJK characters correctly. For example, the emoji "😀" occupies 2 UTF-16 code units but 1 Python character position.

Sources: [ai_diffusion/text.py:15-32](), [tests/test_text.py:22-68]()

---

## Prompt Syntax Processing

The system processes several special syntaxes within prompt text to extract structured information and enable advanced features.

```mermaid
graph TB
    ["Raw Prompt Text"] --> ["strip_prompt_comments<br/>Remove # comments"]
    ["strip_prompt_comments"] --> ["eval_wildcards<br/>Resolve {a|b|c} choices"]
    ["eval_wildcards"] --> ["extract_loras<br/>Parse &lt;lora:name:strength&gt;"]
    ["extract_loras"] --> ["extract_layers<br/>Parse &lt;layer:name&gt;"]
    ["extract_layers"] --> ["merge_prompt<br/>Combine with style prompt"]
    
    ["merge_prompt"] --> ["Final Prompt"]
    ["extract_loras"] --> ["list[LoraInput]"]
    ["extract_layers"] --> ["dict[str, int]"]
```

### Comment Stripping

Comments are indicated by `#` characters and extend to the end of the line. Comments can be escaped with `\#` to include literal hash symbols in the prompt. Hex color codes (e.g., `#FF5733`) are specifically ignored by the comment regex `pattern_comment` to prevent accidental stripping.

The `strip_prompt_comments` function removes comments while preserving escaped hashes and colors:

- `"Hello # this is a comment"` → `"Hello"`
- `"Hello \# this is no comment"` → `"Hello # this is no comment"`
- `"Color #ff5733 # comment"` → `"Color #ff5733"`

Sources: [ai_diffusion/text.py:48-60](), [tests/test_text.py:71-96]()

### Prompt Merging

The `merge_prompt` function combines user prompts with style prompts, supporting language directives and template substitution:

| Input | Style Prompt | Language | Result |
|-------|-------------|----------|--------|
| `"a"` | `"b"` | `""` | `"a, b"` |
| `"a"` | `"b {prompt} c"` | `""` | `"b a c"` |
| `"a"` | `"b"` | `"zh"` | `"lang:zh a lang:en , b"` |
| `""` | `"b"` | `"zh"` | `"b"` |

The function handles the `{prompt}` placeholder for template-based styles and wraps non-English prompts with language directives to assist translation models.

Sources: [ai_diffusion/text.py:63-72](), [tests/test_text.py:98-122]()

### LoRA Extraction

LoRAs are specified using the syntax `<lora:name:strength>` where `name` matches a LoRA file and `strength` is an optional float value.

```mermaid
graph LR
    ["&lt;lora:stylename:0.7&gt; a cat"] --> ["pattern_lora regex"]
    ["pattern_lora regex"] -- "match[1] = 'stylename'" --> ["Lookup in FileCollection"]
    ["pattern_lora regex"] -- "match[2] = '0.7'" --> ["Parse strength"]
    
    ["lora_files: FileCollection"] --> ["Lookup in FileCollection"]
    ["Lookup in FileCollection"] -- "found" --> ["LoraInput(file_id, 0.7)"]
    ["Lookup in FileCollection"] -- "not found" --> ["PluginError: LoRA not found"]
    
    ["LoraInput"] --> ["Result: ('a cat', [LoraInput(...)])"]
```

The `extract_loras` function:
- Matches against LoRA filenames or normalized names (case-insensitive) [ai_diffusion/text.py:80-88]().
- Supports folder paths with `/` or `\` [ai_diffusion/text.py:45]().
- Reads default strength from file metadata (key: `lora_strength`) if not specified in the tag [ai_diffusion/text.py:95-98]().
- Removes the `<lora:...>` tag from the prompt text [ai_diffusion/text.py:107-108]().
- Returns cleaned prompt and list of `LoraInput` objects.

Sources: [ai_diffusion/text.py:37-52](), [ai_diffusion/text.py:75-108](), [tests/test_text.py:124-178]()

### Layer Extraction

Layers are specified using the syntax `<layer:name>` and are associated with specific conditioning inputs during generation.

The `extract_layers` function:
- Matches `<layer:name>` patterns via `pattern_layer` [ai_diffusion/text.py:50]().
- Assigns sequential indices to each unique layer name [ai_diffusion/text.py:118-120]().
- The `replace_layers` function replaces tags with a configurable placeholder (default: `"Picture {}"`) [ai_diffusion/text.py:135-139]().

Example: `"scenery <layer:Background> and cat <layer:Foreground>"` → `("scenery Picture 1 and cat Picture 2", {"Background": 1, "Foreground": 2})`

Sources: [ai_diffusion/text.py:111-139](), [tests/test_text.py:180-207]()

### Wildcard Evaluation

Wildcards use the syntax `{option1|option2|option3}` to randomly select one option using a deterministic seed.

The `eval_wildcards` function:
- Uses the job seed for reproducible randomness via `random.Random(seed)` [ai_diffusion/text.py:143]().
- Supports nested wildcards [ai_diffusion/text.py:150-155]().
- Iterates up to 10 times to fully resolve nested structures [ai_diffusion/text.py:150]().
- Strips whitespace and braces from selected options [ai_diffusion/text.py:148]().

Sources: [ai_diffusion/text.py:142-156](), [tests/test_text.py:209-224]()

---

## Attention Syntax System

The attention system allows users to emphasize or de-emphasize parts of prompts using weighted expressions. It supports explicit weight syntax `(text:weight)` and keyboard shortcuts for quick editing (Ctrl+Up/Down).

### Expression Parsing

The parser handles a recursive grammar represented by `ExprNode` [ai_diffusion/text.py:214-222]().

```mermaid
graph TB
    ["(cat:1.2), dog"] --> ["parse_expr(expression)"]
    ["parse_expr(expression)"] --> ["List of ExprNode"]
    
    ["List of ExprNode"] --> ["ExprNode(type='expr', weight=1.2, children=[Text('cat')])"]
    ["List of ExprNode"] --> ["ExprNode(type='text', value=', dog')"]
```

The `ExprNode` class represents the parsed tree:
- `type`: Either `'text'` or `'expr'`.
- `value`: Text content for leaf nodes.
- `weight`: Numeric weight for expression nodes.
- `children`: List of child nodes for expressions.

Brackets can be `()` or `<>`, where angle brackets are often used for LoRA-style syntax.

Sources: [ai_diffusion/text.py:214-256]()

### Attention Weight Editing

The `edit_attention` function modifies attention weights incrementally:

| Current Text | Direction | Result |
|-------------|-----------|--------|
| `"bar"` | Increase | `"(bar:1.1)"` |
| `"(bar:1.1)"` | Increase | `"(bar:1.2)"` |
| `"(bar:1.1)"` | Decrease | `"bar"` |
| `"(bar:2.0)"` | Increase | `"(bar:2.0)"` (clamped) |
| `"<bar:1.0>"` | Increase | `"<bar:1.1>"` (preserves brackets) |

The function:
- Parses the current expression to determine existing weight [ai_diffusion/text.py:261-266]().
- Adjusts by ±0.1 based on direction [ai_diffusion/text.py:270-271]().
- Clamps weights to range [-2.0, 2.0] [ai_diffusion/text.py:273]().
- Removes wrapping when weight returns to 1.0 (for `()` brackets only) [ai_diffusion/text.py:280-281]().
- Preserves angle brackets `<>` even at weight 1.0 [ai_diffusion/text.py:276]().

Sources: [ai_diffusion/text.py:259-289](), [tests/test_text.py:339-388]()

### Text Selection Utilities

Utilities to select text regions based on cursor position for context-aware editing.

```mermaid
graph TB
    ["Cursor Position"] --> ["select_on_cursor_pos"]
    ["select_on_cursor_pos"] --> ["select_current_parenthesis_block"]
    ["select_current_parenthesis_block"] -- "found (..)" --> ["Return (start, end)"]
    ["select_current_parenthesis_block"] -- "not found" --> ["select_current_word"]
    ["select_current_word"] --> ["Return (start, end)"]
```

**Selection Functions**

| Function | Purpose | Example Input | Cursor | Result |
|----------|---------|---------------|--------|--------|
| `select_current_word` | Select word at cursor | `"foo, bar, baz"` | 5 | `(5, 8)` for `"bar"` [ai_diffusion/text.py:191-205]() |
| `select_current_parenthesis_block` | Select matching `()` or `<>` | `"(foo:1.3), bar"` | 1 | `(0, 9)` for `"(foo:1.3)"` [ai_diffusion/text.py:159-188]() |
| `select_on_cursor_pos` | Try block, fallback to word | Any text | Any | Appropriate range [ai_diffusion/text.py:207-211]() |

Sources: [ai_diffusion/text.py:159-211](), [tests/test_text.py:390-401]()

---

## Autocomplete System

The `PromptAutoComplete` system provides suggestions for tags (from CSV databases), LoRA files, and Krita layer names within the `TextPromptWidget`.

```mermaid
graph TB
    ["TextPromptWidget<br/>(QPlainTextEdit)"] -- "text changed" --> ["PromptAutoComplete"]
    ["PromptAutoComplete"] --> ["Detect Mode"]
    
    ["Detect Mode"] -- "&lt;lora:" --> ["LoRA Completion"]
    ["Detect Mode"] -- "&lt;layer:" --> ["Layer Completion"]
    ["Detect Mode"] -- "else" --> ["Tag Completion"]
    
    ["LoRA Completion"] --> ["FileFilter(root.files.loras)"]
    ["Layer Completion"] --> ["Layer names from document"]
    ["Tag Completion"] --> ["TagListModel (global)"]
    
    ["QCompleter"] -- "Popup with Delegate" --> ["TagCompleterDelegate"]
    ["TagCompleterDelegate"] -- "activated" --> ["_insert_completion"]
```

### Tag Completion

Tags are loaded from CSV files (e.g., `Danbooru.csv`) containing `tag, type, count, aliases`.

**Tag Loading Process**
1. Settings specify active tag files in `settings.tag_files` [ai_diffusion/ui/autocomplete.py:163]().
2. CSV files are loaded from `plugin_dir / "tags"` or `user_data_dir / "tags"` [ai_diffusion/ui/autocomplete.py:169-170]().
3. Tags are parsed, underscores replaced with spaces, and sorted by count [ai_diffusion/ui/autocomplete.py:183-193]().
4. A global `_tag_model` (instance of `TagListModel`) is shared across widgets [ai_diffusion/ui/autocomplete.py:136]().

**TagType Enum Values**
- `general` (0): Blue tint
- `artist` (1): Red tint
- `copyright` (3): Yellow tint
- `character` (4): Green tint
- `meta` (5): Cyan tint

The `TagCompleterDelegate` renders tag names with metadata (source file and count) and type-based background blending [ai_diffusion/ui/autocomplete.py:47-85]().

Sources: [ai_diffusion/ui/autocomplete.py:17-133](), [ai_diffusion/ui/autocomplete.py:160-202]()

### LoRA and Layer Completion

**LoRA Completion Mode**
Triggered when the prefix `<lora:` is detected [ai_diffusion/ui/autocomplete.py:204-210]().
- Uses `FileFilter(root.files.loras)` restricted to available files [ai_diffusion/ui/autocomplete.py:154-155]().
- Appends `>` suffix and inserts trigger words from LoRA metadata (key: `lora_triggers`) if available [ai_diffusion/ui/autocomplete.py:265-271]().

**Layer Completion Mode**
Triggered when the prefix `<layer:` is detected [ai_diffusion/ui/autocomplete.py:211-217]().
- Queries `root.active_model.layers.images` for available layer names [ai_diffusion/ui/autocomplete.py:212]().
- Creates a temporary `QStringListModel` for completion [ai_diffusion/ui/autocomplete.py:213]().

Sources: [ai_diffusion/ui/autocomplete.py:204-243]()

### Completion Insertion

The `_insert_completion` method calculates Python string indices from Qt's UTF-16 cursor positions to safely update the prompt text [ai_diffusion/ui/autocomplete.py:250-263](). It handles escaping parentheses in tag completions to avoid breaking attention syntax [ai_diffusion/ui/autocomplete.py:261]().

Sources: [ai_diffusion/ui/autocomplete.py:250-271]()

---

## Metadata Generation

The `create_img_metadata` function generates PNG metadata in a format compatible with Automatic1111 style tooling for reproducibility.

**Metadata Format**
```
{prompt with LoRAs}
Negative prompt: {negative_prompt}
Steps: {steps}, Sampler: {sampler}, CFG scale: {cfg}, Seed: {seed}, Size: {width}x{height}, Model hash: unknown, Model: {checkpoint}, Denoising strength: {strength}
```

The function embeds LoRAs directly in the prompt as `<lora:name:weight>` tags and includes denoising strength only if it is not 1.0.

Sources: [ai_diffusion/text.py:292-334](), [tests/test_text.py:226-337]()

---

# Page: Resource and Model Management

# Resource and Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [ai_diffusion/backend/comfy_client.py](ai_diffusion/backend/comfy_client.py)
- [ai_diffusion/backend/comfy_workflow.py](ai_diffusion/backend/comfy_workflow.py)
- [ai_diffusion/backend/resources.py](ai_diffusion/backend/resources.py)
- [ai_diffusion/backend/workflow.py](ai_diffusion/backend/workflow.py)
- [ai_diffusion/icons/sd-version-krea2-dark.svg](ai_diffusion/icons/sd-version-krea2-dark.svg)
- [ai_diffusion/icons/sd-version-krea2-light.svg](ai_diffusion/icons/sd-version-krea2-light.svg)
- [ai_diffusion/model/control.py](ai_diffusion/model/control.py)
- [ai_diffusion/presets/models.json](ai_diffusion/presets/models.json)
- [ai_diffusion/styles/flux2-klein.json](ai_diffusion/styles/flux2-klein.json)
- [ai_diffusion/styles/krea2-turbo.json](ai_diffusion/styles/krea2-turbo.json)
- [scripts/docker.py](scripts/docker.py)
- [scripts/docker/Dockerfile](scripts/docker/Dockerfile)
- [scripts/docker/nginx/README.md](scripts/docker/nginx/README.md)
- [scripts/docker/requirements.in](scripts/docker/requirements.in)
- [scripts/docker/requirements.txt](scripts/docker/requirements.txt)
- [scripts/download_models.py](scripts/download_models.py)
- [tests/config.py](tests/config.py)
- [tests/images/adobe_stock.jpg](tests/images/adobe_stock.jpg)
- [tests/test_resources.py](tests/test_resources.py)

</details>



This page documents the resource and model management system, which handles AI model definitions, discovery, verification, and runtime access. The system maintains a registry of hundreds of models across multiple architectures, discovers what's available on the server, and provides filtered access during workflow construction.

For information about server installation and model downloads, see [Server Management](#7). For workflow construction that uses these models, see [Core Workflow Execution System](#3).

---

## System Overview

The resource management system operates in three layers:

1.  **Static Registry**: Model definitions in `models.json` with URLs, paths, and checksums.
2.  **Runtime Discovery**: Query the ComfyUI server to determine which models and custom nodes are actually installed.
3.  **Filtered Access**: Architecture-specific model resolution via `ModelDict` during workflow construction.

Sources: [ai_diffusion/backend/resources.py:1-400](), [ai_diffusion/backend/client.py:216-274](), [ai_diffusion/backend/comfy_client.py:136-242]()

---

## Model Registry Architecture

```mermaid
graph TB
    subgraph "Static Definitions"
        ModelsJSON["models.json<br/>Model entries"]
        SamplersJSON["samplers.json<br/>Sampler configs"]
        
        ModelsJSON --> Required["required_models<br/>List[ModelResource]"]
        ModelsJSON --> Checkpoints["default_checkpoints<br/>List[ModelResource]"]
        ModelsJSON --> Optional["optional_models<br/>List[ModelResource]"]
    end
    
    subgraph "Resource Model Classes"
        ModelResource["ModelResource<br/>name, id, files, alternatives"]
        ModelFile["ModelFile<br/>path, url, sha256"]
        ResourceId["ResourceId<br/>kind, arch, identifier"]
        
        ModelResource --> ModelFile
        ModelResource --> ResourceId
    end
    
    subgraph "Enumerations"
        Arch["Arch enum<br/>sd15, sdxl, flux, flux2_4b, etc"]
        ResourceKind["ResourceKind enum<br/>checkpoint, controlnet, vae, etc"]
    end
    
    subgraph "Helper Functions"
        FindResource["find_resource(ResourceId)"]
        AllModels["all_models()"]
    end
    
    Required --> ModelResource
    Checkpoints --> ModelResource
    Optional --> ModelResource
    
    ResourceId --> Arch
    ResourceId --> ResourceKind
    
    ModelResource --> FindResource
    AllModels --> ModelResource
```

**Registry Structure: From JSON to Runtime Model Objects**

The `models.json` file defines models parsed into `ModelResource` objects. Each resource has a unique `ResourceId` composed of a `ResourceKind`, an architecture (`Arch`), and a string identifier. The registry distinguishes between `required_models` (needed for basic functionality like inpainting/upscaling), `default_checkpoints`, and `optional_models` (like LoRAs and ControlNets).

Sources: [ai_diffusion/backend/resources.py:409-439](), [ai_diffusion/backend/resources.py:508-610](), [ai_diffusion/presets/models.json:2-150]()

---

## Resource Categories and Types

### ResourceKind Enumeration

| Kind | Description | Examples |
|------|-------------|----------|
| `checkpoint` | Diffusion checkpoints | SD1.5, SDXL, Flux models |
| `text_encoder` | CLIP/T5/Qwen encoders | clip_l, t5-xxl, qwen_3_4b |
| `vae` | VAE encoders/decoders | flux_vae, sdxl_vae |
| `controlnet` | ControlNet models | inpaint, depth, pose |
| `lora` | LoRA fine-tuning | hyper, lcm, turbo |
| `upscaler` | Upscaling models | NMKD, OmniSR |
| `inpaint` | Specialized inpainting | MAT, Fooocus |

Sources: [ai_diffusion/backend/resources.py:262-276](), [ai_diffusion/backend/resources.py:51-52]()

### Architecture Support

Each architecture has different capabilities defined as properties on the `Arch` enum. The system uses `Arch.from_string` and `Arch.from_checkpoint_name` to classify models during discovery.

```mermaid
graph LR
    subgraph "Architectures (Arch enum)"
        SD15["sd15<br/>Stable Diffusion 1.5"]
        SDXL["sdxl<br/>Stable Diffusion XL"]
        Flux["flux<br/>Flux.1"]
        Flux2_4b["flux2_4b<br/>Flux 2 Klein 4B"]
        Illu["illu<br/>Illustrious"]
    end
    
    subgraph "Architecture Properties"
        SD15 --> Props1["supports_regions: true<br/>has_controlnet_inpaint: true"]
        SDXL --> Props2["is_sdxl_like: true<br/>supports_lcm: true"]
        Flux --> Props3["is_flux_like: true<br/>supports_cfg: false"]
        Flux2_4b --> Props4["is_flux2: true<br/>supports_edit: true"]
    end
```

Sources: [ai_diffusion/backend/resources.py:81-224]()

---

## Model Discovery and Client Integration

The discovery process queries the ComfyUI server through multiple endpoints to build a picture of available files and custom nodes.

```mermaid
sequenceDiagram
    participant Plugin
    participant ComfyClient
    participant Server["ComfyUI Server"]
    participant ClientModels
    
    Plugin->>ComfyClient: connect(url)
    ComfyClient->>Server: GET /object_info
    Server-->>ComfyClient: node definitions
    
    ComfyClient->>Server: GET folder options (checkpoints, etc)
    Server-->>ComfyClient: file lists
    
    ComfyClient->>Server: POST /api/etn/file_info (Batch Inspection)
    Server-->>ComfyClient: {arch, format, quantization}
    
    ComfyClient->>ClientModels: populate checkpoints, vae, loras, etc
    Plugin->>ClientModels: models available for use
```

**Discovery Flow**

The system uses the External Tooling Nodes (`ETN_LoadImageCache`, etc.) and the `/api/etn/file_info` endpoint to inspect checkpoint metadata (architecture, format, quantization) without loading the full model. This information is stored in `ClientModels` and used by `workflow.py` to select appropriate nodes (e.g., `nunchaku_load_flux_diffusion_model` for quantized Flux).

Sources: [ai_diffusion/backend/comfy_client.py:136-242](), [ai_diffusion/backend/workflow.py:118-147](), [ai_diffusion/backend/resources.py:43-48]()

---

## Model Downloads and Verification

The `download_models.py` script manages the acquisition of required resources. It filters models based on the detected hardware backend (CUDA, DirectML, etc.) using `detect_backend()`.

```python
# From scripts/download_models.py
def _match_backend(model: ModelResource, backend: ModelRequirements):
    if backend is ModelRequirements.cuda:
        return model.requirements not in [ModelRequirements.cuda_fp4, ModelRequirements.no_cuda]
    # ... filtering logic
```

### Verification
Each `ModelFile` includes a SHA256 checksum in `models.json`. The download script performs atomic writes using `.part` files and can verify existing files using the `--check` mode.

Sources: [scripts/download_models.py:46-71](), [scripts/download_models.py:142-149](), [scripts/download_models.py:206-211](), [ai_diffusion/presets/models.json:13-14]()

---

## Style and Sampler Presets

### Style System
Styles combine checkpoint selection, sampling parameters, and prompt modifications into reusable presets. The `Style` class tracks preferred checkpoints and sampling configurations.

Sources: [ai_diffusion/backend/workflow.py:65-78](), [ai_diffusion/model/control.py:94-100]()

### Sampler Presets
Sampler configurations are managed by `SamplerPresets`. These configurations map high-level names to specific ComfyUI samplers and schedulers.

```mermaid
graph LR
    subgraph "Sampler Configuration"
        SJ["samplers.json"] --> SP["SamplerPresets class"]
        SP --> P1["'Default - DPM++ 2M'<br/>sampler: dpmpp_2m<br/>scheduler: karras"]
        SP --> P2["'Flux - Euler simple'<br/>sampler: euler<br/>scheduler: simple"]
    end
```

Sources: [ai_diffusion/backend/workflow.py:69-75](), [ai_diffusion/backend/api.py:157-164]()

---

## Detailed Resource Management Pages

The following child pages provide deep technical documentation on specific sub-systems:

- **[Resource Registry and Model Definitions](#6.1)**: Details on the `ModelResource` class, `ResourceKind`, `Arch` enum, and the structure of `models.json`.
- **[Model Discovery and Client Integration](#6.2)**: Deep dive into `ClientModels`, `ModelDict`, and how the plugin discovers available models from the server.
- **[Model Downloads and Verification](#6.3)**: Technical details of the `download_models.py` script, SHA256 verification, and hardware backend detection.
- **[Style and Sampler Presets](#6.4)**: Comprehensive guide to the `Style` system, `SamplerPresets`, and `samplers.json` configuration.

---

# Page: Resource Registry and Model Definitions

# Resource Registry and Model Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [ai_diffusion/backend/comfy_client.py](ai_diffusion/backend/comfy_client.py)
- [ai_diffusion/backend/comfy_workflow.py](ai_diffusion/backend/comfy_workflow.py)
- [ai_diffusion/backend/resources.py](ai_diffusion/backend/resources.py)
- [ai_diffusion/backend/workflow.py](ai_diffusion/backend/workflow.py)
- [ai_diffusion/files.py](ai_diffusion/files.py)
- [ai_diffusion/icons/sd-version-krea2-dark.svg](ai_diffusion/icons/sd-version-krea2-dark.svg)
- [ai_diffusion/icons/sd-version-krea2-light.svg](ai_diffusion/icons/sd-version-krea2-light.svg)
- [ai_diffusion/model/control.py](ai_diffusion/model/control.py)
- [ai_diffusion/presets/models.json](ai_diffusion/presets/models.json)
- [ai_diffusion/styles/flux2-klein.json](ai_diffusion/styles/flux2-klein.json)
- [ai_diffusion/styles/krea2-turbo.json](ai_diffusion/styles/krea2-turbo.json)
- [scripts/docker.py](scripts/docker.py)
- [scripts/docker/Dockerfile](scripts/docker/Dockerfile)
- [scripts/docker/nginx/README.md](scripts/docker/nginx/README.md)
- [scripts/docker/requirements.in](scripts/docker/requirements.in)
- [scripts/docker/requirements.txt](scripts/docker/requirements.txt)
- [scripts/download_models.py](scripts/download_models.py)
- [tests/config.py](tests/config.py)
- [tests/images/adobe_stock.jpg](tests/images/adobe_stock.jpg)
- [tests/test_files.py](tests/test_files.py)
- [tests/test_resources.py](tests/test_resources.py)

</details>



This page documents the resource registry system that defines all AI models, ControlNets, VAEs, and other resources used by the plugin. The registry is defined in `ai_diffusion/resources.py` and backed by the `models.json` structure, providing the source of truth for model availability, download locations, and integrity verification.

For information about how these resources are discovered at runtime from the server, see [Model Discovery and Client Integration](#6.2). For details on the download process, see [Model Downloads and Verification](#6.3).

## Resource Categories

The registry organizes resources into top-level categories, each serving a distinct purpose in the plugin's lifecycle. These are exposed via the `resources` module as specific collections.

### Registry Taxonomy Diagram
Title: "Resource Registry Taxonomy"
```mermaid
graph TB
    Registry["ai_diffusion/presets/models.json<br/>Resource Registry"]
    
    Required["required_models<br/>Essential for setup"]
    Checkpoints["default_checkpoints<br/>Base diffusion models"]
    Upscale["upscale_models<br/>Super-resolution models"]
    Optional["optional_models<br/>Feature-specific controls"]
    Prefetch["prefetch_models<br/>Lazy-loaded dependencies"]
    Deprecated["deprecated_models<br/>Backward compatibility"]
    
    Registry --> Required
    Registry --> Checkpoints
    Registry --> Upscale
    Registry --> Optional
    Registry --> Prefetch
    Registry --> Deprecated
    
    Required --> |"Arch: all"| CLIP["CLIP Vision<br/>NMKD Upscaler"]
    Required --> |"Arch: flux"| FluxEnc["T5-XXL<br/>Clip-L"]
    
    Checkpoints --> |"Arch: sd15"| SD15["Serenity<br/>DreamShaper"]
    Checkpoints --> |"Arch: flux2_4b"| Flux2["Flux 2 Klein"]
    
    Optional --> |"Kind: controlnet"| CN["Canny, Depth<br/>Inpaint, Blur"]
    Optional --> |"Kind: ip_adapter"| IPA["FaceID<br/>Reference"]
```
**Sources:** [ai_diffusion/backend/resources.py:27-118](), [ai_diffusion/presets/models.json:2-197]()

### Category Definitions

| Collection | Category in JSON | Purpose | Installation Timing |
|------------|------------------|---------|-------------------|
| `required_models` | `required` | Essential for core functionality (CLIP, basic upscalers, Flux encoders) | Installed during server setup |
| `default_checkpoints` | `checkpoints` | Recommended base models for different architectures | User-selected in settings |
| `upscale_models` | `upscale` | High-quality upscaling models beyond default | Downloaded on demand |
| `optional_models` | `optional` | ControlNet, IP-Adapter, and Face models | Downloaded when enabling specific modes |
| `prefetch_models` | `prefetch` | Models needed by preprocessors | Downloaded lazily on first use |
| `deprecated_models` | `deprecated` | Obsolete models replaced by newer versions | Hidden from UI, kept for compatibility |

**Sources:** [ai_diffusion/backend/resources.py:27-118](), [tests/test_resources.py:10-17]()

## Resource Identification and Architecture

Each resource is identified by a `ResourceId` which combines its kind, target architecture, and a specific identifier.

### Arch Enum

The `Arch` enum defines the supported diffusion model architectures. It includes logic for compatibility and feature support.

Title: "Architecture and Resource Entities"
```mermaid
classDiagram
    class Arch {
        <<Enum>>
        sd15
        sdxl
        sd3
        flux
        flux2_4b
        flux2_9b
        illu
        zimage
        qwen
        +from_string(str) Arch
        +is_compatible(Arch, Arch) bool
        +is_flux_like() bool
        +supports_regions() bool
        +supports_controlnet_inpaint() bool
    }
    class ResourceKind {
        <<Enum>>
        checkpoint
        controlnet
        lora
        vae
        upscaler
        ip_adapter
    }
    class ResourceId {
        +ResourceKind kind
        +Arch arch
        +str identifier
        +string() str
    }
    ResourceId --> Arch
    ResourceId --> ResourceKind
```
**Sources:** [ai_diffusion/backend/resources.py:81-225](), [ai_diffusion/backend/resources.py:237-251]()

### Architecture Compatibility

The `Arch.is_compatible` method determines if two architectures can share resources (e.g., LoRAs or ControlNets).
- **SDXL-like:** `sdxl`, `illu`, `illu_v` are compatible [ai_diffusion/backend/resources.py:214-216]().
- **Flux-like:** `flux`, `flux_k` are compatible [ai_diffusion/backend/resources.py:219-220]().
- **Qwen-like:** `qwen`, `qwen_e`, `qwen_e_p`, `qwen_l` are compatible [ai_diffusion/backend/resources.py:222-225]().

**Sources:** [ai_diffusion/backend/resources.py:163-169]()

## Model Resource Structure

The registry uses the `ModelResource` class to represent an entry from `models.json`. It encapsulates the metadata required for discovery and download.

### Data Model

| Field | Type | Description |
|-------|------|-------------|
| `id` | `ResourceId` | Unique identifier following `{kind}-{descriptor}-{arch}` |
| `name` | `str` | Human-readable name shown in UI |
| `files` | `list[ResourceFile]` | List of files to download (path, url, sha256) |
| `alternatives` | `list[str]` | Local filesystem paths to check before downloading |
| `requirements` | `ModelRequirements` | Backend conditions: `cuda`, `cuda_fp4`, `no_cuda` |

**Sources:** [ai_diffusion/backend/resources.py:253-288]()

### Nunchaku and Quantization

The plugin supports specialized quantization via Nunchaku for Flux and other architectures. These are defined with specific `ModelRequirements` in the registry.

- `ModelRequirements.cuda_fp4`: Requires Blackwell or newer hardware (compute capability 10.x) [scripts/download_models.py:141-147]().
- `ModelRequirements.cuda`: Standard CUDA-only quantized models [scripts/download_models.py:46-51]().

**Sources:** [ai_diffusion/presets/models.json:315-340](), [ai_diffusion/backend/resources.py:228-235]()

## Resource Lookup and Workflow Integration

The `resources` module provides functions to locate models for specific workflow tasks.

### Finding Resources

The `find_resource` function is the primary entry point for looking up a model by its `ResourceId`.

```python
# Example: Finding a ControlNet for SD 1.5
rid = ResourceId(ResourceKind.controlnet, Arch.sd15, ControlMode.canny)
model = resources.find_resource(rid)
```
**Sources:** [ai_diffusion/backend/resources.py:317-321](), [tests/test_resources.py:60-61]()

### Workflow Checkpoint Loading

During workflow construction in `ai_diffusion/backend/workflow.py`, the `load_checkpoint_with_lora` function uses the resource registry and client-provided model info to determine how to load a model (e.g., via standard loaders, GGUF loaders, or Nunchaku loaders).

Title: "Model Loading Logic Flow"
```mermaid
graph LR
    Workflow["workflow.py:<br/>load_checkpoint_with_lora"]
    ClientModels["client.py:<br/>ClientModels"]
    Resource["resources.py:<br/>ModelResource"]
    
    Workflow --> |"Lookup"| ClientModels
    ClientModels --> |"Matches"| Resource
    
    Resource --> |"Format: checkpoint"| StdLoad["w.load_checkpoint"]
    Resource --> |"Format: diffusion + svdq"| NunLoad["w.nunchaku_load_flux_diffusion_model"]
    Resource --> |"Format: diffusion + none"| DiffLoad["w.load_diffusion_model"]
```
**Sources:** [ai_diffusion/backend/workflow.py:118-147]()

## Custom Nodes Registry

Beyond model files, `resources.py` also defines the required and optional ComfyUI custom nodes. This ensures the server environment has the necessary node types (e.g., `IPAdapter`, `ControlNet Preprocessors`) to execute the plugin's workflows.

| Node Collection | Key Nodes Included | Source Repository |
|-----------------|-------------------|-------------------|
| `required_custom_nodes` | `InpaintPreprocessor`, `IPAdapter`, `ETN_LoadImageCache` | [ai_diffusion/backend/resources.py:27-61]() |
| `optional_custom_nodes` | `UnetLoaderGGUF`, `NunchakuFluxDiTLoader` | [ai_diffusion/backend/resources.py:63-78]() |

**Sources:** [ai_diffusion/backend/resources.py:19-78]()

## Validation and Testing

The resource registry is validated by `tests/test_resources.py` to ensure the JSON structure remains consistent with the Python class definitions and that no duplicate IDs exist.

- `test_resources_json`: Verifies `models.json` matches the output of `ModelResource.as_list()` [tests/test_resources.py:10-22]().
- `test_json_no_duplicates`: Ensures unique names and IDs across all categories [tests/test_resources.py:25-37]().
- `test_resource_ids_exist`: Validates that required and recommended IDs in code actually exist in the registry [tests/test_resources.py:47-62]().

**Sources:** [tests/test_resources.py:1-62]()

---

# Page: Model Discovery and Client Integration

# Model Discovery and Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/backend/comfy_client.py](ai_diffusion/backend/comfy_client.py)
- [ai_diffusion/backend/comfy_workflow.py](ai_diffusion/backend/comfy_workflow.py)
- [ai_diffusion/backend/resources.py](ai_diffusion/backend/resources.py)
- [ai_diffusion/backend/workflow.py](ai_diffusion/backend/workflow.py)
- [ai_diffusion/icons/sd-version-krea2-dark.svg](ai_diffusion/icons/sd-version-krea2-dark.svg)
- [ai_diffusion/icons/sd-version-krea2-light.svg](ai_diffusion/icons/sd-version-krea2-light.svg)
- [ai_diffusion/model/control.py](ai_diffusion/model/control.py)
- [ai_diffusion/styles/krea2-turbo.json](ai_diffusion/styles/krea2-turbo.json)
- [scripts/file_server.py](scripts/file_server.py)
- [tests/config.py](tests/config.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_client.py](tests/test_client.py)
- [tests/test_image_transfer.py](tests/test_image_transfer.py)
- [tests/test_resources.py](tests/test_resources.py)
- [tests/test_server.py](tests/test_server.py)
- [tests/test_service.py](tests/test_service.py)
- [tests/test_updates.py](tests/test_updates.py)

</details>



This document describes how the plugin discovers available AI models from connected servers and provides filtered access to these models based on architecture requirements. The discovery process populates `ClientModels` which provides a unified interface for querying available resources. For information about the actual resource definitions and model metadata, see [Resource Registry and Model Definitions](#6.1). For how models are downloaded and verified, see [6.3 Model Downloads and Verification]().

## Purpose and Scope

Model discovery is the process by which the plugin determines what AI models (checkpoints, LoRAs, VAE, ControlNets, IP-Adapters, upscalers) are available on the connected server. This enables:

- **Dynamic Resource Resolution**: Workflows adapt to available models, falling back to alternatives when needed.
- **Architecture Filtering**: Only models compatible with the selected base architecture are used.
- **Missing Resource Detection**: The plugin identifies and reports missing required models.
- **Multi-Backend Support**: Different discovery mechanisms for ComfyUI servers vs cloud services.

The discovery system consists of:
- `ClientModels`: Container for all discovered model names and metadata.
- `ModelDict`: Architecture-filtered view of available models.
- Discovery protocols for `ComfyClient` and `CloudClient`.
- Resource ID mapping that links logical resource identifiers to actual filenames.

---

## Architecture Overview

### Discovery and Filtering Data Flow
The following diagram illustrates how raw server data is transformed into filtered `ModelDict` views used by the workflow builders.

```mermaid
graph TB
    subgraph "Client Layer"
        Client["Client (ABC)<br/>ai_diffusion/backend/client.py"]
        ComfyClient["ComfyClient<br/>ai_diffusion/backend/comfy_client.py"]
        CloudClient["CloudClient<br/>ai_diffusion/backend/cloud_client.py"]
        Client --> ComfyClient
        Client --> CloudClient
    end
    
    subgraph "Model Registry"
        ClientModels["ClientModels<br/>ai_diffusion/backend/client.py"]
        CheckpointInfo["CheckpointInfo<br/>ai_diffusion/backend/client.py"]
        ClientModels --> CheckpointInfo
        ComfyClient --> ClientModels
        CloudClient --> ClientModels
    end
    
    subgraph "Filtered Access"
        ModelDict["ModelDict<br/>ai_diffusion/backend/client.py"]
        ClientModels --> ModelDict
    end
    
    subgraph "Discovery Sources"
        ETNEndpoint["/api/etn/model_info<br/>ETN Custom Node"]
        NodeInputs["ComfyObjectInfo<br/>ai_diffusion/backend/comfy_workflow.py"]
        CloudEndpoint["/plugin/resources<br/>Cloud API"]
        
        ComfyClient -.queries.-> ETNEndpoint
        ComfyClient -.queries.-> NodeInputs
        CloudClient -.queries.-> CloudEndpoint
    end
    
    subgraph "Resource Definitions"
        ResourceRegistry["resources.py<br/>ai_diffusion/backend/resources.py"]
        SearchPaths["search_paths dict<br/>ai_diffusion/backend/resources.py"]
        ResourceRegistry --> SearchPaths
        ModelDict -.uses.-> SearchPaths
    end
    
    subgraph "Usage"
        WorkflowBuilder["workflow.py<br/>ai_diffusion/backend/workflow.py"]
        WorkflowBuilder --> ModelDict
    end
```

**Sources**: [ai_diffusion/backend/client.py:224-246](), [ai_diffusion/backend/comfy_client.py:139-161](), [ai_diffusion/backend/cloud_client.py:81-108](), [ai_diffusion/backend/workflow.py:112-114]()

---

## ClientModels Class

`ClientModels` is the central registry that stores information about all models discovered from the server.

### Data Structure

```mermaid
graph LR
    ClientModels["ClientModels"]
    ClientModels --> checkpoints["checkpoints<br/>dict[str, CheckpointInfo]"]
    ClientModels --> vae["vae<br/>list[str]"]
    ClientModels --> loras["loras<br/>list[str]"]
    ClientModels --> upscalers["upscalers<br/>list[str]"]
    ClientModels --> resources["resources<br/>dict[str, str | None]"]
    ClientModels --> node_inputs["node_inputs<br/>ComfyObjectInfo"]
    
    checkpoints --> CheckpointInfo["CheckpointInfo<br/>filename, arch, format, quantization"]
    resources --> ResourceId["ResourceId string → filename"]
```

**Core Attributes**:

| Attribute | Type | Description |
|-----------|------|-------------|
| `checkpoints` | `dict[str, CheckpointInfo]` | Maps checkpoint filenames to metadata (arch, format, quantization). |
| `vae` | `list[str]` | List of available VAE model filenames. |
| `loras` | `list[str]` | List of available LoRA model filenames. |
| `upscalers` | `list[str]` | List of available upscaler model filenames. |
| `resources` | `dict[str, str \| None]` | Maps `ResourceId` strings to actual filenames. |
| `node_inputs` | `ComfyObjectInfo` | ComfyUI node definitions for querying available options. |

**Sources**: [ai_diffusion/backend/client.py:224-234]()

### Key Methods

- **`resource(kind, identifier, arch)`**: Looks up a model by `ResourceId` and raises a `PluginError` if not found. [ai_diffusion/backend/client.py:247-254]()
- **`find(id: ResourceId)`**: Searches for a model with fallback logic, including architecture-agnostic (`Arch.all`) fallbacks. [ai_diffusion/backend/client.py:256-276]()
- **`for_arch(arch)`**: Returns a `ModelDict` filtered to a specific architecture. [ai_diffusion/backend/client.py:278-281]()

---

## ModelDict Class

`ModelDict` provides a filtered, architecture-specific view of available models with convenient access patterns.

### Architecture Filtering Logic

```mermaid
graph TB
    ModelDict["ModelDict<br/>kind=upscaler<br/>arch=all"]
    
    ModelDict --> for_arch["for_arch(arch)<br/>Returns new ModelDict"]
    for_arch --> ModelDict2["ModelDict<br/>kind=upscaler<br/>arch=sd15"]
    
    ModelDict2 --> control["control property"]
    ModelDict2 --> ip_adapter["ip_adapter property"]
    ModelDict2 --> lora["lora property"]
    ModelDict2 --> text_encoder["text_encoder property"]
    
    control --> ModelDict3["ModelDict<br/>kind=controlnet<br/>arch=sd15"]
```

**Sources**: [ai_diffusion/backend/client.py:283-382]()

### Access Patterns

**Dictionary-Style Access**:
Directly accessing `ModelDict` using `__getitem__` triggers a `find()` call and raises `PluginError` if the resource is missing. [ai_diffusion/backend/client.py:295-297]()

**Fallback Access**:
The `find()` method implements sophisticated fallback logic:
1. **Primary Lookup**: Check for exact `ResourceId` match.
2. **Universal ControlNet Fallback**: If `allow_universal=True` and mode supports it, try universal controlnet. [ai_diffusion/backend/client.py:298-310]()
3. **Style/Composition Fallback**: For SD15/SDXL, style and composition modes use reference IP-Adapter. [ai_diffusion/backend/client.py:311-314]()
4. **Epsilon Fallback**: If Illustrious v-prediction model not found, try epsilon version. [ai_diffusion/backend/client.py:315-318]()

**Sources**: [ai_diffusion/backend/client.py:298-318]()

---

## ComfyClient Discovery Process

Discovery in `ComfyClient` happens in two phases: initial connection and explicit refresh.

### Initial Connection Discovery

During `connect()`, `ComfyClient` retrieves `object_info` from the server to check for required custom nodes and extract model options from node definitions.

1. **System Info**: Fetches device stats via `GET /system_stats`. [ai_diffusion/backend/comfy_client.py:168]()
2. **Object Info**: Fetches `object_info` and checks for missing nodes. [ai_diffusion/backend/comfy_client.py:182-185]()
3. **Node Options**: Populates `ClientModels.resources` by querying options for nodes like `VAELoader`, `ControlNetLoader`, and `IPAdapterModelLoader`. [ai_diffusion/backend/comfy_client.py:199-219]()

**Sources**: [ai_diffusion/backend/comfy_client.py:163-237]()

### Detailed Model Discovery

The `discover_models()` generator performs a detailed inspection using the ETN model info endpoint (`/api/etn/model_info`).

1. **Folder Scanning**: Iterates through `checkpoints`, `diffusion_models`, and `unet_gguf` folders. [ai_diffusion/backend/comfy_client.py:470-474]()
2. **Pagination**: Uses `offset` and `limit` to fetch model data in batches. [ai_diffusion/backend/comfy_client.py:476-485]()
3. **Arch Detection**: Calls `_refresh_models()` to update the checkpoints dictionary with parsed architecture and quantization info. [ai_diffusion/backend/comfy_client.py:489]()

**Sources**: [ai_diffusion/backend/comfy_client.py:470-489]()

### Model Metadata Parsing

`_refresh_models()` parses the metadata returned by the ETN endpoint. It uses `Arch.from_string()` to determine the base architecture and `Quantization.from_string()` for model variants (e.g., SVDQ for Flux/Z-Image). [ai_diffusion/backend/comfy_client.py:499-529]()

---

## Resource ID Mapping

The `resources` dictionary in `ClientModels` maps logical `ResourceId` strings to actual model filenames using `search_paths`.

### Search Path Matching

The plugin uses filename patterns defined in `ai_diffusion/backend/resources.py` to match discovered files to logical IDs.

```python
# Example logic in comfy_client.py
def _find_control_models(self):
    # ...
    for filename in self.models.resources.get("controlnet"):
        for resid, patterns in resources.search_paths.items():
            if any(p in filename for p in patterns):
                self.models.resources[resid.string] = filename
```

**Discovery Flow**:
- `ComfyClient` calls `_find_control_models()`. [ai_diffusion/backend/comfy_client.py:822]()
- It iterates through filenames from the server and checks them against patterns in `resources.search_paths`. [ai_diffusion/backend/comfy_client.py:832-838]()

**Sources**: [ai_diffusion/backend/resources.py:716-791](), [ai_diffusion/backend/comfy_client.py:822-838]()

---

## CloudClient Integration

`CloudClient` obtains model information from a pre-computed list provided by the cloud service coordinator.

### Cloud Discovery Flow

1. **Authentication**: Calls `authenticate()` with a token. [ai_diffusion/backend/cloud_client.py:141]()
2. **Resource Fetch**: Calls `GET /plugin/resources` to receive a pre-computed model list. [ai_diffusion/backend/cloud_client.py:160]()
3. **Registry Initialization**: Uses `ClientModels.from_dict()` to populate the local registry. [ai_diffusion/backend/cloud_client.py:161]()

**Sources**: [ai_diffusion/backend/cloud_client.py:141-162]()

---

## Usage in Workflow Building

Workflows resolve models by querying `ClientModels` via `ModelDict`.

### Checkpoint Loading
In `workflow.py`, `load_checkpoint_with_lora()` uses `models.checkpoints.get()` to find metadata (format, quantization) and `models.for_arch(arch).text_encoder` to resolve required CLIP/T5 models for the specific architecture (SD15, SDXL, Flux, Z-Image, etc.). [ai_diffusion/backend/workflow.py:112-144]()

### ControlNet Application
`apply_control()` uses `models.control.find()` to resolve the appropriate ControlNet model, including logic for universal ControlNets and architecture-specific loaders (e.g., `nunchaku_load_zimage_controlnet`). [ai_diffusion/backend/workflow.py:548-574]()

**Sources**: [ai_diffusion/backend/workflow.py:112-144](), [ai_diffusion/backend/workflow.py:548-613]()

---

## Missing Resource Detection

The plugin detects missing resources by comparing discovered models against `resources.required_models`.

1. **Check Workload**: `ComfyClient._check_workload()` iterates through required models for a specific architecture. [ai_diffusion/backend/comfy_client.py:779-818]()
2. **Exception Raising**: If required models or custom nodes are missing, a `MissingResources` exception is raised, which triggers the UI to show the download dialog. [ai_diffusion/backend/client.py:167-179]()

**Sources**: [ai_diffusion/backend/comfy_client.py:779-818](), [ai_diffusion/backend/client.py:167-179]()

---

# Page: Model Downloads and Verification

# Model Downloads and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ai_diffusion/__init__.py](ai_diffusion/__init__.py)
- [ai_diffusion/backend/server.py](ai_diffusion/backend/server.py)
- [ai_diffusion/presets/models.json](ai_diffusion/presets/models.json)
- [ai_diffusion/styles/flux2-klein.json](ai_diffusion/styles/flux2-klein.json)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [scripts/docker.py](scripts/docker.py)
- [scripts/docker/Dockerfile](scripts/docker/Dockerfile)
- [scripts/docker/nginx/README.md](scripts/docker/nginx/README.md)
- [scripts/docker/requirements.in](scripts/docker/requirements.in)
- [scripts/docker/requirements.txt](scripts/docker/requirements.txt)
- [scripts/download_models.py](scripts/download_models.py)
- [scripts/images.py](scripts/images.py)
- [scripts/package.py](scripts/package.py)
- [scripts/translation.py](scripts/translation.py)
- [tests/images/adobe_stock.jpg](tests/images/adobe_stock.jpg)

</details>



This page documents the model download and verification system, including the CLI tool for batch downloads, SHA256 integrity verification, and hardware-specific model filtering.

## Purpose and Scope

The plugin provides two mechanisms for downloading AI models:
1. **Manual downloads via CLI** - The `download_models.py` script allows batch downloading of models before installation. [scripts/download_models.py:1-14]()
2. **Automatic downloads via Server** - The `Server` class manages installation and resource acquisition, identifying missing files via `find_missing`. [ai_diffusion/backend/server.py:161-177]()

Both systems share core functionality for network downloads, progress tracking, retry logic, and SHA256 verification. Models can be filtered based on hardware backend (CPU, CUDA, CUDA FP4) to avoid downloading incompatible models. [scripts/download_models.py:47-52]()

## Download Models CLI Tool

The `download_models.py` script provides a command-line interface for downloading models to a target directory.

### Command-Line Interface

The script accepts a destination path and various flags to control which models to download:

```bash
python download_models.py [destination] [options]
```

**Workload flags** specify which base model architectures to support:
- `--sd15`, `--sdxl`, `--flux`, `--flux2`, `--illu`, `--zimage`. [scripts/download_models.py:82-94]()

**Convenience presets**:
- `--minimal`: Minimum viable set (SD1.5 + one checkpoint). [scripts/download_models.py:100-101]()
- `--recommended`: Recommended set (SDXL + upscalers + ControlNet). [scripts/download_models.py:102-107]()
- `--all`: Download all available models. [scripts/download_models.py:69]()

**Additional options**:
- `--backend [auto|cpu|cuda|cuda_fp4]`: Filter models by hardware backend. [scripts/download_models.py:70]()
- `--exclude`: List of model IDs to skip. [scripts/download_models.py:71]()

### Model Selection Logic

The `list_models()` function filters the model registry based on selected flags and backend:

Title: Model Selection Logic
```mermaid
graph TB
    Input["CLI Arguments"]
    
    subgraph Logic["list_models()"]
        BaseSet["Collect from resources.py<br/>(required_models, default_checkpoints)"]
        ArchFilter["Filter by Arch enum<br/>(sd15, sdxl, flux, etc)"]
        BackendFilter["_match_backend() filtering"]
        Dedup["Deduplicate by file_id"]
    end
    
    Output["Set[ModelResource]"]
    
    Input --> BaseSet
    BaseSet --> ArchFilter
    ArchFilter --> BackendFilter
    BackendFilter --> Dedup
    Dedup --> Output
```

**Model Selection Flow:**

| Step | Function | Purpose |
|------|----------|---------|
| 1 | `list_models()` | Orchestrates selection based on CLI flags. [scripts/download_models.py:55-72]() |
| 2 | Architecture Logic | Populates `versions` list with `Arch` enums. [scripts/download_models.py:81-94]() |
| 3 | Backend Logic | Calls `_match_backend()` to verify hardware compatibility. [scripts/download_models.py:47-52]() |
| 4 | Deduplication | Removes duplicate files listed under different IDs. [scripts/download_models.py:129-134]() |

Sources: [scripts/download_models.py:47-139]()

### Backend Filtering

Hardware requirements are specified via the `ModelRequirements` enum. The `_match_backend()` function filters models based on detected or specified backend:

[scripts/download_models.py:47-52]()

Backend auto-detection uses `platform_tools.get_cuda_devices()` to identify GPU capabilities, specifically checking for Blackwell (compute capability 10+) for `cuda_fp4`. [scripts/download_models.py:142-148]()

Sources: [scripts/download_models.py:47-52](), [scripts/download_models.py:142-148]()

## Network Download Implementation

### Download Flow with Retry Logic

Title: Async Download Pipeline
```mermaid
graph TB
    Start["download_models()"]
    
    Session["aiohttp.ClientSession"]
    
    TaskPool["Parallel Download Semaphore<br/>(default: 4)"]
    
    subgraph RetryLogic["download_with_retry()"]
        TryLoop["Retry Loop (5 attempts)"]
        Download["download()"]
    end
    
    subgraph FileIO["File Operations"]
        Check["target_file.exists()"]
        Partial["target_file.with_suffix('.part')"]
        Rename["Rename .part to final"]
    end
    
    Start --> Session
    Session --> TaskPool
    TaskPool --> TryLoop
    TryLoop --> Download
    Download --> Check
    Check -->|No| Partial
    Partial --> Rename
```

**Download Implementation**

The `download()` function handles individual file downloads using `aiohttp`. It creates a `.part` file during the transfer to prevent corrupted incomplete downloads from being recognized as valid files. [scripts/download_models.py:184-212]()

The `download_with_retry()` wrapper adds resilience, catching exceptions and retrying up to 5 times by default. [scripts/download_models.py:161-182]()

**Parallel Downloads**

The `download_models()` function manages concurrent download tasks using an `asyncio.Semaphore` (passed as `parallel_downloads`) to limit parallel connections. [scripts/download_models.py:214-222]()

Sources: [scripts/download_models.py:161-222]()

## Model Verification

### SHA256 Integrity Checking

The system validates downloaded model files against expected SHA256 checksums defined in the resource registry.

Title: Integrity Verification Flow
```mermaid
graph LR
    Registry["models.json"]
    File["Local Model File"]
    
    subgraph Verification["Verification Process"]
        Hash["hashlib.sha256()"]
        Compare["Compare Computed vs Registry"]
    end
    
    Registry -- "sha256 string" --> Compare
    File -- "stream chunks" --> Hash
    Hash -- "digest" --> Compare
    Compare -- "VerificationState" --> UI["UI/CLI Report"]
```

**Verification Implementation Details:**

1. **Registry Data**: Checksums are stored in the `sha256` field of file objects within `models.json`. [ai_diffusion/presets/models.json:13]()
2. **Chunked Hashing**: Large model files are read in chunks to avoid memory exhaustion during verification.
3. **Verification States**: The system tracks status using `VerificationState` (referenced in [scripts/download_models.py:33]()) and `VerificationStatus` [ai_diffusion/backend/server.py:39]().

### Resource Integrity Updates

The `package.py` script includes a pre-check step that automatically updates model checksums in the registry based on local files in a designated download directory. [scripts/package.py:79]()

Sources: [ai_diffusion/presets/models.json:1-150](), [scripts/package.py:75-80](), [ai_diffusion/backend/server.py:33-40]()

## Data Structure: models.json

The `models.json` file serves as the single source of truth for all downloadable resources.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string \| list` | Unique identifier(s) for the model resource. [ai_diffusion/presets/models.json:4-7]() |
| `name` | `string` | Display name for the UI. [ai_diffusion/presets/models.json:8]() |
| `path` | `string` | Target relative path within the ComfyUI directory. [ai_diffusion/presets/models.json:11]() |
| `url` | `string` | HuggingFace or direct download URL. [ai_diffusion/presets/models.json:12]() |
| `sha256` | `string` | SHA256 hash for integrity verification. [ai_diffusion/presets/models.json:13]() |
| `alternatives` | `list` | Other filenames that can satisfy this requirement. [ai_diffusion/presets/models.json:16-19]() |

Sources: [ai_diffusion/presets/models.json:1-150]()

---

# Page: Style and Sampler Presets

# Style and Sampler Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/icons/sd-version-anima-dark.svg](ai_diffusion/icons/sd-version-anima-dark.svg)
- [ai_diffusion/icons/sd-version-anima-light.svg](ai_diffusion/icons/sd-version-anima-light.svg)
- [ai_diffusion/icons/sd-version-z-image-dark.svg](ai_diffusion/icons/sd-version-z-image-dark.svg)
- [ai_diffusion/icons/sd-version-z-image-light.svg](ai_diffusion/icons/sd-version-z-image-light.svg)
- [ai_diffusion/presets/samplers.json](ai_diffusion/presets/samplers.json)
- [ai_diffusion/settings.py](ai_diffusion/settings.py)
- [ai_diffusion/style.py](ai_diffusion/style.py)
- [ai_diffusion/styles/anima.json](ai_diffusion/styles/anima.json)
- [ai_diffusion/styles/anime-illustrious.json](ai_diffusion/styles/anime-illustrious.json)
- [ai_diffusion/styles/anime-noobai-xl.json](ai_diffusion/styles/anime-noobai-xl.json)
- [ai_diffusion/styles/chroma.json](ai_diffusion/styles/chroma.json)
- [ai_diffusion/styles/cinematic-photo-xl.json](ai_diffusion/styles/cinematic-photo-xl.json)
- [ai_diffusion/styles/cinematic-photo-zimage.json](ai_diffusion/styles/cinematic-photo-zimage.json)
- [ai_diffusion/styles/cinematic-photo.json](ai_diffusion/styles/cinematic-photo.json)
- [ai_diffusion/styles/digital-artwork-xl.json](ai_diffusion/styles/digital-artwork-xl.json)
- [ai_diffusion/styles/digital-artwork.json](ai_diffusion/styles/digital-artwork.json)
- [ai_diffusion/styles/edit-flux2.json](ai_diffusion/styles/edit-flux2.json)
- [ai_diffusion/styles/flux-kontext.json](ai_diffusion/styles/flux-kontext.json)
- [ai_diffusion/styles/flux-schnell.json](ai_diffusion/styles/flux-schnell.json)
- [ai_diffusion/styles/flux.json](ai_diffusion/styles/flux.json)
- [ai_diffusion/styles/z-image-turbo.json](ai_diffusion/styles/z-image-turbo.json)
- [ai_diffusion/ui/server.py](ai_diffusion/ui/server.py)
- [ai_diffusion/ui/settings.py](ai_diffusion/ui/settings.py)
- [ai_diffusion/ui/settings_widgets.py](ai_diffusion/ui/settings_widgets.py)
- [ai_diffusion/ui/style.py](ai_diffusion/ui/style.py)
- [ai_diffusion/ui/theme.py](ai_diffusion/ui/theme.py)
- [tests/test_settings.py](tests/test_settings.py)

</details>



## Purpose and Scope

This document covers the **Style** and **Sampler Preset** systems that package generation parameters into reusable configurations. Styles combine checkpoint selection, prompts, LoRAs, sampling parameters, and architecture-specific settings into named presets that users can save, share, and switch between. Sampler presets define the diffusion sampling algorithm, scheduler, step count, and CFG scale used during generation.

For information about the resource registry and model discovery, see [Resource Registry and Model Definitions](6.1). For the UI components that allow users to select and configure styles, see [Style Management UI](5.5).

## Style System Overview

Title: Style System Architecture
```mermaid
graph TB
    subgraph "Style Definition Files"
        BuiltInDir["ai_diffusion/styles/*.json"]
        UserDir["user_data_dir/styles/*.json"]
    end
    
    subgraph "Style System [ai_diffusion/style.py]"
        StyleSettings["StyleSettings class<br/>Setting definitions"]
        Style["Style class<br/>QObject with properties"]
        Styles["Styles singleton<br/>list(), find(), create()"]
    end
    
    subgraph "Sampler Configuration"
        SamplerFile["ai_diffusion/presets/samplers.json"]
        UserSamplerFile["user_data_dir/presets/samplers.json"]
        SamplerPresets["SamplerPresets singleton<br/>load(), add_missing()"]
        SamplerPreset["SamplerPreset NamedTuple<br/>sampler, scheduler, steps, cfg"]
    end
    
    subgraph "Usage in Workflows"
        Model["Model.style: Style"]
        CheckpointInput["get_models()<br/>→ CheckpointInput"]
        GetSteps["get_steps(is_live)<br/>→ (min_steps, max_steps)"]
    end
    
    BuiltInDir --> Styles
    UserDir --> Styles
    StyleSettings --> Style
    Styles --> Style
    
    SamplerFile --> SamplerPresets
    UserSamplerFile --> SamplerPresets
    SamplerPresets --> SamplerPreset
    
    Style --> Model
    Style --> CheckpointInput
    Style --> GetSteps
    Style -.references.-> SamplerPreset
```
**Sources:** [ai_diffusion/style.py:1-486](), [ai_diffusion/ui/style.py:1-554]()

## Style Class Properties

The `Style` class [ai_diffusion/style.py:119-142]() is a `QObject` that stores generation parameters with change notification. All properties are defined as `Setting` objects in `StyleSettings` [ai_diffusion/style.py:20-117]().

| Property | Type | Default | Purpose |
|----------|------|---------|---------|
| `name` | `str` | "Default Style" | Display name for the style |
| `architecture` | `Arch` | `Arch.auto` | Base model architecture (SD1.5, SDXL, Flux, etc.) |
| `checkpoints` | `list[str]` | `[]` | Ordered list of preferred checkpoint paths |
| `loras` | `list[dict]` | `[]` | LoRA configurations (name, strength, enabled) |
| `style_prompt` | `str` | "best quality, highres" | Text appended to all prompts |
| `negative_prompt` | `str` | "bad quality..." | Description of things to avoid |
| `vae` | `str` | "Checkpoint Default" | VAE model selection |
| `clip_skip` | `int` | 0 | CLIP layers to skip |
| `v_prediction_zsnr` | `bool` | `False` | Enable v-prediction noise schedule |
| `sampler` | `str` | "Default - DPM++ 2M" | Sampler preset for quality mode |
| `sampler_steps` | `int` | 20 | Steps for quality mode |
| `cfg_scale` | `float` | 7.0 | CFG scale for quality mode |
| `live_sampler` | `str` | "Realtime - Hyper" | Sampler preset for live mode |

**Sources:** [ai_diffusion/style.py:20-140](), [ai_diffusion/style.py:144-191]()

## Style Lifecycle and Persistence

Title: Style Loading and Management Flow
```mermaid
flowchart LR
    subgraph "Loading"
        FileSearch["Styles.find_style_files()<br/>search directories"]
        LoadJSON["Style.load(filepath)<br/>parse JSON"]
        ValidateSettings["validate against<br/>StyleSettings defaults"]
        MapLegacy["_map_sampler_preset()<br/>convert old names"]
    end
    
    subgraph "Styles Singleton"
        StyleList["Styles._list: list[Style]<br/>sorted by name"]
        DefaultStyle["Styles.default<br/>returns _list[0]"]
        FindStyle["Styles.find(filename)<br/>lookup by filename"]
    end
    
    subgraph "Modification"
        CreateStyle["Styles.create()<br/>generate unused filename"]
        EditStyle["Style.__setattr__<br/>emit changed signal"]
        DeleteStyle["Styles.delete(style)<br/>remove file"]
    end
    
    subgraph "Saving"
        SaveJSON["Style.save()<br/>write to filepath"]
        WriteFile["filepath.write_text()<br/>JSON indent=4"]
    end
    
    FileSearch --> LoadJSON
    LoadJSON --> ValidateSettings
    ValidateSettings --> MapLegacy
    MapLegacy --> StyleList
    
    StyleList --> DefaultStyle
    StyleList --> FindStyle
    
    CreateStyle --> StyleList
    EditStyle --> SaveJSON
    DeleteStyle --> WriteFile
    
    SaveJSON --> WriteFile
```

**Loading**: The `Styles` singleton [ai_diffusion/style.py:246-337]() discovers `*.json` files in `ai_diffusion/styles/` and `user_data_dir/styles/`. Each file is loaded via `Style.load()` [ai_diffusion/style.py:156-191](), which validates properties and handles legacy sampler name conversion.

**Management**: Styles are stored in a sorted list. The `create()` method [ai_diffusion/style.py:302-314]() generates a new style with an unused filename using `find_unused_path` [ai_diffusion/style.py:17]().

**Persistence**: The `save()` method [ai_diffusion/style.py:193-204]() serializes properties to JSON. The `changed` signal [ai_diffusion/style.py:142]() is emitted on property updates, triggering automatic save via `__setattr__` overrides [ai_diffusion/style.py:149-153]().

**Sources:** [ai_diffusion/style.py:156-337](), [ai_diffusion/style.py:17-18]()

## Sampler Preset System

Sampler presets define the diffusion algorithm configuration. They are immutable `SamplerPreset` named tuples [ai_diffusion/style.py:339-347]().

### SamplerPreset Structure
| Field | Type | Description |
|-------|------|-------------|
| `sampler` | `str` | ComfyUI sampler name (e.g., `dpmpp_2m`) |
| `scheduler` | `str` | Scheduler type (e.g., `karras`, `simple`) |
| `steps` | `int` | Default step count |
| `cfg` | `float` | Default CFG scale |
| `lora` | `str` | Optional LoRA to auto-load (e.g., `hyper`) |
| `minimum_steps` | `int` | Minimum steps for live generation |

**Sources:** [ai_diffusion/style.py:339-347]()

### Sampler Preset Loading

Title: Sampler Preset Resolution
```mermaid
graph TB
    subgraph "Preset Files"
        BuiltIn["ai_diffusion/presets/samplers.json"]
        User["user_data_dir/presets/samplers.json"]
    end
    
    subgraph "SamplerPresets Singleton"
        Instance["SamplerPresets.instance()"]
        Load["load(file: Path)<br/>read_json_with_comments()"]
        Presets["_presets: dict[str, SamplerPreset]"]
    end
    
    subgraph "Compatibility"
        GetPreset["__getitem__(name: str)"]
        LegacyMap["legacy_map: dict<br/>old name → new name"]
        AddMissing["add_missing(name, steps, cfg)"]
    end
    
    BuiltIn --> Load
    User --> Load
    Load --> Presets
    Instance --> Presets
    
    Presets --> GetPreset
    GetPreset --> LegacyMap
    GetPreset --> AddMissing
```

**Initialization**: `SamplerPresets.instance()` [ai_diffusion/style.py:359-363]() loads the built-in file [ai_diffusion/presets/samplers.json]() and optional user file. User presets override built-ins.

**Legacy Compatibility**: The `legacy_map` [ai_diffusion/style.py:431-445]() handles name changes (e.g., mapping old names to "Default - DPM++ 2M").

**Sources:** [ai_diffusion/style.py:349-471](), [ai_diffusion/presets/samplers.json:1-113]()

## Built-in Sampler Presets

The plugin ships with several optimized presets in `samplers.json`:
* **Default - DPM++ 2M**: `dpmpp_2m` / `karras` [ai_diffusion/presets/samplers.json:2-8]()
* **Realtime - Hyper**: `euler` / `sgm_uniform` with `hyper` LoRA [ai_diffusion/presets/samplers.json:58-65]()
* **Flux - Euler simple**: `euler` / `simple` [ai_diffusion/presets/samplers.json:91-97]()
* **Flux 2 - Euler**: `euler` / `flux2` [ai_diffusion/presets/samplers.json:106-112]()

**Sources:** [ai_diffusion/presets/samplers.json:1-113]()

## Style Integration with Workflows

**Model Resolution**: `style.get_models()` [ai_diffusion/style.py:216-226]() constructs a `CheckpointInput` [ai_diffusion/style.py:12]() using the preferred checkpoint found via `preferred_checkpoint()` [ai_diffusion/style.py:206-214]().

**Step Resolution**: `style.get_steps()` [ai_diffusion/style.py:228-234]() retrieves the preset and returns `(min_steps, max_steps)`. If live mode is active, it uses `live_sampler_steps` and the preset's `minimum_steps`.

**Sources:** [ai_diffusion/style.py:206-234]()

## Style UI Components

The `SamplerWidget` [ai_diffusion/ui/style.py:461-554]() provides the configuration interface for sampling.

Title: Sampler UI Logic
```mermaid
graph TB
    subgraph "SamplerWidget [ai_diffusion/ui/style.py]"
        PresetCombo["QComboBox (presets)"]
        StepsSlider["SliderSetting (steps)"]
        CFGSlider["SliderSetting (cfg)"]
        Expander["ExpanderButton"]
    end
    
    subgraph "Data Flow"
        SelectPreset["_select_preset(name)"]
        UpdateUI["update sliders from SamplerPreset"]
        Notify["value_changed signal"]
    end
    
    PresetCombo --> SelectPreset
    SelectPreset --> UpdateUI
    UpdateUI --> StepsSlider
    UpdateUI --> CFGSlider
    StepsSlider --> Notify
    CFGSlider --> Notify
    Expander --> StepsSlider
```

**Custom Presets**: The UI includes a link to "Edit custom presets" [ai_diffusion/ui/style.py:551-554]() which calls `SamplerPresets.write_stub()` [ai_diffusion/style.py:403-407]() and opens the user's `samplers.json`.

**Sources:** [ai_diffusion/ui/style.py:461-554](), [ai_diffusion/style.py:403-407]()

---

# Page: Server Management

# Server Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ai_diffusion/__init__.py](ai_diffusion/__init__.py)
- [ai_diffusion/backend/server.py](ai_diffusion/backend/server.py)
- [ai_diffusion/settings.py](ai_diffusion/settings.py)
- [ai_diffusion/style.py](ai_diffusion/style.py)
- [ai_diffusion/ui/server.py](ai_diffusion/ui/server.py)
- [ai_diffusion/ui/settings.py](ai_diffusion/ui/settings.py)
- [ai_diffusion/ui/settings_widgets.py](ai_diffusion/ui/settings_widgets.py)
- [ai_diffusion/ui/style.py](ai_diffusion/ui/style.py)
- [ai_diffusion/ui/theme.py](ai_diffusion/ui/theme.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [scripts/images.py](scripts/images.py)
- [scripts/package.py](scripts/package.py)
- [scripts/translation.py](scripts/translation.py)
- [tests/test_settings.py](tests/test_settings.py)

</details>



## Purpose and Scope

The Server Management system provides automatic installation, configuration, and lifecycle management for a local ComfyUI server instance. This page documents the `Server` class and its state machine, which coordinate server installation, startup, shutdown, and maintenance operations.

For detailed installation steps and dependency management, see [Server Installation and Lifecycle](#7.1). For connection state management and client communication, see [Connection Management](#7.2). For backend configuration options (CUDA, CPU, DirectML, etc.), see [Backend Configuration](#7.3).

Sources: [ai_diffusion/backend/server.py:70-743]()

## Server State Machine

The `Server` class operates as a state machine with nine distinct states that govern allowed operations and UI presentation. The `ServerState` enum [ai_diffusion/backend/server.py:48-58]() defines these phases.

```mermaid
stateDiagram-v2
    [*] --> not_installed: "check_install()"
    not_installed --> installing: "install()"
    not_installed --> [*]
    
    installing --> stopped: "success"
    installing --> missing_resources: "success (models missing)"
    installing --> not_installed: "error"
    
    missing_resources --> installing: "download()"
    missing_resources --> starting: "start()"
    missing_resources --> update_required: "check_install()"
    
    stopped --> starting: "start()"
    stopped --> verifying: "verify()"
    stopped --> uninstalling: "uninstall()"
    stopped --> update_required: "check_install()"
    
    starting --> running: "server ready"
    starting --> stopped: "error"
    
    running --> stopped: "stop()"
    
    verifying --> stopped: "complete"
    
    uninstalling --> not_installed: "complete"
    
    update_required --> installing: "upgrade()"
```

**State Descriptions:**

| State | Description | Allowed Operations |
|-------|-------------|-------------------|
| `not_installed` | No ComfyUI installation found | `install()` |
| `installing` | Installation in progress | Wait for completion |
| `missing_resources` | ComfyUI installed but models/nodes missing | `download()`, `start()` (limited) |
| `stopped` | Fully installed, not running | `start()`, `verify()`, `uninstall()` |
| `starting` | Server process launching | Wait for ready signal |
| `running` | Server process active | `stop()`, execute workflows |
| `verifying` | Checking model file integrity | Wait for completion |
| `uninstalling` | Removing installation | Wait for completion |
| `update_required` | Version mismatch or backend change detected | `upgrade()` |

Sources: [ai_diffusion/backend/server.py:48-58](), [ai_diffusion/backend/server.py:94-174]()

## Server Class Architecture

### Core Properties

The `Server` class [ai_diffusion/backend/server.py:70-85]() maintains state about the ComfyUI installation, including hardware target and process handles.

```mermaid
classDiagram
    class Server {
        +Path path
        +Optional~str~ url
        +ServerBackend backend
        +ServerState state
        +list~str~ missing_resources
        +Optional~Path~ comfy_dir
        +Optional~str~ version
        -Optional~Path~ _uv_cmd
        -Optional~Path~ _python_cmd
        -Path _cache_dir
        -Path _version_file
        -Optional~Process~ _process
        -Optional~Task~ _task
        -Optional~ServerBackend~ _installed_backend
        
        +__init__(path, backend)
        +check_install()
        +install(callback)
        +download(packages, callback)
        +upgrade(callback)
        +start(port) url
        +run()
        +stop()
        +verify(callback)
        +fix_models(bad_models, callback)
        +uninstall(callback, delete_models)
    }
    
    class ServerState {
        <<enumeration>>
        not_installed
        missing_resources
        installing
        stopped
        starting
        running
        verifying
        uninstalling
        update_required
    }
    
    class ServerBackend {
        <<enumeration>>
        cpu
        cuda
        mps
        directml
        xpu
        rocm
    }
    
    Server --> ServerState
    Server --> ServerBackend
```

**Key Path Properties:**

- `path`: Root installation directory (default: `settings.server_path`) [ai_diffusion/backend/server.py:88]()
- `comfy_dir`: Location of ComfyUI installation (typically `path / "ComfyUI"`) [ai_diffusion/backend/server.py:111]()
- `_uv_cmd`: Path to `uv` package manager executable [ai_diffusion/backend/server.py:114]()
- `_python_cmd`: Path to Python interpreter in virtual environment [ai_diffusion/backend/server.py:126]()
- `_cache_dir`: Downloaded archives and temporary files (`path / ".cache"`) [ai_diffusion/backend/server.py:96]()
- `_version_file`: Tracks installation version and backend (`path / ".version"`) [ai_diffusion/backend/server.py:98]()

Sources: [ai_diffusion/backend/server.py:70-85](), [ai_diffusion/settings.py:188-195]()

### Installation Detection

The `check_install()` method [ai_diffusion/backend/server.py:94]() determines the current server state by inspecting the filesystem:

```mermaid
flowchart TD
    start["check_install()"] --> version["Read .version file"]
    version --> comfy["Search for ComfyUI<br/>(main.py, nodes.py)"]
    comfy --> uv["Find uv executable"]
    uv --> python["Find Python in venv"]
    
    python --> check_mismatch{"Backend mismatch<br/>or version != current?"}
    check_mismatch -->|Yes| update["state = update_required"]
    check_mismatch -->|No| check_comfy{"Has ComfyUI<br/>and Python?"}
    
    check_comfy -->|No| not_inst["state = not_installed"]
    check_comfy -->|Yes| check_nodes["Check custom nodes"]
    
    check_nodes --> check_models["Check required models"]
    check_models --> check_missing{"Any missing?"}
    
    check_missing -->|Yes| missing["state = missing_resources"]
    check_missing -->|No| stopped["state = stopped"]
    
    update --> done
    not_inst --> done
    missing --> done
    stopped --> done
    done["Return state"]
```

**Detection Logic:**

1. **Version File**: Reads `.version` to determine installed version and backend [ai_diffusion/backend/server.py:100-105]()
2. **ComfyUI Detection**: Searches for `main.py`, `nodes.py`, `custom_nodes` directory [ai_diffusion/backend/server.py:110-111]()
3. **UV Detection**: Looks for `uv` executable in `path/uv/` or system PATH [ai_diffusion/backend/server.py:113-117]()
4. **Python Detection**: Searches `venv/bin/python3` or `venv/Scripts/python.exe` [ai_diffusion/backend/server.py:119-126]()
5. **Custom Nodes**: Verifies each required custom node folder exists [ai_diffusion/backend/server.py:150-154]()
6. **Models**: Checks for required model files using `find_missing` [ai_diffusion/backend/server.py:158-173]()
7. **Version/Backend Mismatch**: Triggers `update_required` state if versions differ or backend changed [ai_diffusion/backend/server.py:135-140]()

Sources: [ai_diffusion/backend/server.py:94-174]()

## Server Lifecycle Operations

### Starting the Server

The `start()` method [ai_diffusion/backend/server.py:467]() launches the ComfyUI server process and monitors startup:

```mermaid
sequenceDiagram
    participant Caller
    participant Server
    participant Process as "ComfyUI Process"
    participant Stdout
    
    Caller->>Server: start(port=8188)
    Server->>Server: assert state in [stopped, missing_resources]
    Server->>Server: _log_python_version()
    Server->>Server: state = starting
    
    Server->>Process: create_process(python, main.py, --port 8188)
    activate Process
    
    loop Read stdout
        Process->>Stdout: output line
        Stdout->>Server: decode_pipe_bytes(line)
        Server->>Server: log to server_logger
        
        alt Startup complete
            Stdout-->>Server: "To see the GUI go to: http://..."
            Server->>Server: state = running
            Server->>Server: extract URL
            Server-->>Caller: return url
        end
    end
    
    Server->>Server: create_task(run())
    
    Note over Process: Server continues running
    deactivate Process
```

**Startup Arguments:**

The server is started with command-line arguments based on `ServerBackend` [ai_diffusion/settings.py:25-31]():
- `--cpu`: For CPU backend [ai_diffusion/backend/server.py:488]()
- `--directml`: For DirectML backend [ai_diffusion/backend/server.py:490]()
- `--port <port>`: Custom port (default: 8188) [ai_diffusion/backend/server.py:467]()
- Additional arguments from `settings.server_arguments` [ai_diffusion/backend/server.py:497]()
- Environment: `ONEDNN_MAX_CPU_ISA=AVX2` for GPU backends [ai_diffusion/backend/server.py:481]()

Sources: [ai_diffusion/backend/server.py:467-530]()

### Running and Monitoring

The `run()` coroutine [ai_diffusion/backend/server.py:531]() continuously monitors the server process:

```mermaid
flowchart TD
    start["run() task started"] --> check{"state == running?"}
    check -->|No| error["Error: invalid state"]
    check -->|Yes| read["Read stdout line"]
    
    read --> log["Log to server_logger"]
    log --> more{"More lines?"}
    
    more -->|Yes| read
    more -->|No| wait["Wait for process exit"]
    
    wait --> code{"Exit code?"}
    code -->|0| success["Log success"]
    code -->|non-zero| err["Log error"]
    
    success --> cleanup
    err --> cleanup
    cleanup["state = stopped<br/>_process = None"]
    
    error --> cleanup
```

**Error Handling:**

The server monitors stdout continuously and logs all output to `server_logger` [ai_diffusion/backend/server.py:537](). If the process exits unexpectedly during startup, it captures error output and raises an exception with a parsed error message via `parse_common_errors` [ai_diffusion/backend/server.py:526]().

Sources: [ai_diffusion/backend/server.py:531-552]()

### Stopping the Server

The `stop()` method [ai_diffusion/backend/server.py:553]() gracefully terminates the server:

1. Asserts `state == running` [ai_diffusion/backend/server.py:554]()
2. Calls `process.terminate()` to send SIGTERM [ai_diffusion/backend/server.py:560]()
3. Waits up to 5 seconds for the `run()` task to complete [ai_diffusion/backend/server.py:563]()
4. On timeout, logs a warning but continues [ai_diffusion/backend/server.py:568]()

The `terminate()` method provides a non-async alternative that forcefully kills the process without waiting [ai_diffusion/backend/server.py:570-572]().

Sources: [ai_diffusion/backend/server.py:553-572]()

## Integration with Root Orchestration

The `Server` instance is managed by the `Root` singleton [ai_diffusion/model/root.py]() and accessed through `Connection` [ai_diffusion/model/connection.py]().

```mermaid
flowchart LR
    Root["Root Singleton"] --> Connection["Connection"]
    Connection --> Server["Server"]
    
    UI["Settings UI"] -.->|"configure"| Settings["settings.server_mode<br/>settings.server_backend<br/>settings.server_path"]
    
    Settings -.->|"read"| Server
    
    Server --> ComfyUI["ComfyUI Process"]
    
    Connection -->|"when ServerMode.managed"| Start["start() / stop()"]
    Start --> ComfyUI
```

**Creation and Configuration:**

- `Root._server` is created during `Root.__init__()` with path from `settings.server_path` [ai_diffusion/model/root.py]()
- Backend is set from `settings.server_backend` (CUDA, CPU, DirectML, MPS, XPU, ROCm) [ai_diffusion/backend/server.py:91]()
- Only used when `settings.server_mode == ServerMode.managed` [ai_diffusion/settings.py:108-114]()

Sources: [ai_diffusion/backend/server.py:70-76](), [ai_diffusion/ui/server.py:40-41]()

## Installation Progress Reporting

All long-running operations (`install()`, `download()`, `upgrade()`, `verify()`, `uninstall()`) use a callback-based progress reporting system using `InstallationProgress` [ai_diffusion/backend/server.py:60-67]().

```mermaid
classDiagram
    class InstallationProgress {
        +str stage
        +DownloadProgress|tuple~int,int~|None progress
        +str message
    }
    
    class DownloadProgress {
        +float received
        +float total
        +float speed
        +float value
    }
    
    class Callback {
        <<type>>
        Callable[[InstallationProgress], None]
    }
    
    InstallationProgress --> DownloadProgress : "optional"
    Callback ..> InstallationProgress : "receives"
```

**Progress Stages:**

Common stage names include:
- `"Installing"`: Generic installation step [ai_diffusion/backend/server.py:177]()
- `"Downloading <name>"`: File download in progress [ai_diffusion/backend/server.py:348]()
- `"Installing <name>"`: Package installation (PyTorch, ComfyUI, custom nodes) [ai_diffusion/backend/server.py:191]()
- `"Verifying model files"`: SHA256 verification [ai_diffusion/backend/server.py:581]()
- `"Uninstalling"`: Removal in progress [ai_diffusion/backend/server.py:649]()

Sources: [ai_diffusion/backend/server.py:60-67](), [ai_diffusion/backend/server.py:340-403]()

## Model Verification and Repair

The Server provides integrity checking for downloaded model files via `verify()` [ai_diffusion/backend/server.py:573]().

```mermaid
flowchart TD
    start["verify(callback)"] --> thread["Run in thread"]
    thread --> scan["Scan all resources<br/>in path and comfy_dir"]
    
    scan --> iter["For each model file"]
    iter --> hash["Compute SHA256"]
    hash --> compare{"Hash matches<br/>expected?"}
    
    compare -->|Yes| next1["Continue"]
    compare -->|No| record["Record VerificationStatus<br/>(mismatch)"]
    
    record --> next1
    next1 --> more1{"More files?"}
    more1 -->|Yes| iter
    more1 -->|No| return["Return list of errors"]
    
    return --> fix{"User requests<br/>fix_models()?"}
    fix -->|Yes| remove["Remove corrupted files"]
    remove --> download["Re-download from URLs"]
    download --> verify2["Verify again"]
```

**Verification States:**

- `in_progress`: Currently computing hash [ai_diffusion/backend/resources.py:34]()
- `mismatch`: Hash doesn't match expected SHA256 [ai_diffusion/backend/resources.py:35]()
- `error`: File not found or read error [ai_diffusion/backend/resources.py:36]()

Sources: [ai_diffusion/backend/server.py:573-646](), [ai_diffusion/backend/resources.py:34-36]()

---

# Page: Server Installation and Lifecycle

# Server Installation and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ai_diffusion/__init__.py](ai_diffusion/__init__.py)
- [ai_diffusion/backend/server.py](ai_diffusion/backend/server.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [scripts/docker/extra_model_paths.yaml](scripts/docker/extra_model_paths.yaml)
- [scripts/docker/nginx/502.html](scripts/docker/nginx/502.html)
- [scripts/docker/nginx/nginx.conf](scripts/docker/nginx/nginx.conf)
- [scripts/docker/pre_start.sh](scripts/docker/pre_start.sh)
- [scripts/docker/start.sh](scripts/docker/start.sh)
- [scripts/file_server.py](scripts/file_server.py)
- [scripts/images.py](scripts/images.py)
- [scripts/package.py](scripts/package.py)
- [scripts/translation.py](scripts/translation.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_client.py](tests/test_client.py)
- [tests/test_image_transfer.py](tests/test_image_transfer.py)
- [tests/test_server.py](tests/test_server.py)
- [tests/test_service.py](tests/test_service.py)
- [tests/test_updates.py](tests/test_updates.py)

</details>



## Purpose and Scope

This page documents the `Server` class and its associated systems that manage the local ComfyUI server installation, configuration, and lifecycle. The `Server` class is responsible for installing ComfyUI and its dependencies, managing the Python environment using `uv`, downloading required models, starting and stopping the server process, and handling upgrades.

For information about connecting to the server and client-server communication, see [7.2 Connection Management](). For backend configuration details and performance settings, see [7.3 Backend Configuration](). For model resource management, see [6.1 Resource Registry and Model Definitions]().

---

## Server Class Architecture

The `Server` class [ai_diffusion/backend/server.py:70-742]() is the central component for managing a local ComfyUI installation. It tracks installation state, manages the Python environment and ComfyUI process, and orchestrates installation, upgrade, and verification operations.

### Server Class Diagram

```mermaid
classDiagram
    class Server {
        +Path path
        +Optional~str~ url
        +ServerBackend backend
        +ServerState state
        +list~str~ missing_resources
        +Optional~Path~ comfy_dir
        +Optional~str~ version
        -Optional~Path~ _uv_cmd
        -Optional~Path~ _python_cmd
        -Path _cache_dir
        -Path _version_file
        -Optional~Process~ _process
        -Optional~Task~ _task
        
        +__init__(path, backend)
        +check_install()
        +async install(callback)
        +async download(packages, callback)
        +async upgrade(callback)
        +async start(port)
        +async run()
        +async stop()
        +async verify(callback)
        +async fix_models(bad_models, callback)
        +async uninstall(callback, delete_models)
    }
    
    class ServerState {
        <<enumeration>>
        not_installed
        missing_resources
        installing
        stopped
        starting
        running
        verifying
        uninstalling
        update_required
    }
    
    class ServerBackend {
        <<enumeration>>
        cpu
        cuda
        mps
        directml
        xpu
    }
    
    class InstallationProgress {
        +str stage
        +DownloadProgress|tuple progress
        +str message
    }
    
    Server --> ServerState
    Server --> ServerBackend
    Server --> InstallationProgress
```

**Sources:** [ai_diffusion/backend/server.py:48-68](), [ai_diffusion/backend/server.py:70-742](), [ai_diffusion/settings.py:22-38]()

### Key Properties

| Property | Type | Purpose |
|----------|------|---------|
| `path` | `Path` | Installation directory root [ai_diffusion/backend/server.py:71]() |
| `url` | `Optional[str]` | Server URL when running (e.g., "127.0.0.1:8188") [ai_diffusion/backend/server.py:72]() |
| `backend` | `ServerBackend` | Hardware backend configuration [ai_diffusion/backend/server.py:73]() |
| `state` | `ServerState` | Current lifecycle state [ai_diffusion/backend/server.py:74]() |
| `missing_resources` | `list[str]` | Resources requiring installation [ai_diffusion/backend/server.py:75]() |
| `comfy_dir` | `Optional[Path]` | Path to ComfyUI installation [ai_diffusion/backend/server.py:76]() |
| `version` | `Optional[str]` | Installed version identifier [ai_diffusion/backend/server.py:77]() |
| `_uv_cmd` | `Optional[Path]` | Path to `uv` package manager [ai_diffusion/backend/server.py:79]() |
| `_python_cmd` | `Optional[Path]` | Path to Python interpreter in venv [ai_diffusion/backend/server.py:80]() |
| `_process` | `Optional[asyncio.subprocess.Process]` | Running ComfyUI process [ai_diffusion/backend/server.py:83]() |
| `_task` | `Optional[asyncio.Task]` | Async task for process monitoring [ai_diffusion/backend/server.py:84]() |

**Sources:** [ai_diffusion/backend/server.py:70-86]()

---

## Server States and Transitions

The `ServerState` enum [ai_diffusion/backend/server.py:48-57]() defines nine distinct states that the server transitions through during its lifecycle.

### State Transition Diagram

```mermaid
stateDiagram-v2
    [*] --> not_installed: Initial state
    
    not_installed --> installing: install()
    not_installed --> uninstalling: uninstall()
    
    missing_resources --> installing: install() or download()
    missing_resources --> starting: start()
    missing_resources --> verifying: verify()
    missing_resources --> uninstalling: uninstall()
    
    installing --> stopped: Success
    installing --> not_installed: Failure
    installing --> missing_resources: Partial success
    
    stopped --> starting: start()
    stopped --> installing: upgrade()
    stopped --> verifying: verify()
    stopped --> uninstalling: uninstall()
    stopped --> update_required: check_install() detects version mismatch
    
    starting --> running: Server ready
    starting --> stopped: Startup failure
    
    running --> stopped: stop() or process exit
    
    verifying --> stopped: Complete
    
    update_required --> installing: upgrade()
    update_required --> uninstalling: uninstall()
    
    uninstalling --> not_installed: Complete
```

**Sources:** [ai_diffusion/backend/server.py:48-57](), [ai_diffusion/backend/server.py:94-173]()

### State Descriptions

| State | Description |
|-------|-------------|
| `not_installed` | No installation exists; path is empty or non-existent [ai_diffusion/backend/server.py:49]() |
| `missing_resources` | Core components installed but custom nodes or models missing [ai_diffusion/backend/server.py:50]() |
| `installing` | Active installation or download in progress [ai_diffusion/backend/server.py:51]() |
| `stopped` | Fully installed and ready to start [ai_diffusion/backend/server.py:52]() |
| `starting` | Server process launching [ai_diffusion/backend/server.py:53]() |
| `running` | Server process active and accepting connections [ai_diffusion/backend/server.py:54]() |
| `verifying` | Checking model file integrity [ai_diffusion/backend/server.py:55]() |
| `uninstalling` | Removal in progress [ai_diffusion/backend/server.py:56]() |
| `update_required` | Version mismatch detected; upgrade needed [ai_diffusion/backend/server.py:57]() |

**Sources:** [ai_diffusion/backend/server.py:48-57]()

---

## Backend Configuration

The `ServerBackend` enum [ai_diffusion/settings.py:22-38]() specifies which hardware acceleration to use for running ComfyUI.

### Supported Backends

| Backend | Description | Platform Support |
|---------|-------------|------------------|
| `cpu` | CPU-only execution | All platforms [ai_diffusion/settings.py:23]() |
| `cuda` | NVIDIA GPU via CUDA | Windows, Linux [ai_diffusion/settings.py:24]() |
| `mps` | Apple Metal Performance Shader | macOS only [ai_diffusion/settings.py:25]() |
| `directml` | DirectML for AMD/Intel GPUs | Windows only [ai_diffusion/settings.py:26]() |
| `xpu` | Intel GPU acceleration | Windows, Linux [ai_diffusion/settings.py:27]() |

**Sources:** [ai_diffusion/settings.py:22-38]()

### Backend Detection and Installation

The backend is specified during `Server` initialization [ai_diffusion/backend/server.py:87-92]() and affects:

1. **PyTorch Installation** - Different index URLs for CUDA vs CPU vs ROCm [ai_diffusion/backend/server.py:261-274]()
2. **Model Requirements** - Some models require CUDA or specific GPU architectures [ai_diffusion/backend/server.py:127-138]()
3. **Server Arguments** - Backend-specific command-line flags [ai_diffusion/backend/server.py:478-489]()

The backend is persisted in the `.version` file alongside the version number [ai_diffusion/backend/server.py:98-105]().

**Sources:** [ai_diffusion/backend/server.py:87-92](), [ai_diffusion/backend/server.py:98-105](), [ai_diffusion/settings.py:22-38]()

---

## Installation Pipeline

Installation follows a multi-stage pipeline that sets up the entire ComfyUI environment from scratch. The process is orchestrated by `Server._install()` [ai_diffusion/backend/server.py:179-213]().

### Installation Flow Diagram

```mermaid
flowchart TD
    Start["install() called"] --> CheckState["State must be:<br/>not_installed, missing_resources,<br/>or update_required"]
    CheckState --> SetState["state = ServerState.installing"]
    SetState --> CreateCache["Create .cache directory"]
    CreateCache --> WriteIncomplete["Write 'incomplete' to .version"]
    
    WriteIncomplete --> CheckUV{"UV installed?"}
    CheckUV -->|No| InstallUV["_install_uv()<br/>Download and run install script"]
    CheckUV -->|Yes| CheckVenv
    InstallUV --> CheckVenv
    
    CheckVenv{"venv exists?"}
    CheckVenv -->|No| CreateVenv["_create_venv()<br/>uv venv --python 3.12"]
    CheckVenv -->|Yes| LogPython
    CreateVenv --> LogPython["_log_python_version()<br/>Log Python and uv versions"]
    
    LogPython --> CheckComfy{"ComfyUI<br/>installed?"}
    CheckComfy -->|No| InstallComfy["_install_comfy()<br/>1. Download ComfyUI archive<br/>2. Extract to path/ComfyUI<br/>3. Install PyTorch<br/>4. Install requirements<br/>5. Configure model paths"]
    CheckComfy -->|Yes| InstallNodes
    InstallComfy --> InstallNodes
    
    InstallNodes["Install custom nodes<br/>(loop)"]
    InstallNodes --> NodeLoop{"More<br/>nodes?"}
    NodeLoop -->|Yes| InstallNode["_install_custom_node()<br/>1. Download node archive<br/>2. Extract to custom_nodes/<br/>3. Install dependencies"]
    InstallNode --> NodeLoop
    NodeLoop -->|No| WriteVersion
    
    WriteVersion["Write version and backend<br/>to .version file"]
    WriteVersion --> SetStopped["state = ServerState.stopped"]
    SetStopped --> CheckInstall["check_install()<br/>Verify installation state"]
    CheckInstall --> End["Installation complete"]
```

**Sources:** [ai_diffusion/backend/server.py:179-213]()

### Installation Stages

#### 1. UV Package Manager Installation

`uv` is used as a high-performance Python package manager. Installation [ai_diffusion/backend/server.py:217-241]():

1. Download platform-specific install script from `https://astral.sh/uv/install.{ps1|sh}`
2. Execute script with `UV_UNMANAGED_INSTALL` environment variable
3. UV binary installed to `{path}/uv/uv[.exe]`

**Sources:** [ai_diffusion/backend/server.py:217-241]()

#### 2. Python Virtual Environment

Created using `uv` [ai_diffusion/backend/server.py:243-252]():

```
uv venv --python 3.12 {path}/venv
```

Python interpreter location:
- Windows: `{path}/venv/Scripts/python.exe`
- Linux/macOS: `{path}/venv/bin/python3`

**Sources:** [ai_diffusion/backend/server.py:243-252]()

#### 3. ComfyUI Installation

ComfyUI installation [ai_diffusion/backend/server.py:254-288]():

1. **Download** ComfyUI archive from GitHub at specific commit hash [ai_diffusion/backend/resources.py:1025]()
2. **Extract** to temporary folder `ComfyUI-{version}`
3. **Install PyTorch** with backend-specific index URL [ai_diffusion/backend/server.py:261-274]():
   - CUDA: `--index-url https://download.pytorch.org/whl/cu128`
   - CPU: `--index-url https://download.pytorch.org/whl/cpu`
   - DirectML: Install `torch-directml` instead of standard PyTorch (obsolete)
   - XPU: `--index-url https://download.pytorch.org/whl/xpu`
4. **Install plugin requirements** from `server_requirements.txt`
5. **Install ComfyUI requirements** from ComfyUI's `requirements.txt`
6. **Configure extra model paths** via `extra_model_paths.yaml`
7. **Rename** folder to `{path}/ComfyUI`

**Sources:** [ai_diffusion/backend/server.py:254-288]()

#### 4. Custom Nodes Installation

Each custom node package [ai_diffusion/backend/server.py:290-307]():

1. Download archive from GitHub or direct URL
2. Extract to `ComfyUI/custom_nodes/{folder}`
3. Install special dependencies (e.g., `insightface` for FaceID, `nunchaku` for acceleration)

Special handling:
- **Insightface** [ai_diffusion/backend/server.py:309-323](): Platform-specific wheels for Windows
- **Nunchaku** [ai_diffusion/backend/server.py:325-334](): CUDA-only, requires specific Torch versions [ai_diffusion/backend/server.py:44]()

**Sources:** [ai_diffusion/backend/server.py:290-334]()

#### 5. Version File

After successful installation, writes `{path}/.version` with format:
```
{version} {backend}
```

Example: `1.52.1 cuda`

During installation, initially writes `incomplete` to mark partial state [ai_diffusion/backend/server.py:188]().

**Sources:** [ai_diffusion/backend/server.py:98-105](), [ai_diffusion/backend/server.py:188](), [ai_diffusion/backend/server.py:210]()

---

## Model Downloads

Model downloading is separate from core installation and handled by `Server.download()` [ai_diffusion/backend/server.py:369-404]().

### Download Process

```mermaid
sequenceDiagram
    participant UI as "UI/Caller"
    participant Server as "Server"
    participant Network as "QNetworkAccessManager"
    participant FS as "File System"
    
    UI->>Server: download(packages, callback)
    Server->>Server: Set state = installing
    
    loop For each package
        Server->>Server: Find ModelResource by ID
        alt Resource not found
            Server-->>UI: Exception: Not found
        end
        
        Server->>Server: Check if already installed
        alt Already installed
            Note over Server: Skip this resource
        else Not installed
            Server->>Server: Install requirements (e.g., insightface)
            
            loop For each file in resource
                Server->>Network: _download_cached(url, target_path)
                Network-->>Server: Download progress
                Server->>UI: callback(stage, progress)
                Network->>FS: Write file
                Network-->>Server: Download complete
            end
        end
    end
    
    Server->>Server: check_install()
    Server->>Server: Restore previous state
    Server-->>UI: Download complete
```

**Sources:** [ai_diffusion/backend/server.py:369-404]()

### Download Helper Function

The `_download_cached()` function [ai_diffusion/backend/server.py:773-781]() checks if a file already exists before downloading:

1. If file exists: Use cached version
2. If not: Download using `network.download()` which supports resume from partial downloads [ai_diffusion/backend/network.py:360-385]()

**Sources:** [ai_diffusion/backend/server.py:773-781](), [ai_diffusion/backend/network.py:360-385]()

---

## Server Lifecycle Operations

### Starting the Server

The `Server.start()` method [ai_diffusion/backend/server.py:469-531]() launches the ComfyUI process:

```mermaid
flowchart TD
    Start["start(port) called"] --> CheckState{"State is<br/>stopped or<br/>missing_resources?"}
    CheckState -->|No| Error["Raise assertion error"]
    CheckState -->|Yes| SetStarting["state = ServerState.starting"]
    
    SetStarting --> BuildArgs["Build command arguments:<br/>python -su main.py<br/>+ backend flags<br/>+ custom arguments<br/>+ port"]
    
    BuildArgs --> SetEnv["Set environment:<br/>ONEDNN_MAX_CPU_ISA=AVX2"]
    SetEnv --> CreateProcess["create_process()<br/>Launch subprocess"]
    
    CreateProcess --> ReadOutput["Read stdout line by line"]
    ReadOutput --> CheckLine{"Line contains<br/>'To see the GUI<br/>go to:'?"}
    
    CheckLine -->|No| LogLine["Log line to server_log"]
    LogLine --> ReadOutput
    
    CheckLine -->|Yes| ParseURL["Extract URL from line"]
    ParseURL --> SetRunning["state = ServerState.running<br/>url = parsed_url"]
    SetRunning --> CreateTask["Create async task<br/>to continue reading output"]
    CreateTask --> ReturnURL["Return URL"]
    
    Error --> End["Error state"]
    ReturnURL --> End["Server running"]
```

**Sources:** [ai_diffusion/backend/server.py:469-531]()

#### Command Line Arguments

Backend-specific arguments [ai_diffusion/backend/server.py:478-489]():

| Backend | Argument |
|---------|----------|
| CPU | `--cpu` |
| DirectML | `--directml` |
| Others | None |

Additional arguments from `settings.server_arguments` are appended [ai_diffusion/backend/server.py:491]().

**Sources:** [ai_diffusion/backend/server.py:478-491]()

### Running State Management

The `Server.run()` method [ai_diffusion/backend/server.py:533-553]() continues monitoring the process:

1. Reads and logs stdout continuously
2. Waits for process exit
3. Logs exit code
4. Sets state back to `stopped`

The task can be cancelled to stop monitoring without killing the process [ai_diffusion/backend/server.py:550]().

**Sources:** [ai_diffusion/backend/server.py:533-553]()

### Stopping the Server

The `Server.stop()` method [ai_diffusion/backend/server.py:555-565]() gracefully terminates:

1. Calls `process.terminate()`
2. Waits up to 5 seconds for task completion
3. If timeout, logs warning but doesn't force kill

The `terminate()` method [ai_diffusion/backend/server.py:567-573]() provides immediate termination.

**Sources:** [ai_diffusion/backend/server.py:555-573]()

---

## Upgrade Process

Upgrades are triggered when `check_install()` detects a version mismatch or backend change [ai_diffusion/backend/server.py:139-144]().

### Upgrade Flow

```mermaid
flowchart TD
    Start["upgrade(callback) called"] --> CheckState{"State is<br/>update_required?"}
    CheckState -->|No| Error["Assertion error"]
    CheckState -->|Yes| CreateBackup["Create upgrade-{version}<br/>backup directory"]
    
    CreateBackup --> CheckExists{"Backup dir<br/>already exists?"}
    CheckExists -->|Yes| ErrorBackup["Raise exception:<br/>Delete backup first"]
    CheckExists -->|No| MoveComfy["Move ComfyUI to<br/>upgrade-{version}/ComfyUI"]
    
    MoveComfy --> SetNull["Set comfy_dir = None"]
    SetNull --> TryInstall["Try: Install fresh ComfyUI"]
    
    TryInstall --> InstallOK{"Install<br/>successful?"}
    InstallOK -->|No| Restore["Restore from backup"]
    Restore --> ErrorRestore["Raise exception"]
    
    InstallOK -->|Yes| MigrateModels["Migrate models directory"]
    MigrateModels --> MigratePaths["Migrate custom_nodes paths"]
    MigratePaths --> CheckInstall["check_install()"]
    
    CheckInstall --> DeleteBackup["Delete backup directory"]
    DeleteBackup --> Success["Upgrade complete"]
    
    ErrorBackup --> End["Error"]
    ErrorRestore --> End
    Success --> End["Success"]
```

**Sources:** [ai_diffusion/backend/server.py:406-467]()

### Preserved Data

During upgrade, certain directories are preserved [ai_diffusion/backend/server.py:418-421]():

1. `models/` - All downloaded models
2. `custom_nodes/comfyui_controlnet_aux/ckpts/` - Auxiliary model checkpoints

These are moved from the backup to the new installation after ComfyUI is reinstalled [ai_diffusion/backend/server.py:440-453]().

**Sources:** [ai_diffusion/backend/server.py:418-453]()

---

## Model Verification and Repair

The verification system checks model file integrity using SHA256 hashes.

### Verification Process

```mermaid
flowchart TD
    Start["verify(callback) called"] --> SetState["state = ServerState.verifying"]
    SetState --> RunThread["Run verification in thread<br/>(blocking I/O)"]
    
    RunThread --> IterModels["Iterate all installed<br/>ModelResource objects"]
    IterModels --> LoopModels{"More<br/>models?"}
    
    LoopModels -->|Yes| CheckFiles["For each file in model"]
    CheckFiles --> ComputeHash["Compute SHA256 hash<br/>of file on disk"]
    CompareHash{"Hash matches<br/>expected?"}
    
    CompareHash -->|No| RecordError["Add to errors list:<br/>VerificationState.mismatch"]
    CompareHash -->|Yes| RecordOK["VerificationState.in_progress"]
    
    RecordError --> UpdateProgress["callback(progress)"]
    RecordOK --> UpdateProgress
    UpdateProgress --> LoopModels
    
    LoopModels -->|No| SetStopped["state = ServerState.stopped"]
    SetStopped --> ReturnErrors["Return errors list"]
    ReturnErrors --> End["Verification complete"]
```

**Sources:** [ai_diffusion/backend/server.py:575-621]()

### VerificationStatus

Each file produces a `VerificationStatus` [ai_diffusion/backend/resources.py:1134-1155]() with states:
- `in_progress`: Currently being checked
- `mismatch`: SHA256 doesn't match expected value
- `error`: File read error or exception

**Sources:** [ai_diffusion/backend/server.py:593-615]()

### Automatic Repair

The `fix_models()` method [ai_diffusion/backend/server.py:623-647]() repairs corrupted files:

1. Takes list of `VerificationStatus` with mismatches
2. For each mismatch:
   - Delete corrupted file
   - Re-download from original URL using `_download_cached()`
3. Restore previous state after completion

**Sources:** [ai_diffusion/backend/server.py:623-647]()

---

## Uninstallation

The `Server.uninstall()` method [ai_diffusion/backend/server.py:649-721]() removes the installation.

### Uninstall Process

```mermaid
flowchart TD
    Start["uninstall(callback, delete_models)"] --> CheckState{"State allows<br/>uninstall?"}
    CheckState -->|No| Error["Assertion error"]
    CheckState -->|Yes| SetState["state = ServerState.uninstalling"]
    
    SetState --> CheckComfy{"ComfyUI<br/>exists?"}
    CheckComfy -->|Yes| CheckModelsFlag{"delete_models<br/>= False?"}
    CheckModelsFlag -->|Yes| SafeRemoveModels["Try: safe_remove_dir(models)<br/>Fails if large files present"]
    CheckModelsFlag -->|No| RemoveComfy["remove_subdir(comfy_dir)"]
    
    SafeRemoveModels --> ErrorCheck{"Error?"}
    ErrorCheck -->|Yes| ErrorModels["Raise: Move models manually"]
    ErrorCheck -->|No| RemoveComfy
    
    RemoveComfy --> CheckPython["Embedded Python<br/>exists?"]
    CheckPython -->|Yes| RemovePython["remove_subdir(python)"]
    CheckPython -->|No| CheckVenv
    RemovePython --> CheckVenv
    
    CheckVenv{"venv exists?"}
    CheckVenv -->|Yes| RemoveVenv["remove_subdir(venv)"]
    CheckVenv -->|No| CheckCache
    RemoveVenv --> CheckCache
    
    CheckCache{"Cache exists?"}
    CheckCache -->|Yes| RemoveCache["remove_subdir(.cache)"]
    CheckCache -->|No| CheckUV
    RemoveCache --> CheckUV
    
    CheckUV{"UV exists?"}
    CheckUV -->|Yes| RemoveUV["remove_subdir(uv)"]
    CheckUV -->|No| WriteIncomplete
    RemoveUV --> WriteIncomplete
    
    WriteIncomplete["Write 'incomplete'<br/>to .version"]
    WriteIncomplete --> CheckModelsDir{"delete_models<br/>= True?"}
    CheckModelsDir -->|Yes| RemoveModels["remove_subdir(models)"]
    CheckModelsDir -->|No| SetStopped
    RemoveModels --> RemoveRoot["remove_subdir(path)"]
    RemoveRoot --> SetStopped
    
    SetStopped["state = ServerState.stopped"]
    SetStopped --> CheckInstall["check_install()"]
    CheckInstall --> End["Uninstall complete"]
```

**Sources:** [ai_diffusion/backend/server.py:649-721]()

### Safe Removal

The `safe_remove_dir()` function [ai_diffusion/backend/server.py:862-874]() prevents accidental deletion of models:

1. Scans directory recursively
2. Checks each file:
   - If file > `max_size` (default 12MB): Raise exception
   - If file has `.safetensors` extension: Raise exception
3. Only removes directory if all files are small non-model files

**Sources:** [ai_diffusion/backend/server.py:862-874]()

---

## Installation Status Detection

The `check_install()` method [ai_diffusion/backend/server.py:94-173]() scans the installation directory to determine current state.

### Detection Logic

```mermaid
flowchart TD
    Start["check_install() called"] --> ClearResources["missing_resources = []"]
    ClearResources --> CheckVersion["Read .version file"]
    
    CheckVersion --> ParseVersion["Parse version and backend"]
    ParseVersion --> FindComfy["Find ComfyUI directory<br/>Look for main.py, nodes.py"]
    FindComfy --> FindUV["Find UV executable<br/>In path/uv or system PATH"]
    FindUV --> FindPython["Find Python in venv<br/>Windows: Scripts/python.exe<br/>Unix: bin/python3"]
    
    FindPython --> CheckMismatch["Check for version or<br/>backend mismatch"]
    CheckMismatch --> HasComfyPython{"Has ComfyUI<br/>and Python?"}
    
    HasComfyPython -->|No| SetNotInstalled["state = not_installed<br/>missing = all_resources"]
    HasComfyPython -->|Yes| CheckNodes["Check custom nodes<br/>in custom_nodes/"]
    
    CheckNodes --> CheckModels["Check required models<br/>in models/ folders"]
    CheckModels --> AnyMissing{"Any missing<br/>components?"}
    
    AnyMissing -->|Yes| SetMissingResources["state = missing_resources"]
    AnyMissing -->|No| CheckUpdate{"Update<br/>required?"}
    
    CheckUpdate -->|Yes| SetUpdateRequired["state = update_required"]
    CheckUpdate -->|No| CheckIncomplete{"Version file<br/>= 'incomplete'?"}
    
    CheckIncomplete -->|Yes| SetUpdateRequired2["state = update_required"]
    CheckIncomplete -->|No| SetStopped["state = stopped"]
```

**Sources:** [ai_diffusion/backend/server.py:94-173]()

---

## Progress Reporting

All long-running operations accept a callback function with signature `Callable[[InstallationProgress], None]` [ai_diffusion/backend/server.py:65]().

### InstallationProgress Structure

```python
class InstallationProgress(NamedTuple):
    stage: str                                      # Current operation
    progress: DownloadProgress | tuple[int, int] | None  # Progress info
    message: str = ""                              # Status message
```

**Sources:** [ai_diffusion/backend/server.py:59-63]()

### Progress Types

1. **Download Progress**: `DownloadProgress(received, total, speed, value)` [ai_diffusion/backend/network.py:330]()
2. **Count Progress**: `(current, total)` tuple for discrete steps [ai_diffusion/backend/server.py:61]()
3. **Message Only**: `progress=None` with descriptive message [ai_diffusion/backend/server.py:62]()

**Sources:** [ai_diffusion/backend/server.py:59-63](), [ai_diffusion/backend/network.py:330-336]()

---

## Error Handling

### Common Error Parsing

The `parse_common_errors()` function [ai_diffusion/backend/server.py:1019-1069]() translates technical errors into user-friendly messages:

| Original Error Pattern | User-Friendly Message |
|------------------------|----------------------|
| Connection timeout during PyTorch download | "Connection to download.pytorch.org timed out..." |
| OOM during model loading | "Ran out of memory while loading model..." |
| Missing Visual C++ | "Missing Visual C++ Redistributable..." |
| CUDA initialization failed | "Failed to initialize CUDA..." |

**Sources:** [ai_diffusion/backend/server.py:1019-1069]()

### Recovery Patterns

Most operations follow this pattern [ai_diffusion/backend/server.py:355-367]():

```python
prev_state = self.state
try:
    self.state = ServerState.installing
    # ... perform operation ...
except Exception as e:
    log.exception(f"Operation failed: {e}")
    raise Exception(parse_common_errors(str(e)))
finally:
    self.state = prev_state
    self.check_install()
```

**Sources:** [ai_diffusion/backend/server.py:355-367]()

---

## Testing Infrastructure

The test suite `tests/test_server.py` validates server lifecycle operations.

### Test Coverage

| Test | Purpose |
|------|---------|
| `test_install_and_run` | Full installation from scratch, upgrade, start/stop [tests/test_server.py:65-117]() |
| `test_run_external` | Start/stop existing installation [tests/test_server.py:119-136]() |
| `test_extra_model_dirs` | Verify model directory structure [tests/test_server.py:138-148]() |
| `test_verify_and_fix` | Corruption detection and repair [tests/test_server.py:150-181]() |
| `test_uninstall` | Clean removal with/without models [tests/test_server.py:183-200]() |

**Sources:** [tests/test_server.py:65-200]()

---

# Page: Connection Management

# Connection Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/model/connection.py](ai_diffusion/model/connection.py)
- [ai_diffusion/model/custom_workflow.py](ai_diffusion/model/custom_workflow.py)
- [ai_diffusion/model/jobs.py](ai_diffusion/model/jobs.py)
- [ai_diffusion/model/model.py](ai_diffusion/model/model.py)
- [ai_diffusion/model/region.py](ai_diffusion/model/region.py)
- [ai_diffusion/model/root.py](ai_diffusion/model/root.py)
- [ai_diffusion/model/updates.py](ai_diffusion/model/updates.py)
- [ai_diffusion/settings.py](ai_diffusion/settings.py)
- [ai_diffusion/style.py](ai_diffusion/style.py)
- [ai_diffusion/text.py](ai_diffusion/text.py)
- [ai_diffusion/ui/autocomplete.py](ai_diffusion/ui/autocomplete.py)
- [ai_diffusion/ui/server.py](ai_diffusion/ui/server.py)
- [ai_diffusion/ui/settings.py](ai_diffusion/ui/settings.py)
- [ai_diffusion/ui/settings_widgets.py](ai_diffusion/ui/settings_widgets.py)
- [ai_diffusion/ui/style.py](ai_diffusion/ui/style.py)
- [ai_diffusion/ui/theme.py](ai_diffusion/ui/theme.py)
- [tests/mock/client.py](tests/mock/client.py)
- [tests/test_connection.py](tests/test_connection.py)
- [tests/test_settings.py](tests/test_settings.py)
- [tests/test_text.py](tests/test_text.py)

</details>



This page documents the `Connection` class and its role in establishing and maintaining connections to AI generation backends. The `Connection` class acts as a central orchestrator that manages client instances, handles authentication, routes messages, and maintains connection state.

For information about the different backend modes and their configuration requirements, see [Backend Configuration](#7.3). For details on server installation and lifecycle management, see [Server Installation and Lifecycle](#7.1).

**Sources:** [ai_diffusion/model/connection.py:1-250]()

## Connection Class Architecture

The `Connection` class ([ai_diffusion/model/connection.py:64-250]()) is a singleton managed by the `Root` object. It inherits from `QObject` and `ObservableProperties` to provide signal-based reactivity. The class maintains a single `Client` instance at a time and coordinates all communication with the backend server.

**Key Responsibilities:**
- Instantiate and manage `ComfyClient` or `CloudClient` based on `ServerMode` ([ai_diffusion/settings.py:18-22]()).
- Track connection state through the `ConnectionState` enum.
- Handle OAuth authentication flows for cloud services ([ai_diffusion/backend/cloud_client.py:168-233]()).
- Discover available models after successful connection.
- Route incoming messages to the appropriate document `Model` instances.
- Manage the `AutoUpdate` system for plugin version checking ([ai_diffusion/model/updates.py:28-100]()).
- Apply performance presets based on detected hardware capabilities.

### Connection Architecture Diagram
```mermaid
graph TB
    subgraph "Connection Manager [ai_diffusion/model/connection.py]"
        Connection["Connection<br/>(QObject, ObservableProperties)"]
        State["state: ConnectionState"]
        ClientPtr["_client: Client | None"]
        Task["_task: asyncio.Task | None"]
        Error["error: str<br/>error_kind: str"]
        Resources["missing_resources: MissingResources"]
    end
    
    subgraph "Client Implementations"
        ClientABC["Client (ABC) [ai_diffusion/backend/client.py]"]
        ComfyClient["ComfyClient [ai_diffusion/backend/comfy_client.py]"]
        CloudClient["CloudClient [ai_diffusion/backend/cloud_client.py]"]
    end
    
    subgraph "State and Signals"
        StateEnum["ConnectionState enum:<br/>- disconnected<br/>- connecting<br/>- connected<br/>- error<br/>- discover_models<br/>- auth_missing<br/>- auth_pending<br/>- auth_error"]
        Signals["PyQt Signals:<br/>- state_changed<br/>- error_changed<br/>- progress_changed<br/>- models_changed<br/>- message_received"]
    end
    
    subgraph "External Dependencies"
        Settings["settings (ServerMode) [ai_diffusion/settings.py]"]
        Root["root.connection [ai_diffusion/model/root.py]"]
        DocModel["DocumentModel [ai_diffusion/model/model.py]"]
        AutoUpdate["AutoUpdate [ai_diffusion/model/updates.py]"]
    end
    
    Connection --> State
    Connection --> ClientPtr
    Connection --> Task
    Connection --> Error
    Connection --> Resources
    
    ClientPtr --> ComfyClient
    ClientPtr --> CloudClient
    ClientABC --> ComfyClient
    ClientABC --> CloudClient
    
    State --> StateEnum
    Connection --> Signals
    
    Settings --> Connection
    Root --> Connection
    Connection --> DocModel
    Connection --> AutoUpdate
```

**Sources:** [ai_diffusion/model/connection.py:64-90](), [ai_diffusion/model/root.py:44-46](), [ai_diffusion/model/model.py:166-187]()

## Connection State Machine

The connection lifecycle is modeled as a state machine using the `ConnectionState` enum ([ai_diffusion/model/connection.py:20-32]()). Each state represents a distinct phase in the connection process.

### State Definitions

| State | Value | Description |
|-------|-------|-------------|
| `disconnected` | 0 | No active connection, ready to connect. |
| `connecting` | 1 | Connection attempt in progress. |
| `connected` | 2 | Successfully connected, ready for operations. |
| `error` | 3 | Connection failed with error. |
| `discover_models` | 10 | Connected, discovering available models from server. |
| `auth_missing` | 20 | Cloud mode requires authentication token. |
| `auth_requesting` | 21 | Initiating OAuth sign-in flow. |
| `auth_pending` | 22 | Waiting for user to complete sign-in in browser. |
| `auth_error` | 23 | Authentication failed. |

### Connection State Transition Diagram
```mermaid
stateDiagram-v2
    [*] --> disconnected
    
    disconnected --> connecting: connect()
    disconnected --> auth_missing: ServerMode.cloud<br/>no token
    
    auth_missing --> auth_requesting: sign_in()
    auth_requesting --> auth_pending: OAuth URL opened
    auth_pending --> disconnected: token received
    auth_pending --> auth_error: auth failed
    auth_error --> auth_requesting: retry
    auth_error --> disconnected: change mode
    
    connecting --> discover_models: ComfyClient<br/>connected
    connecting --> connected: CloudClient<br/>connected
    connecting --> error: connection failed
    connecting --> auth_missing: 401 Unauthorized
    
    discover_models --> connected: models discovered
    discover_models --> error: missing resources
    
    connected --> disconnected: disconnect()
    connected --> error: connection lost
    
    error --> disconnected: clear error
    error --> connecting: retry
    
    disconnected --> [*]
```

**Sources:** [ai_diffusion/model/connection.py:20-32](), [ai_diffusion/model/connection.py:212-232]()

## Connection Flows by Backend Mode

The connection process differs based on the configured `ServerMode` ([ai_diffusion/settings.py:18-22]()).

### Managed Server Mode
In managed mode, the plugin controls a local ComfyUI installation via the `Server` class ([ai_diffusion/backend/server.py:70]()).

```mermaid
sequenceDiagram
    participant UI as Settings UI [ui/settings.py]
    participant Connection as Connection [model/connection.py]
    participant Server as Server [backend/server.py]
    participant ComfyClient as ComfyClient [backend/comfy_client.py]
    participant ComfyUI as Local ComfyUI Process
    
    UI->>Server: start()
    Note over Server: Start local process<br/>(see section 7.1)
    Server-->>UI: url (127.0.0.1:8188)
    
    UI->>Connection: _connect(url, ServerMode.managed)
    Connection->>Connection: state = connecting
    
    Connection->>ComfyClient: connect(url)
    ComfyClient->>ComfyUI: HTTP GET /system_stats
    ComfyUI-->>ComfyClient: device info
    ComfyClient->>ComfyUI: WS connect /ws
    ComfyUI-->>ComfyClient: connected
    ComfyClient-->>Connection: ComfyClient instance
    
    Connection->>Connection: state = discover_models
    Connection->>ComfyClient: discover_models(refresh=False)
    
    loop For each model kind
        ComfyClient->>ComfyUI: GET /api/etn/model_info
        ComfyUI-->>ComfyClient: model list
        Connection->>Connection: progress = (current, total)
    end
    
    ComfyClient-->>Connection: discovery complete
    
    alt Missing required resources
        Connection->>Connection: state = error<br/>missing_resources = MissingResources
    else All requirements met
        Connection->>Connection: state = connected
        Connection->>Connection: apply_performance_preset()
        Connection->>Connection: create message handler task
        Connection->>UI: models_changed signal
    end
```

**Sources:** [ai_diffusion/model/connection.py:84-128](), [ai_diffusion/backend/comfy_client.py:115-178](), [ai_diffusion/backend/server.py:37-60]()

### Cloud Service Mode
Cloud mode uses OAuth authentication and connects to the hosted cloud API via `CloudClient` ([ai_diffusion/backend/cloud_client.py:32]()).

```mermaid
sequenceDiagram
    participant UI as Settings UI [ui/settings.py]
    participant Connection as Connection [model/connection.py]
    participant CloudClient as CloudClient [backend/cloud_client.py]
    participant Browser
    participant CloudAPI as Cloud API (interstice.cloud)
    
    alt No access token
        Connection->>Connection: state = auth_missing
        UI->>Connection: sign_in()
        
        Connection->>CloudClient: sign_in()
        Connection->>Connection: state = auth_requesting
        
        CloudClient->>CloudAPI: POST /auth/device/init
        CloudAPI-->>CloudClient: device_code, verification_uri
        
        Connection->>Connection: state = auth_pending
        Connection->>Browser: openUrl(verification_uri)
        
        loop Poll for completion
            CloudClient->>CloudAPI: POST /auth/device/poll
            alt Completed
                CloudAPI-->>CloudClient: 200 + access_token
            end
        end
        
        CloudClient-->>Connection: access_token
        Connection->>Connection: settings.access_token = token
        Connection->>Connection: _connect(..., token)
    end
    
    Connection->>Connection: state = connecting
    Connection->>CloudClient: connect(url, token)
    CloudClient->>CloudAPI: GET /user
    CloudAPI-->>CloudClient: user info
    CloudClient-->>Connection: client instance
    Connection->>Connection: state = connected
```

**Sources:** [ai_diffusion/model/connection.py:63-82](), [ai_diffusion/backend/cloud_client.py:168-233](), [ai_diffusion/ui/settings.py:135-191]()

## Message Handling and Routing

The `Connection` class acts as a message router, receiving messages from the client and forwarding them to the appropriate document `Model` instances via the `Root` coordinator ([ai_diffusion/model/root.py:164-170]()).

### Message Handler Lifecycle
The message handler runs as a long-lived async task `_handle_messages` ([ai_diffusion/model/connection.py:178-194]()):

1. **Async Context**: Wraps the client in an `async with` block to manage connection lifetime.
2. **Listener**: Iterates over `client.listen()` async generator.
3. **Dispatch**: Passes each `ClientMessage` to `_handle_message()`.

### Routing Logic
The `_handle_message()` method ([ai_diffusion/model/connection.py:196-210]()) routes based on the message type:

- **System Events**: Errors without job IDs or disconnection events update the `Connection` state and error properties.
- **Workflow Publication**: `ClientEvent.published` updates the local `_workflows` cache and emits signals ([ai_diffusion/model/connection.py:206-209]()).
- **Job Events**: Progress and finish events are emitted via `message_received`. The `Root` object listens to this signal and routes the message to the correct `DocumentModel` using `_find_model(job_id)` ([ai_diffusion/model/root.py:164-170]()).

**Sources:** [ai_diffusion/model/connection.py:178-210](), [ai_diffusion/model/root.py:164-170](), [ai_diffusion/backend/client.py:11-14]()

## Auto-Update System

The `AutoUpdate` class ([ai_diffusion/model/updates.py:28-100]()) is integrated into the connection lifecycle to ensure the plugin stays current.

- **Trigger**: A check is performed on startup if `settings.auto_update` is enabled ([ai_diffusion/model/updates.py:53]()).
- **Logic**: It fetches version information from a remote manifest. If a newer version is found, the state transitions to `UpdateState.available` ([ai_diffusion/model/updates.py:20]()).
- **UI Integration**: The `SettingsDialog` ([ai_diffusion/ui/settings.py:1008]()) displays update status and provides a button to trigger the update process.

**Sources:** [ai_diffusion/model/updates.py:28-100](), [ai_diffusion/ui/settings.py:1008-1025](), [ai_diffusion/settings.py:173-176]()

## Performance Preset Application

After successful connection, the `Connection` automatically configures performance settings based on detected hardware capabilities through `apply_performance_preset()` ([ai_diffusion/model/connection.py:238-250]()).

### Detection Logic
The `DeviceInfo` object ([ai_diffusion/backend/client.py:44-53]()) provided by the client is used to select a `PerformancePreset` ([ai_diffusion/settings.py:65-72]()):

- **CPU**: If device type is "cpu".
- **Low**: If VRAM ≤ 6GB.
- **Medium**: If VRAM ≤ 12GB.
- **High**: If VRAM > 12GB.
- **Cloud**: If connected to `CloudClient`.

These presets modify internal values for `batch_size`, `resolution_multiplier`, and `max_pixel_count` to optimize for the available hardware ([ai_diffusion/settings.py:431-458]()).

**Sources:** [ai_diffusion/model/connection.py:238-250](), [ai_diffusion/settings.py:65-72](), [ai_diffusion/settings.py:431-458]()

## Public API and Signals

### Methods
- `connect()`: Starts the connection process using current settings ([ai_diffusion/model/connection.py:129-132]()).
- `disconnect()`: Cancels the message task and resets state ([ai_diffusion/model/connection.py:134-144]()).
- `interrupt()`: Requests the client to stop current generation execution ([ai_diffusion/model/connection.py:146-147]()).
- `refresh()`: Forces a reload of models and node definitions from the server ([ai_diffusion/model/connection.py:152-158]()).

### Signals
- `state_changed(ConnectionState)`: Emitted when the connection state transitions ([ai_diffusion/model/connection.py:39]()).
- `models_changed()`: Emitted when the available models list is updated ([ai_diffusion/model/connection.py:42]()).
- `message_received(ClientMessage)`: Emitted for job-specific updates from the backend ([ai_diffusion/model/connection.py:43]()).

**Sources:** [ai_diffusion/model/connection.py:34-44](), [ai_diffusion/model/connection.py:129-158]()

---

# Page: Backend Configuration

# Backend Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ai_diffusion/__init__.py](ai_diffusion/__init__.py)
- [ai_diffusion/backend/requirements/base.in](ai_diffusion/backend/requirements/base.in)
- [ai_diffusion/backend/requirements/linux-cpu.txt](ai_diffusion/backend/requirements/linux-cpu.txt)
- [ai_diffusion/backend/requirements/linux-cuda.txt](ai_diffusion/backend/requirements/linux-cuda.txt)
- [ai_diffusion/backend/requirements/linux-cuda126.txt](ai_diffusion/backend/requirements/linux-cuda126.txt)
- [ai_diffusion/backend/requirements/linux-rocm.txt](ai_diffusion/backend/requirements/linux-rocm.txt)
- [ai_diffusion/backend/requirements/linux-xpu.txt](ai_diffusion/backend/requirements/linux-xpu.txt)
- [ai_diffusion/backend/requirements/macos-cpu.txt](ai_diffusion/backend/requirements/macos-cpu.txt)
- [ai_diffusion/backend/requirements/macos-mps.txt](ai_diffusion/backend/requirements/macos-mps.txt)
- [ai_diffusion/backend/requirements/rocm-windows-deps.in](ai_diffusion/backend/requirements/rocm-windows-deps.in)
- [ai_diffusion/backend/requirements/rocm-windows.in](ai_diffusion/backend/requirements/rocm-windows.in)
- [ai_diffusion/backend/requirements/windows-cpu.txt](ai_diffusion/backend/requirements/windows-cpu.txt)
- [ai_diffusion/backend/server.py](ai_diffusion/backend/server.py)
- [ai_diffusion/presets/models.json](ai_diffusion/presets/models.json)
- [ai_diffusion/styles/flux2-klein.json](ai_diffusion/styles/flux2-klein.json)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [scripts/docker.py](scripts/docker.py)
- [scripts/docker/Dockerfile](scripts/docker/Dockerfile)
- [scripts/docker/nginx/README.md](scripts/docker/nginx/README.md)
- [scripts/docker/requirements.in](scripts/docker/requirements.in)
- [scripts/docker/requirements.txt](scripts/docker/requirements.txt)
- [scripts/download_models.py](scripts/download_models.py)
- [scripts/images.py](scripts/images.py)
- [scripts/package.py](scripts/package.py)
- [scripts/translation.py](scripts/translation.py)
- [tests/images/adobe_stock.jpg](tests/images/adobe_stock.jpg)

</details>



This page documents the backend configuration system for the ComfyUI server, including the `ServerBackend` enum that determines which hardware acceleration to use, platform-specific dependency management, hardware detection, and quantization support.

For information about server installation and lifecycle management, see [Server Installation and Lifecycle](7.1). For connection management and state tracking, see [Connection Management](7.2).

## ServerBackend Enumeration

The `ServerBackend` enum defines the available hardware acceleration backends for running ComfyUI. Each backend targets specific hardware platforms and has associated configuration requirements.

**Backend Types and Platform Availability**

```mermaid
graph LR
    subgraph "ServerBackend Enum [ai_diffusion/settings.py]"
        CPU["cpu<br/>CPU execution"]
        CUDA["cuda<br/>NVIDIA GPU (CUDA)"]
        MPS["mps<br/>Apple Metal (MPS)"]
        DirectML["directml<br/>DirectX (Windows GPU)"]
        XPU["xpu<br/>Intel GPU"]
        ROCM["rocm<br/>AMD GPU (ROCm)"]
    end
    
    subgraph "Platform Detection [ai_diffusion/platform_tools.py]"
        Windows["is_windows"]
        macOS["is_macos"]
        Linux["is_linux"]
    end
    
    CPU --> Windows
    CPU --> macOS
    CPU --> Linux
    
    CUDA --> Windows
    CUDA --> Linux
    
    MPS --> macOS
    
    DirectML --> Windows
    
    XPU --> Windows
    XPU --> Linux

    ROCM --> Windows
    ROCM --> Linux
```

Sources: [ai_diffusion/settings.py:22-38](), [ai_diffusion/platform_tools.py:10-12]()

| Backend | Description | Platforms | Requirement File (Managed) |
|---------|-------------|-----------|----------------------------|
| `cpu` | CPU-only execution | All | `windows-cpu.txt` / `linux-cpu.txt` |
| `cuda` | NVIDIA GPU via CUDA | Windows, Linux | `windows-cuda.txt` / `linux-cuda.txt` |
| `mps` | Apple Silicon GPU | macOS only | `macos-mps.txt` |
| `directml` | GPU via DirectML (Obsolete) | Windows only | No longer installable [ai_diffusion/backend/server.py:183]() |
| `xpu` | Intel Arc GPU | Windows, Linux | `windows-xpu.txt` / `linux-xpu.txt` |
| `rocm` | AMD GPU via ROCm | Windows, Linux | `windows-rocm.txt` / `linux-rocm.txt` |

The `ServerBackend` enum stores a human-readable name and platform availability flag. The `supported()` static method filters backends by platform compatibility [ai_diffusion/settings.py:29-31]().

## Backend Selection Logic

### Default Backend Selection
The default backend is selected based on the operating system in `ServerBackend.default()` [ai_diffusion/settings.py:33-38]():
- **macOS**: Returns `ServerBackend.mps` (Metal Performance Shaders).
- **Windows/Linux**: Returns `ServerBackend.cuda` as the preferred default.

### Backend Initialization and Mismatch Detection
The selected backend is tracked in the `.version` file in the server directory alongside the version string [ai_diffusion/backend/server.py:99-105]().

```mermaid
sequenceDiagram
    participant User
    participant Settings["Settings [ai_diffusion/settings.py]"]
    participant Server["Server [ai_diffusion/backend/server.py]"]
    participant VersionFile[".version file"]
    
    User->>Settings: Load settings.json
    User->>Server: Server.__init__(path, backend)
    Server->>Server: self.backend = backend or settings.server_backend
    Server->>Server: check_install()
    
    Server->>VersionFile: Read .version file
    VersionFile-->>Server: "{version} {backend_name}"
    Server->>Server: self._installed_backend = ServerBackend[name]
    
    alt Backend mismatch detected
        Server->>Server: state = ServerState.update_required
    else Version mismatch
        Server->>Server: state = ServerState.update_required
    end
```

Sources: [ai_diffusion/backend/server.py:86-91](), [ai_diffusion/backend/server.py:93-172]()

The mismatch detection logic in `Server.check_install()` ensures that the server environment is re-provisioned if hardware requirements change [ai_diffusion/backend/server.py:127-138](). Switching between GPU backends (e.g., CUDA to ROCm) or between CPU and GPU triggers an `update_required` state because they rely on different pre-compiled requirement sets [ai_diffusion/backend/server.py:139-144]().

## Dependency Management via Requirements Files

The plugin uses platform-specific, pre-compiled requirement files to ensure consistent environments. These are generated using `uv pip compile` [scripts/package.py:33-72]().

**Requirement Configuration Mapping [scripts/package.py:41-56]():**
- **CUDA**: Uses `cu128` (CUDA 12.8) extra index [scripts/package.py:43]().
- **ROCm**: Uses `rocm7.2` index for Linux [scripts/package.py:46]() and a custom `rocm-windows.in` override for Windows [scripts/package.py:53-55]().
- **XPU**: Uses `xpu` extra index [scripts/package.py:45]().

During installation, `Server._install_requirements()` selects the appropriate `.txt` file based on the detected platform and `self.backend` [ai_diffusion/backend/server.py:314-323]().

Sources: [scripts/package.py:33-72](), [ai_diffusion/backend/server.py:314-323]()

## Hardware Detection and Quantization

The plugin includes specialized logic for modern hardware features and quantization backends like Nunchaku and GGUF.

### CUDA Device Detection
`detect_backend()` in the download utility uses `platform_tools.get_cuda_devices()` to identify hardware capabilities [scripts/download_models.py:142-148]().
- **Blackwell (Compute 10.x)**: Automatically triggers `ModelRequirements.cuda_fp4` [scripts/download_models.py:144-145]().
- **Standard CUDA**: Triggers `ModelRequirements.cuda` [scripts/download_models.py:146-147]().

### Nunchaku and GGUF
- **Nunchaku**: A performance optimization for Flux models. It requires `ServerBackend.cuda` and Python 3.12 [ai_diffusion/backend/server.py:339-342](). It is installed via a specific `.whl` release matching the CUDA/Torch version [ai_diffusion/backend/server.py:344-348]().
- **GGUF**: Supported via the `ComfyUI-GGUF` custom node, which is included in the required custom nodes list [ai_diffusion/backend/resources.py:104](). Requirements for GGUF are compiled into the base server environment [scripts/docker/requirements.in:64-65]().

Sources: [scripts/download_models.py:142-148](), [ai_diffusion/backend/server.py:339-348](), [ai_diffusion/backend/resources.py:104]()

## Performance Presets

Performance presets adjust generation parameters based on hardware capabilities. These are managed in `ai_diffusion/settings.py`.

| Preset | Max Pixel Count | Typical Hardware |
|--------|-----------------|------------------|
| `cpu` | 1,048,576 (1MP) | No dedicated GPU |
| `low` | 2,097,152 (2MP) | GPU ≤ 8GB VRAM |
| `medium` | 6,291,456 (6MP) | GPU 8-16GB VRAM |
| `high` | 12,582,912 (12MP) | GPU > 16GB VRAM |

Sources: [ai_diffusion/settings.py:122-127](), [ai_diffusion/settings.py:431-458]()

## Model-Backend Compatibility

Models in the `models.json` registry can specify hardware requirements. The download script filters these using `_match_backend()` [scripts/download_models.py:47-53]().

```mermaid
flowchart TD
    Model["ModelResource [ai_diffusion/backend/resources.py]"] --> Req{"requirements?"}
    Req -->|cuda_fp4| FP4{"Backend == cuda_fp4?"}
    Req -->|cuda| CUDA{"Backend == cuda?"}
    Req -->|no_cuda| CPU{"Backend == cpu?"}
    
    FP4 -->|Match| Download["Include in Download List"]
    CUDA -->|Match| Download
    CPU -->|Match| Download
    
    FP4 -->|Mismatch| Skip["Skip Model"]
    CUDA -->|Mismatch| Skip
    CPU -->|Mismatch| Skip
```

Sources: [scripts/download_models.py:47-53](), [ai_diffusion/presets/models.json:1-183]()

---

# Page: Control and Regional Conditioning

# Control and Regional Conditioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/backend/comfy_client.py](ai_diffusion/backend/comfy_client.py)
- [ai_diffusion/backend/comfy_workflow.py](ai_diffusion/backend/comfy_workflow.py)
- [ai_diffusion/backend/resources.py](ai_diffusion/backend/resources.py)
- [ai_diffusion/backend/workflow.py](ai_diffusion/backend/workflow.py)
- [ai_diffusion/document.py](ai_diffusion/document.py)
- [ai_diffusion/icons/sd-version-krea2-dark.svg](ai_diffusion/icons/sd-version-krea2-dark.svg)
- [ai_diffusion/icons/sd-version-krea2-light.svg](ai_diffusion/icons/sd-version-krea2-light.svg)
- [ai_diffusion/model/control.py](ai_diffusion/model/control.py)
- [ai_diffusion/styles/krea2-turbo.json](ai_diffusion/styles/krea2-turbo.json)
- [ai_diffusion/ui/animation.py](ai_diffusion/ui/animation.py)
- [ai_diffusion/ui/control.py](ai_diffusion/ui/control.py)
- [ai_diffusion/ui/generation.py](ai_diffusion/ui/generation.py)
- [ai_diffusion/ui/live.py](ai_diffusion/ui/live.py)
- [ai_diffusion/ui/region.py](ai_diffusion/ui/region.py)
- [ai_diffusion/ui/upscale.py](ai_diffusion/ui/upscale.py)
- [ai_diffusion/ui/widget.py](ai_diffusion/ui/widget.py)
- [tests/config.py](tests/config.py)
- [tests/test_resources.py](tests/test_resources.py)

</details>



## Overview

This document describes the control layer and region systems that enable spatial guidance and multi-region composition in the plugin. These systems allow users to guide image generation through reference images, ControlNet conditioning, and spatially-aware text prompts tied to specific areas of the canvas.

**Control layers** apply image-based conditioning (ControlNet and IP-Adapter) that affects the entire generation or specific regions. **Regions** are linked to Krita layers and enable different text prompts to be applied to different spatial areas of the image.

For details, see:
- [Region System Architecture](#8.1)
- [Control Layer System](#8.2)
- [Layer-Region Linking](#8.3)
- [Workflow Integration](#8.4)

---

## Control Layer System

The control layer system provides image-based conditioning through ControlNet and IP-Adapter models. Control layers reference Krita layers and extract pixel data to guide the generation process.

### Control Modes and Categories

Control modes fall into two categories: **ControlNet** (structural guidance) and **IP-Adapter** (reference/style transfer). The `ControlMode` enum [ai_diffusion/backend/resources.py:228-259]() defines the available modes, while `ControlPresets` [ai_diffusion/model/control.py:383-401]() manages default strengths and step ranges.

```mermaid
graph TB
    ControlMode["ControlMode Enum (resources.py)"]
    
    subgraph "IP-Adapter Modes"
        Reference["reference<br/>General reference image"]
        Style["style<br/>Style transfer"]
        Composition["composition<br/>Composition guidance"]
        Face["face<br/>Face reference"]
    end
    
    subgraph "ControlNet"
        Scribble["scribble"]
        LineArt["line_art"]
        Depth["depth"]
        Pose["pose"]
        Inpaint["inpaint"]
    end
    
    ControlMode --> Reference
    ControlMode --> Style
    ControlMode --> Scribble
    ControlMode --> LineArt
    ControlMode --> Inpaint
```

**Sources**: [ai_diffusion/backend/resources.py:228-259](), [ai_diffusion/model/control.py:383-401]()

### ControlLayer Class

The `ControlLayer` class [ai_diffusion/model/control.py:20-208]() represents a single control instance. It tracks the source `layer_id` [ai_diffusion/model/control.py:26](), the `mode` [ai_diffusion/model/control.py:25](), and strength parameters like `strength` [ai_diffusion/model/control.py:28]() and `start`/`end` steps [ai_diffusion/model/control.py:29-30]().

The `ControlLayer.to_api()` method [ai_diffusion/model/control.py:115-136]() prepares the data for the backend, including scaling IP-Adapter images to the required CLIP vision extent [ai_diffusion/model/control.py:133]().

For details, see [Control Layer System](#8.2).

**Sources**: [ai_diffusion/model/control.py:20-136]()

---

## Region System Architecture

The region system enables spatially-aware text prompts by linking Krita layers to text descriptions.

### RootRegion and Region

The `RootRegion` [ai_diffusion/model/region.py:149-371]() manages the global prompt state and a collection of child `Region` objects. Each `Region` [ai_diffusion/model/region.py:25-148]() contains its own `positive` prompt [ai_diffusion/model/region.py:34]() and a `ControlLayerList` [ai_diffusion/model/region.py:45]().

```mermaid
graph LR
    Model["model.DocumentModel (model.py)"]
    RootRegion["RootRegion<br/>(Global Prompts)"]
    Region["Region<br/>(Regional Prompt)"]
    CLL["ControlLayerList (control.py)"]
    CL["ControlLayer (control.py)"]

    Model --> RootRegion
    RootRegion --> Region
    RootRegion --> CLL
    Region --> CLL
    CLL --> CL
```

**Sources**: [ai_diffusion/model/region.py:25-175](), [ai_diffusion/model/control.py:210-272]()

### Regional Processing

The `process_regions` function [ai_diffusion/model/region.py:390-486]() converts the layer-based region system into a spatial mask hierarchy. It handles overlapping masks by subtracting higher-layer masks from lower ones [ai_diffusion/model/region.py:454-460]() and filters regions that fall below a `min_coverage` threshold [ai_diffusion/model/region.py:465]().

For details, see [Region System Architecture](#8.1).

**Sources**: [ai_diffusion/model/region.py:390-486]()

---

## Layer-Region Linking

Regions are linked to Krita layers via UUIDs [ai_diffusion/model/region.py:33](). This link defines the spatial area of the region based on the layer's pixel content or transparency mask.

### Link Resolution

The system supports linking to individual layers or entire groups. `Region.link_target(layer)` [ai_diffusion/model/region.py:134-140]() determines if a layer should be treated as a standalone region or as part of a group-based region.

```mermaid
graph TD
    KritaNode["krita.Node (Krita API)"]
    LayerObj["layer.Layer (layer.py)"]
    RegionObj["region.Region (region.py)"]
    UUID["QUuid (layer_id)"]

    KritaNode -->|uniqueId| UUID
    LayerObj -->|id| UUID
    RegionObj -->|layer_ids| UUID
```

**Sources**: [ai_diffusion/model/region.py:134-140](), [ai_diffusion/layer.py:73-74]()

### UI Synchronization

The `RootRegion` monitors `model.layers.active_changed` [ai_diffusion/model/region.py:179]() to update the `active` region in the UI when the user selects different layers in Krita. This is visually represented in the `ActiveRegionWidget` [ai_diffusion/ui/region.py:89-239]().

For details, see [Layer-Region Linking](#8.3).

**Sources**: [ai_diffusion/model/region.py:179-206](), [ai_diffusion/ui/region.py:89-239]()

---

## Workflow Integration

Regions and control layers are integrated into the generation pipeline through the `ConditioningInput` [ai_diffusion/backend/api.py:53-58]() and `ControlInput` [ai_diffusion/backend/api.py:61-66]() structures.

### Application Logic

During workflow construction in `backend/workflow.py`, the system utilizes the processed region data to guide the diffusion process. This allows the backend to apply specific text prompts to masked areas of the latent space via architecture-specific conditioning nodes.

```mermaid
graph LR
    subgraph "Generation Pipeline (workflow.py)"
        ProcReg["process_regions()"]
        ToAPI["ControlLayer.to_api()"]
        Workflow["Workflow Builder"]
    end

    ProcReg -->|RegionInput| Workflow
    ToAPI -->|ControlInput| Workflow
    Workflow -->|ComfyWorkflow| Backend["ComfyUI Server"]
```

For details, see [Workflow Integration](#8.4).

**Sources**: [ai_diffusion/model/region.py:390-486](), [ai_diffusion/model/control.py:115-136](), [ai_diffusion/backend/api.py:53-66]()

---

# Page: Region System Architecture

# Region System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/document.py](ai_diffusion/document.py)
- [ai_diffusion/model/connection.py](ai_diffusion/model/connection.py)
- [ai_diffusion/model/custom_workflow.py](ai_diffusion/model/custom_workflow.py)
- [ai_diffusion/model/jobs.py](ai_diffusion/model/jobs.py)
- [ai_diffusion/model/model.py](ai_diffusion/model/model.py)
- [ai_diffusion/model/region.py](ai_diffusion/model/region.py)
- [ai_diffusion/model/root.py](ai_diffusion/model/root.py)
- [ai_diffusion/model/updates.py](ai_diffusion/model/updates.py)
- [ai_diffusion/text.py](ai_diffusion/text.py)
- [ai_diffusion/ui/animation.py](ai_diffusion/ui/animation.py)
- [ai_diffusion/ui/autocomplete.py](ai_diffusion/ui/autocomplete.py)
- [ai_diffusion/ui/control.py](ai_diffusion/ui/control.py)
- [ai_diffusion/ui/generation.py](ai_diffusion/ui/generation.py)
- [ai_diffusion/ui/live.py](ai_diffusion/ui/live.py)
- [ai_diffusion/ui/region.py](ai_diffusion/ui/region.py)
- [ai_diffusion/ui/upscale.py](ai_diffusion/ui/upscale.py)
- [ai_diffusion/ui/widget.py](ai_diffusion/ui/widget.py)
- [tests/test_text.py](tests/test_text.py)

</details>



## Purpose and Scope

This document describes the Region System, which enables spatial control over AI image generation by allowing users to define multiple sub-areas within a document, each with its own text prompts and control layers. The system manages the relationship between Krita document layers and region definitions, processes overlapping region masks, and converts regions into conditioning inputs for the workflow pipeline.

For UI components that display and manage regions, see [Region and Control UI](). For how regional conditioning is applied during workflow execution, see [Workflow Integration](). For the control layer system used within regions, see [Control Layer System]().

## Core Concepts

The region system is built around three primary abstractions:

- **RootRegion**: A singleton per document that manages a collection of regions and defines global prompts/control layers applied to all areas.
- **Region**: Represents a spatial sub-area linked to one or more Krita layers, with its own text prompt and control layers.
- **RegionLink**: Describes how layers connect to regions (direct attachment, indirect via parent group, or any connection type).

Regions enable localized generation by:
1. Linking to document layers whose masks define spatial boundaries [ai_diffusion/region.py:92-141]().
2. Attaching region-specific text prompts that override or combine with global prompts [ai_diffusion/region.py:34-45]().
3. Supporting independent control layers per region for fine-grained spatial control [ai_diffusion/region.py:442-445]().
4. Processing overlapping regions into non-overlapping masks for the generation pipeline [ai_diffusion/region.py:448-453]().

**Sources:** [ai_diffusion/model/region.py:1-487](), [ai_diffusion/ui/region.py:1-616]()

## Region Class Hierarchy

```mermaid
classDiagram
    class RootRegion {
        +DocumentModel _model
        +list~Region~ _regions
        +Region _active
        +ControlLayerList control
        +str positive
        +str negative
        +bool negative_enabled
        +emplace() Region
        +create_region(group: bool)
        +find_linked(layer: Layer) Region
        +is_linked(layer: Layer) bool
        +remove(region: Region)
        +add_control()
    }
    
    class Region {
        +RootRegion _parent
        +list~QUuid~ _layers
        +ControlLayerList control
        +str positive
        +str layer_ids
        +link(layer: Layer)
        +unlink(layer: Layer)
        +is_linked(layer: Layer, mode: RegionLink) bool
        +remove()
        +translate_prompt(client: Client)
    }
    
    class RegionLink {
        <<enumeration>>
        direct
        indirect
        any
    }
    
    class ControlLayerList {
        +list~ControlLayer~ _layers
        +add()
        +remove(control: ControlLayer)
        +to_api(bounds: Bounds) list~ControlInput~
    }
    
    RootRegion "1" --o "*" Region : manages
    RootRegion "1" --* "1" ControlLayerList : has
    Region "1" --* "1" ControlLayerList : has
    Region ..> RegionLink : uses
    
    class Layer {
        +QUuid id
        +str name
        +LayerType type
        +Bounds bounds
        +get_mask(bounds: Bounds) Image
    }
```

**Sources:** [ai_diffusion/model/region.py:25-148](), [ai_diffusion/model/region.py:149-371](), [ai_diffusion/model/control.py:213-275]()

## Region-Layer Linking Mechanism

Regions establish spatial boundaries by linking to Krita document layers. The linking system supports both direct and indirect connections through layer groups.

### Link Types and Resolution

| Link Type | Description | Use Case |
|-----------|-------------|----------|
| `RegionLink.direct` | Layer ID is explicitly in region's `_layers` list | Direct region assignment |
| `RegionLink.indirect` | Layer is child of a group linked to region | Group-based region workflow |
| `RegionLink.any` | Either direct or indirect connection | Query if layer belongs to any region |

```mermaid
graph TB
    subgraph "Layer Hierarchy"
        Root["Document Root"]
        GroupA["Group Layer A<br/>(linked to Region 1)"]
        LayerA1["Paint Layer A1"]
        LayerA2["Paint Layer A2"]
        LayerB["Paint Layer B<br/>(linked to Region 2)"]
        
        Root --> GroupA
        Root --> LayerB
        GroupA --> LayerA1
        GroupA --> LayerA2
    end
    
    subgraph "Region System"
        R1["Region 1<br/>_layers: [GroupA.id]"]
        R2["Region 2<br/>_layers: [LayerB.id]"]
        
        R1 -.direct link.-> GroupA
        R1 -.indirect link.-> LayerA1
        R1 -.indirect link.-> LayerA2
        R2 -.direct link.-> LayerB
    end
    
    subgraph "Link Target Resolution"
        LinkTarget["Region.link_target(layer)<br/>Returns layer or parent group"]
    end
    
    LayerA1 --> LinkTarget
    LinkTarget --> GroupA
```

The `Region.link_target()` static method determines the appropriate linking target:
- For group layers: returns the group itself [ai_diffusion/model/region.py:135-136]().
- For paint layers: returns parent group if it exists and is not root, otherwise returns the layer [ai_diffusion/model/region.py:137-140]().
- This enables non-destructive workflows where moving a layer into a group promotes the region link to the group.

**Sources:** [ai_diffusion/model/region.py:92-141](), [ai_diffusion/model/region.py:133-141](), [ai_diffusion/model/region.py:321-328]()

### Layer ID Persistence

Regions store linked layer IDs as a comma-separated string in the `layer_ids` property (persisted to document) [ai_diffusion/model/region.py:33](). The `_layers` list caches parsed `QUuid` objects [ai_diffusion/model/region.py:31]():

```python
layer_ids = "uuid1,uuid2,uuid3"  # Persisted string [ai_diffusion/model/region.py:33]
_layers = [QUuid("uuid1"), QUuid("uuid2"), QUuid("uuid3")]  # Cached list [ai_diffusion/model/region.py:31]
```

When layers are deleted, `_get_layers()` prunes invalid IDs and updates both representations [ai_diffusion/model/region.py:47-52]().

**Sources:** [ai_diffusion/model/region.py:47-67]()

## Prompt and Conditioning Architecture

The region system supports multi-level text prompt composition:

1. **Global Prompts** (`RootRegion.positive`, `RootRegion.negative`): Applied to all areas [ai_diffusion/model/region.py:155-156]().
2. **Regional Prompts** (`Region.positive`): Applied only within region boundaries [ai_diffusion/model/region.py:34]().
3. **Merged Prompts**: Regional prompts are merged with global using `text.merge_prompt()` [ai_diffusion/text.py:63-72]().

```mermaid
graph LR
    subgraph "Prompt Sources"
        GlobalPos["RootRegion.positive<br/>'landscape, outdoors'"]
        GlobalNeg["RootRegion.negative<br/>'blurry'"]
        Region1Pos["Region 1.positive<br/>'person, portrait'"]
        Region2Pos["Region 2.positive<br/>'building, architecture'"]
    end
    
    subgraph "Prompt Merging"
        Merge["text.merge_prompt()"]
        GlobalPos --> Merge
        Region1Pos --> Merge
        Region2Pos --> Merge
    end
    
    subgraph "Conditioning Output"
        Cond1["Region 1 Conditioning<br/>'person, portrait, landscape, outdoors'"]
        Cond2["Region 2 Conditioning<br/>'building, architecture, landscape, outdoors'"]
        CondBg["Background Conditioning<br/>'landscape, outdoors'"]
        
        Merge --> Cond1
        Merge --> Cond2
        GlobalPos --> CondBg
    end
    
    GlobalNeg --> AllCond["Applied to all regions"]
```

### Negative Prompt Management

The `RootRegion.negative` prompt is conditionally enabled based on the selected model architecture and CFG scale:
- `negative_enabled`: Enabled when `arch.supports_cfg` and `style.cfg_scale > 1` [ai_diffusion/model/region.py:330-335]().
- `negative_enabled_live`: Enabled when `arch.supports_cfg` and `style.live_cfg_scale > 1` [ai_diffusion/model/region.py:337-342]().

**Sources:** [ai_diffusion/model/region.py:155-170](), [ai_diffusion/model/region.py:329-342](), [ai_diffusion/text.py:63-72]()

## The process_regions() Function

The `process_regions()` function is the core algorithm that converts region definitions into conditioning inputs for workflow generation [ai_diffusion/model/region.py:390](). It handles mask extraction, overlap resolution, and coverage filtering.

### Function Signature and Purpose

```python
def process_regions(
    root: RootRegion,
    bounds: Bounds,
    parent_layer: Layer | None = None,
    min_coverage=0.02,
    time: int | None = None,
) -> tuple[ConditioningInput, list[JobRegion]]
```

**Parameters:**
- `root`: The RootRegion containing all regions [ai_diffusion/model/region.py:391]().
- `bounds`: Generation bounds (typically the selection or canvas extent) [ai_diffusion/model/region.py:392]().
- `parent_layer`: Optional parent layer to restrict regions to its children [ai_diffusion/model/region.py:393]().
- `min_coverage`: Minimum mask coverage threshold (default 2% of bounds area) [ai_diffusion/model/region.py:394]().
- `time`: Optional animation frame time for keyframe-based masks [ai_diffusion/model/region.py:395]().

**Sources:** [ai_diffusion/model/region.py:390-487]()

### Processing Pipeline

```mermaid
flowchart TD
    Start["process_regions() called"] --> CheckParent{"parent_layer<br/>specified?"}
    
    CheckParent -->|Yes| ParentRegion["Find parent_region<br/>linked to parent_layer"]
    CheckParent -->|No| RootOnly["Use RootRegion only"]
    
    ParentRegion --> ParentPrompt["parent_prompt = parent_region.positive<br/>control += parent_region.control"]
    RootOnly --> GlobalCond["Create global ConditioningInput<br/>from RootRegion"]
    ParentPrompt --> GlobalCond
    
    GlobalCond --> CollectLayers["Collect child_layers:<br/>parent_layer.child_layers or<br/>root.layers.all"]
    
    CollectLayers --> FilterLinked["Filter to layers with<br/>direct region links"]
    
    FilterLinked --> CheckEmpty{"Any linked<br/>layers?"}
    CheckEmpty -->|No| ReturnGlobal["Return global conditioning"]
    
    CheckEmpty -->|Yes| ExtractMasks["For each layer:<br/>1. Compute layer bounds<br/>2. Check rough coverage<br/>3. Extract mask: layer.get_mask(bounds)<br/>4. Create RegionInput"]
    
    ExtractMasks --> SubtractOverlap["Iterate regions bottom-to-top:<br/>Subtract accumulated_mask from<br/>current region mask"]
    
    SubtractOverlap --> FilterCoverage["Filter regions:<br/>coverage > min_coverage"]
    
    FilterCoverage --> CheckSingle{"Single region<br/>covers >90%?"}
    CheckSingle -->|Yes| UseSingle["Use as global conditioning<br/>(optimization)"]
    
    CheckSingle -->|No| CheckBg{"Total coverage<br/>< 95%?"}
    CheckBg -->|Yes| AddBackground["Add background region<br/>with inverted accumulated_mask"]
    CheckBg -->|No| BuildRegional["Build regional ConditioningInput"]
    AddBackground --> BuildRegional
    
    BuildRegional --> Return["Return ConditioningInput<br/>with regions list"]
    UseSingle --> Return
    ReturnGlobal --> Return
```

**Sources:** [ai_diffusion/model/region.py:390-487]()

### Mask Overlap Resolution

The algorithm processes regions from bottom to top (as they appear in the layer stack), subtracting overlapping areas to ensure each pixel is assigned to exactly one region prompt [ai_diffusion/model/region.py:448-453]():

```mermaid
graph LR
    subgraph "Original Masks"
        M1["Region 1 Mask<br/>(layer at top)"]
        M2["Region 2 Mask<br/>(layer in middle)"]
        M3["Region 3 Mask<br/>(layer at bottom)"]
    end
    
    subgraph "Processing Order (bottom to top)"
        direction TB
        Step3["3. Process Region 1<br/>accumulated = M2 + M3<br/>M1 = M1 - accumulated"]
        Step2["2. Process Region 2<br/>accumulated = M3<br/>M2 = M2 - accumulated"]
        Step1["1. Process Region 3<br/>accumulated = empty<br/>M3 = M3"]
        
        Step1 --> Step2
        Step2 --> Step3
    end
    
    subgraph "Final Non-Overlapping Masks"
        F1["Region 1: M1 only"]
        F2["Region 2: M2 minus M3"]
        F3["Region 3: M3"]
    end
    
    M3 --> Step1
    M2 --> Step2
    M1 --> Step3
    
    Step3 --> F1
    Step2 --> F2
    Step1 --> F3
```

The key operations utilize the `Image` class mask utilities:
- `Image.mask_add()`: Accumulates masks [ai_diffusion/image.py:341]().
- `Image.mask_subtract()`: Removes overlapping areas [ai_diffusion/image.py:345]().
- `mask.average()`: Computes coverage percentage [ai_diffusion/image.py:334]().

**Sources:** [ai_diffusion/model/region.py:448-470](), [ai_diffusion/image.py:334-345]()

### Coverage Filtering and Background Addition

After overlap resolution, regions are filtered by coverage:

1. **High Coverage Optimization**: If a single region covers >90% of bounds, use it as global conditioning instead of regional [ai_diffusion/model/region.py:457-461]().
2. **Minimum Coverage Filter**: Remove regions with coverage < `min_coverage` (default 2%) [ai_diffusion/model/region.py:462-464]().
3. **Background Region Addition**: If total coverage < 95%, add a background region with inverted accumulated mask [ai_diffusion/model/region.py:477-483]().

The background region uses:
- Mask: `accumulated_mask.invert()` (areas not covered by any region) [ai_diffusion/model/region.py:481]().
- Prompt: Global `RootRegion.positive` prompt [ai_diffusion/model/region.py:480]().
- `JobRegion.is_background = True` flag [ai_diffusion/model/region.py:482]().

**Sources:** [ai_diffusion/model/region.py:457-483]()

## Control Layer Integration

Both `RootRegion` and `Region` maintain their own `ControlLayerList`, enabling hierarchical control application:

```mermaid
graph TB
    subgraph "RootRegion"
        RootControl["ControlLayerList<br/>(global control)"]
        RootCL1["ControlLayer: depth"]
        RootCL2["ControlLayer: style"]
        
        RootControl --> RootCL1
        RootControl --> RootCL2
    end
    
    subgraph "Region 1"
        R1Control["ControlLayerList<br/>(region control)"]
        R1CL1["ControlLayer: pose"]
        
        R1Control --> R1CL1
    end
    
    subgraph "Region 2"
        R2Control["ControlLayerList<br/>(region control)"]
        R2CL1["ControlLayer: face"]
        
        R2Control --> R2CL1
    end
    
    subgraph "Control Application in process_regions()"
        Combine["control = root.control.to_api()<br/>+ region.control.to_api()"]
        
        RootControl --> Combine
        R1Control --> Combine
        R2Control --> Combine
    end
    
    Combine --> Output["ConditioningInput or<br/>RegionInput with merged control"]
```

The `ControlLayerList.to_api()` method converts control layers to `ControlInput` objects, which are then passed to the workflow builder [ai_diffusion/model/control.py:255-275]().

**Sources:** [ai_diffusion/model/region.py:403-406](), [ai_diffusion/model/region.py:442](), [ai_diffusion/model/control.py:213-275]()

## Region Lifecycle and Management

### Region Creation

`RootRegion.create_region()` implements context-aware region creation [ai_diffusion/model/region.py:239]():

```mermaid
flowchart TD
    Start["create_region(group: bool)"] --> GetActive["active_layer = layers.active"]
    GetActive --> GetTarget["target = Region.link_target(active_layer)"]
    
    GetTarget --> CheckLink{"Can link target?<br/>(paint/group, not linked)"}
    
    CheckLink -->|Yes| UseExisting["Use existing layer<br/>as region link"]
    
    CheckLink -->|No| CheckGroup{"group parameter?"}
    CheckGroup -->|True| CreateGroup["Create new group layer<br/>with paint layer child"]
    CheckGroup -->|False| CreateLayer["Create new paint layer"]
    
    UseExisting --> AddRegion["Create Region<br/>Link to layer<br/>Add to _regions list<br/>Set as active"]
    CreateGroup --> AddRegion
    CreateLayer --> AddRegion
    
    AddRegion --> EmitAdded["Emit added signal"]
```

**Sources:** [ai_diffusion/model/region.py:239-256]()

### Active Region Tracking

The active region system tracks both:
- `_active`: Currently selected region for UI editing [ai_diffusion/model/region.py:176]().
- `_active_layer`: Last observed active layer ID for change detection [ai_diffusion/model/region.py:177]().

When the active layer changes, `_update_active()` automatically switches to the linked region if one exists [ai_diffusion/model/region.py:273-310]().

**Sources:** [ai_diffusion/model/region.py:192-310]()

## UI Integration Points

The region system connects to UI through several widget classes:

### Key UI Components

| Widget | Purpose | Binding |
|--------|---------|---------|
| `ActiveRegionWidget` | Text input for region prompts | Bidirectional bind to `positive`/`negative` [ai_diffusion/ui/region.py:133-139]() |
| `InactiveRegionWidget` | Collapsed view of non-active regions | Display only, activates on click [ai_diffusion/ui/region.py:33-76]() |
| `RegionThumbnailWidget` | Visual indicator with layer thumbnail | Updates from layer bounds [ai_diffusion/ui/region.py:312-328]() |

### Signal Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as ActiveRegionWidget
    participant Region as Region/RootRegion
    participant Model as DocumentModel
    
    User->>UI: Edit prompt text
    UI->>Region: positive = "new text"
    Region->>Region: positive_changed.emit()
    Region->>Model: Modified state updated
    
    User->>UI: Click link button
    UI->>Region: toggle_active_link()
    Region->>Region: link(layer) or unlink(layer)
    Region->>Region: layer_ids_changed.emit()
    UI->>UI: Update link icon
    
    Model->>Model: layers.active_changed
    Model->>Region: _update_active()
    Region->>Region: Detect new linked region
    Region->>Region: active_changed.emit()
    UI->>UI: Switch to new region view
```

**Sources:** [ai_diffusion/ui/region.py:89-258](), [ai_diffusion/ui/region.py:486-571](), [ai_diffusion/model/model.py:167-187]()

### Region Sidebar Layout

The `RegionPromptWidget` displays regions using a dynamic layout in `_rebuild()` [ai_diffusion/ui/region.py:551]():

```
┌─────────────────────────────────────┐
│ InactiveRegion (above active)      │  ← Regions above in layer stack
│ InactiveRegion (above active)      │
├─────────────────────────────────────┤
│ ActiveRegionWidget                  │  ← Currently edited region
│   [Thumbnail] Prompt text...        │
│   Negative prompt...                │
│   [ControlListWidget]               │
├─────────────────────────────────────┤
│ InactiveRegion (below active)      │  ← Regions below in layer stack
│ InactiveRegion (root, if not active)│
└─────────────────────────────────────┘
```

**Sources:** [ai_diffusion/ui/region.py:551-566]()

## Integration with Workflow System

Regions integrate into the workflow generation pipeline through `DocumentModel.generate()`:

```mermaid
flowchart LR
    subgraph "DocumentModel._prepare_workflow()"
        PrepStart["Start workflow prep"] --> GetRegionLayer["parent_layer = regions.get_active_region_layer()"]
        GetRegionLayer --> ProcessRegions["conditioning, job_regions =<br/>process_regions(root, bounds, parent_layer)"]
    end
    
    subgraph "process_regions() Output"
        CondOut["ConditioningInput"]
        JobOut["list[JobRegion]"]
        
        ProcessRegions --> CondOut
        ProcessRegions --> JobOut
    end
    
    subgraph "Workflow Building"
        CondOut --> WorkflowGen["workflow.generate() or<br/>workflow.inpaint() or<br/>workflow.refine()"]
        WorkflowGen --> ApplyControl["apply_control(conditioning.control)"]
        WorkflowGen --> EncodePrompts["encode_prompt(conditioning.positive)"]
        WorkflowGen --> ApplyMask["apply_attention_mask(regions)"]
    end
    
    subgraph "Job Tracking"
        JobOut --> JobCreation["Job.regions = job_regions<br/>(for UI display)"]
    end
```

**Sources:** [ai_diffusion/model/region.py:390-487](), [ai_diffusion/model/model.py:208-250](), [ai_diffusion/model/jobs.py:130-150]()

---

# Page: Control Layer System

# Control Layer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/backend/comfy_client.py](ai_diffusion/backend/comfy_client.py)
- [ai_diffusion/backend/comfy_workflow.py](ai_diffusion/backend/comfy_workflow.py)
- [ai_diffusion/backend/resources.py](ai_diffusion/backend/resources.py)
- [ai_diffusion/backend/workflow.py](ai_diffusion/backend/workflow.py)
- [ai_diffusion/icons/sd-version-krea2-dark.svg](ai_diffusion/icons/sd-version-krea2-dark.svg)
- [ai_diffusion/icons/sd-version-krea2-light.svg](ai_diffusion/icons/sd-version-krea2-light.svg)
- [ai_diffusion/model/control.py](ai_diffusion/model/control.py)
- [ai_diffusion/presets/control.json](ai_diffusion/presets/control.json)
- [ai_diffusion/styles/krea2-turbo.json](ai_diffusion/styles/krea2-turbo.json)
- [tests/config.py](tests/config.py)
- [tests/references/test_create_control_image_canny_edge.png](tests/references/test_create_control_image_canny_edge.png)
- [tests/references/test_create_control_image_depth.png](tests/references/test_create_control_image_depth.png)
- [tests/references/test_create_control_image_hands.png](tests/references/test_create_control_image_hands.png)
- [tests/references/test_create_control_image_line_art.png](tests/references/test_create_control_image_line_art.png)
- [tests/references/test_create_control_image_normal.png](tests/references/test_create_control_image_normal.png)
- [tests/references/test_create_control_image_pose.png](tests/references/test_create_control_image_pose.png)
- [tests/references/test_create_control_image_scribble.png](tests/references/test_create_control_image_scribble.png)
- [tests/references/test_create_control_image_segmentation.png](tests/references/test_create_control_image_segmentation.png)
- [tests/references/test_create_control_image_soft_edge.png](tests/references/test_create_control_image_soft_edge.png)
- [tests/test_resources.py](tests/test_resources.py)

</details>



This document describes the control layer system, which provides spatial and semantic guidance for image generation through ControlNet and IP-Adapter models. Control layers allow users to guide the diffusion process using reference images, depth maps, line art, poses, and other conditioning inputs.

For information about regions and regional text prompts, see [Region System Architecture](#8.1). For details on how regions link to document layers, see [Layer-Region Linking](#8.3). For workflow integration of control layers, see [Workflow Integration](#8.4).

## Core Architecture

The control layer system consists of three primary classes that manage control guidance for diffusion generation:

Title: Control Layer Architecture
```mermaid
graph TB
    subgraph "Control Layer Components"
        CL["ControlLayer<br/>ai_diffusion/model/control.py"]
        CLL["ControlLayerList<br/>ai_diffusion/model/control.py"]
        CM["ControlMode enum<br/>ai_diffusion/backend/resources.py"]
        CP["ControlPresets<br/>ai_diffusion/model/control.py"]
    end
    
    subgraph "Per-Document State"
        Model["DocumentModel<br/>ai_diffusion/model/model.py"]
        RootRegion["RootRegion<br/>ai_diffusion/model/region.py"]
        Region["Region<br/>ai_diffusion/model/region.py"]
    end
    
    subgraph "Krita Integration"
        LayerMgr["LayerManager<br/>ai_diffusion/model/layer.py"]
        Layer["Layer<br/>ai_diffusion/model/layer.py"]
    end
    
    subgraph "Workflow Output"
        ControlInput["ControlInput<br/>ai_diffusion/backend/api.py"]
        Workflow["ComfyWorkflow<br/>ai_diffusion/backend/workflow.py"]
    end
    
    Model -->|has| RootRegion
    RootRegion -->|has| CLL
    RootRegion -->|contains| Region
    Region -->|has| CLL
    
    CLL -->|manages| CL
    CL -->|uses| CM
    CL -->|references| Layer
    CL -->|reads presets| CP
    CL -->|links to| LayerMgr
    
    CLL -->|"to_api()"| ControlInput
    ControlInput -->|applied in| Workflow
    
    CP -->|"interpolate()"| CL
```
Sources: [ai_diffusion/model/control.py:22-275](), [ai_diffusion/model/region.py:149-175]()

### ControlLayer Class

`ControlLayer` represents a single control layer that applies guidance during generation. Each control layer links to a Krita layer containing the control image and specifies how that image should influence the output. It inherits from `ObservableProperties` to support reactive UI updates.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `mode` | `ControlMode` | Type of control (reference, depth, pose, etc.) |
| `layer_id` | `QUuid` | ID of the linked Krita layer |
| `preset_value` | `int` | Preset strength value (0-4) |
| `strength` | `int` | Control strength (scaled by 50) |
| `start` | `float` | Range start (0.0-1.0) |
| `end` | `float` | Range end (0.0-1.0) |
| `use_custom_strength` | `bool` | Use custom values vs. presets |
| `is_supported` | `bool` | Whether mode is available for current architecture |
| `can_generate` | `bool` | Whether a preprocessor is available for this mode |

Sources: [ai_diffusion/model/control.py:22-53]()

**Layer Access:**

The `layer` property retrieves the current Krita layer by ID through the model's `LayerManager`. If the layer has been deleted, an assertion error is raised:

```python
@property
def layer(self):
    layer = self._model.layers.updated().find(self.layer_id)
    assert layer is not None, "Control layer has been deleted"
    return layer
```
Sources: [ai_diffusion/model/control.py:74-79]()

### ControlLayerList Class

`ControlLayerList` manages a collection of control layers for a document or region. It provides methods to add, remove, and convert control layers to API format.

Title: Control Hierarchy
```mermaid
graph LR
    Model["DocumentModel<br/>ai_diffusion/model/model.py"]
    RootRegion["RootRegion<br/>ai_diffusion/model/region.py"]
    Region1["Region 1"]
    Region2["Region 2"]
    
    RootCLL["ControlLayerList<br/>ai_diffusion/model/control.py"]
    R1CLL["ControlLayerList<br/>ai_diffusion/model/control.py"]
    R2CLL["ControlLayerList<br/>ai_diffusion/model/control.py"]
    
    CL1["ControlLayer:<br/>Depth"]
    CL2["ControlLayer:<br/>Reference"]
    CL3["ControlLayer:<br/>Pose"]
    
    Model --> RootRegion
    RootRegion --> Region1
    RootRegion --> Region2
    
    RootRegion --> RootCLL
    Region1 --> R1CLL
    Region2 --> R2CLL
    
    RootCLL --> CL1
    RootCLL --> CL2
    R1CLL --> CL3
```
Sources: [ai_diffusion/model/control.py:213-275](), [ai_diffusion/model/region.py:149-175]()

## Control Modes

The `ControlMode` enum defines all available control types. Modes are categorized into IP-Adapter modes, ControlNet modes, and special modes.

### IP-Adapter Modes

IP-Adapter modes use reference images to guide generation based on image features rather than spatial structure:

| Mode | Description |
|------|-------------|
| `reference` | Generic image reference |
| `style` | Style transfer from reference |
| `composition` | Compositional guidance |
| `face` | Face-specific guidance |

**Special Handling:**
- Images are scaled to `clip_vision_extent` (224x224) for standard architectures [ai_diffusion/model/control.py:25, 137]().
- For architectures supporting edit (e.g., FLUX), images are scaled to maintain aspect ratio relative to document height [ai_diffusion/model/control.py:132-135]().
- Mask bounds are ignored for IP-Adapter; the layer's own bounds are used [ai_diffusion/model/control.py:123-124]().

Sources: [ai_diffusion/model/control.py:123-140](), [ai_diffusion/backend/resources.py:246-251]()

### ControlNet Modes

ControlNet modes use processed images to provide spatial guidance:

| Mode | Description | Preprocessor Support |
|------|-------------|----------------------|
| `scribble` | Rough sketch guidance | Yes |
| `line_art` | Clean line drawings | Yes |
| `soft_edge` | Soft edge detection | Yes |
| `canny_edge` | Precise edge detection | Yes |
| `depth` | Depth map guidance | Yes |
| `normal` | Normal map guidance | Yes |
| `pose` | Pose/skeleton guidance | Yes |
| `segmentation` | Segmentation masks | Yes |
| `stencil` | Black/white stencil | No |
| `hands` | Hand-specific pose | Yes |

**Special Image Processing:**
For line-based modes (`is_lines`) and stencil mode, images are made opaque with a white background before being sent to the backend [ai_diffusion/model/control.py:128-129]().

Sources: [ai_diffusion/model/control.py:128-129](), [ai_diffusion/backend/resources.py:253-300]()

## Strength and Range Management

### Strength System

Strength is stored internally as an integer (0-75) and converted to a float (0.0-1.5) for the API by dividing by `strength_multiplier` (50) [ai_diffusion/model/control.py:24, 139]().

### Range Control

Range defines the denoising steps where the control is applied:
- `start`: Beginning of range (0.0 = start of diffusion) [ai_diffusion/model/control.py:31]().
- `end`: End of range (1.0 = end of diffusion) [ai_diffusion/model/control.py:32]().

### ControlPresets System

`ControlPresets` manages predefined strength and range values for different control modes and model architectures. Presets are stored in `ai_diffusion/presets/control.json`.

**JSON Structure:**
```json
{
    "reference": {
        "all": [
            { "strength": 0.4, "start": 0.2, "end": 0.8 },
            { "strength": 0.8, "start": 0.2, "end": 0.8 },
            { "strength": 1.0, "start": 0.0, "end": 1.0 }
        ],
        "flux": [
            { "strength": 0.3, "start": 0.0, "end": 0.1 }
        ]
    }
}
```
Sources: [ai_diffusion/presets/control.json:38-73]()

**Interpolation:**
The `interpolate()` method linearly interpolates between these values based on the `preset_value` slider (0-4) [ai_diffusion/model/control.py:313-329]().

## API Conversion

Control layers are converted to `ControlInput` objects for workflow execution.

### ControlLayer.to_api()
Converts a single control layer to API format. It retrieves pixels from the linked Krita layer, applies mode-specific scaling or background processing, and returns a `ControlInput` [ai_diffusion/model/control.py:117-140]().

### ControlLayerList.to_api()
Iterates through all supported layers in the list and calls `to_api()` on each, filtering out unsupported modes [ai_diffusion/model/control.py:255-258]().

## Control Layer Generation

Control layers can be automatically generated from the current canvas using preprocessor models.

Title: Control Generation Flow
```mermaid
sequenceDiagram
    participant User
    participant UI as ControlWidget
    participant CL as ControlLayer<br/>ai_diffusion/model/control.py
    participant Model as DocumentModel<br/>ai_diffusion/model/model.py
    participant Job as JobQueue<br/>ai_diffusion/model/jobs.py
    participant Client as ComfyClient<br/>ai_diffusion/backend/comfy_client.py
    
    User->>UI: Click "From Image"
    UI->>CL: generate()
    CL->>Model: generate_control_layer(self)
    Model->>Job: Enqueue Job
    Job->>Client: Send Workflow
    Client-->>Model: Return Processed Image
    Model->>Model: Apply result to Layer
```
Sources: [ai_diffusion/model/control.py:142-144](), [ai_diffusion/model/model.py:463-475]()

**Preprocessor Availability:**
Only control modes with preprocessors can be generated. This is checked via the `can_generate` property [ai_diffusion/model/control.py:199]().

---

Sources:
- [ai_diffusion/model/control.py:22-347]()
- [ai_diffusion/backend/resources.py:246-300]()
- [ai_diffusion/backend/api.py:26, 47-52]()
- [ai_diffusion/presets/control.json:1-203]()
- [ai_diffusion/model/region.py:149-175]()

---

# Page: Layer-Region Linking

# Layer-Region Linking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [ai_diffusion/document.py](ai_diffusion/document.py)
- [ai_diffusion/layer.py](ai_diffusion/layer.py)
- [ai_diffusion/ui/animation.py](ai_diffusion/ui/animation.py)
- [ai_diffusion/ui/control.py](ai_diffusion/ui/control.py)
- [ai_diffusion/ui/generation.py](ai_diffusion/ui/generation.py)
- [ai_diffusion/ui/live.py](ai_diffusion/ui/live.py)
- [ai_diffusion/ui/region.py](ai_diffusion/ui/region.py)
- [ai_diffusion/ui/upscale.py](ai_diffusion/ui/upscale.py)
- [ai_diffusion/ui/widget.py](ai_diffusion/ui/widget.py)
- [scripts/design.py](scripts/design.py)
- [scripts/typeshed/krita.pyi](scripts/typeshed/krita.pyi)
- [tests/mock/krita.py](tests/mock/krita.py)
- [tests/test_document.py](tests/test_document.py)
- [tests/test_layer.py](tests/test_layer.py)

</details>



This page documents the mechanism for linking Krita layers to regions, enabling spatial control over text prompts and control layers. For information about the overall region system architecture and prompt merging, see [Region System Architecture](). For details on how regions are converted to workflow inputs, see [Workflow Integration]().

## Overview

Layer-region linking establishes associations between Krita document layers and `Region` objects. Each region can be linked to one or more layers, and the combined coverage of those layers defines the spatial area where the region's prompts and controls apply. The linking system supports both direct layer links and indirect links through group layers, allowing flexible hierarchical organization.

The linking mechanism is implemented primarily in [ai_diffusion/model/region.py](), with UI components in [ai_diffusion/ui/region.py]().

## Link Types and Resolution

### RegionLink Enum

The `RegionLink` enum defines three types of layer-region associations:

```mermaid
graph LR
    RegionLink["RegionLink (enum)"]
    RegionLink --> direct["direct (0)<br/>Layer explicitly linked"]
    RegionLink --> indirect["indirect (1)<br/>Layer in linked group"]
    RegionLink --> any["any (3)<br/>Either direct or indirect"]
```

Sources: [ai_diffusion/model/region.py:19-23]()

| Link Type | Value | Meaning |
|-----------|-------|---------|
| `direct` | 0 | Layer is explicitly linked to the region |
| `indirect` | 1 | Layer is contained in a group that is linked to the region |
| `any` | 3 | Layer has either direct or indirect link |

### Link Target Resolution

The static method `Region.link_target()` determines which layer should be the actual link target when a user attempts to link a layer. This implements the following logic:

```mermaid
flowchart TD
    Start["Region.link_target(layer)"]
    Start --> IsGroup{"layer.type is<br/>LayerType.group?"}
    IsGroup -->|Yes| ReturnLayer["return layer"]
    IsGroup -->|No| HasParent{"Has parent_layer?"}
    HasParent -->|No| ReturnLayer
    HasParent -->|Yes| ParentGroup{"parent is group<br/>and not root?"}
    ParentGroup -->|Yes| ReturnParent["return parent"]
    ParentGroup -->|No| ReturnLayer
```

**Key Logic:**
- **Group layers**: Directly returned as link targets [ai_diffusion/model/region.py:135-136]().
- **Paint layers in groups**: The parent group becomes the link target (if not root) [ai_diffusion/model/region.py:137-139]().
- **Top-level paint layers**: The layer itself is the link target [ai_diffusion/model/region.py:140]().

This design enables non-destructive workflows where all layers within a group inherit the region assignment.

Sources: [ai_diffusion/model/region.py:134-140]()

## Linking Operations

### Creating and Removing Links

The `Region` class provides methods to manage layer-region associations:

```mermaid
classDiagram
    class Region {
        -list~QUuid~ _layers
        +link(layer: Layer)
        +unlink(layer: Layer)
        +is_linked(layer: Layer, mode: RegionLink) bool
        +link_active()
        +unlink_active()
        +toggle_active_link()
    }
    class RootRegion {
        +is_linked(layer: Layer, mode: RegionLink) bool
        +find_linked(layer: Layer, mode: RegionLink) Region
    }
    Region --> RootRegion : _parent
```

**Region.link(layer)**
- Adds the layer's UUID to the region's internal list if not already present [ai_diffusion/model/region.py:84-86]().
- Updates the serialized `layer_ids` property via `_set_layers`.

**Region.unlink(layer)**
- Removes the layer's UUID from the region's list [ai_diffusion/model/region.py:88-90]().

**Region.is_linked(layer, mode)**
- Checks if a layer is linked according to the specified `mode`.
- For `direct` mode: checks if layer UUID is in `_layers` list [ai_diffusion/model/region.py:98-99]().
- For `indirect` or `any` mode: uses `link_target()` resolution and checks parent groups [ai_diffusion/model/region.py:94-100]().

Sources: [ai_diffusion/model/region.py:84-100]()

### Root Region Link Queries

The `RootRegion` class provides global link queries across all regions:

**RootRegion.is_linked(layer, mode)**
- Returns `True` if any region in the collection is linked to the layer [ai_diffusion/model/region.py:236-237]().

**RootRegion.find_linked(layer, mode)**
- Returns the `Region` object linked to the layer, or `None` if not found [ai_diffusion/model/region.py:239-240]().

```mermaid
sequenceDiagram
    participant UI as ActiveRegionWidget
    participant Root as RootRegion
    participant R1 as Region 1
    participant R2 as Region 2
    
    UI->>Root: find_linked(layer, any)
    Root->>R1: is_linked(layer, any)
    R1-->>Root: False
    Root->>R2: is_linked(layer, any)
    R2-->>Root: True
    Root-->>UI: R2
```

Sources: [ai_diffusion/model/region.py:236-240]()

## Group Layer Handling

### Automatic Link Promotion

When a paint layer that is directly linked to a region is moved into a group layer, the system automatically promotes the link to the parent group. This ensures consistent behavior with the non-destructive workflow model.

```mermaid
flowchart TD
    Start["Layer parent changed<br/>(LayerManager.parent_changed)"]
    Start --> Check{"Layer type is<br/>not group?"}
    Check -->|No| End[Done]
    Check -->|Yes| FindRegion["find_linked(layer, direct)"]
    FindRegion --> HasRegion{"Region found?"}
    HasRegion -->|No| End
    HasRegion -->|Yes| HasParent{"Layer has parent<br/>and not root?"}
    HasParent -->|No| End
    HasParent -->|Yes| Promote["region.unlink(layer)<br/>region.link(parent)"]
    Promote --> End
```

**Implementation:**
- Triggered by `LayerManager.parent_changed` signal [ai_diffusion/model/region.py:180]().
- Handler: `RootRegion._update_group(layer)` [ai_diffusion/model/region.py:331-338]().
- Only affects layers with direct links (not groups themselves) [ai_diffusion/model/region.py:332]().
- Only promotes if the parent is not the root layer [ai_diffusion/model/region.py:335]().

Sources: [ai_diffusion/model/region.py:180, 331-338]()

## Active Region Tracking

The system automatically tracks which region corresponds to the currently active layer in Krita, enabling context-aware UI updates.

### Active Region Update Mechanism

```mermaid
sequenceDiagram
    participant LayerMgr as LayerManager
    participant Root as RootRegion
    participant UI as ActiveRegionWidget
    
    Note over LayerMgr: User changes active layer
    LayerMgr->>Root: active_changed signal
    Root->>Root: _update_active()
    Root->>Root: _get_active_layer()
    Note over Root: Check if layer changed
    Root->>Root: find_linked(layer)
    Note over Root: Update self.active
    Root->>UI: active_changed signal
    Root->>Root: _track_layer(region)
```

**RootRegion._get_active_layer()**
- Retrieves current active layer from `LayerManager` [ai_diffusion/model/region.py:306-307]().
- Caches layer UUID to detect changes and emits `active_layer_changed` [ai_diffusion/model/region.py:310-314]().

**RootRegion._update_active()**
- Triggered by `layers.active_changed` signal [ai_diffusion/model/region.py:179]().
- Finds the region linked to the new active layer and updates `RootRegion.active` [ai_diffusion/model/region.py:316-320]().

**RootRegion._track_layer(region)**
- Inverse operation: when a region becomes active, optionally switch Krita's active layer to the region's first layer [ai_diffusion/model/region.py:322-329]().

Sources: [ai_diffusion/model/region.py:179, 306-329]()

## UI Integration

### Link Button States

The `ActiveRegionWidget` displays a link button that reflects the current link state between the active layer and the region being edited.

```mermaid
stateDiagram-v2
    [*] --> CheckLink
    CheckLink --> DirectLink: is_linked(direct)
    CheckLink --> IndirectLink: is_linked(indirect) only
    CheckLink --> WrongType: Layer type invalid
    CheckLink --> AlreadyLinked: Linked to other region
    CheckLink --> InGroup: Layer in group
    CheckLink --> NotLinked: No link
    
    DirectLink: Icon: link-active<br/>Enabled: Yes<br/>Action: Unlink
    IndirectLink: Icon: link<br/>Enabled: No<br/>Info: Via group
    WrongType: Icon: link-disabled<br/>Enabled: No<br/>Info: Invalid type
    AlreadyLinked: Icon: link-disabled<br/>Enabled: No<br/>Info: Other region
    InGroup: Icon: link-disabled<br/>Enabled: No<br/>Info: Select group
    NotLinked: Icon: link-off<br/>Enabled: Yes<br/>Action: Link
```

**Logic in `ActiveRegionWidget._update_links()`:**
- **Direct link**: Icon `link-active`, tooltip "Active layer is linked to this region - click to unlink" [ai_diffusion/ui/region.py:284-288]().
- **Indirect link**: Icon `link`, tooltip "Active layer is linked to this region via a group layer" [ai_diffusion/ui/region.py:290-292]().
- **Already linked elsewhere**: Icon `link-disabled`, tooltip "Active layer is already linked to another region" [ai_diffusion/ui/region.py:300-302]().
- **Group target mismatch**: If the layer is in a group but the group isn't linked, tooltip suggests selecting the group [ai_diffusion/ui/region.py:304-307]().

Sources: [ai_diffusion/ui/region.py:276-309]()

### Link Menu

When the active layer is not linked, `ActiveRegionWidget` provides a dropdown menu via `_show_link_menu()` to associate it with existing regions [ai_diffusion/ui/region.py:321-340]().

Sources: [ai_diffusion/ui/region.py:321-340]()

## Link Serialization

Region links are persisted using the `layer_ids` property:

**Format:**
- Comma-separated string of layer UUIDs [ai_diffusion/model/region.py:33, 56]().

**Resolution (`Region._get_layers`):**
- Resolves each UUID to a `Layer` object via `LayerManager.find()` [ai_diffusion/model/region.py:48-49]().
- Prunes any UUIDs for deleted layers and updates the property [ai_diffusion/model/region.py:50-52]().

Sources: [ai_diffusion/model/region.py:33, 47-68]()

---

# Page: Workflow Integration

# Workflow Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/backend/comfy_client.py](ai_diffusion/backend/comfy_client.py)
- [ai_diffusion/backend/comfy_workflow.py](ai_diffusion/backend/comfy_workflow.py)
- [ai_diffusion/backend/resources.py](ai_diffusion/backend/resources.py)
- [ai_diffusion/backend/workflow.py](ai_diffusion/backend/workflow.py)
- [ai_diffusion/icons/sd-version-krea2-dark.svg](ai_diffusion/icons/sd-version-krea2-dark.svg)
- [ai_diffusion/icons/sd-version-krea2-light.svg](ai_diffusion/icons/sd-version-krea2-light.svg)
- [ai_diffusion/image.py](ai_diffusion/image.py)
- [ai_diffusion/model/control.py](ai_diffusion/model/control.py)
- [ai_diffusion/styles/krea2-turbo.json](ai_diffusion/styles/krea2-turbo.json)
- [tests/config.py](tests/config.py)
- [tests/test_image.py](tests/test_image.py)
- [tests/test_resources.py](tests/test_resources.py)
- [tests/test_workflow.py](tests/test_workflow.py)

</details>



This page documents how regions and control layers are integrated into executable workflows via `apply_control` and `apply_attention_mask`. It covers the construction of `RegionInput`, image preprocessing for control layers, and architecture-specific node selection in the ComfyUI graph.

For information about the region data model, see [Region System Architecture](). For control layer configuration, see [Control Layer System]().

## Conversion Pipeline Overview

The conversion from document model to executable workflow follows a multi-stage pipeline that transforms Krita layers into serializable API structures, and finally into ComfyUI node definitions.

### Document to Code Entity Mapping

This diagram bridges the Krita user interface concepts to the specific classes and functions used in the backend integration.

```mermaid
graph TD
    subgraph "Krita Document Space"
        KLayer["Krita Layer"]
        KGroup["Krita Group (Region)"]
    end

    subgraph "Code Entity Space (ai_diffusion/model/)"
        CLayer["ControlLayer"]
        Reg["Region"]
        RootReg["RootRegion"]
    end

    subgraph "Workflow Integration (ai_diffusion/backend/)"
        CInput["ControlInput (api.py)"]
        RInput["RegionInput (api.py)"]
        WPrep["prepare() (workflow.py)"]
        ACtrl["apply_control() (workflow.py)"]
        AAttn["apply_attention_mask() (workflow.py)"]
    end

    KLayer -->|linked to| CLayer
    KGroup -->|linked to| Reg
    CLayer -->|to_api()| CInput
    Reg -->|to_api()| RInput
    CInput --> ACtrl
    RInput --> AAttn
    RInput --> WPrep
```

Sources: [ai_diffusion/model/control.py:22-56](), [ai_diffusion/model/region.py:46-85](), [ai_diffusion/backend/workflow.py:23-40]()

## Region Construction and API Format

The `Region.to_api()` method is the primary bridge between the Krita document and the generation API. It extracts pixel data, bounding boxes, and associated control layers.

### RegionInput Construction
`RegionInput` is constructed in `ai_diffusion/model/region.py` by aggregating:
1.  **Mask**: Extracted via `_get_mask(time)` which combines all linked layers into a single `Image` [ai_diffusion/model/region.py:200-216]().
2.  **Bounds**: The bounding box of the linked layers [ai_diffusion/model/region.py:221-221]().
3.  **Prompting**: The positive prompt and extracted LoRAs [ai_diffusion/model/region.py:222-224]().
4.  **Control**: A list of `ControlInput` objects derived from the region's control layers [ai_diffusion/model/region.py:223-223]().

Sources: [ai_diffusion/model/region.py:218-232](), [ai_diffusion/backend/api.py:98-103]()

## Control Image Preprocessing

Control images require specific preprocessing based on the `ControlMode` before being sent to the backend. This logic resides in `ControlLayer.to_api()`.

| Mode Category | Preprocessing Logic | Code Reference |
| :--- | :--- | :--- |
| **Lines / Stencil** | Image is made opaque with a white background. | [ai_diffusion/model/control.py:128-129]() |
| **IP-Adapter (Edit)** | Scaled to fit document height. | [ai_diffusion/model/control.py:133-135]() |
| **IP-Adapter (Std)** | Scaled to `clip_vision_extent` (224x224). | [ai_diffusion/model/control.py:137-137]() |
| **General** | Pixels extracted within `Bounds` at specific `time`. | [ai_diffusion/model/control.py:122-122]() |

Sources: [ai_diffusion/model/control.py:117-141]()

## Workflow Node Selection

The `backend/workflow.py` module handles the logic of which ComfyUI nodes to instantiate based on the model architecture (`Arch`) and control mode.

### Architecture-Specific Control Logic
The `apply_control` function branches based on the model architecture:

*   **Flux Inpainting**: Uses `apply_controlnet_inpainting` if the architecture is `Arch.flux` and mode is `inpaint` [ai_diffusion/backend/workflow.py:575-577]().
*   **Z-Image / Qwen**: Uses `nunchaku` specialized loaders for quantized models [ai_diffusion/backend/workflow.py:132-140]().
*   **SD 1.5 / SDXL**: Uses standard `ControlNetLoader` and `ControlNetApply` nodes [ai_diffusion/backend/workflow.py:548-552]().

### Data Flow: apply_control to ComfyUI Nodes

```mermaid
flowchart LR
    subgraph "Input: workflow.py"
        CI["Control (Internal)"]
        Mode["ControlMode"]
    end

    subgraph "Logic: apply_control()"
        CheckInpaint{"is Inpaint?"}
        CheckArch{"Architecture?"}
    end

    subgraph "ComfyUI Node Output"
        CNL["ControlNetLoader"]
        IPP["InpaintPreprocessor"]
        CNA["ControlNetApply"]
        ACNI["ApplyControlNetInpainting (Flux)"]
    end

    CI --> CheckInpaint
    Mode --> CheckInpaint
    CheckInpaint -->|Yes| IPP
    IPP --> CNA
    CheckArch -->|Flux| ACNI
    CheckArch -->|Standard| CNA
    CNL --> CNA
    CNL --> ACNI
```

Sources: [ai_diffusion/backend/workflow.py:528-593](), [ai_diffusion/backend/resources.py:81-101]()

## Regional Attention Integration

Regional conditioning is applied via `apply_attention_mask`. This function translates `RegionInput` data into spatial conditioning nodes.

1.  **Background Handling**: The first region is typically treated as the background. If it exists, it is encoded and set as the base conditioning [ai_diffusion/backend/workflow.py:504-508]().
2.  **Mask Loading**: Each region's mask is loaded into the workflow using `ETN_LoadMaskBase64` or `ETN_LoadImageCache` [ai_diffusion/backend/workflow.py:512-512]().
3.  **Conditioning Application**: Region prompts are encoded and combined with their respective masks using the `Conditioning (Set Mask)` logic, which is then passed to `AttentionMask` nodes [ai_diffusion/backend/workflow.py:515-525]().

Sources: [ai_diffusion/backend/workflow.py:495-525](), [ai_diffusion/backend/comfy_workflow.py:131-142]()

---

# Page: Resolution and Performance Management

# Resolution and Performance Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/image.py](ai_diffusion/image.py)
- [tests/test_image.py](tests/test_image.py)
- [tests/test_resolution.py](tests/test_resolution.py)
- [tests/test_workflow.py](tests/test_workflow.py)

</details>



This document describes the resolution and performance management system that ensures AI diffusion models receive properly scaled input while respecting memory constraints and model architecture requirements. The system handles resolution scaling, multi-pass generation for high-resolution images, and tile-based processing for very large canvases.

For detailed information about the resolution scaling system and `ScaledExtent`, see [Resolution Scaling System](#9.1). For information about tile layout for large images, see [Tile Layout and Large Images](#9.2). For user-facing performance settings configuration, see [Settings and Configuration UI](#5.4).

## Purpose and Challenges

AI diffusion models are trained at specific resolutions and perform best when generating images near those training resolutions. The resolution system addresses several key challenges:

1.  **Architecture-specific requirements**: SD 1.5 models work best around 512px, SDXL around 1024px, Flux around 1024px [ai_diffusion/resolution.py:151-162]().
2.  **Memory constraints**: Users may have limited VRAM or want to generate multiple images in a batch [ai_diffusion/resolution.py:50-53]().
3.  **Quality preservation**: Large images need multi-pass generation to maintain quality [ai_diffusion/resolution.py:114-123]().
4.  **Efficient processing**: Very large images require tile-based processing to fit in memory [ai_diffusion/resolution.py:275-285]().
5.  **Flexible canvas sizes**: Users work with arbitrary canvas sizes that must be converted to model-friendly resolutions [ai_diffusion/resolution.py:181-190]().

The system automatically determines optimal resolution scaling strategies based on checkpoint architecture, canvas size, and user performance settings.

Sources: [ai_diffusion/resolution.py:1-11](), [ai_diffusion/resolution.py:138-162]()

## Resolution Spaces and Transformations

The resolution system uses four distinct resolution spaces to manage transformations from canvas to generation and back:

```mermaid
graph LR
    Input["input<br/>(canvas extent)"]
    Initial["initial<br/>(first generation pass)"]
    Desired["desired<br/>(refinement pass)"]
    Target["target<br/>(final result)"]
    
    Input -->|"downscale for<br/>performance"| Initial
    Initial -->|"upscale for<br/>quality"| Desired
    Desired -->|"final scale<br/>to target"| Target
    
    subgraph ScaledExtent["ScaledExtent"]
        Input
        Initial
        Desired
        Target
    end
```

**ScaledExtent Resolution Spaces**

| Space | Description | Multiple of 8 | Example Use Case |
| :--- | :--- | :--- | :--- |
| `input` | Original canvas extent or downscaled input | Yes | Input image passed to workflow |
| `initial` | Resolution for first generation pass | Yes | SD1.5 at 512×512 for large canvas |
| `desired` | Resolution for refinement/upscale pass | Yes | Full resolution after initial generation |
| `target` | Final result resolution on canvas | No | Canvas may be 513×513 (not multiple of 8) |

The `ScaledExtent` class stores all four spaces and provides conversion methods to transform extents and bounds between any two spaces using the appropriate scaling ratios [ai_diffusion/resolution.py:64-103]().

Sources: [ai_diffusion/resolution.py:64-134](), [tests/test_resolution.py:39-90]()

## Scaling Strategy Decision Flow

The system determines the appropriate scaling strategy based on the relationship between canvas size and checkpoint resolution requirements:

```mermaid
graph TB
    Start["prepare_diffusion_input()"]
    Start --> ApplySettings["apply_resolution_settings()<br/>Apply user multiplier & max pixels"]
    
    ApplySettings --> CheckArch{"Arch type<br/>& inpaint?"}
    CheckArch -->|"edit models"| NoDownscale["downscale=False"]
    CheckArch -->|"other"| GetCheckpointRes["CheckpointResolution.compute()<br/>Get min/max size for arch"]
    
    GetCheckpointRes --> Compare{"Compare desired<br/>vs checkpoint range"}
    
    Compare -->|"much larger<br/>(max_scale < 0.9)"| TwoPass["2-Pass Generation<br/>initial = desired * max_scale<br/>desired = desired"]
    Compare -->|"much smaller<br/>(min_scale > 1)"| Upscale["1-Pass with Upscale<br/>initial = desired * min_scale"]
    Compare -->|"in range"| OnePass["1-Pass Direct<br/>initial = desired"]
    
    TwoPass --> ScaleInput["Scale input image<br/>to initial"]
    Upscale --> NoScaleInput["Keep input extent"]
    OnePass --> CheckPixels{"extent.pixel_count<br/>> desired.pixel_count?"}
    
    CheckPixels -->|"yes"| ScaleInput
    CheckPixels -->|"no"| NoScaleInput
    
    ScaleInput --> ReturnScaled["Return ScaledExtent<br/>+ scaled image"]
    NoScaleInput --> ReturnScaled
    
    NoDownscale --> ForceSinglePass["initial = desired<br/>= extent.multiple_of(8)"]
    ForceSinglePass --> ReturnScaled
```

**Scaling Modes**

The `ScaleMode` enum defines the type of scaling operation needed:

*   `none`: No scaling required [ai_diffusion/resolution.py:57]().
*   `resize`: Simple bilinear scaling (downscale or small upscale) [ai_diffusion/resolution.py:58]().
*   `upscale_small`: Upscale by factor < 1.5 [ai_diffusion/resolution.py:59]().
*   `upscale_fast`: Fast upscale model (for target scaling) [ai_diffusion/resolution.py:60]().
*   `upscale_quality`: Quality upscale model (for refinement) [ai_diffusion/resolution.py:61]().

Sources: [ai_diffusion/resolution.py:56-62](), [ai_diffusion/resolution.py:181-227]()

## Checkpoint Resolution Requirements

Different model architectures have different preferred resolutions. The `CheckpointResolution` class encapsulates these requirements:

```mermaid
graph TB
    subgraph "CheckpointResolution.compute()"
        Input["extent: Extent<br/>arch: Arch<br/>style: Style<br/>inpaint: bool"]
        
        Input --> CheckStyle{"style.preferred_resolution<br/>!= 0?"}
        
        CheckStyle -->|"yes"| UseStyle["Use style preference<br/>±20% range"]
        CheckStyle -->|"no"| UseArch{"Architecture type"}
        
        UseArch -->|"SD 1.5"| SD15["512-768px<br/>512²-393K pixels"]
        UseArch -->|"SDXL"| SDXL["640-1280px<br/>640K-1048K pixels"]
        UseArch -->|"SD3"| SD3["512-1536px<br/>512²-2359K pixels"]
        UseArch -->|"Flux/Z-Image<br/>(inpaint)"| FluxInpaint["640-1280px<br/>512²-1048K pixels"]
        UseArch -->|"other"| Default["256-2048px<br/>512²-4194K pixels"]
        
        UseStyle --> Compute["Compute scale factors:<br/>min_scale = sqrt(min_pixels/extent_pixels)<br/>max_scale = sqrt(max_pixels/extent_pixels)"]
        SD15 --> Compute
        SDXL --> Compute
        SD3 --> Compute
        FluxInpaint --> Compute
        Default --> Compute
        
        Compute --> Return["CheckpointResolution(<br/>min_size, max_size,<br/>min_scale, max_scale)"]
    end
```

The computed scale factors (`min_scale` and `max_scale`) are then used to determine whether 2-pass generation or single-pass with scaling is needed [ai_diffusion/resolution.py:168-170]().

Sources: [ai_diffusion/resolution.py:141-170](), [tests/test_resolution.py:91-102]()

## Integration with Workflow Pipeline

Resolution management is invoked during workflow preparation as part of the generation pipeline. The workflow builder examines `ScaledExtent.refinement_scaling` to determine if a high-resolution refinement pass is needed after initial generation [ai_diffusion/resolution.py:114-123]().

Sources: [ai_diffusion/resolution.py:229-244](), [ai_diffusion/resolution.py:181-227]()

## Performance Settings Integration

The `PerformanceSettings` class provides user-configurable controls that affect resolution:

| Setting | Type | Effect |
| :--- | :--- | :--- |
| `resolution_multiplier` | float | Scales all resolutions by this factor (0.5 = half resolution) [ai_diffusion/settings.py:144]() |
| `max_pixel_count` | float | Maximum megapixels (0 = unlimited) [ai_diffusion/settings.py:145]() |
| `batch_size` | int | Maximum number of images to generate simultaneously [ai_diffusion/settings.py:146]() |

The `apply_resolution_settings()` function applies these constraints [ai_diffusion/resolution.py:173-178](). The batch size is computed based on available pixel budget via `compute_batch_size()` [ai_diffusion/resolution.py:50-53]().

Sources: [ai_diffusion/resolution.py:173-178](), [ai_diffusion/resolution.py:50-53](), [ai_diffusion/settings.py:142-150]()

## Bounds Computation for Context

The `compute_bounds()` function determines the diffusion context area based on the operation type and mask bounds. For inpainting operations, the system includes surrounding image content for context to improve generation quality [ai_diffusion/resolution.py:24-31](). The padding is proportional to image size and ensures the context area is at least 512px and a multiple of 8 [ai_diffusion/resolution.py:28-29]().

Sources: [ai_diffusion/resolution.py:14-47](), [tests/test_resolution.py:104-129]()

## Tile Layout for Large Images

For images that exceed memory limits even after resolution scaling, the `TileLayout` class divides the image into overlapping tiles [ai_diffusion/resolution.py:275-285](). The overlap between tiles ensures seamless blending when tiles are recombined [ai_diffusion/resolution.py:311-323]().

Sources: [ai_diffusion/resolution.py:275-323](), [tests/test_resolution.py:11-12]()

## Inpaint Context and Outpaint Detection

For inpainting operations, the system includes special handling for outpaint scenarios where the mask covers an entire edge [ai_diffusion/resolution.py:254-272](). This allows the workflow to use the unmasked portion as a reference for outpainting, improving edge consistency.

Sources: [ai_diffusion/resolution.py:254-272](), [tests/test_resolution.py:104-129]()

---

# Page: Resolution Scaling System

# Resolution Scaling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/assets/basics/upscale-workspace.png](docs/src/assets/basics/upscale-workspace.png)
- [docs/src/assets/resolutions/checkpoint-resolution.png](docs/src/assets/resolutions/checkpoint-resolution.png)
- [docs/src/assets/resolutions/performance-settings.png](docs/src/assets/resolutions/performance-settings.png)
- [docs/src/assets/resolutions/resolution-multiplier-override.png](docs/src/assets/resolutions/resolution-multiplier-override.png)
- [docs/src/content/docs/basics.mdx](docs/src/content/docs/basics.mdx)
- [docs/src/content/docs/resolutions.mdx](docs/src/content/docs/resolutions.mdx)
- [tests/test_resolution.py](tests/test_resolution.py)

</details>



## Purpose and Scope

The Resolution Scaling System manages the transformation of image resolutions throughout the diffusion generation pipeline. It handles the complex logic of adapting user-requested resolutions to work optimally with different checkpoint architectures (SD1.5, SDXL, Flux, etc.), applying performance constraints, and orchestrating multi-pass generation strategies.

This document covers resolution computation, scaling modes, and the `ScaledExtent` coordinate system. For tile-based processing of large images, see [9.2 Tile Layout and Large Images]. For the broader workflow execution context, see [3. Core Workflow Execution System].

**Sources:** [ai_diffusion/backend/resolution.py:1-227]()

---

## Resolution Spaces and Coordinate System

The system operates across four distinct resolution "spaces" that an image passes through during generation:

Title: Resolution Space Data Flow
```mermaid
graph LR
    Input["input<br/>(canvas resolution)"]
    Initial["initial<br/>(first pass generation)"]
    Desired["desired<br/>(refinement pass)"]
    Target["target<br/>(final output)"]
    
    Input -->|"may downscale<br/>for performance"| Initial
    Initial -->|"high-res pass<br/>(2-pass mode)"| Desired
    Desired -->|"final upscale<br/>to exact size"| Target
    
    Note1["User's canvas image"]
    Note2["Checkpoint's preferred resolution"]
    Note3["User's desired output"]
    Note4["Exact output dimensions"]
    
    Input -.-> Note1
    Initial -.-> Note2
    Desired -.-> Note3
    Target -.-> Note4
```

**Resolution Space Definitions:**

| Space | Purpose | Constraints | Example |
|-------|---------|-------------|---------|
| **input** | Original canvas resolution after performance scaling | May be downscaled from canvas if `resolution_multiplier < 1` or `max_pixel_count` exceeded | 2048×1536 → 1024×768 |
| **initial** | Resolution for first diffusion pass | Multiple of checkpoint's latent compression factor (typically 8), within checkpoint's preferred range | 512×768 (SD1.5) |
| **desired** | Resolution for refinement/upscale pass | User's target after applying performance settings | 1024×768 |
| **target** | Final output resolution | Exact dimensions to write back to canvas, may not be multiple of 8 | 1025×770 |

**Sources:** [ai_diffusion/backend/resolution.py:64-77](), [ai_diffusion/backend/resolution.py:88-103]()

---

## ScaledExtent Data Structure

The `ScaledExtent` class is the central data structure that encapsulates all four resolution spaces and provides utilities for coordinate transformation.

Title: ScaledExtent Class Relationship
```mermaid
classDiagram
    class ScaledExtent {
        +Extent input
        +Extent initial
        +Extent desired
        +Extent target
        +no_scaling(extent) ScaledExtent$
        +from_input(input) ScaledExtent$
        +convert(extent, src, dst) Extent|Bounds
        +initial_scaling ScaleMode
        +refinement_scaling ScaleMode
        +target_scaling ScaleMode
        +as_input ExtentInput
    }
    
    class Extent {
        +int width
        +int height
        +pixel_count int
        +multiple_of(n) Extent
        +scale_to_pixel_count(pixels) Extent
    }
    
    class ScaleMode {
        <<enumeration>>
        none
        resize
        upscale_small
        upscale_fast
        upscale_quality
    }
    
    ScaledExtent --> Extent : contains 4x
    ScaledExtent --> ScaleMode : determines
```

### Key Methods

**`convert(extent, src: str, dst: str)`** [ai_diffusion/backend/resolution.py:88-103]()  
Transforms coordinates between resolution spaces by scaling with the appropriate ratio. Works for both `Extent` and `Bounds` objects.

**Scaling Properties** [ai_diffusion/backend/resolution.py:105-134]()

The properties `initial_scaling`, `refinement_scaling`, and `target_scaling` determine what type of scaling operation is needed between each stage:

- `ScaleMode.none` - No scaling required (resolutions match)
- `ScaleMode.resize` - Simple bilinear/downscale
- `ScaleMode.upscale_small` - Small upscale (<1.5×) using lightweight method
- `ScaleMode.upscale_fast` - Fast upscale model (for final target adjustment)
- `ScaleMode.upscale_quality` - High-quality upscale model (for refinement pass)

**Sources:** [ai_diffusion/backend/resolution.py:64-134](), [ai_diffusion/backend/resolution.py:56-62]()

---

## CheckpointResolution System

Different checkpoint architectures have preferred resolution ranges based on their training data. The `CheckpointResolution` class computes appropriate resolution constraints for a given checkpoint.

Title: CheckpointResolution Logic
```mermaid
graph TB
    Input["Input Extent + Arch"]
    
    Compute["CheckpointResolution.compute()"]
    
    Input --> Compute
    
    StyleCheck{{"Style preferred_resolution?"}}
    Compute --> StyleCheck
    
    StyleCheck -->|"Has value"| StyleBased["min/max_size = style.preferred_resolution ± 20%<br/>min/max_pixel_count = preferred²"]
    StyleCheck -->|"Not set"| ArchBased["Lookup architecture defaults"]
    
    ArchBased --> Defaults["SD1.5: 512-768, 512²-393k pixels<br/>SDXL: 640-1280, 640k-1M pixels<br/>SD3: 512-1536, 512²-2.4M pixels<br/>Default: 256-2048, 512²-4.2M pixels"]
    
    StyleBased --> Compute2["Compute min_scale and max_scale"]
    Defaults --> Compute2
    
    Compute2 --> Result["CheckpointResolution<br/>(min_size, max_size, min_scale, max_scale)"]
    
    Note["Scale factors based on<br/>sqrt(target_pixels / input_pixels)"]
    Compute2 -.-> Note
```

**Architecture-Specific Defaults:** [ai_diffusion/backend/resolution.py:151-162]()

| Architecture | Min Size | Max Size | Min Pixels | Max Pixels |
|--------------|----------|----------|------------|------------|
| SD1.5 | 512 | 768 | 512² | 512×768 |
| SDXL | 640 | 1280 | 800² | 1024² |
| SD3 | 512 | 1536 | 512² | 1536² |
| Flux | 768 | 1536 | 1024² | 1024² |

For inpaint-specific models (like Flux inpaint), the default range is adjusted to work reliably around 1 megapixel [ai_diffusion/backend/resolution.py:159-161]().

**Sources:** [ai_diffusion/backend/resolution.py:141-170]()

---

## Resolution Computation Pipeline

The `prepare_diffusion_input` function orchestrates the entire resolution computation process, deciding whether to use 1-pass or 2-pass generation.

Title: prepare_diffusion_input Data Flow
```mermaid
flowchart TD
    Start["prepare_diffusion_input()<br/>(extent, image, arch, style, perf)"]
    
    ApplyPerf["Apply performance settings:<br/>apply_resolution_settings()"]
    Start --> ApplyPerf
    
    ComputeCP["Compute CheckpointResolution<br/>(min/max size & scale)"]
    ApplyPerf --> ComputeCP
    
    EditCheck{{"arch.is_edit?"}}
    ComputeCP --> EditCheck
    EditCheck -->|"Yes"| DisableDownscale["downscale = False<br/>(never 2-pass for edit models)"]
    EditCheck -->|"No"| CheckSize{{"Image significantly larger<br/>than max_size?"}}
    
    DisableDownscale --> CheckSize
    
    CheckSize -->|"max_scale < 0.9 AND<br/>any dimension > max_size"| TwoPass["2-Pass Mode:<br/>initial = desired × max_scale<br/>desired = desired (unchanged)<br/>downscale input image"]
    
    CheckSize -->|"Within range"| CheckSmall{{"Image significantly smaller<br/>than min_size?"}}
    
    CheckSmall -->|"min_scale > 1 AND<br/>all dimensions < min_size"| OnePassUp["1-Pass Upscale:<br/>initial = desired × min_scale<br/>(unless extent already in range)"]
    
    CheckSmall -->|"In acceptable range"| OnePassNormal["1-Pass Normal:<br/>initial = desired = desired"]
    
    TwoPass --> AdjustInput["Scale down input image<br/>if needed for performance"]
    OnePassUp --> AdjustInput
    OnePassNormal --> AdjustInput
    
    AdjustInput --> Multiple["Ensure all resolutions<br/>multiple of latent_compression_factor"]
    
    Multiple --> Batch["Compute batch_size<br/>based on pixel count"]
    
    Batch --> Return["Return:<br/>ScaledExtent + scaled_image + batch_size"]
```

### Function Signatures

**`prepare_diffusion_input(extent, image, arch, style, perf, downscale=True, inpaint=False)`** [ai_diffusion/backend/resolution.py:181-227]()

Main orchestrator that returns `(ScaledExtent, Image|None, int)`:
- `ScaledExtent` - The four resolution spaces.
- `Image|None` - Input image potentially scaled down for performance.
- `int` - Computed batch size.

**Helper Functions:**

- **`prepare_image(image, arch, style, perf, downscale=True, inpaint=False)`** [ai_diffusion/backend/resolution.py:229-234]() - Returns `(ImageInput, batch_size)` for image-based workflows.
- **`prepare_extent(extent, arch, style, perf, downscale=True)`** [ai_diffusion/backend/resolution.py:237-241]() - Returns `(ImageInput, batch_size)` for text-only generation.
- **`prepare_control(image, settings)`** [ai_diffusion/backend/resolution.py:244-252]() - Returns `ImageInput` for control layer images.

**Sources:** [ai_diffusion/backend/resolution.py:176-252]()

---

## Two-Pass Generation Strategy

When the requested resolution is significantly larger than the checkpoint's preferred range, the system automatically uses a two-pass approach.

Title: Two-Pass Workflow Sequence
```mermaid
sequenceDiagram
    participant User
    participant PrepDiff as prepare_diffusion_input
    participant Workflow as Workflow Builder
    participant Comfy as ComfyUI Backend
    
    User->>PrepDiff: extent=2048×1536, arch=SD1.5
    
    Note over PrepDiff: CheckpointResolution:<br/>max_size=768, max_scale=0.5
    
    Note over PrepDiff: Decision: 2-pass mode<br/>(max_scale < 0.9 and dimension > max_size)
    
    PrepDiff->>PrepDiff: input = initial = 1024×768<br/>desired = 2048×1536<br/>target = 2048×1536
    
    PrepDiff->>PrepDiff: Downscale input image<br/>from 2048×1536 to 1024×768
    
    PrepDiff-->>Workflow: ScaledExtent + scaled_image
    
    Note over Workflow: Pass 1: Generate at initial resolution
    Workflow->>Comfy: Generate at 1024×768
    Comfy-->>Workflow: Result at 1024×768
    
    Note over Workflow: Pass 2: Upscale and refine
    Workflow->>Comfy: Upscale to 2048×1536<br/>+ high-res refinement pass
    Comfy-->>Workflow: Final result at 2048×1536
    
    Workflow-->>User: Complete image at target resolution
```

### Two-Pass Conditions [ai_diffusion/backend/resolution.py:197-204]()

Two-pass generation is triggered when **all** of the following are true:
1. `downscale=True` (disabled for edit models via `arch.is_edit`).
2. `max_scale < 0.9` (checkpoint prefers significantly smaller resolution).
3. Any dimension of desired resolution exceeds `max_size`.

**Sources:** [ai_diffusion/backend/resolution.py:190-204]()

---

## Performance Settings Integration

The system respects two key performance settings that affect resolution computation.

### Resolution Multiplier [ai_diffusion/backend/resolution.py:174]()

The `resolution_multiplier` setting scales all resolutions by a factor, useful for faster previews or higher quality outputs.

### Max Pixel Count [ai_diffusion/backend/resolution.py:175-178]()

The `max_pixel_count` setting enforces a hard limit on pixel count (in megapixels) to prevent memory issues.

```python
# From apply_resolution_settings() in resolution.py
max_pixels = settings.max_pixel_count * 10**6
if max_pixels > 0 and result.pixel_count > int(max_pixels * 1.05):
    result = result.scale_to_pixel_count(max_pixels)
```

**Sources:** [ai_diffusion/backend/resolution.py:168-178](), [ai_diffusion/settings.py:10-21]()

---

## Bounds Computation and Context Areas

For inpainting and regional generation, the system computes which portion of the canvas to use as diffusion context.

Title: compute_bounds Logic
```mermaid
graph TB
    Canvas["Canvas Extent<br/>(full image size)"]
    
    MaskBounds["Mask Bounds<br/>(selected area)"]
    
    ComputeBounds["compute_bounds(extent, mask_bounds, op)"]
    
    Canvas --> ComputeBounds
    MaskBounds --> ComputeBounds
    
    OpCheck{{"WorkflowKind?"}}
    ComputeBounds --> OpCheck
    
    OpCheck -->|"generate or inpaint<br/>(strength=100%)"| Padding["Add context padding:<br/>max(canvas_side/16, mask_side/2)"]
    
    OpCheck -->|"refine<br/>(strength<100%)"| DirectMask["Use mask bounds directly"]
    
    OpCheck -->|"No mask"| FullCanvas["Use entire canvas"]
    
    Padding --> PadBounds["Bounds.pad(mask_bounds, padding)<br/>min_size=512, multiple=8, square=True"]
    
    PadBounds --> Clamp["Clamp to canvas extent"]
    
    Clamp --> Result["Diffusion Context Bounds"]
    DirectMask --> Result
    FullCanvas --> Result
```

### Relative Bounds Transformation [ai_diffusion/backend/resolution.py:39-47]()

The `compute_relative_bounds` function transforms mask bounds to be relative to the context area.

**Sources:** [ai_diffusion/backend/resolution.py:14-48]()

---

## Batch Size Computation [ai_diffusion/backend/resolution.py:50-53]()

The `compute_batch_size` function determines how many images can be generated simultaneously based on resolution.

```python
def compute_batch_size(extent: Extent, min_size: int, max_batches: int):
    desired_pixels = min_size * min_size * max_batches
    requested_pixels = extent.width * extent.height
    return max(1, min(max_batches, desired_pixels // requested_pixels))
```

**Logic:**
- Computes "desired total pixels" = `(min_size×min_size) × max_batches`.
- Divides by actual image pixels to get batch count.
- Clamps between 1 and `max_batches`.

**Sources:** [ai_diffusion/backend/resolution.py:50-53](), [ai_diffusion/backend/resolution.py:225]()

---

## Special Cases

### Edit Models (Arch.is_edit) [ai_diffusion/backend/resolution.py:190-191]()

Edit models like InstructPix2Pix never use 2-pass generation because they require precise pixel correspondence between input and output.

### Multiple-of-8 Rounding [ai_diffusion/backend/resolution.py:138]()

Image resolution for diffusion must be divisible by a factor of 8 (or 16/64 depending on architecture) to satisfy latent compression requirements. The `diffusion_multiple` constant handles this.

**Sources:** [ai_diffusion/backend/resolution.py:138](), [ai_diffusion/backend/resolution.py:189](), [ai_diffusion/backend/resolution.py:216-218]()

---

# Page: Tile Layout and Large Images

# Tile Layout and Large Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/image.py](ai_diffusion/image.py)
- [tests/test_image.py](tests/test_image.py)
- [tests/test_resolution.py](tests/test_resolution.py)
- [tests/test_workflow.py](tests/test_workflow.py)

</details>



This document describes the tile layout system used to process images that exceed memory or VRAM constraints. The `TileLayout` class divides large images into overlapping tiles, computes tile positions, and manages blending parameters to avoid visible seams in the final result.

For information about resolution scaling and multi-pass generation, see [9.1 Resolution Scaling System]().

## Purpose and Scope

When generating or processing images that are too large to fit in available memory (either system RAM or GPU VRAM), the plugin uses a tile-based approach. This system:

- Divides the image into a grid of overlapping rectangular tiles. [ai_diffusion/resolution.py:275-280]()
- Computes precise bounds for each tile including padding regions. [ai_diffusion/resolution.py:321-323]()
- Calculates blending parameters for seamless tile merging. [ai_diffusion/resolution.py:287]()
- Ensures tiles meet alignment requirements (multiples of 8 or 16). [ai_diffusion/resolution.py:295]()

The tile layout system is resolution-agnostic and works with any image dimensions. It is primarily used in `upscale_tiled` workflows where the target resolution significantly exceeds hardware capabilities. [ai_diffusion/backend/api.py:228]()

## TileLayout Class Architecture

The `TileLayout` class manages all aspects of tile subdivision. It computes an optimal tile grid based on minimum tile size, padding requirements, and alignment constraints.

### Code Entity Relationship
This diagram maps the natural language concept of tiling to the specific classes and methods in the `ai_diffusion.resolution` and `ai_diffusion.image` modules.

```mermaid
classDiagram
    class TileLayout {
        +Extent image_extent
        +Extent tile_extent
        +int min_size
        +int padding
        +int blending
        +Extent tile_count
        +__init__(extent, min_tile_size, padding, multiple)
        +from_denoise_strength(extent, min_tile_size, strength, multiple)$
        +total_tiles int
        +start(coord) Point
        +end(coord) Point
        +coord(index) Point
        +bounds(index) Bounds
    }
    
    class Extent {
        +int width
        +int height
        +multiple_of(multiple) Extent
    }
    
    class Point {
        +int x
        +int y
    }
    
    class Bounds {
        +int x
        +int y
        +int width
        +int height
        +from_points(start, end)$ Bounds
    }
    
    TileLayout --> Extent : uses
    TileLayout --> Point : returns
    TileLayout --> Bounds : returns
```

**Sources:** [ai_diffusion/resolution.py:275-323](), [ai_diffusion/image.py:39-204]()

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `image_extent` | `Extent` | Full dimensions of the image being tiled. [ai_diffusion/resolution.py:284]() |
| `tile_extent` | `Extent` | Dimensions of each tile including padding. [ai_diffusion/resolution.py:295]() |
| `min_size` | `int` | Minimum tile size (without padding). [ai_diffusion/resolution.py:285]() |
| `padding` | `int` | Additional pixels around each tile edge. [ai_diffusion/resolution.py:286]() |
| `blending` | `int` | Width of blending region for seamless merging. [ai_diffusion/resolution.py:287]() |
| `tile_count` | `Extent` | Number of tiles in width and height. [ai_diffusion/resolution.py:288]() |

**Sources:** [ai_diffusion/resolution.py:276-295]()

## Tile Grid Computation

The tile layout algorithm computes an optimal grid that covers the entire image while respecting minimum size and alignment constraints.

### Computation Data Flow
This diagram tracks how input parameters are transformed into the final `tile_extent` and `blending` values within `TileLayout.__init__`.

```mermaid
flowchart TB
    Start["TileLayout.__init__<br/>(extent, min_tile_size, padding, multiple)"]
    
    ComputeCount["Compute tile_count:<br/>tile_count = (extent // (min_size - 2*padding)).at_least(1)"]
    
    ComputePadded["Compute padded extent:<br/>padded = extent + (tile_count - 1) * 2*padding"]
    
    ComputeTile["Compute tile extent:<br/>tile_extent = ceil(padded / tile_count)"]
    
    Align["Align to multiple:<br/>tile_extent = tile_extent.multiple_of(multiple)"]
    
    Blending["Compute blending:<br/>blending = max(1, padding // 16) * 8 if padding > 0 else 0"]
    
    Start --> ComputeCount
    ComputeCount --> ComputePadded
    ComputePadded --> ComputeTile
    ComputeTile --> Align
    Align --> Blending
```

**Sources:** [ai_diffusion/resolution.py:283-295]()

### Tile Count Calculation

The number of tiles in each dimension is determined by dividing the image extent by the effective tile size (minimum tile size minus overlap). [ai_diffusion/resolution.py:288]()

### Strength-Based Padding

The `from_denoise_strength()` factory method computes appropriate padding based on denoising strength. [ai_diffusion/resolution.py:298-304]() Higher denoising strength requires more padding because the diffusion process has more freedom to alter pixels, making surrounding context more critical for maintaining coherence.

```python
# ai_diffusion/resolution.py:300
padding = round(16 + 64 * strength)
```

**Sources:** [ai_diffusion/resolution.py:298-304]()

## Tile Position Calculation

The `TileLayout` class provides methods to compute the exact pixel boundaries of any tile in the grid.

### Coordinate System

Tiles are indexed linearly from 0 to `total_tiles - 1`. The `coord()` method converts a linear index to 2D grid coordinates. [ai_diffusion/resolution.py:316-319]() The coordinate calculation uses height-major ordering (`index % tile_count.height`) to align with common tensor processing patterns. [ai_diffusion/resolution.py:318]()

### Tile Bounds Calculation

For any tile coordinate, the `start()` and `end()` methods compute pixel boundaries. [ai_diffusion/resolution.py:306-314]()

```mermaid
flowchart LR
    Coord["Tile Coordinate<br/>Point(x, y)"]
    
    Start["start(coord):<br/>x * (tile_extent.width - 2*padding)<br/>y * (tile_extent.height - 2*padding)"]
    
    End["end(coord):<br/>start + tile_extent<br/>(clamped to image bounds)"]
    
    Bounds["Bounds.from_points(start, end)"]
    
    Coord --> Start
    Coord --> End
    Start --> Bounds
    End --> Bounds
```

The start position accounts for the overlap between tiles by subtracting the padding from the tile extent. [ai_diffusion/resolution.py:307-308]() The end position is clamped to ensure the last tiles do not exceed image boundaries. [ai_diffusion/resolution.py:312-313]()

**Sources:** [ai_diffusion/resolution.py:306-323]()

## Integration with Workflow System

The tile layout system is typically used within the `workflow` module to orchestrate complex generation tasks like `upscale_tiled`. [ai_diffusion/backend/workflow.py:120]()

### Upscale Tiled Workflow

In an `upscale_tiled` workflow, the `WorkflowInput` includes an `UpscaleInput` which specifies the `TileLayout`. [ai_diffusion/backend/api.py:228]() The backend uses this layout to:
1. Crop tiles from the source image.
2. Process each tile through the diffusion model.
3. Composite the resulting tiles back into the high-resolution canvas using the calculated `blending` value to feather the edges. [ai_diffusion/resolution.py:287]()

### Alignment Requirements

Different model architectures require different alignment multiples to avoid border artifacts or latent compression errors. [ai_diffusion/resolution.py:136-138]()

| Multiple | Use Case |
|----------|----------|
| 8 | Standard VAE latent space (most SD models). [ai_diffusion/resolution.py:136]() |
| 16 | Required for certain architectures like Flux to avoid artifacts. [ai_diffusion/resolution.py:138]() |

**Sources:** [ai_diffusion/resolution.py:136-140](), [tests/test_resolution.py:358-370]()

## Memory and Performance Considerations

1. **Tile Size**: Larger tiles reduce overhead from overlap but require more VRAM. Typical minimum sizes are 512-1024 pixels. [tests/test_resolution.py:35-37]()
2. **Padding**: More padding improves quality by providing better context but increases overlap and total pixel count to be processed. [ai_diffusion/resolution.py:279-280]()
3. **Total Tiles**: Total processing time scales approximately linearly with `total_tiles`. [ai_diffusion/resolution.py:304]()
4. **Blending**: The blending width is always a multiple of 8 for compatibility with latent space operations. [ai_diffusion/resolution.py:287]()

**Sources:** [ai_diffusion/resolution.py:275-323](), [tests/test_resolution.py:35-37]()

---

# Page: Localization System

# Localization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ai_diffusion/__init__.py](ai_diffusion/__init__.py)
- [ai_diffusion/backend/server.py](ai_diffusion/backend/server.py)
- [ai_diffusion/language/es-ca.json](ai_diffusion/language/es-ca.json)
- [ai_diffusion/language/es.json](ai_diffusion/language/es.json)
- [ai_diffusion/language/fr.json](ai_diffusion/language/fr.json)
- [ai_diffusion/language/id.json](ai_diffusion/language/id.json)
- [ai_diffusion/language/it.json](ai_diffusion/language/it.json)
- [ai_diffusion/language/ja.json](ai_diffusion/language/ja.json)
- [ai_diffusion/language/ko.json](ai_diffusion/language/ko.json)
- [ai_diffusion/language/new_language.json.template](ai_diffusion/language/new_language.json.template)
- [ai_diffusion/language/pt-br.json](ai_diffusion/language/pt-br.json)
- [ai_diffusion/language/ru.json](ai_diffusion/language/ru.json)
- [ai_diffusion/language/th.json](ai_diffusion/language/th.json)
- [ai_diffusion/language/tr.json](ai_diffusion/language/tr.json)
- [ai_diffusion/language/zh-cn.json](ai_diffusion/language/zh-cn.json)
- [ai_diffusion/language/zh-tw.json](ai_diffusion/language/zh-tw.json)
- [ai_diffusion/localization.py](ai_diffusion/localization.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [scripts/images.py](scripts/images.py)
- [scripts/package.py](scripts/package.py)
- [scripts/translation.py](scripts/translation.py)

</details>



The localization system enables multilingual support through JSON-based translation files located in `ai_diffusion/language/`. Each supported language has a corresponding `.json` file containing key-value mappings from English source strings to translated text. The system uses English strings as lookup keys throughout the codebase, with translations resolved at runtime based on user language preference.

For information about the main UI system that consumes these translations, see [User Interface System](#5).

## Language File Structure

### Directory Layout

All translation files reside in `ai_diffusion/language/` [ai_diffusion/language/ja.json:1-4](). The plugin includes support for Japanese, Simplified Chinese, Traditional Chinese, Spanish, Russian, Portuguese (Brazil), Korean, Turkish, French, Thai, and Italian.

**Language File Organization**
```mermaid
graph TD
    ROOT["ai_diffusion/language/"]
    
    JA["ja.json<br/>(Japanese)"]
    ES["es.json<br/>(Spanish)"]
    RU["ru.json<br/>(Russian)"]
    ZH_CN["zh-cn.json<br/>(Simplified Chinese)"]
    ZH_TW["zh-tw.json<br/>(Traditional Chinese)"]
    PT_BR["pt-br.json<br/>(Portuguese Brazil)"]
    KO["ko.json<br/>(Korean)"]
    TR["tr.json<br/>(Turkish)"]
    FR["fr.json<br/>(French)"]
    TH["th.json<br/>(Thai)"]
    IT["it.json<br/>(Italian)"]
    TEMPLATE["new_language.json.template"]
    
    ROOT --> JA
    ROOT --> ES
    ROOT --> RU
    ROOT --> ZH_CN
    ROOT --> ZH_TW
    ROOT --> PT_BR
    ROOT --> KO
    ROOT --> TR
    ROOT --> FR
    ROOT --> TH
    ROOT --> IT
    ROOT --> TEMPLATE
```

**Sources:** [ai_diffusion/language/ja.json:1-4](), [ai_diffusion/language/es.json:1-4](), [ai_diffusion/language/zh-cn.json:1-4](), [ai_diffusion/language/zh-tw.json:1-4](), [ai_diffusion/language/pt-br.json:1-4](), [ai_diffusion/language/ko.json:1-4](), [ai_diffusion/language/tr.json:1-4](), [ai_diffusion/language/ru.json:1-4](), [ai_diffusion/language/it.json:1-4](), [ai_diffusion/language/new_language.json.template:1-4]()

### JSON Schema

Each language file conforms to a three-field schema defined in the template [ai_diffusion/language/new_language.json.template:1-5]():

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `id` | string | ISO 639-1 language code, optionally with region | `"ja"`, `"zh-cn"`, `"pt-br"` |
| `name` | string | Native language name for display in UI | `"日本語"`, `"简体中文"`, `"Español"` |
| `translations` | object | Map of English keys to translated strings | `{"Generate": "生成", "Apply": "適用"}` |

**Sources:** [ai_diffusion/language/ja.json:1-4](), [ai_diffusion/language/zh-cn.json:1-4](), [ai_diffusion/language/es.json:1-4](), [ai_diffusion/language/new_language.json.template:1-5]()

## Tooling and Workflow

The system includes automation scripts to manage the extraction and synchronization of translatable strings.

### String Extraction (`scripts/translation.py`)

The `scripts/translation.py` tool is responsible for maintaining the integrity of language files. It is invoked during the build process by `scripts/package.py` [scripts/package.py:75-77]().

1.  **`update_template()`**: Scans the Python source code for translatable strings (typically wrapped in `i18n()` or `translate()` calls) and updates `new_language.json.template` with new keys, setting their values to `null`.
2.  **`update_all()`**: Synchronizes all existing `.json` files in the `language/` directory with the latest template. It adds missing keys (as `null`) and removes keys that no longer exist in the source code.

### Build Integration

Localization updates are a mandatory part of the plugin packaging lifecycle. The `precheck()` function in the package script ensures that the template and all language files are up-to-date before a release is created [scripts/package.py:75-83]().

**Sources:** [scripts/package.py:16-17](), [scripts/package.py:75-83](), [scripts/package.py:128-130]()

## Translation Key Patterns and Interpolation

### Key Naming Conventions

English source strings serve as lookup keys. The system uses natural language phrases rather than symbolic identifiers to ensure the code remains readable.

**Common Patterns:**
- **Action Verbs**: `"Generate"`, `"Apply"`, `"Cancel"` [ai_diffusion/language/ja.json:29-42]().
- **UI States**: `"Connected to server at {url}"` [ai_diffusion/language/zh-cn.json:59]().
- **Hardware Info**: `"GPU high (more than 12GB)"` [ai_diffusion/language/ko.json:124]().

### Parameter Interpolation

Many translation strings support runtime parameter substitution using brace syntax `{parameter}`. The `localization.py` module handles the replacement of these tokens with dynamic values [ai_diffusion/localization.py:1-50]().

| Example Key | Example Value (Japanese) |
|-------------|-------------------------|
| `"Connected to server at {url}"` | `"{url} サーバーに接続しました"` |
| `"Could not find LoRA '{lora}'"` | `"LoRA {lora} が見つかりませんでした"` |

**Sources:** [ai_diffusion/language/ja.json:66](), [ai_diffusion/language/ja.json:83](), [ai_diffusion/localization.py:1-50]()

## Implementation and Data Flow

The localization logic is centralized in `ai_diffusion/localization.py`.

### System Architecture

The following diagram maps the logical translation process to the internal code entities.

**Localization Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        TRANS_PY["scripts/translation.py"]
        PACK_PY["scripts/package.py"]
        LOC_MOD["ai_diffusion/localization.py"]
        I18N_FUNC["translate() / i18n()"]
    end

    subgraph "Natural Language Space"
        SRC_CODE["Python Source Strings"]
        JSON_FILES["ai_diffusion/language/*.json"]
        UI_DISPLAY["Rendered UI Text"]
    end

    SRC_CODE -- "Extracted by" --> TRANS_PY
    TRANS_PY -- "Updates" --> JSON_FILES
    PACK_PY -- "Calls precheck()" --> TRANS_PY
    
    JSON_FILES -- "Loaded by" --> LOC_MOD
    I18N_FUNC -- "Requests Key" --> LOC_MOD
    LOC_MOD -- "Returns Value" --> UI_DISPLAY
```

**Sources:** [scripts/package.py:75-77](), [ai_diffusion/localization.py:1-50](), [scripts/translation.py:1-20]()

### Runtime Resolution

At runtime, the plugin determines the active language (usually from Krita's settings or a plugin-specific override). The `localization.py` module loads the corresponding JSON and provides a global lookup function.

**Translation Sequence**
```mermaid
sequenceDiagram
    participant UI as QWidget
    participant LOC as ai_diffusion/localization.py
    participant JSON as ja.json

    UI->>LOC: translate("Add Region")
    Note right of LOC: Check if ja.json is cached
    alt Not Cached
        LOC->>JSON: Read file
        JSON-->>LOC: Return dict
    end
    LOC->>LOC: lookup["Add Region"]
    LOC-->>UI: "領域を追加"
```

**Sources:** [ai_diffusion/localization.py:1-50](), [ai_diffusion/language/ja.json:22]()

## Language Coverage

The plugin maintains high coverage for major languages. Below is a summary of the primary translation files.

| Language | ID | Source File |
|----------|----|-------------|
| Japanese | `ja` | [ai_diffusion/language/ja.json]() |
| Simplified Chinese | `zh-cn` | [ai_diffusion/language/zh-cn.json]() |
| Traditional Chinese | `zh-tw` | [ai_diffusion/language/zh-tw.json]() |
| Russian | `ru` | [ai_diffusion/language/ru.json]() |
| Spanish | `es` | [ai_diffusion/language/es.json]() |
| Italian | `it` | [ai_diffusion/language/it.json]() |
| Portuguese (BR) | `pt-br` | [ai_diffusion/language/pt-br.json]() |
| Korean | `ko` | [ai_diffusion/language/ko.json]() |
| Turkish | `tr` | [ai_diffusion/language/tr.json]() |

**Sources:** [ai_diffusion/language/ja.json:1-4](), [ai_diffusion/language/zh-cn.json:1-4](), [ai_diffusion/language/ru.json:1-4](), [ai_diffusion/language/es.json:1-4](), [ai_diffusion/language/it.json:1-4](), [ai_diffusion/language/pt-br.json:1-4](), [ai_diffusion/language/ko.json:1-4](), [ai_diffusion/language/tr.json:1-4]()

---

# Page: Custom Workflow System

# Custom Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/persistence.py](ai_diffusion/persistence.py)
- [ai_diffusion/ui/custom_workflow.py](ai_diffusion/ui/custom_workflow.py)
- [ai_diffusion/ui/diffusion.py](ai_diffusion/ui/diffusion.py)
- [docs/public/resources/krita-inpaint-workflow.json](docs/public/resources/krita-inpaint-workflow.json)
- [docs/src/assets/custom-graph/krita-output.png](docs/src/assets/custom-graph/krita-output.png)
- [docs/src/assets/custom-graph/krita-selection.png](docs/src/assets/custom-graph/krita-selection.png)
- [docs/src/assets/custom-graph/krita-style-prompt.png](docs/src/assets/custom-graph/krita-style-prompt.png)
- [docs/src/content/docs/custom-graph.mdx](docs/src/content/docs/custom-graph.mdx)
- [tests/test_custom_workflow.py](tests/test_custom_workflow.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_persistence.py](tests/test_persistence.py)

</details>



The Custom Workflow System enables users to import and execute arbitrary ComfyUI workflow graphs within the plugin. It provides automatic parameter extraction, dynamic UI generation, and integration with the plugin's job execution pipeline. This system supports three workflow sources: local JSON files, remote workflows published from the ComfyUI web interface, and workflows embedded in Krita documents.

For information about the built-in workflow generation system, see [Core Workflow Execution System](#3). For the UI workspace management, see [Main Widget and Workspace Management](#5.1).

## Architecture Overview

The system consists of four major components: workflow collection management, parameter extraction and metadata, execution orchestration, and dynamic UI generation.

```mermaid
graph TB
    subgraph "Workflow Sources"
        LocalFiles["Local JSON Files<br/>~/.local/share/krita-ai-diffusion/workflows/"]
        RemoteWF["Remote Workflows<br/>Connection.workflows dict"]
        DocumentWF["Document Workflows<br/>Embedded in .kra"]
    end
    
    subgraph "Collection Management"
        WFC["WorkflowCollection<br/>QAbstractListModel"]
        CW["CustomWorkflow<br/>id, source, workflow, path"]
        SortedWF["SortedWorkflows<br/>QSortFilterProxyModel"]
    end
    
    subgraph "Parameter System"
        WFP["workflow_parameters()<br/>Generator function"]
        CP["CustomParam<br/>kind, name, default, min, max"]
        PK["ParamKind enum<br/>image_layer, mask_layer,<br/>number_*, toggle, text,<br/>prompt_*, choice, style"]
    end
    
    subgraph "Execution & State"
        CWS["CustomWorkspace<br/>ObservableProperties"]
        CollectParams["collect_parameters()<br/>Layer pixel extraction"]
        PrepMask["prepare_mask()<br/>Selection handling"]
        Generator["ImageGenerator callable<br/>async workflow execution"]
    end
    
    subgraph "UI Layer"
        CWW["CustomWorkflowWidget<br/>Main workspace UI"]
        WPW["WorkflowParamsWidget<br/>Dynamic param widgets"]
        ParamWidgets["LayerSelect, IntParamWidget,<br/>FloatParamWidget, BoolParamWidget,<br/>PromptParamWidget, etc."]
    end
    
    LocalFiles --> WFC
    RemoteWF --> WFC
    DocumentWF --> WFC
    
    WFC --> CW
    WFC --> SortedWF
    
    CW --> WFP
    WFP --> CP
    CP --> PK
    
    CWS --> WFC
    CWS --> CollectParams
    CWS --> PrepMask
    CWS --> Generator
    
    CP --> WPW
    WPW --> ParamWidgets
    CWS --> CWW
    WPW --> CWW
```

**Sources:** [ai_diffusion/model/custom_workflow.py:42-694](), [ai_diffusion/ui/custom_workflow.py:1-1475]()

## Workflow Collection and Sources

`WorkflowCollection` is a `QAbstractListModel` that manages workflows from multiple sources. It monitors the connection state, local file system, and document workflows, automatically loading and updating workflows as they become available [ai_diffusion/model/custom_workflow.py:60-77]().

For details, see [Custom Workflow Architecture](#11.1).

### Workflow Components

| Component | Type | Purpose |
|-----------|------|---------|
| `WorkflowCollection` | `QAbstractListModel` | Central registry for all available workflows [ai_diffusion/model/custom_workflow.py:60]() |
| `CustomWorkflow` | `dataclass` | Immutable workflow representation with `id`, `source`, `workflow`, `path` [ai_diffusion/model/custom_workflow.py:48-53]() |
| `WorkflowSource` | `Enum` | `document`, `remote`, `local` [ai_diffusion/model/custom_workflow.py:42-45]() |
| `SortedWorkflows` | `QSortFilterProxyModel` | Sorted view: document → remote → local (alphabetical) [ai_diffusion/model/custom_workflow.py:236-252]() |

**Sources:** [ai_diffusion/model/custom_workflow.py:42-252]()

## Parameter System and Metadata Extraction

The parameter system extracts metadata from special ComfyUI nodes (ETN nodes) in the workflow graph. These nodes act as placeholders that are replaced during workflow expansion.

### Parameter Extraction: workflow_parameters()

The `workflow_parameters()` generator function iterates through workflow nodes and yields `CustomParam` instances for recognized parameter types [ai_diffusion/model/custom_workflow.py:312-368]().

**CustomParam Structure:**

| Field | Type | Purpose |
|-------|------|---------|
| `kind` | `ParamKind` | Parameter type enum (e.g., `number_int`, `text`, `image_layer`) [ai_diffusion/model/custom_workflow.py:270]() |
| `name` | `str` | Parameter identifier, may include group prefix [ai_diffusion/model/custom_workflow.py:271]() |
| `default` | `Any` | Default value from node definition [ai_diffusion/model/custom_workflow.py:272]() |
| `min` / `max` | `float` | Range for numeric types [ai_diffusion/model/custom_workflow.py:273-274]() |

For details, see [Parameter System and UI Generation](#11.3).

**Sources:** [ai_diffusion/model/custom_workflow.py:269-368]()

## CustomWorkspace: State and Orchestration

`CustomWorkspace` manages the execution state for custom workflows. It extends `ObservableProperties` to provide reactive bindings for the UI [ai_diffusion/model/custom_workflow.py:380]().

### State and Execution Flow

```mermaid
sequenceDiagram
    participant UI as CustomWorkflowWidget
    participant WS as CustomWorkspace
    participant Coll as WorkflowCollection
    participant Client as ComfyClient
    
    UI->>WS: set_workflow_id(id)
    WS->>Coll: find(id)
    WS->>WS: workflow_parameters(graph)
    WS->>UI: Update dynamic parameters
    
    UI->>WS: generate()
    WS->>WS: collect_parameters()
    Note over WS: Resolves Layer IDs to Pixel Data
    WS->>Client: enqueue(CustomWorkflowInput)
    Client-->>WS: Progress/Result Events
    WS->>UI: Update progress bar / results
```

The `collect_parameters()` method gathers all parameter values, performing special handling for layer and style parameters [ai_diffusion/model/custom_workflow.py:523-574]().

For details, see [Custom Workflow Execution](#11.2).

**Sources:** [ai_diffusion/model/custom_workflow.py:380-619]()

## UI Generation and Persistence

The UI system dynamically generates widgets based on extracted parameter metadata in `WorkflowParamsWidget` [ai_diffusion/ui/custom_workflow.py:414-555]().

- **Specialized Widgets**: Includes `LayerSelect` [ai_diffusion/ui/custom_workflow.py:59](), `IntParamWidget` [ai_diffusion/ui/custom_workflow.py:112](), and `PromptParamWidget` [ai_diffusion/ui/custom_workflow.py:307]().
- **Persistence**: `ModelSync` handles serializing `CustomWorkspace` state into the `ui.json` document annotation [ai_diffusion/persistence.py:153]().

For details, see [Parameter System and UI Generation](#11.3).

**Sources:** [ai_diffusion/ui/custom_workflow.py:59-555](), [ai_diffusion/persistence.py:153-164]()

---

# Page: Custom Workflow Architecture

# Custom Workflow Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/persistence.py](ai_diffusion/persistence.py)
- [ai_diffusion/ui/custom_workflow.py](ai_diffusion/ui/custom_workflow.py)
- [ai_diffusion/ui/diffusion.py](ai_diffusion/ui/diffusion.py)
- [docs/public/resources/krita-custom-workflow.json](docs/public/resources/krita-custom-workflow.json)
- [docs/src/assets/custom-graph/connect.png](docs/src/assets/custom-graph/connect.png)
- [docs/src/assets/custom-graph/image-to-image.png](docs/src/assets/custom-graph/image-to-image.png)
- [docs/src/assets/custom-graph/import.png](docs/src/assets/custom-graph/import.png)
- [docs/src/assets/custom-graph/introduction.webp](docs/src/assets/custom-graph/introduction.webp)
- [docs/src/assets/custom-graph/krita-canvas.png](docs/src/assets/custom-graph/krita-canvas.png)
- [docs/src/assets/custom-graph/krita-style.png](docs/src/assets/custom-graph/krita-style.png)
- [docs/src/assets/custom-graph/parameter-groups.png](docs/src/assets/custom-graph/parameter-groups.png)
- [tests/test_custom_workflow.py](tests/test_custom_workflow.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_persistence.py](tests/test_persistence.py)

</details>



## Purpose and Scope

This document describes the architecture of the custom workflow subsystem in the Krita AI Diffusion plugin. This system enables users to import, manage, and execute user-defined ComfyUI workflows. It handles the lifecycle of workflow graphs from three distinct sources (local files, remote server publications, and document embeddings), extracts metadata for dynamic UI generation, and bridges user-defined parameters to the ComfyUI execution pipeline.

For information about the actual execution of these workflows, see **11.2 Custom Workflow Execution**. For details on the reactive UI generation, see **11.3 Parameter System and UI Generation**.

Sources: [ai_diffusion/ui/custom_workflow.py:1-40](), [ai_diffusion/model/custom_workflow.py:1-40]()

## System Overview

The architecture is built around a centralized collection that aggregates workflows and a reactive workspace model that tracks user interactions. The system relies on the `ETN_Parameter` and related nodes to introspect the ComfyUI graph and determine which inputs should be exposed as Krita UI widgets.

**Core Components:**
- **`WorkflowSource`**: Enum defining where a workflow originated.
- **`CustomWorkflow`**: Dataclass representing a single ComfyUI graph and its metadata.
- **`WorkflowCollection`**: A `QAbstractListModel` managing the registry of available workflows.
- **`CustomWorkspace`**: The view-model class coordinating UI state, parameter values, and generation lifecycle.

Sources: [ai_diffusion/model/custom_workflow.py:42-58](), [ai_diffusion/model/custom_workflow.py:60-123](), [ai_diffusion/model/custom_workflow.py:380-405]()

## Workflow Sources and Collection

### WorkflowSource Enum

Workflows are categorized by their origin to determine persistence and mutability behavior [[ai_diffusion/model/custom_workflow.py:42-46]]().

| Source | Definition | Storage Location |
| :--- | :--- | :--- |
| `document` | Embedded within the current `.kra` file. | Document metadata (annotations) [[ai_diffusion/persistence.py:153]](). |
| `remote` | Published by a connected ComfyUI server. | Server-side workflows dictionary [[ai_diffusion/model/connection.py:18]](). |
| `local` | Files manually imported by the user. | `user_data_dir/workflows/*.json` [[ai_diffusion/model/custom_workflow.py:73]](). |

Sources: [ai_diffusion/model/custom_workflow.py:42-46](), [ai_diffusion/persistence.py:144-155]()

### WorkflowCollection Management

The `WorkflowCollection` class serves as the source of truth for all workflows currently available to the user [[ai_diffusion/model/custom_workflow.py:60]]().

Title: Workflow Collection and Connection Integration
```mermaid
graph TB
    subgraph "WorkflowCollection Registry"
        WC["WorkflowCollection<br/>(QAbstractListModel)"]
        WF_LIST["_workflows:<br/>list[CustomWorkflow]"]
        WC_FOLDER["_folder:<br/>Path (local storage)"]
    end
    
    subgraph "Connection State Tracking"
        CONN["Connection"]
        CONN_STATE["state_changed signal"]
        CONN_WF["workflow_published signal"]
    end
    
    subgraph "Data Persistence"
        ANN["Krita Document<br/>'ui.json' Annotation"]
        DISK["Local Disk<br/>/*.json"]
    end
    
    CONN_STATE -- "Triggers Load" --> WC
    CONN_WF -- "Adds Remote" --> WC
    DISK -- "File Scan" --> WC
    ANN -- "add_from_document()" --> WC
    
    WC --> WF_LIST
    WC --> WC_FOLDER
```

**Synchronization Logic:**
1. **Connection Handler**: When `Connection.state` transitions to `connected`, the collection scans the local folder for JSON files and processes any pending remote workflows [[ai_diffusion/model/custom_workflow.py:78-96]]().
2. **Local Management**: Users can `import_file()` to copy a JSON into the local storage [[ai_diffusion/model/custom_workflow.py:180-192]]().
3. **Persistence**: `ModelSync` serializes workflows associated with the document into the `custom` key of the `ui.json` annotation [[ai_diffusion/persistence.py:153]]().

Sources: [ai_diffusion/model/custom_workflow.py:78-96](), [ai_diffusion/model/custom_workflow.py:180-209](), [ai_diffusion/persistence.py:153-164]()

### CustomWorkflow Dataclass

Each entry in the collection is wrapped in a `CustomWorkflow` object [[ai_diffusion/model/custom_workflow.py:48]]().

```python
@dataclass
class CustomWorkflow:
    id: str                          # Unique ID (filename or UUID)
    source: WorkflowSource           # Origin source
    workflow: ComfyWorkflow          # The parsed graph object
    path: Path | None = None         # Physical path if source is 'local'
```

Sources: [ai_diffusion/model/custom_workflow.py:48-58]()

## Workflow Processing Architecture

The system transforms raw JSON into a structured `ComfyWorkflow` object. This process involves validating the graph against the server's node definitions (`ComfyObjectInfo`) [[ai_diffusion/model/custom_workflow.py:204]]().

Title: Natural Language to Code Entity Space: Workflow Processing
```mermaid
graph LR
    User["User Interface<br/>'Import Workflow'"] -- "Selects File" --> UI["CustomWorkflowWidget<br/>(ai_diffusion/ui/custom_workflow.py)"]
    UI -- "import_file()" --> COLL["WorkflowCollection<br/>(ai_diffusion/model/custom_workflow.py)"]
    COLL -- "import_graph()" --> CW["ComfyWorkflow<br/>(ai_diffusion/backend/comfy_workflow.py)"]
    CW -- "Validates against" --> DEFS["ComfyObjectInfo<br/>(node inputs/types)"]
    CW -- "Extracts Metadata" --> PARAMS["workflow_parameters()<br/>(Iterates nodes)"]
```

**Validation and Namespacing:**
- **Duplicate Prevention**: If a local workflow with the same name is imported, `WorkflowCollection` appends a numeric suffix [[ai_diffusion/model/custom_workflow.py:173-178]]().
- **Graph Consistency**: The `ComfyWorkflow.import_graph` method ensures all links and node types are valid according to the currently connected backend [[ai_diffusion/model/custom_workflow.py:204-207]]().

Sources: [ai_diffusion/model/custom_workflow.py:173-209](), [ai_diffusion/backend/comfy_workflow.py:25-30]()

## Parameter Extraction System

The plugin identifies UI-exposed settings by searching the ComfyUI graph for specific "ETN" (Extension) nodes [[ai_diffusion/model/custom_workflow.py:312]]().

### workflow_parameters Function

This generator yields `CustomParam` tuples by inspecting the workflow's node list [[ai_diffusion/model/custom_workflow.py:312-368]]().

| Node Class Type | Extracted Parameter Kind |
| :--- | :--- |
| `ETN_KritaStyle` | `ParamKind.style` |
| `ETN_KritaImageLayer` | `ParamKind.image_layer` |
| `ETN_KritaMaskLayer` | `ParamKind.mask_layer` |
| `ETN_Parameter` (type: integer) | `ParamKind.number_int` |
| `ETN_Parameter` (type: number) | `ParamKind.number_float` |
| `ETN_Parameter` (type: toggle) | `ParamKind.toggle` |

Sources: [ai_diffusion/model/custom_workflow.py:255-266](), [ai_diffusion/model/custom_workflow.py:312-368]()

### Parameter Naming Syntax

The system uses specific string patterns in the "name" field of nodes to drive UI layout:
- **Ordering**: Numbers at the start of a name (e.g., `"1. Steps"`) determine sort order [[ai_diffusion/model/custom_workflow.py:288-292]]().
- **Grouping**: Slashes (e.g., `"Sampler/Seed"`) generate hierarchical groups in the UI [[ai_diffusion/model/custom_workflow.py:283-287]]().

Sources: [ai_diffusion/model/custom_workflow.py:276-310]()

## CustomWorkspace Architecture

The `CustomWorkspace` class [[ai_diffusion/model/custom_workflow.py:380]]() is the state manager for the Custom Workflow tab. It utilizes `ObservableProperties` to synchronize state between the UI and persistence layers.

### State Flow and Reactive Properties

Title: CustomWorkspace State Flow
```mermaid
graph TD
    subgraph "CustomWorkspace (Model)"
        WS_ID["workflow_id<br/>(String Prop)"]
        WS_PARAMS["params<br/>(Dict Prop, Persisted)"]
        WS_VAL["validation_error<br/>(String Prop)"]
        WS_MOD["mode<br/>(Generation Mode)"]
    end
    
    subgraph "UI Interaction (View)"
        WIDGET["CustomWorkflowWidget"]
        SELECT["WorkspaceSelectWidget"]
        PARAMS_W["WorkflowParamsWidget"]
    end
    
    subgraph "Execution Controller"
        EXEC["expand_custom()<br/>(Graph Injection)"]
        JOB["JobQueue<br/>(JobKind.custom)"]
    end
    
    SELECT -- "Select Workflow" --> WS_ID
    WS_ID -- "Triggers Update" --> WS_PARAMS
    WS_PARAMS -- "Binds to" --> PARAMS_W
    WS_PARAMS -- "Injected into" --> EXEC
    EXEC --> JOB
```

**Key Behaviors:**
- **Coercion**: When a workflow is changed, the `_coerce()` method attempts to migrate values from the old parameter set to the new one if names and types match, avoiding data loss during minor graph edits [[ai_diffusion/model/custom_workflow.py:678-693]]().
- **Validation**: If a workflow is selected but contains nodes types unknown to the server, `validation_error` is populated and displayed in the UI [[ai_diffusion/model/custom_workflow.py:440-444]]().
- **Live Preview Persistence**: The `is_live` and `mode` properties are persisted, allowing Krita to resume the correct state upon reopening a document [[ai_diffusion/model/custom_workflow.py:383-386]]().

Sources: [ai_diffusion/model/custom_workflow.py:380-405](), [ai_diffusion/model/custom_workflow.py:419-449](), [ai_diffusion/model/custom_workflow.py:678-693](), [ai_diffusion/persistence.py:153]()

---

# Page: Custom Workflow Execution

# Custom Workflow Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/persistence.py](ai_diffusion/persistence.py)
- [ai_diffusion/ui/custom_workflow.py](ai_diffusion/ui/custom_workflow.py)
- [ai_diffusion/ui/diffusion.py](ai_diffusion/ui/diffusion.py)
- [tests/test_custom_workflow.py](tests/test_custom_workflow.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_persistence.py](tests/test_persistence.py)

</details>



## Purpose and Scope

This page documents the execution system for custom workflows, focusing on the `CustomWorkspace` class and its orchestration of workflow parameter collection, preparation, and execution. For information about workflow loading and management, see [11.1 Custom Workflow Architecture](). For details about parameter types and dynamic UI generation, see [11.3 Parameter System and UI Generation]().

The custom workflow execution system handles:
- Parameter collection from Krita layers, styles, and user inputs [ai_diffusion/ui/custom_workflow.py:523-574]().
- Workflow preparation and expansion with concrete values [ai_diffusion/backend/workflow.py:330-378]().
- Live preview and animation frame generation [ai_diffusion/ui/custom_workflow.py:484-522]().
- Output handling for images, text, and job metadata [ai_diffusion/ui/custom_workflow.py:621-671]().
- Selection and mask processing for inpainting workflows [ai_diffusion/ui/custom_workflow.py:576-598]().

Sources: [ai_diffusion/ui/custom_workflow.py:380-694](), [ai_diffusion/model/custom_workflow.py:30-42]()

## CustomWorkspace Overview

The `CustomWorkspace` class (defined in `ai_diffusion/model/custom_workflow.py`) is the central coordinator for custom workflow execution. It manages workflow state, parameter values, generation modes, and result handling. It acts as the bridge between UI-level parameters and the low-level `WorkflowInput` required by the `Client`.

### System Mapping: Code Entity to Functional Space

Tying system concepts to the specific code implementation:

```mermaid
graph TB
    subgraph "Code Entity Space: CustomWorkspace State"
        CW["CustomWorkspace [ai_diffusion/model/custom_workflow.py]"]
        WF["_workflow: CustomWorkflow"]
        Graph["_graph: ComfyWorkflow"]
        Metadata["_metadata: list[CustomParam]"]
        Params["params: dict[str, Any]"]
        LastInput["_last_input: WorkflowInput"]
    end
    
    subgraph "External Orchestrators"
        WFC["WorkflowCollection [ai_diffusion/model/custom_workflow.py]"]
        Generator["ImageGenerator (Callable)"]
        Jobs["JobQueue [ai_diffusion/model/jobs.py]"]
    end
    
    subgraph "Natural Language: Execution Modes"
        ModeEnum["CustomGenerationMode [ai_diffusion/model/custom_workflow.py]"]
        Regular["regular"]
        Live["live"]
        Animation["animation"]
        
        ModeEnum --> Regular
        ModeEnum --> Live
        ModeEnum --> Animation
    end
    
    CW --> WF
    CW --> Graph
    CW --> Metadata
    CW --> Params
    CW --> LastInput
    
    WFC --> CW
    Generator --> CW
    Jobs --> CW
    
    CW --> ModeEnum
    
    subgraph "Key Logic Units"
        CollectParams["collect_parameters()"]
        PrepareMask["prepare_mask()"]
        Generate["generate()"]
        ToggleLive["toggle_live()"]
        HandleOutput["handle_output()"]
    end
    
    CW --> CollectParams
    CW --> PrepareMask
    CW --> Generate
    CW --> ToggleLive
    CW --> HandleOutput
```

**CustomWorkspace Key Responsibilities**

| Responsibility | Method/Property | Description |
|---------------|----------------|-------------|
| Workflow Selection | `workflow_id`, `_set_workflow_id()` | Tracks active workflow from the `WorkflowCollection` [ai_diffusion/model/custom_workflow.py:423-456](). |
| Parameter Management | `params`, `collect_parameters()` | Stores and collects parameter values from the document [ai_diffusion/model/custom_workflow.py:523-574](). |
| Execution Control | `generate()`, `toggle_live()` | Triggers generation and manages live preview state [ai_diffusion/model/custom_workflow.py:484-522](). |
| Mode Management | `mode`, `CustomGenerationMode` | Switches between regular, live, and animation modes [ai_diffusion/model/custom_workflow.py:403-413](). |
| Result Handling | `handle_output()`, `_handle_job_finished()` | Processes text outputs and job completion events [ai_diffusion/model/custom_workflow.py:621-671](). |
| Live Preview Loop | `_continue_generating()` | Manages continuous generation loop for live mode [ai_diffusion/model/custom_workflow.py:494-522](). |

Sources: [ai_diffusion/model/custom_workflow.py:380-421](), [ai_diffusion/model/custom_workflow.py:484-522](), [ai_diffusion/model/custom_workflow.py:621-671]()

## Parameter Collection Process

The `collect_parameters()` method gathers all parameter values needed for workflow execution. It resolves abstract layer references (UUIDs) and style configurations into concrete `Image`, `Mask`, or `CustomStyleInput` objects.

```mermaid
sequenceDiagram
    participant Generator as ImageGenerator
    participant CW as CustomWorkspace
    participant LM as LayerManager [ai_diffusion/layer.py]
    participant Models as ClientModels [ai_diffusion/backend/client.py]
    participant Styles as Styles [ai_diffusion/style.py]
    
    Generator->>CW: collect_parameters(layers, bounds, models, is_live, is_animation)
    
    loop For each CustomParam in _metadata
        CW->>CW: Get raw value from params dict
        
        alt ParamKind.image_layer
            CW->>LM: Find layer by UUID
            alt is_animation is True
                CW->>LM: layer.get_pixel_frames(bounds)
                LM-->>CW: ImageCollection
            else Regular mode
                CW->>LM: layer.get_pixels(bounds)
                LM-->>CW: Image
            end
        else ParamKind.mask_layer
            CW->>LM: Find layer by UUID
            alt is_animation is True
                CW->>LM: layer.get_mask_frames(bounds)
                LM-->>CW: ImageCollection
            else Regular mode
                CW->>LM: layer.get_mask(bounds)
                LM-->>CW: Mask
            end
        else ParamKind.style
            CW->>Styles: Find Style by name
            CW->>Models: style.get_models(checkpoints)
            CW->>CW: sampling_from_style(style, 1.0, use_live_sampling)
            CW->>CW: Create CustomStyleInput [ai_diffusion/backend/api.py]
        else Simple types (int, float, bool, str)
            Note over CW: Use raw value directly
        end
    end
    
    CW-->>Generator: Complete params dict for expand_custom()
```

**Parameter Type Resolution**

| ParamKind | Resolution Process | Output Type | Animation Support |
|-----------|-------------------|-------------|-------------------|
| `image_layer` | Find layer by UUID → `get_pixels()` or `get_pixel_frames()` | `Image` or `ImageCollection` | ✓ |
| `mask_layer` | Find layer by UUID → `get_mask()` or `get_mask_frames()` | `Image` (mask) or `ImageCollection` | ✓ |
| `style` | Find style → resolve models → create sampling config | `CustomStyleInput` | Live sampling configurable |
| `number_int`, `number_float` | Direct value | `int` or `float` | N/A |
| `toggle` | Direct value | `bool` | N/A |
| `text`, `prompt_positive`, `prompt_negative` | Direct value | `str` | N/A |
| `choice` | Direct value | `str` | N/A |

Sources: [ai_diffusion/model/custom_workflow.py:523-574](), [ai_diffusion/model/custom_workflow.py:330-378](), [tests/test_custom_workflow.py:475-582]()

## Workflow Execution Flow

The execution pipeline bridges user interaction in the UI with the `ComfyWorkflow` expansion logic.

```mermaid
flowchart TB
    subgraph "Natural Language: User Intent"
        UserGenerate["User clicks Generate"]
        UserLive["User toggles Live"]
    end
    
    subgraph "Code Entity: CustomWorkspace [ai_diffusion/model/custom_workflow.py]"
        Generate["generate()"]
        ToggleLive["toggle_live()"]
        Generator["ImageGenerator (Callable)"]
    end
    
    subgraph "Code Entity: Model [ai_diffusion/model/model.py]"
        PrepWorkflow["Model._prepare_workflow()"]
        CollectParams["CustomWorkspace.collect_parameters()"]
        PrepareMask["CustomWorkspace.prepare_mask()"]
    end
    
    subgraph "Code Entity: ComfyWorkflow [ai_diffusion/backend/comfy_workflow.py]"
        ExpandCustom["workflow.expand_custom()"]
        LoadParams["Load parameter values"]
        ReplaceNodes["Replace ETN_* nodes"]
        LoadImages["Create ETN_LoadImageCache nodes"]
    end
    
    subgraph "Code Entity: Client [ai_diffusion/backend/client.py]"
        CreateInput["Create CustomWorkflowInput [ai_diffusion/backend/api.py]"]
        Enqueue["client.enqueue()"]
    end
    
    UserGenerate --> Generate
    UserLive --> ToggleLive
    
    Generate --> Generator
    ToggleLive --> Generator
    
    Generator --> PrepWorkflow
    PrepWorkflow --> CollectParams
    PrepWorkflow --> PrepareMask
    
    CollectParams --> ExpandCustom
    PrepareMask --> ExpandCustom
    
    ExpandCustom --> LoadParams
    LoadParams --> ReplaceNodes
    ReplaceNodes --> LoadImages
    
    LoadImages --> CreateInput
    CreateInput --> Enqueue
    
    ToggleLive -.live mode.-> ContinueGen["_continue_generating()"]
    ContinueGen -.loop.-> Generator
```

**Workflow Expansion Process**

The `workflow.expand_custom()` function (called via `Model`) transforms the abstract graph into a concrete one by replacing `ETN_*` nodes with specific backend implementations [ai_diffusion/backend/workflow.py:330-378]():

| Special Node Type | Replacement Logic |
|------------------|-------------------|
| `ETN_KritaCanvas` | Replaced with `ETN_LoadImageCache` using the main canvas image ID. |
| `ETN_KritaSelection` | Replaced with `ETN_LoadImageCache` using the current selection mask ID. |
| `ETN_KritaImageLayer` | Replaced with `ETN_LoadImageCache` using the specified layer's image ID. |
| `ETN_KritaStyle` | Expanded into `CheckpointLoaderSimple`, text prompts, and sampling nodes. |
| `ETN_Parameter` | Replaced with a literal node (e.g., `INTConstant`) containing the user value. |

Sources: [ai_diffusion/model/custom_workflow.py:523-574](), [tests/test_custom_workflow.py:475-582](), [tests/test_custom_workflow.py:584-636]()

## Live Preview and Animation

The `CustomWorkspace` manages state for continuous generation.

**Live Preview Loop Implementation**
The `_continue_generating()` method [ai_diffusion/model/custom_workflow.py:494-522]() implements the live preview loop:
1. **Poll Input**: Call `ImageGenerator` with previous `WorkflowInput`.
2. **Check Result**:
   - `None`: No changes detected → sleep for `_live_poll_rate` (0.1s) → repeat.
   - `False`: Abort signal → exit live mode.
   - `WorkflowInput`: New input detected → job scheduled via `JobQueue`.
3. **Handle Result**: When the job finishes, `_handle_job_finished()` is triggered to update the preview.

**Animation Mode**
Animation mode [ai_diffusion/model/custom_workflow.py:407]() triggers different collection logic:
- Uses `get_pixel_frames()` and `get_mask_frames()` to collect frame sequences [ai_diffusion/model/custom_workflow.py:541]().
- Passes `ImageCollection` objects to the expansion logic.
- The backend processes frames as a batch, and the result is marked as `JobKind.animation` [ai_diffusion/model/jobs.py:20]().

Sources: [ai_diffusion/model/custom_workflow.py:487-522](), [ai_diffusion/model/custom_workflow.py:640-671](), [tests/test_custom_workflow.py:584-636]()

## Output Handling

Custom workflows produce images, text, and metadata via `ClientMessage` events.

```mermaid
graph TB
    subgraph "Backend Output"
        TextOut["TextOutput [ai_diffusion/backend/client.py]"]
        JobInfoOut["JobInfoOutput [ai_diffusion/backend/client.py]"]
        ImageOut["Image Results"]
    end
    
    subgraph "CustomWorkspace Orchestration"
        HandleOutput["handle_output(job, output) [ai_diffusion/model/custom_workflow.py:621]"]
        HandleFinished["_handle_job_finished(job) [ai_diffusion/model/custom_workflow.py:648]"]
    end
    
    subgraph "UI Update"
        OutputsChanged["outputs_changed signal"]
        TextWidget["WorkflowOutputsWidget [ai_diffusion/ui/custom_workflow.py]"]
    end
    
    TextOut --> HandleOutput
    JobInfoOut --> HandleOutput
    HandleOutput --> OutputsChanged
    OutputsChanged --> TextWidget
    
    ImageOut --> HandleFinished
    HandleFinished --> History["HistoryWidget"]
```

**JobInfoOutput Configuration**
Workflows can configure the plugin's behavior dynamically using `JobInfoOutput` [ai_diffusion/backend/client.py:25]():

| Field | Effect | Description |
|-------|--------|-------------|
| `name` | Sets `job.params.name` | Overrides the display name in the history list. |
| `batch_mode` | Sets `job.kind` | `images`, `animation`, or `layers` (determines how results are split). |
| `resize_canvas` | Sets `job.params.resize_canvas` | If true, Krita canvas expands to fit the result. |
| `offset` | Modifies `job.params.bounds` | Adjusts where the image is placed relative to the selection. |

Sources: [ai_diffusion/model/custom_workflow.py:621-646](), [ai_diffusion/backend/client.py:25](), [tests/test_custom_workflow.py:396-466]()

## Selection and Mask Processing

The `prepare_mask()` method [ai_diffusion/model/custom_workflow.py:576-598]() handles inpaint context modes:

- **entire_image**: Uses full canvas bounds; mask is relative to the whole canvas.
- **automatic**: Calculates bounds from `mask.bounds` plus padding, clamped to canvas.
- **mask_bounds**: Uses the user's explicit selection bounds plus padding.

The calculated bounds are aligned to 8-pixel boundaries for backend compatibility. The mask itself is adjusted to be relative to the final result bounds before being sent to the server.

Sources: [ai_diffusion/model/custom_workflow.py:576-598](), [ai_diffusion/backend/api.py:24](), [tests/test_custom_workflow.py:638-686]()

---

# Page: Parameter System and UI Generation

# Parameter System and UI Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/persistence.py](ai_diffusion/persistence.py)
- [ai_diffusion/ui/custom_workflow.py](ai_diffusion/ui/custom_workflow.py)
- [ai_diffusion/ui/diffusion.py](ai_diffusion/ui/diffusion.py)
- [tests/test_custom_workflow.py](tests/test_custom_workflow.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_persistence.py](tests/test_persistence.py)

</details>



This document describes the parameter system that enables dynamic UI generation for custom workflows. When users import ComfyUI workflow graphs, the plugin automatically extracts parameter definitions and creates appropriate UI widgets, allowing workflows to be executed with user-configurable inputs.

For information about custom workflow loading and architecture, see [Custom Workflow Architecture](#11.1). For details on workflow execution, see [Custom Workflow Execution](#11.2).

## Purpose and Scope

The parameter system serves two primary functions:

1.  **Parameter Extraction**: Scanning ComfyUI workflow graphs to identify special parameter nodes (`ETN_Parameter`, `ETN_KritaStyle`, `ETN_KritaImageLayer`, `ETN_KritaMaskLayer`) and extracting their metadata.
2.  **Dynamic UI Generation**: Creating appropriate Qt widgets based on parameter types, with proper value binding, validation, and grouping.

This system enables users to work with custom workflows without manually coding UI for each workflow's parameters.

---

## Parameter Type System

The parameter system defines a fixed set of parameter kinds that map to specific UI widgets and data types.

### ParamKind Enumeration

The `ParamKind` enum defines all supported parameter types:

| ParamKind | Purpose | Data Type | Widget Class |
| :--- | :--- | :--- | :--- |
| `image_layer` | Reference to a Krita image layer | `QUuid` (layer ID) | `LayerSelect` |
| `mask_layer` | Reference to a Krita mask layer | `QUuid` (layer ID) | `LayerSelect` |
| `number_int` | Integer value with range | `int` | `IntParamWidget` |
| `number_float` | Floating-point value with range | `float` | `FloatParamWidget` |
| `toggle` | Boolean on/off switch | `bool` | `BoolParamWidget` |
| `text` | Single-line text input | `str` | `TextParamWidget` |
| `prompt_positive` | Multi-line positive prompt | `str` | `PromptParamWidget` |
| `prompt_negative` | Multi-line negative prompt | `str` | `PromptParamWidget` |
| `choice` | Selection from dropdown | `str` | `ChoiceParamWidget` |
| `style` | Style preset selection | `str` (style filename) | `StyleParamWidget` |

**Sources**: [ai_diffusion/model/custom_workflow.py:255-266]()

### CustomParam Structure

Each parameter is represented by a `CustomParam` NamedTuple with the following fields:

```python
class CustomParam(NamedTuple):
    kind: ParamKind                    # Parameter type
    name: str                          # Full name (may include group prefix)
    default: Any | None = None         # Default value
    min: int | float | None = None     # Minimum (for numeric types)
    max: int | float | None = None     # Maximum (for numeric types)
    choices: list[str] | None = None   # Options (for choice type)
```

The `CustomParam` class provides helper properties for UI organization:

*   `display_name` - Extracts the display name from the full name (after the last `/`).
*   `group` - Extracts the group name (before the last `/`).

**Sources**: [ai_diffusion/model/custom_workflow.py:268-310]()

### Parameter Naming and Grouping

Parameters support hierarchical organization through naming conventions:

*   **Simple names**: `"MyParameter"` - Displayed as-is, no grouping.
*   **Grouped names**: `"GroupName/MyParameter"` - Creates a collapsible group.
*   **Ordered parameters**: `"3. MyParameter"` - Number prefix controls display order.
*   **Combined**: `"2. InputSettings/5. Width"` - Grouped and ordered.

The `CustomParam.__lt__` method implements custom sorting that respects numeric ordering prefixes while maintaining group hierarchy.

**Sources**: [ai_diffusion/model/custom_workflow.py:286-310](), [tests/test_custom_workflow.py:336-356]()

---

## Parameter Extraction from Workflows

When a custom workflow is loaded, the `workflow_parameters` function scans the ComfyUI graph to identify and extract parameter definitions.

### Parameter Extraction Flow

Title: "Workflow Parameter Introspection"
```mermaid
flowchart TD
    WF["ComfyWorkflow<br/>(imported graph)"]
    Scan["workflow_parameters(w)"]
    
    WF --> Scan
    
    Scan --> CheckNode{"Node Type?"}
    
    CheckNode -->|"ETN_KritaStyle"| StyleNode["Extract style parameter<br/>name, sampler_preset"]
    CheckNode -->|"ETN_KritaImageLayer"| ImageNode["Extract image layer parameter<br/>name"]
    CheckNode -->|"ETN_KritaMaskLayer"| MaskNode["Extract mask layer parameter<br/>name"]
    CheckNode -->|"ETN_Parameter"| ParamNode["Check 'type' input"]
    CheckNode -->|"Other"| Skip["Skip"]
    
    ParamNode --> ParamType{"Parameter Type?"}
    
    ParamType -->|"number (integer)"| IntParam["Create CustomParam<br/>kind=number_int<br/>extract min, max, default"]
    ParamType -->|"number"| FloatParam["Create CustomParam<br/>kind=number_float<br/>extract min, max, default"]
    ParamType -->|"toggle"| ToggleParam["Create CustomParam<br/>kind=toggle<br/>extract default"]
    ParamType -->|"text"| TextParam["Create CustomParam<br/>kind=text<br/>extract default"]
    ParamType -->|"prompt (positive)"| PosPrompt["Create CustomParam<br/>kind=prompt_positive<br/>extract default"]
    ParamType -->|"prompt (negative)"| NegPrompt["Create CustomParam<br/>kind=prompt_negative<br/>extract default"]
    ParamType -->|"choice"| ChoiceParam["Create CustomParam<br/>kind=choice<br/>call _get_choices()"]
    ParamType -->|"unknown"| WarnParam["Log warning<br/>skip parameter"]
    
    StyleNode --> Yield["yield CustomParam"]
    ImageNode --> Yield
    MaskNode --> Yield
    IntParam --> Yield
    FloatParam --> Yield
    ToggleParam --> Yield
    TextParam --> Yield
    PosPrompt --> Yield
    NegPrompt --> Yield
    ChoiceParam --> Yield
    
    Yield --> List["List[CustomParam]<br/>(generator output)"]
```

**Sources**: [ai_diffusion/model/custom_workflow.py:312-362]()

### workflow_parameters Function

The `workflow_parameters` function is a generator that yields `CustomParam` instances by inspecting `ComfyNode` instances within a `ComfyWorkflow`.

**Sources**: [ai_diffusion/model/custom_workflow.py:312-362]()

### Choice Parameter Resolution

For `choice` parameters, the system attempts to resolve available options by examining connected nodes via `_get_choices`:

```python
def _get_choices(w: ComfyWorkflow, node: ComfyNode):
    connected, input_name = next(w.find_connected(node.output()), (None, ""))
    if connected and (options := w.node_defs.options(connected.type, input_name)):
        return options
    return None
```

**Sources**: [ai_diffusion/model/custom_workflow.py:364-368]()

### CustomWorkspace Integration

The `CustomWorkspace` class maintains the current workflow's parameter metadata and reactive state:

```python
class CustomWorkspace(QObject, ObservableProperties):
    params = Property({}, persist=True)  # Current parameter values
```

When a workflow changes, the metadata is re-extracted and parameter values are coerced to match the new parameter types via `_coerce`.

**Sources**: [ai_diffusion/model/custom_workflow.py:431-439](), [ai_diffusion/model/custom_workflow.py:476-483]()

---

## Dynamic UI Widget Generation

The UI generation system creates appropriate Qt widgets for each parameter type, handling value binding, validation, and user interaction.

### Widget Type Mapping

Title: "ParamKind to Widget Mapping"
```mermaid
graph LR
    subgraph "Parameter Types"
        PK_img["ParamKind.image_layer"]
        PK_mask["ParamKind.mask_layer"]
        PK_int["ParamKind.number_int"]
        PK_float["ParamKind.number_float"]
        PK_toggle["ParamKind.toggle"]
        PK_text["ParamKind.text"]
        PK_pos["ParamKind.prompt_positive"]
        PK_neg["ParamKind.prompt_negative"]
        PK_choice["ParamKind.choice"]
        PK_style["ParamKind.style"]
    end
    
    subgraph "Widget Classes"
        LayerSelect["LayerSelect<br/>(QComboBox)"]
        IntWidget["IntParamWidget<br/>(QSpinBox + QSlider)"]
        FloatWidget["FloatParamWidget<br/>(QDoubleSpinBox + QSlider)"]
        BoolWidget["BoolParamWidget<br/>(SwitchWidget + QLabel)"]
        TextWidget["TextParamWidget<br/>(QLineEdit)"]
        PromptWidget["PromptParamWidget<br/>(TextPromptWidget)"]
        ChoiceWidget["ChoiceParamWidget<br/>(QComboBox)"]
        StyleWidget["StyleParamWidget<br/>(StyleSelectWidget)"]
    end
    
    PK_img --> LayerSelect
    PK_mask --> LayerSelect
    PK_int --> IntWidget
    PK_float --> FloatWidget
    PK_toggle --> BoolWidget
    PK_text --> TextWidget
    PK_pos --> PromptWidget
    PK_neg --> PromptWidget
    PK_choice --> ChoiceWidget
    PK_style --> StyleWidget
```

**Sources**: [ai_diffusion/ui/custom_workflow.py:426-449]()

### Numeric Parameter Widgets

Numeric widgets (`IntParamWidget` and `FloatParamWidget`) provide both slider and spinbox controls. They use `SignalBlocker` to prevent feedback loops when synchronizing the two components.

**Sources**: [ai_diffusion/ui/custom_workflow.py:112-243](), [ai_diffusion/ui/theme.py:221-228]()

### Layer Selection Widget

`LayerSelect` is a `QComboBox` that displays Krita layers filtered by type. It connects to `self._model.layers.changed` to ensure the UI stays in sync with the Krita document structure.

**Sources**: [ai_diffusion/ui/custom_workflow.py:59-109]()

### Prompt Parameter Widget

`PromptParamWidget` extends `TextPromptWidget` with custom styling and resizable height. It supports positive and negative prompt syntax highlighting.

**Sources**: [ai_diffusion/ui/custom_workflow.py:307-357]()

---

## WorkflowParamsWidget: The UI Container

`WorkflowParamsWidget` is the main container that generates and manages all parameter widgets for a workflow.

### UI Generation Process

Title: "Dynamic UI Generation Sequence"
```mermaid
sequenceDiagram
    participant WF as CustomWorkspace
    participant CPW as CustomWorkflowWidget
    participant WPW as WorkflowParamsWidget
    participant Widgets as Parameter Widgets
    
    WF->>WF: _update_workflow()
    WF->>WF: _metadata = list(workflow_parameters(graph))
    WF->>WF: graph_changed.emit()
    
    CPW->>CPW: _update_current_workflow()
    CPW->>WPW: new WorkflowParamsWidget(metadata)
    
    WPW->>WPW: sorted_params = sorted(metadata)
    
    loop For each parameter
        WPW->>WPW: Detect group change?
        alt New group
            WPW->>WPW: Create GroupHeader
            WPW->>WPW: Add to layout
        end
        WPW->>Widgets: widget = _create_param_widget(param)
        WPW->>WPW: Add label and widget to grid
        Widgets->>WPW: Connect value_changed signal
    end
    
    WPW->>CPW: Return complete widget
    CPW->>CPW: Add to scroll area
```

**Sources**: [ai_diffusion/ui/custom_workflow.py:490-555](), [ai_diffusion/ui/custom_workflow.py:869-914]()

### Grid Layout Structure

Parameters are arranged in a `QGridLayout`. The widget uses `ExpanderButton` for group headers, allowing users to collapse sections of the parameter UI.

**Sources**: [ai_diffusion/ui/custom_workflow.py:499-528](), [ai_diffusion/ui/settings_widgets.py:40-59]()

### GroupHeader Component

Each parameter group gets a `GroupHeader` widget with an expander button and a reset button to restore all parameters in the group to defaults.

**Sources**: [ai_diffusion/ui/custom_workflow.py:452-488]()

---

## Parameter Value Coercion and Binding

The system handles type coercion and value persistence across workflow changes using `ObservableProperties`.

### Coercion Functions

When a workflow changes or parameters are loaded, values must be coerced to match the new parameter types using `_coerce_with_fallback`.

**Sources**: [ai_diffusion/model/custom_workflow.py:678-693]()

### Data Binding to CustomWorkspace

The `CustomWorkflowWidget` binds parameter values to the workspace model using the `bind` utility.

**Sources**: [ai_diffusion/ui/custom_workflow.py:879-883](), [ai_diffusion/ui/custom_workflow.py:916-917](), [ai_diffusion/model/properties.py:102-115]()

---

## Complete Parameter Flow

### Parameter Value Transformation

Title: "Parameter Data Flow (UI to Backend)"
```mermaid
flowchart LR
    subgraph "UI Values"
        UI_layer["Layer ID<br/>(QUuid string)"]
        UI_style["Style filename<br/>(string)"]
        UI_numeric["Numeric value<br/>(int/float)"]
        UI_text["Text value<br/>(string)"]
    end
    
    subgraph "collect_parameters"
        Transform["Transform<br/>by ParamKind"]
    end
    
    subgraph "Execution Values"
        Exec_layer["Image or ImageCollection<br/>(pixel data)"]
        Exec_style["CustomStyleInput<br/>(models, sampling, prompts)"]
        Exec_numeric["Pass through<br/>(int/float)"]
        Exec_text["Pass through<br/>(string)"]
    end
    
    UI_layer --> Transform
    UI_style --> Transform
    UI_numeric --> Transform
    UI_text --> Transform
    
    Transform --> Exec_layer
    Transform --> Exec_style
    Transform --> Exec_numeric
    Transform --> Exec_text
    
    Exec_layer --> Workflow["CustomWorkflowInput<br/>sent to backend"]
    Exec_style --> Workflow
    Exec_numeric --> Workflow
    Exec_text --> Workflow
```

**Sources**: [ai_diffusion/model/custom_workflow.py:523-574]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [ai_diffusion/presets/models.json](ai_diffusion/presets/models.json)
- [ai_diffusion/styles/flux2-klein.json](ai_diffusion/styles/flux2-klein.json)
- [scripts/docker.py](scripts/docker.py)
- [scripts/docker/Dockerfile](scripts/docker/Dockerfile)
- [scripts/docker/nginx/README.md](scripts/docker/nginx/README.md)
- [scripts/docker/requirements.in](scripts/docker/requirements.in)
- [scripts/docker/requirements.txt](scripts/docker/requirements.txt)
- [scripts/download_models.py](scripts/download_models.py)
- [scripts/file_server.py](scripts/file_server.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/images/adobe_stock.jpg](tests/images/adobe_stock.jpg)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_client.py](tests/test_client.py)
- [tests/test_image_transfer.py](tests/test_image_transfer.py)
- [tests/test_server.py](tests/test_server.py)
- [tests/test_service.py](tests/test_service.py)
- [tests/test_updates.py](tests/test_updates.py)

</details>



This document covers the infrastructure for developing, testing, building, and deploying the Krita AI Diffusion plugin. It describes the development environment setup, testing frameworks, Docker image construction for cloud deployment, and the package build and publishing workflow.

For detailed information on specific subsystems:
- Testing infrastructure and utilities: see [Testing Infrastructure](#12.1)
- Cloud service integration testing: see [Cloud Service Testing](#12.2)
- Docker image construction: see [Docker Deployment](#12.3)
- Build scripts and packaging: see [Build and Packaging](#12.4)

## Development Environment

### Project Structure

The project uses a flat directory structure with the plugin code in `ai_diffusion/` and supporting scripts in `scripts/`. Key configuration files define the development workflow:

| File | Purpose |
|------|---------|
| `pyproject.toml` | Python project configuration, tool settings (ruff, pyright, pytest) |
| `requirements.txt` | Development and testing dependencies |
| `.gitignore` | Build artifacts, test outputs, local configuration |
| `scripts/docker/` | Dockerfile and deployment scripts |

**Development Installation**

The recommended setup uses symlinks to enable live development without reinstallation. The plugin uses `debugpy` to enable visual debugging through VSCode's debugger attachment.

Sources: [.gitignore:1-28](), [scripts/docker.py:18-22]()

### Development Dependencies

```mermaid
graph TB
    subgraph "Development Tools"
        Ruff["ruff<br/>(linting & formatting)"]
        Pyright["pyright<br/>(type checking)"]
        UV["uv<br/>(fast pip replacement)"]
    end
    
    subgraph "Testing Infrastructure"
        Pytest["pytest"]
        Aiohttp["aiohttp<br/>(HTTP client)"]
        Anyio["anyio"]
        PyQt5["PyQt5<br/>(UI testing)"]
    end
    
    subgraph "Build & Deploy"
        Requests["requests"]
        Tqdm["tqdm"]
        NvidiaCuda["nvidia/cuda Docker Base"]
    end
    
    subgraph "Cloud Testing"
        Psutil["psutil"]
        AiohttpSrv["aiohttp.web<br/>(File Server)"]
    end
    
    Pytest --> Aiohttp
    Pytest --> PyQt5
    UV --> Pytest
    UV --> Pyright
    UV --> Ruff
    NvidiaCuda --> Dockerfile["scripts/docker/Dockerfile"]
```

Sources: [scripts/docker/requirements.txt:1-280](), [scripts/docker/Dockerfile:1-41](), [tests/conftest.py:1-20]()

## Testing Overview

### Test Organization

The test suite is built on `pytest` and utilizes a custom `QtTestApp` to bridge the `asyncio` event loop with the Qt event loop required by the Krita/PyQt5 environment.

```mermaid
graph TD
    subgraph "Test Execution Engine"
        QtApp["QtTestApp (conftest.py)"]
        EventLoop["ai_diffusion.eventloop"]
        Pytest["pytest"]
    end

    subgraph "Test Suites"
        ServerTests["test_server.py<br/>(Installation & Upgrades)"]
        ClientTests["test_client.py<br/>(ComfyUI Interaction)"]
        ServiceTests["test_service.py<br/>(Cloud Workflows)"]
        ApiTests["test_api.py<br/>(Data Structures)"]
    end

    subgraph "Mock Infrastructure"
        FileServer["file_server.py<br/>(Local Model Mirror)"]
        KritaMock["reset_krita_state fixture"]
    end

    Pytest --> QtApp
    QtApp --> EventLoop
    ServerTests --> FileServer
    ClientTests --> QtApp
    ServiceTests --> QtApp
```

**Test Execution**

Test installation and upgrade flow (requires `--test-install` flag):
```bash
python -m pytest tests/test_server.py -vs --test-install
```
[tests/test_server.py:74-75]()

Basic test run for CI:
```bash
python -m pytest tests -vs --ci
```
[.github/workflows/test.yml:70-70]()

Sources: [tests/conftest.py:61-89](), [tests/test_server.py:65-76](), [tests/test_client.py:32-45]()

### Local Model Mirroring

To speed up tests and avoid hitting external APIs (HuggingFace/Civitai), the project includes `scripts/file_server.py`. This script serves model files from a local `scripts/downloads` directory, intercepting requests via a `HOSTMAP` mechanism.

Sources: [scripts/file_server.py:1-48](), [tests/conftest.py:128-140]()

## Deployment and Infrastructure

### Docker Deployment

The plugin supports containerized deployment of the ComfyUI backend. The `scripts/docker.py` utility prepares the environment by downloading ComfyUI and required custom nodes (e.g., `comfyui-tooling-nodes`, `ComfyUI-Manager`) before building the image.

**Docker Preparation Workflow:**
1. **Download Repositories**: Fetches ComfyUI and custom nodes specified in `resources.py`. [scripts/docker.py:55-63]()
2. **Compile Dependencies**: Uses `uv pip compile` to generate a locked `requirements.txt` for the Linux/X86 environment. [scripts/docker.py:65-87]()
3. **Build Image**: The `Dockerfile` uses a two-stage build starting from `nvidia/cuda:13.0.3-base-ubuntu24.04`. [scripts/docker/Dockerfile:1-53]()

Sources: [scripts/docker.py:1-133](), [scripts/docker/Dockerfile:1-93]()

### Resource Management

The plugin manages a wide array of AI models (Checkpoints, ControlNets, LoRAs) defined in `ai_diffusion/presets/models.json`. Each resource includes SHA256 hashes for verification during installation and deployment.

| Resource Category | Example ID | Source File |
|-------------------|------------|-------------|
| Required Models | `upscaler-default-all` | [ai_diffusion/presets/models.json:22-31]() |
| ControlNet | `controlnet-inpaint-sd15` | [ai_diffusion/presets/models.json:57-66]() |
| IP-Adapter | `ip_adapter-reference-sdxl` | [ai_diffusion/presets/models.json:90-99]() |
| Text Encoders | `text_encoder-t5-flux` | [ai_diffusion/presets/models.json:174-183]() |

Sources: [ai_diffusion/presets/models.json:1-200](), [scripts/download_models.py:27-37]()

### Continuous Integration (CI)

The project uses GitHub Actions to ensure code quality and functional integrity across Windows, macOS, and Linux.

**CI Pipeline Steps:**
- **Lint & Typecheck**: Runs `ruff` for formatting/linting and `pyright` for type checking. [.github/workflows/test.yml:20-29]()
- **Model Caching**: Caches downloaded models to minimize test duration. [.github/workflows/test.yml:60-64]()
- **Installer Testing**: Validates the `Server.install()` logic using the minimal model set. [.github/workflows/test.yml:67-68]()

Sources: [.github/workflows/test.yml:1-72]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [AGENTS.md](AGENTS.md)
- [ai_diffusion/layer.py](ai_diffusion/layer.py)
- [scripts/design.py](scripts/design.py)
- [scripts/file_server.py](scripts/file_server.py)
- [scripts/typeshed/krita.pyi](scripts/typeshed/krita.pyi)
- [tests/conftest.py](tests/conftest.py)
- [tests/mock/krita.py](tests/mock/krita.py)
- [tests/pytest.ini](tests/pytest.ini)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_client.py](tests/test_client.py)
- [tests/test_document.py](tests/test_document.py)
- [tests/test_image_transfer.py](tests/test_image_transfer.py)
- [tests/test_layer.py](tests/test_layer.py)
- [tests/test_server.py](tests/test_server.py)
- [tests/test_service.py](tests/test_service.py)
- [tests/test_updates.py](tests/test_updates.py)

</details>



This document describes the testing infrastructure for the Krita AI Diffusion plugin, including pytest configuration, test fixtures, utilities for event loop integration, image management, and the mock Krita environment.

## Overview

The testing infrastructure provides:
- **pytest framework** with custom configuration and markers for CI, cloud, and installation testing [tests/conftest.py:34-39]().
- **QtTestApp** - Integration between `asyncio` coroutines and the Qt event loop [tests/conftest.py:61-89]().
- **Mock Krita Environment** - A Python-based mock of the `krita` module to run tests outside the application [tests/mock/krita.py:1-13]().
- **CloudService fixture** - Managed coordinator and worker processes for cloud testing [tests/conftest.py:145-213]().
- **Local file server** - A mock HTTP server for intercepting downloads during installation testing [scripts/file_server.py:1-5]().
- **Image management** - R2 asset management for test data [tests/test_image_transfer.py:8-10]().

**Sources:** [tests/conftest.py:1-40](), [tests/mock/krita.py:1-13](), [scripts/file_server.py:1-5]()

## Mock Krita Environment

Since the plugin relies heavily on the `krita` module (which is only available inside the Krita application), a comprehensive mock is provided for standalone testing.

### Mock Node and Document
The mock implementation simulates the hierarchical structure of a Krita document:
- **`Node`**: Mocks `krita.Node`, providing storage for pixel data in `bytearray` format and handling parent/child relationships [tests/mock/krita.py:186-213]().
- **`Document`**: Mocks `krita.Document`, managing the root node, dimensions, and annotations (used for persistence) [tests/mock/krita.py:339-365]().
- **Pixel Operations**: `getPixelData` and `setPixelData` simulate Krita's memory layout using `QByteArray` [tests/mock/krita.py:284-315]().

### UI and Action Mocking
Classes like `Action`, `View`, and `Window` provide stubs for the Krita UI API, allowing the plugin's UI code to be instantiated and tested in isolation [tests/mock/krita.py:21-97]().

**Sources:** [tests/mock/krita.py:21-97](), [tests/mock/krita.py:186-315](), [tests/mock/krita.py:339-365]()

## QtTestApp: Event Loop Integration

Krita's Python environment uses a Qt event loop. The `QtTestApp` utility bridges `asyncio` with `QCoreApplication` to allow testing of asynchronous workflows.

Title: Qt-Asyncio Integration Flow
```mermaid
graph TB
    subgraph "Test Runner"
        TestFunc["@qtapp async test_func()"]
    end
    
    subgraph "QtTestApp [tests/conftest.py]"
        QApp["QCoreApplication.instance()"]
        Run["run(coro)"]
        ProcessEvents["_qt_app.processEvents()"]
    end
    
    subgraph "Event Loop [ai_diffusion/eventloop.py]"
        ELRun["eventloop.run(coro)"]
    end
    
    TestFunc --> Run
    Run --> ELRun
    ELRun --> Task["asyncio.Task"]
    
    Task -. "while not task.done()" .-> ProcessEvents
    ProcessEvents -. "Yields to" .-> QtLoop["Qt Event Loop"]
    
    Task -- "task.result()" --> Run
    Run --> TestFunc
```

The `qtapp` decorator [tests/conftest.py:89]() wraps async test functions, executing them via `QtTestApp.run` which calls `_qt_app.processEvents()` in a loop until the task is complete [tests/conftest.py:62-66]().

**Sources:** [tests/conftest.py:61-89](), [ai_diffusion/eventloop.py:11-18]()

## Test Fixtures and Session Management

### Application State
- **`reset_krita_state`**: An `autouse` fixture that clears the `Krita` singleton and `KritaDocument` instances between tests to ensure isolation [tests/conftest.py:98-104]().
- **`clear_appdata`**: Removes the local test `.appdata` directory to reset plugin settings and cached data [tests/conftest.py:106-114]().

### Local Resource Interception
The `local_download_server` fixture starts `scripts/file_server.py` as a subprocess [tests/conftest.py:127-135](). It redirects network requests by modifying `network.HOSTMAP` to `network.HOSTMAP_LOCAL`, forcing the plugin to "download" models from the local server instead of HuggingFace or Civitai [tests/conftest.py:134-136]().

### Local File Server Implementation
`scripts/file_server.py` maps remote URLs to local files stored in `scripts/downloads` [scripts/file_server.py:18-47](). It uses `aiohttp.web` to serve these files, including proper `Content-length` headers to test download progress bars [scripts/file_server.py:59-66]().

**Sources:** [tests/conftest.py:98-140](), [scripts/file_server.py:18-66]()

## Cloud Service Testing Infrastructure

For testing cloud-specific features (OAuth, R2 transfers, worker coordination), the infrastructure can launch a full local stack.

Title: Cloud Service Test Architecture
```mermaid
graph TD
    subgraph "Test Process"
        CloudClient["CloudClient [ai_diffusion/backend/cloud_client.py]"]
        CloudServiceFixture["CloudService [tests/conftest.py]"]
    end

    subgraph "Subprocesses"
        Coord["Coordinator (npm run dev)"]
        Worker["Worker (python worker.py)"]
    end

    CloudServiceFixture -- "asyncio.create_subprocess_exec" --> Coord
    CloudServiceFixture -- "asyncio.create_subprocess_exec" --> Worker
    
    CloudClient -- "WebSocket/HTTP" --> Coord
    Coord -- "Job Queue" --> Worker
    
    subgraph "External Mock"
        R2["Mock R2 Transfer"]
    end
    
    Worker -- "Upload Results" --> R2
    CloudClient -- "Download Results" --> R2
```

The `CloudService` class handles:
- **Lifecycle**: Launching the coordinator (Node.js) and worker (Python) subprocesses [tests/conftest.py:184-213]().
- **Configuration**: Dynamically updating `worker.json` to point to the local test environment [tests/conftest.py:208-216]().
- **Health Checks**: Polling endpoints to ensure the services are ready before starting tests [tests/conftest.py:170-182]().

**Sources:** [tests/conftest.py:145-213](), [tests/test_service.py:48-64]()

## Image and Asset Management

### R2 Asset Transfer
Testing the cloud pipeline involves verifying image transfers via S3-compatible storage (Cloudflare R2). `test_image_transfer.py` verifies the `image_transfer.send_images` and `receive_images` logic, alternating between Base64 inline data and R2 URLs based on file size [tests/test_image_transfer.py:25-55]().

### Test Data Ordering
To optimize backend performance (minimizing model swapping), tests are reordered by `pytest_collection_modifyitems` so that tests using the same architecture (e.g., SD 1.5, SDXL, Flux) run consecutively [tests/conftest.py:41-58]().

**Sources:** [tests/test_image_transfer.py:25-85](), [tests/conftest.py:41-58]()

## Design Preview Tool

`scripts/design.py` is a specialized development utility that uses the mock infrastructure to provide a "Live Preview" of the plugin UI without launching Krita [scripts/design.py:1-5]().

- **Control Pane**: Allows developers to manually trigger mock Krita events like `activeNodeChanged` or `pixelDataChanged` [scripts/design.py:112-138]().
- **UI Pane**: Renders the actual `ImageDiffusionWidget` and `SettingsDialog`, allowing for rapid UI iteration [scripts/design.py:38-41]().

**Sources:** [scripts/design.py:1-41](), [scripts/design.py:112-194]()

---

# Page: Cloud Service Testing

# Cloud Service Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/file_server.py](scripts/file_server.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_client.py](tests/test_client.py)
- [tests/test_image_transfer.py](tests/test_image_transfer.py)
- [tests/test_server.py](tests/test_server.py)
- [tests/test_service.py](tests/test_service.py)
- [tests/test_updates.py](tests/test_updates.py)

</details>



## Purpose and Scope

This document describes the integration testing infrastructure and test scenarios for the cloud service deployment mode in the Krita AI Diffusion plugin. Cloud service testing validates the coordinator/worker architecture, job execution, cost computation, feature limits, error handling, and operational behavior under various conditions.

For information about the `CloudClient` implementation itself, see [Backend Architecture and Deployment Modes](). For the cloud service Docker deployment, see [Docker Deployment]().

---

## Test Infrastructure Overview

The cloud service testing infrastructure consists of three main components: the `CloudService` fixture that manages the coordinator and worker processes, the `QtTestApp` that provides an event loop for async operations, and test utility functions that simplify workflow creation and result validation.

```mermaid
graph TB
    subgraph "Test Harness"
        PytestRunner["pytest Runner"]
        QtTestApp["QtTestApp (conftest.py)"]
        CloudServiceFixture["CloudService (conftest.py)"]
    end
    
    subgraph "Cloud Service Processes"
        CoordProc["Coordinator Process (npm run dev)"]
        WorkerProc["Worker Process (worker.py)"]
        CoordAPI["API Server (:8787)"]
        WorkerAPI["Worker Server (uvicorn)"]
    end
    
    subgraph "Test Cases (test_service.py)"
        TestSimple["test_simple"]
        TestValidation["test_validation"]
        TestCost["test_compute_cost"]
        TestMulti["test_multiple_jobs"]
        TestTimeout["test_timeout"]
        TestRestart["test_restart"]
    end
    
    subgraph "Test Utilities"
        ReceiveImages["receive_images()"]
        RunAndSave["run_and_save()"]
        CreateWorkflow["create_simple_workflow()"]
    end
    
    PytestRunner --> CloudServiceFixture
    PytestRunner --> QtTestApp
    PytestRunner --> TestSimple
    
    CloudServiceFixture -->|"launch_coordinator()"| CoordProc
    CloudServiceFixture -->|"launch_worker()"| WorkerProc
    CoordProc --> CoordAPI
    WorkerProc --> WorkerAPI
    
    TestSimple --> RunAndSave
    TestValidation --> RunAndSave
    TestCost --> QtTestApp
    TestMulti --> ReceiveImages
    TestTimeout --> ReceiveImages
    TestRestart --> ReceiveImages
    
    RunAndSave --> ReceiveImages
    ReceiveImages --> CreateWorkflow
    
    TestSimple -->|"CloudClient.connect()"| CoordAPI
    ReceiveImages -->|"client.enqueue()"| CoordAPI
    CoordAPI -->|"routes to"| WorkerAPI
```

**Test Infrastructure Architecture**: The test infrastructure uses `pytest` with custom fixtures to manage cloud service lifecycle. `CloudService` starts coordinator and worker processes, `QtTestApp` provides an async event loop bridge via `QCoreApplication` [tests/conftest.py:61-85](), and utility functions simplify workflow execution and result handling [tests/test_service.py:29-45]().

**Sources**: [tests/test_service.py:1-45](), [tests/conftest.py:61-85](), [tests/conftest.py:145-219]()

---

## CloudService Fixture

The `CloudService` class manages the coordinator and worker processes for testing. It handles process lifecycle, configuration management, and provides utilities for test setup.

### Process Management

```mermaid
stateDiagram-v2
    [*] --> Disabled: not has_local_cloud
    [*] --> CheckExternal: has_local_cloud
    
    CheckExternal --> ExternalCoord: coordinator already running
    CheckExternal --> LaunchCoord: coordinator not running
    
    ExternalCoord --> CheckExtWorker: check worker
    LaunchCoord --> LaunchCoordSub: launch_coordinator()
    LaunchCoordSub --> CheckExtWorker: npm run dev
    
    CheckExtWorker --> ExternalWorker: worker already running
    CheckExtWorker --> LaunchWorker: launch_worker()
    
    ExternalWorker --> Ready: log external process
    LaunchWorker --> WaitReady: worker.py subprocess
    WaitReady --> Ready: "Uvicorn running" in stdout
    
    Ready --> Running: tests execute
    Running --> Stopping: test session ends
    
    Stopping --> TermWorker: stop()
    TermWorker --> TermCoord: terminate worker_proc
    TermCoord --> KillChildren: kill coord child processes
    KillChildren --> [*]
```

**CloudService Lifecycle State Machine**: The fixture checks for already-running processes via health checks to support both local test execution and external process integration [tests/conftest.py:170-189](). It monitors stdout for readiness signals before returning control to tests [tests/conftest.py:228-233]().

**Sources**: [tests/conftest.py:145-219](), [tests/conftest.py:170-189](), [tests/conftest.py:220-240]()

### Key CloudService Methods

| Method | Purpose | Key Behavior |
|--------|---------|--------------|
| `launch_coordinator()` | Start API server | Checks if already running via `/health` endpoint, launches `npm run dev` in `service/api` [tests/conftest.py:184-200]() |
| `launch_worker()` | Start worker process | Reads `worker.json` config, launches `worker.py` using `sys.executable`, waits for "Uvicorn running" [tests/conftest.py:208-233]() |
| `create_user()` | Create test user | Utility for creating a user and obtaining an auth token for `CloudClient` [tests/conftest.py:263-272]() |
| `update_worker_config()` | Update worker settings | Restarts worker with updated configuration parameters [tests/conftest.py:208-216]() |
| `check()` | Health check | Attempts HTTP GET with optional auth token, returns True if status 200 [tests/conftest.py:170-182]() |

**Sources**: [tests/conftest.py:170-200](), [tests/conftest.py:208-233](), [tests/conftest.py:263-272]()

### Configuration and Environment

The `CloudService` fixture reads configuration from environment variables and local files:

- `TEST_SERVICE_URL`: Base URL for the coordinator (default: `http://localhost:8787`) [tests/conftest.py:152]().
- `INTERSTICE_WORKSPACE`: Path to worker workspace (default: `service/pod/_var`) [tests/conftest.py:149]().

The fixture creates log files for coordinator and worker output in `tests/results/logs/`:
- `api.log`: Coordinator stdout/stderr [tests/conftest.py:186]().
- `worker.log`: Worker stdout/stderr [tests/conftest.py:221]().

**Sources**: [tests/conftest.py:149-152](), [tests/conftest.py:186](), [tests/conftest.py:221]()

---

## Test Utilities

### receive_images Function

The `receive_images` function is the core async utility for executing workflows and collecting results:

```mermaid
sequenceDiagram
    participant Test as "Test Function"
    participant ReceiveImages as "receive_images()"
    participant Client as "CloudClient"
    participant Listen as "client.listen()"
    
    Test->>ReceiveImages: client, WorkflowInput(s)
    ReceiveImages->>Listen: async for msg
    
    Note over ReceiveImages: On first iteration
    ReceiveImages->>Client: enqueue(workflow)
    Client-->>ReceiveImages: job_id
    
    loop Until all jobs complete
        Listen-->>ReceiveImages: ClientEvent message
        
        alt ClientEvent.finished
            ReceiveImages->>ReceiveImages: collect msg.images
            alt All jobs done
                ReceiveImages->>Client: disconnect()
            end
        else ClientEvent.error
            ReceiveImages->>Test: raise RuntimeError(msg.error)
        end
    end
    
    ReceiveImages-->>Test: ImageCollection
```

**receive_images Flow**: The function uses the async iterator pattern from `client.listen()` to handle job lifecycle. It enqueues jobs and processes events until all jobs reach `ClientEvent.finished` or an error occurs [tests/test_service.py:29-45]().

**Sources**: [tests/test_service.py:29-45]()

### run_and_save Function

The `run_and_save` function wraps `receive_images` in a synchronous interface and saves results to disk [tests/test_service.py:67-80]():

```python
def run_and_save(qtapp, client, work, filename, output_dir=result_dir):
    async def runner():
        return await receive_images(client, work)
    
    results = qtapp.run(runner())
    for i, img in enumerate(results):
        img.save(output_dir / f"{filename}_{i}.png")
    return results[0]
```

**Sources**: [tests/test_service.py:67-80]()

---

## Generation and Validation Tests

### Cost Calculation Matrix

The `test_compute_cost` validates that local cost calculation matches server-side calculation across various architectures and resolutions [tests/test_service.py:165-196]().

| Scenario | Arch | Batch | Resolution | Steps | Kind |
|----------|------|-------|------------|-------|------|
| `sd15-live-512x512` | `sd15` | 1 | 512×512 | 1 | `generate` |
| `sd15-8x512x512` | `sd15` | 8 | 512×512 | 20 | `generate` |
| `sdxl-2x1024x1024` | `sdxl` | 2 | 1024×1024 | 20 | `generate` |
| `sdxl-refine` | `sdxl` | 1 | 1536×1024 | 20 | `refine` |
| `inpaint-initial` | `sdxl` | 2 | 1024×1024 | 24 | `inpaint` |
| `upscale-tiled` | `sd15` | 1 | 512×512 | 10 | `upscale_tiled` |
| `flux2` | `flux2_4b` | 2 | 1024×1024 | 4 | `generate` |
| `zimage` | `zimage` | 2 | 1024×1024 | 9 | `generate` |

**Sources**: [tests/test_service.py:143-160](), [tests/test_service.py:165-196]()

### Input Validation

The `test_validation` parametrically tests server-side validation of workflow inputs [tests/test_service.py:129-141]():

```mermaid
graph TB
    TestValidation["test_validation(scenario)"]
    
    TestValidation -->|"scenario='resolution'"| ExceedWidth["Extent(19000, 512)"]
    TestValidation -->|"scenario='steps'"| ExceedSteps["total_steps=200"]
    TestValidation -->|"scenario='max_pixels'"| ExceedPixels["Extent(3840, 2168)"]
    
    ExceedWidth --> Expect1["Expect Exception (match='Image size')"]
    ExceedSteps --> Expect2["Expect Exception (match='Validation error')"]
    ExceedPixels --> Expect2
```

**Sources**: [tests/test_service.py:129-141]()

---

## Operational and Update Testing

### Image Transfer Tests

`tests/test_image_transfer.py` validates the data flow for images between the client and cloud service, supporting both Base64 inline transfer and Cloudflare R2 bucket transfer [tests/test_image_transfer.py:25-55]().

```mermaid
graph LR
    subgraph "Transfer Modes"
        B64["Base64 Inline"]
        R2["R2 Transfer (S3 Object)"]
    end

    subgraph "Entities"
        Send["image_transfer.send_images()"]
        Receive["image_transfer.receive_images()"]
        Config["Config (max_inline_size)"]
    end

    Send -->|"size < max_inline"| B64
    Send -->|"size > max_inline"| R2
    B64 --> Receive
    R2 --> Receive
```

**Sources**: [tests/test_image_transfer.py:25-55](), [tests/test_image_transfer.py:57-85]()

### Auto-Update Test Flow

The `test_auto_update` validates the plugin's ability to detect, download, and install updates from the cloud service. It uses a `SignalObserver` to verify state machine transitions [tests/test_updates.py:14-25]().

```mermaid
sequenceDiagram
    participant Test as "test_auto_update"
    participant Observer as "SignalObserver"
    participant Updater as "AutoUpdate"
    participant Service as "Cloud Service"

    Test->>Updater: check()
    Updater->>Observer: state_changed(checking)
    Updater->>Service: GET /plugin/latest
    Service-->>Updater: version info
    Updater->>Observer: state_changed(available)

    Test->>Updater: run()
    Updater->>Observer: state_changed(downloading)
    Updater->>Service: GET /plugin/download
    Updater->>Observer: state_changed(installing)
    Updater->>Observer: state_changed(restart_required)
```

**Sources**: [tests/test_updates.py:33-108]()

---

## Test Execution and Configuration

### Pytest Options

The `conftest.py` adds custom command line options to control the test environment:
- `--test-install`: Runs installation/upgrade tests [tests/conftest.py:35]().
- `--cloud`: Enables cloud service integration tests [tests/conftest.py:36]().
- `--ci`: Disables certain tests for CI environments [tests/conftest.py:37]().
- `--benchmark`: Enables performance and multi-user concurrency tests [tests/conftest.py:38]().

### Test Ordering

To optimize execution, tests are ordered by complexity and model size. Cloud service tests are generally run after local workflow tests [tests/conftest.py:41-58]().

**Sources**: [tests/conftest.py:34-39](), [tests/conftest.py:41-58]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [ai_diffusion/presets/models.json](ai_diffusion/presets/models.json)
- [ai_diffusion/styles/flux2-klein.json](ai_diffusion/styles/flux2-klein.json)
- [scripts/docker.py](scripts/docker.py)
- [scripts/docker/Dockerfile](scripts/docker/Dockerfile)
- [scripts/docker/extra_model_paths.yaml](scripts/docker/extra_model_paths.yaml)
- [scripts/docker/nginx/502.html](scripts/docker/nginx/502.html)
- [scripts/docker/nginx/README.md](scripts/docker/nginx/README.md)
- [scripts/docker/nginx/nginx.conf](scripts/docker/nginx/nginx.conf)
- [scripts/docker/pre_start.sh](scripts/docker/pre_start.sh)
- [scripts/docker/requirements.in](scripts/docker/requirements.in)
- [scripts/docker/requirements.txt](scripts/docker/requirements.txt)
- [scripts/docker/start.sh](scripts/docker/start.sh)
- [scripts/download_models.py](scripts/download_models.py)
- [tests/images/adobe_stock.jpg](tests/images/adobe_stock.jpg)

</details>



The Docker deployment system packages ComfyUI with required custom nodes and models into a containerized environment suitable for cloud GPU platforms. The build process is orchestrated by `scripts/docker.py`, which downloads repositories via `download_repository()`, merges dependencies using `uv pip compile`, and prepares the build context at `scripts/docker/` before invoking `docker build`.

The resulting image (`aclysia/sd-comfyui-krita`) is built from `nvidia/cuda:13.0.3-base-ubuntu24.04` base image with Python 3.12 in a `uv`-managed virtual environment at `/venv`. At runtime, the container executes `CMD ["/start.sh", "--recommended"]`, which starts Nginx on port 3001 as a reverse proxy to ComfyUI's internal port 3000, with optional Jupyter Lab on port 8888 and SSH on port 22 based on environment variables.

The build uses a two-stage Dockerfile pattern: the `base` stage installs Python dependencies and ComfyUI source, while the final stage adds convenience tools (nginx, jupyter, rclone). The `pre_start.sh` script executes at container startup to rsync ComfyUI from `/ComfyUI` to `/workspace/ComfyUI` and download models to `/workspace/models` based on command-line flags.

Sources: [scripts/docker.py:1-133](), [scripts/docker/Dockerfile:1-93](), [scripts/docker/start.sh:1-80](), [scripts/docker/pre_start.sh:1-11]()

## Build Preparation with docker.py

The `scripts/docker.py` script prepares the Docker build context by downloading repositories, copying required scripts, optionally upgrading dependencies, and fixing line endings. The `main()` function at [scripts/docker.py:100-133]() executes these steps and prints Docker build/run commands.

#### docker.py Build Workflow

```mermaid
flowchart TD
    main["main(clean, upgrade)<br/>[docker.py:100]"]
    clean_check{"'--clean' in sys.argv?"}
    rmtree_comfy["shutil.rmtree(comfy_dir)<br/>comfy_dir = docker_dir / 'ComfyUI'"]
    rmtree_krita["shutil.rmtree(docker_dir / 'krita-ai-diffusion')"]
    
    download_repositories["download_repositories()<br/>[docker.py:55-63]"]
    upgrade_check{"'--upgrade' in sys.argv?"}
    upgrade_python_dependencies["upgrade_python_dependencies()<br/>[docker.py:65-88]"]
    copy_scripts["copy_scripts()<br/>[docker.py:24-40]"]
    check_line_endings["check_line_endings()<br/>[docker.py:90-98]"]
    print_instructions["print() docker build/run commands"]
    
    main --> clean_check
    clean_check -->|True| rmtree_comfy
    clean_check -->|False| download_repositories
    rmtree_comfy --> rmtree_krita
    rmtree_krita --> download_repositories
    
    download_repositories --> upgrade_check
    upgrade_check -->|True| upgrade_python_dependencies
    upgrade_check -->|False| copy_scripts
    upgrade_python_dependencies --> copy_scripts
    
    copy_scripts --> check_line_endings
    check_line_endings --> print_instructions
    
    subgraph "download_repositories() - Fetches Git Repos as ZIP"
        dr_comfy["download_repository(resources.comfy_url,<br/>comfy_dir, resources.comfy_version)"]
        dr_manager["download_repository(manager_url,<br/>custom_nodes / 'ComfyUI-Manager', 'main')"]
        dr_required["for repo in resources.required_custom_nodes:<br/>download_repository(repo.url, custom_nodes_dir / repo.folder, repo.version)"]
        dr_optional["for repo in resources.optional_custom_nodes:<br/>download_repository(...)"]
        
        dr_comfy --> dr_manager
        dr_manager --> dr_required
        dr_required --> dr_optional
    end
    
    subgraph "download_repository(url, target, revision) - ZIP Download Logic"
        dr_exists{"target.exists()?"}
        dr_archive["archive = target.parent / f'{target.name}.zip'"]
        dr_url["url = f'{url}/archive/{revision}.zip'"]
        dr_get["requests.get(url).content → archive file"]
        dr_unpack["shutil.unpack_archive(archive, target.parent)"]
        dr_move["shutil.move(target.parent / f'{target.name}-{revision}', target)"]
        dr_skip["Skip (already exists)"]
        
        dr_exists -->|False| dr_archive
        dr_exists -->|True| dr_skip
        dr_archive --> dr_url
        dr_url --> dr_get
        dr_get --> dr_unpack
        dr_unpack --> dr_move
    end
```

Sources: [scripts/docker.py:100-133](), [scripts/docker.py:42-53](), [scripts/docker.py:55-63](), [scripts/docker.py:19-21]()

Build preparation functions and their outputs:

| Function | Source Lines | Purpose | Output Location |
|----------|-------------|---------|-----------------|
| `download_repository()` | [scripts/docker.py:42-53]() | Downloads Git repo as ZIP archive, extracts and renames | `scripts/docker/ComfyUI/`, `scripts/docker/ComfyUI/custom_nodes/` |
| `download_repositories()` | [scripts/docker.py:55-63]() | Downloads ComfyUI, ComfyUI-Manager, and all custom nodes from `resources.required_custom_nodes` and `resources.optional_custom_nodes` | Subdirectories under `comfy_dir` |
| `copy_scripts()` | [scripts/docker.py:24-40]() | Copies plugin files needed for model downloading at container runtime | `scripts/docker/krita-ai-diffusion/ai_diffusion/`, `scripts/docker/krita-ai-diffusion/scripts/` |
| `upgrade_python_dependencies()` | [scripts/docker.py:65-88]() | Runs `uv pip compile` with 7 requirements files to produce merged dependency list | `scripts/docker/requirements.txt` |
| `check_line_endings()` | [scripts/docker.py:90-98]() | Converts Windows CRLF to Unix LF in shell scripts | Modifies `*.sh` files in place |

Sources: [scripts/docker.py:24-98]()

## Dependency Compilation

The `upgrade_python_dependencies()` function merges requirements from multiple sources using `uv pip compile` [scripts/docker.py:65-88]():

```bash
uv pip compile \
  requirements.in \
  ComfyUI/requirements.txt \
  ComfyUI/custom_nodes/comfyui_controlnet_aux/requirements.txt \
  ComfyUI/custom_nodes/comfyui-tooling-nodes/requirements.txt \
  ComfyUI/custom_nodes/ComfyUI-GGUF/requirements.txt \
  ComfyUI/custom_nodes/ComfyUI-Manager/requirements.txt \
  ComfyUI/custom_nodes/ComfyUI-nunchaku/requirements.txt \
  --python-platform x86_64-unknown-linux-gnu \
  --python-version 3.12 \
  --index-strategy unsafe-best-match \
  --upgrade -o requirements.txt
```

The `requirements.in` file at [scripts/docker/requirements.in:1-73]() defines base dependencies including PyTorch 2.11.0, ComfyUI core dependencies, and custom node requirements.

Dependency sources merged:

| Source File | Purpose |
|------------|---------|
| `requirements.in` | Base PyTorch, ComfyUI core, custom node dependencies [scripts/docker/requirements.in:1-73]() |
| `ComfyUI/requirements.txt` | ComfyUI server requirements |
| `custom_nodes/comfyui_controlnet_aux/requirements.txt` | ControlNet auxiliary models |
| `custom_nodes/comfyui-tooling-nodes/requirements.txt` | Translation and utility nodes |
| `custom_nodes/ComfyUI-GGUF/requirements.txt` | GGUF quantized model support |
| `custom_nodes/ComfyUI-Manager/requirements.txt` | ComfyUI extension manager |
| `custom_nodes/ComfyUI-nunchaku/requirements.txt` | Nunchaku acceleration |

The compiled `requirements.txt` at [scripts/docker/requirements.txt:1-272]() contains 100+ packages with pinned versions and source attribution comments.

Sources: [scripts/docker.py:65-88](), [scripts/docker/requirements.in:1-73](), [scripts/docker/requirements.txt:1-10]()

## Dockerfile Multi-Stage Build

The Dockerfile at [scripts/docker/Dockerfile:1-93]() uses a two-stage build pattern. The base stage installs core dependencies and ComfyUI, while the final stage adds convenience tools for cloud GPU platforms.

#### Dockerfile Build Stages

```mermaid
flowchart TD
    subgraph "Base Stage - Core Dependencies and ComfyUI"
        base_from["FROM nvidia/cuda:13.0.3-base-ubuntu24.04 AS base<br/>[Dockerfile:1]"]
        shell_env["SHELL ['/bin/bash', '-o', 'pipefail', '-c']<br/>ENV DEBIAN_FRONTEND=noninteractive<br/>ENV PYTHONUNBUFFERED=1<br/>[Dockerfile:3-6]"]
        
        apt_core["RUN apt update && apt install:<br/>build-essential, git, git-lfs, curl<br/>libglib2.0-0, libsm6, libgl1, libxrender1<br/>libtcmalloc-minimal4, ca-certificates<br/>[Dockerfile:9-30]"]
        
        uv_install["ENV XDG_BIN_HOME='/usr/bin'<br/>ENV PATH='/venv/bin:$PATH'<br/>RUN curl -LsSf https://astral.sh/uv/install.sh | sh<br/>[Dockerfile:33-35]"]
        venv_create["RUN uv venv /venv --python python3.12<br/>[Dockerfile:36]"]
        
        copy_req["COPY ./requirements.txt /requirements.txt<br/>[Dockerfile:39]"]
        pip_install["RUN uv pip install --no-cache -r requirements.txt<br/>[Dockerfile:40]"]
        nunchaku_install["RUN uv pip install --no-cache<br/>nunchaku-1.2.1+cu13.0torch2.11-cp312-cp312-linux_x86_64.whl<br/>[Dockerfile:41]"]
        
        copy_comfy["COPY ./ComfyUI /ComfyUI/<br/>[Dockerfile:44]"]
        copy_yaml["COPY ./extra_model_paths.yaml /ComfyUI/<br/>[Dockerfile:45]"]
        copy_plugin["COPY ./krita-ai-diffusion/ /krita-ai-diffusion/<br/>[Dockerfile:48]"]
        
        dry_run["RUN python3 /krita-ai-diffusion/scripts/download_models.py<br/>--dry-run /workspace<br/>(Creates /workspace/models/* dirs)<br/>[Dockerfile:49]"]
        symlink["RUN ln -s /workspace/models /models<br/>[Dockerfile:50]"]
    end
    
    subgraph "Final Stage - Runtime Tools and Configuration"
        final_from["FROM base<br/>[Dockerfile:53]"]
        
        apt_tools["RUN apt install:<br/>nginx, openssh-server, wget, rsync<br/>zip, unzip, p7zip-full, net-tools<br/>inetutils-ping, psmisc<br/>[Dockerfile:56-69]"]
        
        jupyter_install["RUN uv pip install --no-cache:<br/>jupyterlab, jupyterlab_widgets<br/>ipykernel, ipywidgets, gdown<br/>[Dockerfile:71-76]"]
        rclone_install["RUN curl https://rclone.org/install.sh | bash<br/>[Dockerfile:79]"]
        
        nginx_config["COPY ./nginx/nginx.conf /etc/nginx/nginx.conf<br/>COPY ./nginx/502.html /usr/share/nginx/html/502.html<br/>COPY ./nginx/README.md /usr/share/nginx/html/README.md<br/>[Dockerfile:82-84]"]
        
        workspace_create["RUN mkdir -p workspace/logs<br/>[Dockerfile:87]"]
        scripts_copy["COPY --chmod=755 pre_start.sh start.sh ./<br/>[Dockerfile:88]"]
        
        shell_login["SHELL ['/bin/bash', '--login', '-c']<br/>[Dockerfile:91]"]
        cmd_start["CMD ['/start.sh', '--recommended']<br/>[Dockerfile:92]"]
    end
    
    base_from --> shell_env
    shell_env --> apt_core
    apt_core --> uv_install
    uv_install --> venv_create
    venv_create --> copy_req
    copy_req --> pip_install
    pip_install --> nunchaku_install
    nunchaku_install --> copy_comfy
    copy_comfy --> copy_yaml
    copy_yaml --> copy_plugin
    copy_plugin --> dry_run
    dry_run --> symlink
    
    symlink --> final_from
    final_from --> apt_tools
    apt_tools --> jupyter_install
    jupyter_install --> rclone_install
    rclone_install --> nginx_config
    nginx_config --> workspace_create
    workspace_create --> scripts_copy
    scripts_copy --> shell_login
    shell_login --> cmd_start
```

Sources: [scripts/docker/Dockerfile:1-93]()

Container filesystem structure:

| Path | Purpose | Created By | Stage |
|------|---------|-----------|-------|
| `/venv` | Python 3.12 virtual environment with PyTorch, ComfyUI deps | `uv venv /venv --python python3.12` [scripts/docker/Dockerfile:36]() | Base |
| `/ComfyUI` | ComfyUI source code (copied, then rsync'd to workspace at runtime) | `COPY ./ComfyUI /ComfyUI/` [scripts/docker/Dockerfile:44]() | Base |
| `/ComfyUI/extra_model_paths.yaml` | Model path configuration for ComfyUI | `COPY ./extra_model_paths.yaml` [scripts/docker/Dockerfile:45]() | Base |
| `/krita-ai-diffusion` | Plugin scripts for model downloading | `COPY ./krita-ai-diffusion/` [scripts/docker/Dockerfile:48]() | Base |
| `/models` | Symlink to `/workspace/models` | `ln -s /workspace/models /models` [scripts/docker/Dockerfile:50]() | Base |
| `/etc/nginx/nginx.conf` | Nginx reverse proxy configuration | `COPY ./nginx/nginx.conf` [scripts/docker/Dockerfile:82]() | Final |
| `/usr/share/nginx/html/502.html` | Custom error page for startup | `COPY ./nginx/502.html` [scripts/docker/Dockerfile:83]() | Final |
| `/workspace` | Persistent storage mount point (created by runtime volume mount) | Container runtime | Runtime |
| `/workspace/logs` | Log file directory | `mkdir -p workspace/logs` [scripts/docker/Dockerfile:87]() | Final |
| `/pre_start.sh` | Pre-startup script (rsync ComfyUI, download models) | `COPY --chmod=755 pre_start.sh` [scripts/docker/Dockerfile:88]() | Final |
| `/start.sh` | Main startup script (nginx, ssh, jupyter) | `COPY --chmod=755 start.sh` [scripts/docker/Dockerfile:88]() | Final |

The `--dry-run` flag at [scripts/docker/Dockerfile:49]() creates the model directory structure (`/workspace/models/checkpoints`, `/workspace/models/controlnet`, etc.) without downloading models. Actual model downloads occur at container startup via `pre_start.sh`.

Sources: [scripts/docker/Dockerfile:33-51](), [scripts/docker/Dockerfile:53-93]()

## Container Startup Sequence

The container startup process is orchestrated by `/start.sh`, which executes services in a specific order defined by function calls in the script.

#### Startup Process Flow

```mermaid
sequenceDiagram
    participant Docker as "Docker Runtime"
    participant StartSh as "/start.sh"
    participant Nginx as "nginx service"
    participant PreStart as "/pre_start.sh"
    participant Rsync as "rsync command"
    participant DownloadModels as "download_models.py"
    participant ComfyUI as "python main.py --listen"
    
    Docker->>StartSh: "Execute CMD ['/start.sh', '--recommended']<br/>[Dockerfile:92]"
    
    StartSh->>Nginx: "service nginx start"
    Nginx-->>StartSh: "Listening on 0.0.0.0:3001"
    
    StartSh->>PreStart: "execute_script ./pre_start.sh '${@}'"
    
    PreStart->>PreStart: "source /venv/bin/activate"
    
    PreStart->>Rsync: "rsync -au --remove-source-files<br/>/ComfyUI/* /workspace/ComfyUI<br/>[pre_start.sh:5]"
    
    PreStart->>DownloadModels: "python /krita-ai-diffusion/scripts/download_models.py<br/>--continue-on-error ${@} /workspace/<br/>[pre_start.sh:7]"
    
    PreStart->>ComfyUI: "cd /workspace/ComfyUI<br/>python main.py --listen --port 3000 &<br/>[pre_start.sh:10]"
    
    StartSh->>StartSh: "sleep infinity"
```

Sources: [scripts/docker/start.sh:1-80](), [scripts/docker/pre_start.sh:1-11](), [scripts/docker/Dockerfile:92]()

The `rsync -au --remove-source-files /ComfyUI/* /workspace/ComfyUI` command at [scripts/docker/pre_start.sh:5]() moves ComfyUI source files from the read-only image layer to the writable workspace volume, enabling persistence of custom nodes and configurations across container restarts.

Sources: [scripts/docker/pre_start.sh:3-11]()

## Nginx Reverse Proxy Configuration

Nginx listens on port 3001 and proxies requests to ComfyUI on `localhost:3000`. The configuration at [scripts/docker/nginx/nginx.conf:1-76]() defines location blocks for WebSocket endpoints, HTTP requests, and error handling.

#### Nginx Request Routing

```mermaid
flowchart TB
    subgraph "External Client"
        krita["Krita Plugin<br/>(ComfyClient or CloudClient)"]
    end
    
    subgraph "Nginx Server Block - Port 3001"
        server_block["server {<br/>  listen 3001;<br/>}<br/>[nginx.conf:14-15]"]
        
        loc_ws["location /ws {<br/>  proxy_pass http://localhost:3000;<br/>  proxy_http_version 1.1;<br/>  Upgrade: websocket<br/>}<br/>[nginx.conf:17-28]"]
        
        loc_root["location / {<br/>  proxy_pass http://localhost:3000;<br/>  proxy_intercept_errors on;<br/>  error_page 502 =200 @502;<br/>}<br/>[nginx.conf:43-57]"]
    end
    
    subgraph "Backend Services"
        comfyui_http["ComfyUI HTTP API<br/>localhost:3000"]
        comfyui_ws["ComfyUI WebSocket<br/>localhost:3000/ws"]
        html_502["/usr/share/nginx/html/502.html"]
    end
    
    krita -->|"HTTP/WS to host:3001"| server_block
    
    server_block --> loc_ws
    server_block --> loc_root
    
    loc_ws -->|"WebSocket upgrade"| comfyui_ws
    loc_root -->|"HTTP proxy"| comfyui_http
    loc_root -->|"If 502 error"| html_502
```

Sources: [scripts/docker/nginx/nginx.conf:14-74](), [scripts/docker/pre_start.sh:10]()

Global Nginx configuration:

| Directive | Value | Purpose |
|-----------|-------|---------|
| `worker_connections` | `2048` | Maximum concurrent connections per worker [scripts/docker/nginx/nginx.conf:1]() |
| `client_max_body_size` | `500M` | Maximum request body size (for large image uploads) [scripts/docker/nginx/nginx.conf:5]() |
| `proxy_read_timeout` | `600` | Timeout for reading response from backend (10 min for long generations) [scripts/docker/nginx/nginx.conf:10]() |

Sources: [scripts/docker/nginx/nginx.conf:1-76]()

## Model Storage and Download

The `extra_model_paths.yaml` configuration file at [scripts/docker/extra_model_paths.yaml:1-19]() directs ComfyUI to use `/workspace/models` as the base path for all model types. The `runpod:` section defines subdirectory mappings for each model category.

#### Model Storage Path Resolution

```mermaid
flowchart TB
    subgraph "Build Time - Dockerfile"
        dry_run["RUN python3 /krita-ai-diffusion/scripts/download_models.py<br/>--dry-run /workspace<br/>[Dockerfile:49]"]
        copy_yaml["COPY ./extra_model_paths.yaml /ComfyUI/<br/>[Dockerfile:45]"]
    end
    
    subgraph "Runtime - pre_start.sh"
        rsync["rsync -au --remove-source-files<br/>/ComfyUI/* /workspace/ComfyUI<br/>[pre_start.sh:5]"]
        
        download["python /krita-ai-diffusion/scripts/download_models.py<br/>--continue-on-error ${@} /workspace/<br/>[pre_start.sh:7]"]
        
        start_comfyui["cd /workspace/ComfyUI<br/>python main.py --listen --port 3000 &<br/>[pre_start.sh:10]"]
    end
    
    subgraph "extra_model_paths.yaml Structure"
        yaml_runpod["runpod:  # Profile name<br/>  base_path: /workspace/models<br/>[extra_model_paths.yaml:1-2]"]
    end
    
    dry_run --> copy_yaml
    copy_yaml --> rsync
    rsync --> download
    download --> start_comfyui
```

Sources: [scripts/docker/extra_model_paths.yaml:1-19](), [scripts/docker/Dockerfile:45-50](), [scripts/docker/pre_start.sh:5-10]()

ComfyUI model type to filesystem path mappings:

| ComfyUI Model Type | Subdirectory | Full Path |
|-------------------|-------------|-----------|
| `checkpoints` | `checkpoints` | `/workspace/models/checkpoints` [scripts/docker/extra_model_paths.yaml:4]() |
| `controlnet` | `controlnet` | `/workspace/models/controlnet` [scripts/docker/extra_model_paths.yaml:12]() |
| `vae` | `vae` | `/workspace/models/vae` [scripts/docker/extra_model_paths.yaml:7]() |
| `loras` | `loras` | `/workspace/models/loras` [scripts/docker/extra_model_paths.yaml:8]() |

The `download_models.py` script [scripts/download_models.py:1-223]() manages the actual retrieval of weights, verifying SHA256 hashes against `models.json` [ai_diffusion/presets/models.json:1-191]().

Sources: [scripts/docker/extra_model_paths.yaml:1-19](), [scripts/download_models.py:1-223](), [ai_diffusion/presets/models.json:1-191]()

---

# Page: Build and Packaging

# Build and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ai_diffusion/__init__.py](ai_diffusion/__init__.py)
- [ai_diffusion/backend/server.py](ai_diffusion/backend/server.py)
- [ai_diffusion/layer.py](ai_diffusion/layer.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [scripts/design.py](scripts/design.py)
- [scripts/images.py](scripts/images.py)
- [scripts/package.py](scripts/package.py)
- [scripts/translation.py](scripts/translation.py)
- [scripts/typeshed/krita.pyi](scripts/typeshed/krita.pyi)
- [tests/mock/krita.py](tests/mock/krita.py)
- [tests/test_document.py](tests/test_document.py)
- [tests/test_layer.py](tests/test_layer.py)

</details>



This document covers the build and packaging infrastructure for the Krita AI Diffusion plugin. This includes the packaging process that creates distributable `.zip` archives, platform-specific dependency compilation, translation extraction, and the standalone UI design tool used for development.

## Overview

The build system is centered around `scripts/package.py`, which orchestrates translation updates, model checksum verification, README-to-HTML conversion, and archive creation. A critical component is the platform-aware dependency management, which generates locked requirement files for various hardware backends (CUDA, ROCm, XPU, etc.) using `uv`. For UI development, `scripts/design.py` provides a standalone preview environment that mocks Krita's internal state.

Sources: [scripts/package.py:1-23](), [scripts/design.py:1-5](), [ai_diffusion/__init__.py:1-13]()

## Build Pipeline

### Build Process Flow

```mermaid
flowchart TB
    Start["Build Command"] --> Precheck["precheck()"]
    
    subgraph "Precheck Phase"
        Precheck --> UpdateTemplate["translation.update_template()"]
        Precheck --> UpdateAll["translation.update_all()"]
        Precheck --> UpdateChecksums["update_model_checksums()"]
    end
    
    UpdateChecksums --> BuildPackage["build_package()"]
    
    subgraph "Aggregation Phase"
        BuildPackage --> CleanDir["rmtree(.package)"]
        BuildPackage --> CopyDesktop["copy ai_diffusion.desktop"]
        BuildPackage --> CopySrc["copytree(ai_diffusion)"]
        BuildPackage --> CopyUtils["copy download_models.py & LICENSE"]
        BuildPackage --> ConvertMD["convert_markdown_to_html()"]
    end
    
    ConvertMD --> MakeArchive["make_archive(.zip)"]
    
    subgraph "Publishing Phase"
        StartPub["Publish Command"] --> ReadArchive["Read .zip bytes"]
        ReadArchive --> Upload["PUT /plugin/upload/{version}"]
        Upload --> Prod["api.interstice.cloud"]
    end
```

**Build Execution**: The build process starts with `precheck()`, which synchronizes localization files and updates model SHA256 checksums in the registry [scripts/package.py:75-80](). The `build_package()` function then aggregates the plugin source into a temporary `.package` directory, excluding development artifacts like `__pycache__` and `debugpy` [scripts/package.py:82-95](). Finally, it converts the Markdown README into a `manual.html` for inclusion in the plugin's help system before zipping the result [scripts/package.py:98-100]().

Sources: [scripts/package.py:75-100](), [scripts/package.py:125-130]()

### Platform-Specific Dependency Compilation

The plugin supports a wide range of hardware backends, each requiring specific Python package versions (particularly PyTorch). The `update_server_requirements()` function automates this complexity using `uv pip compile`.

| Platform Key | Target Architecture | Index URL (Extra) |
|--------------|---------------------|-------------------|
| `linux-cuda` | `x86_64-unknown-linux-gnu` | `cu128` [scripts/package.py:43]() |
| `windows-rocm` | `x86_64-pc-windows-msvc` | Custom `rocm-windows.in` [scripts/package.py:53-55]() |
| `macos-mps` | `aarch64-apple-darwin` | Default PyPI [scripts/package.py:48]() |
| `linux-xpu` | `x86_64-unknown-linux-gnu` | `xpu` [scripts/package.py:45]() |

**Compilation Logic**: For each configuration, the script runs `uv pip compile` against `ai_diffusion/backend/requirements/base.in` [scripts/package.py:57-58](). It uses the `--python-platform` flag to generate lockfiles for architectures other than the build machine and targets Python 3.12 [scripts/package.py:63](). The resulting `.txt` files are used by the `Server` class during the local installation process [ai_diffusion/backend/server.py:191-205]().

Sources: [scripts/package.py:33-72](), [ai_diffusion/backend/server.py:180-205]()

## Development and UI Tools

### Standalone UI Design Tool (`design.py`)

To iterate on the UI without the overhead of launching Krita, the project includes `scripts/design.py`. This tool splits the screen into a control pane (mocking Krita events) and the actual plugin UI.

```mermaid
flowchart LR
    subgraph "design.py (Host)"
        ControlPane["ControlPane (Left)"]
        PluginUI["ImageDiffusionWidget (Right)"]
    end

    subgraph "Code Entities"
        ControlPane -- "Triggers" --> MockDoc["tests.mock.krita.Document"]
        MockDoc -- "Signal: pixelDataChanged" --> RootModel["ai_diffusion.model.root.root"]
        RootModel -- "Reactive Binding" --> PluginUI
    end
    
    subgraph "Mock Interactions"
        LayerList["LayerListWidget"] -- "setActiveNode()" --> MockDoc
        DocInfo["DocInfoWidget"] -- "resizeImage()" --> MockDoc
    end
```

**UI Mocking Strategy**: The design tool imports the mock `krita` module from `tests/mock/krita.py` [scripts/design.py:32-35](). It instantiates `ImageDiffusionWidget`, the plugin's main UI entry point, and binds it to a singleton `root` model [scripts/design.py:38-40](). This allows developers to simulate layer additions, resolution changes, and selection events via standard Qt widgets and observe the plugin's reactive response.

Sources: [scripts/design.py:1-41](), [tests/mock/krita.py:1-13]()

### Image Asset Management

The project uses Cloudflare R2 to store large image assets used in integration tests, managed via `scripts/images.py`.

*   **Manifest System**: `tests/images/manifest.txt` tracks the mapping of local file paths to SHA256 hashes [scripts/images.py:29-32]().
*   **Sync Logic**: The `download_images()` function verifies local files against the manifest; if a file is missing or the hash mismatches, it downloads the correct version from `lfs.interstice.cloud` [scripts/images.py:79-122]().
*   **Upload Workflow**: Developers use `upload_images()` to push new test assets to R2, which automatically updates the manifest for other contributors [scripts/images.py:132-196]().

Sources: [scripts/images.py:29-50](), [scripts/images.py:79-130](), [scripts/images.py:132-197]()

## Translation System

The translation system (`scripts/translation.py`) manages the localization workflow described in `CONTRIBUTING.md`.

1.  **Extraction**: The script parses all `.py` files in the `ai_diffusion` directory, looking for strings wrapped in the `_()` function [scripts/translation.py:8-25]().
2.  **Template Update**: It generates `new_language.json.template`, which serves as a base for new localizations [scripts/translation.py:38-48]().
3.  **Merge**: It updates existing language files (e.g., `de.json`, `zh.json`) by adding new strings as `null` and removing strings no longer present in the source code [CONTRIBUTING.md:43-45]().

Sources: [scripts/translation.py:1-48](), [CONTRIBUTING.md:13-45]()

## Publishing Workflow

Once a build is verified, it is published to the plugin's update server.

*   **Authentication**: The script loads an `interstice_infra_token` from the environment via a `Config` helper [scripts/package.py:104-110]().
*   **Transmission**: The `.zip` archive is sent via an `aiohttp` PUT request to the `/plugin/upload/{version}` endpoint [scripts/package.py:113-115]().
*   **Targets**: The script supports both a local test service and the production `api.interstice.cloud` endpoint [scripts/package.py:107-109]().

Sources: [scripts/package.py:103-123](), [scripts/package.py:132-136]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ai_diffusion/__init__.py](ai_diffusion/__init__.py)
- [ai_diffusion/backend/comfy_client.py](ai_diffusion/backend/comfy_client.py)
- [ai_diffusion/backend/comfy_workflow.py](ai_diffusion/backend/comfy_workflow.py)
- [ai_diffusion/backend/resources.py](ai_diffusion/backend/resources.py)
- [ai_diffusion/backend/server.py](ai_diffusion/backend/server.py)
- [ai_diffusion/backend/workflow.py](ai_diffusion/backend/workflow.py)
- [ai_diffusion/icons/sd-version-krea2-dark.svg](ai_diffusion/icons/sd-version-krea2-dark.svg)
- [ai_diffusion/icons/sd-version-krea2-light.svg](ai_diffusion/icons/sd-version-krea2-light.svg)
- [ai_diffusion/image.py](ai_diffusion/image.py)
- [ai_diffusion/language/es.json](ai_diffusion/language/es.json)
- [ai_diffusion/language/fr.json](ai_diffusion/language/fr.json)
- [ai_diffusion/language/ja.json](ai_diffusion/language/ja.json)
- [ai_diffusion/language/ko.json](ai_diffusion/language/ko.json)
- [ai_diffusion/language/new_language.json.template](ai_diffusion/language/new_language.json.template)
- [ai_diffusion/language/pt-br.json](ai_diffusion/language/pt-br.json)
- [ai_diffusion/language/ru.json](ai_diffusion/language/ru.json)
- [ai_diffusion/language/th.json](ai_diffusion/language/th.json)
- [ai_diffusion/language/tr.json](ai_diffusion/language/tr.json)
- [ai_diffusion/language/zh-cn.json](ai_diffusion/language/zh-cn.json)
- [ai_diffusion/language/zh-tw.json](ai_diffusion/language/zh-tw.json)
- [ai_diffusion/model/control.py](ai_diffusion/model/control.py)
- [ai_diffusion/presets/models.json](ai_diffusion/presets/models.json)
- [ai_diffusion/settings.py](ai_diffusion/settings.py)
- [ai_diffusion/style.py](ai_diffusion/style.py)
- [ai_diffusion/styles/flux2-klein.json](ai_diffusion/styles/flux2-klein.json)
- [ai_diffusion/styles/krea2-turbo.json](ai_diffusion/styles/krea2-turbo.json)
- [ai_diffusion/ui/server.py](ai_diffusion/ui/server.py)
- [ai_diffusion/ui/settings.py](ai_diffusion/ui/settings.py)
- [ai_diffusion/ui/settings_widgets.py](ai_diffusion/ui/settings_widgets.py)
- [ai_diffusion/ui/style.py](ai_diffusion/ui/style.py)
- [ai_diffusion/ui/theme.py](ai_diffusion/ui/theme.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [scripts/docker.py](scripts/docker.py)
- [scripts/docker/Dockerfile](scripts/docker/Dockerfile)
- [scripts/docker/nginx/README.md](scripts/docker/nginx/README.md)
- [scripts/docker/requirements.in](scripts/docker/requirements.in)
- [scripts/docker/requirements.txt](scripts/docker/requirements.txt)
- [scripts/download_models.py](scripts/download_models.py)
- [scripts/images.py](scripts/images.py)
- [scripts/package.py](scripts/package.py)
- [scripts/translation.py](scripts/translation.py)
- [tests/config.py](tests/config.py)
- [tests/images/adobe_stock.jpg](tests/images/adobe_stock.jpg)
- [tests/test_image.py](tests/test_image.py)
- [tests/test_resources.py](tests/test_resources.py)
- [tests/test_settings.py](tests/test_settings.py)
- [tests/test_workflow.py](tests/test_workflow.py)

</details>



This glossary defines technical terms, domain-specific jargon, and internal architectural concepts used within the Krita AI Diffusion plugin. It serves as a reference for engineers to understand the mapping between high-level AI concepts and their concrete implementation in the codebase.

## Core Domain Concepts

### Diffusion & Generation
*   **Checkpoint**: A full weights file for a diffusion model (e.g., SD 1.5, SDXL, Flux). Represented by the `CheckpointInput` dataclass [ai_diffusion/backend/api.py:11-15]() and managed via `CheckpointInfo` [ai_diffusion/backend/client.py:202-233]().
*   **LoRA (Low-Rank Adaptation)**: Small adapter models that modify the behavior of a base checkpoint. Handled via `LoraInput` [ai_diffusion/backend/api.py:21-25]() and extracted from text prompts using `extract_loras` [ai_diffusion/text.py:102-125]().
*   **Sampling**: The iterative process of denoising. Parameters like `steps`, `cfg_scale`, `sampler`, and `scheduler` are encapsulated in `SamplingInput` [ai_diffusion/backend/api.py:34-40]().
*   **Strength**: A float (0.0 to 1.0) determining how much the original image is changed during Image-to-Image or Inpainting. It calculates the `start_at_step` in the sampler [ai_diffusion/backend/workflow.py:75-82]().
*   **Arch (Architecture)**: An enumeration defining the base model ecosystem (e.g., `sd15`, `sdxl`, `flux`, `zimage`). Used to branch logic for node graph construction [ai_diffusion/backend/resources.py:15-35]().

### Spatial Guidance
*   **Region**: A specific area of the canvas with its own prompt or control parameters. Managed by the `Region` class [ai_diffusion/model/region.py:40-65]() and organized under a `RootRegion` [ai_diffusion/model/region.py:12-38]().
*   **Control Layer**: A Krita layer used to provide structural guidance (e.g., Canny edges, Depth maps). Defined in `ControlLayer` [ai_diffusion/model/control.py:15-45]() and mapped to `ControlInput` [ai_diffusion/backend/api.py:42-48]().
*   **Inpainting**: Generating content within a masked area. The plugin supports multiple modes: `fill`, `expand`, `add_object`, and `replace_background` [ai_diffusion/backend/api.py:19-20]().

## Architectural Components

### Client & Server
*   **ComfyUI**: The backend node-based execution engine used by the plugin.
*   **Client**: An abstract interface for communicating with a generation backend [ai_diffusion/backend/client.py:280-350]().
    *   `ComfyClient`: Communicates with a local or remote ComfyUI instance via WebSockets and HTTP [ai_diffusion/backend/comfy_client.py:139-161]().
    *   `CloudClient`: Communicates with the Interstice cloud service [ai_diffusion/backend/cloud_client.py:81-108]().
*   **Server**: Manages the lifecycle of the local ComfyUI process, including installation via `uv` and state transitions (e.g., `starting`, `running`, `error`) [ai_diffusion/backend/server.py:55-110]().
*   **ServerMode**: Determines if the server is `managed` (plugin-controlled installation), `external` (user-provided URL), or `cloud` [ai_diffusion/settings.py:18-23]().

### State Management
*   **Model**: The central state container for a specific Krita document. It inherits from `ObservableProperties` to provide reactive UI bindings [ai_diffusion/model/root.py:126-164]().
*   **Job**: A single generation request. Tracked through states: `queued`, `running`, `finished`, or `interrupted` [ai_diffusion/model/jobs.py:30-50]().
*   **JobQueue**: Manages the collection of active and historical jobs for a document [ai_diffusion/model/jobs.py:180-210]().

## Code Entity Mapping

### Natural Language to Code Entity Space: Generation Pipeline
This diagram maps high-level generation concepts to the specific classes and files that implement them.

Title: Generation Pipeline Mapping
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["User Prompt"]
        B["Generation Task"]
        C["AI Model Weights"]
        D["Execution Graph"]
    end

    subgraph "Code Entity Space"
        A --> E["ConditioningInput"]
        E --> F["ai_diffusion/backend/api.py"]
        
        B --> G["WorkflowInput"]
        G --> H["ai_diffusion/backend/api.py"]
        
        C --> I["CheckpointInfo"]
        I --> J["ai_diffusion/backend/client.py"]
        
        D --> K["ComfyWorkflow"]
        K --> L["ai_diffusion/backend/comfy_workflow.py"]
    end
    
    G -- "Built by" --> K
    E -- "Contained in" --> G
```
Sources: [ai_diffusion/backend/api.py:10-40](), [ai_diffusion/backend/client.py:202-233](), [ai_diffusion/backend/comfy_workflow.py:59-71]()

### Natural Language to Code Entity Space: UI & Reactivity
This diagram shows how UI interactions flow into the underlying model using the custom property binding system.

Title: UI Data Flow Mapping
```mermaid
graph TD
    subgraph "UI Layer"
        W1["StyleSelectWidget"]
        W2["SliderSetting"]
        W3["GenerationWidget"]
    end

    subgraph "Reactive Binding (ai_diffusion/model/properties.py)"
        B1["bind()"]
        B2["Property()"]
    end

    subgraph "Data Model (ai_diffusion/model/root.py)"
        M["Model class"]
        M_Style["Model.style"]
        M_Strength["Model.strength"]
    end

    W1 -- "uses" --> B1
    W2 -- "uses" --> B1
    B1 -- "updates" --> M_Style
    B1 -- "updates" --> M_Strength
    M_Style -- "is a" --> B2
    M_Strength -- "is a" --> B2
    
    W3 -- "triggers" --> M_Gen["Model.generate()"]
```
Sources: [ai_diffusion/ui/settings_widgets.py:60-85](), [ai_diffusion/model/root.py:131-147](), [ai_diffusion/model/properties.py:15-50]()

## Implementation Details

### Workflow Building
The transformation of a `WorkflowInput` into a JSON graph for ComfyUI is handled by `workflow.py`.

| Concept | Implementation Class/Function | File Pointer |
| :--- | :--- | :--- |
| Graph Construction | `ComfyWorkflow.add()` | [ai_diffusion/backend/comfy_workflow.py:186-210]() |
| Checkpoint Loading | `load_checkpoint_with_lora()` | [ai_diffusion/backend/workflow.py:112-141]() |
| Image-to-Image | `apply_strength()` | [ai_diffusion/backend/workflow.py:75-82]() |
| Regional Conditioning | `apply_attention_mask()` | [ai_diffusion/backend/workflow.py:450-475]() |

### Resolution & Tiling
To handle large images or specific aspect ratios, the plugin uses a scaling system.

*   **Extent**: A named tuple for `width` and `height` with utility methods for scaling and rounding to multiples [ai_diffusion/image.py:39-114]().
*   **ScaledExtent**: Calculates dimensions that are multiples of 8 (required by most diffusion models) while maintaining aspect ratio [ai_diffusion/backend/resolution.py:15-30]().
*   **TileLayout**: Divides a large image into overlapping tiles for processing when VRAM is limited [ai_diffusion/backend/resolution.py:210-245]().

### Custom Workflow System
Allows users to import their own `.json` graphs from ComfyUI.
*   **CustomWorkflow**: Represents an imported graph [ai_diffusion/model/custom_workflow.py:25-50]().
*   **ParamKind**: Defines types of inputs (string, float, image) that can be exposed to the UI [ai_diffusion/model/custom_workflow.py:80-105]().
*   **WorkflowCollection**: A registry of all available custom workflows [ai_diffusion/model/custom_workflow.py:350-380]().

### Geometry and Bounds
*   **Bounds**: Represents a rectangular area `(x, y, width, height)` [ai_diffusion/image.py:144-222]().
*   **restrict**: Utility to constrain one `Bounds` within another [ai_diffusion/image.py:224-230]().
*   **pad**: Grows bounds by padding while ensuring multiples of a value [ai_diffusion/image.py:184-204]().

Sources: [ai_diffusion/backend/workflow.py:1-110](), [ai_diffusion/backend/comfy_workflow.py:1-100](), [ai_diffusion/model/root.py:1-150](), [ai_diffusion/backend/client.py:1-250](), [ai_diffusion/backend/api.py:1-50](), [ai_diffusion/model/custom_workflow.py:1-150](), [ai_diffusion/image.py:39-230]()