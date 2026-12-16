<!-- source: DeepWiki mcp.deepwiki.com · repo Comfy-Org/ComfyUI · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/cli_args.py](comfy/cli_args.py)
- [comfy/model_management.py](comfy/model_management.py)
- [execution.py](execution.py)
- [folder_paths.py](folder_paths.py)
- [main.py](main.py)
- [server.py](server.py)

</details>



## Purpose and Scope

This page introduces ComfyUI’s core architecture: how server-facing components connect to graph execution, caching, model and device management, and attention computation. It is an overview; subsystem details are covered in the child pages linked below.

**Sources:** [server.py:8-18](), [execution.py:25-50](), [comfy/model_management.py:32-37]()

---

## Architectural Overview

ComfyUI’s execution layer brings together graph structures, node definitions, input validation, progress reporting, and caching. The server module imports the execution system and job APIs, while model and device management provide infrastructure used by inference workloads. These are connected parts of the workflow, not a single monolithic component. [server.py:8-20](), [execution.py:25-50](), [comfy/model_management.py:32-37]()

### From Workflow Concepts to Code Entities

The diagram maps architectural roles to names that can be searched in the codebase. Arrows indicate subsystem relationships at a high level; they do not assert a specific call sequence. [server.py:8-20](), [execution.py:25-50](), [comfy/model_management.py:32-37]()

**Diagram: Core subsystem map**

```mermaid
flowchart LR
    Client["Workflow client"] --> Server["server.py"]
    Server --> Jobs["comfy_execution.jobs"]
    Server --> Execution["execution"]
    Execution --> Graph["comfy_execution.graph"]
    Execution --> GraphUtils["comfy_execution.graph_utils"]
    Execution --> Validation["comfy_execution.validation"]
    Execution --> Progress["comfy_execution.progress"]
    Execution --> Cache["comfy_execution.caching"]
    Execution --> Nodes["nodes"]
    Execution --> ModelManagement["comfy.model_management"]
    Execution --> Attention["comfy.ops"]
```

**Sources:** [server.py:8-20](), [execution.py:25-50]()

### Execution and Resource Relationships

The execution module imports graph and validation utilities alongside caching and progress components. Model and device management is a separate subsystem, with `VRAMState` and `get_torch_device()` among its visible abstractions. [execution.py:16-50](), [comfy/model_management.py:45-61](), [comfy/model_management.py:195-214]()

**Diagram: Execution building blocks and resource boundary**

```mermaid
flowchart TD
    Prompt["Prompt workflow"] --> DynamicPrompt["DynamicPrompt"]
    DynamicPrompt --> ExecutionList["ExecutionList"]
    ExecutionList --> InputData["get_input_data"]
    InputData --> Validation["validate_node_input"]
    ExecutionList --> CacheSet["CacheSet"]
    ExecutionList --> ProgressState["get_progress_state"]
    ExecutionList --> NodeRegistry["nodes"]
    NodeRegistry --> ModelPatcher["comfy.model_patcher"]
    ModelPatcher --> DeviceSelection["get_torch_device"]
    DeviceSelection --> VRAMPolicy["VRAMState"]
```

**Sources:** [execution.py:16-50](), [execution.py:121-155](), [execution.py:164-180](), [comfy/model_management.py:45-61](), [comfy/model_management.py:195-214]()

---

## Architectural Layers

### Server and API

`server.py` imports `execution`, job-management functions from `comfy_execution.jobs`, and route-related components including `InternalRoutes`, `SubgraphManager`, and `NodeReplaceManager`. It also defines middleware for concerns such as deprecation warnings, response compression, and CORS. For details, see [Server and Execution Engine](#2.1). [server.py:8-20](), [server.py:62-76](), [server.py:127-174]()

**Sources:** [server.py:8-20](), [server.py:62-76](), [server.py:127-174]()

### Graph Execution and Nodes

`execution.py` imports `DynamicPrompt`, `ExecutionList`, graph-building helpers, validation functions, progress handlers, and the node registry. It also distinguishes V3 node inputs through `_ComfyNodeInternal` and `_io.get_finalized_class_inputs`; this connects graph execution to the node interface. For details, see [Graph Execution System](#2.2) and [Node System](#2.4). [execution.py:25-50](), [execution.py:164-180]()

**Sources:** [execution.py:25-50](), [execution.py:164-180]()

### Caching

`CacheSet` selects among null, RAM-pressure, LRU, and classic cache configurations. Its output cache and object cache are initialized separately, allowing execution results and objects to follow distinct cache structures. For details, see [Caching System](#2.3). [execution.py:109-155]()

**Sources:** [execution.py:109-155]()

### Models, Memory, and Devices

Execution imports `comfy.model_management` and `comfy.model_patcher`, while `comfy.model_management` defines VRAM states and device selection. The device-selection logic covers CPU and MPS modes and checks several accelerator backends, including XPU, NPU, and MLU, with CUDA as a fallback. For details, see [Model Management System](#2.5) and [Memory and Device Management](#2.6). [execution.py:16-20](), [comfy/model_management.py:45-61](), [comfy/model_management.py:126-156](), [comfy/model_management.py:195-214]()

**Sources:** [execution.py:16-20](), [comfy/model_management.py:45-61](), [comfy/model_management.py:126-156](), [comfy/model_management.py:195-214]()

### Attention

Attention is part of the model-computation layer rather than the server or graph-orchestration layer. The execution module imports `comfy.model_patcher`, while the dedicated attention mechanisms page documents attention implementation and backends. For details, see [Attention Mechanisms](#2.7). [execution.py:16-20]()

**Sources:** [execution.py:16-20]()

---

## Initialization and Configuration

`main.py` configures logging and imports database and progress-related services. It also conditionally initializes `comfy_aimdo.control` when dynamic VRAM is enabled, and loads extra model-path configurations through `apply_custom_paths()`. These steps establish runtime configuration and services around the core execution components. [main.py:19-39](), [main.py:79-83](), [main.py:137-145]()

The command-line interface defines options for network listening, model paths, device selection, and precision. `folder_paths.py` uses the configured base and models directories to define categories such as checkpoints, text encoders, diffusion models, and VAEs. [comfy/cli_args.py:61-110](), [folder_paths.py:14-38]()

**Sources:** [main.py:19-39](), [main.py:79-83](), [main.py:137-145](), [comfy/cli_args.py:61-110](), [folder_paths.py:14-38]()

---

## Child Pages

- [Server and Execution Engine](#2.1) — Server, API, jobs, middleware, and related systems.
- [Graph Execution System](#2.2) — Prompt graph representation, execution, validation, and progress.
- [Caching System](#2.3) — Cache structures, providers, and execution-result reuse.
- [Node System](#2.4) — Node registration, schemas, and input/output types.
- [Model Management System](#2.5) — Model loading and patching.
- [Memory and Device Management](#2.6) — Memory policies, device selection, and hardware support.
- [Attention Mechanisms](#2.7) — Attention implementations, backends, and runtime options.

**Sources:** [server.py:8-20](), [execution.py:25-50](), [comfy/model_management.py:45-61](), [comfy/model_management.py:195-214]()

---

