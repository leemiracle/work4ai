<!-- source: DeepWiki mcp.deepwiki.com · repo Acly/krita-ai-diffusion · page 1 Overview · fetched 2026-11-19 -->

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

