<!-- source: DeepWiki mcp.deepwiki.com · repo Comfy-Org/ComfyUI · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-stable-all.yml](.github/workflows/release-stable-all.yml)
- [.github/workflows/stable-release.yml](.github/workflows/stable-release.yml)
- [.github/workflows/windows_arm64_release_dependencies.yml](.github/workflows/windows_arm64_release_dependencies.yml)
- [.github/workflows/windows_release_dependencies.yml](.github/workflows/windows_release_dependencies.yml)
- [.github/workflows/windows_release_dependencies_manual.yml](.github/workflows/windows_release_dependencies_manual.yml)
- [.github/workflows/windows_release_nightly_pytorch.yml](.github/workflows/windows_release_nightly_pytorch.yml)
- [.github/workflows/windows_release_package.yml](.github/workflows/windows_release_package.yml)
- [README.md](README.md)
- [comfy/cli_args.py](comfy/cli_args.py)
- [comfy/model_management.py](comfy/model_management.py)
- [execution.py](execution.py)
- [folder_paths.py](folder_paths.py)
- [main.py](main.py)
- [server.py](server.py)

</details>



## Purpose and Scope

This page introduces ComfyUI as a graph-based AI workflow system, summarizes its capabilities, and sketches how its application, server, execution, and model-management code fit together. It is a parent page: follow the links below for setup and first-workflow instructions rather than treating this overview as a full tutorial.

For installation methods and initial configuration, see [Installation and Setup](#1.1). For creating a first workflow, see [Quick Start Guide](#1.2). For detailed internals, see [Core Architecture](#2). [README.md:38-45]()

Sources: [README.md:38-45]()

## What is ComfyUI?

ComfyUI is an AI creation engine whose visual node graph lets users compose workflows for image, video, audio, 3D, and text tasks. Workflows can be saved and loaded as JSON, reused through subgraphs and templates, and integrated into applications through a local API. [README.md:38-45](), [README.md:66-80]()

At a high level, a workflow connects operations into a graph: the server accepts work, execution code provides graph and cache components, and model-management code handles device and memory concerns. The sections below identify these relationships without detailing their implementation. [server.py:8-20](), [execution.py:26-50](), [comfy/model_management.py:45-60]()

Sources: [README.md:38-45](), [README.md:66-80](), [server.py:8-20](), [execution.py:26-50](), [comfy/model_management.py:45-60]()

### Design Principles

| Principle | What it means | Codebase pointers |
|---|---|---|
| Graph composition | Workflows are represented and processed using graph-related execution components such as `DynamicPrompt` and `ExecutionList`. | [execution.py:36-44]() |
| Reuse and incremental work | The README highlights reusable subgraphs, workflow templates, and partial graph re-execution. | [README.md:66-70]() |
| Intermediate-result caching | `CacheSet` selects among cache implementations for execution outputs and objects. | [execution.py:109-155]() |
| Hardware-aware execution | `VRAMState` represents memory modes, while device selection accounts for multiple hardware backends. | [comfy/model_management.py:45-60](), [comfy/model_management.py:195-230]() |

Sources: [execution.py:36-44](), [execution.py:109-155](), [comfy/model_management.py:45-60](), [comfy/model_management.py:195-230](), [README.md:66-70]()

## Key Features

### Workflows and Model Support

ComfyUI supports workflows across several media types and lists a broad selection of image, video, audio, 3D, vision, and text-generation model families. Its model-related features include loading complete checkpoints or separate components such as diffusion models, VAEs, text encoders, LoRAs, ControlNets, adapters, and upscalers. [README.md:71-79]()

| Workflow area | Examples listed in the README |
|---|---|
| Image generation and editing | Stable Diffusion, SDXL, Flux, Qwen Image, and other listed models |
| Video | Wan, LTX-Video, HunyuanVideo, Kandinsky 5, and other listed models |
| Audio | ACE-Step, Stable Audio, and Yue 2 |
| 3D and vision | Hunyuan3D, TripoSplat, Depth Anything 3, MoGe, and SAM |
| Text generation | Gemma, Qwen, and Qwen-VL |

This is a representative overview, not a complete compatibility catalog. For model-family details, see [Supported Model Types](#4). [README.md:70-78]()

Sources: [README.md:70-79]()

### Execution, Reuse, and Integration

The README describes asynchronous queueing, partial graph re-execution, smart VRAM and RAM management, model offloading, and quantized-model support. It also highlights reusable subgraphs, workflow templates, App Mode, and API integration. The execution module imports graph, validation, progress, and caching components; the server module imports execution and job-management components. [README.md:66-70](), [execution.py:26-50](), [server.py:8-20]()

For implementation details, see [Server and Execution Engine](#2.1), [Graph Execution System](#2.2), and [Caching System](#2.3). [execution.py:26-50]()

Sources: [README.md:66-70](), [execution.py:26-50](), [server.py:8-20]()

## System Architecture

### High-Level Components

The following diagram maps user-facing concepts to code entities visible in the supplied files. It is an orientation map, not a complete call sequence: the available excerpts show imports and component definitions, not every runtime interaction. [server.py:8-20](), [server.py:62-76](), [execution.py:26-50]()

**Diagram: From workflow interface to backend components**

```mermaid
flowchart LR
    User["Workflow author"] --> Frontend["Visual node graph"]
    Frontend --> ServerModule["server.py"]
    ServerModule --> ExecutionModule["execution.py"]
    ServerModule --> JobFunctions["get_job / get_all_jobs / cancel_job"]
    ExecutionModule --> DynamicPrompt["DynamicPrompt"]
    ExecutionModule --> ExecutionList["ExecutionList"]
    ExecutionModule --> CacheSet["CacheSet"]
    ExecutionModule --> ProgressState["get_progress_state"]
    ExecutionModule --> DeviceManagement["comfy.model_management"]
```

The server module imports `execution`, job functions, and application managers; `execution.py` imports `DynamicPrompt`, `ExecutionList`, caching, validation, and progress components. These links show where to look in the codebase when tracing the broad path from a submitted workflow toward execution and supporting services. [server.py:8-20](), [server.py:62-76](), [execution.py:26-50]()

Sources: [server.py:8-20](), [server.py:62-76](), [execution.py:26-50]()

### Natural Language to Code Entity: Workflow Execution

This view connects user concepts to names that can be searched in the repository. The arrows represent a conceptual relationship; the supplied excerpts do not establish a complete function-by-function call chain. [README.md:66-70](), [server.py:8-20](), [execution.py:26-50]()

**Diagram: Workflow concepts and execution symbols**

```mermaid
flowchart LR
    Workflow["User workflow"] --> Server["server.py"]
    Server --> Jobs["comfy_execution.jobs"]
    Server --> Execution["execution.py"]
    Execution --> PromptGraph["DynamicPrompt"]
    Execution --> ReadyNodes["ExecutionList"]
    Execution --> Validation["comfy_execution.validation"]
    Execution --> Cache["CacheSet"]
    Execution --> Progress["comfy_execution.progress"]
```

Sources: [README.md:66-70](), [server.py:8-20](), [execution.py:26-50](), [execution.py:109-155]()

### Natural Language to Code Entity: Models and Hardware

Model files, device selection, and memory modes are distinct parts of the broader runtime. `folder_paths.py` defines model categories, while `comfy/model_management.py` declares `VRAMState` and provides device-selection functions. The README describes model offloading and quantized-model support as system capabilities. [folder_paths.py:10-45](), [comfy/model_management.py:45-60](), [comfy/model_management.py:195-230](), [README.md:68-79]()

**Diagram: Model and device concepts mapped to code**

```mermaid
flowchart LR
    ModelFiles["Model files"] --> FolderPaths["folder_paths.py"]
    FolderPaths --> Categories["checkpoints / vae / text_encoders / diffusion_models"]
    Runtime["Model execution"] --> ModelManagement["comfy/model_management.py"]
    ModelManagement --> VRAMState["VRAMState"]
    ModelManagement --> DeviceFunction["get_torch_device"]
    DeviceFunction --> Backend["CUDA / XPU / NPU / MLU / MPS / CPU"]
    Runtime --> Offloading["Model offloading"]
```

Sources: [folder_paths.py:10-45](), [comfy/model_management.py:45-60](), [comfy/model_management.py:195-230](), [README.md:68-79]()

## Getting Started

Choose an installation method first, then use the quick-start guide to build and run a workflow. The project README points to desktop and manual local options, while the repository also supports configuration through command-line arguments and extra model-path files. See [Installation and Setup](#1.1) for installation choices, hardware considerations, and configuration details. [README.md:47-60](), [comfy/cli_args.py:63-75](), [main.py:137-145]()

Once ComfyUI is available, see [Quick Start Guide](#1.2) for creating a first workflow, loading checkpoints, connecting nodes, and using workflow templates. [README.md:63-68]()

Sources: [README.md:47-68](), [comfy/cli_args.py:63-75](), [main.py:137-145]()

---

