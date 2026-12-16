<!-- source: DeepWiki mcp.deepwiki.com · repo Acly/krita-ai-diffusion · page 3 Core Workflow Execution System · fetched 2026-11-19 -->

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

