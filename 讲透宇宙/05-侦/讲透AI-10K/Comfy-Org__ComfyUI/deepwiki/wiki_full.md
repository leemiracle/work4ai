# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/update_windows/update.py](.ci/update_windows/update.py)
- [.ci/update_windows/update_comfyui.bat](.ci/update_windows/update_comfyui.bat)
- [.ci/update_windows/update_comfyui_stable.bat](.ci/update_windows/update_comfyui_stable.bat)
- [.github/workflows/release-stable-all.yml](.github/workflows/release-stable-all.yml)
- [.github/workflows/stable-release.yml](.github/workflows/stable-release.yml)
- [.github/workflows/windows_arm64_release_dependencies.yml](.github/workflows/windows_arm64_release_dependencies.yml)
- [.github/workflows/windows_release_dependencies.yml](.github/workflows/windows_release_dependencies.yml)
- [.github/workflows/windows_release_dependencies_manual.yml](.github/workflows/windows_release_dependencies_manual.yml)
- [.github/workflows/windows_release_nightly_pytorch.yml](.github/workflows/windows_release_nightly_pytorch.yml)
- [.github/workflows/windows_release_package.yml](.github/workflows/windows_release_package.yml)
- [README.md](README.md)
- [api_server/services/terminal_service.py](api_server/services/terminal_service.py)
- [api_server/utils/file_operations.py](api_server/utils/file_operations.py)
- [app/app_settings.py](app/app_settings.py)
- [comfy_extras/nodes_webcam.py](comfy_extras/nodes_webcam.py)
- [extra_model_paths.yaml.example](extra_model_paths.yaml.example)
- [tests-unit/folder_paths_test/__init__.py](tests-unit/folder_paths_test/__init__.py)
- [tests-unit/folder_paths_test/filter_by_content_types_test.py](tests-unit/folder_paths_test/filter_by_content_types_test.py)
- [tests-unit/utils/extra_config_test.py](tests-unit/utils/extra_config_test.py)
- [utils/__init__.py](utils/__init__.py)
- [utils/extra_config.py](utils/extra_config.py)

</details>



## Purpose and scope

This page describes the installation choices documented for ComfyUI, the hardware and platform information available in the repository material, and initial model-path configuration. It also explains the provided Windows portable update mechanism. The supplied files do not document `comfy-cli`, individual VRAM command-line flags, or a complete manual installation procedure, so those details are identified as limitations rather than inferred. [README.md:38-45]()

Sources: [README.md:38-45]()

---

## Installation Methods

ComfyUI can be run locally using its desktop application, a Windows portable package, or a manual installation. The README also describes Comfy Cloud as an option for users who do not have suitable local hardware. [README.md:47-61]()

### Installation choices: user-facing methods and code entities

This diagram connects the installation choices named in the README with the repository entities that provide concrete implementation evidence. It does not imply that the listed packaging workflows implement the desktop application or Comfy Cloud. [README.md:47-61]()

**Diagram: Installation choices and repository entities**

```mermaid
flowchart LR
    User["Choose an installation method"]
    User --> Desktop["Desktop Application"]
    User --> Portable["Windows portable package"]
    User --> Manual["Manual Install"]
    User --> Cloud["Comfy Cloud"]
    Portable --> Workflow["windows_release_package.yml"]
    Portable --> Stable["stable-release.yml"]
    Workflow --> Main["ComfyUI/main.py"]
    Stable --> Main
    Manual --> Requirements["requirements.txt"]
    Manual --> Main
    Config["extra_model_paths.yaml"] --> Loader["load_extra_path_config"]
    Loader --> Paths["folder_paths.add_model_folder_path"]
```

Sources: [README.md:47-61](), [.github/workflows/windows_release_package.yml:51-95](), [.github/workflows/stable-release.yml:121-175](), [utils/extra_config.py:6-34]()

### Desktop Application

The desktop application is described as the easiest local option and is available for Windows and macOS. The README directs users to the ComfyUI download page; the supplied repository files do not describe the desktop installer’s internal implementation or dependency setup. [README.md:49-54]()

Sources: [README.md:49-54]()

### Windows Portable Package

The README identifies a portable installation option. The provided Windows packaging workflows show how release artifacts are assembled: they create an embedded Python environment, install dependencies, place the ComfyUI checkout alongside that environment, add Windows support and update files, and archive the resulting directory. [README.md:38-43](), [.github/workflows/windows_release_package.yml:55-95](), [.github/workflows/stable-release.yml:121-168]()

In the standard packaging workflow, the embedded Python archive is unpacked, `pip` is bootstrapped, and cached Python dependencies are installed. The workflow then copies the ComfyUI checkout into the portable directory, adds update and NVIDIA base files, and creates a 7-Zip archive. The workflow runs a CPU quick test and the updater as validation steps. [`.github/workflows/windows_release_package.yml:55-95`]()  
The stable release workflow additionally writes `local-portable` to `ComfyUI/.comfy_environment` and packages release artifacts using the selected release name and architecture inputs. [`.github/workflows/stable-release.yml:152-168`]()

The exact launch-script behavior is not shown in the supplied files. Use the launch files included with the downloaded package rather than assuming a specific batch-file name or invocation. [`.github/workflows/windows_release_package.yml:80-90`]()

Sources: [README.md:38-43](), [.github/workflows/windows_release_package.yml:55-95](), [.github/workflows/stable-release.yml:121-168]()

### Manual Installation

The README says manual installation supports all operating systems and lists NVIDIA, AMD, Intel, Apple Silicon, and Ascend among the hardware types. It does not provide the manual installation commands, Python version requirements, or backend-specific PyTorch instructions in the supplied content. [README.md:55-58]()

For release packaging, the repository workflows install dependencies from `requirements.txt`; that demonstrates a packaging dependency input, not a complete user-facing manual installation procedure. Consult the repository’s current installation instructions for the exact steps and compatible dependency versions. [`.github/workflows/windows_release_dependencies.yml:46-65`]()

Sources: [README.md:55-58](), [.github/workflows/windows_release_dependencies.yml:46-65]()

### comfy-cli

The supplied README and code excerpts do not document `comfy-cli`, its installation command, or its supported operations. No CLI installation steps are specified here to avoid presenting unverified behavior. [README.md:47-61]()

Sources: [README.md:47-61]()

---

## Hardware and Platform Considerations

ComfyUI is described as targeting local consumer hardware and supporting efficient inference, including asynchronous weight streaming. The README states that some large open-source models can run with as little as 4 GB of VRAM and 8 GB of RAM; this is a capability claim, not a universal minimum or guarantee for every model, resolution, or workflow. [README.md:38-43]()

The README lists Windows, Linux, and macOS as supported platforms for local use. Its manual-install description names NVIDIA, AMD, Intel, Apple Silicon, and Ascend hardware. The desktop application is specifically listed for Windows and macOS. [README.md:43-58]()

| Consideration | Information documented in the supplied files |
|---|---|
| Local platforms | Windows, Linux, and macOS |
| Desktop application platforms | Windows and macOS |
| Manual-install hardware types | NVIDIA, AMD, Intel, Apple Silicon, and Ascend |
| Low-memory capability stated in README | Some large open-source models can run with as little as 4 GB VRAM and 8 GB RAM |
| Runtime memory behavior | The README describes smart VRAM and RAM management, model offloading, and asynchronous weight streaming |

[README.md:38-43](), [README.md:66-70]()

The supplied files do not define per-model hardware requirements or explain the behavior of particular VRAM flags such as `--lowvram`, `--novram`, or `--highvram`. Choose a model and workflow with its resource requirements in mind; do not treat the README’s low-memory statement as a guarantee for every workload. [README.md:38-43](), [README.md:66-70]()

Sources: [README.md:38-43](), [README.md:43-58](), [README.md:66-70]()

---

## Directory Structure and Configuration

ComfyUI’s model and asset locations can be extended through `extra_model_paths.yaml`. The example configuration documents categories including checkpoints, LoRAs, VAEs, text encoders, diffusion models, ControlNets, custom nodes, and other asset types. [extra_model_paths.yaml.example:3-42]()

### Extra Model Paths (`extra_model_paths.yaml`)

The example file instructs users to rename it to `extra_model_paths.yaml`. Each top-level configuration can specify a `base_path`, an optional `is_default` value, and folder mappings. The example also shows multi-line folder mappings, such as multiple possible directories for text encoders or diffusion models. [extra_model_paths.yaml.example:1-31]()

`utils.extra_config.load_extra_path_config(yaml_path)` reads the YAML with `yaml.safe_load`, determines the YAML file’s directory, and iterates over its configuration entries. For each non-null configuration, it removes and processes `base_path` and `is_default` if present. It expands user-home and environment-variable markers in `base_path`; a relative base path is resolved relative to the YAML file’s directory. [utils/extra_config.py:6-22]()

For each remaining mapping, the loader splits the configured value on newline characters, skips empty entries, combines each folder path with the configured base path when present, and normalizes the result. It then calls `folder_paths.add_model_folder_path` with the mapping key, resolved path, and `is_default` value. [utils/extra_config.py:23-34]()

**Diagram: YAML configuration to model-folder registration**

```mermaid
flowchart TD
    Example["extra_model_paths.yaml.example"]
    Rename["Rename to extra_model_paths.yaml"]
    Loader["utils.extra_config.load_extra_path_config"]
    Parse["yaml.safe_load"]
    Resolve["Expand base_path and resolve relative paths"]
    Split["Split mapped paths on newlines"]
    Normalize["os.path.normpath"]
    Register["folder_paths.add_model_folder_path"]
    Registry["folder_paths model search paths"]
    Example --> Rename --> Loader --> Parse --> Resolve --> Split --> Normalize --> Register --> Registry
```

Sources: [extra_model_paths.yaml.example:1-42](), [utils/extra_config.py:6-34]()

The example supports paths rooted at a ComfyUI installation or a shared model directory, and includes an `a1111` example for mapping directories from another UI installation. The comments identify `folder_paths.py` as the canonical source for supported keys and extensions. [extra_model_paths.yaml.example:3-4](), [extra_model_paths.yaml.example:45-65]()

The loader’s path-resolution behavior is covered by unit tests for home-directory expansion, environment-variable expansion, and relative `base_path` handling. Those tests also verify that the resolved category and path are passed to `folder_paths.add_model_folder_path`. [tests-unit/utils/extra_config_test.py:84-117](), [tests-unit/utils/extra_config_test.py:120-158](), [tests-unit/utils/extra_config_test.py:161-202]()

Sources: [extra_model_paths.yaml.example:1-65](), [utils/extra_config.py:6-34](), [tests-unit/utils/extra_config_test.py:84-117](), [tests-unit/utils/extra_config_test.py:120-158](), [tests-unit/utils/extra_config_test.py:161-202]()

---

## VRAM and Performance Configuration

The README describes ComfyUI as using smart VRAM and RAM management, model offloading, and asynchronous weight streaming. It also characterizes the engine as optimized for local consumer hardware. [README.md:38-43](), [README.md:66-70]()

The supplied excerpts do not include the startup argument parser or memory-management implementation. Consequently, this page does not assign specific behavior or hardware thresholds to `--lowvram`, `--novram`, `--highvram`, or `--cpu`. For exact flag names and effects, refer to the current startup help and the memory-management documentation rather than relying on unsupported settings here. [README.md:66-70]()

Sources: [README.md:38-43](), [README.md:66-70]()

---

## Maintenance and Updates

### Portable Update Mechanism

The Windows portable package includes update files assembled from the repository’s Windows update directory. The provided `update.py` uses `pygit2` to operate on the ComfyUI repository. [`.github/workflows/windows_release_package.yml:80-85`](), [`.github/workflows/stable-release.yml:156-162`](), [`.ci/update_windows/update.py:1-6`]()

**Diagram: Portable updater flow**

```mermaid
sequenceDiagram
    participant Script as "update.py"
    participant Repo as "pygit2.Repository"
    participant Origin as "origin remote"
    participant Requirements as "requirements.txt"
    Script->>Repo: "Open repository path from argv"
    Script->>Repo: "Stash local changes"
    Script->>Repo: "Create timestamped backup branch"
    Script->>Repo: "Check out master"
    Script->>Origin: "Fetch remote"
    Origin-->>Repo: "Remote branch reference"
    Script->>Repo: "Analyze merge and update branch"
    Script->>Requirements: "Compare requirements with current_requirements.txt"
    alt "Requirements differ"
        Script->>Script: "Run pip install -r requirements.txt"
        Script->>Requirements: "Copy requirements to current_requirements.txt"
    end
```

The updater attempts to stash local changes, creates a timestamped backup branch, checks out `master`, and fetches and merges the remote branch. The `pull` helper handles up-to-date, fast-forward, and normal-merge cases; it raises an assertion if a normal merge has conflicts. [`.ci/update_windows/update.py:8-45`](), [`.ci/update_windows/update.py:47-93`]()

After updating the repository, the script compares the repository’s `requirements.txt` with `current_requirements.txt`. If they differ or the current file is absent, it attempts to install the requirements and then copies the requirements file to the updater’s tracking path. The script also contains logic to replace itself with a changed repository updater and to copy the stable-update batch file when needed. [`.ci/update_windows/update.py:116-163`]()

Sources: [.github/workflows/windows_release_package.yml:80-85](), [.github/workflows/stable-release.yml:156-162](), [.ci/update_windows/update.py:8-45](), [.ci/update_windows/update.py:47-93](), [.ci/update_windows/update.py:116-163]()

### Portable release packaging and validation

The stable release workflow builds portable packages using release inputs such as Python version, architecture, dependency cache tag, and release name. It installs cached dependencies into embedded Python, stages ComfyUI and update files, archives the package, and—when enabled—runs a CPU quick test and the update script. [`.github/workflows/stable-release.yml:7-45`](), [`.github/workflows/stable-release.yml:121-179`]()

The all-portable release workflow invokes the stable workflow for several configurations, including NVIDIA, AMD ROCm, and Intel XPU. These are release packaging configurations; they do not establish the performance or compatibility requirements for every user’s hardware. [`.github/workflows/release-stable-all.yml:11-97`]()

Sources: [.github/workflows/stable-release.yml:7-45](), [.github/workflows/stable-release.yml:121-179](), [.github/workflows/release-stable-all.yml:11-96]()

---

## Setup flow: user actions and code entities

This diagram maps initial configuration actions to the implementation entities visible in the supplied files. The configuration path is shown as a concrete loader-to-registration flow; startup ordering beyond that is not asserted here. [extra_model_paths.yaml.example:1-42](), [utils/extra_config.py:6-34]()

**Diagram: Initial configuration mapped to code entities**

```mermaid
flowchart LR
    User["Configure model locations"]
    User --> YAML["extra_model_paths.yaml"]
    YAML --> Function["utils.extra_config.load_extra_path_config"]
    Function --> SafeLoad["yaml.safe_load"]
    Function --> Resolve["os.path.expandvars and os.path.expanduser"]
    Function --> Register["folder_paths.add_model_folder_path"]
    Register --> SearchPaths["Model and asset search paths"]
    Portable["Windows portable package"]
    Portable --> Main["ComfyUI/main.py"]
    Portable --> Update[".ci/update_windows/update.py"]
```

Sources: [extra_model_paths.yaml.example:1-42](), [utils/extra_config.py:6-34](), [.github/workflows/windows_release_package.yml:55-95](), [.ci/update_windows/update.py:47-49]()

---

## Summary

The supplied repository material documents local installation through the desktop application, Windows portable packages, and manual installation, alongside Comfy Cloud. It identifies supported platforms and hardware families, and describes low-memory operation as a capability without defining model-specific requirements or individual VRAM flags. [README.md:38-61]()

For initial model configuration, `extra_model_paths.yaml` maps asset categories to directories; `load_extra_path_config` resolves those paths and registers them through `folder_paths.add_model_folder_path`. Windows portable updates use `pygit2` to update the checkout and conditionally install changed Python requirements. [extra_model_paths.yaml.example:1-42](), [utils/extra_config.py:6-34](), [.ci/update_windows/update.py:8-45](), [.ci/update_windows/update.py:116-163]()

Sources: [README.md:38-61](), [extra_model_paths.yaml.example:1-42](), [utils/extra_config.py:6-34](), [.ci/update_windows/update.py:8-45](), [.ci/update_windows/update.py:116-163]()

---

# Page: Quick Start Guide

# Quick Start Guide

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
- [blueprints/.glsl/Color_Balance_15.frag](blueprints/.glsl/Color_Balance_15.frag)
- [blueprints/.glsl/Color_Curves_8.frag](blueprints/.glsl/Color_Curves_8.frag)
- [blueprints/Color Balance.json](blueprints/Color Balance.json)
- [blueprints/Color Curves.json](blueprints/Color Curves.json)
- [comfy/latent_formats.py](comfy/latent_formats.py)
- [comfy/ldm/wan/model.py](comfy/ldm/wan/model.py)
- [comfy/model_base.py](comfy/model_base.py)
- [comfy/model_detection.py](comfy/model_detection.py)
- [comfy/sd.py](comfy/sd.py)
- [comfy/supported_models.py](comfy/supported_models.py)
- [comfy/text_encoders/llama.py](comfy/text_encoders/llama.py)
- [comfy_extras/nodes_camera_trajectory.py](comfy_extras/nodes_camera_trajectory.py)
- [comfy_extras/nodes_glsl.py](comfy_extras/nodes_glsl.py)
- [comfy_extras/nodes_painter.py](comfy_extras/nodes_painter.py)
- [comfy_extras/nodes_scail.py](comfy_extras/nodes_scail.py)
- [comfy_extras/nodes_wan.py](comfy_extras/nodes_wan.py)
- [nodes.py](nodes.py)

</details>



## Purpose and scope

This guide introduces the basic ComfyUI workflow: connect typed nodes to pass data from model loading and prompt encoding through image sampling and decoding. It also explains how to start from a pre-built workflow template. ComfyUI presents workflows as visual node graphs and supports reusable templates and subgraphs. [README.md:38-45]() [README.md:66-80]()

Sources: [README.md:38-45]() [README.md:66-80]()

---

## Understanding the Node Graph Interface

A ComfyUI workflow is a graph of operations. Nodes accept inputs and produce outputs; connecting an output to a compatible input passes its value to the next operation. ComfyUI describes its interface as a visual node graph for building and reusing workflows. [README.md:66-69]()

In the Python node implementation, a node can declare input types, output types, and the function that performs its work. For example, `CLIPTextEncode` declares a text input and a `CLIP` input, returns `CONDITIONING`, and sets `FUNCTION` to `encode`. Its `encode` method tokenizes the text and calls `clip.encode_from_tokens_scheduled(tokens)`. [nodes.py:58-79]()

### Basic connection types

| Type | Role in a basic image-generation workflow |
|---|---|
| `CLIP` | Supplies the text encoder used by `CLIPTextEncode`. [nodes.py:60-65]() |
| `CONDITIONING` | Carries the encoded prompt used to guide generation. [nodes.py:67-79]() |
| `MODEL` | Represents the generation model used by the sampling stage. ComfyUI supports loading complete checkpoints and separate model components. [README.md:78]() |
| `LATENT` | Represents image data in the model’s latent space; the VAE converts between latent and image representations. [comfy/latent_formats.py:4-23]() |
| `IMAGE` | Represents pixel-space image data, suitable for image output or further processing. ComfyUI includes tools for image processing and saving generated media. [README.md:78-80]() |

A connection is meaningful because the output type must suit the receiving input. For example, `CLIPTextEncode` produces `CONDITIONING`; its output is not an image or a model. [nodes.py:60-79]()

Sources: [nodes.py:58-79]() [README.md:66-80]() [comfy/latent_formats.py:4-23]()

---

## Blueprints: Pre-Built Workflow Templates

ComfyUI provides reusable workflow templates, alongside reusable subgraphs. The README directs users to the workflow library for maintained templates and identifies workflow templates and subgraphs as reusable workflow features. [README.md:63-70]()

To get started with a template, choose one that matches the task, load it into ComfyUI, and inspect the graph before running it. Follow the connections from inputs to outputs to understand what model components, conditioning, and media operations the workflow expects. Templates can be adapted by changing node inputs and connections; consult the workflow’s visible nodes and controls rather than assuming all templates share the same structure. [README.md:63-70]()

The repository includes a `blueprints/` directory, with examples such as `Color Curves.json` and `Color Balance.json`. These filenames indicate available blueprint examples, but the supplied file excerpts do not show their internal node definitions or UI behavior. [blueprints/Color Curves.json] [blueprints/Color Balance.json]()

| Starting point | When to use it |
|---|---|
| Workflow library template | When you want a maintained, ready-to-run workflow for a task. [README.md:63-70]() |
| Repository blueprint example | When exploring the examples present in the `blueprints/` directory. [blueprints/Color Curves.json] [blueprints/Color Balance.json]() |

Sources: [README.md:63-70]() [blueprints/Color Curves.json] [blueprints/Color Balance.json]()

---

## Creating Your First Workflow: Generation and Loading

A simple text-to-image graph connects a model, prompt conditioning, latent data, and the generation and decoding stages. ComfyUI supports loading complete checkpoints or individual model components, while `CLIPTextEncode` is an implemented node for turning prompt text into conditioning. [README.md:78]() [nodes.py:58-79]()

### Step 1: Load a model

Start with a checkpoint or a compatible model-loading workflow. ComfyUI supports complete checkpoints as well as separate diffusion models, VAEs, and text encoders. Check that the selected model is suitable for the workflow and that the required components are available. [README.md:78]()

### Step 2: Encode a prompt

Use a `CLIPTextEncode` node with a text prompt and a `CLIP` input. The node tokenizes the text and calls `encode_from_tokens_scheduled`, returning `CONDITIONING`. Use a separate prompt-encoding path when the workflow requires distinct positive and negative conditioning. [nodes.py:58-79]()

If the `clip` input is `None`, the node raises an error explaining that the checkpoint may not contain a valid CLIP or text encoder. [nodes.py:75-79]()

### Step 3: Provide latent data

Connect a latent-producing node or another latent source to the generation stage. Latent representations are model-specific: `LatentFormat` defines latent dimensions and scale behavior, including `process_in` and `process_out`. [comfy/latent_formats.py:4-23]()

### Step 4: Connect the generation stage

Connect the model, prompt conditioning, and latent input to the appropriate generation node in the workflow. Ensure that each wire carries the expected type. The README confirms that ComfyUI workflows support image generation and that the engine handles model and memory management, but the supplied excerpts do not include the sampler node’s implementation; consult the node’s own inputs in the running UI. [README.md:66-70]()

### Step 5: Decode and save the result

For latent-based image generation, the workflow needs a VAE decode stage to convert generated latent data into an image. ComfyUI supports separate VAEs and includes built-in saving and media-processing tools. [README.md:78-80]() The supplied excerpts do not include the definitions of specific VAE decode or save node classes, so use the workflow’s available nodes and matching input types when wiring these stages.

### Step 6: Run and iterate

Run the workflow, then adjust prompt text or node parameters and execute again. ComfyUI supports partial graph re-execution and workflow reuse, so changing a part of the graph can be a practical way to iterate without rebuilding the workflow. [README.md:66-70]()

Sources: [README.md:66-80]() [nodes.py:58-79]() [comfy/latent_formats.py:4-23]()

---

### Technical Data Flow and Node Execution Detail

The `CLIPTextEncode` implementation provides a concrete example of the data path inside a node: `encode` receives `clip` and `text`, tokenizes the text using `clip.tokenize(text)`, then returns the result of `clip.encode_from_tokens_scheduled(tokens)` as a one-element output tuple. The declared output type is `CONDITIONING`. [nodes.py:58-79]()

`ConditioningCombine` is another example of node-to-node data transformation. It declares two `CONDITIONING` inputs and returns their concatenation from `combine`. This demonstrates that a graph connection passes values between node operations, while a transformation node can combine values of the same type. [nodes.py:82-94]()

Sources: [nodes.py:58-94]()

---

## Example: Minimal Workflow Shape

A complete workflow can be understood as a sequence of typed stages. The diagram below shows the conceptual connections; it is not a serialized workflow or a guarantee of exact node identifiers. The excerpts establish `CLIPTextEncode`’s `CLIP` input and `CONDITIONING` output, and document support for checkpoints, VAEs, and workflow templates. [nodes.py:58-79]() [README.md:63-70]() [README.md:78-80]()

### Diagram: Prompt and model data flow

```mermaid
flowchart LR
  Checkpoint["Checkpoint or model components"] --> CLIP["CLIP"]
  Checkpoint --> Model["Generation model"]
  Checkpoint --> VAE["VAE"]
  Text["Prompt text"] --> Encode["CLIPTextEncode"]
  CLIP --> Encode
  Encode --> Conditioning["CONDITIONING"]
  Conditioning --> Generate["Generation stage"]
  Model --> Generate
  Latent["Latent input"] --> Generate
  Generate --> LatentResult["Generated latent"]
  LatentResult --> Decode["VAE decode stage"]
  VAE --> Decode
  Decode --> Image["Image output"]
```

Sources: [nodes.py:58-79]() [README.md:78-80]()

---

## Summary

- ComfyUI workflows connect typed node inputs and outputs to form reusable visual graphs. [README.md:66-69]()
- `CLIPTextEncode` converts prompt text to `CONDITIONING` using the supplied `CLIP` model. [nodes.py:58-79]()
- A typical latent image workflow connects a model, conditioning, latent data, and a VAE decode stage; the exact node choices depend on the workflow and model. [README.md:78-80]() [comfy/latent_formats.py:4-23]()
- Start from a workflow-library template or inspect the repository’s `blueprints/` examples, then follow the graph’s actual connections and node inputs. [README.md:63-70]() [blueprints/Color Curves.json] [blueprints/Color Balance.json]()

Sources: [README.md:63-80]() [nodes.py:58-79]() [comfy/latent_formats.py:4-23]() [blueprints/Color Curves.json] [blueprints/Color Balance.json]()

---

## Diagrams Bridging Natural Language to Code Entities

### Diagram 1: Prompt encoding and typed node contract

This diagram links the user-facing action of entering a prompt to the concrete `CLIPTextEncode` class, its `encode` method, and the code-level type names used by its inputs and output. [nodes.py:58-79]()

```mermaid
flowchart LR
  User["User enters prompt text"] --> TextInput["CLIPTextEncode.text"]
  ClipInput["CLIPTextEncode.clip"] --> Encode["CLIPTextEncode.encode"]
  TextInput --> Encode
  Encode --> Tokenize["clip.tokenize"]
  Tokenize --> ScheduledEncode["clip.encode_from_tokens_scheduled"]
  ScheduledEncode --> Output["CONDITIONING"]
```

Sources: [nodes.py:58-79]()

### Diagram 2: Template selection to workflow graph

This diagram connects the user concept of starting from a template to the repository’s workflow-library and blueprint names. The supplied excerpts identify templates and example filenames, but do not expose blueprint internals. [README.md:63-70]() [blueprints/Color Curves.json] [blueprints/Color Balance.json]()

```mermaid
flowchart LR
  User["User chooses a workflow starting point"] --> Library["Workflow library templates"]
  User --> BlueprintDirectory["blueprints/"]
  BlueprintDirectory --> Curves["Color Curves.json"]
  BlueprintDirectory --> Balance["Color Balance.json"]
  Library --> Workflow["Reusable ComfyUI workflow"]
  Curves --> Workflow
  Balance --> Workflow
  Workflow --> Graph["Visual node graph"]
```

Sources: [README.md:63-70]() [blueprints/Color Curves.json] [blueprints/Color Balance.json]()

---

# Page: Core Architecture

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

# Page: Server and Execution Engine

# Server and Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/asset_export.py](app/asset_export.py)
- [app/assets/services/asset_management.py](app/assets/services/asset_management.py)
- [app/assets/services/schemas.py](app/assets/services/schemas.py)
- [app/governance.py](app/governance.py)
- [app/node_replace_manager.py](app/node_replace_manager.py)
- [comfy/cli_args.py](comfy/cli_args.py)
- [comfy/model_management.py](comfy/model_management.py)
- [comfy_execution/jobs.py](comfy_execution/jobs.py)
- [comfy_extras/nodes_text.py](comfy_extras/nodes_text.py)
- [execution.py](execution.py)
- [folder_paths.py](folder_paths.py)
- [main.py](main.py)
- [server.py](server.py)
- [tests-unit/asset_export_test/__init__.py](tests-unit/asset_export_test/__init__.py)
- [tests-unit/asset_export_test/test_asset_export.py](tests-unit/asset_export_test/test_asset_export.py)
- [tests-unit/assets_test/services/test_export_files.py](tests-unit/assets_test/services/test_export_files.py)
- [tests-unit/governance_test/test_apply_disabled_nodes.py](tests-unit/governance_test/test_apply_disabled_nodes.py)
- [tests-unit/governance_test/test_initialize.py](tests-unit/governance_test/test_initialize.py)
- [tests-unit/governance_test/test_load_disabled_nodes.py](tests-unit/governance_test/test_load_disabled_nodes.py)
- [tests-unit/governance_test/test_pack_digest.py](tests-unit/governance_test/test_pack_digest.py)
- [tests-unit/governance_test/test_pack_gate.py](tests-unit/governance_test/test_pack_gate.py)
- [tests-unit/governance_test/test_verify.py](tests-unit/governance_test/test_verify.py)
- [tests-unit/requirements.txt](tests-unit/requirements.txt)
- [tests/execution/test_disabled_nodes.py](tests/execution/test_disabled_nodes.py)
- [tests/execution/test_jobs.py](tests/execution/test_jobs.py)
- [utils/ed25519.py](utils/ed25519.py)

</details>



## Purpose and Scope

This page describes the server and execution-engine components visible in the supplied code excerpts: server middleware and manager dependencies, execution-side input and cache structures, job-status helpers, and the startup configuration relevant to the server. The excerpts do not include the definitions of `PromptServer`, `PromptQueue`, `prompt_worker`, or the route-registration and handler implementations. Those details are therefore identified as implementation boundaries rather than inferred. [server.py:1-79](), [execution.py:1-50](), [main.py:1-42]()

Sources: [server.py:1-79](), [execution.py:1-50](), [main.py:1-42]()

---

## Architecture Overview

The visible code establishes three connected areas:

- `server.py` imports `execution`, job helpers from `comfy_execution.jobs`, route support from `InternalRoutes`, and server-side managers including `SubgraphManager` and `NodeReplaceManager`. [server.py:8-20](), [server.py:62-70]()
- `execution.py` imports graph, validation, progress, caching, and asset-enrichment components. It defines execution result and cache structures and begins the input-resolution implementation. [execution.py:26-50](), [execution.py:57-60](), [execution.py:121-184]()
- `main.py` initializes application configuration and imports execution-progress state helpers, but the supplied excerpt does not show server construction, worker creation, or the application run loop. [main.py:27-42]()

### System Component Interaction Mapping

**Diagram: Server, jobs, and execution code entities**

```mermaid
graph LR
    Client["Client"] --> Server["server.py"]
    Server --> JobHelpers["comfy_execution.jobs"]
    Server --> ExecutionModule["execution.py"]
    Server --> InternalRoutes["InternalRoutes"]
    Server --> ReplaceManager["NodeReplaceManager"]
    Server --> SubgraphManager["SubgraphManager"]
    ExecutionModule --> DynamicPrompt["DynamicPrompt"]
    ExecutionModule --> ExecutionList["ExecutionList"]
    ExecutionModule --> CacheSet["CacheSet"]
```

Sources: [server.py:8-20](), [server.py:62-70](), [execution.py:26-50](), [execution.py:121-155]()

### Natural Language to Code Entity Map

**Diagram: Named server responsibilities and their visible code entities**

```mermaid
graph TB
    API["HTTP and WebSocket server"] --> ServerFile["server.py"]
    JobLifecycle["Job status and normalization"] --> JobsFile["comfy_execution/jobs.py"]
    InternalEndpoints["Internal route integration"] --> InternalRoutes["InternalRoutes"]
    NodeCompatibility["Node replacement"] --> ReplaceManager["NodeReplaceManager"]
    WorkflowGrouping["Subgraph management"] --> SubgraphManager["SubgraphManager"]
```

Sources: [server.py:11-20](), [server.py:62-70](), [comfy_execution/jobs.py:1-4](), [app/node_replace_manager.py:29-35]()

---

## PromptServer

`server.py` imports `aiohttp` and `aiohttp.web`, along with modules and managers used by the server layer. The excerpt does not show the `PromptServer` class definition, its constructor, application setup, route registration, or the code that starts the listener. [server.py:33-35](), [server.py:62-79]()

The server imports job lookup, enumeration, validation, and cancellation helpers from `comfy_execution.jobs`. It also imports `InternalRoutes`, `NodeReplaceManager`, and `SubgraphManager`, indicating that these components are integrated at the server boundary; the shown lines do not establish the route paths or invocation sequence. [server.py:11-20](), [server.py:62-70]()

Sources: [server.py:11-20](), [server.py:33-35](), [server.py:62-79]()

### Middleware Layer

The visible middleware functions are defined in `server.py`:

| Middleware or helper | Behavior shown in the excerpt |
|---|---|
| `deprecation_warning` | Warns once per unique request path when the path begins with `/scripts/ui` or `/extensions/core/`, then calls the next handler. [server.py:124-143]() |
| `compress_body` | Enables response compression when the client accepts gzip and the response is a non-empty `application/json` or `text/plain` response. [server.py:146-156]() |
| `create_cors_middleware` | Creates middleware that answers `OPTIONS` requests directly and adds CORS headers to responses. [server.py:159-174]() |
| `is_loopback` | Checks whether an IP address or resolved host address is loopback. The excerpt shows the helper, but not the middleware that may use it. [server.py:177-200]() |

`cache_control` is imported from `middleware.cache_middleware`; the supplied excerpt does not show where it is installed or which response paths it affects. [server.py:75-76]()

Sources: [server.py:124-200](), [server.py:75-76]()

### HTTP and WebSocket API

The server imports `aiohttp.web`, `BinaryEventTypes`, and the execution and job modules. These imports establish dependencies but do not, by themselves, document concrete endpoint behavior or the WebSocket message protocol. [server.py:8-10](), [server.py:33-35](), [server.py:69-70]()

`valid_workflow_metadata` accepts a dictionary from `workflow_metadata` only when its serialized JSON is at most 256 bytes; otherwise it returns `None`. `workflow_metadata_from_prompt` can derive a `workflow_id` from `extra_data["extra_pnginfo"]["workflow"]["id"]` and pass it through the same validation. [server.py:82-110]()

The excerpt also defines `send_socket_catch_exception`, which awaits a supplied send function and logs selected connection and client errors instead of propagating them. The WebSocket handler that calls it is not included in the supplied lines. [server.py:118-122]()

Sources: [server.py:69-70](), [server.py:82-122]()

### Internal Routes

`server.py` imports `InternalRoutes` from `api_server.routes.internal.internal_routes`. The excerpt does not show construction of this class or the routes it registers. [server.py:69-70]()

`NodeReplaceManager.add_routes` registers a `GET` route named `/node_replacements`; its handler serializes the manager’s mappings with `as_dict()` and returns them as JSON. [app/node_replace_manager.py:113-123]()

Sources: [server.py:69-70](), [app/node_replace_manager.py:113-123]()

---

## PromptQueue

The supplied excerpts do not include a `PromptQueue` definition or its enqueue, dequeue, priority, running-state, or history methods. `server.py` imports job-related helpers, but those are not evidence of the queue’s internal implementation. [server.py:11-20]()

The server defines `_remove_sensitive_from_queue`, which returns each queue item truncated to its first five elements. Its docstring identifies the removed item at index 5 as sensitive data; the excerpt does not show which endpoint calls this helper or the queue tuple’s complete schema. [server.py:113-115]()

Sources: [server.py:11-20](), [server.py:113-115]()

---

## Execution Engine and Graph Traversal

`execution.py` imports `DynamicPrompt`, `ExecutionList`, graph-input helpers, `GraphBuilder`, loop and input validation functions, progress handlers, and cache-provider interfaces. These imports identify the engine’s collaborating components; the supplied excerpt does not show the main execution loop or the construction and traversal of an `ExecutionList`. [execution.py:26-50]()

### Input Resolution and Change Detection

`get_input_data` determines whether a node class is a V3 internal node, obtains its `INPUT_TYPES`, and finalizes V3 inputs when applicable. It iterates through submitted inputs and uses `get_input_info` to determine input metadata. For a linked input, if no `execution_list` is available—or the input is considered lazily evaluated—the shown branch records that input as missing and continues. [execution.py:164-184]()

`IsChangedCache.get` memoizes change checks by node ID. It looks up the node’s class through `nodes.NODE_CLASS_MAPPINGS`, checks for an overridden V3 `fingerprint_inputs` method or a legacy `IS_CHANGED` method, and invokes the selected method when present. Exceptions during this check are logged and represented as `NaN`. [execution.py:65-107]()

Sources: [execution.py:65-107](), [execution.py:164-184]()

### CacheSet

`CacheSet` initializes separate output and object caches. Its output cache is selected by `CacheType`: `NONE` uses `NullCache`, `RAM_PRESSURE` uses `RAMPressureCache`, `LRU` uses `LRUCache`, and the default path uses `HierarchicalCache`. The object cache is hierarchical for the Classic, LRU, and RAM-pressure configurations. [execution.py:114-155]()

The output-cache key strategy is `CacheKeySetInputSignature`; the object-cache strategy is `CacheKeySetID`. Hierarchical output caches, LRU output caches, and RAM-pressure output caches are configured with providers enabled. [execution.py:139-150]()

**Diagram: `CacheSet` selection and cache components**

```mermaid
graph TD
    CacheSet["CacheSet"] --> CacheType["CacheType"]
    CacheType --> Classic["init_classic_cache"]
    CacheType --> LRU["init_lru_cache"]
    CacheType --> RAM["init_ram_cache"]
    CacheType --> NoneCache["init_null_cache"]
    Classic --> OutputHierarchy["HierarchicalCache"]
    LRU --> OutputLRU["LRUCache"]
    RAM --> OutputPressure["RAMPressureCache"]
    NoneCache --> OutputNull["NullCache"]
    Classic --> ObjectHierarchy["HierarchicalCache for objects"]
```

Sources: [execution.py:114-155]()

### Execution Result Types

`ExecutionResult` defines `SUCCESS`, `FAILURE`, and `PENDING`. `CacheEntry` stores a UI dictionary and an output list. These definitions are visible in the excerpt; the code that assigns these values during a full prompt run is not included. [execution.py:57-60](), [execution.py:109-112]()

Sources: [execution.py:57-60](), [execution.py:109-112]()

---

## Jobs API and Status Tracking

`comfy_execution.jobs` documents helper functions for the `/api/jobs` endpoint. `JobStatus` defines `pending`, `in_progress`, `completed`, `failed`, and `cancelled`. Separate cancellation classifications distinguish running, pending, terminal, and unknown jobs. [comfy_execution/jobs.py:1-4](), [comfy_execution/jobs.py:12-31]()

`validate_job_id` requires a string in canonical lowercase, hyphenated UUID form and returns it unchanged; invalid values raise `ValueError`. The helper’s documentation explains that IDs are compared verbatim for history, WebSocket events, and interrupt matching. [comfy_execution/jobs.py:34-50]()

Output helpers normalize job outputs, including converting strings with recognized 3D extensions into output-file dictionaries and filtering `None` items from output lists. `is_previewable` recognizes the declared preview media types, video/audio formats, and supported 3D or text file extensions. [comfy_execution/jobs.py:53-82](), [comfy_execution/jobs.py:85-110](), [comfy_execution/jobs.py:142-170]()

`server.py` imports `get_job`, `get_all_jobs`, `get_job_create_times`, `validate_job_id`, and `cancel_job`, along with the pending and running cancellation constants. The route handlers that call these functions are not shown. [server.py:11-20]()

Sources: [comfy_execution/jobs.py:1-50](), [comfy_execution/jobs.py:53-110](), [comfy_execution/jobs.py:142-170](), [server.py:11-20]()

### Job Lifecycle Mapping

**Diagram: Job concepts and code helpers**

```mermaid
graph LR
    JobStatus["JobStatus"] --> Pending["PENDING"]
    JobStatus --> Progress["IN_PROGRESS"]
    JobStatus --> Completed["COMPLETED"]
    JobStatus --> Failed["FAILED"]
    JobStatus --> Cancelled["CANCELLED"]
    JobLookup["server.py imports"] --> GetJob["get_job"]
    JobLookup --> GetAllJobs["get_all_jobs"]
    JobLookup --> CancelJob["cancel_job"]
    JobLookup --> Validate["validate_job_id"]
    Normalize["Output normalization"] --> NormalizeOutputs["normalize_outputs"]
    Normalize --> Previewable["is_previewable"]
```

Sources: [comfy_execution/jobs.py:23-50](), [comfy_execution/jobs.py:85-110](), [comfy_execution/jobs.py:142-170](), [server.py:11-20]()

---

## Execution Thread (`prompt_worker`)

The supplied excerpts do not show a `prompt_worker` definition, thread creation, or the code that transfers work from a queue to the execution engine. `main.py` imports execution-progress helpers, but the shown startup lines do not establish a worker-thread lifecycle. [main.py:27-42]()

The visible startup logic does initialize dynamic VRAM control when `enables_dynamic_vram()` is true. This is configuration behavior, not evidence of how prompt execution is scheduled. [main.py:79-83]()

Sources: [main.py:27-42](), [main.py:79-83]()

---

## NodeReplaceManager and SubgraphManager

`server.py` imports both `NodeReplaceManager` and `SubgraphManager`. The supplied server excerpt does not show where instances are created, how they are populated, or how `SubgraphManager` participates in request handling. [server.py:62-70]()

### NodeReplaceManager

`NodeReplaceManager` stores replacement registrations under the old node ID. `register` ignores a duplicate mapping when the same old and new IDs are already registered. `get_replacement` returns the registered list for an old ID, and `has_replacement` tests whether that ID has a registration. [app/node_replace_manager.py:29-59]()

`apply_replacements` scans prompt nodes that have `class_type` and `inputs`. It identifies node types missing from `nodes.NODE_CLASS_MAPPINGS` that have replacements registered, tracks incoming links, and applies the first replacement if the replacement node type is available. Input mappings can copy old inputs or set literal values. Output mappings update the output index in downstream linked inputs. [app/node_replace_manager.py:61-112]()

`as_dict` serializes replacement registrations. `add_routes` exposes this serialized representation at `GET /node_replacements`. [app/node_replace_manager.py:113-123]()

**Diagram: Node replacement path**

```mermaid
flowchart TD
    Prompt["prompt"] --> Scan["apply_replacements"]
    Scan --> MissingType["class_type absent from NODE_CLASS_MAPPINGS"]
    MissingType --> Registered["has_replacement"]
    Registered --> Available["new_node_id present in NODE_CLASS_MAPPINGS"]
    Available --> NewStruct["copy_node_struct and replace class_type"]
    NewStruct --> Inputs["Apply input_mapping"]
    Inputs --> Outputs["Apply output_mapping to linked inputs"]
    Manager["NodeReplaceManager"] --> Scan
    Manager --> Route["GET /node_replacements"]
    Route --> Serialize["as_dict"]
```

Sources: [app/node_replace_manager.py:19-26](), [app/node_replace_manager.py:29-59](), [app/node_replace_manager.py:61-123]()

### SubgraphManager

`SubgraphManager` is imported by `server.py` from `app.subgraph_manager`. The supplied files do not include its implementation or any call sites beyond the import, so its registration, storage, and route behavior cannot be detailed from this excerpt. [server.py:62-70]()

Sources: [server.py:62-70]()

---

## Summary

The visible implementation shows the server’s middleware helpers, its imports of job and manager components, job ID and output-normalization utilities, execution-side input and change-detection logic, and the cache strategies exposed by `CacheSet`. [server.py:11-20](), [server.py:124-200](), [comfy_execution/jobs.py:23-50](), [execution.py:65-107](), [execution.py:121-184]()

The supplied excerpts do not include enough implementation to document `PromptServer` construction, `PromptQueue` internals, route-handler behavior for the broader REST API, WebSocket event production, `prompt_worker`, or `SubgraphManager` internals. Those details should be added only with the corresponding definitions and call sites available. [server.py:1-79](), [main.py:27-42](), [execution.py:1-50]()

Sources: [server.py:1-79](), [comfy_execution/jobs.py:1-50](), [execution.py:57-60](), [execution.py:121-184](), [main.py:27-42]()

---

# Page: Graph Execution System

# Graph Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/api/routes.py](app/assets/api/routes.py)
- [app/assets/lifecycle.py](app/assets/lifecycle.py)
- [app/assets/manager.py](app/assets/manager.py)
- [comfy/memory_management.py](comfy/memory_management.py)
- [comfy/model_prefetch.py](comfy/model_prefetch.py)
- [comfy/pinned_memory.py](comfy/pinned_memory.py)
- [comfy_api/latest/__init__.py](comfy_api/latest/__init__.py)
- [comfy_api/latest/_caching.py](comfy_api/latest/_caching.py)
- [comfy_execution/cache_provider.py](comfy_execution/cache_provider.py)
- [comfy_execution/caching.py](comfy_execution/caching.py)
- [comfy_execution/graph.py](comfy_execution/graph.py)
- [comfy_execution/validation.py](comfy_execution/validation.py)
- [comfy_extras/nodes_logic.py](comfy_extras/nodes_logic.py)
- [comfy_extras/nodes_loop.py](comfy_extras/nodes_loop.py)
- [comfy_extras/nodes_math.py](comfy_extras/nodes_math.py)
- [comfy_extras/nodes_primitive.py](comfy_extras/nodes_primitive.py)
- [comfy_extras/nodes_toolkit.py](comfy_extras/nodes_toolkit.py)
- [tests-unit/assets_test/services/test_batched_marking.py](tests-unit/assets_test/services/test_batched_marking.py)
- [tests-unit/assets_test/services/test_manager_isolated.py](tests-unit/assets_test/services/test_manager_isolated.py)
- [tests-unit/assets_test/test_crud.py](tests-unit/assets_test/test_crud.py)
- [tests-unit/comfy_extras_test/nodes_loop_test.py](tests-unit/comfy_extras_test/nodes_loop_test.py)
- [tests-unit/comfy_extras_test/nodes_math_test.py](tests-unit/comfy_extras_test/nodes_math_test.py)
- [tests-unit/comfy_extras_test/nodes_toolkit_test.py](tests-unit/comfy_extras_test/nodes_toolkit_test.py)
- [tests-unit/execution_test/dynamic_inputs_test.py](tests-unit/execution_test/dynamic_inputs_test.py)
- [tests-unit/execution_test/loop_validation_test.py](tests-unit/execution_test/loop_validation_test.py)
- [tests-unit/execution_test/test_cache_provider.py](tests-unit/execution_test/test_cache_provider.py)
- [tests-unit/execution_test/test_execution_list.py](tests-unit/execution_test/test_execution_list.py)
- [tests-unit/execution_test/test_nested_loop_execution.py](tests-unit/execution_test/test_nested_loop_execution.py)
- [tests-unit/execution_test/validate_node_input_test.py](tests-unit/execution_test/validate_node_input_test.py)
- [tests/execution/test_execution.py](tests/execution/test_execution.py)

</details>



## Purpose and Scope

This page describes how ComfyUI represents a submitted prompt at runtime, discovers node dependencies, supports lazy inputs and dynamically added nodes, and exposes progress updates. The available source excerpts show `DynamicPrompt`, the beginning of `TopologicalSort`, input metadata lookup, cache-key ancestry, and the progress API; they do not show the complete execution loop or the implementations of `ExecutionList`, input validation, or `GraphBuilder`. [comfy_execution/graph.py:23-168](), [comfy_execution/caching.py:83-149](), [comfy_api/latest/__init__.py:34-84]()

Sources: [comfy_execution/graph.py:23-168](), [comfy_execution/caching.py:83-149](), [comfy_api/latest/__init__.py:34-84]()

## System Overview

| Concern | Code entity | Role supported by the available source |
|---|---|---|
| Runtime prompt representation | `DynamicPrompt` | Resolves node information across original, ephemeral, and overridden nodes; tracks ephemeral-node parent and display IDs. [comfy_execution/graph.py:23-70]() |
| Dependency ordering | `TopologicalSort` | Maintains pending nodes, blocking counts, blocker relationships, and external-block state. [comfy_execution/graph.py:117-125]() |
| Input metadata | `get_input_info()` | Looks up a named input in required, optional, or hidden input definitions and returns its type and options. [comfy_execution/graph.py:75-115]() |
| Lazy-input dependency discovery | `TopologicalSort.add_node()` | Begins examining node inputs while traversing the graph; the provided excerpt ends before the full lazy-input logic. [comfy_execution/graph.py:153-168]() |
| Cache signatures | `CacheKeySetInputSignature` | Builds node signatures using ordered ancestry and immediate-node input details. [comfy_execution/caching.py:83-149]() |
| Progress API | `ComfyAPI_latest.Execution.set_progress()` | Resolves a node ID from execution context when possible, converts preview inputs, and updates progress state. [comfy_api/latest/__init__.py:34-84]() |
| Graph-building reference | `GraphBuilder` | Imported by an execution test; its implementation is not included in the provided source excerpt. [tests/execution/test_execution.py:18-18]() |

Sources: [comfy_execution/graph.py:23-168](), [comfy_execution/caching.py:83-149](), [comfy_api/latest/__init__.py:34-84](), [tests/execution/test_execution.py:18-18]()

### Execution Flow and Code Entities

The diagram connects the execution concepts to symbols visible in the supplied code. It intentionally does not imply details about prompt submission, node invocation, or an `ExecutionList` implementation that are not present in the excerpts. [comfy_execution/graph.py:23-168](), [comfy_api/latest/__init__.py:34-84]()

**Diagram: Runtime graph concepts mapped to code symbols**

```mermaid
flowchart TD
  Prompt["original_prompt"]
  DP["DynamicPrompt"]
  TS["TopologicalSort"]
  GI["get_input_info"]
  Cache["CacheKeySetInputSignature"]
  Progress["ComfyAPI_latest.Execution.set_progress"]
  State["get_progress_state().update_progress"]

  Prompt --> DP
  DP --> TS
  TS --> GI
  DP --> Cache
  Progress --> State
```

Sources: [comfy_execution/graph.py:23-70,75-115,117-168](), [comfy_execution/caching.py:83-149](), [comfy_api/latest/__init__.py:34-84]()

## DynamicPrompt: Mutable Graph Representation

`DynamicPrompt` wraps the submitted prompt without requiring runtime additions or replacements to mutate the original prompt. Its constructor retains `original_prompt` and initializes dictionaries for node overrides and ephemeral graph data. [comfy_execution/graph.py:23-32]()

Node lookup through `get_node(node_id)` uses this precedence: `node_overrides`, then `ephemeral_prompt`, then `original_prompt`. If none contains the ID, it raises `NodeNotFoundError`. `has_node()` checks the original and ephemeral prompts; it does not include `node_overrides` in that membership test. [comfy_execution/graph.py:34-50]()

| Member | Purpose |
|---|---|
| `original_prompt` | Stores the original submitted node mapping. [comfy_execution/graph.py:23-26]() |
| `node_overrides` | Stores runtime replacements consulted first by `get_node()`. [comfy_execution/graph.py:27-46]() |
| `ephemeral_prompt` | Stores nodes added during execution and consulted after overrides. [comfy_execution/graph.py:29-40,51-54]() |
| `ephemeral_parents` | Associates an ephemeral node with its parent; `get_real_node_id()` follows this mapping until it reaches a non-ephemeral ID. [comfy_execution/graph.py:30-31,51-62]() |
| `ephemeral_display` | Associates an ephemeral node with a display ID; `get_display_node_id()` follows the mapping until it reaches a non-ephemeral display ID. [comfy_execution/graph.py:31,51-54,64-67]() |

`override_node()` rejects an ID that `has_node()` does not recognize, then records the replacement. `add_ephemeral_node()` records the node data, parent ID, and display ID. `all_node_ids()` returns the union of original and ephemeral node IDs, while `get_original_prompt()` returns the original mapping. [comfy_execution/graph.py:43-73]()

Sources: [comfy_execution/graph.py:23-73]()

### Dynamic graph identity

Ephemeral nodes can retain a relationship to a parent node and a display node. `get_real_node_id()` and `get_display_node_id()` repeatedly follow their respective mappings, so nested mappings resolve to the outermost ID reachable through the chain. [comfy_execution/graph.py:51-67]()

**Diagram: `DynamicPrompt` node lookup and identity mappings**

```mermaid
flowchart LR
  Request["get_node(node_id)"]
  Override["node_overrides"]
  Ephemeral["ephemeral_prompt"]
  Original["original_prompt"]
  Missing["NodeNotFoundError"]

  Request --> Override
  Override -->|"not present"| Ephemeral
  Ephemeral -->|"not present"| Original
  Original -->|"not present"| Missing

  EphemeralNode["ephemeral node ID"]
  ParentMap["ephemeral_parents"]
  DisplayMap["ephemeral_display"]
  RealID["get_real_node_id"]
  DisplayID["get_display_node_id"]

  EphemeralNode --> ParentMap --> RealID
  EphemeralNode --> DisplayMap --> DisplayID
```

Sources: [comfy_execution/graph.py:34-67]()

## ExecutionList and Topological Sorting

### `TopologicalSort` state

The provided source defines `TopologicalSort` with a reference to `dynprompt` and state for graph traversal and readiness: `pendingNodes`, `blockCount`, `blocking`, `externalBlocks`, `externalBlockResults`, and an `asyncio.Event` named `unblockedEvent`. The excerpt does not include a definition of `ExecutionList`, so this page does not equate that class with `TopologicalSort` or describe its state transitions. [comfy_execution/graph.py:117-125]()

| State | Meaning indicated by the source |
|---|---|
| `pendingNodes` | Nodes currently tracked by the sorter. [comfy_execution/graph.py:117-121]() |
| `blockCount` | Number of direct blockers for a node. [comfy_execution/graph.py:120-122]() |
| `blocking` | Mapping of nodes to nodes they block. [comfy_execution/graph.py:121-123]() |
| `externalBlocks` and `externalBlockResults` | State for external blocks and their results. [comfy_execution/graph.py:123-124]() |
| `unblockedEvent` | Async event used by the sorter. [comfy_execution/graph.py:125-125]() |

Sources: [comfy_execution/graph.py:117-125]()

### Input metadata during dependency analysis

`TopologicalSort.get_input_info(unique_id, input_name)` gets the node through `dynprompt`, resolves its class through `nodes.NODE_CLASS_MAPPINGS`, and calls the class’s `INPUT_TYPES()`. For classes derived from `_ComfyNodeInternal`, it first finalizes the inputs with `_io.get_finalized_class_inputs(valid_inputs, node["inputs"])`. It then delegates the named-input lookup to the module-level `get_input_info()`. [comfy_execution/graph.py:127-133]()

The module-level `get_input_info()` searches the `required`, `optional`, and `hidden` categories. If the input is not found, it returns `(None, None, None)`; otherwise it returns the input type, category, and optional extra-info mapping. [comfy_execution/graph.py:75-115]()

Sources: [comfy_execution/graph.py:75-115,127-133]()

### Strong links and node discovery

`make_input_strong_link(to_node_id, to_input)` checks that the destination input exists and is a link, raising `NodeInputError` when either condition fails. It extracts the source node ID and socket, then delegates to `add_strong_link()`. [comfy_execution/graph.py:135-143]()

`add_strong_link()` adds the source node if it is not already cached. It records the source-to-destination blocking relationship and increments the destination’s `blockCount` when that relationship is new. The beginning of `add_node()` shows that it uses a worklist, skips nodes already in `pendingNodes`, initializes per-node blocking state, and starts iterating the node’s inputs. [comfy_execution/graph.py:145-168]()

The remainder of `add_node()` is not present in the supplied excerpt. Therefore, details about its complete traversal, lazy-input handling, cache interaction, cycle handling, or any `ExecutionList` scheduling behavior are not asserted here. [comfy_execution/graph.py:153-168]()

Sources: [comfy_execution/graph.py:135-168]()

### Cache ancestry is separate from execution ordering

`CacheKeySetInputSignature` constructs signatures by obtaining ordered ancestry, adding the node’s immediate signature, and then adding immediate signatures for its ancestors. The ancestry traversal sorts input names and records each linked ancestor once, assigning it a deterministic index. For linked inputs, an immediate signature records the ancestor index and socket; for constants, it records the input value. [comfy_execution/caching.py:83-149]()

This is cache-key construction, not evidence of the execution scheduler’s exact ordering algorithm. In particular, the provided excerpts do not establish that `ExecutionList` is a class in `graph.py` or that it is a “logical extension” of `TopologicalSort`. [comfy_execution/caching.py:83-149](), [comfy_execution/graph.py:117-168]()

Sources: [comfy_execution/caching.py:83-149](), [comfy_execution/graph.py:117-168]()

## Input Metadata and Validation

### Input Schema Extraction via `get_input_info`

`get_input_info(class_def, input_name, valid_inputs)` extracts the declared type, category, and extra options for an input. If `valid_inputs` is omitted or falsey, it uses `class_def.INPUT_TYPES()`. It searches the `required`, `optional`, and `hidden` categories in that order. When an input is found, the first element of its definition is treated as the input type and the second element, when present, as extra information; otherwise the extra-information value is an empty dictionary. [comfy_execution/graph.py:75-115]()

### Input validation boundary

The supplied file list includes `comfy_execution/validation.py` and validation-focused tests, but their contents and line numbers were not provided. The available excerpts therefore do not support claims about strictness modes, type-matching rules, exception formats, or the exact call site that validates inputs before execution. [comfy_execution/graph.py:75-115]()

Sources: [comfy_execution/graph.py:75-115]()

## Lazy Evaluation

The code excerpt shows that `TopologicalSort.add_node()` iterates through a node’s inputs, but it ends before the input-processing logic is visible. The supplied `nodes_logic.py` excerpt does show nodes declaring lazy inputs and implementing `check_lazy_status()`: `BranchNode` selects an autogrow input, while `SwitchNode` and `SoftSwitchNode` declare lazy `on_true` and `on_false` inputs. [comfy_execution/graph.py:153-168](), [comfy_extras/nodes_logic.py:86-116](), [comfy_extras/nodes_logic.py:125-155](), [comfy_extras/nodes_logic.py:158-182]()

These node definitions demonstrate that lazy inputs are part of the node API, but the provided excerpts do not show the executor’s full mechanism for requesting, evaluating, or adding their dependencies. In particular, the earlier claim that a missing lazy dependency is dynamically added at runtime cannot be verified from the visible `graph.py` lines. [comfy_execution/graph.py:153-168](), [comfy_extras/nodes_logic.py:86-116]()

Sources: [comfy_execution/graph.py:153-168](), [comfy_extras/nodes_logic.py:86-116,125-155,158-182]()

## Subgraph Expansion and Ephemeral Nodes

`DynamicPrompt` exposes `add_ephemeral_node(node_id, node_info, parent_id, display_id)` to store an additional node and its parent/display associations. `get_parent_node_id()` retrieves the immediate parent mapping, while `get_real_node_id()` and `get_display_node_id()` resolve through mapping chains. [comfy_execution/graph.py:51-67]()

The provided source does not show how node execution returns an expansion payload, how that payload is parsed, or how ephemeral nodes are inserted into a scheduler. A loop-node implementation is listed among additional files, but its contents are not included; claims about loop replication or per-iteration wiring cannot be substantiated from the supplied excerpt. [comfy_execution/graph.py:51-67]()

Sources: [comfy_execution/graph.py:51-67]()

## GraphBuilder: Programmatic Workflow Construction

`GraphBuilder` is imported by `tests/execution/test_execution.py` from `comfy_execution.graph_utils`, alongside `Node`. This establishes the module path and that the execution tests use these names, but the provided excerpt does not include their definitions or usage. [tests/execution/test_execution.py:18-18]()

The implementation of `GraphBuilder`, its node-creation and connection methods, and its relationship to runtime subgraph expansion are not available in the supplied file contents. Accordingly, method names such as `node()`, `set_input()`, or `finalize()` are not documented here. [tests/execution/test_execution.py:18-18]()

Sources: [tests/execution/test_execution.py:18-18]()

## Progress Tracking System

### Progress API

`ComfyAPI_latest.Execution.set_progress(value, max_value, node_id, preview_image, ignore_size_limit)` provides an async API for reporting node progress. It obtains the current executing context and uses its `node_id` when the caller does not supply one. If neither source provides a node ID, it raises `ValueError`. [comfy_api/latest/__init__.py:34-55]()

For previews, the method accepts an image-like value and converts `ImageInput` tensors to a PIL image. A four-dimensional tensor is reduced to its first image before conversion; a PIL image is wrapped with its format (or `"JPEG"` when unspecified) and a preview-size setting. `ignore_size_limit` disables that size setting. [comfy_api/latest/__init__.py:57-78]()

Finally, the method calls `get_progress_state().update_progress()` with the node ID, progress value, maximum value, and converted image. The internal progress-state implementation and any WebSocket or frontend dispatch are not included in the supplied source excerpt. [comfy_api/latest/__init__.py:79-84]()

Sources: [comfy_api/latest/__init__.py:34-84]()

### Progress data flow mapped to code entities

**Diagram: `set_progress()` to progress-state update**

```mermaid
flowchart LR
  Caller["ComfyAPI_latest.Execution.set_progress"]
  Context["get_executing_context"]
  NodeID["node_id"]
  Preview["ImageInput or PIL.Image conversion"]
  State["get_progress_state"]
  Update["update_progress"]

  Caller --> Context
  Context --> NodeID
  Caller --> NodeID
  Caller --> Preview
  NodeID --> Update
  Preview --> Update
  State --> Update
```

Sources: [comfy_api/latest/__init__.py:34-84]()

## Code-Entity Map

The following diagram bridges the system terms used in this page to the corresponding code identifiers. It includes only entities visible in the supplied excerpts. [comfy_execution/graph.py:23-168](), [comfy_execution/caching.py:83-149](), [comfy_api/latest/__init__.py:34-84](), [tests/execution/test_execution.py:18-18]()

**Diagram: Execution concepts and source identifiers**

```mermaid
flowchart TD
  Graph["runtime prompt graph"]
  Dynamic["comfy_execution.graph.DynamicPrompt"]
  Sort["comfy_execution.graph.TopologicalSort"]
  Metadata["comfy_execution.graph.get_input_info"]
  Signature["comfy_execution.caching.CacheKeySetInputSignature"]
  Builder["comfy_execution.graph_utils.GraphBuilder"]
  ProgressAPI["ComfyAPI_latest.Execution.set_progress"]
  ProgressState["get_progress_state().update_progress"]

  Graph --> Dynamic
  Dynamic --> Sort
  Sort --> Metadata
  Dynamic --> Signature
  Builder -.->|"imported by execution test"| Graph
  ProgressAPI --> ProgressState
```

Sources: [comfy_execution/graph.py:23-168](), [comfy_execution/caching.py:83-149](), [comfy_api/latest/__init__.py:34-84](), [tests/execution/test_execution.py:18-18]()

## Summary

The visible implementation centers on `DynamicPrompt`, which resolves original, ephemeral, and overridden node data and maintains ephemeral-node identity mappings. `TopologicalSort` tracks pending nodes and blocking relationships, while its input metadata helpers inspect required, optional, and hidden inputs. Cache signatures use deterministic ordered ancestry, and `ComfyAPI_latest.Execution.set_progress()` converts optional previews before updating centralized progress state. [comfy_execution/graph.py:23-168](), [comfy_execution/caching.py:83-149](), [comfy_api/latest/__init__.py:34-84]()

The supplied excerpts do not include enough implementation to describe the complete `ExecutionList`, validation behavior, lazy dependency scheduling, subgraph expansion protocol, or `GraphBuilder` API. Those details should be documented against the relevant source definitions when available. [comfy_execution/graph.py:153-168](), [tests/execution/test_execution.py:18-18]()

Sources: [comfy_execution/graph.py:23-168](), [comfy_execution/caching.py:83-149](), [comfy_api/latest/__init__.py:34-84](), [tests/execution/test_execution.py:18-18]()

---

# Page: Caching System

# Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/memory_management.py](comfy/memory_management.py)
- [comfy/model_prefetch.py](comfy/model_prefetch.py)
- [comfy/pinned_memory.py](comfy/pinned_memory.py)
- [comfy_api/latest/__init__.py](comfy_api/latest/__init__.py)
- [comfy_api/latest/_caching.py](comfy_api/latest/_caching.py)
- [comfy_execution/cache_provider.py](comfy_execution/cache_provider.py)
- [comfy_execution/caching.py](comfy_execution/caching.py)
- [comfy_execution/graph.py](comfy_execution/graph.py)
- [comfy_extras/nodes_easycache.py](comfy_extras/nodes_easycache.py)
- [tests-unit/execution_test/dynamic_inputs_test.py](tests-unit/execution_test/dynamic_inputs_test.py)
- [tests-unit/execution_test/test_cache_provider.py](tests-unit/execution_test/test_cache_provider.py)

</details>



## Purpose and Scope

ComfyUI’s caching system reuses node results and provides APIs for external cache providers. This page documents the cache-key implementations and provider interface visible in the supplied code, along with the `EasyCache` forward wrapper. The supplied excerpts do not include the full cache implementation or the execution-layer `CacheSet`, so details that depend on those implementations are not asserted here. [comfy_execution/caching.py:27-170](); [comfy_api/latest/_caching.py:6-42](); [comfy_extras/nodes_easycache.py:12-102]()

Sources: [comfy_execution/caching.py:27-170](); [comfy_api/latest/_caching.py:6-42](); [comfy_extras/nodes_easycache.py:12-102]()

## System Architecture

The visible cache code separates cache-key construction from cache storage. `CacheKeySet` defines the key interface; `CacheKeySetID` and `CacheKeySetInputSignature` supply alternative key strategies; and `BasicCache` owns local `cache` and `subcaches` dictionaries. External providers are defined through `ComfyAPI_latest.Caching` and registered with `comfy_execution.cache_provider`. [comfy_execution/caching.py:27-49](); [comfy_execution/caching.py:68-100](); [comfy_execution/caching.py:151-167](); [comfy_api/latest/__init__.py:86-114]()

The supplied excerpts do not show `CacheSet`, the execution-engine call sites that connect it to cache storage, or the definitions of the Classic, LRU, and RAM_Pressure providers. Those components therefore cannot be described in implementation detail from the available source lines.

### Cache terminology mapped to code entities

**Diagram: Cache concepts and visible code entities**

```mermaid
flowchart LR
    CacheKeys["Cache keys"] --> CacheKeySet["CacheKeySet"]
    CacheKeySet --> CacheKeySetID["CacheKeySetID"]
    CacheKeySet --> CacheKeySetInputSignature["CacheKeySetInputSignature"]
    CacheStorage["Local cache storage"] --> BasicCache["BasicCache"]
    ExternalCaching["External cache providers"] --> CachingAPI["ComfyAPI_latest.Caching"]
    CachingAPI --> ProviderRegistry["register_cache_provider"]
    ProviderRegistry --> CacheProvider["CacheProvider"]
    TransformerReuse["Transformer-step reuse"] --> EasyCacheWrapper["easycache_forward_wrapper"]
```

Sources: [comfy_execution/caching.py:27-49](); [comfy_execution/caching.py:68-100](); [comfy_execution/caching.py:151-167](); [comfy_api/latest/__init__.py:86-114](); [comfy_execution/cache_provider.py:13-27](); [comfy_api/latest/_caching.py:19-36](); [comfy_extras/nodes_easycache.py:20-102]()

### Visible data flow

`BasicCache.set_prompt` installs the active `DynamicPrompt`, creates the configured key set, populates keys for the supplied node IDs, records the change cache, and marks the cache initialized. The visible code establishes that preparation flow, but does not include the later cache lookup and store methods. [comfy_execution/caching.py:151-167]()

External provider registration flows from `ComfyAPI_latest.Caching.register_provider` to `register_cache_provider`; the registry maintains providers in registration order and publishes an immutable tuple snapshot after registration changes. [comfy_api/latest/__init__.py:86-114](); [comfy_execution/cache_provider.py:13-27]()

**Diagram: Prompt key preparation and external-provider registration**

```mermaid
flowchart TD
    DynamicPrompt["DynamicPrompt"] --> SetPrompt["BasicCache.set_prompt"]
    NodeIDs["node_ids"] --> AddKeys["CacheKeySet.add_keys"]
    SetPrompt --> KeySetChoice["key_class"]
    KeySetChoice --> CacheKeySetID["CacheKeySetID"]
    KeySetChoice --> InputSignature["CacheKeySetInputSignature"]
    AddKeys --> PreparedKeys["keys and subcache_keys"]
    PreparedKeys --> Initialized["BasicCache.initialized"]
    Extension["Extension or caller"] --> RegisterProvider["ComfyAPI_latest.Caching.register_provider"]
    RegisterProvider --> Registry["register_cache_provider"]
    Registry --> Snapshot["_providers_snapshot"]
```

Sources: [comfy_execution/caching.py:151-167](); [comfy_execution/caching.py:68-100](); [comfy_api/latest/__init__.py:86-114](); [comfy_execution/cache_provider.py:13-27]()

## Cache Key Generation

`CacheKeySet` is an abstract base class. It stores per-node data keys in `keys` and subcache keys in `subcache_keys`; its accessors expose all node IDs, used keys, and the data or subcache key for a particular node. Concrete implementations provide the asynchronous `add_keys` method. [comfy_execution/caching.py:27-49]()

### `CacheKeySetID`

`CacheKeySetID.add_keys` skips nodes that already have keys and IDs not present in the `DynamicPrompt`. For each remaining node, it uses `(node_id, class_type)` as both its data key and subcache key. [comfy_execution/caching.py:68-81]()

### `CacheKeySetInputSignature`

`CacheKeySetInputSignature.add_keys` computes a data key through `get_node_signature`, while its subcache key remains `(node_id, class_type)`. Its default `include_node_id_in_input()` returns `False`. [comfy_execution/caching.py:83-100]()

A node signature contains the immediate signature for the node followed by signatures for its ordered ancestors, then converts that structure with `to_hashable`. The immediate signature includes the node’s class type and the value returned by `is_changed_cache.get(node_id)`. It also includes the node ID when the key strategy requests it, the node class is marked `NOT_IDEMPOTENT`, or the node class has a hidden `UNIQUE_ID` input. [comfy_execution/caching.py:102-128]()

Inputs are processed in sorted-key order. A linked input is represented using the input name, an `ANCESTOR` marker, the linked ancestor’s position in the ordered ancestry, and the ancestor socket. Non-linked inputs contribute their input name and value directly. Ancestors are traversed recursively through linked inputs in sorted input-name order. [comfy_execution/caching.py:110-150]()

`include_unique_id_in_input` checks the legacy `INPUT_TYPES()` hidden inputs and caches the result per class type in `NODE_CLASS_CONTAINS_UNIQUE_ID`. [comfy_execution/caching.py:17-25]()

### `to_hashable`

`to_hashable` preserves primitive values, converts mappings into frozensets of recursively converted key-value pairs, and converts sequences into frozensets of indexed values. Other objects are represented by an `Unhashable` sentinel whose value is NaN; the function’s comments specifically note that tensors are not supported by this conversion. [comfy_execution/caching.py:51-66]()

**Diagram: Input-signature key construction**

```mermaid
flowchart TD
    NodeID["node_id"] --> PromptLookup["DynamicPrompt.get_node"]
    PromptLookup --> Immediate["get_immediate_node_signature"]
    Immediate --> ClassType["class_type"]
    Immediate --> ChangeValue["is_changed_cache.get"]
    Immediate --> Inputs["sorted inputs"]
    Inputs --> LinkCheck["is_link"]
    LinkCheck --> AncestorRef["ANCESTOR index and socket"]
    LinkCheck --> ConstantValue["input name and value"]
    Inputs --> Ancestry["get_ordered_ancestry"]
    Ancestry --> AncestorSignatures["ancestor signatures"]
    ClassType --> Signature["signature"]
    ChangeValue --> Signature
    AncestorRef --> Signature
    ConstantValue --> Signature
    AncestorSignatures --> Signature
    Signature --> Hashable["to_hashable"]
```

Sources: [comfy_execution/caching.py:102-150](); [comfy_execution/caching.py:51-66]()

## Cache Storage

### `BasicCache`

`BasicCache` is initialized with a key class and an `enable_providers` flag. Its visible state includes a local `cache` dictionary, a `subcaches` dictionary, and a set of pending store tasks. `set_prompt` constructs and populates the key set for a prompt and marks the cache initialized. [comfy_execution/caching.py:151-167]()

The supplied excerpt ends at the beginning of `BasicCache.all_node_ids`; it does not show the methods that perform lookup, insertion, eviction, or external-provider dispatch. Details about Classic, LRU, and RAM_Pressure policies are therefore not included.

Sources: [comfy_execution/caching.py:151-170]()

## External Cache Provider System

### Public interface

`CacheContext` carries a `node_id`, `class_type`, and `cache_key_hash`. `CacheValue` carries an `outputs` list and an optional `ui` dictionary. `CacheProvider` is an abstract base class with asynchronous `on_lookup` and `on_store` methods. The interface specifies that lookup is called on a local cache miss, and that store follows a local store and is dispatched through `asyncio.create_task`. [comfy_api/latest/_caching.py:6-32]()

A provider may implement `should_cache(context, value)` to decline external caching; the default returns `True`. The interface also provides `on_prompt_start` and `on_prompt_end` hooks. [comfy_api/latest/_caching.py:34-42]()

### Registration and provider ordering

`ComfyAPI_latest` exposes `Caching.register_provider` and `Caching.unregister_provider`, which delegate to `register_cache_provider` and `unregister_cache_provider`. Registration is documented as ordered: providers are called in registration order. The registry ignores a provider that is already registered, logs a warning, and maintains a tuple snapshot of its current providers. [comfy_api/latest/__init__.py:86-114](); [comfy_execution/cache_provider.py:13-38]()

### External cache key serialization

The provider module canonicalizes supported keys before hashing them. It sorts sets, frozensets, and dictionary entries; preserves tuple identity with a tuple marker; distinguishes primitive types; and represents bytes as hexadecimal. Unsupported types raise `ValueError` during canonicalization. `_serialize_cache_key` serializes the canonical form as compact, sorted JSON and returns a SHA-256 hexadecimal digest; failures produce `None`. [comfy_execution/cache_provider.py:56-97]()

The serializer also checks for values that are unequal to themselves, such as NaN, because local equality-based cache matching cannot reliably match those values. [comfy_execution/cache_provider.py:100-114]()

**Diagram: External provider API and key hashing**

```mermaid
flowchart LR
    Caller["Caller"] --> CachingAPI["ComfyAPI_latest.Caching"]
    CachingAPI --> Register["register_provider"]
    Register --> Registry["register_cache_provider"]
    Registry --> OrderedProviders["_providers_snapshot"]
    CacheKey["cache key"] --> Canonicalize["_canonicalize"]
    Canonicalize --> JSON["json.dumps"]
    JSON --> SHA256["hashlib.sha256"]
    SHA256 --> Hash["cache_key_hash"]
    Hash --> Context["CacheContext"]
    Context --> Lookup["CacheProvider.on_lookup"]
    Context --> Store["CacheProvider.on_store"]
    Value["CacheValue"] --> Store
```

Sources: [comfy_api/latest/__init__.py:86-114](); [comfy_execution/cache_provider.py:13-27](); [comfy_execution/cache_provider.py:56-97](); [comfy_api/latest/_caching.py:6-32]()

## Memoization of Intermediate Results

`CacheKeySetInputSignature` includes the result of `is_changed_cache.get(node_id)` in each immediate node signature. Consequently, the change-cache value participates in the generated signature key. The supplied lines establish this key-construction behavior, but do not show how `is_changed_cache` is populated or how a cache hit affects node execution. [comfy_execution/caching.py:102-128]()

Sources: [comfy_execution/caching.py:102-128]()

## EasyCache: Transformer-Step Reuse

The supplied `comfy_extras/nodes_easycache.py` excerpt defines `easycache_forward_wrapper`, which wraps an executor and obtains an `EasyCacheHolder` from `transformer_options["easycache"]`. It extracts the input tensor (or video/audio tensor pair), reads `sigmas` and conditioning UUIDs, and bypasses EasyCache when the configured end timestep has been passed. [comfy_extras/nodes_easycache.py:12-37]()

When EasyCache is active, the wrapper checks metadata and whether a cache diff can be applied. If the current step is marked for skipping and the UUIDs allow applying the diff, it applies the cached diff and returns the result; for audio/video pairs, it applies and returns an audio result as well. [comfy_extras/nodes_easycache.py:38-50]()

Otherwise, the wrapper can estimate cumulative output change from subsampled input change, the relative transformation rate, and the previous output norm. If the cumulative change is below `reuse_threshold` and a cache diff is applicable, it marks the step for skipping and returns the diff-adjusted result. If it does not skip, it calls the wrapped executor. [comfy_extras/nodes_easycache.py:51-76]()

After full execution, the wrapper updates output-change measurements and cache diffs, including audio diffs when present. It also refreshes prior subsampled input and output state and the previous output norm when the first conditioning UUID is present. [comfy_extras/nodes_easycache.py:76-102]()

**Diagram: `easycache_forward_wrapper` decision path**

```mermaid
flowchart TD
    Inputs["executor args and kwargs"] --> Options["transformer_options"]
    Options --> Holder["EasyCacheHolder"]
    Holder --> TimestepCheck["is_past_end_timestep"]
    TimestepCheck -->| "past end" | FullExecutor["executor"]
    TimestepCheck -->| "eligible" | ChangeCheck["should_do_easycache"]
    ChangeCheck --> Metadata["check_metadata"]
    Metadata --> DiffCheck["can_apply_cache_diff"]
    DiffCheck --> SkipFlag["skip_current_step"]
    SkipFlag -->| "skip and diff available" | ApplyDiff["apply_cache_diff"]
    SkipFlag -->| "otherwise" | Estimate["input and output change estimate"]
    Estimate --> Threshold{"cumulative change below reuse_threshold"}
    Threshold -->| "yes and diff available" | ApplyDiff
    Threshold -->| "no" | FullExecutor
    FullExecutor --> Update["update_cache_diff and prior state"]
```

Sources: [comfy_extras/nodes_easycache.py:20-102]()

## Summary

The visible implementation provides two cache-key strategies: identity-based keys and input-signature keys that incorporate node class, change-cache values, inputs, and ordered ancestry. `BasicCache` holds local cache and subcache state and prepares keys for a prompt. External providers implement the `CacheProvider` interface and can be registered through `ComfyAPI_latest.Caching`; their keys are serialized deterministically for provider use. `easycache_forward_wrapper` is a separate transformer-step reuse mechanism that can apply cached differences when its change estimates and conditions permit. [comfy_execution/caching.py:27-150](); [comfy_execution/caching.py:151-167](); [comfy_execution/cache_provider.py:56-97](); [comfy_api/latest/_caching.py:6-42](); [comfy_api/latest/__init__.py:86-114](); [comfy_extras/nodes_easycache.py:20-102]()

The supplied excerpts do not contain enough implementation to document `CacheSet`, the Classic/LRU/RAM_Pressure cache-provider classes, or the complete local lookup and eviction flow. [comfy_execution/caching.py:151-170]()

Sources: [comfy_execution/caching.py:27-170](); [comfy_execution/cache_provider.py:56-97](); [comfy_api/latest/_caching.py:6-42](); [comfy_api/latest/__init__.py:86-114](); [comfy_extras/nodes_easycache.py:20-102]()

---

# Page: Node System

# Node System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [api_server/routes/internal/internal_routes.py](api_server/routes/internal/internal_routes.py)
- [app/assets/services/metadata_extract.py](app/assets/services/metadata_extract.py)
- [app/custom_node_manager.py](app/custom_node_manager.py)
- [comfy/comfy_types/node_typing.py](comfy/comfy_types/node_typing.py)
- [comfy/latent_formats.py](comfy/latent_formats.py)
- [comfy/ldm/wan/model.py](comfy/ldm/wan/model.py)
- [comfy/model_base.py](comfy/model_base.py)
- [comfy/model_detection.py](comfy/model_detection.py)
- [comfy/sd.py](comfy/sd.py)
- [comfy/supported_models.py](comfy/supported_models.py)
- [comfy/text_encoders/llama.py](comfy/text_encoders/llama.py)
- [comfy_api/latest/_io.py](comfy_api/latest/_io.py)
- [comfy_extras/nodes_camera.py](comfy_extras/nodes_camera.py)
- [comfy_extras/nodes_camera_trajectory.py](comfy_extras/nodes_camera_trajectory.py)
- [comfy_extras/nodes_gaussian_splat.py](comfy_extras/nodes_gaussian_splat.py)
- [comfy_extras/nodes_scail.py](comfy_extras/nodes_scail.py)
- [comfy_extras/nodes_wan.py](comfy_extras/nodes_wan.py)
- [nodes.py](nodes.py)
- [tests-unit/app_test/custom_node_manager_test.py](tests-unit/app_test/custom_node_manager_test.py)
- [tests-unit/comfy_api_test/io_dynamic_group_test.py](tests-unit/comfy_api_test/io_dynamic_group_test.py)
- [tests-unit/execution_test/dynamic_group_test.py](tests-unit/execution_test/dynamic_group_test.py)
- [tests-unit/utils/json_util_test.py](tests-unit/utils/json_util_test.py)
- [utils/json_util.py](utils/json_util.py)

</details>



## Overview

ComfyUI’s node system defines the typed processing units that are connected into workflows. A node exposes inputs and outputs, and its implementation processes the values supplied to it. The code excerpts here show both the legacy `INPUT_TYPES` interface and V3 nodes that declare a schema and return an `io.NodeOutput`. [nodes.py:58-79]()[comfy_extras/nodes_wan.py:18-67]()

This page covers node interfaces, the I/O type vocabulary, schema declaration, registration concepts, and compatibility. The supplied excerpts show imports and representative node definitions, but do not include the implementations of `ComfyExtension` registration or `NodeReplaceManager`; those areas are identified without inferring their internal call flow. [nodes.py:30-34]()[comfy_api/latest/_io.py:86-131]()

Sources: [nodes.py:30-34]()[nodes.py:58-79]()[comfy_extras/nodes_wan.py:18-67]()[comfy_api/latest/_io.py:86-131]()

---

## Core Node Architecture

### Node Base Classes: Legacy and Modern

The excerpts show a legacy node, `CLIPTextEncode`, inheriting from `ComfyNodeABC`, and V3 nodes such as `WanImageToVideo`, inheriting from `io.ComfyNode`. The legacy node describes its interface with class attributes and `INPUT_TYPES`; the V3 example returns a schema from `define_schema` and returns results using `io.NodeOutput`. [nodes.py:30-34]()[nodes.py:58-79]()[comfy_extras/nodes_wan.py:15-67]()

| Pattern | Example | Interface declaration | Execution/result |
|---|---|---|---|
| Legacy | `CLIPTextEncode` | `INPUT_TYPES`, `RETURN_TYPES`, `FUNCTION` | `encode` returns a tuple containing conditioning |
| V3 | `WanImageToVideo` | `define_schema` returns `io.Schema` | `execute` returns `io.NodeOutput` |

The legacy interface is directly visible in `CLIPTextEncode`: `INPUT_TYPES` declares a multiline `STRING` input and a `CLIP` input; `RETURN_TYPES` declares `CONDITIONING`; and `FUNCTION` names `encode`. That method tokenizes the prompt and calls `encode_from_tokens_scheduled`. [nodes.py:58-79]()

The V3 example declares its node ID, category, typed inputs, and outputs in `define_schema`. Its `execute` method constructs a latent and returns positive conditioning, negative conditioning, and latent outputs as `io.NodeOutput`. [comfy_extras/nodes_wan.py:18-67]()

**Diagram: Node Interfaces Mapped to Code Entities**

```mermaid
classDiagram
    class ComfyNodeABC {
        "<<legacy base imported by nodes.py>>"
    }
    class CLIPTextEncode {
        "INPUT_TYPES"
        "RETURN_TYPES"
        "FUNCTION encode"
        "encode(clip,text)"
    }
    class ComfyNode {
        "<<V3 base exposed as io.ComfyNode>>"
    }
    class WanImageToVideo {
        "define_schema"
        "execute"
        "io.NodeOutput"
    }
    ComfyNodeABC <|-- CLIPTextEncode
    ComfyNode <|-- WanImageToVideo
```

Sources: [nodes.py:30-34]()[nodes.py:58-79]()[comfy_extras/nodes_wan.py:15-67]()

---

## The I/O Type System

### Overview of `IO` Enum and Type Contracts

`IO` is a string enum for node input and output data types. Its members include primitive widget types such as `STRING`, `INT`, `FLOAT`, and `BOOLEAN`, along with workflow data types such as `IMAGE`, `MASK`, `LATENT`, `CONDITIONING`, `MODEL`, `CLIP`, `VAE`, `AUDIO`, and `VIDEO`. [comfy/comfy_types/node_typing.py:9-53]()

The enum also defines `ANY` (`"*"`) and composite type strings: `NUMBER` (`"FLOAT,INT"`) and `PRIMITIVE` (`"STRING,FLOAT,INT,BOOLEAN"`). Its inequality implementation treats `ANY` as matching any type and compares comma-separated type sets using subset checks. The source notes that `ANY` can cause functionality issues and should be avoided when possible. [comfy/comfy_types/node_typing.py:54-72]()

In legacy input declarations, type entries may be paired with options such as defaults, numeric bounds, `lazy`, `rawLink`, and tooltips. These options are documented in `InputTypeOptions`; `CLIPTextEncode` demonstrates `multiline`, `dynamicPrompts`, and `tooltip` on a `STRING` input. [comfy/comfy_types/node_typing.py:96-166]()[nodes.py:58-65]()

### V3 `ComfyType`, Inputs, and Outputs

The V3 I/O module defines `_ComfyType` as the base for type metadata, with `Type` and `io_type` attributes. The `comfytype` decorator binds an `io_type` to a class, clones nested `Input` and `Output` classes where needed, and assigns their `Parent` to the resulting type class. [comfy_api/latest/_io.py:86-131]()

V3 `Input` stores an identifier and interface metadata including display name, optionality, tooltip, laziness, raw-link behavior, and advanced status. Its `as_dict` method serializes these fields alongside extra metadata. Its `io_type` and `Type` properties are resolved through the parent `ComfyType`. [comfy_api/latest/_io.py:140-189]()

**Diagram: Natural Language I/O Concepts Mapped to Code Entities**

```mermaid
graph LR
    NaturalText["Text prompt"] --> IO_STRING["IO.STRING"]
    NaturalImage["Image data"] --> IO_IMAGE["IO.IMAGE"]
    NaturalConditioning["Conditioning data"] --> IO_CONDITIONING["IO.CONDITIONING"]
    NaturalLatent["Latent data"] --> IO_LATENT["IO.LATENT"]
    NaturalModel["CLIP model"] --> IO_CLIP["IO.CLIP"]
    IO_STRING --> IOEnum["comfy.comfy_types.node_typing.IO"]
    IO_IMAGE --> IOEnum
    IO_CONDITIONING --> IOEnum
    IO_LATENT --> IOEnum
    IO_CLIP --> IOEnum
    IOEnum --> LegacyInput["INPUT_TYPES"]
    IOEnum --> ComfyType["comfy_api.latest._io.comfytype"]
    ComfyType --> V3Input["Input.io_type"]
    V3Input --> Schema["io.Schema inputs"]
```

Sources: [comfy/comfy_types/node_typing.py:9-72]()[comfy/comfy_types/node_typing.py:96-166]()[comfy_api/latest/_io.py:86-131]()[comfy_api/latest/_io.py:140-189]()[nodes.py:58-65]()

---

## Schema Definition Patterns

### Legacy `INPUT_TYPES` Dictionary

Legacy nodes declare inputs through `INPUT_TYPES`, commonly grouped under `"required"` and optionally `"optional"` or `"hidden"`. Each entry pairs a type with an options dictionary. `CLIPTextEncode` provides a concrete example: the required `text` input is `IO.STRING` with multiline and dynamic-prompt options, and `clip` is `IO.CLIP` with a tooltip. Its output type and execution method are specified separately through `RETURN_TYPES` and `FUNCTION`. [nodes.py:58-74]()

This declaration format is also reflected in the `InputTypeOptions` typing definition, which includes widget defaults, numeric constraints, `lazy`, `rawLink`, and display metadata. [comfy/comfy_types/node_typing.py:96-166]()

### V3 `define_schema()` Method

V3 nodes define a schema through `define_schema`. `WanImageToVideo` declares a stable `node_id`, a category, and a list of typed inputs. The example includes required `Conditioning`, `Vae`, and numeric inputs, as well as optional `ClipVisionOutput`, `Image`, and additional metadata such as a tooltip. It declares `Conditioning` and `Latent` outputs. [comfy_extras/nodes_wan.py:18-41]()

The same node’s `execute` method receives the declared values, optionally encodes the start image with the VAE and adds conditioning values, then returns the declared outputs through `io.NodeOutput`. [comfy_extras/nodes_wan.py:43-67]()

| Concern | Legacy declaration | V3 declaration |
|---|---|---|
| Input types | Type/value pairs in `INPUT_TYPES` | Typed descriptors such as `io.Int.Input` and `io.Image.Input` |
| Input metadata | Options dictionary | Input constructor arguments such as `optional` and `tooltip` |
| Outputs | `RETURN_TYPES` | `outputs` list in `io.Schema` |
| Execution contract | Method named by `FUNCTION` | `execute` returns `io.NodeOutput` |

**Diagram: Schema Declaration and Execution Data Flow**

```mermaid
sequenceDiagram
    participant NodeClass as "WanImageToVideo"
    participant SchemaMethod as "define_schema"
    participant Schema as "io.Schema"
    participant ExecuteMethod as "execute"
    participant Result as "io.NodeOutput"

    NodeClass->>SchemaMethod: "declare node_id, inputs, outputs"
    SchemaMethod-->>Schema: "return schema"
    NodeClass->>ExecuteMethod: "receive input values"
    ExecuteMethod->>ExecuteMethod: "build latent and update conditioning"
    ExecuteMethod-->>Result: "return positive, negative, latent"
```

Sources: [comfy_extras/nodes_wan.py:18-67]()[comfy_api/latest/_io.py:140-189]()

---

## Node Registration and Discovery

The `nodes.py` imports show the node module’s dependencies on `ComfyNodeABC`, `InputTypeDict`, `ComfyExtension`, and the V3 `io` API. The shown `CLIPTextEncode` class and `WanImageToVideo` example establish node definitions, but the supplied excerpts do not include the `NODE_CLASS_MAPPINGS` declaration or the implementation of extension discovery. [nodes.py:30-34]()[nodes.py:58-79]()[comfy_extras/nodes_wan.py:15-21]()

`ComfyExtension` is imported by both `nodes.py` and the Wan extras module. The available excerpt does not show the extension base class, its entry point, or a registration call, so the exact registration lifecycle cannot be derived from these files’ provided lines. [nodes.py:30-34]()[comfy_extras/nodes_wan.py:13-18]()

**Diagram: Node Definition Entities Visible in the Excerpts**

```mermaid
graph LR
    LegacyModule["nodes.py"] --> LegacyNode["CLIPTextEncode"]
    LegacyNode --> LegacyInputs["INPUT_TYPES"]
    LegacyNode --> LegacyOutputs["RETURN_TYPES"]
    LegacyNode --> LegacyFunction["FUNCTION encode"]
    WanModule["comfy_extras/nodes_wan.py"] --> WanNode["WanImageToVideo"]
    WanNode --> DefineSchema["define_schema"]
    DefineSchema --> IOSchema["io.Schema"]
    WanNode --> Execute["execute"]
    Execute --> NodeOutput["io.NodeOutput"]
    Imports["ComfyExtension imports"] -.-> ExtensionContract["registration implementation not shown"]
```

Sources: [nodes.py:30-34]()[nodes.py:58-79]()[comfy_extras/nodes_wan.py:13-67]()

---

## Model Interaction and Patching Integration

Nodes are an interface layer over model operations and workflow data. `CLIPTextEncode.encode` validates that `clip` is not `None`, tokenizes the prompt, and calls `encode_from_tokens_scheduled`, returning the resulting conditioning as a one-element tuple. [nodes.py:75-79]()

Model patching functions are implemented separately from node declarations. `load_lora_for_models` converts and loads LoRA data, clones supplied model and CLIP objects, and applies patches to those clones. `load_bypass_lora_for_models` separates `WeightAdapterBase` patches from regular patches and handles the two groups through different paths. [comfy/sd.py:110-142]()[comfy/sd.py:145-197]()

Sources: [nodes.py:75-79]()[comfy/sd.py:110-142]()[comfy/sd.py:145-197]()

---

## Backward Compatibility and Node Migration

ComfyUI retains the legacy `INPUT_TYPES` pattern alongside the V3 `define_schema` pattern in the supplied examples. This coexistence allows node interfaces to be expressed using either class attributes and dictionaries or typed schema descriptors. [nodes.py:58-74]()[comfy_extras/nodes_wan.py:18-44]()

`NodeReplaceManager` is part of the node compatibility and replacement area identified for this page. Its implementation is not included in the supplied file excerpts, so this page does not assert its specific data structures, replacement algorithm, or call sites. [app/node_replace_manager.py:44-55]()

The legacy typing options document lazy inputs and raw links: `lazy` indicates deferred evaluation, while `rawLink` requests the link reference instead of the evaluated value and is described as designed for node expansion. The V3 `Input` class likewise stores `lazy` and raw-link metadata (`rawLink`). [comfy/comfy_types/node_typing.py:112-117]()[comfy_api/latest/_io.py:160-183]()

Sources: [nodes.py:58-74]()[comfy_extras/nodes_wan.py:18-44]()[app/node_replace_manager.py:44-55]()[comfy/comfy_types/node_typing.py:112-117]()[comfy_api/latest/_io.py:160-183]()

---

# Summary

The node interfaces shown in the codebase span a legacy contract (`INPUT_TYPES`, `RETURN_TYPES`, and `FUNCTION`) and a V3 contract (`define_schema`, typed inputs and outputs, and `io.NodeOutput`). The `IO` enum supplies the type vocabulary, while V3 `ComfyType` machinery binds I/O types to input/output descriptors. [nodes.py:58-79]()[comfy/comfy_types/node_typing.py:16-72]()[comfy_api/latest/_io.py:86-189]()[comfy_extras/nodes_wan.py:18-67]()

The supplied excerpts also show model-facing node behavior and LoRA patching helpers. They do not include enough implementation detail to document extension registration internals or `NodeReplaceManager` behavior beyond their named roles and references. [nodes.py:75-79]()[comfy/sd.py:110-197]()[nodes.py:30-34]()[app/node_replace_manager.py:44-55]()

Sources: [nodes.py:30-34]()[nodes.py:58-79]()[comfy/comfy_types/node_typing.py:16-72]()[comfy_api/latest/_io.py:86-189]()[comfy_extras/nodes_wan.py:18-67]()[comfy/sd.py:110-197]()[app/node_replace_manager.py:44-55]()

---

# Page: Model Management System

# Model Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/docs/README.md](app/assets/docs/README.md)
- [app/assets/event_log.py](app/assets/event_log.py)
- [app/assets/scanner.py](app/assets/scanner.py)
- [app/assets/scanner_admission.py](app/assets/scanner_admission.py)
- [app/assets/scanner_changes.py](app/assets/scanner_changes.py)
- [app/assets/seeder.py](app/assets/seeder.py)
- [app/assets/services/file_utils.py](app/assets/services/file_utils.py)
- [app/database/db.py](app/database/db.py)
- [comfy/float.py](comfy/float.py)
- [comfy/latent_formats.py](comfy/latent_formats.py)
- [comfy/ldm/wan/model.py](comfy/ldm/wan/model.py)
- [comfy/lora.py](comfy/lora.py)
- [comfy/model_base.py](comfy/model_base.py)
- [comfy/model_detection.py](comfy/model_detection.py)
- [comfy/model_patcher.py](comfy/model_patcher.py)
- [comfy/ops.py](comfy/ops.py)
- [comfy/quant_ops.py](comfy/quant_ops.py)
- [comfy/sd.py](comfy/sd.py)
- [comfy/supported_models.py](comfy/supported_models.py)
- [comfy/text_encoders/llama.py](comfy/text_encoders/llama.py)
- [comfy/utils.py](comfy/utils.py)
- [comfy_extras/nodes_camera_trajectory.py](comfy_extras/nodes_camera_trajectory.py)
- [comfy_extras/nodes_scail.py](comfy_extras/nodes_scail.py)
- [comfy_extras/nodes_wan.py](comfy_extras/nodes_wan.py)
- [nodes.py](nodes.py)
- [requirements.txt](requirements.txt)
- [tests-unit/app_test/database_path_test.py](tests-unit/app_test/database_path_test.py)
- [tests-unit/app_test/test_db_init_locking.py](tests-unit/app_test/test_db_init_locking.py)
- [tests-unit/app_test/test_db_lock_wait.py](tests-unit/app_test/test_db_lock_wait.py)
- [tests-unit/app_test/test_db_write_txn.py](tests-unit/app_test/test_db_write_txn.py)
- [tests-unit/assets_test/services/test_admission_gate.py](tests-unit/assets_test/services/test_admission_gate.py)
- [tests-unit/assets_test/services/test_offline_drive_recovery.py](tests-unit/assets_test/services/test_offline_drive_recovery.py)
- [tests-unit/assets_test/services/test_output_rescan.py](tests-unit/assets_test/services/test_output_rescan.py)
- [tests-unit/assets_test/services/test_recovery_gate.py](tests-unit/assets_test/services/test_recovery_gate.py)
- [tests-unit/assets_test/services/test_scan_lifecycle.py](tests-unit/assets_test/services/test_scan_lifecycle.py)
- [tests-unit/assets_test/services/test_scan_walk_pause.py](tests-unit/assets_test/services/test_scan_walk_pause.py)
- [tests-unit/assets_test/services/test_transition_drain.py](tests-unit/assets_test/services/test_transition_drain.py)
- [tests-unit/assets_test/test_event_log.py](tests-unit/assets_test/test_event_log.py)
- [tests-unit/assets_test/test_intended_behaviour.py](tests-unit/assets_test/test_intended_behaviour.py)
- [tests-unit/assets_test/test_scanner_ingest_event_log.py](tests-unit/assets_test/test_scanner_ingest_event_log.py)
- [tests-unit/comfy_quant/test_mixed_precision.py](tests-unit/comfy_quant/test_mixed_precision.py)
- [tests-unit/conftest.py](tests-unit/conftest.py)
- [tests-unit/seeder_test/test_insert_batches.py](tests-unit/seeder_test/test_insert_batches.py)
- [tests-unit/seeder_test/test_seeder.py](tests-unit/seeder_test/test_seeder.py)
- [tests-unit/test_assets_event_log_static.py](tests-unit/test_assets_event_log_static.py)

</details>



## Purpose and scope

This page describes how ComfyUI loads and identifies model weights, represents the diffusion, text-encoder, and VAE components, applies runtime model patches, and organizes model files and asset metadata. The supplied code excerpts show checkpoint parsing, architecture detection, model abstractions, and parts of the patching API; they do not include the full model-loading implementation or the asset-scanning and migration implementations. [comfy/utils.py:46-63](); [comfy/model_detection.py:10-21](); [comfy/model_base.py:102-159](); [comfy/model_patcher.py:51-95](); [app/assets/scanner.py:1-1](); [app/database/db.py:1-1]()

Sources: [comfy/utils.py:46-63](); [comfy/model_detection.py:10-21](); [comfy/model_base.py:102-159](); [comfy/model_patcher.py:51-95](); [app/assets/scanner.py:1-1](); [app/database/db.py:1-1]()

---

## Overview

ComfyUI’s model-management code spans several responsibilities: safe weight-file loading, checkpoint architecture detection, construction of model components, and runtime patching. The supplied excerpts also identify asset-scanning and database modules, but do not show their implementation details. [comfy/utils.py:46-63](); [comfy/utils.py:130-184](); [comfy/model_detection.py:10-21](); [comfy/model_base.py:102-159](); [comfy/model_patcher.py:51-95](); [app/assets/scanner.py:1-1](); [app/database/db.py:1-1]()

| Concern | Code entity | Responsibility supported by the supplied excerpts |
|---|---|---|
| Checkpoint safety | `torch.serialization.add_safe_globals` | Registers a whitelist of globals used for safe loading of older checkpoint files. [comfy/utils.py:46-63]() |
| Safetensors reading | `load_safetensors` | Reads and validates a safetensors header and tensor descriptors, using a memory-mapped model file. [comfy/utils.py:130-184]() |
| Architecture detection | `detect_unet_config` | Infers configuration from state-dict keys and tensor shapes, with branches for architectures including MMDiT and Stable Cascade. [comfy/model_detection.py:44-121]() |
| Model family definition | `ModelType`, `model_sampling` | Maps model types to sampling classes and prediction conventions. [comfy/model_base.py:102-159]() |
| Base diffusion model | `BaseModel` | Stores model configuration and latent-format information and initializes the diffusion-model component. [comfy/model_base.py:171-184]() |
| Runtime patch coordination | `PromptModelTracker`, `set_model_options_patch_replace` | Tracks dynamic patchers in prompt outputs and sets transformer patch replacements. [comfy/model_patcher.py:54-95](); [comfy/model_patcher.py:97-116]() |
| Asset subsystem | `app.assets.scanner`, `app.database.db` | These module names are present in the supplied file list; their implementation is not included in the excerpts. [app/assets/scanner.py:1-1](); [app/database/db.py:1-1]() |

Sources: [comfy/utils.py:46-63](); [comfy/utils.py:130-184](); [comfy/model_detection.py:44-121](); [comfy/model_base.py:102-184](); [comfy/model_patcher.py:54-116](); [app/assets/scanner.py:1-1](); [app/database/db.py:1-1]()

---

## Model loading pipeline

### Checkpoint reading and architecture detection

Checkpoint loading has two distinct concerns visible in the supplied code: reading tensor data safely, and inferring a model configuration from the resulting state-dict structure. `load_safetensors` parses the file header, checks the declared header size and tensor offsets, maps tensor dtypes, and validates that each tensor’s declared shape and dtype match its byte range. [comfy/utils.py:130-184]()

Architecture detection is implemented separately. `detect_unet_config` examines state-dict keys and, for recognized structures, derives configuration fields from names and tensor shapes. For example, the MMDiT branch reads the input projection’s channel count and patch size, derives depth, and checks optional keys for conditioning and positional-embedding information. A separate branch recognizes Stable Cascade using its classifier and mapper keys. [comfy/model_detection.py:44-93](); [comfy/model_detection.py:95-121]()

The supplied excerpts do not show a complete call chain from a loader node through checkpoint reading, architecture matching, component creation, and returned outputs. The following diagram therefore represents the evidenced boundary between file reading and configuration detection, rather than an assertion about omitted call sites. [comfy/utils.py:130-184](); [comfy/model_detection.py:44-121]()

### Diagram: Checkpoint data to detected configuration

```mermaid
flowchart LR
    file["Checkpoint file"]
    reader["load_safetensors"]
    mmap["ModelMMAP"]
    state["state_dict tensors"]
    detector["detect_unet_config"]
    config["unet_config"]
    family["ModelType and model-family configuration"]

    file --> reader
    reader --> mmap
    reader --> state
    state --> detector
    detector --> config
    config --> family
```

Sources: [comfy/utils.py:130-184](); [comfy/model_detection.py:44-121](); [comfy/model_base.py:102-159]()

### Checkpoint safety and storage

The utility module registers a small set of allowed serialization globals and logs that checkpoint files will be loaded safely. Its safetensors reader obtains a `ModelMMAP` file handle, parses the length-prefixed JSON header, and creates tensor views over the mapped file buffer. It rejects incomplete headers, oversized headers, invalid offsets, out-of-file tensor ranges, and shape/dtype byte-size mismatches. [comfy/utils.py:46-63](); [comfy/utils.py:130-184]()

This is evidence for the safetensors path; the supplied excerpt does not show the complete `load_torch_file` implementation or the full handling of legacy `.ckpt` and `.pt` files. [comfy/utils.py:46-63](); [comfy/utils.py:130-184]()

### Model-family configuration

`ModelType` enumerates prediction and architecture families including `EPS`, `V_PREDICTION`, `EDM`, `FLOW`, `FLUX`, `STABLE_CASCADE`, and audio-related flow. `model_sampling(model_config, model_type)` selects a sampling base and prediction class for the requested type, then constructs a combined sampling class bound to the supplied configuration. [comfy/model_base.py:102-159]()

Model detection does not, by itself, instantiate the full model. The excerpt shows configuration inference in `comfy/model_detection.py` and model construction responsibilities in `BaseModel`; the intervening model-family selection and loading call sites are not included. [comfy/model_detection.py:44-121](); [comfy/model_base.py:171-184]()

Sources: [comfy/utils.py:46-63](); [comfy/utils.py:130-184](); [comfy/model_detection.py:44-121](); [comfy/model_base.py:102-184]()

---

## The three-component system

A common ComfyUI workflow treats the diffusion backbone, text encoder, and VAE as separate model components. Their exact composition varies by model family; the supplied excerpts establish the `BaseModel` diffusion abstraction, CLIP-related loading and LoRA support, and VAE implementation imports, but do not include all wrapper constructors or checkpoint-loader return paths. [comfy/model_base.py:171-184](); [comfy/sd.py:8-29](); [comfy/sd.py:42-48](); [comfy/sd.py:110-142]()

| Component | Role | Code evidence |
|---|---|---|
| Diffusion model (UNet or other backbone) | Implements the denoising or generative model. `BaseModel` stores the selected model configuration, latent format, cast dtype, device, and a `current_patcher` reference. [comfy/model_base.py:171-184]() | `BaseModel`; `ModelType`; `model_sampling`. [comfy/model_base.py:102-159](); [comfy/model_base.py:171-184]() |
| Text encoder (CLIP or other encoder) | Converts prompt text into conditioning. `CLIPTextEncode.encode` tokenizes text with `clip.tokenize` and calls `clip.encode_from_tokens_scheduled`. [nodes.py:58-79]() | `CLIPTextEncode`; `load_lora_for_models` builds mappings for both model and CLIP weights. [nodes.py:58-79](); [comfy/sd.py:110-142]() |
| VAE | Encodes or decodes latent representations for a model family. The supplied `comfy/sd.py` imports general and specialized image, audio, video, and 3D VAE implementations. [comfy/sd.py:8-29]() | `AutoencoderKL`, `AutoencodingEngine`, `AudioOobleckVAE`, and specialized `comfy.ldm.*.vae` modules. [comfy/sd.py:8-29]() |

A model workflow can therefore use separate components and model-specific implementations rather than assuming a single monolithic checkpoint format. The excerpts do not establish that every checkpoint contains all three components, or define the exact fallback behavior when a component is absent. [comfy/model_base.py:171-184](); [comfy/sd.py:8-29](); [comfy/sd.py:110-142]()

### Diagram: Natural-language component names mapped to code entities

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        diffusion["Diffusion backbone"]
        text["Text encoder"]
        vae["Variational autoencoder"]
        detection["Checkpoint architecture detection"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        base["comfy.model_base.BaseModel"]
        sampling["comfy.model_base.ModelType"]
        encode["nodes.py:CLIPTextEncode.encode"]
        lora["comfy.sd.load_lora_for_models"]
        vae_imports["comfy.sd VAE imports"]
        detect_fn["comfy.model_detection.detect_unet_config"]
    end

    diffusion --> base
    diffusion --> sampling
    text --> encode
    text --> lora
    vae --> vae_imports
    detection --> detect_fn
```

Sources: [comfy/model_base.py:102-184](); [nodes.py:58-79](); [comfy/sd.py:8-29](); [comfy/sd.py:110-142](); [comfy/model_detection.py:44-121]()

---

## ModelPatcher architecture

`ModelPatcher` is the central patching abstraction in `comfy/model_patcher.py`. The supplied portion shows helper functions that recognize patcher outputs and a `PromptModelTracker` that discovers patchers in prompt outputs, including patchers nested in objects that expose a `.patcher` attribute or a `get_models()` method. Dynamic models are tracked by model identity and load device, marked in use for the prompt, and released when tracking ends. [comfy/model_patcher.py:51-95]()

The excerpt also shows model-option helpers. `set_model_options_patch_replace` copies the `transformer_options` structure and records a replacement patch under a named block, optionally keyed by transformer index. The pre- and post-CFG helpers append functions to model options. [comfy/model_patcher.py:97-128]()

The provided portion does not include the `ModelPatcher` class definition or its full load, patch, unpatch, clone, and offload methods. Those lifecycle details cannot be established from the shown lines, so this page limits its description to the visible tracking and model-option interfaces. [comfy/model_patcher.py:51-142]()

### Diagram: Patcher tracking and model-option helpers

```mermaid
flowchart TD
    output["Prompt output"]
    tracker["PromptModelTracker.add"]
    patcher["ModelPatcher output or output.patcher"]
    dynamic["ModelPatcher.is_dynamic"]
    mark["set_in_use_by_current_prompt(True)"]
    tracked["PromptModelTracker.models"]
    end["PromptModelTracker.end"]
    clear["set_in_use_by_current_prompt(False)"]
    options["model_options"]
    replace["set_model_options_patch_replace"]
    transformer["transformer_options.patches_replace"]

    output --> tracker
    tracker --> patcher
    patcher --> dynamic
    dynamic --> mark
    mark --> tracked
    tracked --> end
    end --> clear
    options --> replace
    replace --> transformer
```

Sources: [comfy/model_patcher.py:51-95](); [comfy/model_patcher.py:97-116]()

### Patching and LoRA integration

`load_lora_for_models` builds a key map for the diffusion model and CLIP when present, converts the LoRA representation, and passes it to `comfy.lora.load_lora`. It clones each supplied component before adding patches, so the returned model and CLIP are new patcher-backed objects rather than the original references. It also attaches optional LoRA metadata and warns about loaded keys that were not applied to either component. [comfy/sd.py:110-142]()

`comfy.lora.load_lora` maps adapter-compatible entries and ordinary weight differences into patch data. It tries registered adapter classes, and also recognizes weight-normalization values, direct diffs, bias diffs, and set-weight entries. [comfy/lora.py:41-104]()

The bypass-loading path separates `WeightAdapterBase` instances from ordinary patches. For adapter patches, it creates a `BypassInjectionManager`; the remainder of that injection path is not shown in the supplied excerpt. [comfy/sd.py:145-197]()

Sources: [comfy/sd.py:110-142](); [comfy/sd.py:145-197](); [comfy/lora.py:41-104]()

---

## Model file manager, asset scanning, and database

### Model file management

The supplied file list names `app/assets/scanner.py`, `app/assets/seeder.py`, and `app/database/db.py`. Their contents and the model file-manager implementation are not included in the excerpts. Accordingly, this page cannot verify the manager’s API, scan scheduling, file-type policy, database schema, or transaction behavior. [app/assets/scanner.py:1-1](); [app/assets/seeder.py:1-1](); [app/database/db.py:1-1]()

Model checkpoint paths and model-directory resolution are not visible in the provided source excerpt. The earlier version of this page described particular manager methods and routes, but those details cannot be validated from the material supplied here and are not repeated as code facts. [app/assets/scanner.py:1-1](); [app/database/db.py:1-1]()

### Asset scanning

The supplied file inventory includes scanner-related modules and tests for scan lifecycle, incremental ingest, filesystem recovery, and scan pausing. These names indicate that scanning is an explicit subsystem with associated tests, but the implementation and test bodies are not provided, so the precise scan algorithm and its guarantees cannot be documented here. [app/assets/scanner.py:1-1](); [app/assets/scanner_changes.py:1-1](); [tests-unit/assets_test/services/test_scan_lifecycle.py:1-1](); [tests-unit/assets_test/services/test_scan_walk_pause.py:1-1](); [tests-unit/assets_test/services/test_offline_drive_recovery.py:1-1]()

### Assets database and Alembic migrations

The listed dependencies include Alembic and SQLAlchemy, and the supplied file inventory includes `app/database/db.py` plus asset-related database tests. This supports identifying a database-backed asset subsystem and migration tooling as part of the project environment; it does not reveal the schema, migration scripts, or initialization sequence. [requirements.txt:20-21](); [app/database/db.py:1-1](); [tests-unit/app_test/test_db_init_locking.py:1-1]()

### Diagram: Natural-language asset subsystem mapped to listed modules

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        files["Model and asset files"]
        scan["Asset scanning"]
        seed["Asset seeding"]
        persistence["Asset metadata persistence"]
        migrations["Database schema migrations"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        scanner["app/assets/scanner.py"]
        seeder["app/assets/seeder.py"]
        database["app/database/db.py"]
        alembic["Alembic dependency"]
        sqlalchemy["SQLAlchemy dependency"]
    end

    files --> scan
    scan --> scanner
    seed --> seeder
    persistence --> database
    migrations --> alembic
    persistence --> sqlalchemy
```

Sources: [app/assets/scanner.py:1-1](); [app/assets/seeder.py:1-1](); [app/database/db.py:1-1](); [requirements.txt:20-21]()

---

## Practical data-flow summary

The visible code supports the following boundaries:

1. Safetensors files are parsed and checked by `load_safetensors`, which uses `ModelMMAP` and constructs tensor views from file data. [comfy/utils.py:130-184]()
2. State-dict keys and tensor shapes are used by `detect_unet_config` to infer model configuration for recognized architectures. [comfy/model_detection.py:10-21](); [comfy/model_detection.py:44-121]()
3. `ModelType` and `model_sampling` associate model families with prediction and sampling implementations; `BaseModel` stores model configuration and latent-format state. [comfy/model_base.py:102-184]()
4. Text encoding is exposed through `CLIPTextEncode.encode`, while `comfy.sd.load_lora_for_models` applies patches to cloned model and CLIP components. [nodes.py:58-79](); [comfy/sd.py:110-142]()
5. `PromptModelTracker` marks dynamic patchers as in use while a prompt is active and clears that state at the end of tracking. [comfy/model_patcher.py:54-95]()
6. Asset scanning, seeding, and database modules are listed, but their internal data flow is not shown in the supplied content. [app/assets/scanner.py:1-1](); [app/assets/seeder.py:1-1](); [app/database/db.py:1-1]()

Sources: [comfy/utils.py:130-184](); [comfy/model_detection.py:10-21](); [comfy/model_detection.py:44-121](); [comfy/model_base.py:102-184](); [nodes.py:58-79](); [comfy/sd.py:110-142](); [comfy/model_patcher.py:54-95](); [app/assets/scanner.py:1-1](); [app/assets/seeder.py:1-1](); [app/database/db.py:1-1]()

---

# Page: Memory and Device Management

# Memory and Device Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/cli_args.py](comfy/cli_args.py)
- [comfy/memory_management.py](comfy/memory_management.py)
- [comfy/model_management.py](comfy/model_management.py)
- [comfy/model_prefetch.py](comfy/model_prefetch.py)
- [comfy/pinned_memory.py](comfy/pinned_memory.py)
- [comfy_api/latest/__init__.py](comfy_api/latest/__init__.py)
- [comfy_api/latest/_caching.py](comfy_api/latest/_caching.py)
- [comfy_execution/cache_provider.py](comfy_execution/cache_provider.py)
- [comfy_execution/caching.py](comfy_execution/caching.py)
- [comfy_execution/graph.py](comfy_execution/graph.py)
- [cuda_malloc.py](cuda_malloc.py)
- [execution.py](execution.py)
- [folder_paths.py](folder_paths.py)
- [main.py](main.py)
- [server.py](server.py)
- [tests-unit/execution_test/dynamic_inputs_test.py](tests-unit/execution_test/dynamic_inputs_test.py)
- [tests-unit/execution_test/test_cache_provider.py](tests-unit/execution_test/test_cache_provider.py)

</details>



## Purpose and scope

This page describes ComfyUI’s memory and device-management surface: VRAM states, device selection, DynamicVRAM startup integration, and pinned host memory. The available implementation references also identify the memory-management module and its role in execution and model prefetching. [comfy/model_management.py:32-37](), [execution.py:13-21]()

**Sources:** [comfy/model_management.py:32-37](), [execution.py:13-21]()

---

## VRAM State System

`VRAMState` names six memory modes. The module initializes `vram_state` and `set_vram_to` to `NORMAL_VRAM`, and initializes `cpu_state` to `GPU`. The enum’s comments distinguish no-VRAM, constrained-VRAM, ordinary-VRAM, high-VRAM, and shared-memory situations. [comfy/model_management.py:45-64]()

| State | Value | Meaning documented in the enum |
|---|---:|---|
| `DISABLED` | 0 | No VRAM is present; there is no need to move models to VRAM. |
| `NO_VRAM` | 1 | Very low VRAM; enable all options to save VRAM. |
| `LOW_VRAM` | 2 | Low-VRAM mode. |
| `NORMAL_VRAM` | 3 | Normal-VRAM mode. |
| `HIGH_VRAM` | 4 | High-VRAM mode. |
| `SHARED` | 5 | No dedicated VRAM; CPU and GPU share memory, but models still need to move between them. |

`CPUState` is a separate enum with `GPU`, `CPU`, and `MPS` values. It describes the selected execution-device category, while `VRAMState` describes the memory-management mode; the two globals should not be treated as interchangeable. [comfy/model_management.py:45-64]()

**Sources:** [comfy/model_management.py:45-64]()

### VRAM modes and runtime flow

The enum establishes the named modes, but the shown portion of `comfy/model_management.py` does not include the code that selects a `VRAMState` from detected memory or command-line options. Do not infer that a particular device automatically maps to a particular VRAM state from the enum alone. [comfy/model_management.py:45-64]()

**Diagram: VRAM and device state variables**

```mermaid
flowchart LR
    VRAMState["VRAMState"]
    vram_state["vram_state"]
    set_vram_to["set_vram_to"]
    CPUState["CPUState"]
    cpu_state["cpu_state"]
    VRAMState --> vram_state
    VRAMState --> set_vram_to
    CPUState --> cpu_state
```

Sources: [comfy/model_management.py:45-64]()

**Sources:** [comfy/model_management.py:45-64]()

---

## Model Loading, Offloading, and Low-VRAM Strategies

`comfy/model_management.py` imports `comfy.memory_management`, `comfy.system_memory`, `comfy.utils`, and the `comfy_aimdo` host- and VRAM-buffer modules. The execution engine also imports `comfy.model_management`, `comfy.model_patcher`, `comfy.model_prefetch`, `comfy.system_memory`, and `comfy_aimdo.model_vbar`. These imports show the components that meet at the memory and execution boundary. [comfy/model_management.py:32-37](), [execution.py:13-21]()

The supplied excerpt does not show the definitions or call sites for `load_models_gpu`, the smart-offload policy, or the low-VRAM loading algorithm. It therefore does not establish their exact selection rules, accounting, ordering, or model-patcher interactions. The enum labels alone are not sufficient to specify those behaviors. [comfy/model_management.py:45-64]()

**Diagram: memory-related module boundary**

```mermaid
flowchart LR
    execution["execution.py"]
    model_management["comfy/model_management.py"]
    memory_management["comfy/memory_management.py"]
    system_memory["comfy/system_memory.py"]
    model_patcher["comfy/model_patcher.py"]
    model_prefetch["comfy/model_prefetch.py"]
    model_vbar["comfy_aimdo.model_vbar"]
    execution --> model_management
    execution --> memory_management
    execution --> system_memory
    execution --> model_patcher
    execution --> model_prefetch
    execution --> model_vbar
    model_management --> memory_management
    model_management --> system_memory
```

Sources: [execution.py:13-21](), [comfy/model_management.py:32-37]()

**Sources:** [execution.py:13-21](), [comfy/model_management.py:32-37]()

---

## DynamicVRAM Integration

At startup, `main.py` imports `comfy_aimdo.control` and calls `enables_dynamic_vram()` to decide whether to initialize it. When enabled, startup converts `args.reserve_vram` from GiB to bytes when provided; otherwise `simple_vram_headroom` is `None`. It then calls `comfy_aimdo.control.init()` with that headroom value and an `nvml_pressure` setting derived from `args.disable_nvml_pressure`. [main.py:19-20](), [main.py:79-83]()

`comfy.model_management` imports `comfy_aimdo.host_buffer` and `comfy_aimdo.vram_buffer`, identifying host- and device-buffer components at the memory-management boundary. The supplied code does not show the implementation of `comfy_aimdo.control.init()` or the runtime policy for buffer movement, so those internal details cannot be specified here. [comfy/model_management.py:32-37](), [main.py:79-83]()

**Diagram: startup path to DynamicVRAM initialization**

```mermaid
flowchart LR
    main["main.py"]
    enables_dynamic_vram["enables_dynamic_vram()"]
    reserve_vram["args.reserve_vram"]
    disable_nvml_pressure["args.disable_nvml_pressure"]
    control_init["comfy_aimdo.control.init()"]
    host_buffer["comfy_aimdo.host_buffer"]
    vram_buffer["comfy_aimdo.vram_buffer"]
    main --> enables_dynamic_vram
    enables_dynamic_vram -->|"enabled"| control_init
    reserve_vram --> control_init
    disable_nvml_pressure --> control_init
    model_management["comfy/model_management.py"] --> host_buffer
    model_management --> vram_buffer
```

Sources: [main.py:19-20](), [main.py:79-83](), [comfy/model_management.py:32-37]()

**Sources:** [main.py:19-20](), [main.py:79-83](), [comfy/model_management.py:32-37]()

---

## Device Detection and Selection

`get_torch_device()` selects a PyTorch device using the module’s backend flags and `cpu_state`. Its precedence is: DirectML when enabled; MPS when `cpu_state` is `MPS`; CPU when it is `CPU`; then Intel XPU, Ascend NPU, or MLU when detected; otherwise the current CUDA device. [comfy/model_management.py:195-213]()

Detection is guarded with `try` blocks. The code checks `torch.xpu`, `torch.backends.mps`, `torch.npu`, and `torch.mlu`; it also supports DirectML through `torch_directml`. If `args.cpu` is set, the module selects `CPUState.CPU`. [comfy/model_management.py:97-159]()

### CUDA and ROCm

The multi-device enumeration code treats NVIDIA and AMD GPUs through `torch.cuda.*`. Its comment specifically notes that the AMD/ROCm branch prevents single-GPU ROCm users from receiving an empty device list when unloading models. Thus, this abstraction uses PyTorch’s CUDA namespace for both NVIDIA CUDA and AMD ROCm devices in the shown enumeration path. [comfy/model_management.py:215-230]()

### MPS and XPU

MPS availability sets `cpu_state` to `CPUState.MPS`; `get_torch_device()` then returns `torch.device("mps")`. Intel XPU availability is recorded separately, and `is_intel_xpu()` is true only when the selected state is `CPUState.GPU` and XPU is available. [comfy/model_management.py:126-137](), [comfy/model_management.py:161-167](), [comfy/model_management.py:195-213]()

### Device enumeration

`get_all_torch_devices(exclude_current=False)` begins enumerating the active backend’s devices. The shown implementation covers CUDA/ROCm, XPU, and NPU branches; the supplied excerpt ends before the function is complete, so it does not establish all later branches or the behavior of `exclude_current`. [comfy/model_management.py:215-230]()

**Diagram: device-selection decision path**

```mermaid
flowchart TD
    get_torch_device["get_torch_device()"]
    directml["directml_enabled"]
    mps["cpu_state == CPUState.MPS"]
    cpu["cpu_state == CPUState.CPU"]
    xpu["is_intel_xpu()"]
    npu["is_ascend_npu()"]
    mlu["is_mlu()"]
    directml_device["directml_device"]
    mps_device["torch.device('mps')"]
    cpu_device["torch.device('cpu')"]
    xpu_device["torch.device('xpu', current_device())"]
    npu_device["torch.device('npu', current_device())"]
    mlu_device["torch.device('mlu', current_device())"]
    cuda_device["torch.device(torch.cuda.current_device())"]
    get_torch_device --> directml
    directml -->|"yes"| directml_device
    directml -->|"no"| mps
    mps -->|"yes"| mps_device
    mps -->|"no"| cpu
    cpu -->|"yes"| cpu_device
    cpu -->|"no"| xpu
    xpu -->|"yes"| xpu_device
    xpu -->|"no"| npu
    npu -->|"yes"| npu_device
    npu -->|"no"| mlu
    mlu -->|"yes"| mlu_device
    mlu -->|"no"| cuda_device
```

Sources: [comfy/model_management.py:195-213]()

**Sources:** [comfy/model_management.py:97-159](), [comfy/model_management.py:161-213](), [comfy/model_management.py:215-230]()

---

## Pinned Memory

`comfy.pinned_memory` manages module-associated host buffers and CUDA host registration. `pin_memory()` exits when pinned memory is disabled or a pin already exists. Otherwise, it obtains pin-state bookkeeping, computes a default size from the module’s weight and bias, releases extra RAM headroom, and checks pin-budget and registration limits. If those checks fail, it attempts to reuse a pin through `_steal_pin()`. [comfy/pinned_memory.py:79-107]()

When allocation proceeds, `pin_memory()` extends a host buffer, exposes a tensor view over the new range, and registers it with `cudaHostRegister`. On registration failure it attempts to free registrations and retry; on a second failure or allocation error it truncates the buffer and may attempt pin reuse. Successful registration records the pin, stack offset, registration status, and accounting totals. [comfy/pinned_memory.py:108-138]()

`get_pin()` can register an existing pin and updates both global and per-subset pinned-memory accounting. `_steal_pin()` synchronizes offload streams before transferring pin metadata from a lower-priority victim. `flush_pin()` writes dirty module weights back using the memory-management tensor-gather and file-slice helpers. [comfy/pinned_memory.py:10-14](), [comfy/pinned_memory.py:23-56](), [comfy/pinned_memory.py:58-77]()

| Function | Role |
|---|---|
| `pin_memory()` | Allocates/registers a host-buffer region for module weights or another subset. |
| `get_pin()` | Retrieves a pin and registers it when required. |
| `_steal_pin()` | Reassigns an existing pin from a lower-priority module after synchronizing offload streams. |
| `flush_pin()` | Writes dirty weight data back to the tensor file slice. |

[comfy/pinned_memory.py:10-14](), [comfy/pinned_memory.py:23-77](), [comfy/pinned_memory.py:79-138]()

**Diagram: pinned-memory allocation and reuse**

```mermaid
flowchart TD
    pin_memory["pin_memory()"]
    disabled["DISABLE_PINNED_MEMORY"]
    existing["get_pin() returns existing pin"]
    budget["ensure_pin_budget() and ensure_pin_registerable()"]
    extend["hostbuf.extend()"]
    register["cudaHostRegister()"]
    retry["free_registrations() then retry registration"]
    steal["_steal_pin()"]
    record["Record pin, stack index, and accounting"]
    pin_memory --> disabled
    disabled -->|"enabled"| existing
    existing -->|"no pin"| budget
    budget -->|"passes"| extend
    budget -->|"fails"| steal
    extend --> register
    register -->|"success"| record
    register -->|"failure"| retry
    retry -->|"failure"| steal
```

Sources: [comfy/pinned_memory.py:79-138]()

**Sources:** [comfy/pinned_memory.py:10-14](), [comfy/pinned_memory.py:23-77](), [comfy/pinned_memory.py:79-138]()

---

## Quantization and Precision Context

`comfy.model_management` detects available PyTorch float8 types at import time and stores them in `FLOAT8_TYPES`. The shown detection checks several float8 variants independently, adding a type only when it is available in the installed PyTorch build. The module also imports `comfy.quant_ops`. [comfy/model_management.py:35](), [comfy/model_management.py:71-95]()

The command-line parser defines mutually exclusive precision options for general execution, the UNet, the VAE, and text encoders. These options describe precision configuration, but the supplied excerpts do not show how those arguments are translated into model-loading decisions or how quantized operators are applied. [comfy/cli_args.py:85-110]()

**Sources:** [comfy/model_management.py:35](), [comfy/model_management.py:71-95](), [comfy/cli_args.py:85-110]()

---

## Natural Language Concepts to Code Entities

This diagram connects user-facing memory and device concepts with the implementation names used in the codebase. [comfy/model_management.py:45-64](), [comfy/model_management.py:195-230](), [main.py:79-83](), [comfy/pinned_memory.py:79-138]()

```mermaid
flowchart LR
    vram_modes["VRAM modes"] --> VRAMState["VRAMState"]
    current_vram["current VRAM mode"] --> vram_state["vram_state"]
    device_choice["device selection"] --> get_torch_device["get_torch_device()"]
    device_list["device enumeration"] --> get_all_devices["get_all_torch_devices()"]
    dynamic_management["DynamicVRAM startup"] --> enables_dynamic_vram["enables_dynamic_vram()"]
    dynamic_management --> control_init["comfy_aimdo.control.init()"]
    host_side_buffer["host buffer"] --> host_buffer["comfy_aimdo.host_buffer"]
    device_side_buffer["VRAM buffer"] --> vram_buffer["comfy_aimdo.vram_buffer"]
    pinned_host_memory["pinned host memory"] --> pin_memory["pin_memory()"]
    pinned_host_memory --> cuda_register["cudaHostRegister()"]
    offload_synchronization["offload stream synchronization"] --> sync_streams["sync_all_offload_streams()"]
```

Sources: [comfy/model_management.py:32-37](), [comfy/model_management.py:45-64](), [comfy/model_management.py:195-230](), [main.py:79-83](), [comfy/pinned_memory.py:79-138]()

**Sources:** [comfy/model_management.py:32-37](), [comfy/model_management.py:45-64](), [comfy/model_management.py:195-230](), [main.py:79-83](), [comfy/pinned_memory.py:79-138]()

---

## References and Further Reading

- VRAM and CPU state enums: [comfy/model_management.py:45-64]()
- Backend detection and device selection: [comfy/model_management.py:97-213]()
- CUDA/ROCm and other device enumeration branches: [comfy/model_management.py:215-230]()
- DynamicVRAM startup initialization: [main.py:79-83]()
- Pinned-memory allocation, registration, reuse, and flushing: [comfy/pinned_memory.py:10-138]()
- Memory-related imports in model management and execution: [comfy/model_management.py:32-37](), [execution.py:13-21]()
- Precision command-line options: [comfy/cli_args.py:85-110]()

**Sources:** [comfy/model_management.py:32-37](), [comfy/model_management.py:45-64](), [comfy/model_management.py:97-230](), [main.py:79-83](), [comfy/pinned_memory.py:10-138](), [execution.py:13-21](), [comfy/cli_args.py:85-110]()

---

# Page: Attention Mechanisms

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/cldm/cldm.py](comfy/cldm/cldm.py)
- [comfy/controlnet.py](comfy/controlnet.py)
- [comfy/ldm/common_dit.py](comfy/ldm/common_dit.py)
- [comfy/ldm/genmo/joint_model/asymm_models_joint.py](comfy/ldm/genmo/joint_model/asymm_models_joint.py)
- [comfy/ldm/genmo/joint_model/layers.py](comfy/ldm/genmo/joint_model/layers.py)
- [comfy/ldm/genmo/joint_model/rope_mixed.py](comfy/ldm/genmo/joint_model/rope_mixed.py)
- [comfy/ldm/genmo/joint_model/temporal_rope.py](comfy/ldm/genmo/joint_model/temporal_rope.py)
- [comfy/ldm/genmo/joint_model/utils.py](comfy/ldm/genmo/joint_model/utils.py)
- [comfy/ldm/genmo/vae/model.py](comfy/ldm/genmo/vae/model.py)
- [comfy/ldm/models/autoencoder.py](comfy/ldm/models/autoencoder.py)
- [comfy/ldm/modules/attention.py](comfy/ldm/modules/attention.py)
- [comfy/ldm/modules/diffusionmodules/model.py](comfy/ldm/modules/diffusionmodules/model.py)
- [comfy/ldm/modules/diffusionmodules/openaimodel.py](comfy/ldm/modules/diffusionmodules/openaimodel.py)
- [comfy/ldm/modules/diffusionmodules/util.py](comfy/ldm/modules/diffusionmodules/util.py)
- [comfy/ldm/modules/sub_quadratic_attention.py](comfy/ldm/modules/sub_quadratic_attention.py)
- [comfy/ldm/modules/temporal_ae.py](comfy/ldm/modules/temporal_ae.py)
- [comfy/multigpu.py](comfy/multigpu.py)
- [comfy/rmsnorm.py](comfy/rmsnorm.py)
- [comfy/text_encoders/long_clipl.py](comfy/text_encoders/long_clipl.py)
- [comfy_extras/nodes_sparse_attention.py](comfy_extras/nodes_sparse_attention.py)

</details>



## Purpose and Scope

This page documents the attention-related code entities visible in the supplied source excerpts: the attention registry, `ComfyAttention`, tensor layout helpers, attention precision selection, and the sub-quadratic implementation. It also explains how `transformer_options` is passed through transformer layers and distinguishes those visible behaviors from backend-dispatch and override details that are not present in the supplied excerpts. [comfy/ldm/modules/attention.py:56-159]()

Sources: [comfy/ldm/modules/attention.py:56-159]()

## Overview

Attention-related code in the supplied excerpts is centered in `comfy/ldm/modules/attention.py`. That file imports the sub-quadratic implementation, checks availability of optional attention packages, and defines a registry for named attention functions. It also contains `ComfyAttention`, which can restore an attention method from serialized configuration when the corresponding `comfy_kitchen` implementation is available. [comfy/ldm/modules/attention.py:14-74]()

The excerpts confirm availability checks for xFormers, Sage Attention, Sage Attention 3, Flash Attention, and Comfy Kitchen INT8 attention. They do not show the implementation of `optimized_attention` or the dispatch conditions among these backends, so no backend priority or fallback sequence can be established from the available source. [comfy/ldm/modules/attention.py:22-57]()

| Code entity | Role established by the supplied excerpt |
|---|---|
| `REGISTERED_ATTENTION_FUNCTIONS` | Dictionary used to store named attention callables. [comfy/ldm/modules/attention.py:58-64]() |
| `register_attention_function` | Adds a callable only if its name is not already registered; otherwise logs a warning. [comfy/ldm/modules/attention.py:59-64]() |
| `get_attention_function` | Returns `optimized_attention` for the name `"optimized"`; otherwise looks up the registry or handles a missing name using `default`. [comfy/ldm/modules/attention.py:66-74]() |
| `ComfyAttention` | Loads serialized attention configuration and selects supported `comfy_kitchen` attention implementations. [comfy/ldm/modules/attention.py:77-110]() |
| `efficient_dot_product_attention` | Implements chunked dot-product attention in the sub-quadratic module. [comfy/ldm/modules/sub_quadratic_attention.py:188-206]() |

Sources: [comfy/ldm/modules/attention.py:22-110](), [comfy/ldm/modules/sub_quadratic_attention.py:188-206]()

### Diagram: Attention Concepts Mapped to Code Entities

```mermaid
flowchart LR
    subgraph NL["Natural Language Space"]
        OptimizedConcept["Optimized attention"]
        RegistryConcept["Named attention registration"]
        ConfigConcept["Serialized attention method"]
        OverrideConcept["Runtime transformer options"]
        ChunkConcept["Chunked sub-quadratic attention"]
    end

    subgraph Code["Code Entity Space"]
        OptimizedFunction["optimized_attention"]
        Registry["REGISTERED_ATTENTION_FUNCTIONS"]
        RegisterFunction["register_attention_function"]
        LookupFunction["get_attention_function"]
        ConfigModule["ComfyAttention"]
        OptionsArgument["transformer_options"]
        ChunkFunction["efficient_dot_product_attention"]
    end

    OptimizedConcept --> OptimizedFunction
    RegistryConcept --> Registry
    RegistryConcept --> RegisterFunction
    RegistryConcept --> LookupFunction
    ConfigConcept --> ConfigModule
    OverrideConcept --> OptionsArgument
    ChunkConcept --> ChunkFunction
```

Sources: [comfy/ldm/modules/attention.py:56-110](), [comfy/ldm/modules/diffusionmodules/openaimodel.py:35-63](), [comfy/ldm/modules/sub_quadratic_attention.py:188-206]()

## Attention Functions, Tensor Layout, and Precision

### `optimized_attention` and tensor preparation

`get_attention_function("optimized")` returns the symbol `optimized_attention`. The supplied excerpt shows the lookup but does not include the definition or body of `optimized_attention`; details such as its input contract, backend selection, and exact output path therefore cannot be documented from these contents. [comfy/ldm/modules/attention.py:66-74]()

The attention module includes `_heads_from_dim`, which checks that a tensor’s final dimension is divisible by the head dimension and returns the resulting head count. `_reshape_qkv_to_heads` reshapes Q, K, and V into head-aware layouts. When grouped-query attention is enabled, it derives K and V head counts from their dimensions and can expand K/V heads using `comfy.ops.repeat_kv_for_gqa`. [comfy/ldm/modules/attention.py:141-159]()

`get_attn_precision` returns `None` when `args.dont_upcast_attention` is set. Otherwise, it uses the configured forced-upcast dtype when the current dtype is present in `FORCE_UPCAST_ATTENTION_DTYPE`; if not, it returns the requested attention precision. [comfy/ldm/modules/attention.py:122-130]()

Sources: [comfy/ldm/modules/attention.py:66-74](), [comfy/ldm/modules/attention.py:122-159]()

### `ComfyAttention` configuration loading

`ComfyAttention` initializes `config`, `function`, and `method` to `None`. Its `with_config` method constructs an instance and loads an encoded configuration through the module state-dict path. [comfy/ldm/modules/attention.py:77-87]()

During `_load_from_state_dict`, the module clears its selected state, reads the serialized `config`, decodes it as JSON, and considers one or more configuration entries. For `comfy_kitchen_int8`, it selects `attention_comfy_kitchen_int8` only when the relevant availability checks pass. For `comfy_kitchen_sol`, it selects a partial application of `attention_comfy_kitchen_sol` with the configured `tau`, provided Sol attention is available. Unknown methods are logged and ignored. The first supported configuration sets `function` and `method`; state loading then continues through the superclass implementation. [comfy/ldm/modules/attention.py:89-110]()

When saving state, `_save_to_state_dict` serializes a non-`None` configuration as UTF-8 JSON bytes stored in a `torch.uint8` tensor under the `config` key. [comfy/ldm/modules/attention.py:112-115]()

Sources: [comfy/ldm/modules/attention.py:77-115]()

### Diagram: Configuration and Function Lookup

```mermaid
flowchart TD
    Lookup["get_attention_function(name, default)"] --> OptimizedName{"name is optimized?"}
    OptimizedName -->|"yes"| OptimizedReturn["return optimized_attention"]
    OptimizedName -->|"no"| RegistryCheck["Check REGISTERED_ATTENTION_FUNCTIONS"]
    RegistryCheck --> Registered{"Name registered?"}
    Registered -->|"yes"| RegisteredReturn["return registered callable"]
    Registered -->|"no"| DefaultCheck{"default supplied?"}
    DefaultCheck -->|"yes"| DefaultReturn["return default"]
    DefaultCheck -->|"no"| KeyError["raise KeyError"]

    Config["ComfyAttention configuration"] --> Decode["Decode JSON config"]
    Decode --> MethodCheck{"Supported comfy_kitchen method?"}
    MethodCheck -->|"comfy_kitchen_int8 and available"| Int8Selection["Set attention_comfy_kitchen_int8"]
    MethodCheck -->|"comfy_kitchen_sol and available"| SolSelection["Set partial attention_comfy_kitchen_sol"]
    MethodCheck -->|"otherwise"| IgnoreMethod["Log unknown method or leave unset"]
```

Sources: [comfy/ldm/modules/attention.py:58-115]()

## Attention Backends and Availability

The attention module performs import-time availability checks for several optional implementations. These checks establish whether packages or kernel support are present; they do not, by themselves, establish which implementation is selected for a particular attention call. [comfy/ldm/modules/attention.py:22-57]()

| Backend or capability | Evidence in supplied source | What can be concluded |
|---|---|---|
| xFormers | Conditional import when `model_management.xformers_enabled()` is true. [comfy/ldm/modules/attention.py:22-24]() | The module imports `xformers` and `xformers.ops` under that condition. |
| Sage Attention | Imports `sageattn`; records availability and whether its signature contains `attn_mask`. [comfy/ldm/modules/attention.py:26-38]() | The excerpt checks package availability and mask-parameter support. If the package is missing while Sage is enabled, it logs an error and exits. |
| Sage Attention 3 | Attempts to import `sageattn3_blackwell` and records availability. [comfy/ldm/modules/attention.py:40-45]() | The excerpt records whether this optional import succeeds. |
| Flash Attention | Imports `flash_attn_func`; records availability. [comfy/ldm/modules/attention.py:47-54]() | If the package is missing while Flash Attention is enabled, the module logs an error and exits. |
| Comfy Kitchen INT8 attention | Calls `comfy_kitchen.int8_attention_is_available()`. [comfy/ldm/modules/attention.py:56-56]() | The excerpt records a capability flag; `ComfyAttention` also checks device-specific availability when loading an INT8 configuration. [comfy/ldm/modules/attention.py:97-101]() |
| PyTorch attention | The supplied attention excerpts do not show a PyTorch backend implementation or its dispatch conditions. | Backend selection details cannot be inferred from these contents. |
| Sub-quadratic attention | Imported as `efficient_dot_product_attention` from `comfy.ldm.modules.sub_quadratic_attention`. [comfy/ldm/modules/attention.py:16-17]() | The implementation is available as an imported function; the supplied excerpt does not show how `optimized_attention` dispatches to it. |

Sources: [comfy/ldm/modules/attention.py:16-57](), [comfy/ldm/modules/attention.py:89-110]()

### Sub-quadratic attention

`efficient_dot_product_attention` accepts `query`, transposed keys (`key_t`), and `value`, plus controls for query and key/value chunk sizes, checkpointing, upcasting, and an optional mask. Its documentation describes an implementation with `O(sqrt(n))` memory requirements. [comfy/ldm/modules/sub_quadratic_attention.py:188-206]()

The shown implementation uses `_query_chunk_attention` to process key/value chunks. For each chunk, it slices the relevant key and value ranges, slices the mask if present, and calls a chunk summarizer. The summarized chunks are then combined using per-chunk maxima and rescaled weights before the accumulated values are normalized. [comfy/ldm/modules/sub_quadratic_attention.py:96-136]()

The chunk summarizer computes scaled query-key scores, optionally upcasts query and keys, subtracts the maximum score for numerical stability, applies a mask when supplied, exponentiates the scores, and calculates weighted values and weight sums. [comfy/ldm/modules/sub_quadratic_attention.py:58-94]()

#### Diagram: Sub-Quadratic Chunk Processing

```mermaid
flowchart TD
    Inputs["query, key_t, value, optional mask"] --> ChunkScanner["_query_chunk_attention"]
    ChunkScanner --> SliceKV["dynamic_slice key and value chunks"]
    SliceKV --> Summarize["_summarize_chunk"]
    Summarize --> ChunkStats["AttnChunk: exp_values, exp_weights_sum, max_score"]
    ChunkStats --> Rescale["Rescale chunk results using global maximum"]
    Rescale --> Normalize["Sum values and weights; normalize"]
    Normalize --> Output["Attention output"]
```

Sources: [comfy/ldm/modules/sub_quadratic_attention.py:37-48](), [comfy/ldm/modules/sub_quadratic_attention.py:58-136]()

## Attention Registration System

The registry is a module-level dictionary, `REGISTERED_ATTENTION_FUNCTIONS`. `register_attention_function(name, func)` inserts a callable only when the name is not already present; repeated names are skipped with a warning rather than replacing the existing entry. [comfy/ldm/modules/attention.py:58-64]()

`get_attention_function(name, default=...)` treats `"optimized"` specially by returning `optimized_attention`. Other names are looked up in the registry. If the name is absent, the function raises `KeyError` when no default was supplied; otherwise, it returns the default value. [comfy/ldm/modules/attention.py:66-74]()

The excerpts show this lookup and registration API, but do not show callers that register particular backend functions or how registry entries are connected to model construction. [comfy/ldm/modules/attention.py:58-74]()

Sources: [comfy/ldm/modules/attention.py:58-74]()

## Runtime `transformer_options`

`transformer_options` is passed through transformer execution in `forward_timestep_embed`. When a layer is a `SpatialVideoTransformer`, the function calls it with `transformer_options`; for a `SpatialTransformer`, it also passes `transformer_options`. After either transformer call, it increments `transformer_options["transformer_index"]` when that key is present. [comfy/ldm/modules/diffusionmodules/openaimodel.py:35-63]()

Before dispatching a layer, `forward_timestep_embed` also checks for `transformer_options["patches"]["forward_timestep_embed_patch"]`. If a registered patch handler matches the layer type, it calls that handler with the layer, inputs, context, and transformer options, then skips the normal layer dispatch for that iteration. [comfy/ldm/modules/diffusionmodules/openaimodel.py:35-46]()

The supplied excerpts do not show an `optimized_attention` wrapper that reads an `"optimized_attention_override"` key, nor do they establish the previously described recursion guard. Consequently, those specific override mechanics cannot be verified here. A sparse-attention extension does describe generic models as using an attention override, but its supplied excerpt does not include the code that installs or invokes that override. [comfy_extras/nodes_sparse_attention.py:1-3]()

### Diagram: `transformer_options` Through Transformer Execution

```mermaid
flowchart TD
    Input["TimestepEmbedSequential.forward"] --> EmbedDispatch["forward_timestep_embed"]
    EmbedDispatch --> PatchCheck{"Matching forward_timestep_embed_patch?"}
    PatchCheck -->|"yes"| PatchHandler["Call matching patch handler"]
    PatchCheck -->|"no"| LayerType{"Layer type"}
    LayerType -->|"SpatialTransformer"| SpatialCall["Call SpatialTransformer with transformer_options"]
    LayerType -->|"SpatialVideoTransformer"| VideoCall["Call SpatialVideoTransformer with transformer_options"]
    LayerType -->|"other"| OtherLayer["Dispatch according to layer type"]
    SpatialCall --> IndexCheck{"transformer_index present?"}
    VideoCall --> IndexCheck
    IndexCheck -->|"yes"| Increment["Increment transformer_index"]
    IndexCheck -->|"no"| Return["Continue layer sequence"]
    Increment --> Return
    PatchHandler --> Return
    OtherLayer --> Return
```

Sources: [comfy/ldm/modules/diffusionmodules/openaimodel.py:35-63]()

## Attention Call Sites

`comfy/cldm/cldm.py` defines an `OptimizedAttention` module with input and output linear projections. Its `forward` method projects the input, splits it into Q, K, and V along dimension 2, calls `optimized_attention(q, k, v, self.heads)`, and applies the output projection. [comfy/cldm/cldm.py:19-32]()

`forward_timestep_embed` dispatches `SpatialTransformer` and `SpatialVideoTransformer` layers with `transformer_options`, demonstrating a separate route by which options are passed into transformer layers. The supplied excerpt does not show the attention call inside those transformer classes. [comfy/ldm/modules/diffusionmodules/openaimodel.py:35-63]()

Sources: [comfy/cldm/cldm.py:19-32](), [comfy/ldm/modules/diffusionmodules/openaimodel.py:35-63]()

### Diagram: Model Call Sites and Attention Entities

```mermaid
flowchart LR
    ControlNetInput["OptimizedAttention.forward"] --> Projection["in_proj"]
    Projection --> Split["Split q, k, v"]
    Split --> OptimizedCall["optimized_attention(q, k, v, heads)"]
    OptimizedCall --> OutputProjection["out_proj"]

    TimestepSequence["TimestepEmbedSequential.forward"] --> EmbedFunction["forward_timestep_embed"]
    EmbedFunction --> SpatialTransformerCall["SpatialTransformer with transformer_options"]
    EmbedFunction --> VideoTransformerCall["SpatialVideoTransformer with transformer_options"]
```

Sources: [comfy/cldm/cldm.py:19-32](), [comfy/ldm/modules/diffusionmodules/openaimodel.py:35-63]()

## Implementation Boundaries

The supplied contents establish the registry API, import-time backend availability checks, `ComfyAttention` configuration handling, Q/K/V head reshaping helpers, and the chunked sub-quadratic algorithm. They also establish that `transformer_options` reaches the spatial and video transformer call sites. [comfy/ldm/modules/attention.py:22-159](), [comfy/ldm/modules/sub_quadratic_attention.py:58-206](), [comfy/ldm/modules/diffusionmodules/openaimodel.py:35-63]()

The supplied excerpt of `comfy/ldm/modules/attention.py` ends at line 179, before the `optimized_attention` implementation. It therefore does not support claims about backend priority, backend-specific tensor layouts, PyTorch SDPA dispatch, split-attention fallback behavior, or an attention-level runtime override callback. [comfy/ldm/modules/attention.py:141-179]()

Sources: [comfy/ldm/modules/attention.py:22-159](), [comfy/ldm/modules/sub_quadratic_attention.py:58-206](), [comfy/ldm/modules/diffusionmodules/openaimodel.py:35-63]()

---

# Page: Image Generation Pipeline

# Image Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/extra_samplers/uni_pc.py](comfy/extra_samplers/uni_pc.py)
- [comfy/k_diffusion/sa_solver.py](comfy/k_diffusion/sa_solver.py)
- [comfy/k_diffusion/sampling.py](comfy/k_diffusion/sampling.py)
- [comfy/sample.py](comfy/sample.py)
- [comfy/samplers.py](comfy/samplers.py)
- [comfy_extras/nodes_ar_video.py](comfy_extras/nodes_ar_video.py)
- [comfy_extras/nodes_custom_sampler.py](comfy_extras/nodes_custom_sampler.py)

</details>



## Purpose and Scope

This page gives a high-level overview of how a ComfyUI image-generation workflow moves from prompt conditioning and latent inputs through sampling to an image. It links to child pages for the details of text encoding, sampling, noise schedules, and VAE processing.

- [Text Encoding and Conditioning](#3.1) — Text encoders, tokens, embeddings, and conditioning.
- [Sampling System](#3.2) — Sampling orchestration, algorithms, and guidance.
- [Noise Schedules and Sigmas](#3.3) — Sigma generation, schedulers, and model sampling.
- [VAE and Latent Space](#3.4) — Latent formats and VAE encoding and decoding.

Sources: [comfy/sample.py:79-89](), [comfy/samplers.py:28-116](), [comfy_extras/nodes_custom_sampler.py:17-65]()

## Pipeline Overview

A typical generation workflow combines prompt conditioning with a latent input, then samples that latent using a model and a sequence of noise levels. The `comfy.sample.sample()` entry point creates a `KSampler` and delegates sampling; custom workflows can instead supply a sampler and sigmas through `sample_custom()`. The sampled output remains a latent for downstream decoding. [comfy/sample.py:79-89]()

This page focuses on how those stages fit together, not their internals. For details, see [Text Encoding and Conditioning](#3.1), [Sampling System](#3.2), [Noise Schedules and Sigmas](#3.3), and [VAE and Latent Space](#3.4).

**Diagram: Workflow concepts mapped to code entities**

```mermaid
flowchart LR
    Prompt["Natural-language prompt"] --> Conditioning["Prompt conditioning"]
    Conditioning --> Sample["comfy.sample.sample"]
    Latent["Latent input"] --> Sample
    Model["Model"] --> Sample
    Sample --> KSampler["comfy.samplers.KSampler"]
    KSampler --> Result["Sampled latent"]
    Result --> Decode["VAE decode"]
    Decode --> Image["Image output"]
```

Sources: [comfy/sample.py:79-89](), [comfy/samplers.py:28-116]()

## Generation Stages

| Stage | Role in the workflow | Code entry point or reference |
|---|---|---|
| Text encoding and conditioning | Turns prompt input into conditioning consumed by sampling. | See [Text Encoding and Conditioning](#3.1). |
| Latent preparation | Provides the latent tensor to be sampled; `prepare_noise()` creates seeded noise matching a latent image’s shape. | `comfy.sample.prepare_noise()` [comfy/sample.py:9-38]() |
| Sigma selection | Supplies noise levels for the sampling process. Scheduler nodes produce sigmas, including through `calculate_sigmas()` or Karras schedule generation. | `BasicScheduler.execute()` and `KarrasScheduler.execute()` [comfy_extras/nodes_custom_sampler.py:17-65]() |
| Sampling | Runs the model-driven denoising process using conditioning, sampler settings, and sigmas. | `sample()` and `sample_custom()` [comfy/sample.py:79-89]() |
| VAE decoding | Converts the sampled latent into an image for output. | See [VAE and Latent Space](#3.4). |

Sources: [comfy/sample.py:9-38](), [comfy/sample.py:79-89](), [comfy_extras/nodes_custom_sampler.py:17-65]()

**Diagram: Data flow through sampling and schedule code**

```mermaid
flowchart LR
    Text["Text prompt"] --> Encode["Text encoding"]
    Encode --> Positive["Positive conditioning"]
    Encode --> Negative["Negative conditioning"]
    Noise["comfy.sample.prepare_noise"] --> Sample["comfy.sample.sample"]
    Positive --> Sample
    Negative --> Sample
    Model["Model"] --> Sample
    Schedule["comfy.samplers.calculate_sigmas"] --> Sampler["comfy.samplers.KSampler"]
    Sample --> Sampler
    Sampler --> Latent["Sampled latent"]
    Latent --> VAE["VAE decode"]
    VAE --> Image["Image"]
```

Sources: [comfy/sample.py:22-38](), [comfy/sample.py:79-89](), [comfy_extras/nodes_custom_sampler.py:32-42]()

## Sampling and Noise Schedule Relationship

The sampling interface accepts either a named sampler and scheduler through `sample()`, or an explicit sampler and sigma tensor through `sample_custom()`. In both cases, the result is moved to ComfyUI’s intermediate device and dtype. [comfy/sample.py:79-89]()

Scheduler nodes can calculate a model-associated schedule or construct one directly. For example, `BasicScheduler` calls `comfy.samplers.calculate_sigmas()`, while `KarrasScheduler` calls `get_sigmas_karras()`. For details, see [Sampling System](#3.2) and [Noise Schedules and Sigmas](#3.3). [comfy_extras/nodes_custom_sampler.py:17-65]()

Sources: [comfy/sample.py:79-89](), [comfy_extras/nodes_custom_sampler.py:17-65]()

## Latent Input and Output

`prepare_noise()` seeds a generator and creates noise with the latent input’s shape. It also supports nested latent tensors and optional noise indices. `fix_empty_latent_channels()` consults the model’s `latent_format` when adjusting empty latents, illustrating that latent preparation depends on model-specific format information. [comfy/sample.py:22-70]()

Sampling returns latent data rather than a decoded image. The VAE stage turns that latent into pixels; see [VAE and Latent Space](#3.4) for encoding, decoding, tiled processing, and latent-format details. [comfy/sample.py:79-89]()

Sources: [comfy/sample.py:22-70](), [comfy/sample.py:79-89]()

## Noise and Sampling Components

The sampling implementation includes noise-schedule utilities and noise samplers. For example, `get_sigmas_karras()` and `get_sigmas_exponential()` construct sigma sequences, while `default_noise_sampler()` produces random noise and `BrownianTreeNoiseSampler` provides a tree-backed alternative. These are implementation options within the broader sampling stage, not separate workflow outputs. [comfy/k_diffusion/sampling.py:19-42](), [comfy/k_diffusion/sampling.py:78-149]()

ComfyUI also exposes scheduler nodes such as `BasicScheduler`, `KarrasScheduler`, `ExponentialScheduler`, and `LaplaceScheduler`. Their outputs are sigma tensors that can be connected to custom sampling workflows. For details, see [Noise Schedules and Sigmas](#3.3). [comfy_extras/nodes_custom_sampler.py:17-42](), [comfy_extras/nodes_custom_sampler.py:47-65](), [comfy_extras/nodes_custom_sampler.py:69-131]()

Sources: [comfy/k_diffusion/sampling.py:19-42](), [comfy/k_diffusion/sampling.py:78-149](), [comfy_extras/nodes_custom_sampler.py:17-131]()

## Related Pipeline Variants

The core pipeline stages can also be used in workflows beyond still-image text-to-image generation. For example, the autoregressive video nodes define video latents, expose a sampler node, and provide image-to-video setup that VAE-encodes a start image. This is a specialized workflow rather than a change to the general overview above. [comfy_extras/nodes_ar_video.py:17-73](), [comfy_extras/nodes_ar_video.py:76-122]()

Sources: [comfy_extras/nodes_ar_video.py:17-73](), [comfy_extras/nodes_ar_video.py:76-122]()

## Summary

The generation path can be read as a sequence of connected responsibilities: encode prompt input into conditioning, prepare a latent and noise, choose a sigma schedule, sample the latent, and decode it through a VAE. ComfyUI exposes these responsibilities as workflow components and Python interfaces, allowing standard and custom sampling paths. [comfy/sample.py:22-38](), [comfy/sample.py:79-89](), [comfy_extras/nodes_custom_sampler.py:17-65]()

Sources: [comfy/sample.py:22-38](), [comfy/sample.py:79-89](), [comfy_extras/nodes_custom_sampler.py:17-65]()

---

# Page: Text Encoding and Conditioning

# Text Encoding and Conditioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/latent_formats.py](comfy/latent_formats.py)
- [comfy/ldm/wan/model.py](comfy/ldm/wan/model.py)
- [comfy/model_base.py](comfy/model_base.py)
- [comfy/model_detection.py](comfy/model_detection.py)
- [comfy/sd.py](comfy/sd.py)
- [comfy/sd1_clip.py](comfy/sd1_clip.py)
- [comfy/sdxl_clip.py](comfy/sdxl_clip.py)
- [comfy/supported_models.py](comfy/supported_models.py)
- [comfy/text_encoders/aura_t5.py](comfy/text_encoders/aura_t5.py)
- [comfy/text_encoders/hidream.py](comfy/text_encoders/hidream.py)
- [comfy/text_encoders/hunyuan_video.py](comfy/text_encoders/hunyuan_video.py)
- [comfy/text_encoders/hydit.py](comfy/text_encoders/hydit.py)
- [comfy/text_encoders/llama.py](comfy/text_encoders/llama.py)
- [comfy/text_encoders/sa_t5.py](comfy/text_encoders/sa_t5.py)
- [comfy/text_encoders/sd2_clip.py](comfy/text_encoders/sd2_clip.py)
- [comfy/text_encoders/sd3_clip.py](comfy/text_encoders/sd3_clip.py)
- [comfy/text_encoders/spiece_tokenizer.py](comfy/text_encoders/spiece_tokenizer.py)
- [comfy_extras/nodes_camera_trajectory.py](comfy_extras/nodes_camera_trajectory.py)
- [comfy_extras/nodes_scail.py](comfy_extras/nodes_scail.py)
- [comfy_extras/nodes_wan.py](comfy_extras/nodes_wan.py)
- [nodes.py](nodes.py)

</details>



## Purpose and scope

This page describes how ComfyUI turns prompt text into encoder outputs and conditioning data, with emphasis on CLIP, T5, and Llama-family support, token weighting, and orchestration across encoders. The supplied code shows the standard CLIP text-encode node, CLIP token-weight processing, SDXL and SD3 multi-encoder implementations, T5-XXL setup, and a Llama module containing decoding-cache machinery. It does not show the Llama text-tokenization or conditioning integration path, so those details are not inferred here. [nodes.py:58-79](), [comfy/sd1_clip.py:27-79](), [comfy/sdxl_clip.py:5-62](), [comfy/text_encoders/sd3_clip.py:11-150](), [comfy/text_encoders/llama.py:1-18](), [comfy/text_encoders/llama.py:24-99]()

Sources: [nodes.py:58-79](), [comfy/sd1_clip.py:27-79](), [comfy/sdxl_clip.py:5-62](), [comfy/text_encoders/sd3_clip.py:11-150](), [comfy/text_encoders/llama.py:1-18](), [comfy/text_encoders/llama.py:24-99]()

---

## Overview

The built-in `CLIPTextEncode` node accepts a text string and a `CLIP` input. Its `encode` method tokenizes the prompt with `clip.tokenize(text)`, then calls `clip.encode_from_tokens_scheduled(tokens)` and returns the result as `CONDITIONING`. If the CLIP input is `None`, the node raises an error. [nodes.py:58-79]()

The encoder implementations expose more than one kind of result. The shared `ClipTokenWeightEncoder` processes token-weight pairs and returns sequence embeddings, a pooled result when available, and optional extra data. In SDXL, the pooled output is taken from CLIP-G; in SD3, CLIP pooled outputs are combined and T5 attention-mask data may be returned as an extra. [comfy/sd1_clip.py:27-79](), [comfy/sdxl_clip.py:56-62](), [comfy/text_encoders/sd3_clip.py:102-150]()

**Prompt-to-conditioning flow**

```mermaid
flowchart LR
    Prompt["text"] --> Node["CLIPTextEncode.encode"]
    Node --> Tokenize["clip.tokenize"]
    Tokenize --> Schedule["clip.encode_from_tokens_scheduled"]
    Schedule --> Result["CONDITIONING"]
    Result --> Consumer["Downstream conditioning consumer"]
```

Sources: [nodes.py:58-79]()

### Natural Language Space to Code Entity Space

The diagram maps user-visible prompt operations to the named code entities that implement them. The arrows describe the call flow visible in `CLIPTextEncode.encode`. [nodes.py:58-79]()

```mermaid
flowchart LR
    NaturalPrompt["Prompt text"] --> CLIPTextEncode["CLIPTextEncode"]
    CLIPTextEncode --> EncodeMethod["encode"]
    EncodeMethod --> TokenizeCall["clip.tokenize"]
    TokenizeCall --> ScheduledEncode["clip.encode_from_tokens_scheduled"]
    ScheduledEncode --> ConditioningType["IO.CONDITIONING"]
```

Sources: [nodes.py:58-79]()

---

## Text encoder architectures

### CLIP

`SDClipModel` is a configurable text-encoder module that builds a transformer from a configuration and supports selectable output layers, including `last`, `pooled`, `hidden`, and `all`. Its constructor records a maximum sequence length, special-token IDs, hidden-state normalization behavior, attention-mask options, and whether projected pooled output is returned. Unless custom operations or quantization metadata provide an alternative, it uses `comfy.ops.manual_cast`. [comfy/sd1_clip.py:81-145]()

The CLIP-family implementations specialize this base:

- The SD1 model’s default configuration uses a 77-token maximum length and CLIP-style start, end, and pad token IDs. [comfy/sd1_clip.py:81-91]()
- `SDXLClipG` configures the CLIP-G model, maps the `penultimate` layer option to hidden layer index `-2`, and uses a 1280-dimensional embedding size for its tokenizer. [comfy/sdxl_clip.py:5-21]()
- The SDXL model combines CLIP-L and CLIP-G. CLIP-L uses hidden layer `-2`; CLIP-G uses its own model configuration. [comfy/sdxl_clip.py:41-46]()

The model catalog associates SD1.5 with `SD1Tokenizer` and `SD1ClipModel`, and SD2 with `SD2Tokenizer` and `SD2ClipModel`. This makes the tokenizer/model pairing explicit in the supported-model configuration. [comfy/supported_models.py:54-99](), [comfy/supported_models.py:100-142]()

### T5

The shown T5 implementation is `T5XXLModel`, a subclass of `SDClipModel` that uses the `T5` model class and a T5-XXL configuration. It uses end token ID `1` and pad token ID `0`; it can enable attention masks and return them as part of the encoder result. [comfy/text_encoders/sd3_clip.py:11-21]()

`T5XXLTokenizer` uses `T5TokenizerFast`, does not add a start token, and configures an embedding size of 4096. Its minimum sequence length defaults to 77, while its maximum length defaults to a large value. [comfy/text_encoders/sd3_clip.py:35-39]()

### Llama-family support

The supplied `comfy/text_encoders/llama.py` excerpt establishes that the module imports attention, model-management, operations, and Qwen-VL components, and defines key/value cache structures such as `FixedKV`, `FixedKVState`, `FixedKVCache`, and `Int8FixedKVCache`. These structures support autoregressive decoding: they track positions and sequence lengths, append or write key/value tensors, and perform attention over cached values. The excerpt does not show the module’s tokenizer class, text-encoding entry point, or conversion into diffusion conditioning, so no such behavior is claimed here. [comfy/text_encoders/llama.py:1-18](), [comfy/text_encoders/llama.py:24-110](), [comfy/text_encoders/llama.py:113-149]()

The broader model loader imports multiple encoder modules, including `comfy.text_encoders.llama` only indirectly through the provided list? The shown `comfy/sd.py` imports many specialized encoder modules but does not list `comfy.text_encoders.llama`; therefore this page does not assert how a Llama encoder is selected by model loading. [comfy/sd.py:47-98]()

### Architecture and code map

**Encoder families in the supplied code**

| Family | Code entities shown | Supported behavior evidenced here |
|---|---|---|
| CLIP | `SDClipModel`, `SDXLClipG`, `SDXLClipModel` | Configurable CLIP transformer, token weighting, selectable hidden-state output, and SDXL dual-encoder combination. [comfy/sd1_clip.py:27-79](), [comfy/sd1_clip.py:81-145](), [comfy/sdxl_clip.py:5-62]() |
| T5 | `T5XXLModel`, `T5XXLTokenizer`, `SD3ClipModel` | T5-XXL tokenization and encoding, optional attention-mask output, and integration with SD3’s CLIP encoders. [comfy/text_encoders/sd3_clip.py:11-21](), [comfy/text_encoders/sd3_clip.py:35-39](), [comfy/text_encoders/sd3_clip.py:60-150]() |
| Llama module | `FixedKV`, `FixedKVState`, `FixedKVCache`, `Int8FixedKVCache` | Key/value cache operations for decoding; text-to-conditioning integration is not shown in the supplied excerpt. [comfy/text_encoders/llama.py:24-149]() |

Sources: [comfy/sd1_clip.py:27-79](), [comfy/sd1_clip.py:81-145](), [comfy/sdxl_clip.py:5-62](), [comfy/text_encoders/sd3_clip.py:11-21](), [comfy/text_encoders/sd3_clip.py:35-39](), [comfy/text_encoders/sd3_clip.py:60-150](), [comfy/text_encoders/llama.py:24-149](), [comfy/supported_models.py:54-142]()

---

## Tokenization and weighted prompting

### Tokenization path

The visible node-level tokenization interface is `clip.tokenize(text)`, called from `CLIPTextEncode.encode`. The SDXL and SD3 tokenizer wrappers expose `tokenize_with_weights(text, return_word_ids=False, **kwargs)` and return a dictionary keyed by encoder: SDXL uses `g` and `l`, while SD3 uses `g`, `l`, and `t5xxl`. [nodes.py:75-79](), [comfy/sdxl_clip.py:24-33](), [comfy/text_encoders/sd3_clip.py:41-52]()

The base `ClipTokenWeightEncoder.encode_token_weights` accepts token-weight pairs. It extracts token IDs, finds the longest section, and detects whether any weight differs from `1.0`. When weighting is needed—or when there are no sections—it encodes an empty-token sequence as a reference. After encoding, it joins section outputs along the sequence axis and moves the result to the intermediate device. [comfy/sd1_clip.py:27-68]()

### Weighted embedding calculation

For a token with weight \(w\), the implementation adjusts its embedding relative to the corresponding empty-prompt embedding:

\[
z_{\text{weighted}} = (z - z_{\text{empty}}) \times w + z_{\text{empty}}
\]

A weight of `1.0` leaves the embedding unchanged. The reference embedding is produced by the additional empty-token sequence, and the per-token adjustment is applied after the encoder forward pass. [comfy/sd1_clip.py:35-45](), [comfy/sd1_clip.py:53-63]()

The function also preserves pooled output from the first encoded result when available. If the encoder returns extra values, they are forwarded in an extra-data dictionary; for `attention_mask`, the implementation selects the prompt sections and flattens the mask before moving it to the intermediate device. [comfy/sd1_clip.py:45-51](), [comfy/sd1_clip.py:70-79]()

### Token weighting flow

```mermaid
flowchart TD
    Pairs["token_weight_pairs"] --> Scan["Find sections and detect non_unit weights"]
    Scan --> EmptyCheck{"Weights present or no sections?"}
    EmptyCheck -->|"Yes"| Empty["Generate empty-token reference"]
    EmptyCheck -->|"No"| EncodeInput["Encode prompt sections"]
    Empty --> EncodeInput
    EncodeInput --> Encoder["self.encode"]
    Encoder --> Outputs["Sequence embeddings and pooled output"]
    Outputs --> Adjust{"Any non_unit weights?"}
    Adjust -->|"Yes"| Formula["Adjust each token relative to empty embedding"]
    Adjust -->|"No"| Join["Join section embeddings"]
    Formula --> Join
    Join --> Return["Return embeddings, pooled output, optional extras"]
```

Sources: [comfy/sd1_clip.py:27-79]()

---

## Multi-encoder orchestration

### SDXL: CLIP-L and CLIP-G

`SDXLTokenizer` runs the prompt through both the CLIP-G and CLIP-L tokenizers and returns their token-weight pairs under `g` and `l`. `SDXLClipModel.encode_token_weights` encodes each stream separately, truncates both outputs to their shared sequence length, concatenates their features along the last dimension, and returns the CLIP-G pooled output. [comfy/sdxl_clip.py:24-33](), [comfy/sdxl_clip.py:56-62]()

### SD3: CLIP-L, CLIP-G, and T5-XXL

`SD3Tokenizer` produces token-weight pairs for `clip_l`, `clip_g`, and `t5xxl`. `SD3ClipModel` can enable or disable each encoder independently. Its encoding method:

1. Encodes CLIP-L and CLIP-G when either CLIP stream has token pairs.
2. Concatenates available CLIP token embeddings along the feature dimension, padding the result to 4096 features.
3. Concatenates the CLIP-L and CLIP-G pooled outputs.
4. Encodes T5-XXL separately and, when configured, copies its attention mask into the extra-data result.
5. Concatenates the CLIP feature sequence and T5 sequence along the sequence dimension.
6. Supplies zero-filled fallback tensors when an encoder output is absent. [comfy/text_encoders/sd3_clip.py:41-52](), [comfy/text_encoders/sd3_clip.py:60-84](), [comfy/text_encoders/sd3_clip.py:102-150]()

### Orchestration and code entities

**Natural Language Space to Code Entity Space: SD3**

```mermaid
flowchart LR
    Prompt["Prompt text"] --> Tokenizer["SD3Tokenizer"]
    Tokenizer --> CL["clip_l token pairs"]
    Tokenizer --> CG["clip_g token pairs"]
    Tokenizer --> T5["t5xxl token pairs"]
    CL --> CLModel["self.clip_l.encode_token_weights"]
    CG --> CGModel["self.clip_g.encode_token_weights"]
    T5 --> T5Model["self.t5xxl.encode_token_weights"]
    CLModel --> FeatureJoin["torch.cat along dim=-1"]
    CGModel --> FeatureJoin
    FeatureJoin --> FeaturePad["torch.nn.functional.pad to 4096"]
    FeaturePad --> SequenceJoin["torch.cat with t5_out along dim=-2"]
    T5Model --> SequenceJoin
    SequenceJoin --> Output["out, pooled, extra"]
```

Sources: [comfy/text_encoders/sd3_clip.py:41-52](), [comfy/text_encoders/sd3_clip.py:102-150]()

### Encoder combination summary

| Model implementation | Tokenizer keys | Sequence combination | Pooled output |
|---|---|---|---|
| SDXL | `l`, `g` | Truncate to the shorter sequence length, then concatenate features along `dim=-1`. [comfy/sdxl_clip.py:56-62]() | CLIP-G pooled output. [comfy/sdxl_clip.py:56-62]() |
| SD3 | `l`, `g`, `t5xxl` | Concatenate CLIP-L/CLIP-G features along `dim=-1`, pad CLIP features to 4096, then append T5 along `dim=-2`. [comfy/text_encoders/sd3_clip.py:102-143]() | Concatenate CLIP-L and CLIP-G pooled outputs; a zero-filled fallback is used when none is produced. [comfy/text_encoders/sd3_clip.py:111-131](), [comfy/text_encoders/sd3_clip.py:144-149]() |

Sources: [comfy/sdxl_clip.py:24-33](), [comfy/sdxl_clip.py:56-62](), [comfy/text_encoders/sd3_clip.py:41-52](), [comfy/text_encoders/sd3_clip.py:102-150]()

---

## Conditioning structure and manipulation

### Conditioning returned by text encoding

`CLIPTextEncode` declares `IO.CONDITIONING` as its return type and returns the scheduled encoding result as a single node output. The supplied code does not define a universal tensor layout for all conditioning implementations, so tensor dimensions should be understood in the context of the specific encoder. [nodes.py:58-79]()

The CLIP token-weight encoder returns sequence embeddings and pooled output as separate values when available, with optional extras. The SDXL encoder combines CLIP-L and CLIP-G sequence features and returns the CLIP-G pooled output. The SD3 encoder returns a sequence output, a pooled output, and an extra-data dictionary that can carry T5’s attention mask. [comfy/sd1_clip.py:45-79](), [comfy/sdxl_clip.py:56-62](), [comfy/text_encoders/sd3_clip.py:133-150]()

### Built-in conditioning operations shown

The supplied `nodes.py` excerpt defines several operations on conditioning lists:

- `ConditioningCombine` adds the two conditioning lists with `conditioning_1 + conditioning_2`. [nodes.py:82-94]()
- `ConditioningAverage` blends the first source conditioning tensor into each target tensor using `conditioning_to_strength`. It aligns the source sequence length to the target by slicing or zero-padding, and blends pooled outputs when present. [nodes.py:96-134]()
- `ConditioningConcat` appends the first source tensor to each target tensor along sequence dimension `1`. [nodes.py:136-162]()
- `ConditioningMultiply` scales the conditioning tensor and, when present, its `pooled_output`; the excerpt also shows it calling `node_helpers.conditioning_set_values` to preserve updated values. [nodes.py:164-183]()

These operations act on conditioning data after text encoding; they are distinct from token weighting, which adjusts token embeddings inside `ClipTokenWeightEncoder`. [comfy/sd1_clip.py:27-79](), [nodes.py:82-183]()

### Conditioning combination flow

```mermaid
flowchart TD
    EncodedA["Encoded conditioning A"] --> Combine["ConditioningCombine.combine"]
    EncodedB["Encoded conditioning B"] --> Combine
    EncodedA --> Average["ConditioningAverage.addWeighted"]
    EncodedB --> Average
    EncodedA --> Concat["ConditioningConcat.concat"]
    EncodedB --> Concat
    EncodedA --> Multiply["ConditioningMultiply.multiply"]
    Scale["multiplier"] --> Multiply
    Combine --> Combined["conditioning_1 + conditioning_2"]
    Average --> Blended["Blended sequence and pooled output"]
    Concat --> Joined["Sequence concatenation"]
    Multiply --> Scaled["Scaled sequence and pooled output"]
```

Sources: [nodes.py:82-94](), [nodes.py:96-134](), [nodes.py:136-162](), [nodes.py:164-183]()

### Additional conditioning metadata example

The Wan image-to-video node demonstrates that conditioning can carry model-specific values beyond text embeddings. When a start image is supplied, it encodes the image with the VAE and attaches `concat_latent_image` and `concat_mask` to both positive and negative conditioning. If a CLIP Vision output is supplied, it attaches `clip_vision_output` to both. The node returns the updated positive and negative conditioning alongside a latent output. [comfy_extras/nodes_wan.py:18-67]()

Sources: [comfy_extras/nodes_wan.py:18-67]()

---

## Summary

The visible text-encoding path begins at `CLIPTextEncode`, which tokenizes prompt text and invokes scheduled encoding. `ClipTokenWeightEncoder` handles weighted token embeddings by comparing them with an empty-prompt reference. SDXL combines CLIP-L and CLIP-G features; SD3 combines CLIP-L, CLIP-G, and T5-XXL outputs using explicit feature padding and sequence concatenation. The provided Llama excerpt documents decoding caches, but not a complete path from Llama tokenization to diffusion conditioning. [nodes.py:58-79](), [comfy/sd1_clip.py:27-79](), [comfy/sdxl_clip.py:24-62](), [comfy/text_encoders/sd3_clip.py:41-150](), [comfy/text_encoders/llama.py:24-149]()

Sources: [nodes.py:58-79](), [comfy/sd1_clip.py:27-79](), [comfy/sdxl_clip.py:24-62](), [comfy/text_encoders/sd3_clip.py:41-150](), [comfy/text_encoders/llama.py:24-149]()

---

# Page: Sampling System

# Sampling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/extra_samplers/uni_pc.py](comfy/extra_samplers/uni_pc.py)
- [comfy/k_diffusion/sa_solver.py](comfy/k_diffusion/sa_solver.py)
- [comfy/k_diffusion/sampling.py](comfy/k_diffusion/sampling.py)
- [comfy/sample.py](comfy/sample.py)
- [comfy/samplers.py](comfy/samplers.py)
- [comfy_extras/nodes_advanced_samplers.py](comfy_extras/nodes_advanced_samplers.py)
- [comfy_extras/nodes_apg.py](comfy_extras/nodes_apg.py)
- [comfy_extras/nodes_ar_video.py](comfy_extras/nodes_ar_video.py)
- [comfy_extras/nodes_attention_multiply.py](comfy_extras/nodes_attention_multiply.py)
- [comfy_extras/nodes_custom_sampler.py](comfy_extras/nodes_custom_sampler.py)
- [comfy_extras/nodes_fresca.py](comfy_extras/nodes_fresca.py)
- [comfy_extras/nodes_lora_extract.py](comfy_extras/nodes_lora_extract.py)

</details>



## Purpose and scope

ComfyUI’s sampling layer connects latent noise, conditioning, a sampler, and a sequence of noise levels to produce sampled latents. This page describes the parts supported by the supplied source excerpts: the sampling entry points, conditioning-area preparation, scheduler examples, selected sampler implementations, and several guidance extensions. The excerpts do not include the implementations of `CFGGuider`, the main conditioning-batch loop, inpainting-mask application inside the sampler, or the NAG, TCFG, CFGZeroStar, and Mahiro nodes; those behaviors are therefore not specified here. [comfy/sample.py:9-89](), [comfy/samplers.py:28-116](), [comfy/k_diffusion/sampling.py:19-88]()

Sources: [comfy/sample.py:9-89](), [comfy/samplers.py:28-116](), [comfy/k_diffusion/sampling.py:19-88]()

---

## System architecture

The sampling path exposed by the supplied code has two entry points in `comfy.sample`: `sample()` constructs a `KSampler` and calls its `sample()` method, while `sample_custom()` calls `comfy.samplers.sample()` with a sampler and sigmas supplied by the caller. Both move the resulting samples to ComfyUI’s intermediate device and dtype. [comfy/sample.py:79-89]()

The excerpts show conditioning-area preparation in `get_area_and_mult()` and selected scheduler and sampler implementations. They do not show the body of `KSampler`, `CFGGuider`, `comfy.samplers.sample()`, or the full orchestration connecting these pieces. [comfy/sample.py:79-89](), [comfy/samplers.py:28-116]()

### Architecture overview

The diagram connects user-facing sampling entry points and node names to code entities visible in the supplied excerpts. It intentionally does not depict unseen call relationships between `KSampler`, `CFGGuider`, and the internal sampling loop. [comfy/sample.py:79-89](), [comfy_extras/nodes_custom_sampler.py:17-65](), [comfy_extras/nodes_advanced_samplers.py:13-62](), [comfy_extras/nodes_fresca.py:56-103](), [comfy_extras/nodes_apg.py:13-99]()

**Diagram: Sampling entry points and visible code entities**

```mermaid
graph LR
    Sample["sample()<br/>comfy/sample.py"] --> KSampler["comfy.samplers.KSampler"]
    SampleCustom["sample_custom()<br/>comfy/sample.py"] --> SamplersSample["comfy.samplers.sample()"]
    BasicScheduler["BasicScheduler<br/>nodes_custom_sampler.py"] --> CalculateSigmas["comfy.samplers.calculate_sigmas()"]
    KarrasScheduler["KarrasScheduler<br/>nodes_custom_sampler.py"] --> GetSigmasKarras["get_sigmas_karras()"]
    SamplerLCM["SamplerLCM<br/>nodes_advanced_samplers.py"] --> KsamplerFactory["comfy.samplers.ksampler()"]
    FreSca["FreSca<br/>nodes_fresca.py"] --> PreCFGHook["set_model_sampler_pre_cfg_function()"]
    APG["APG<br/>nodes_apg.py"] --> PreCFGHook
```

Sources: [comfy/sample.py:79-89](), [comfy_extras/nodes_custom_sampler.py:17-65](), [comfy_extras/nodes_advanced_samplers.py:89-117](), [comfy_extras/nodes_fresca.py:80-103](), [comfy_extras/nodes_apg.py:53-99]()

### Sampling entry points

`sample()` accepts a model, noise, step count, CFG scale, sampler and scheduler names, positive and negative conditioning, and a latent image. It creates `comfy.samplers.KSampler` with the model’s load device and model options, then passes the sampling inputs to `sampler.sample()`. The returned tensor is moved to the intermediate device and dtype. [comfy/sample.py:79-84]()

`sample_custom()` instead accepts a sampler object and a sigma tensor and forwards them to `comfy.samplers.sample()` along with conditioning, latent image, optional noise mask, callback, and seed. It also moves the result to the intermediate device and dtype. [comfy/sample.py:86-89]()

Sources: [comfy/sample.py:79-89]()

---

## Sampling loop and algorithms

The supplied source excerpts show individual sampling algorithms and their shared conventions, but do not include the main sampling-loop implementation in `comfy.samplers` or the bodies of the standard k-diffusion algorithms. The following details are therefore limited to shown sampler code. [comfy/k_diffusion/sampling.py:63-88](), [comfy_extras/nodes_advanced_samplers.py:13-38](), [comfy_extras/nodes_advanced_samplers.py:65-86]()

The `sample_lcm_upscale()` implementation iterates over adjacent sigma values. At each iteration it calls the model with the current latent and sigma, optionally invokes a callback with the latent, step index, sigma, and denoised prediction, assigns the prediction to `x`, optionally upscales it, and adds noise when the next sigma is positive. [comfy_extras/nodes_advanced_samplers.py:13-38]()

`sample_euler_pp()` installs a post-CFG function that captures the unconditional denoised prediction. Its loop calls the model, calculates a derivative using `to_d()`, optionally reports a callback, and updates the latent by the derivative times the sigma interval. [comfy_extras/nodes_advanced_samplers.py:65-86]()

The k-diffusion excerpt defines `to_d()` as converting a denoiser output into a derivative, and `get_ancestral_step()` as calculating `sigma_down` and `sigma_up` for an ancestral step. `default_noise_sampler()` returns a callable that generates random noise, optionally using a seeded generator. [comfy/k_diffusion/sampling.py:63-88]()

### Example sampler loop in `sample_lcm_upscale`

**Diagram: LCM upscale sampler iteration**

```mermaid
flowchart TD
    Start["sample_lcm_upscale()"] --> Iterate["Iterate over sigmas[i] to sigmas[i + 1]"]
    Iterate --> Model["model(x, sigmas[i] * s_in)"]
    Model --> Callback["Optional callback"]
    Callback --> Denoised["x = denoised"]
    Denoised --> Upscale{"Upscale at this step?"}
    Upscale -->|"Yes"| Resize["common_upscale()"]
    Upscale -->|"No"| NextSigma{"sigmas[i + 1] > 0?"}
    Resize --> NextSigma
    NextSigma -->|"Yes"| AddNoise["Add sigma-scaled random noise"]
    NextSigma -->|"No"| Continue["Continue or return"]
    AddNoise --> Continue
    Continue --> Iterate
```

Sources: [comfy_extras/nodes_advanced_samplers.py:13-38]()

### Sampler node adapters

The custom sampler nodes expose sampler factories as workflow outputs. `SamplerLCM` calls `comfy.samplers.ksampler("lcm", ...)` with its noise options. `SamplerEulerCFGpp` chooses between the `euler_cfg_pp` factory and a `KSAMPLER` wrapping `sample_euler_pp()`. `SamplerLCMUpscale` wraps `sample_lcm_upscale()` in a `KSAMPLER` with upscale options. [comfy_extras/nodes_advanced_samplers.py:41-62](), [comfy_extras/nodes_advanced_samplers.py:89-140]()

Sources: [comfy_extras/nodes_advanced_samplers.py:41-62](), [comfy_extras/nodes_advanced_samplers.py:89-140]()

---

## Conditioning processing and area masking

`get_area_and_mult()` prepares a conditioning entry for a model call. It reads the latent’s spatial dimensions, rejects the conditioning when its optional `timestep_start` or `timestep_end` constraints do not include the current timestep, and normalizes the optional `area` description to the number of latent dimensions. [comfy/samplers.py:33-50]()

When an area is present, the function narrows the input latent along each spatial dimension, limiting the requested extent to the available input size. It separately applies the corresponding spatial narrowing to a provided mask. [comfy/samplers.py:55-74]()

The multiplier is the mask scaled by optional `mask_strength` and conditioning `strength`. If no mask is supplied, the function creates a tensor of ones matching the sliced input. For area conditioning without a mask, it applies an edge-weight adjustment with a `fuzz` value of 8. [comfy/samplers.py:52-93]()

Each entry in `conds["model_conds"]` is processed with the input batch size and the area. The function also carries through optional hooks and control data, and can construct GLIGEN patches. It returns these values in a `cond_obj` named tuple. [comfy/samplers.py:94-116]()

### `get_area_and_mult()` output

| Field | Meaning in the returned object | Source |
|---|---|---|
| `input_x` | The full or area-sliced latent input. | [comfy/samplers.py:55-60](), [comfy/samplers.py:115-116]() |
| `mult` | The area mask multiplied by conditioning strength. | [comfy/samplers.py:61-79](), [comfy/samplers.py:115-116]() |
| `conditioning` | Processed model conditioning entries. | [comfy/samplers.py:94-97](), [comfy/samplers.py:115-116]() |
| `area` | The normalized area description, or `None`. | [comfy/samplers.py:34-50](), [comfy/samplers.py:115-116]() |
| `control` | Optional control value from the conditioning dictionary. | [comfy/samplers.py:99-100](), [comfy/samplers.py:115-116]() |
| `patches` | Optional GLIGEN patches. | [comfy/samplers.py:102-114](), [comfy/samplers.py:115-116]() |
| `uuid` | Conditioning identifier read from `conds["uuid"]`. | [comfy/samplers.py:115-116]() |
| `hooks` | Optional hooks from the conditioning dictionary. | [comfy/samplers.py:99-100](), [comfy/samplers.py:115-116]() |

Sources: [comfy/samplers.py:33-116]()

### Conditioning concatenation compatibility

The supplied code includes checks used to determine whether conditioning entries are compatible for concatenation. `cond_equal_size()` requires matching keys and requires each corresponding conditioning object to report that it can concatenate with its counterpart. `can_concat_cond()` additionally requires matching input tensor shapes and identical control and patch objects (including both being `None`). `cond_cat()` concatenates each conditioning key and can move concatenated values to a requested device. [comfy/samplers.py:118-163]()

Sources: [comfy/samplers.py:118-163]()

---

## Batching and inpainting masks

The shown conditioning helpers support compatibility checks and concatenation of conditioning objects, but the supplied excerpts do not include the `calc_cond_batch()` implementation. They therefore do not establish its complete grouping policy, model-call count, or output-accumulation behavior. [comfy/samplers.py:118-163]()

The `get_area_and_mult()` mask is used to form the `mult` value associated with a conditioning area. Separately, `sample()` and `sample_custom()` accept a `noise_mask` argument and pass it to the underlying sampler using the `denoise_mask` parameter. The excerpt does not show how `denoise_mask` is applied during sampling, so it does not support a more detailed account of inpainting behavior. [comfy/samplers.py:61-79](), [comfy/sample.py:79-89]()

Sources: [comfy/samplers.py:61-79](), [comfy/sample.py:79-89]()

---

## Noise schedules

Schedulers produce sigma sequences used by sampling algorithms. The k-diffusion excerpt shows Karras, exponential, polyexponential, variance-preserving, and Laplace schedule functions. Karras, exponential, polyexponential, and VP append a zero sigma to the generated sequence; the shown Laplace function returns its clamped values directly. [comfy/k_diffusion/sampling.py:19-59]()

The custom-sampler nodes expose several schedule choices. `BasicScheduler` obtains sigmas through `comfy.samplers.calculate_sigmas()` and selects the final `steps + 1` values after accounting for denoise. `KarrasScheduler`, `ExponentialScheduler`, `PolyexponentialScheduler`, and `LaplaceScheduler` call the corresponding functions in `comfy.k_diffusion.sampling`. [comfy_extras/nodes_custom_sampler.py:17-42](), [comfy_extras/nodes_custom_sampler.py:47-133]()

| Schedule | Implementation shown |
|---|---|
| Karras | `get_sigmas_karras()` interpolates between transformed sigma bounds using `rho`, then appends zero. [comfy/k_diffusion/sampling.py:23-29]() |
| Exponential | `get_sigmas_exponential()` spaces values linearly in log sigma, then appends zero. [comfy/k_diffusion/sampling.py:32-35]() |
| Polyexponential | `get_sigmas_polyexponential()` interpolates in log sigma using a powered ramp, then appends zero. [comfy/k_diffusion/sampling.py:38-42]() |
| VP | `get_sigmas_vp()` computes a continuous VP schedule and appends zero. [comfy/k_diffusion/sampling.py:45-49]() |
| Laplace | `get_sigmas_laplace()` computes and clamps a Laplace-based sequence. [comfy/k_diffusion/sampling.py:52-59]() |

Sources: [comfy/k_diffusion/sampling.py:19-59](), [comfy_extras/nodes_custom_sampler.py:17-42](), [comfy_extras/nodes_custom_sampler.py:47-133]()

---

## CFGGuider and guidance methods

The supplied excerpt from `comfy/samplers.py` ends before the `CFGGuider` definition. It does not show the class API, how it stores conditioning, how it invokes CFG, or how it participates in the sampling loop. Consequently, this page does not attribute unshown guider behavior to `CFGGuider`. [comfy/samplers.py:1-190]()

The supplied APG and FreSca implementations demonstrate a guidance-extension pattern: clone the input model, register a sampler pre-CFG function on the clone, and return the cloned model from a node. The callback arguments and CFG processing contract are consumed by these extensions, but the registration and execution internals are not present in the supplied excerpts. [comfy_extras/nodes_apg.py:53-99](), [comfy_extras/nodes_fresca.py:80-103]()

### APG

`APG.execute()` maintains a running guidance average and previous sigma inside its callback. With at least two conditioning outputs, it computes `guidance = cond - uncond`; optional momentum blends the current guidance into the running average. If `norm_threshold` is positive, it limits the guidance norm. [comfy_extras/nodes_apg.py:53-89]()

The helper `project()` separates a vector into components parallel and orthogonal to another vector. APG applies it to the guidance and conditional output, scales the parallel component by `eta`, combines the components, and returns a modified conditional output alongside the unconditional output and any remaining conditioning outputs. [comfy_extras/nodes_apg.py:7-11](), [comfy_extras/nodes_apg.py:90-99]()

Sources: [comfy_extras/nodes_apg.py:7-11](), [comfy_extras/nodes_apg.py:53-99]()

### FreSca

`Fourier_filter()` computes a two-dimensional FFT over the final two tensor dimensions, shifts low frequencies to the center, applies `scale_low` in a centered frequency region and `scale_high` elsewhere, then transforms back and restores the input dtype. [comfy_extras/nodes_fresca.py:8-53]()

`FreSca.execute()` defines a pre-CFG callback. When conditional and unconditional outputs are available, it filters their difference, adds the filtered guidance back to the unconditional output, and returns the resulting conditional output with the other outputs. It installs the callback on a cloned model using `set_model_sampler_pre_cfg_function()`. [comfy_extras/nodes_fresca.py:80-103]()

Sources: [comfy_extras/nodes_fresca.py:8-53](), [comfy_extras/nodes_fresca.py:80-103]()

### NAG, TCFG, CFGZeroStar, and Mahiro

The supplied file contents do not include the implementations or node definitions for NAG, TCFG, CFGZeroStar, or Mahiro. Their algorithms, parameters, and integration points cannot be established from the available excerpts. [comfy/samplers.py:1-190]()

Sources: [comfy/samplers.py:1-190]()

### Guidance concepts mapped to code entities

**Diagram: Guidance names and shown code entities**

```mermaid
graph LR
    APGName["Adaptive Projected Guidance<br/>APG"] --> APGClass["APG.execute()<br/>nodes_apg.py"]
    APGClass --> PreCFG["set_model_sampler_pre_cfg_function()"]
    APGClass --> Project["project()"]
    FreScaName["Frequency guidance<br/>FreSca"] --> FreScaClass["FreSca.execute()<br/>nodes_fresca.py"]
    FreScaClass --> FourierFilter["Fourier_filter()"]
    FreScaClass --> PreCFG
    CFGGuiderName["CFGGuider"] -.-> Unavailable["Definition not present in supplied excerpt"]
    NAGName["NAG"] -.-> Unavailable
    TCFGName["TCFG"] -.-> Unavailable
    CFGZeroStarName["CFGZeroStar"] -.-> Unavailable
    MahiroName["Mahiro"] -.-> Unavailable
```

Sources: [comfy/samplers.py:1-190](), [comfy_extras/nodes_apg.py:7-11](), [comfy_extras/nodes_apg.py:53-99](), [comfy_extras/nodes_fresca.py:8-53](), [comfy_extras/nodes_fresca.py:80-103]()

---

## Summary

The supplied code establishes sampling entry points in `comfy.sample`, conditioning-area and mask preparation in `get_area_and_mult()`, conditioning concatenation helpers, several sigma schedule functions, and examples of sampler and guidance extensions. [comfy/sample.py:79-89](), [comfy/samplers.py:33-163](), [comfy/k_diffusion/sampling.py:19-88](), [comfy_extras/nodes_advanced_samplers.py:13-140](), [comfy_extras/nodes_apg.py:53-99](), [comfy_extras/nodes_fresca.py:80-103]()

The excerpts do not contain enough implementation to document the `CFGGuider` class, the main conditioning batching loop, sampler-side inpainting-mask application, or NAG, TCFG, CFGZeroStar, and Mahiro in technical detail. Those areas require the corresponding source definitions before their behavior can be stated reliably. [comfy/samplers.py:1-190](), [comfy/sample.py:79-89]()

Sources: [comfy/sample.py:79-89](), [comfy/samplers.py:1-190](), [comfy/samplers.py:33-163](), [comfy/k_diffusion/sampling.py:19-88](), [comfy_extras/nodes_advanced_samplers.py:13-140](), [comfy_extras/nodes_apg.py:53-99](), [comfy_extras/nodes_fresca.py:80-103]()

---

# Page: Noise Schedules and Sigmas

# Noise Schedules and Sigmas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/bg_removal_model.py](comfy/bg_removal_model.py)
- [comfy/extra_samplers/uni_pc.py](comfy/extra_samplers/uni_pc.py)
- [comfy/k_diffusion/sa_solver.py](comfy/k_diffusion/sa_solver.py)
- [comfy/k_diffusion/sampling.py](comfy/k_diffusion/sampling.py)
- [comfy/model_sampling.py](comfy/model_sampling.py)
- [comfy/sample.py](comfy/sample.py)
- [comfy/samplers.py](comfy/samplers.py)
- [comfy/supported_models_base.py](comfy/supported_models_base.py)
- [comfy_extras/nodes_align_your_steps.py](comfy_extras/nodes_align_your_steps.py)
- [comfy_extras/nodes_ar_video.py](comfy_extras/nodes_ar_video.py)
- [comfy_extras/nodes_compositing.py](comfy_extras/nodes_compositing.py)
- [comfy_extras/nodes_custom_sampler.py](comfy_extras/nodes_custom_sampler.py)
- [comfy_extras/nodes_mask.py](comfy_extras/nodes_mask.py)
- [comfy_extras/nodes_model_advanced.py](comfy_extras/nodes_model_advanced.py)
- [comfy_extras/nodes_post_processing.py](comfy_extras/nodes_post_processing.py)
- [comfy_extras/nodes_preview_any.py](comfy_extras/nodes_preview_any.py)
- [node_helpers.py](node_helpers.py)
- [tests-unit/comfy_extras_test/image_blend_alpha_test.py](tests-unit/comfy_extras_test/image_blend_alpha_test.py)
- [tests-unit/comfy_extras_test/image_quantize_alpha_test.py](tests-unit/comfy_extras_test/image_quantize_alpha_test.py)
- [tests-unit/comfy_extras_test/nodes_compositing_test.py](tests-unit/comfy_extras_test/nodes_compositing_test.py)
- [tests-unit/comfy_extras_test/nodes_preview_any_test.py](tests-unit/comfy_extras_test/nodes_preview_any_test.py)

</details>



## Purpose and scope

This page describes how ComfyUI represents noise levels as sigma tensors, how the provided scheduler implementations construct those tensors, and how model-sampling parameterizations interpret sigma and model outputs. It also identifies the advanced scheduler and model-patching nodes in the supplied code excerpts; details that cannot be verified from those excerpts are called out explicitly. [comfy/k_diffusion/sampling.py:19-49](), [comfy/model_sampling.py:30-101](), [comfy_extras/nodes_custom_sampler.py:17-169](), [comfy_extras/nodes_model_advanced.py:13-92]()

Sources: [comfy/k_diffusion/sampling.py:19-49](), [comfy/model_sampling.py:30-101](), [comfy_extras/nodes_custom_sampler.py:17-169](), [comfy_extras/nodes_model_advanced.py:13-92]()

## Overview: Sigmas in Diffusion Sampling

A sigma is a noise-level value used by the sampling process. A schedule supplies an ordered tensor of sigma values; the shown schedule helpers append a zero endpoint, while other scheduler nodes may construct their endpoint in their own implementation. [comfy/k_diffusion/sampling.py:19-49](), [comfy_extras/nodes_custom_sampler.py:150-156]()

For discrete model sampling, `ModelSamplingDiscrete` builds a beta/alpha schedule and derives sigma-related values from it; the class also exposes methods for mapping between sigma and timestep. [comfy/model_sampling.py:151-179]()

Model parameterizations determine how sigma is used to prepare model input, interpret model output, and scale noise. For example, `EPS.calculate_denoised` computes `model_input - model_output * sigma`, while `CONST.noise_scaling` mixes noise and latent using sigma and an optional `noise_scale`. [comfy/model_sampling.py:30-50](), [comfy/model_sampling.py:86-101]()

### Sigma generation and sampling data flow

This diagram links scheduler-node names and helper functions to the `Sigmas` output and the sampling entry points visible in the supplied excerpts. The detailed internal loop is not shown in the supplied `comfy.samplers.py` excerpt, so the diagram does not assert its call sequence. [comfy_extras/nodes_custom_sampler.py:17-108](), [comfy/k_diffusion/sampling.py:19-42](), [comfy/sample.py:79-89]()

**Title: Scheduler Node to Sampling Entry Point**

```mermaid
flowchart LR
    A["BasicScheduler.execute"] --> B["comfy.samplers.calculate_sigmas"]
    C["KarrasScheduler.execute"] --> D["get_sigmas_karras"]
    E["ExponentialScheduler.execute"] --> F["get_sigmas_exponential"]
    B --> G["Sigmas tensor"]
    D --> G
    F --> G
    G --> H["comfy.sample.sample"]
    G --> I["comfy.sample.sample_custom"]
    H --> J["KSampler.sample"]
    I --> K["comfy.samplers.sample"]
```

Sources: [comfy_extras/nodes_custom_sampler.py:17-108](), [comfy/k_diffusion/sampling.py:19-42](), [comfy/sample.py:79-89]()

## Sigma generation

The shown `comfy.k_diffusion.sampling` helpers construct schedules from a requested number of steps and schedule-specific parameters. `append_zero` appends a single zero to a tensor; the Karras, exponential, polyexponential, and VP helpers use it for their returned schedules. [comfy/k_diffusion/sampling.py:19-49]()

| Helper | Construction | Return behavior |
|---|---|---|
| `get_sigmas_karras` | Interpolates a linear ramp between the inverse-`rho` powers of `sigma_max` and `sigma_min`, then raises the values to `rho`. | Appends zero and moves the result to `device`. [comfy/k_diffusion/sampling.py:23-29]() |
| `get_sigmas_exponential` | Linearly spaces values in log-sigma space from `log(sigma_max)` to `log(sigma_min)`, then exponentiates. | Appends zero. [comfy/k_diffusion/sampling.py:32-35]() |
| `get_sigmas_polyexponential` | Raises a descending ramp to `rho` and uses it to interpolate between log-sigma endpoints. | Appends zero. [comfy/k_diffusion/sampling.py:38-42]() |
| `get_sigmas_vp` | Samples `t` from `1` down to `eps_s` and computes the square root of `expm1(beta_d * t² / 2 + beta_min * t)`. | Appends zero. [comfy/k_diffusion/sampling.py:45-49]() |
| `get_sigmas_laplace` | Transforms a unit-interval grid through a Laplace-shaped expression controlled by `mu` and `beta`, exponentiates, then clamps to the supplied bounds. | Returns the clamped values directly; the shown implementation does not append zero. [comfy/k_diffusion/sampling.py:52-59]() |

`append_zero` concatenates a one-element zero tensor using the input tensor’s dtype and device. It is therefore a schedule endpoint operation, not a general guarantee for every node that returns sigmas. [comfy/k_diffusion/sampling.py:19-20](), [comfy/k_diffusion/sampling.py:23-49]()

Sources: [comfy/k_diffusion/sampling.py:19-59]()

## Noise schedulers

The scheduler nodes in `comfy_extras/nodes_custom_sampler.py` expose schedule parameters through their schemas and return sigma tensors through `io.NodeOutput`. `BasicScheduler` obtains `model_sampling` from the model and calls `comfy.samplers.calculate_sigmas`; the Karras and exponential nodes call their corresponding helpers directly. [comfy_extras/nodes_custom_sampler.py:17-108]()

| Node or schedule | Inputs / implementation shown | Notes |
|---|---|---|
| `BasicScheduler` | Takes `model`, `scheduler`, `steps`, and `denoise`; calls `calculate_sigmas` with the model’s `model_sampling` object. | For `denoise < 1`, it increases `total_steps` to `int(steps / denoise)` and returns the final `steps + 1` values; for nonpositive denoise it returns an empty float tensor. [comfy_extras/nodes_custom_sampler.py:17-45]() |
| `KarrasScheduler` | Takes `steps`, `sigma_max`, `sigma_min`, and `rho`; calls `get_sigmas_karras`. | Defaults shown are `sigma_max=14.614642`, `sigma_min=0.0291675`, and `rho=7.0`. [comfy_extras/nodes_custom_sampler.py:47-67]() |
| `ExponentialScheduler` | Takes `steps`, `sigma_max`, and `sigma_min`; calls `get_sigmas_exponential`. | Uses the log-spaced helper described above. [comfy_extras/nodes_custom_sampler.py:69-88](), [comfy/k_diffusion/sampling.py:32-35]() |
| `PolyexponentialScheduler` | Takes `steps`, bounds, and `rho`; calls `get_sigmas_polyexponential`. | The node’s default `rho` is `1.0`. [comfy_extras/nodes_custom_sampler.py:90-110](), [comfy/k_diffusion/sampling.py:38-42]() |
| `LaplaceScheduler` | Takes `steps`, bounds, `mu`, and `beta`; calls `get_sigmas_laplace`. | The helper clamps its results to the supplied bounds and does not append zero in the shown code. [comfy_extras/nodes_custom_sampler.py:112-134](), [comfy/k_diffusion/sampling.py:52-59]() |
| `SDTurboScheduler` | Builds a selected range from ten fixed timestep values, maps them through `model_sampling.sigma`, then concatenates zero. | The selected start index is derived from `denoise`. [comfy_extras/nodes_custom_sampler.py:136-158]() |
| `BetaSamplingScheduler` | Its schema begins in the supplied excerpt and exposes `model`, `steps`, and `alpha`. | The implementation body is not included in the supplied lines, so the sigma construction cannot be described here. [comfy_extras/nodes_custom_sampler.py:160-169]() |

### Beta and `kl_optimal`

The supplied excerpt shows the beginning of `BetaSamplingScheduler`’s schema, but not its `execute` implementation or the formula it uses. It therefore does not establish how the beta schedule is calculated. [comfy_extras/nodes_custom_sampler.py:160-169]()

The provided code excerpts do not show a `kl_optimal` scheduler implementation, its registration, or its node interface. Its algorithm and availability cannot be specified from the supplied evidence. [comfy_extras/nodes_custom_sampler.py:17-169](), [comfy/k_diffusion/sampling.py:19-59]()

Sources: [comfy_extras/nodes_custom_sampler.py:17-169](), [comfy/k_diffusion/sampling.py:19-59]()

### Natural-language scheduler names mapped to code entities

This diagram associates user-facing scheduler concepts with the node classes and helper functions visible in the excerpts. It intentionally does not map Beta or `kl_optimal` to a helper because the relevant implementation is not shown. [comfy_extras/nodes_custom_sampler.py:17-134](), [comfy/k_diffusion/sampling.py:23-59]()

**Title: Scheduler Names to Implementations**

```mermaid
flowchart TD
    A["Karras schedule"] --> B["KarrasScheduler.execute"]
    B --> C["get_sigmas_karras"]
    D["Exponential schedule"] --> E["ExponentialScheduler.execute"]
    E --> F["get_sigmas_exponential"]
    G["Polynomial log-sigma schedule"] --> H["PolyexponentialScheduler.execute"]
    H --> I["get_sigmas_polyexponential"]
    J["Laplace schedule"] --> K["LaplaceScheduler.execute"]
    K --> L["get_sigmas_laplace"]
    M["Model-aware scheduler selection"] --> N["BasicScheduler.execute"]
    N --> O["comfy.samplers.calculate_sigmas"]
```

Sources: [comfy_extras/nodes_custom_sampler.py:17-134](), [comfy/k_diffusion/sampling.py:23-59]()

## ModelSampling classes and sigma conversions

`ModelSampling` implementations define how sigma relates to model input, predicted output, and latent/noise scaling. The shown classes include parameterization mixins such as `EPS`, `V_PREDICTION`, `EDM`, and `CONST`, alongside the discrete schedule implementation `ModelSamplingDiscrete`. [comfy/model_sampling.py:30-101](), [comfy/model_sampling.py:151-179]()

| Class or method | Behavior in the supplied code |
|---|---|
| `EPS.calculate_input` | Divides noise by `sqrt(sigma² + sigma_data²)`. [comfy/model_sampling.py:30-34]() |
| `EPS.calculate_denoised` | Computes `model_input - model_output * sigma`. [comfy/model_sampling.py:35-38]() |
| `EPS.noise_scaling` | Scales noise by sigma, or by `sqrt(1 + sigma²)` when `max_denoise=True`, then adds the latent image. [comfy/model_sampling.py:39-47]() |
| `V_PREDICTION.calculate_denoised` | Uses a sigma-dependent combination of model input and model output. [comfy/model_sampling.py:52-55]() |
| `V_PREDICTION_DDPM` | Defines an unscaled model input and a separate denoising formula for its documented velocity-prediction case. [comfy/model_sampling.py:57-79]() |
| `EDM.calculate_denoised` | Uses an input coefficient and a positive model-output term, with coefficients based on `sigma_data` and sigma. [comfy/model_sampling.py:81-85]() |
| `CONST` | Uses raw noise as model input, computes denoised output as `model_input - model_output * sigma`, and mixes noise and latent in `noise_scaling`. [comfy/model_sampling.py:86-101]() |
| `X0` | Treats `model_output` as the denoised result. [comfy/model_sampling.py:103-105]() |
| `IMG_TO_IMG` | Inherits `X0` and overrides `calculate_input` to return noise unchanged. [comfy/model_sampling.py:107-109]() |
| `IMG_TO_IMG_FLOW` | Inherits `CONST` but overrides denoising and noise-scaling behavior. [comfy/model_sampling.py:111-119]() |
| `IMG_TO_IMG_VELOCITY` | Inherits `CONST`; its denoising result is `model_input - model_output`. [comfy/model_sampling.py:121-129]() |
| `COSMOS_RFLOW` | Applies a transformed sigma in input and denoising calculations. [comfy/model_sampling.py:131-149]() |

### Discrete schedule construction

`ModelSamplingDiscrete.__init__` reads sampling settings from `model_config`, including `beta_schedule`, `linear_start`, `linear_end`, and `timesteps`; it then calls `_register_schedule`. The registration method obtains betas with `make_beta_schedule`, computes alphas and their cumulative product, and the supplied excerpt continues only through this initial setup. [comfy/model_sampling.py:151-179]()

The provided `comfy/model_sampling.py` excerpt does not include the later `sigma(timestep)`, `timestep(sigma)`, or `percent_to_sigma` definitions. No implementation details for those methods are asserted here. [comfy/model_sampling.py:151-179]()

Sources: [comfy/model_sampling.py:30-149](), [comfy/model_sampling.py:151-179]()

### Parameterization and model-patching node mapping

The advanced model nodes clone a model and attach a replacement object under the `"model_sampling"` key. `ModelSamplingDiscrete` selects a sampling parameterization from its options and dynamically constructs a class combining the selected sampling base and parameterization. [comfy_extras/nodes_model_advanced.py:55-92]()

**Title: Model Sampling Options to Code Classes**

```mermaid
flowchart LR
    A["ModelSamplingDiscrete.patch"] --> B["ModelSamplingDiscrete"]
    A --> C["EPS"]
    A --> D["V_PREDICTION"]
    A --> E["LCM"]
    A --> F["X0"]
    A --> G["IMG_TO_IMG"]
    A --> H["IMG_TO_IMG_FLOW"]
    A --> I["ModelSamplingAdvanced"]
    I --> J["add_object_patch model_sampling"]
    K["ModelSamplingSD3.patch"] --> L["ModelSamplingDiscreteFlow"]
    K --> M["CONST"]
    N["ModelSamplingStableCascade.patch"] --> O["StableCascadeSampling"]
    N --> P["EPS"]
```

Sources: [comfy_extras/nodes_model_advanced.py:13-24](), [comfy_extras/nodes_model_advanced.py:55-92](), [comfy_extras/nodes_model_advanced.py:94-149]()

## ModelSampling patching and specialized nodes

`ModelSamplingDiscrete.patch` clones the input model, selects a sampling type based on the `sampling` option, constructs a combined `ModelSamplingAdvanced` class, instantiates it with the model configuration and `zsnr`, and adds it to the cloned model as `"model_sampling"`. [comfy_extras/nodes_model_advanced.py:55-92]()

For the `"lcm"` option, the node uses `ModelSamplingDiscreteDistilled` as its base and `LCM` as its parameterization. The distilled class selects 50 sigma values from the underlying schedule and defines sigma/timestep conversions for that reduced schedule. [comfy_extras/nodes_model_advanced.py:13-25](), [comfy_extras/nodes_model_advanced.py:27-52](), [comfy_extras/nodes_model_advanced.py:71-78]()

`ModelSamplingStableCascade.patch` combines `StableCascadeSampling` and `EPS`, then applies the supplied shift through `set_parameters`. [comfy_extras/nodes_model_advanced.py:94-118]()

`ModelSamplingSD3.patch` combines `ModelSamplingDiscreteFlow` with `CONST` by default, supports an `IMG_TO_IMG_VELOCITY` alternative, configures shift and multiplier, and preserves an existing `noise_scale` when present. `ModelSamplingAuraFlow` delegates to this patch method with a multiplier of `1.0`. [comfy_extras/nodes_model_advanced.py:120-164]()

The supplied excerpt begins `ModelSamplingFlux` and shows its shift and resolution inputs, but does not include the implementation body. Its patching behavior is therefore not described here. [comfy_extras/nodes_model_advanced.py:166-173]()

Sources: [comfy_extras/nodes_model_advanced.py:13-25](), [comfy_extras/nodes_model_advanced.py:27-52](), [comfy_extras/nodes_model_advanced.py:55-164](), [comfy_extras/nodes_model_advanced.py:166-173]()

## Advanced sampler and schedule nodes

The supplied node-file excerpt includes implementations for basic, Karras, exponential, polyexponential, Laplace, and SD Turbo schedulers, plus the start of `BetaSamplingScheduler`. It does not include the implementations of `GITS`, `OptimalSteps`, or the Align Your Steps node. [comfy_extras/nodes_custom_sampler.py:17-169]()

The supplied file listing names `comfy_extras/nodes_align_your_steps.py`, but gives no contents or line numbers for it. Likewise, the listed custom-sampler excerpt ends before any possible GITS or OptimalSteps definitions. Their formulas, inputs, and data flow cannot be documented reliably from the supplied material. [comfy_extras/nodes_align_your_steps.py:1-1](), [comfy_extras/nodes_custom_sampler.py:160-169]()

This limitation is important for `kl_optimal` as well: neither its scheduler implementation nor its registration is present in the supplied excerpts, so it should not be conflated with the visible `BetaSamplingScheduler` or any of the shown K-diffusion helpers. [comfy_extras/nodes_custom_sampler.py:160-169](), [comfy/k_diffusion/sampling.py:19-59]()

Sources: [comfy_extras/nodes_custom_sampler.py:17-169](), [comfy_extras/nodes_align_your_steps.py:1-1](), [comfy/k_diffusion/sampling.py:19-59]()

## Sigma conversion helpers

`comfy.k_diffusion.sampling` includes conversions between sigma and half-logSNR. For `CONST` model sampling, sigma is converted with the logit relation and the inverse uses a sigmoid; for other model-sampling types, the functions use negative log and negative exponential operations. [comfy/k_diffusion/sampling.py:152-165]()

`offset_first_sigma_for_snr` returns schedules of length one or less unchanged. For `CONST`, if the first sigma is at least one, it clones the schedule and replaces the first value with `model_sampling.percent_to_sigma(percent_offset)`. [comfy/k_diffusion/sampling.py:168-176]()

Sources: [comfy/k_diffusion/sampling.py:152-176]()

## Sampling entry points and data flow

`comfy.sample.sample` constructs a `KSampler` using the model, step count, sampler name, scheduler, denoise value, and model options; it forwards the resulting sampling inputs to `sampler.sample`. `sample_custom` instead calls `comfy.samplers.sample` with a caller-supplied sampler and sigma tensor. Both move the returned samples to the configured intermediate device and dtype. [comfy/sample.py:79-89]()

This establishes the visible boundary between sigma generation and sampling: scheduler nodes return `Sigmas`, while the sampling entry points accept either a scheduler name through `sample` or an explicit sigma tensor through `sample_custom`. The detailed `KSampler` iteration and algorithm-specific update sequence are not present in the supplied excerpts. [comfy_extras/nodes_custom_sampler.py:17-45](), [comfy/sample.py:79-89]()

**Title: Sigma Tensor Data Path**

```mermaid
flowchart TD
    A["Scheduler node"] --> B["Sigmas output"]
    B --> C["sample_custom sigmas argument"]
    C --> D["comfy.samplers.sample"]
    E["sample scheduler argument"] --> F["comfy.sample.sample"]
    F --> G["KSampler constructor"]
    G --> H["KSampler.sample"]
```

Sources: [comfy_extras/nodes_custom_sampler.py:17-45](), [comfy/sample.py:79-89]()

## Summary

- The shown Karras, exponential, polyexponential, and VP helpers append a zero endpoint; the shown Laplace helper returns its clamped values without that append operation. [comfy/k_diffusion/sampling.py:19-59]()
- `BasicScheduler` delegates schedule calculation to `comfy.samplers.calculate_sigmas`, while the Karras and exponential nodes call specific helper functions directly. [comfy_extras/nodes_custom_sampler.py:17-88]()
- `ModelSampling` parameterizations define input scaling, denoised-output interpretation, and noise scaling, while `ModelSamplingDiscrete` initializes its discrete schedule from model sampling settings. [comfy/model_sampling.py:30-101](), [comfy/model_sampling.py:151-179]()
- The advanced model-patching nodes shown attach a configured `"model_sampling"` object to a cloned model. [comfy_extras/nodes_model_advanced.py:55-92](), [comfy_extras/nodes_model_advanced.py:94-149]()
- The supplied excerpts do not show the formulas or implementations for `kl_optimal`, GITS, OptimalSteps, or Align Your Steps; those details are intentionally left unspecified. [comfy_extras/nodes_custom_sampler.py:160-169](), [comfy_extras/nodes_align_your_steps.py:1-1]()

Sources: [comfy/k_diffusion/sampling.py:19-59](), [comfy_extras/nodes_custom_sampler.py:17-169](), [comfy/model_sampling.py:30-101](), [comfy/model_sampling.py:151-179](), [comfy_extras/nodes_model_advanced.py:55-149](), [comfy_extras/nodes_align_your_steps.py:1-1]()

---

# Page: VAE and Latent Space

# VAE and Latent Space

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/hooks.py](comfy/hooks.py)
- [comfy/ldm/kandinsky5/model.py](comfy/ldm/kandinsky5/model.py)
- [comfy/ldm/lightricks/symmetric_patchifier.py](comfy/ldm/lightricks/symmetric_patchifier.py)
- [comfy/ldm/lightricks/vae/causal_conv3d.py](comfy/ldm/lightricks/vae/causal_conv3d.py)
- [comfy/ldm/lightricks/vae/causal_video_autoencoder.py](comfy/ldm/lightricks/vae/causal_video_autoencoder.py)
- [comfy/ldm/lightricks/vae/conv_nd_factory.py](comfy/ldm/lightricks/vae/conv_nd_factory.py)
- [comfy/ldm/lightricks/vae/dual_conv3d.py](comfy/ldm/lightricks/vae/dual_conv3d.py)
- [comfy/ldm/modules/ema.py](comfy/ldm/modules/ema.py)
- [comfy/ldm/util.py](comfy/ldm/util.py)
- [comfy/ldm/wan/vae.py](comfy/ldm/wan/vae.py)
- [comfy/ldm/wan/vae2_2.py](comfy/ldm/wan/vae2_2.py)
- [comfy/taesd/taehv.py](comfy/taesd/taehv.py)
- [comfy/taesd/taesd.py](comfy/taesd/taesd.py)
- [comfy/text_encoders/kandinsky5.py](comfy/text_encoders/kandinsky5.py)
- [comfy_extras/nodes_clip_sdxl.py](comfy_extras/nodes_clip_sdxl.py)
- [comfy_extras/nodes_hooks.py](comfy_extras/nodes_hooks.py)
- [comfy_extras/nodes_kandinsky5.py](comfy_extras/nodes_kandinsky5.py)
- [comfy_extras/nodes_latent.py](comfy_extras/nodes_latent.py)
- [latent_preview.py](latent_preview.py)
- [models/vae_approx/put_taesd_encoder_pth_and_taesd_decoder_pth_here](models/vae_approx/put_taesd_encoder_pth_and_taesd_decoder_pth_here)

</details>



## Purpose and scope

This page documents the VAE and latent-space behavior visible in the supplied source excerpts: latent preview selection, TAESD and video-oriented preview implementations, latent-format metadata used by those paths, latent tensor manipulation nodes, and selected video-VAE processing techniques. The excerpts do not include the definitions of `comfy.sd.VAE`, `LatentFormat`, or the tiled VAE nodes, so their encode/decode and tile-merge implementations are not described here. [latent_preview.py:1-148](), [comfy/taesd/taesd.py:115-158](), [comfy/taesd/taehv.py:125-154](), [comfy_extras/nodes_latent.py:1-16]()

Sources: [latent_preview.py:1-148](), [comfy/taesd/taesd.py:115-158](), [comfy/taesd/taehv.py:125-154](), [comfy_extras/nodes_latent.py:1-16]()

---

## Overview and Data Flow

A latent tensor is the representation consumed by sampling and later decoded into image or video output. In the supplied preview path, `prepare_callback` obtains the model’s `latent_format`, selects a previewer, and uses it on the sampler’s `x0` tensor when a progress callback runs. Depending on configuration and available format metadata, the previewer may decode with TAESD, use a video TAESD variant, or project latent channels to RGB with `Latent2RGBPreviewer`. [latent_preview.py:32-47](), [latent_preview.py:49-60](), [latent_preview.py:62-85](), [latent_preview.py:88-120](), [latent_preview.py:122-140]()

The excerpts do not show the main `VAE.encode` and `VAE.decode` methods or the tiled encode/decode nodes. Consequently, the diagram distinguishes the documented preview pathway from the broader encode/decode pathway, whose implementation is outside the supplied excerpts.

### Preview pathway and code entities

```mermaid
flowchart LR
    Sampler["Sampler callback x0"] --> Prepare["prepare_callback"]
    Prepare --> Format["model.model.latent_format"]
    Format --> Select["get_previewer"]
    Select --> TAESD["TAESDPreviewerImpl"]
    Select --> TAEHV["TAEHVPreviewerImpl"]
    Select --> RGB["Latent2RGBPreviewer"]
    TAESD --> Image["preview_to_image"]
    TAEHV --> Image
    RGB --> Image
    Image --> Progress["ProgressBar.update_absolute"]
```

Sources: [latent_preview.py:32-47](), [latent_preview.py:49-60](), [latent_preview.py:62-85](), [latent_preview.py:88-120](), [latent_preview.py:122-140]()

---

## VAE Encode and Decode

The standard `VAE` encode/decode implementation is not present in the supplied excerpts. The available code does show a separate small-model preview decoder: `TAESD.decode` applies the decoder to latents after subtracting `vae_shift` and multiplying by `vae_scale`, then shifts and scales the decoder output. `TAESDPreviewerImpl` invokes that decoder on the first batch item and takes its first three channels for an RGB preview. This is a preview pathway, not evidence of the full VAE encode/decode contract. [comfy/taesd/taesd.py:115-156](), [latent_preview.py:40-47]()

The excerpts also show that `TAESD` selects its encoder and decoder architecture based on `latent_channels`: the standard `Encoder`/`Decoder` are used by default, `EncoderF16`/`DecoderF16` for 64 channels, and `EncoderFlux2`/`DecoderFlux2` for 128 channels. The preview path constructs a decoder-only TAESD instance using a decoder checkpoint and the format’s latent-channel count. [comfy/taesd/taesd.py:61-80](), [comfy/taesd/taesd.py:82-112](), [comfy/taesd/taesd.py:115-142](), [latent_preview.py:105-114]()

### TAESD decoder path and code entities

```mermaid
flowchart LR
    Latent["x0 latent tensor"] --> Slice["x0 first batch item"]
    Slice --> Scale["TAESD.decode: latent shift and scale"]
    Scale --> Decoder["taesd_decoder"]
    Decoder --> RGBChannels["Select first three channels"]
    RGBChannels --> MoveDims["Move channel axis to image axis"]
    MoveDims --> Preview["preview_to_image"]
```

Sources: [comfy/taesd/taesd.py:115-156](), [latent_preview.py:40-47]()

---

## LatentFormat System

The `LatentFormat` class definition is not included in the supplied excerpts. Its preview-facing interface is visible through accesses in `latent_preview.py`: `latent_channels`, `taesd_decoder_name`, `compile_preview`, `latent_rgb_factors`, `latent_rgb_factors_bias`, and `latent_rgb_factors_reshape`. `get_previewer` uses these properties to locate an approximate decoder, select video-specific handling, or initialize a latent-to-RGB projection. [latent_preview.py:88-120]()

`TAEHV` accepts an optional `latent_format` class and applies its `process_in` and `process_out` methods when one is supplied; otherwise, those transformations are identity functions. The shown excerpt establishes that this wrapper can delegate latent conversion to a format object, but does not establish the implementations or numerical values of individual format subclasses. [comfy/taesd/taehv.py:125-137]()

| Format metadata or hook | Use shown in supplied code | Source |
|---|---|---|
| `latent_channels` | Configures the TAESD architecture and the channel count passed to preview construction. [latent_preview.py:112-113](), [comfy/taesd/taesd.py:119-132]() | [latent_preview.py:112-113](), [comfy/taesd/taesd.py:119-132]() |
| `taesd_decoder_name` | Selects an approximate decoder file from the `vae_approx` file list. [latent_preview.py:93-100]() | [latent_preview.py:93-100]() |
| `compile_preview` | Passed to `TAEHVPreviewerImpl` for the video preview path. [latent_preview.py:105-113]() | [latent_preview.py:105-113]() |
| `latent_rgb_factors` | Supplies the linear projection used by `Latent2RGBPreviewer`. [latent_preview.py:117-120](), [latent_preview.py:62-85]() | [latent_preview.py:62-85](), [latent_preview.py:117-120]() |
| `latent_rgb_factors_bias` | Optional bias for the latent-to-RGB linear projection. [latent_preview.py:62-68](), [latent_preview.py:73-85]() | [latent_preview.py:62-85]() |
| `latent_rgb_factors_reshape` | Optional preprocessing applied before the linear projection. [latent_preview.py:62-72]() | [latent_preview.py:62-72]() |
| `process_in` / `process_out` | Optional conversion functions used by `TAEHV`. [comfy/taesd/taehv.py:125-137]() | [comfy/taesd/taehv.py:125-137]() |

Sources: [latent_preview.py:62-120](), [comfy/taesd/taehv.py:125-137](), [comfy/taesd/taesd.py:119-142]()

### Format metadata to preview implementation

```mermaid
flowchart LR
    Format["model.model.latent_format"] --> Channels["latent_channels"]
    Format --> DecoderName["taesd_decoder_name"]
    Format --> Factors["latent_rgb_factors"]
    Format --> Bias["latent_rgb_factors_bias"]
    Format --> Reshape["latent_rgb_factors_reshape"]
    Format --> Compile["compile_preview"]
    DecoderName --> Lookup["folder_paths vae_approx lookup"]
    Channels --> Tiny["TAESD"]
    Lookup --> Tiny
    Lookup --> Video["TAEHVPreviewerImpl"]
    Factors --> Project["Latent2RGBPreviewer"]
    Bias --> Project
    Reshape --> Project
    Compile --> Video
```

Sources: [latent_preview.py:62-85](), [latent_preview.py:88-120]()

---

## Tiled and Memory-Bounded Processing

The tiled VAE encode/decode node implementations are not included in the supplied excerpts, so tile sizes, overlap policy, blending, and tile assembly cannot be specified from these sources.

The available video-VAE excerpts do show other memory-bounded strategies, which should not be conflated with tiled VAE nodes. In Wan 2.2, `strip_apply` divides a tensor into row strips, includes a halo around each strip for convolution context, and copies or accumulates each computed strip into the output. `ResidualBlock.forward` uses this strip-based path when no feature cache is supplied. [comfy/ldm/wan/vae2_2.py:121-143](), [comfy/ldm/wan/vae2_2.py:150-175]()

The video preview model `TAEHV` can process frames in parallel or sequentially. In sequential mode, `apply_model_with_memblocks` schedules per-frame work through a queue and maintains memory for `MemBlock`, `TPool`, and `TGrow` layers. This is temporal chunk/frame processing, not evidence of spatial VAE tiling. [comfy/taesd/taehv.py:51-122]()

| Mechanism | What the shown code does | Source |
|---|---|---|
| `strip_apply` | Splits rows into strips, evaluates with a halo, and copies or adds each strip into the output. [comfy/ldm/wan/vae2_2.py:121-143]() | [comfy/ldm/wan/vae2_2.py:121-143]() |
| `ResidualBlock.forward` strip path | Runs the residual and shortcut computations through `strip_apply` when `feat_cache` is absent. [comfy/ldm/wan/vae2_2.py:150-175]() | [comfy/ldm/wan/vae2_2.py:150-175]() |
| `apply_model_with_memblocks` sequential mode | Processes time chunks through a work queue and stores layer-specific memory. [comfy/taesd/taehv.py:73-122]() | [comfy/taesd/taehv.py:73-122]() |
| `CausalConv3d` temporal cache | Maintains per-thread temporal cache state and joins cached frames with the current input. [comfy/ldm/lightricks/vae/causal_conv3d.py:9-92]() | [comfy/ldm/lightricks/vae/causal_conv3d.py:9-92]() |

Sources: [comfy/ldm/wan/vae2_2.py:121-175](), [comfy/taesd/taehv.py:51-122](), [comfy/ldm/lightricks/vae/causal_conv3d.py:9-92]()

### Video processing paths and code entities

```mermaid
flowchart TD
    Input["Video tensor"] --> TAEHV["TAEHV.apply_model_with_memblocks"]
    TAEHV --> Parallel["parallel=True: process frames as batch"]
    TAEHV --> Sequential["parallel=False: TWorkItem queue"]
    Sequential --> MemBlock["MemBlock memory"]
    Sequential --> TPool["TPool frame accumulation"]
    Sequential --> TGrow["TGrow frame expansion"]
    WanInput["Wan 2.2 tensor"] --> Strip["strip_apply"]
    Strip --> Halo["Row strips with halo"]
    Halo --> Result["Output tensor"]
```

Sources: [comfy/taesd/taehv.py:13-14](), [comfy/taesd/taehv.py:51-122](), [comfy/ldm/wan/vae2_2.py:121-143]()

---

## Latent Tensor Operations

The latent node implementations operate on the `samples` entry of latent dictionaries and return copied dictionaries with updated samples. `reshape_latent_to` bilinearly resizes spatial dimensions using centered `common_upscale` when needed, and can repeat the batch to match the target batch size. The visible nodes use this helper to make selected binary operations compatible in shape. [comfy_extras/nodes_latent.py:10-16](), [comfy_extras/nodes_latent.py:35-44](), [comfy_extras/nodes_latent.py:62-71]()

| Node | Operation shown |
|---|---|
| `LatentAdd` | Reshapes the second latent to the first latent’s shape and adds the sample tensors. [comfy_extras/nodes_latent.py:19-44]() |
| `LatentSubtract` | Reshapes the second latent to the first latent’s shape and subtracts it from the first. [comfy_extras/nodes_latent.py:46-71]() |
| `LatentMultiply` | Multiplies the sample tensor by the supplied scalar. [comfy_extras/nodes_latent.py:73-95]() |
| `LatentInterpolate` | Reshapes the second tensor, normalizes each input along the channel dimension, interpolates directions and magnitudes, and returns the result. [comfy_extras/nodes_latent.py:97-134]() |
| `LatentConcat` | Repeats the second batch to match the first and concatenates on the selected spatial or temporal axis; a leading `-` reverses input order. [comfy_extras/nodes_latent.py:136-174]() |
| `LatentCut` | Declares dimension, index, and amount inputs; the supplied excerpt ends before its full execution implementation. [comfy_extras/nodes_latent.py:176-213]() |

Sources: [comfy_extras/nodes_latent.py:10-16](), [comfy_extras/nodes_latent.py:19-213]()

### Latent node data flow

```mermaid
flowchart LR
    A["samples1 dictionary"] --> ReadA["samples1 samples"]
    B["samples2 dictionary"] --> ReadB["samples2 samples"]
    ReadB --> Shape["reshape_latent_to when needed"]
    ReadA --> Combine["LatentAdd or LatentSubtract"]
    Shape --> Combine
    Combine --> Copy["Copy input latent dictionary"]
    Copy --> Output["Replace samples entry"]
```

Sources: [comfy_extras/nodes_latent.py:10-16](), [comfy_extras/nodes_latent.py:19-71]()

---

## TAESD and Latent Preview

`get_previewer` reads the configured preview method. If previews are enabled, `Auto` is mapped to `Latent2RGB`. For a TAESD request, it searches the `vae_approx` file list for a filename beginning with the format’s `taesd_decoder_name`, resolves its full path, and constructs either a video previewer for names in `VIDEO_TAES` or a standard `TAESDPreviewerImpl`. If no TAESD previewer is constructed, the code falls back to `Latent2RGBPreviewer` when RGB factors are available. [latent_preview.py:12-15](), [latent_preview.py:88-120]()

`TAESDPreviewerImpl` decodes only `x0[:1]`, keeps the first three channels, moves channels to the final image axis, and converts the result to a PIL image through `preview_to_image`. `TAEHVPreviewerImpl` instead selects the first batch item and first temporal slice, optionally brackets decoding with memory-graph calls when compilation is enabled and supported, and converts output without the standard `-1..1` scaling. [latent_preview.py:40-60]()

`Latent2RGBPreviewer` can apply a format-specific reshape, moves its projection factors and optional bias to the input tensor’s dtype and device, selects the first batch item (and first temporal slice for 5D inputs), then applies a linear projection. `preview_to_image` scales values from `-1..1` to `0..1` by default, clamps, converts to 8-bit values on CPU, and constructs a PIL image. [latent_preview.py:17-30](), [latent_preview.py:62-85]()

| Preview implementation | Input handling and output |
|---|---|
| `TAESDPreviewerImpl` | Decodes the first batch item, takes three channels, and returns an RGB preview image. [latent_preview.py:40-47]() |
| `TAEHVPreviewerImpl` | Selects the first batch and temporal slice, decodes it, and uses `do_scale=False` when converting the preview. [latent_preview.py:49-60]() |
| `Latent2RGBPreviewer` | Projects latent channels with `torch.nn.functional.linear`, with optional reshape and bias. [latent_preview.py:62-85]() |
| `prepare_callback` | Updates an optional `x0_output_dict`, removes nesting by selecting the first tensor when needed, creates preview bytes, and updates the progress bar. [latent_preview.py:122-140]() |

Sources: [latent_preview.py:12-30](), [latent_preview.py:32-85](), [latent_preview.py:88-140]()

### Preview selection and callback entities

```mermaid
flowchart TD
    Args["args.preview_method"] --> Get["get_previewer"]
    Format["latent_format metadata"] --> Get
    Get --> Auto["Auto becomes Latent2RGB"]
    Get --> TAESDSelect["TAESD requested"]
    TAESDSelect --> Name["taesd_decoder_name lookup"]
    Name --> VideoNames["VIDEO_TAES match"]
    VideoNames --> TAEHV["TAEHVPreviewerImpl"]
    Name --> Standard["TAESDPreviewerImpl"]
    Get --> RGBFallback["Latent2RGBPreviewer fallback"]
    Callback["prepare_callback"] --> Preview["decode_latent_to_preview_image"]
    Preview --> Update["ProgressBar.update_absolute"]
```

Sources: [latent_preview.py:12-15](), [latent_preview.py:88-120](), [latent_preview.py:122-140]()

---

## Video VAE and Temporal Latents

The supplied video-VAE implementations include causal temporal convolution and temporal resampling. Wan’s `CausalConv3d` prepends cached frames or zero padding as required before convolution; its fast path handles a single-frame input without a cache. Its `Resample` implementation supports spatial and temporal resampling modes and can carry feature caches between chunks. [comfy/ldm/wan/vae.py:13-47](), [comfy/ldm/wan/vae.py:67-151]()

The Lightricks `CausalConv3d` stores temporal cache state keyed by thread ID. Its forward path initializes temporal padding when no cache exists, computes the cache length needed for the configured temporal kernel and stride, and produces an empty output when there are insufficient temporal samples to run the convolution. [comfy/ldm/lightricks/vae/causal_conv3d.py:9-92]()

The shown `CausalVideoAutoencoder.Encoder` configuration supports causal 3D convolution and block types including temporal compression, spatial compression, and combined compression. The excerpt documents construction of the encoder’s input convolution and selected down blocks; it does not show the full model’s top-level encode/decode methods. [comfy/ldm/lightricks/vae/causal_video_autoencoder.py:42-100](), [comfy/ldm/lightricks/vae/causal_video_autoencoder.py:101-167]()

Sources: [comfy/ldm/wan/vae.py:13-47](), [comfy/ldm/wan/vae.py:67-151](), [comfy/ldm/lightricks/vae/causal_conv3d.py:9-92](), [comfy/ldm/lightricks/vae/causal_video_autoencoder.py:42-167]()

---

## Summary of Available Code Entities

| Code entity | Role established by the supplied excerpts |
|---|---|
| `get_previewer` | Selects a preview implementation using the configured method and latent-format metadata. [latent_preview.py:88-120]() |
| `prepare_callback` | Creates the sampler progress callback and dispatches preview output to the progress bar. [latent_preview.py:122-140]() |
| `TAESD` | Selects a small encoder/decoder architecture by latent-channel count and implements latent scaling plus encode/decode methods. [comfy/taesd/taesd.py:115-156]() |
| `TAEHV` | Builds a video-oriented tiny autoencoder and delegates optional latent transformations to the supplied format class. [comfy/taesd/taehv.py:125-154]() |
| `Latent2RGBPreviewer` | Projects latent channels to an RGB preview using format-provided factors. [latent_preview.py:62-85]() |
| `reshape_latent_to` | Resizes spatial dimensions and optionally repeats the batch to fit a target shape. [comfy_extras/nodes_latent.py:10-16]() |
| `strip_apply` | Runs a function on row strips with halo context and assembles the output. [comfy/ldm/wan/vae2_2.py:121-143]() |
| `CausalConv3d` | Maintains temporal context for causal video convolution. [comfy/ldm/lightricks/vae/causal_conv3d.py:9-92]() |

Sources: [latent_preview.py:62-140](), [comfy/taesd/taesd.py:115-156](), [comfy/taesd/taehv.py:125-154](), [comfy_extras/nodes_latent.py:10-16](), [comfy/ldm/wan/vae2_2.py:121-143](), [comfy/ldm/lightricks/vae/causal_conv3d.py:9-92]()

---

## Source Coverage Notes

The supplied excerpts do not include `comfy/sd.py`, `comfy/latent_formats.py`, or the relevant sections of `nodes.py`. Therefore this page does not specify the full VAE model-detection logic, standard VAE image normalization, latent-format numeric constants, or the implementation details of tiled VAE nodes. [latent_preview.py:1-148](), [comfy/taesd/taesd.py:115-158]()

Sources: [latent_preview.py:1-148](), [comfy/taesd/taesd.py:115-158]()

---

# Page: Supported Model Types

# Supported Model Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/latent_formats.py](comfy/latent_formats.py)
- [comfy/ldm/wan/model.py](comfy/ldm/wan/model.py)
- [comfy/model_base.py](comfy/model_base.py)
- [comfy/model_detection.py](comfy/model_detection.py)
- [comfy/sd.py](comfy/sd.py)
- [comfy/supported_models.py](comfy/supported_models.py)
- [comfy/text_encoders/llama.py](comfy/text_encoders/llama.py)
- [comfy_extras/nodes_camera_trajectory.py](comfy_extras/nodes_camera_trajectory.py)
- [comfy_extras/nodes_scail.py](comfy_extras/nodes_scail.py)
- [comfy_extras/nodes_wan.py](comfy_extras/nodes_wan.py)
- [nodes.py](nodes.py)

</details>



## Purpose and scope

This page provides a high-level map of model families supported by ComfyUI and points to child pages for architecture-specific details. The codebase includes model configuration and sampling abstractions, model-family implementations, and latent formats for image, video, audio, and other modalities. [comfy/model_base.py:19-87](), [comfy/latent_formats.py:4-20](), [comfy/sd.py:8-29]()

For details on model loading and runtime patching, see [Model Management System](#2.5). For details on sampling algorithms, see [Sampling System](#3.2). [comfy/model_base.py:102-159]()

**Sources:** [comfy/model_base.py:19-87](), [comfy/model_base.py:102-159](), [comfy/latent_formats.py:4-20](), [comfy/sd.py:8-29]()

## Overview of Model Architecture System

ComfyUI represents model families with configuration classes and architecture implementations. For example, `comfy/supported_models.py` defines configuration classes such as `SD15` and `SD20`, while `comfy/model_base.py` imports a range of image, video, audio, and specialized model implementations. [comfy/supported_models.py:54-142](), [comfy/model_base.py:19-87]()

The model type and latent format are separate but related concepts: `ModelType` identifies sampling parameterizations, while `LatentFormat` provides latent properties and conversion methods. [comfy/model_base.py:102-159](), [comfy/latent_formats.py:4-23]()

**Sources:** [comfy/supported_models.py:54-142](), [comfy/model_base.py:19-87](), [comfy/model_base.py:102-159](), [comfy/latent_formats.py:4-23]()

### Model Type Enumeration

`ModelType` includes categories such as `EPS`, `V_PREDICTION`, `EDM`, `STABLE_CASCADE`, `FLOW`, `FLUX`, `FLOW_COSMOS`, and `FLOW_AV`. The `model_sampling()` function maps these categories to sampling implementations. [comfy/model_base.py:102-159]()

**Sources:** [comfy/model_base.py:102-159]()

### Model Detection and Initialization Pipeline

`detect_unet_config()` uses checkpoint state-dictionary keys to identify architecture signatures and derive configuration data. The visible detection logic includes branches for MMDiT-style joint blocks and Stable Cascade. This section is a high-level description of detection; model-family matching and loading details belong on [Model Management System](#2.5). [comfy/model_detection.py:44-93](), [comfy/model_detection.py:95-121]()

**Sources:** [comfy/model_detection.py:44-93](), [comfy/model_detection.py:95-121]()

#### Model Detection Flow Diagram

```mermaid
flowchart TD
    A["Checkpoint state_dict"] --> B["detect_unet_config"]
    B --> C{"Architecture signature"}
    C -->|"joint_blocks.0.context_block.attn.qkv.weight"| D["MMDiT configuration"]
    C -->|"clf.1.weight"| E["Stable Cascade configuration"]
    D --> F["unet_config"]
    E --> F
    F --> G["Supported model configuration"]
```

The diagram shows the architecture-signature branches visible in `detect_unet_config()`; it is not a complete account of every detection path. [comfy/model_detection.py:44-93](), [comfy/model_detection.py:95-121]()

**Sources:** [comfy/model_detection.py:44-93](), [comfy/model_detection.py:95-121]()

## Model Configuration Classes

Configuration classes describe model-family traits, including architecture settings and latent formats. For example, `SD15` and `SD20` declare UNet configuration values and latent formats, and provide text-encoder targets. [comfy/supported_models.py:54-98](), [comfy/supported_models.py:100-142]()

**Sources:** [comfy/supported_models.py:54-98](), [comfy/supported_models.py:100-142]()

### Supported Model Configuration Class Hierarchy

The excerpted configuration definitions include `SD15`, `SD20`, and the `SD20`-derived `SD21UnclipL` and `SD21UnclipH` classes, alongside `SDXLRefiner`. [comfy/supported_models.py:54-177]()

**Sources:** [comfy/supported_models.py:54-177]()

## Stable Diffusion Family (#4.1)

The Stable Diffusion family includes configuration classes for `SD15`, `SD20`, and SD 2.1 unCLIP variants, as well as `SDXLRefiner`. The broader sampling abstraction includes `EPS`, `V_PREDICTION`, and `EDM` parameterizations, and latent formats include `SD15`, `SDXL`, and `SD3`. [comfy/supported_models.py:54-177](), [comfy/model_base.py:102-159](), [comfy/latent_formats.py:25-50](), [comfy/latent_formats.py:123-153]()

For details, see [Stable Diffusion Family](#4.1).

**Sources:** [comfy/supported_models.py:54-177](), [comfy/model_base.py:102-159](), [comfy/latent_formats.py:25-50](), [comfy/latent_formats.py:123-153]()

## Flux and Flow Matching Models (#4.2)

`ModelType` distinguishes `FLOW` and `FLUX`, and maps them to their respective sampling implementations. The model implementation imports include Flux, Flux 3, Aura, Chroma, and Chroma Radiance modules. [comfy/model_base.py:36-59](), [comfy/model_base.py:102-159]()

For details, see [Flux and Flow Matching Models](#4.2).

**Sources:** [comfy/model_base.py:36-59](), [comfy/model_base.py:102-159]()

## Video Generation Models (#4.3)

The model implementation imports include Wan, Hunyuan Video, Cosmos, Lightricks, and CogVideo. The latent-format abstraction also has spatial and temporal downscale properties, and the `WanImageToVideo` node creates a video-shaped latent and can add start-image conditioning. [comfy/model_base.py:23-53](), [comfy/model_base.py:76-77](), [comfy/latent_formats.py:4-14](), [comfy_extras/nodes_wan.py:18-67]()

For details, see [Video Generation Models](#4.3).

**Sources:** [comfy/model_base.py:23-53](), [comfy/model_base.py:76-77](), [comfy/latent_formats.py:4-14](), [comfy_extras/nodes_wan.py:18-67]()

## 3D and Specialized Models (#4.4)

The model implementation imports cover specialized families including Hunyuan3D, TripoSplat, RT-DETR, SAM3, and Depth Anything 3. `comfy/sd.py` also imports audio, video, 3D, and other VAE implementations; latent formats include audio formats such as `StableAudio1` and `StableAudio3`. [comfy/model_base.py:19-29](), [comfy/model_base.py:55-87](), [comfy/sd.py:8-29](), [comfy/latent_formats.py:155-163]()

For details, see [3D and Specialized Models](#4.4).

**Sources:** [comfy/model_base.py:19-29](), [comfy/model_base.py:55-87](), [comfy/sd.py:8-29](), [comfy/latent_formats.py:155-163]()

## Latent Format System

`LatentFormat` defines latent channel and dimension defaults, spatial and temporal downscale ratios, and input/output conversion methods. Concrete formats include SD, Flux, Stable Cascade, and audio variants. [comfy/latent_formats.py:4-23](), [comfy/latent_formats.py:25-50](), [comfy/latent_formats.py:88-123](), [comfy/latent_formats.py:155-169]()

| Format examples | Modality or family | Code reference |
|---|---|---|
| `SD15`, `SDXL`, `SD3` | Image latent formats | [comfy/latent_formats.py:25-50](), [comfy/latent_formats.py:123-153]() |
| `SC_Prior`, `SC_B` | Stable Cascade | [comfy/latent_formats.py:88-121]() |
| `Flux` | Flux | [comfy/latent_formats.py:165-169]() |
| `StableAudio1`, `StableAudio3` | Audio | [comfy/latent_formats.py:155-163]() |

**Sources:** [comfy/latent_formats.py:4-23](), [comfy/latent_formats.py:25-50](), [comfy/latent_formats.py:88-121](), [comfy/latent_formats.py:123-169]()

## Bridging Natural Language Terms to Code Entities

This diagram maps model-family terms to representative code identifiers: `SD15` is a configuration class, `ModelType` carries sampling categories, and `LatentFormat` subclasses describe latent representations. [comfy/supported_models.py:54-69](), [comfy/model_base.py:102-159](), [comfy/latent_formats.py:25-50]()

```mermaid
flowchart LR
    A["Stable Diffusion 1.5"] --> B["SD15"]
    B --> C["supported_models_base.BASE"]
    B --> D["latent_formats.SD15"]
    A --> E["ModelType.EPS"]
    E --> F["model_sampling"]
    G["Flux"] --> H["ModelType.FLUX"]
    G --> I["latent_formats.Flux"]
    H --> F
```

**Sources:** [comfy/supported_models.py:54-69](), [comfy/model_base.py:102-159](), [comfy/latent_formats.py:25-35](), [comfy/latent_formats.py:165-193]()

## Model Families and Implementation Modules

This diagram links broad modality names to code entities that appear in the implementation imports and model-specific node definitions. It is an index, not a statement that all listed entities share the same architecture. [comfy/model_base.py:23-87](), [comfy/sd.py:8-29](), [comfy_extras/nodes_wan.py:18-45]()

```mermaid
flowchart TD
    A["Image generation"] --> B["comfy.ldm.flux.model"]
    A --> C["comfy.ldm.chroma.model"]
    A --> D["comfy.ldm.lumina.model"]
    E["Video generation"] --> F["comfy.ldm.wan.model"]
    E --> G["comfy.ldm.hunyuan_video.model"]
    E --> H["WanImageToVideo"]
    I["3D and specialized"] --> J["comfy.ldm.hunyuan3d.model"]
    I --> K["comfy.ldm.triposplat.model"]
    I --> L["comfy.ldm.rt_detr.rtdetr_v4"]
    M["Audio"] --> N["comfy.ldm.audio.dit"]
    M --> O["comfy.ldm.ace.model"]
```

**Sources:** [comfy/model_base.py:23-87](), [comfy/sd.py:8-29](), [comfy_extras/nodes_wan.py:18-45]()

## Summary

ComfyUI’s model code spans Stable Diffusion configurations, flow-based models, video architectures, and specialized audio and 3D systems. `ModelType` groups sampling parameterizations, while `LatentFormat` provides modality- and family-specific latent handling. [comfy/model_base.py:102-159](), [comfy/latent_formats.py:4-23](), [comfy/model_base.py:19-87]()

For details on each family, see [Stable Diffusion Family](#4.1), [Flux and Flow Matching Models](#4.2), [Video Generation Models](#4.3), and [3D and Specialized Models](#4.4).

**Sources:** [comfy/model_base.py:19-87](), [comfy/model_base.py:102-159](), [comfy/latent_formats.py:4-23)()

---

# Page: Stable Diffusion Family

# Stable Diffusion Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/cldm/control_types.py](comfy/cldm/control_types.py)
- [comfy/cldm/mmdit.py](comfy/cldm/mmdit.py)
- [comfy/ldm/cascade/stage_a.py](comfy/ldm/cascade/stage_a.py)
- [comfy/ldm/cascade/stage_c_coder.py](comfy/ldm/cascade/stage_c_coder.py)
- [comfy/ldm/lightricks/embeddings_connector.py](comfy/ldm/lightricks/embeddings_connector.py)
- [comfy/ldm/lightricks/vae/audio_vae.py](comfy/ldm/lightricks/vae/audio_vae.py)
- [comfy/ldm/lightricks/vae/causal_audio_autoencoder.py](comfy/ldm/lightricks/vae/causal_audio_autoencoder.py)
- [comfy_extras/nodes_controlnet.py](comfy_extras/nodes_controlnet.py)
- [comfy_extras/nodes_cosmos.py](comfy_extras/nodes_cosmos.py)
- [comfy_extras/nodes_lt_audio.py](comfy_extras/nodes_lt_audio.py)
- [comfy_extras/nodes_model_downscale.py](comfy_extras/nodes_model_downscale.py)
- [comfy_extras/nodes_qwen.py](comfy_extras/nodes_qwen.py)
- [comfy_extras/nodes_sd3.py](comfy_extras/nodes_sd3.py)
- [comfy_extras/nodes_slg.py](comfy_extras/nodes_slg.py)
- [comfy_extras/nodes_stable3d.py](comfy_extras/nodes_stable3d.py)
- [comfy_extras/nodes_stable_cascade.py](comfy_extras/nodes_stable_cascade.py)
- [comfy_extras/nodes_tomesd.py](comfy_extras/nodes_tomesd.py)
- [comfy_extras/nodes_video_model.py](comfy_extras/nodes_video_model.py)
- [models/text_encoders/put_text_encoder_files_here](models/text_encoders/put_text_encoder_files_here)

</details>



## Purpose and scope

This page describes the Stable Diffusion-family implementation details that can be traced in the supplied ComfyUI source excerpts: SD3-specific text-encoding and latent nodes, plus Stable Cascade latent and conditioning nodes. The excerpts do not include the model-detection, sampling, or SD1.5, SD2.x, and SDXL implementation files, so this page does not assert their exact configurations or sampling assignments. [comfy_extras/nodes_sd3.py:11-107](); [comfy_extras/nodes_stable_cascade.py:27-116]()

Sources: [comfy_extras/nodes_sd3.py:11-107](); [comfy_extras/nodes_stable_cascade.py:27-116]()

---

## Architecture overview

The visible code shows two distinct integrations. SD3 has nodes for loading three text-encoder files, encoding prompts, and creating a 16-channel latent. Stable Cascade has nodes that create or encode separate Stage C and Stage B latents, and a conditioning node that attaches Stage C samples as `stable_cascade_prior`. [comfy_extras/nodes_sd3.py:11-107](); [comfy_extras/nodes_stable_cascade.py:27-116]()

The supplied excerpts do not establish the full family hierarchy, checkpoint auto-detection rules, or the EPS, V_PREDICTION, and EDM assignments for SD1.5, SD2.x, SDXL, or SD3. Those details require the corresponding model configuration and sampling implementation files.

Sources: [comfy_extras/nodes_sd3.py:11-107](); [comfy_extras/nodes_stable_cascade.py:27-116]()

### SD3 and Stable Cascade: node-to-code map

**Diagram: Model-family concepts mapped to node entities**

```mermaid
graph LR
    subgraph "Model_Family_Concepts"
        SD3["SD3_prompt_encoding"]
        SD3Latent["SD3_empty_latent"]
        Cascade["Stable_Cascade_stage_latents"]
        CascadePrior["Stage_B_prior_conditioning"]
    end

    subgraph "ComfyUI_Code_Entities"
        TripleCLIPLoader["TripleCLIPLoader"]
        CLIPTextEncodeSD3["CLIPTextEncodeSD3"]
        EmptySD3LatentImage["EmptySD3LatentImage"]
        StableCascadeEmpty["StableCascade_EmptyLatentImage"]
        StableCascadeEncode["StableCascade_StageC_VAEEncode"]
        StableCascadeConditioning["StableCascade_StageB_Conditioning"]
    end

    SD3 --> TripleCLIPLoader
    SD3 --> CLIPTextEncodeSD3
    SD3Latent --> EmptySD3LatentImage
    Cascade --> StableCascadeEmpty
    Cascade --> StableCascadeEncode
    CascadePrior --> StableCascadeConditioning
```

Sources: [comfy_extras/nodes_sd3.py:11-59](); [comfy_extras/nodes_stable_cascade.py:27-116]()

---

## Model detection and loading pipeline

The supplied files show how the SD3 triple-encoder node resolves filenames from the `text_encoders` category, obtains full paths, and passes those paths to `comfy.sd.load_clip`. They do not show checkpoint architecture detection or the model-loading pipeline for SD1.5, SD2.x, SDXL, SD3, or Stable Cascade. [comfy_extras/nodes_sd3.py:11-35]()

`TripleCLIPLoader.define_schema` identifies its three inputs as `clip_name1`, `clip_name2`, and `clip_name3`; its schema description gives the SD3 recipe as CLIP-L, CLIP-G, and T5. The execution method resolves each selected file and returns the loaded CLIP object. [comfy_extras/nodes_sd3.py:11-35]()

Sources: [comfy_extras/nodes_sd3.py:11-35]()

### SD3 text-encoder loading flow

**Diagram: `TripleCLIPLoader.execute` data flow**

```mermaid
flowchart LR
    Names["clip_name1 clip_name2 clip_name3"]
    FileList["folder_paths.get_filename_list(text_encoders)"]
    Resolve["folder_paths.get_full_path_or_raise"]
    Load["comfy.sd.load_clip"]
    Output["io.NodeOutput(clip)"]

    Names --> Resolve
    FileList --> Names
    Resolve --> Load
    Load --> Output
```

Sources: [comfy_extras/nodes_sd3.py:11-35]()

---

## Model types and sampling configurations

EPS, V_PREDICTION, and EDM are part of the requested model-family scope, but the supplied excerpts do not define those sampling classes or show which model configurations select them. Consequently, no SD1.5, SD2.x, SDXL, or SD3 sampling assignment can be verified from the available code.

The SD3 node excerpt establishes that the prompt-encoding node accepts CLIP-L, CLIP-G, and T5-XXL text inputs and produces `Conditioning`; it does not establish SD3’s prediction parameterization or sampler configuration. [comfy_extras/nodes_sd3.py:64-107]()

Sources: [comfy_extras/nodes_sd3.py:64-107]()

| Requested configuration | What the supplied excerpts establish |
|---|---|
| EPS | No model-to-EPS configuration is shown. |
| V_PREDICTION | No model-to-V_PREDICTION configuration is shown. |
| EDM | No model-to-EDM configuration is shown. |
| Stable Cascade | The supplied nodes expose separate Stage C and Stage B latent handling; they do not show the sampling-class implementation. [comfy_extras/nodes_stable_cascade.py:27-90]() |

Sources: [comfy_extras/nodes_stable_cascade.py:27-90]()

---

## SD 1.5 and 2.x architectures

The supplied code excerpts do not contain SD1.5 or SD2.x model definitions, checkpoint detection, text-encoder configuration, latent-format definitions, or sampling-class selection. Specific claims about their context dimensions, UNet channels, latent scaling, or EPS and V_PREDICTION use therefore cannot be verified here.

Sources: [comfy_extras/nodes_sd3.py:1-175](); [comfy_extras/nodes_stable_cascade.py:19-164]()

---

## SDXL architecture

The supplied excerpts do not include SDXL model configuration, dual-encoder setup, size or crop conditioning, latent-format definitions, or sampling configuration. Those details are outside the evidence available for this page.

Sources: [comfy_extras/nodes_sd3.py:1-175](); [comfy_extras/nodes_stable_cascade.py:19-164]()

---

## SD3 architecture

### Text encoders and prompt conditioning

`TripleCLIPLoader` provides three selectable text-encoder files. Its schema description identifies the SD3 recipe as CLIP-L, CLIP-G, and T5; execution resolves the filenames and calls `comfy.sd.load_clip` with the resulting paths. [comfy_extras/nodes_sd3.py:11-35]()

`CLIPTextEncodeSD3` accepts separate prompt strings named `clip_l`, `clip_g`, and `t5xxl`, plus an `empty_padding` option. Execution tokenizes the `clip_g` prompt first, then supplies CLIP-L and T5-XXL tokens. With `empty_padding == "none"`, an empty encoder prompt is represented by an empty token list; otherwise that encoder is tokenized normally. The method aligns the lengths of the `l` and `g` token lists using empty-prompt tokens, then calls `clip.encode_from_tokens_scheduled`. [comfy_extras/nodes_sd3.py:64-107]()

Sources: [comfy_extras/nodes_sd3.py:64-107]()

### SD3 text and latent flow

**Diagram: Prompt inputs and latent creation mapped to SD3 node methods**

```mermaid
flowchart LR
    PromptL["clip_l"]
    PromptG["clip_g"]
    PromptT5["t5xxl"]
    Clip["clip"]
    Tokenize["clip.tokenize"]
    Align["l_and_g_token_alignment"]
    Encode["clip.encode_from_tokens_scheduled"]
    Conditioning["Conditioning"]

    WidthHeight["width height batch_size"]
    Zeros["torch.zeros"]
    Latent["samples with 16 channels"]

    PromptL --> Tokenize
    PromptG --> Tokenize
    PromptT5 --> Tokenize
    Clip --> Tokenize
    Tokenize --> Align
    Align --> Encode
    Encode --> Conditioning

    WidthHeight --> Zeros
    Zeros --> Latent
```

Sources: [comfy_extras/nodes_sd3.py:64-107]()

### SD3 latent and ControlNet nodes

`EmptySD3LatentImage` creates a zero-filled tensor with shape `[batch_size, 16, height // 8, width // 8]`, using ComfyUI’s intermediate device and dtype. Its output is a latent dictionary containing `samples` and `downscale_ratio_spacial: 8`. [comfy_extras/nodes_sd3.py:40-59]()

`ControlNetApplySD3` accepts positive and negative conditioning, a ControlNet, a VAE, an image, strength, and start/end percentages. If strength is zero, it returns the input conditionings unchanged. Otherwise it converts the image layout with `movedim(-1, 1)`, copies each conditioning entry’s metadata, applies a copied ControlNet with the hint and schedule, chains any previous ControlNet, and sets `control_apply_to_uncond` to `False`. [comfy_extras/nodes_sd3.py:112-164]()

Sources: [comfy_extras/nodes_sd3.py:40-59](); [comfy_extras/nodes_sd3.py:112-164]()

### SD3 implementation limits

The provided excerpt identifies SD3-related node behavior, but does not include the SD3 model class, MMDiT implementation, or model-sampling configuration. It therefore supports documenting node-level text encoding, latent creation, and ControlNet conditioning only—not the transformer’s internal block structure or SD3’s EPS, V_PREDICTION, or EDM assignment.

Sources: [comfy_extras/nodes_sd3.py:11-164]()

---

## Stable Cascade architecture

The supplied Stable Cascade nodes represent a staged latent workflow with two outputs named `stage_c` and `stage_b`. `StableCascade_EmptyLatentImage` creates a 16-channel Stage C latent at dimensions `height // compression` by `width // compression`, and a four-channel Stage B latent at `height // 4` by `width // 4`. The compression input defaults to 42. [comfy_extras/nodes_stable_cascade.py:27-54]()

`StableCascade_StageC_VAEEncode` resizes the input image to dimensions derived from the requested compression and the VAE downscale ratio, then encodes its first three channels into Stage C. It also creates a four-channel Stage B latent using a spatial size derived from the input image. [comfy_extras/nodes_stable_cascade.py:57-90]()

`StableCascade_StageB_Conditioning` copies each conditioning metadata dictionary and adds the Stage C samples under the `stable_cascade_prior` key. [comfy_extras/nodes_stable_cascade.py:93-116]()

Sources: [comfy_extras/nodes_stable_cascade.py:27-116]()

### Stage-latent and conditioning flow

**Diagram: Stable Cascade node data flow**

```mermaid
flowchart LR
    Image["image"]
    VAE["vae"]
    Compression["compression"]
    Empty["StableCascade_EmptyLatentImage.execute"]
    Encode["StableCascade_StageC_VAEEncode.execute"]
    StageC["stage_c samples"]
    StageB["stage_b samples"]
    Conditioning["conditioning"]
    Prior["stable_cascade_prior"]
    StageBConditioning["StableCascade_StageB_Conditioning.execute"]

    Compression --> Empty
    Empty --> StageC
    Empty --> StageB

    Image --> Encode
    VAE --> Encode
    Compression --> Encode
    Encode --> StageC
    Encode --> StageB

    Conditioning --> StageBConditioning
    StageC --> StageBConditioning
    StageBConditioning --> Prior
```

Sources: [comfy_extras/nodes_stable_cascade.py:27-116]()

### Stage A implementation evidence

The supplied `comfy/ldm/cascade/stage_a.py` excerpt defines `VectorQuantize`, which selects nearest codebook embeddings and can update codebook statistics with exponential moving averages during training. It also defines `ResBlock` and begins the `StageA` implementation. These excerpts show vector-quantization and block components, but do not establish the full end-to-end Cascade model pipeline or the roles of every stage. [comfy/ldm/cascade/stage_a.py:27-56](); [comfy/ldm/cascade/stage_a.py:59-118](); [comfy/ldm/cascade/stage_a.py:121-175]()

Sources: [comfy/ldm/cascade/stage_a.py:27-56](); [comfy/ldm/cascade/stage_a.py:59-118](); [comfy/ldm/cascade/stage_a.py:121-175]()

---

## Node integration and configuration in ComfyUI

### SD3 nodes

| Node | Role evidenced by the implementation |
|---|---|
| `TripleCLIPLoader` | Resolves three `text_encoders` files and loads them together through `comfy.sd.load_clip`. [comfy_extras/nodes_sd3.py:11-35]() |
| `EmptySD3LatentImage` | Creates a 16-channel zero latent at one-eighth spatial dimensions. [comfy_extras/nodes_sd3.py:40-59]() |
| `CLIPTextEncodeSD3` | Tokenizes CLIP-L, CLIP-G, and T5-XXL prompts, aligns CLIP-L and CLIP-G token-list lengths, and returns scheduled conditioning. [comfy_extras/nodes_sd3.py:64-107]() |
| `ControlNetApplySD3` | Adds ControlNet hint information to positive and negative conditioning, except when strength is zero. [comfy_extras/nodes_sd3.py:112-164]() |

Sources: [comfy_extras/nodes_sd3.py:11-164]()

### Stable Cascade nodes

| Node | Role evidenced by the implementation |
|---|---|
| `StableCascade_EmptyLatentImage` | Produces Stage C and Stage B zero latents. [comfy_extras/nodes_stable_cascade.py:27-54]() |
| `StableCascade_StageC_VAEEncode` | Resizes and VAE-encodes an image for Stage C and returns a Stage B latent as well. [comfy_extras/nodes_stable_cascade.py:57-90]() |
| `StableCascade_StageB_Conditioning` | Places Stage C samples in each conditioning entry as `stable_cascade_prior`. [comfy_extras/nodes_stable_cascade.py:93-116]() |
| `StableCascade_SuperResolutionControlnet` | Produces a VAE-encoded control input and zero Stage C and Stage B latents; the node is marked experimental. [comfy_extras/nodes_stable_cascade.py:119-150]() |

Sources: [comfy_extras/nodes_stable_cascade.py:27-150]()

---

## Summary table of the documented family

| Model family | Evidence available in the supplied excerpts | Not established by these excerpts |
|---|---|---|
| SD 1.5 | No SD1.5-specific implementation excerpt. | Architecture, text encoders, latent format, and sampling configuration. |
| SD 2.x | No SD2.x-specific implementation excerpt. | Architecture, text encoders, latent format, and sampling configuration. |
| SDXL | No SDXL-specific implementation excerpt. | Encoder setup, conditioning, latent format, and sampling configuration. |
| SD3 | Triple text-encoder loading; CLIP-L, CLIP-G, and T5-XXL prompt encoding; 16-channel latent creation; ControlNet conditioning node. [comfy_extras/nodes_sd3.py:11-164]() | Model internals and EPS, V_PREDICTION, or EDM assignment. |
| Stable Cascade | Stage C and Stage B latent creation, Stage C VAE encoding, prior conditioning, and an experimental super-resolution ControlNet node. [comfy_extras/nodes_stable_cascade.py:27-150]() | Complete model-detection and sampling pipeline. |

Sources: [comfy_extras/nodes_sd3.py:11-164](); [comfy_extras/nodes_stable_cascade.py:27-150]()

---

## Summary diagram: model names and code entities

**Diagram: Available node-level implementation map**

```mermaid
graph TD
    subgraph "Stable_Diffusion_Family_Concepts"
        SD15["SD1.5"]
        SD2["SD2.x"]
        SDXL["SDXL"]
        SD3["SD3"]
        Cascade["Stable_Cascade"]
    end

    subgraph "Entities_In_Supplied_Code"
        Triple["TripleCLIPLoader"]
        TextEncode["CLIPTextEncodeSD3"]
        SD3Latent["EmptySD3LatentImage"]
        CascadeLatent["StableCascade_EmptyLatentImage"]
        CascadeVAE["StableCascade_StageC_VAEEncode"]
        CascadePrior["StableCascade_StageB_Conditioning"]
        StageA["StageA"]
        VectorQuantize["VectorQuantize"]
    end

    SD3 --> Triple
    SD3 --> TextEncode
    SD3 --> SD3Latent
    Cascade --> CascadeLatent
    Cascade --> CascadeVAE
    Cascade --> CascadePrior
    Cascade --> StageA
    StageA --> VectorQuantize
```

Sources: [comfy_extras/nodes_sd3.py:11-107](); [comfy_extras/nodes_stable_cascade.py:27-116](); [comfy/ldm/cascade/stage_a.py:27-56](); [comfy/ldm/cascade/stage_a.py:59-118](); [comfy/ldm/cascade/stage_a.py:160-175]()

---

## Technical notes and evidence boundaries

The page’s node-level descriptions are grounded in the supplied excerpts. In particular, the excerpts do not show the files needed to substantiate detailed SD1.5, SD2.x, and SDXL configurations or model-family sampling assignments. Those details should be added only when the relevant model-definition, detection, and sampling source excerpts are available.

For SD3, the shown code supports claims about the three encoder inputs, scheduled token encoding, latent shape, and ControlNet conditioning behavior. For Stable Cascade, it supports claims about the Stage C and Stage B latent tensors, VAE-based Stage C encoding, the `stable_cascade_prior` conditioning key, and visible Stage A vector-quantization components. [comfy_extras/nodes_sd3.py:11-164](); [comfy_extras/nodes_stable_cascade.py:27-150](); [comfy/ldm/cascade/stage_a.py:27-56]()

Sources: [comfy_extras/nodes_sd3.py:11-164](); [comfy_extras/nodes_stable_cascade.py:27-150](); [comfy/ldm/cascade/stage_a.py:27-56]()

---

# Page: Flux and Flow Matching Models

# Flux and Flow Matching Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/ldm/ace/ace_step15.py](comfy/ldm/ace/ace_step15.py)
- [comfy/ldm/ace/attention.py](comfy/ldm/ace/attention.py)
- [comfy/ldm/aura/mmdit.py](comfy/ldm/aura/mmdit.py)
- [comfy/ldm/boogu/model.py](comfy/ldm/boogu/model.py)
- [comfy/ldm/chroma/layers.py](comfy/ldm/chroma/layers.py)
- [comfy/ldm/chroma/model.py](comfy/ldm/chroma/model.py)
- [comfy/ldm/chroma_radiance/model.py](comfy/ldm/chroma_radiance/model.py)
- [comfy/ldm/ernie/model.py](comfy/ldm/ernie/model.py)
- [comfy/ldm/flux/layers.py](comfy/ldm/flux/layers.py)
- [comfy/ldm/flux/math.py](comfy/ldm/flux/math.py)
- [comfy/ldm/flux/model.py](comfy/ldm/flux/model.py)
- [comfy/ldm/hunyuan_video/model.py](comfy/ldm/hunyuan_video/model.py)
- [comfy/ldm/hydit/attn_layers.py](comfy/ldm/hydit/attn_layers.py)
- [comfy/ldm/hydit/poolers.py](comfy/ldm/hydit/poolers.py)
- [comfy/ldm/lens/model.py](comfy/ldm/lens/model.py)
- [comfy/ldm/minimax_music/dit.py](comfy/ldm/minimax_music/dit.py)
- [comfy/ldm/modules/diffusionmodules/mmdit.py](comfy/ldm/modules/diffusionmodules/mmdit.py)
- [comfy/ldm/omnigen/omnigen2.py](comfy/ldm/omnigen/omnigen2.py)
- [comfy/ldm/qwen_image/model.py](comfy/ldm/qwen_image/model.py)
- [comfy_extras/nodes_chroma_radiance.py](comfy_extras/nodes_chroma_radiance.py)
- [comfy_extras/nodes_flux.py](comfy_extras/nodes_flux.py)
- [comfy_extras/nodes_hunyuan.py](comfy_extras/nodes_hunyuan.py)

</details>



## Purpose and Scope

This page describes ComfyUI’s Flux implementation and the related flow-model code visible in the supplied source excerpts. It covers Flux’s input and conditioning path, its double- and single-stream blocks, Chroma’s guidance-modulation path, and the Flux-specific conditioning nodes. Other flow-oriented implementations are identified where the supplied material supports doing so. [comfy/ldm/flux/model.py:21-45](), [comfy/ldm/chroma/model.py:25-50](), [comfy_extras/nodes_flux.py:12-34]()

Sources: [comfy/ldm/flux/model.py:21-45](), [comfy/ldm/chroma/model.py:25-50](), [comfy_extras/nodes_flux.py:12-34]()

---

## Flow Matching Fundamentals

The Flux and Chroma model classes describe themselves as transformers for flow matching on sequences. The supplied excerpts show their model inputs, timestep embeddings, conditioning, and transformer blocks; they do not include the sampler implementation or establish a general comparison with diffusion noise-prediction methods. [comfy/ldm/flux/model.py:63-66](), [comfy/ldm/chroma/model.py:48-51]()

`FluxGuidance` adds a `guidance` value to conditioning, while `FluxDisableGuidance` sets that value to `None`. In `Flux.forward_orig`, guidance is embedded and added to the timestep vector only when the model configuration enables `guidance_embed` and a guidance value is present. [comfy_extras/nodes_flux.py:60-101](), [comfy/ldm/flux/model.py:147-178]()

**Diagram: Flux model configuration and guidance path**

```mermaid
graph LR
    FluxParams["FluxParams.guidance_embed"] --> Flux["Flux.forward_orig"]
    FluxGuidance["FluxGuidance.execute"] --> Conditioning["conditioning with guidance"]
    FluxDisable["FluxDisableGuidance.execute"] --> NoGuidance["conditioning with guidance None"]
    Conditioning --> Flux["Flux.forward_orig"]
    NoGuidance --> Flux["Flux.forward_orig"]
    Flux["Flux.forward_orig"] --> GuidanceIn["guidance_in MLPEmbedder"]
    GuidanceIn --> Vec["vec timestep and conditioning vector"]
```

Sources: [comfy/ldm/flux/model.py:21-45](), [comfy/ldm/flux/model.py:93-96](), [comfy/ldm/flux/model.py:147-178](), [comfy_extras/nodes_flux.py:60-101]()

---

## Flux Architecture Overview

`Flux` is a PyTorch module configured by the `FluxParams` dataclass. Its configuration includes input and output channel counts, text and vector dimensions, hidden size, head count, separate depths for double- and single-stream blocks, positional-encoding axes, patch size, and guidance options. The constructor checks that the hidden size is divisible by the number of heads and that the sum of `axes_dim` matches the per-head positional dimension. [comfy/ldm/flux/model.py:21-45](), [comfy/ldm/flux/model.py:63-85]()

### High-Level Model Components

The input image sequence is projected by `img_in`; timestep values are sinusoidally embedded and passed through `time_in`; optional vector conditioning is passed through `vector_in`; and text conditioning is optionally normalized before projection through `txt_in`. The constructor creates `double_blocks` and `single_blocks` according to their configured depths, and optionally creates a `LastLayer` output projection. [comfy/ldm/flux/model.py:63-128]()

`EmbedND` constructs positional embeddings by applying `rope` to each ID axis and concatenating the results. Flux attention applies those embeddings to query and key tensors before dispatching to `optimized_attention`. [comfy/ldm/flux/layers.py:15-29](), [comfy/ldm/flux/math.py:10-18]()

**Diagram: Flux identifiers mapped to the model data path**

```mermaid
graph TB
    ImgIDs["img_ids"] --> EmbedND["EmbedND.forward"]
    TxtIDs["txt_ids"] --> EmbedND["EmbedND.forward"]
    EmbedND --> PE["pe positional embedding"]
    Img["img sequence"] --> ImgIn["Flux.img_in"]
    Txt["text conditioning"] --> TxtNorm["Flux.txt_norm optional"]
    TxtNorm --> TxtIn["Flux.txt_in"]
    Timestep["timesteps"] --> TimestepEmbedding["timestep_embedding"]
    TimestepEmbedding --> TimeIn["Flux.time_in"]
    Guidance["guidance optional"] --> GuidanceIn["Flux.guidance_in"]
    TimeIn --> Vec["vec"]
    GuidanceIn --> Vec
    ImgIn --> Double["Flux.double_blocks"]
    TxtIn --> Double
    PE --> Double
    Double --> Single["Flux.single_blocks"]
    Single --> Final["Flux.final_layer LastLayer"]
```

Sources: [comfy/ldm/flux/model.py:63-145](), [comfy/ldm/flux/layers.py:15-29](), [comfy/ldm/flux/math.py:10-18]()

### Flux Model Details

| Code entity | Role |
|---|---|
| `FluxParams` | Holds the architecture and conditioning parameters consumed by `Flux`. [comfy/ldm/flux/model.py:21-45]() |
| `Flux` | Creates input projections, positional embedding, transformer block lists, and—when requested—the output layer. [comfy/ldm/flux/model.py:63-145]() |
| `timestep_embedding` | Generates sinusoidal timestep features. [comfy/ldm/flux/layers.py:32-51]() |
| `MLPEmbedder` | Applies an input linear layer, SiLU, and output linear layer; Flux uses it for timestep and optional vector embeddings. [comfy/ldm/flux/layers.py:53-61](), [comfy/ldm/flux/model.py:86-96]() |
| `EmbedND` | Builds axis-wise rotary positional embeddings from IDs. [comfy/ldm/flux/layers.py:15-29]() |
| `DoubleStreamBlock` / `SingleStreamBlock` | The block types used to build Flux’s two stages. [comfy/ldm/flux/model.py:103-125]() |
| `LastLayer` | Projects the hidden sequence to the configured output channels when `final_layer=True`. [comfy/ldm/flux/model.py:127-128]() |

Sources: [comfy/ldm/flux/model.py:21-145](), [comfy/ldm/flux/layers.py:15-61]()

---

## Double and Single Block Architectures

### DoubleStreamBlock

`Flux` constructs `depth` instances of `DoubleStreamBlock`, passing the hidden size, head count, MLP ratio, QKV bias, modulation choice, and other architecture options. In the double-stream stage, image and text are represented as separate streams. The supplied excerpt establishes the class’s role in the architecture and constructor configuration; the detailed `DoubleStreamBlock` implementation is not included in the excerpt. [comfy/ldm/flux/model.py:103-118]()

### SingleStreamBlock

`Flux` constructs `depth_single_blocks` instances of `SingleStreamBlock` after the double-stream stack in the model architecture. The supplied constructor configures these blocks with the same hidden size and head count and with MLP and modulation options. The detailed block implementation is not included in the excerpt, so this page does not infer its internal attention or feed-forward operations. [comfy/ldm/flux/model.py:120-125]()

**Diagram: Flux’s configured block stages**

```mermaid
graph LR
    Inputs["img_in and txt_in sequences"] --> DoubleBlocks["Flux.double_blocks ModuleList"]
    DoubleBlocks --> SingleBlocks["Flux.single_blocks ModuleList"]
    SingleBlocks --> FinalLayer["Flux.final_layer optional"]
```

Sources: [comfy/ldm/flux/model.py:103-128]()

---

## Other Flow-Oriented Implementations

The supplied code excerpts include a `Chroma` model and show Hunyuan Video reusing Flux layer classes. The file inventory also identifies AuraFlow and Chroma Radiance implementation files, but their contents were not provided; their internal behavior cannot be documented from the available excerpts. [comfy/ldm/chroma/model.py:11-22](), [comfy/ldm/hunyuan_video/model.py:14-20]()

### AuraFlow

The supplied file listing identifies `comfy/ldm/aura/mmdit.py` as an AuraFlow implementation file, but its contents are not included. No architectural details or class names from that file can be established here.

Sources: [comfy/ldm/aura/mmdit.py]()

### Chroma

`Chroma` is a flow-matching transformer configured with its own `ChromaParams`. Its constructor creates image and text projections, an `EmbedND` positional embedder, a `distilled_guidance_layer` implemented by `Approximator`, and separate double- and single-stream block lists. [comfy/ldm/chroma/model.py:25-109]()

In `forward_orig`, Chroma embeds timestep and guidance values, creates modulation indices, concatenates those features into `input_vec`, and passes the result through `distilled_guidance_layer` to produce `mod_vectors`. The shown implementation then projects the text sequence and builds positional embeddings from concatenated text and image IDs. [comfy/ldm/chroma/model.py:143-181]()

`Approximator` projects its input to a hidden dimension, applies a configurable sequence of residual `MLPEmbedder` layers with RMS normalization, and projects to its output dimension. `get_modulations` slices the generated modulation tensor for single blocks, double image/text blocks, or the final layer. [comfy/ldm/chroma/layers.py:27-48](), [comfy/ldm/chroma/model.py:115-140]()

**Diagram: Chroma guidance features mapped to code entities**

```mermaid
graph LR
    Timesteps["timesteps"] --> TimeEmbedding["timestep_embedding"]
    Guidance["guidance"] --> GuidanceEmbedding["timestep_embedding"]
    ModulationIndex["modulation index range"] --> IndexEmbedding["timestep_embedding"]
    TimeEmbedding --> InputVec["input_vec"]
    GuidanceEmbedding --> InputVec
    IndexEmbedding --> InputVec
    InputVec --> Approximator["Chroma.distilled_guidance_layer Approximator"]
    Approximator --> ModVectors["mod_vectors"]
    ModVectors --> GetModulations["Chroma.get_modulations"]
    GetModulations --> DoubleBlocks["Chroma.double_blocks"]
    GetModulations --> SingleBlocks["Chroma.single_blocks"]
```

Sources: [comfy/ldm/chroma/model.py:48-109](), [comfy/ldm/chroma/model.py:115-140](), [comfy/ldm/chroma/model.py:143-181](), [comfy/ldm/chroma/layers.py:27-48]()

### Chroma Radiance

The supplied file listing identifies `comfy/ldm/chroma_radiance/model.py` and `comfy_extras/nodes_chroma_radiance.py`, but their contents are not included. The available material therefore does not support claims about Radiance’s modules, rendering approach, or node behavior.

Sources: [comfy/ldm/chroma_radiance/model.py](), [comfy_extras/nodes_chroma_radiance.py]()

---

## Hunyuan Video: Flow Matching with Temporal Extension

The supplied Hunyuan Video model imports Flux’s `DoubleStreamBlock`, `SingleStreamBlock`, `EmbedND`, `MLPEmbedder`, and timestep embedding utilities. Its parameters include video-related configuration such as patch size, `byt5`, `meanflow`, and vision input dimension. [comfy/ldm/hunyuan_video/model.py:14-46]()

The excerpt also defines `TokenRefiner`, which embeds text features and timestep information, then applies `IndividualTokenRefiner` blocks. These blocks use attention and MLP residual updates. The class is part of the model’s text-conditioning implementation; the supplied excerpt does not establish that the refiner itself models temporal attention. [comfy/ldm/hunyuan_video/model.py:56-98](), [comfy/ldm/hunyuan_video/model.py:101-173]()

`CLIPTextEncodeHunyuanDiT` tokenizes separate `bert` and `mt5xl` inputs before passing the resulting token dictionary to scheduled text encoding. [comfy_extras/nodes_hunyuan.py:15-39]()

Sources: [comfy/ldm/hunyuan_video/model.py:14-46](), [comfy/ldm/hunyuan_video/model.py:56-98](), [comfy/ldm/hunyuan_video/model.py:101-173](), [comfy_extras/nodes_hunyuan.py:15-39]()

---

## Text Encoding and Conditioning

`CLIPTextEncodeFlux` accepts a CLIP object, separate `clip_l` and `t5xxl` prompt strings, and a guidance value. Its `execute` method tokenizes each string, takes the `t5xxl` tokens from the second tokenization result, and calls `encode_from_tokens_scheduled` with guidance in the added conditioning dictionary. [comfy_extras/nodes_flux.py:12-36]()

`FluxGuidance` updates conditioning with a `guidance` value, while `FluxDisableGuidance` updates it with `guidance: None`. The model’s forward path checks for an enabled guidance embedding and a non-`None` guidance input before adding that embedding to the timestep vector. [comfy_extras/nodes_flux.py:60-103](), [comfy/ldm/flux/model.py:168-178]()

**Diagram: Flux prompt and guidance node flow**

```mermaid
graph LR
    CLIPL["clip_l string"] --> Encode["CLIPTextEncodeFlux.execute"]
    T5XXL["t5xxl string"] --> Encode
    Clip["clip"] --> Encode
    Guidance["guidance float"] --> Encode
    Encode --> Tokens["clip.tokenize and t5xxl tokens"]
    Tokens --> Scheduled["clip.encode_from_tokens_scheduled"]
    Scheduled --> Conditioning["Conditioning output"]
    Conditioning --> FluxGuidance["FluxGuidance.execute optional"]
    FluxGuidance --> Model["Flux.forward_orig"]
```

Sources: [comfy_extras/nodes_flux.py:12-36](), [comfy_extras/nodes_flux.py:60-80](), [comfy/ldm/flux/model.py:147-178]()

---

## Positional Encoding (Rotary Positional Embeddings — RoPE)

`EmbedND.forward` reads the number of ID axes, computes a rotary embedding for each axis using the corresponding `axes_dim` entry, concatenates the results, and adds a dimension for downstream use. The `rope` function constructs rotation matrices from positions and frequencies derived from `theta`. [comfy/ldm/flux/layers.py:15-29](), [comfy/ldm/flux/math.py:20-32]()

The Flux `attention` helper applies RoPE to query and key tensors when positional embeddings are present, then wraps the tensors in `AttentionTensorContainer` and calls `optimized_attention`. [comfy/ldm/flux/math.py:10-18]()

**Diagram: RoPE implementation path**

```mermaid
graph LR
    IDs["img_ids or txt_ids"] --> EmbedND["EmbedND.forward"]
    EmbedND --> Rope["rope per axis"]
    Rope --> PE["positional embedding"]
    Q["query tensor"] --> Attention["attention"]
    K["key tensor"] --> Attention
    PE --> Attention
    Attention --> ApplyRoPE["apply_rope"]
    ApplyRoPE --> OptimizedAttention["optimized_attention"]
```

Sources: [comfy/ldm/flux/layers.py:15-29](), [comfy/ldm/flux/math.py:10-32]()

---

## Latent Space and VAE

### Latent Tensors

`EmptyFlux2LatentImage` creates a zero-valued latent tensor with shape `[batch_size, 128, height // 16, width // 16]`. This describes the node’s Flux 2 latent initialization; it does not establish the latent shape of every Flux model. [comfy_extras/nodes_flux.py:38-58]()

The supplied Hunyuan latent nodes use different channel counts and spatial scaling. `EmptyHunyuanLatentVideo` creates a tensor with 16 channels and spatial dimensions divided by 8; `EmptyHunyuanVideo15Latent` uses 32 channels and dimensions divided by 16. Both compute the temporal dimension as `((length - 1) // 4) + 1`. [comfy_extras/nodes_hunyuan.py:42-81]()

### VAE Usage

The supplied excerpts show VAE encoding in `HunyuanVideo15ImageToVideo`: an optional start image is resized and encoded, then placed into a concatenated latent tensor with an accompanying mask added to positive and negative conditioning. The Flux excerpt provided here does not show VAE decoding or preview handling. [comfy_extras/nodes_hunyuan.py:108-131]()

Sources: [comfy_extras/nodes_flux.py:38-58](), [comfy_extras/nodes_hunyuan.py:42-81](), [comfy_extras/nodes_hunyuan.py:108-131]()

---

## Advanced Guidance Techniques

The Flux extras define conditioning nodes for guidance and reference-latent behavior:

| Node | Behavior |
|---|---|
| `FluxGuidance` | Adds the supplied `guidance` value to conditioning. [comfy_extras/nodes_flux.py:60-80]() |
| `FluxDisableGuidance` | Sets the conditioning value for `guidance` to `None`. [comfy_extras/nodes_flux.py:83-103]() |
| `FluxKontextMultiReferenceLatentMethod` | Adds a selected reference-latent method to conditioning; the node exposes options including `offset`, `index`, and timestep-zero variants. [comfy_extras/nodes_flux.py:154-182]() |
| `FluxKontextImageScale` | Selects a preferred resolution by aspect ratio and resizes the image with Lanczos filtering. [comfy_extras/nodes_flux.py:106-151]() |

These nodes describe conditioning and image-preparation behavior. The supplied excerpts do not provide the complete downstream implementation of every reference-latent method. [comfy_extras/nodes_flux.py:106-182]()

Sources: [comfy_extras/nodes_flux.py:60-103](), [comfy_extras/nodes_flux.py:106-182]()

---

## LoRA Support and Conversion Utilities

The provided Flux model excerpt constructs its linear and normalization layers through the supplied `operations` object, and imports `comfy.patcher_extension`. The excerpts do not include LoRA loading, adapter application, LoRA conversion functions, or the general model patching implementation. Consequently, specific Flux LoRA key mappings and support details cannot be verified from the supplied code content. [comfy/ldm/flux/model.py:8-18](), [comfy/ldm/flux/model.py:68-101]()

Sources: [comfy/ldm/flux/model.py:8-18](), [comfy/ldm/flux/model.py:68-101]()

---

## Summary Table of Flow-Oriented Implementations

| Model or implementation | Evidence in supplied excerpts |
|---|---|
| `Flux` | Flow-matching sequence transformer with input projections, timestep and optional guidance embeddings, double- and single-stream block lists, and an optional final layer. [comfy/ldm/flux/model.py:63-145]() |
| `Chroma` | Flow-matching sequence transformer with `Approximator`-based modulation features and double- and single-stream blocks. [comfy/ldm/chroma/model.py:48-109](), [comfy/ldm/chroma/model.py:143-181]() |
| Hunyuan Video | Model imports Flux block and embedding components; its excerpt includes token refinement and video conditioning support. [comfy/ldm/hunyuan_video/model.py:14-20](), [comfy/ldm/hunyuan_video/model.py:56-173]() |
| AuraFlow | An implementation file is listed, but its contents were not supplied. [comfy/ldm/aura/mmdit.py]() |
| Chroma Radiance | An implementation file and extras node file are listed, but their contents were not supplied. [comfy/ldm/chroma_radiance/model.py](), [comfy_extras/nodes_chroma_radiance.py]() |

Sources: [comfy/ldm/flux/model.py:63-145](), [comfy/ldm/chroma/model.py:48-109](), [comfy/ldm/chroma/model.py:143-181](), [comfy/ldm/hunyuan_video/model.py:14-20](), [comfy/ldm/hunyuan_video/model.py:56-173](), [comfy/ldm/aura/mmdit.py](), [comfy/ldm/chroma_radiance/model.py](), [comfy_extras/nodes_chroma_radiance.py]()

---

## Conclusion

The supplied implementation shows Flux’s configurable transformer structure, its image, text, timestep, and optional guidance inputs, and its double- then single-stream block stages. Chroma reuses Flux block types while generating modulation features through an `Approximator`; Hunyuan Video imports Flux layer components and adds text-refinement and video-conditioning code. Further specifics for AuraFlow, Chroma Radiance, samplers, and LoRA conversion require source content beyond the excerpts provided here. [comfy/ldm/flux/model.py:63-145](), [comfy/ldm/chroma/model.py:48-109](), [comfy/ldm/chroma/model.py:143-181](), [comfy/ldm/hunyuan_video/model.py:14-20]()

Sources: [comfy/ldm/flux/model.py:63-145](), [comfy/ldm/chroma/model.py:48-109](), [comfy/ldm/chroma/model.py:143-181](), [comfy/ldm/hunyuan_video/model.py:14-20]()

---

# Page: Video Generation Models

# Video Generation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/anonymous_file.py](comfy/anonymous_file.py)
- [comfy/conds.py](comfy/conds.py)
- [comfy/latent_formats.py](comfy/latent_formats.py)
- [comfy/ldm/lightricks/av_model.py](comfy/ldm/lightricks/av_model.py)
- [comfy/ldm/lightricks/model.py](comfy/ldm/lightricks/model.py)
- [comfy/ldm/lumina/controlnet.py](comfy/ldm/lumina/controlnet.py)
- [comfy/ldm/lumina/model.py](comfy/ldm/lumina/model.py)
- [comfy/ldm/minimax/audio_vae.py](comfy/ldm/minimax/audio_vae.py)
- [comfy/ldm/minimax/controlnet.py](comfy/ldm/minimax/controlnet.py)
- [comfy/ldm/minimax/model.py](comfy/ldm/minimax/model.py)
- [comfy/ldm/minimax/vae.py](comfy/ldm/minimax/vae.py)
- [comfy/ldm/minimax_music/ar.py](comfy/ldm/minimax_music/ar.py)
- [comfy/ldm/qwen_image21/model.py](comfy/ldm/qwen_image21/model.py)
- [comfy/ldm/seedvr/constants.py](comfy/ldm/seedvr/constants.py)
- [comfy/ldm/seedvr/model.py](comfy/ldm/seedvr/model.py)
- [comfy/ldm/seedvr/vae.py](comfy/ldm/seedvr/vae.py)
- [comfy/ldm/wan/model.py](comfy/ldm/wan/model.py)
- [comfy/ldm/wan/model_animate2.py](comfy/ldm/wan/model_animate2.py)
- [comfy/model_base.py](comfy/model_base.py)
- [comfy/model_detection.py](comfy/model_detection.py)
- [comfy/sd.py](comfy/sd.py)
- [comfy/supported_models.py](comfy/supported_models.py)
- [comfy/text_encoders/llama.py](comfy/text_encoders/llama.py)
- [comfy_extras/nodes_camera_trajectory.py](comfy_extras/nodes_camera_trajectory.py)
- [comfy_extras/nodes_lt.py](comfy_extras/nodes_lt.py)
- [comfy_extras/nodes_minimax_h3.py](comfy_extras/nodes_minimax_h3.py)
- [comfy_extras/nodes_model_patch.py](comfy_extras/nodes_model_patch.py)
- [comfy_extras/nodes_scail.py](comfy_extras/nodes_scail.py)
- [comfy_extras/nodes_wan.py](comfy_extras/nodes_wan.py)
- [nodes.py](nodes.py)
- [tests-unit/comfy_test/test_minimax_h3_model.py](tests-unit/comfy_test/test_minimax_h3_model.py)
- [tests-unit/comfy_test/test_minimax_h3_vae.py](tests-unit/comfy_test/test_minimax_h3_vae.py)
- [tests-unit/comfy_test/test_seedvr2_dtype.py](tests-unit/comfy_test/test_seedvr2_dtype.py)
- [tests-unit/comfy_test/test_seedvr2_internals.py](tests-unit/comfy_test/test_seedvr2_internals.py)
- [tests-unit/comfy_test/test_seedvr2_model.py](tests-unit/comfy_test/test_seedvr2_model.py)
- [tests-unit/comfy_test/test_seedvr2_vae_decode.py](tests-unit/comfy_test/test_seedvr2_vae_decode.py)
- [tests-unit/comfy_test/test_seedvr2_vae_tiled.py](tests-unit/comfy_test/test_seedvr2_vae_tiled.py)

</details>



## Purpose and scope

This page describes the video-model implementation details that can be established from the supplied code excerpts: Wan attention and conditioning, LTX-Video latent and image-to-video nodes, model-family registration points, and the shared latent-format interface. It also identifies where the supplied excerpts do not expose enough implementation to document the requested Mochi, Hunyuan Video, Kandinsky 5, and causal VAE details reliably. [comfy/ldm/wan/model.py:32-104]() [comfy_extras/nodes_wan.py:18-67]() [comfy_extras/nodes_lt.py:63-128]() [comfy/latent_formats.py:4-23]()

Sources: [comfy/ldm/wan/model.py:32-104]() [comfy_extras/nodes_wan.py:18-67]() [comfy_extras/nodes_lt.py:63-128]() [comfy/latent_formats.py:4-23]()

## Overview

ComfyUI’s video model support is distributed across model implementations, model-family imports, latent formats, and nodes that construct or condition video latents. The excerpts show Wan’s model classes and Wan-specific conditioning nodes, LTX-Video latent nodes, and imports for several video-related model and VAE modules. Imports establish that these modules are part of the codebase; they do not, on their own, establish each model’s full architecture or node behavior. [comfy/ldm/wan/model.py:32-62]() [comfy_extras/nodes_wan.py:18-67]() [comfy_extras/nodes_lt.py:63-128]() [comfy/model_base.py:45-54]() [comfy/sd.py:12-27]()

| Family or component | Evidence in the supplied excerpts | What can be stated |
|---|---|---|
| Wan | `WanSelfAttention`, `WanT2VCrossAttention`, `WanI2VCrossAttention`, and Wan video nodes are shown. | Attention and node data flow are described below. [comfy/ldm/wan/model.py:32-161]() [comfy_extras/nodes_wan.py:18-67]() |
| LTX-Video | `EmptyLTXVLatentVideo`, `LTXVImgToVideo`, and `LTXVImgToVideoInplace` are shown. | Latent construction and image encoding behavior are described below. [comfy_extras/nodes_lt.py:63-169]() |
| Hunyuan Video | Model and VAE modules are imported. | The excerpts do not show their classes, configurations, or video nodes. [comfy/model_base.py:45-50]() [comfy/sd.py:12-27]() |
| Mochi | Genmo model and VAE modules are imported. | The excerpts do not show Mochi-specific configuration or generation nodes. [comfy/model_base.py:36-38]() [comfy/sd.py:12-16]() |
| Kandinsky 5 | Model and text-encoder modules are imported. | The excerpts do not show its video architecture or video nodes. [comfy/model_base.py:70-73]() [comfy/sd.py:74-77]() |

Sources: [comfy/ldm/wan/model.py:32-161]() [comfy_extras/nodes_wan.py:18-67]() [comfy_extras/nodes_lt.py:63-169]() [comfy/model_base.py:36-54]() [comfy/sd.py:12-27]()

### Video model path from names to code entities

This diagram links model-family names and video-generation tasks to entities visible in the supplied excerpts. It does not imply that imports alone implement or register a complete workflow. [comfy/model_base.py:45-54]() [comfy/sd.py:12-27]() [comfy/ldm/wan/model.py:32-62]() [comfy_extras/nodes_wan.py:18-67]() [comfy_extras/nodes_lt.py:63-128]()

```mermaid
flowchart LR
    Wan["Wan"] --> WanModel["comfy/ldm/wan/model.py"]
    WanModel --> WanSelfAttention["WanSelfAttention"]
    WanModel --> WanT2VCrossAttention["WanT2VCrossAttention"]
    WanModel --> WanI2VCrossAttention["WanI2VCrossAttention"]
    Wan --> WanNodes["comfy_extras/nodes_wan.py"]
    WanNodes --> WanImageToVideo["WanImageToVideo"]
    WanNodes --> WanFunControl["WanFunControlToVideo"]

    LTX["LTX-Video"] --> LTXNodes["comfy_extras/nodes_lt.py"]
    LTXNodes --> EmptyLTXV["EmptyLTXVLatentVideo"]
    LTXNodes --> LTXVImgToVideo["LTXVImgToVideo"]
    LTXNodes --> LTXVImgToVideoInplace["LTXVImgToVideoInplace"]

    Hunyuan["Hunyuan Video"] --> HunyuanModelImport["comfy.ldm.hunyuan_video.model"]
    Hunyuan --> HunyuanVAEImport["comfy.ldm.hunyuan_video.vae"]
    Mochi["Mochi / Genmo"] --> GenmoModelImport["comfy.ldm.genmo.joint_model"]
    Kandinsky5["Kandinsky 5"] --> Kandinsky5ModelImport["comfy.ldm.kandinsky5.model"]
```

Sources: [comfy/model_base.py:36-54]() [comfy/sd.py:12-27]() [comfy/ldm/wan/model.py:32-62]() [comfy_extras/nodes_wan.py:18-67]() [comfy_extras/nodes_lt.py:63-128]()

## Model architectures

### Wan attention and temporal representation

`WanSelfAttention` projects its input into query, key, and value tensors, optionally applies RMS normalization to query and key, applies rotary positional information through `apply_rope1`, and delegates the attention calculation to `optimized_attention`. It passes a `ComfyAttention` instance as the preferred attention implementation and forwards `transformer_options`, allowing the shared attention path to receive runtime options. The excerpt documents the tensor sequence dimension and positional frequencies, but does not by itself specify which axes of the full video representation are encoded by `freqs`. [comfy/ldm/wan/model.py:32-61]() [comfy/ldm/wan/model.py:62-104]()

`WanT2VCrossAttention.forward` takes queries from the current input and keys and values from the supplied context, then calls `optimized_attention`. `WanI2VCrossAttention.forward` separates the supplied context at `context_img_len`: it computes image-context attention separately, then processes the remaining context. The supplied excerpt shows the image attention path and the beginning of the text-context path. [comfy/ldm/wan/model.py:107-124]() [comfy/ldm/wan/model.py:127-161]()

**Wan attention data flow**

```mermaid
flowchart TD
    Input["x: video token sequence"] --> Q["WanSelfAttention: q projection and norm"]
    Input --> K["WanSelfAttention: k projection and norm"]
    Input --> V["WanSelfAttention: v projection"]
    Q --> RoPEQ["apply_rope1 on q"]
    K --> RoPEK["apply_rope1 on k"]
    RoPEQ --> Attend["optimized_attention"]
    RoPEK --> Attend
    V --> Attend
    Options["transformer_options"] --> Attend
    Attend --> OutputProjection["WanSelfAttention: o projection"]
    OutputProjection --> Output["attention output"]

    Context["context"] --> T2V["WanT2VCrossAttention"]
    T2V --> CrossAttention["optimized_attention"]
    Input --> CrossAttention
    CrossAttention --> T2VOutput["cross-attention output"]
```

Sources: [comfy/ldm/wan/model.py:32-104]() [comfy/ldm/wan/model.py:107-124]()

### LTX-Video latent and image-to-video nodes

`EmptyLTXVLatentVideo.execute` creates a zero-filled latent tensor on `comfy.model_management.intermediate_device()`. Its dimensions are `[batch_size, 128, ((length - 1) // 8) + 1, height // 32, width // 32]`; the output is packaged as `samples` and includes `downscale_ratio_spacial: 32`. These dimensions describe this node’s latent construction, not every LTX-Video model configuration. [comfy_extras/nodes_lt.py:63-86]()

`LTXVImgToVideo.execute` resizes the input image to the requested output dimensions, keeps its first three channels for VAE encoding, and encodes the pixels. It allocates a video latent with the same channel and resolution conventions as `EmptyLTXVLatentVideo`, places the encoded latent frames at the start, and constructs a `noise_mask`. The mask’s encoded-frame positions are set to `1.0 - strength`; the node returns positive and negative conditioning unchanged alongside the latent and mask. [comfy_extras/nodes_lt.py:88-130]()

`LTXVImgToVideoInplace.execute` has a bypass path that returns the incoming latent directly. Otherwise, it clones `latent["samples"]`, obtains spatial scale factors from `vae.downscale_index_formula`, and derives the pixel dimensions from the latent dimensions before deciding whether to resize the image. The excerpt ends before the remainder of this method, so it does not support a complete description of its subsequent encoding or latent-update behavior. [comfy_extras/nodes_lt.py:133-169]()

| Node | Inputs relevant to video | Behavior visible in the excerpt |
|---|---|---|
| `EmptyLTXVLatentVideo` | Width, height, length, batch size | Allocates zero video latents and returns `samples` with a spatial downscale metadata value. [comfy_extras/nodes_lt.py:63-86]() |
| `LTXVImgToVideo` | Positive/negative conditioning, VAE, image, dimensions, length, batch size, strength | Resizes and encodes the image, inserts encoded frames into the start of the latent, and returns a strength-dependent noise mask. [comfy_extras/nodes_lt.py:88-130]() |
| `LTXVImgToVideoInplace` | VAE, image, latent, strength, bypass | Returns the input latent when bypassed; otherwise clones its samples and computes image dimensions from the VAE scale formula. [comfy_extras/nodes_lt.py:133-169]() |

Sources: [comfy_extras/nodes_lt.py:63-169]()

### Other requested model families

The excerpts show model-family imports for Hunyuan Video, Genmo, Wan, and Kandinsky 5 in the model and VAE integration modules. They do not include the relevant model definitions, supported-model configuration classes, or video nodes needed to document architecture depth, latent channel counts, temporal compression, or complete sampling flows for these families. Those details are therefore left unspecified here rather than inferred from import names. [comfy/model_base.py:36-54]() [comfy/sd.py:12-27]() [comfy/sd.py:56-77]()

Sources: [comfy/model_base.py:36-54]() [comfy/sd.py:12-27]() [comfy/sd.py:56-77]()

## Video latent formats and VAEs

`LatentFormat` defines shared defaults for latent channel count, dimensionality, spatial downscale ratio, and temporal downscale ratio. Its default `process_in` and `process_out` methods multiply or divide by `scale_factor`; the base temporal downscale ratio is `1`. The supplied excerpt does not show a video-specific `LatentFormat` subclass, so it does not establish Wan, LTX-Video, Hunyuan, Mochi, or Kandinsky 5 latent-format values through this interface. [comfy/latent_formats.py:4-23]()

The model loader module imports video-related VAE modules, including `comfy.ldm.lightricks.vae.causal_video_autoencoder`, `comfy.ldm.wan.vae`, `comfy.ldm.wan.vae2_2`, `comfy.ldm.hunyuan_video.vae`, and `comfy.ldm.cogvideo.vae`. These imports establish integration points, but the supplied excerpts do not show their convolution classes, cache behavior, or encode/decode implementations. In particular, causal convolution and chunk-cache details cannot be verified from the shown content. [comfy/sd.py:12-27]()

Sources: [comfy/latent_formats.py:4-23]() [comfy/sd.py:12-27]()

### Video-model integration points

This diagram connects the shared latent-format interface and VAE imports to the model-specific nodes shown in the excerpts. The import edges indicate module integration only; they are not claims about runtime call order. [comfy/latent_formats.py:4-23]() [comfy/sd.py:12-27]() [comfy_extras/nodes_lt.py:63-128]() [comfy_extras/nodes_wan.py:18-67]()

```mermaid
flowchart LR
    LatentFormat["LatentFormat"] --> ProcessIn["process_in"]
    LatentFormat --> ProcessOut["process_out"]
    LatentFormat --> TemporalRatio["temporal_downscale_ratio"]

    LTXNode["EmptyLTXVLatentVideo.execute"] --> LTXSamples["samples: [B, 128, T, H, W]"]
    LTXImageNode["LTXVImgToVideo.execute"] --> VAEEncode["vae.encode"]
    VAEEncode --> LTXSamples
    LTXImageNode --> NoiseMask["noise_mask"]

    WanNode["WanImageToVideo.execute"] --> WanSamples["samples: [B, 16, T, H, W]"]
    WanNode --> WanVAEEncode["vae.encode"]

    VAEImports["comfy/sd.py VAE imports"] --> WanVAE["comfy.ldm.wan.vae"]
    VAEImports --> LTXVAE["comfy.ldm.lightricks.vae.causal_video_autoencoder"]
    VAEImports --> HunyuanVAE["comfy.ldm.hunyuan_video.vae"]
```

Sources: [comfy/latent_formats.py:4-23]() [comfy/sd.py:12-27]() [comfy_extras/nodes_lt.py:63-128]() [comfy_extras/nodes_wan.py:18-67]()

## Video conditioning nodes

### Wan image-to-video and control conditioning

`WanImageToVideo.define_schema` declares positive and negative conditioning, a VAE, output dimensions, video length, batch size, and optional CLIP Vision output, start image, and reference-padding image. Its `execute` method allocates a zero latent with shape `[batch_size, 16, ((length - 1) // 4) + 1, height // 8, width // 8]`. When a start image is provided, the method resizes it, creates a padded frame sequence, optionally fills padding with `ref_pad_image`, encodes the sequence with the VAE, and places encoded frames into conditioning as `concat_latent_image` and `concat_mask`. Optional CLIP Vision output is also attached to both positive and negative conditioning. [comfy_extras/nodes_wan.py:18-67]()

`WanFunControlToVideo` allocates a video latent and a second concatenated latent buffer. It processes the latter with `comfy.latent_formats.Wan21().process_out`, repeats it along the channel dimension, and conditionally encodes a start image and control video into separate channel ranges. It adds the resulting `concat_latent_image` to both positive and negative conditioning and attaches optional CLIP Vision output. [comfy_extras/nodes_wan.py:70-121]()

**Wan node-to-conditioning flow**

```mermaid
flowchart TD
    Inputs["WanImageToVideo inputs"] --> Allocate["allocate zero samples latent"]
    StartImage["optional start_image"] --> Resize["common_upscale"]
    RefPad["optional ref_pad_image"] --> Padding["fill padded frames"]
    Resize --> FrameSequence["construct image frame sequence"]
    Padding --> FrameSequence
    FrameSequence --> VAEEncode["vae.encode"]
    VAEEncode --> Concat["conditioning_set_values: concat_latent_image and concat_mask"]
    Allocate --> Samples["samples latent output"]
    Concat --> Positive["positive conditioning"]
    Concat --> Negative["negative conditioning"]
    ClipVision["optional clip_vision_output"] --> VisionConditioning["conditioning_set_values: clip_vision_output"]
    VisionConditioning --> Positive
    VisionConditioning --> Negative
```

Sources: [comfy_extras/nodes_wan.py:18-67]()

### LTX-Video image conditioning

`LTXVImgToVideo` returns the positive and negative conditioning it receives, plus an initialized latent and `noise_mask`. It uses `vae.encode` on resized image pixels and copies the resulting temporal latent extent into the leading frames of its allocated latent. The mask distinguishes those encoded frames from the remaining generated frames using the supplied `strength`. [comfy_extras/nodes_lt.py:88-130]()

Sources: [comfy_extras/nodes_lt.py:88-130]()

## Audio and other video-specific architectures

The supplied files include imports for Lightricks audio-video model code and Wan animation variants. These imports show that related modules are integrated into the codebase, but their implementations are not included in the excerpts. As a result, this page does not infer audio/video attention topology, animation conditioning behavior, or timing semantics from those imports alone. [comfy/model_base.py:23-29]() [comfy/model_base.py:45-54]()

Sources: [comfy/model_base.py:23-29]() [comfy/model_base.py:45-54]()

## Summary diagrams bridging model names and code entities

### Diagram 1: Video families mapped to visible model and node entities

The diagram associates names with code identifiers present in the supplied excerpts. For Hunyuan Video, Mochi/Genmo, and Kandinsky 5, only module imports are visible; the diagram intentionally does not invent node names or architecture behavior. [comfy/model_base.py:36-54]() [comfy/model_base.py:70-73]() [comfy/sd.py:12-27]() [comfy/sd.py:74-77]() [comfy_extras/nodes_wan.py:18-67]() [comfy_extras/nodes_lt.py:63-128]()

```mermaid
flowchart TD
    Wan["Wan"] --> WanModel["comfy/ldm/wan/model.py"]
    WanModel --> WanAttention["WanSelfAttention"]
    Wan --> WanNode["WanImageToVideo"]

    LTX["LTX-Video"] --> LTXNode["EmptyLTXVLatentVideo"]
    LTX --> LTXImageNode["LTXVImgToVideo"]

    Hunyuan["Hunyuan Video"] --> HunyuanModel["comfy.ldm.hunyuan_video.model"]
    Hunyuan --> HunyuanVAE["comfy.ldm.hunyuan_video.vae"]

    Mochi["Mochi / Genmo"] --> GenmoModel["comfy.ldm.genmo.joint_model"]
    Kandinsky5["Kandinsky 5"] --> KandinskyModel["comfy.ldm.kandinsky5.model"]
```

Sources: [comfy/model_base.py:36-54]() [comfy/model_base.py:70-73]() [comfy/sd.py:12-27]() [comfy/sd.py:74-77]() [comfy_extras/nodes_wan.py:18-67]() [comfy_extras/nodes_lt.py:63-128]()

### Diagram 2: Video node operations mapped to code entities

This diagram maps the video-specific operations shown in the excerpts to their functions and modules. The causal VAE branch is an integration point only; its implementation is not present in the supplied excerpts. [comfy_extras/nodes_wan.py:43-67]() [comfy_extras/nodes_lt.py:81-128]() [comfy/sd.py:12-27]() [comfy/ldm/wan/model.py:62-104]()

```mermaid
flowchart LR
    VideoAttention["Wan attention"] --> WanForward["WanSelfAttention.forward"]
    WanForward --> OptimizedAttention["optimized_attention"]

    WanI2V["Wan image-to-video"] --> WanExecute["WanImageToVideo.execute"]
    WanExecute --> WanEncode["vae.encode"]
    WanExecute --> WanConditioning["conditioning_set_values"]

    LTXLatent["LTX latent allocation"] --> EmptyExecute["EmptyLTXVLatentVideo.execute"]
    LTXImage["LTX image-to-video"] --> LTXExecute["LTXVImgToVideo.execute"]
    LTXExecute --> LTXEncode["vae.encode"]
    LTXExecute --> LTXMask["noise_mask"]

    CausalVAEImport["LTX causal VAE integration"] --> CausalModule["comfy.ldm.lightricks.vae.causal_video_autoencoder"]
```

Sources: [comfy/ldm/wan/model.py:62-104]() [comfy_extras/nodes_wan.py:43-67]() [comfy_extras/nodes_lt.py:81-128]() [comfy/sd.py:12-27]()

---

# Page: 3D and Specialized Models

# 3D and Specialized Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/background_removal/birefnet.json](comfy/background_removal/birefnet.json)
- [comfy/background_removal/birefnet.py](comfy/background_removal/birefnet.py)
- [comfy/image_encoders/dino3.py](comfy/image_encoders/dino3.py)
- [comfy/ldm/ace/lyric_encoder.py](comfy/ldm/ace/lyric_encoder.py)
- [comfy/ldm/ace/vae/autoencoder_dc.py](comfy/ldm/ace/vae/autoencoder_dc.py)
- [comfy/ldm/ace/vae/music_vocoder.py](comfy/ldm/ace/vae/music_vocoder.py)
- [comfy/ldm/audio/autoencoder.py](comfy/ldm/audio/autoencoder.py)
- [comfy/ldm/audio/dit.py](comfy/ldm/audio/dit.py)
- [comfy/ldm/audio/embedders.py](comfy/ldm/audio/embedders.py)
- [comfy/ldm/audio/vae_sa3.py](comfy/ldm/audio/vae_sa3.py)
- [comfy/ldm/cosmos/blocks.py](comfy/ldm/cosmos/blocks.py)
- [comfy/ldm/cosmos/cosmos_tokenizer/layers3d.py](comfy/ldm/cosmos/cosmos_tokenizer/layers3d.py)
- [comfy/ldm/cosmos/cosmos_tokenizer/patching.py](comfy/ldm/cosmos/cosmos_tokenizer/patching.py)
- [comfy/ldm/cosmos/cosmos_tokenizer/utils.py](comfy/ldm/cosmos/cosmos_tokenizer/utils.py)
- [comfy/ldm/cosmos/model.py](comfy/ldm/cosmos/model.py)
- [comfy/ldm/cosmos/position_embedding.py](comfy/ldm/cosmos/position_embedding.py)
- [comfy/ldm/cosmos/vae.py](comfy/ldm/cosmos/vae.py)
- [comfy/ldm/hunyuan3d/vae.py](comfy/ldm/hunyuan3d/vae.py)
- [comfy/ldm/moge/geometry.py](comfy/ldm/moge/geometry.py)
- [comfy/ldm/moge/model.py](comfy/ldm/moge/model.py)
- [comfy/ldm/moge/modules.py](comfy/ldm/moge/modules.py)
- [comfy/ldm/moge/panorama.py](comfy/ldm/moge/panorama.py)
- [comfy/ldm/pixart/blocks.py](comfy/ldm/pixart/blocks.py)
- [comfy/ldm/pixart/pixartms.py](comfy/ldm/pixart/pixartms.py)
- [comfy/ldm/sam3/detector.py](comfy/ldm/sam3/detector.py)
- [comfy/ldm/sam3/sam.py](comfy/ldm/sam3/sam.py)
- [comfy/ldm/sam3/tracker.py](comfy/ldm/sam3/tracker.py)
- [comfy/ldm/trellis2/flexgemm.py](comfy/ldm/trellis2/flexgemm.py)
- [comfy/ldm/triposplat/gaussian.py](comfy/ldm/triposplat/gaussian.py)
- [comfy/ldm/triposplat/model.py](comfy/ldm/triposplat/model.py)
- [comfy/ldm/triposplat/preview.py](comfy/ldm/triposplat/preview.py)
- [comfy/ldm/triposplat/vae.py](comfy/ldm/triposplat/vae.py)
- [comfy/text_encoders/cosmos.py](comfy/text_encoders/cosmos.py)
- [comfy/text_encoders/genmo.py](comfy/text_encoders/genmo.py)
- [comfy/text_encoders/pixart_t5.py](comfy/text_encoders/pixart_t5.py)
- [comfy/text_encoders/sa3.py](comfy/text_encoders/sa3.py)
- [comfy/text_encoders/sam3_clip.py](comfy/text_encoders/sam3_clip.py)
- [comfy/text_encoders/wan.py](comfy/text_encoders/wan.py)
- [comfy_api/latest/_ui.py](comfy_api/latest/_ui.py)
- [comfy_api/latest/_util/__init__.py](comfy_api/latest/_util/__init__.py)
- [comfy_api/latest/_util/geometry_types.py](comfy_api/latest/_util/geometry_types.py)
- [comfy_extras/nodes_bg_removal.py](comfy_extras/nodes_bg_removal.py)
- [comfy_extras/nodes_hunyuan3d.py](comfy_extras/nodes_hunyuan3d.py)
- [comfy_extras/nodes_load_3d.py](comfy_extras/nodes_load_3d.py)
- [comfy_extras/nodes_mediapipe.py](comfy_extras/nodes_mediapipe.py)
- [comfy_extras/nodes_moge.py](comfy_extras/nodes_moge.py)
- [comfy_extras/nodes_sam3.py](comfy_extras/nodes_sam3.py)
- [comfy_extras/nodes_save_3d.py](comfy_extras/nodes_save_3d.py)
- [comfy_extras/nodes_triposplat.py](comfy_extras/nodes_triposplat.py)
- [models/background_removal/put_background_removal_models_here](models/background_removal/put_background_removal_models_here)
- [models/detection/put_detection_models_here](models/detection/put_detection_models_here)
- [models/geometry_estimation/put_geometry_estimation_models_here](models/geometry_estimation/put_geometry_estimation_models_here)
- [tests-unit/comfy_api_test/preview_ui_3d_test.py](tests-unit/comfy_api_test/preview_ui_3d_test.py)

</details>



## Purpose and scope

This page describes specialized model and data paths represented in the supplied code excerpts: Hunyuan3D, TripoSplat, 3D asset handling, audio-model building blocks, Cosmos, PixArt, and MoGe. It also identifies code locations for other named architectures where only filenames—not implementation excerpts—are available. The visible excerpts do not establish detailed implementation behavior for every model named in the section scope; this page avoids inferring details that the supplied source does not show.

Sources: [comfy_extras/nodes_hunyuan3d.py:10-117](), [comfy_extras/nodes_triposplat.py:16-137](), [comfy_extras/nodes_load_3d.py:15-82](), [comfy/ldm/audio/dit.py:25-95](), [comfy/ldm/cosmos/model.py:16-89](), [comfy/ldm/pixart/blocks.py:19-80](), [comfy_extras/nodes_moge.py:19-81]()

## Audio Generation Models

### Audio transformer building blocks

The supplied audio transformer excerpt defines reusable neural-network components rather than a complete Stable Audio, ACE-Step, or Yue2 workflow. `FourierFeatures` projects inputs through a learned weight matrix and concatenates sine and cosine features. `LayerNorm` and `RMSNorm` provide normalization layers, while `GLU` projects to two channel groups and gates one with the activation of the other. The file also defines absolute, sinusoidal, and rotary positional embedding implementations, including sequence-position handling. [comfy/ldm/audio/dit.py:25-95](), [comfy/ldm/audio/dit.py:96-195]()

The audio autoencoder excerpt includes a variational bottleneck: `VAEBottleneck.encode` splits its input into mean and scale, samples a latent through `vae_sample`, and can return the KL term as information. `OobleckEncoder` and its surrounding convolutional building blocks form part of an audio-oriented convolutional encoder/decoder implementation; the supplied excerpt shows residual units and encoder/decoder blocks, not a complete model configuration or ComfyUI node workflow. [comfy/ldm/audio/autoencoder.py:10-40](), [comfy/ldm/audio/autoencoder.py:99-174](), [comfy/ldm/audio/autoencoder.py:176-183]()

The supplied files do not include the Stable Audio, ACE-Step, or Yue2 node implementations or their model-specific data flow. The shared audio components above should therefore not be read as proof that each named model uses every component in the same way.

Sources: [comfy/ldm/audio/dit.py:25-95](), [comfy/ldm/audio/dit.py:96-195](), [comfy/ldm/audio/autoencoder.py:10-40](), [comfy/ldm/audio/autoencoder.py:99-183]()

## 3D Generation and Asset Handling

### Hunyuan3D v2 pipeline

`EmptyLatentHunyuan3Dv2` creates a zero-filled latent tensor with shape `[batch_size, 64, resolution]` on ComfyUI’s intermediate device and tags it with `"hunyuan3dv2"`. Its schema exposes `resolution` and `batch_size` inputs and returns a latent output. [comfy_extras/nodes_hunyuan3d.py:10-31]()

`Hunyuan3Dv2Conditioning` takes a `ClipVisionOutput`, uses its `last_hidden_state` as positive conditioning, and creates negative conditioning with a zero tensor of the same shape. `Hunyuan3Dv2ConditioningMultiView` accepts optional front, left, back, and right vision outputs. For each supplied view, it adds a view-indexed 1D sinusoidal positional embedding, concatenates the resulting sequences along the token dimension, and constructs zero-valued negative conditioning. [comfy_extras/nodes_hunyuan3d.py:34-56](), [comfy_extras/nodes_hunyuan3d.py:59-93]()

`VAEDecodeHunyuan3D` passes the latent samples to `vae.decode`, supplying `num_chunks` and `octree_resolution` through `vae_options`, and wraps the result as `Types.VOXEL`. The visible `voxel_to_mesh` implementation begins by moving voxel values to the selected device, thresholding them, padding the resulting occupancy grid, and checking neighboring voxels to identify exposed faces. [comfy_extras/nodes_hunyuan3d.py:96-119](), [comfy_extras/nodes_hunyuan3d.py:122-197]()

#### Hunyuan3D node-to-code data flow

```mermaid
flowchart LR
    ClipVisionOutput["ClipVisionOutput.last_hidden_state"] --> H3DConditioning["Hunyuan3Dv2Conditioning.execute"]
    MultiViewOutputs["front / left / back / right ClipVisionOutput"] --> MultiViewConditioning["Hunyuan3Dv2ConditioningMultiView.execute"]
    MultiViewConditioning --> PositionalEmbed["get_1d_sincos_pos_embed_from_grid_torch"]
    H3DConditioning --> Conditioning["positive and negative Conditioning"]
    PositionalEmbed --> Conditioning
    EmptyLatent["EmptyLatentHunyuan3Dv2.execute"] --> Samples["samples / type=hunyuan3dv2"]
    Conditioning --> Sampler["Downstream model and sampling workflow"]
    Samples --> Sampler
    Sampler --> Decode["VAEDecodeHunyuan3D.execute"]
    Decode --> Voxel["Types.VOXEL"]
    Voxel --> Mesh["voxel_to_mesh"]
```

Sources: [comfy_extras/nodes_hunyuan3d.py:10-31](), [comfy_extras/nodes_hunyuan3d.py:34-93](), [comfy_extras/nodes_hunyuan3d.py:96-197]()

### TripoSplat

`TripoSplatPreprocessImage` prepares image-and-mask inputs for the TripoSplat conditioning path. `_preprocess` combines RGB and alpha, resizes the image, optionally erodes the alpha matte, computes the foreground bounds, crops a square region with padding where necessary, resizes the crop, and composites RGB over black using the alpha channel. An empty foreground mask raises a `ValueError`. The node also aligns requested size to a multiple of 16 and adjusts the mask batch and spatial dimensions to match the image. [comfy_extras/nodes_triposplat.py:25-59](), [comfy_extras/nodes_triposplat.py:62-89]()

`TripoSplatConditioning` loads the vision model onto the GPU, applies ImageNet mean and standard-deviation normalization, runs the vision model, and layer-normalizes its output features. It separately encodes the image with the supplied VAE and stores those latents under `reference_latents` in positive conditioning; negative conditioning uses zeros for both features and reference latents. The node creates a nested latent target containing a zero tensor shaped `[batch, 8192, 16]` and a camera tensor shaped `[batch, 1, 5]`. [comfy_extras/nodes_triposplat.py:92-137]()

#### TripoSplat conditioning data flow

```mermaid
flowchart LR
    Image["image"] --> Preprocess["TripoSplatPreprocessImage.execute"]
    Mask["mask"] --> Preprocess
    Preprocess --> PreparedImage["prepared image tensor"]
    PreparedImage --> VisionNormalize["ImageNet normalization"]
    VisionNormalize --> VisionModel["clip_vision.model"]
    VisionModel --> Feature["layer-normalized feature1"]
    PreparedImage --> VAEEncode["vae.encode"]
    VAEEncode --> ReferenceLatent["reference_latents"]
    Feature --> Conditioning["positive / negative Conditioning"]
    ReferenceLatent --> Conditioning
    Feature --> InitialTarget["NestedTensor latent_seq plus camera"]
    InitialTarget --> SampleTarget["samples"]
```

Sources: [comfy_extras/nodes_triposplat.py:25-59](), [comfy_extras/nodes_triposplat.py:62-89](), [comfy_extras/nodes_triposplat.py:92-137]()

### 3D asset loading, preview, and mesh batching

`Load3D.define_schema` creates or uses the `input/3d` directory and discovers supported files recursively. The shown extensions include common mesh formats (`.gltf`, `.glb`, `.obj`, `.fbx`, `.stl`) and point-cloud or splat formats (`.spz`, `.splat`, `.ply`, `.ksplat`). Its schema exposes the selected file, image, width, and height, and returns image, mask, mesh-path, normal, camera, recording-video, model, and model-info outputs. [comfy_extras/nodes_load_3d.py:15-52]()

`Load3D.validate_inputs` accepts an empty or `"none"` selection, otherwise checks that the annotated path exists. `Load3D.execute` loads the image, mask, and normal through `nodes.LoadImage`, optionally constructs a `VideoFromFile` for a recording, and wraps a selected model path in `Types.File3D`. [comfy_extras/nodes_load_3d.py:54-84]()

`Preview3D` is marked deprecated in favor of `Preview3DAdvanced`. The advanced preview schema accepts a 3D file, optional model metadata and camera information, viewport state, and dimensions; the shown excerpt establishes its interface but not the complete execution behavior. [comfy_extras/nodes_load_3d.py:87-164]()

`pack_variable_mesh_batch` pads per-item vertex and face arrays to the largest vertex and face counts in the batch. It stores original per-item counts in `vertex_counts` and `face_counts`, and similarly pads optional per-vertex colors, UVs, normals, and tangents. `get_mesh_batch_item` uses those counts to slice padded tensors back to an individual item. The GLB writer interface accepts geometry and optional material attributes, including UVs, colors, textures, normals, tangents, and material settings. [comfy_extras/nodes_save_3d.py:23-107](), [comfy_extras/nodes_save_3d.py:109-138]()

#### 3D assets: code entities and outputs

```mermaid
flowchart LR
    InputFolder["folder_paths.get_input_directory / 3d"] --> Load3D["Load3D.define_schema"]
    Load3D --> Validate["Load3D.validate_inputs"]
    Validate --> Execute["Load3D.execute"]
    Execute --> File3D["Types.File3D"]
    Execute --> ImageMask["image / mask / normal"]
    Execute --> CameraInfo["camera_info / model_3d_info"]
    File3D --> Preview["Preview3DAdvanced"]
    MeshBatch["vertices / faces / optional attributes"] --> Pack["pack_variable_mesh_batch"]
    Pack --> MeshType["Types.MESH with vertex_counts / face_counts"]
    MeshType --> Slice["get_mesh_batch_item"]
    Slice --> GLB["save_glb"]
```

Sources: [comfy_extras/nodes_load_3d.py:15-82](), [comfy_extras/nodes_load_3d.py:132-164](), [comfy_extras/nodes_save_3d.py:23-107](), [comfy_extras/nodes_save_3d.py:109-138]()

## Vision and Geometry Models

### MoGe

`LoadMoGeModel` looks up the selected filename in the `geometry_estimation` model directory, loads the checkpoint with `safe_load=True`, and constructs a `MoGeModel`. The file defines custom I/O types named `MOGE_MODEL` and `MOGE_GEOMETRY`. Its documented geometry dictionary can contain points, depth, intrinsics, mask, normals, and the source image; the comments distinguish perspective-only intrinsics and v2-only normals. [comfy_extras/nodes_moge.py:19-30](), [comfy_extras/nodes_moge.py:64-81]()

`MoGePanoramaInference` accepts one panorama image and rejects batches larger than one. It obtains panorama camera parameters, loads the model onto the GPU, splits the image into perspective views, and prepares a multiscale merge schedule. The schema exposes resolution, split and merge resolution, inference batch size, and refinement-step controls. [comfy_extras/nodes_moge.py:84-113](), [comfy_extras/nodes_moge.py:115-148]()

The visible helpers include `_normals_from_points`, which estimates camera-space normals from finite neighboring points, and `_normalize_disparity`, which normalizes inverse depth using per-image percentile clipping. [comfy_extras/nodes_moge.py:32-61]()

Sources: [comfy_extras/nodes_moge.py:19-81](), [comfy_extras/nodes_moge.py:84-148](), [comfy_extras/nodes_moge.py:32-61]()

### SAM3, RT-DETR, and Depth Anything 3

The supplied materials identify implementation files for SAM3 (`comfy/ldm/sam3/detector.py`, `comfy/ldm/sam3/tracker.py`, and `comfy_extras/nodes_sam3.py`), RT-DETR (`models/detection/put_detection_models_here` is a model-directory marker), and Depth Anything 3 only by name in the requested scope; they do not include the relevant implementation excerpts or line numbers. Consequently, this page does not assert their node interfaces, architecture details, or execution behavior.

Sources: [comfy/ldm/sam3/detector.py:1-1](), [comfy/ldm/sam3/tracker.py:1-1](), [comfy_extras/nodes_sam3.py:1-1](), [models/detection/put_detection_models_here:1-1]()

## Specialized Transformer Architectures

### Cosmos

`comfy/ldm/cosmos/model.py` describes `GeneralDIT` as a general AdaLN-modulated, ViT-like DiT for video processing. Its constructor surface includes image dimensions, maximum frame count, spatial and temporal patch sizes, transformer block configuration, channel and head counts, cross-attention settings, positional-embedding configuration, and RoPE extrapolation ratios. The supported block names documented in the excerpt include cross-attention (`cross_attn` or `ca`), full attention, and MLP/feed-forward blocks. [comfy/ldm/cosmos/model.py:16-89](), [comfy/ldm/cosmos/model.py:91-129]()

The excerpt also imports `PatchEmbed`, `GeneralDITTransformerBlock`, timestep components, `FinalLayer`, `LearnablePosEmbAxis`, and `VideoRopePosition3DEmb`. This identifies the model components and position-embedding class used by `GeneralDIT`; it does not provide enough of the forward implementation to specify the full runtime data flow. [comfy/ldm/cosmos/model.py:32-42]()

### PixArt

`comfy/ldm/pixart/blocks.py` provides PixArt attention blocks that use ComfyUI’s attention abstraction. `MultiHeadCrossAttention` projects image tokens into queries and conditioning tokens into keys and values, wraps the projected tensors in `AttentionTensorContainer`, calls `optimized_attention` with a `ComfyAttention` preference, then applies an output projection and dropout. The shown implementation asserts that the attention mask is `None`. [comfy/ldm/pixart/blocks.py:25-80]()

`AttentionKVCompress` is documented as a multi-head attention block with key/value token compression and optional query/key normalization. Its `downsample_2d` method supports `uniform_every`, `ave`, `uniform`, and convolution-based sampling; the shown forward excerpt projects Q/K/V and applies optional normalization. [comfy/ldm/pixart/blocks.py:83-156]()

### HiDream, Lumina, and other named architectures

The supplied file list names HiDream-, Lumina-, RT-DETR-, SAM3-, and Depth Anything 3-related code, but does not include their implementation excerpts. The available evidence is therefore insufficient to document their classes, node interfaces, or data flow accurately. Their code locations should be consulted directly before adding implementation detail.

Sources: [comfy/ldm/cosmos/model.py:16-42](), [comfy/ldm/cosmos/model.py:48-89](), [comfy/ldm/cosmos/model.py:91-129](), [comfy/ldm/pixart/blocks.py:25-80](), [comfy/ldm/pixart/blocks.py:83-156]()

## Model names mapped to code entities

The diagram connects model and workflow terminology to entities present in the supplied excerpts. “Audio model components” refers only to the shared building blocks shown in the audio files, not to a claim that all named audio systems use those exact components.

```mermaid
flowchart LR
    Hunyuan3D["Hunyuan3D v2"] --> EmptyLatent["EmptyLatentHunyuan3Dv2"]
    Hunyuan3D --> ConditioningNode["Hunyuan3Dv2Conditioning"]
    Hunyuan3D --> MultiViewNode["Hunyuan3Dv2ConditioningMultiView"]
    Hunyuan3D --> DecodeNode["VAEDecodeHunyuan3D"]
    DecodeNode --> VoxelMesh["voxel_to_mesh"]

    TripoSplat["TripoSplat"] --> PreprocessNode["TripoSplatPreprocessImage"]
    TripoSplat --> ConditionNode["TripoSplatConditioning"]
    TripoSplat --> NestedTensor["comfy.nested_tensor.NestedTensor"]

    ThreeDAssets["3D asset workflows"] --> LoadNode["Load3D"]
    ThreeDAssets --> FileType["Types.File3D"]
    ThreeDAssets --> PackMesh["pack_variable_mesh_batch"]
    ThreeDAssets --> SaveGLB["save_glb"]

    MoGe["MoGe"] --> LoadMoGe["LoadMoGeModel"]
    MoGe --> Panorama["MoGePanoramaInference"]
    Panorama --> GeometryType["MOGE_GEOMETRY"]

    Audio["Audio model components"] --> AudioDiT["comfy/ldm/audio/dit.py"]
    Audio --> AudioVAE["comfy/ldm/audio/autoencoder.py"]

    Cosmos["Cosmos"] --> GeneralDIT["GeneralDIT"]
    Cosmos --> VideoRoPE["VideoRopePosition3DEmb"]

    PixArt["PixArt"] --> CrossAttention["MultiHeadCrossAttention"]
    PixArt --> KVCompress["AttentionKVCompress"]
    CrossAttention --> OptimizedAttention["optimized_attention"]
```

Sources: [comfy_extras/nodes_hunyuan3d.py:10-119](), [comfy_extras/nodes_triposplat.py:62-137](), [comfy_extras/nodes_load_3d.py:15-82](), [comfy_extras/nodes_save_3d.py:23-138](), [comfy_extras/nodes_moge.py:19-30](), [comfy_extras/nodes_moge.py:64-148](), [comfy/ldm/audio/dit.py:25-95](), [comfy/ldm/audio/autoencoder.py:10-40](), [comfy/ldm/cosmos/model.py:32-89](), [comfy/ldm/pixart/blocks.py:25-80](), [comfy/ldm/pixart/blocks.py:83-156]()

## References and coverage notes

The most directly documented code paths in the supplied excerpts are Hunyuan3D node conditioning and voxel decoding, TripoSplat preprocessing and conditioning, 3D asset input and mesh batching, MoGe loading and panorama inference, audio neural-network components, and Cosmos and PixArt model components. Other requested model families—including ACE-Step and Yue2-specific workflows, SAM3 execution, RT-DETR, Depth Anything 3, HiDream, Lumina, and cloud-provider integrations—are not described here beyond their supplied filenames because their implementation excerpts were not provided.

Sources: [comfy_extras/nodes_hunyuan3d.py:10-197](), [comfy_extras/nodes_triposplat.py:25-137](), [comfy_extras/nodes_load_3d.py:15-164](), [comfy_extras/nodes_save_3d.py:23-138](), [comfy_extras/nodes_moge.py:19-148](), [comfy/ldm/audio/dit.py:25-195](), [comfy/ldm/audio/autoencoder.py:10-183](), [comfy/ldm/cosmos/model.py:16-129](), [comfy/ldm/pixart/blocks.py:19-156]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/float.py](comfy/float.py)
- [comfy/lora.py](comfy/lora.py)
- [comfy/model_patcher.py](comfy/model_patcher.py)
- [comfy/ops.py](comfy/ops.py)
- [comfy/quant_ops.py](comfy/quant_ops.py)
- [comfy/utils.py](comfy/utils.py)
- [requirements.txt](requirements.txt)
- [tests-unit/comfy_quant/test_mixed_precision.py](tests-unit/comfy_quant/test_mixed_precision.py)

</details>



This parent page maps ComfyUI’s advanced feature areas and how they relate to model patching, weight adaptation, and quantized operations. It is an overview; follow the child-page links for implementation details.

Sources: [comfy/model_patcher.py:34-47](), [comfy/lora.py:19-24](), [comfy/quant_ops.py:1-20]()

## Feature Categories Overview

| Category | Focus | Code landmarks |
|---|---|---|
| LoRA and Weight Adapters | Apply adapter-based weight changes | `load_lora`, `weight_adapter.adapters` [comfy/lora.py:41-62]() |
| ControlNet and Spatial Control | Explore spatial guidance workflows | See [ControlNet and Spatial Control](#5.2) for details. |
| Mixed Precision and Quantization | Represent and use quantized weights | `QuantizedTensor`, quantization layouts [comfy/quant_ops.py:7-20](), [comfy/quant_ops.py:90-122]() |
| Hooks and Dynamic Modifications | Extend model behavior and patching | `comfy.hooks`, `PatcherInjection`, `WrappersMP` [comfy/model_patcher.py:34-47]() |
| Conditioning Techniques | Manipulate conditioning and guidance | See [Conditioning Techniques](#5.5) for details. |
| Image and Video Processing | Explore image, video, and related processing workflows | See [Image and Video Processing](#5.6) for details. |

Sources: [comfy/lora.py:19-62](), [comfy/model_patcher.py:34-47](), [comfy/quant_ops.py:7-20]()

## System Integration and Flow

The code landmarks available here show several distinct extension points: `load_lora` resolves adapter data into patches, `ModelPatcher` exposes model-option patch helpers and imports hook and patcher-extension components, and `comfy.quant_ops` provides quantized tensor and layout support. The child pages cover these topics alongside spatial control, conditioning, and image/video processing. [comfy/lora.py:41-104](), [comfy/model_patcher.py:34-47](), [comfy/model_patcher.py:97-131](), [comfy/quant_ops.py:7-20]()

Sources: [comfy/lora.py:41-104](), [comfy/model_patcher.py:34-47](), [comfy/model_patcher.py:97-131](), [comfy/quant_ops.py:7-20]()

### Diagram: Natural Language Terms to Code Entities

```mermaid
graph LR
    subgraph "Natural Language Space"
        LoRA["LoRA and weight adapters"]
        Quant["Mixed precision and quantization"]
        Hooks["Hooks and dynamic modifications"]
        Control["ControlNet and spatial control"]
        Cond["Conditioning techniques"]
        Media["Image and video processing"]
    end

    subgraph "Code Entity Space"
        Load["load_lora"]
        Adapter["weight_adapter.adapters"]
        Patcher["ModelPatcher"]
        HookImport["comfy.hooks"]
        PatchTypes["PatcherInjection and WrappersMP"]
        QTensor["QuantizedTensor"]
        Layout["TensorCoreFP8Layout and TensorCoreNVFP4Layout"]
    end

    LoRA --> Load
    Load --> Adapter
    LoRA --> Patcher
    Hooks --> HookImport
    Hooks --> PatchTypes
    Quant --> QTensor
    Quant --> Layout
```

Sources: [comfy/lora.py:19-24](), [comfy/lora.py:41-62](), [comfy/model_patcher.py:34-47](), [comfy/quant_ops.py:7-20]()

### Diagram: Feature Areas and Model-Related Code

```mermaid
graph TD
    ModelPatcher["ModelPatcher"]
    ModelOptions["set_model_options_patch_replace"]
    PreCfg["set_model_options_pre_cfg_function"]
    PostCfg["set_model_options_post_cfg_function"]
    LoRA["load_lora"]
    Adapters["weight_adapter.adapters"]
    QuantizedTensor["QuantizedTensor"]
    FP8["TensorCoreFP8Layout"]
    NVFP4["TensorCoreNVFP4Layout"]
    Spatial["ControlNet and spatial control"]
    Processing["Image and video processing"]

    ModelPatcher --> ModelOptions
    ModelPatcher --> PreCfg
    ModelPatcher --> PostCfg
    LoRA --> Adapters
    ModelPatcher --> LoRA
    QuantizedTensor --> FP8
    QuantizedTensor --> NVFP4
    Spatial -.-> ModelPatcher
    Processing -.-> ModelPatcher
```

Sources: [comfy/model_patcher.py:97-131](), [comfy/lora.py:41-62](), [comfy/quant_ops.py:7-20]()

## LoRA and Weight Adapters

`load_lora` checks adapter keys and delegates recognition to classes in `weight_adapter.adapters`; it also handles several patch forms, including differences and direct weight setting. `ModelPatcher` imports `comfy.lora` and contains patching-related helpers. For details, see [LoRA and Weight Adapters](#5.1). [comfy/lora.py:19-24](), [comfy/lora.py:41-104](), [comfy/model_patcher.py:34-47]()

Sources: [comfy/lora.py:19-24](), [comfy/lora.py:41-104](), [comfy/model_patcher.py:34-47]()

## ControlNet and Spatial Control

This child page covers spatial control workflows, including ControlNet, hint processing, multi-ControlNet, T2I-Adapter, and model-specific variants. For details, see [ControlNet and Spatial Control](#5.2).

Sources: [comfy/model_patcher.py:34-47]()

## Mixed Precision and Quantization

`comfy.quant_ops` imports `QuantizedTensor` and quantization layout classes from `comfy_kitchen` when available, and defines quantization support for layouts including FP8, NVFP4, and MXFP8. `comfy.ops` also contains operation-level handling such as input casting and attention dispatch. For details, see [Mixed Precision and Quantization](#5.3). [comfy/quant_ops.py:7-20](), [comfy/quant_ops.py:90-147](), [comfy/ops.py:58-64](), [comfy/ops.py:122-125]()

Sources: [comfy/quant_ops.py:7-20](), [comfy/quant_ops.py:90-147](), [comfy/ops.py:58-64](), [comfy/ops.py:122-125]()

## Hooks and Dynamic Modifications

`ModelPatcher` imports `comfy.hooks` and patcher-extension types, and provides helpers for replacing transformer patches and adding pre- or post-CFG functions to model options. For details, see [Hooks and Dynamic Modifications](#5.4). [comfy/model_patcher.py:34-47](), [comfy/model_patcher.py:97-131]()

Sources: [comfy/model_patcher.py:34-47](), [comfy/model_patcher.py:97-131]()

## Conditioning Techniques

This child page covers conditioning manipulation, regional prompting, inpainting, and guidance techniques. These topics complement the model-adaptation and patching areas described above. For details, see [Conditioning Techniques](#5.5).

Sources: [comfy/model_patcher.py:118-128]()

## Image and Video Processing

This child page covers image and video operations, including post-processing, compositing, masks, upscaling, frame interpolation, and related utilities. For details, see [Image and Video Processing](#5.6).

Sources: [requirements.txt:23-25]()

---

---

# Page: LoRA and Weight Adapters

# LoRA and Weight Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/context_windows.py](comfy/context_windows.py)
- [comfy/ldm/chroma_radiance/layers.py](comfy/ldm/chroma_radiance/layers.py)
- [comfy/ldm/moss_image/model.py](comfy/ldm/moss_image/model.py)
- [comfy/lora_convert.py](comfy/lora_convert.py)
- [comfy/patcher_extension.py](comfy/patcher_extension.py)
- [comfy/sampler_helpers.py](comfy/sampler_helpers.py)
- [comfy/weight_adapter/__init__.py](comfy/weight_adapter/__init__.py)
- [comfy/weight_adapter/base.py](comfy/weight_adapter/base.py)
- [comfy/weight_adapter/boft.py](comfy/weight_adapter/boft.py)
- [comfy/weight_adapter/bypass.py](comfy/weight_adapter/bypass.py)
- [comfy/weight_adapter/glora.py](comfy/weight_adapter/glora.py)
- [comfy/weight_adapter/loha.py](comfy/weight_adapter/loha.py)
- [comfy/weight_adapter/lokr.py](comfy/weight_adapter/lokr.py)
- [comfy/weight_adapter/lora.py](comfy/weight_adapter/lora.py)
- [comfy/weight_adapter/oft.py](comfy/weight_adapter/oft.py)
- [comfy_extras/nodes_context_windows.py](comfy_extras/nodes_context_windows.py)
- [comfy_extras/nodes_dataset.py](comfy_extras/nodes_dataset.py)
- [comfy_extras/nodes_moss_image.py](comfy_extras/nodes_moss_image.py)
- [comfy_extras/nodes_train.py](comfy_extras/nodes_train.py)
- [tests-unit/comfy_extras_test/dataset_color_nodes_alpha_test.py](tests-unit/comfy_extras_test/dataset_color_nodes_alpha_test.py)
- [tests-unit/comfy_extras_test/nodes_dataset_test.py](tests-unit/comfy_extras_test/nodes_dataset_test.py)

</details>



## Purpose and Scope

This page describes ComfyUI’s weight-adapter interfaces and the implementation details visible in the supplied source excerpts. It covers LoRA weight and bypass calculations, adapter training interfaces, the adapter variants identified in the codebase, format-conversion dispatch, and the training sampler’s role. LoRA extraction is included as a scope item, but the extraction implementation was not among the supplied file contents, so its algorithm and node details cannot be verified here.

Sources: [comfy/weight_adapter/base.py:9-21](), [comfy/weight_adapter/lora.py:16-49](), [comfy_extras/nodes_train.py:135-171]()

## Adapter Architecture

### `WeightAdapterBase` and `WeightAdapterTrainBase`

`WeightAdapterBase` defines the inference-side adapter interface: `load`, `to_train`, `create_train`, `calculate_shape`, and `calculate_weight`. Its default bypass methods provide no additive contribution (`h` returns zeros) and leave the output unchanged (`g` is the identity). `bypass_forward` composes these methods around the original module forward pass: it evaluates the original forward, adds `h`, and applies `g`. [comfy/weight_adapter/base.py:9-69](), [comfy/weight_adapter/base.py:78-153]()

`WeightAdapterTrainBase` is a trainable `torch.nn.Module` base for adapters. It exposes a callable weight-modification interface and a bypass interface, and defines attributes the bypass system can use to describe linear or convolution layers, including convolution dimension, kernel size, channels, and convolution keyword arguments. [comfy/weight_adapter/base.py:156-199](), [comfy/weight_adapter/base.py:201-211]()

| Interface | Role |
|---|---|
| `WeightAdapterBase.load(...)` | Adapter-specific checkpoint loading interface. [comfy/weight_adapter/base.py:31-39]() |
| `WeightAdapterBase.calculate_weight(...)` | Adapter-specific weight calculation interface. [comfy/weight_adapter/base.py:58-69]() |
| `WeightAdapterBase.to_train()` | Convert a loaded adapter to a trainable adapter. [comfy/weight_adapter/base.py:41-43]() |
| `WeightAdapterBase.create_train(...)` | Create a trainable adapter from a base weight. [comfy/weight_adapter/base.py:44-50]() |
| `WeightAdapterBase.bypass_forward(...)` | Wrap an original forward using the `h` and `g` adapter hooks. [comfy/weight_adapter/base.py:121-153]() |
| `WeightAdapterTrainBase.__call__(w)` | Trainable adapter interface for producing a modified weight. [comfy/weight_adapter/base.py:186-199]() |

Sources: [comfy/weight_adapter/base.py:9-69](), [comfy/weight_adapter/base.py:78-153](), [comfy/weight_adapter/base.py:156-211]()

### Bypass Mode

Bypass mode applies an adapter around a layer’s existing forward function rather than requiring the adapter to modify the original weight tensor. The base implementation evaluates `org_forward(x, ...)`, calls `h(x, base_out)`, adds that contribution to `base_out`, and passes the result through `g`. The base-class documentation identifies additive adapters such as LoRA, LoHa, and LoKr as using identity `g`; OFT and BOFT instead use an output transformation with no additive component. [comfy/weight_adapter/base.py:13-21](), [comfy/weight_adapter/base.py:78-119](), [comfy/weight_adapter/base.py:121-153]()

This design is relevant to quantized models: the bypass methods do not receive the original weight as an argument, and the original forward function remains responsible for accessing the layer’s weights. [comfy/weight_adapter/base.py:71-88](), [comfy/weight_adapter/base.py:121-145]()

```mermaid
flowchart LR
    X["Input x"] --> F["org_forward(x)"]
    F --> B["base_out"]
    X --> H["h(x, base_out)"]
    B --> ADD["base_out + h_out"]
    H --> ADD
    ADD --> G["g(y)"]
    G --> Y["Adapter output"]
```

Sources: [comfy/weight_adapter/base.py:78-119](), [comfy/weight_adapter/base.py:121-153]()

### Adapter Names and Implementations

The supplied source inventory identifies adapter implementations for LoRA, LoHa, LoKr, OFT, GLoRA, and BOFT. The excerpts show the implementation details of LoRA and OFT, but do not include the contents of the LoHa, LoKr, GLoRA, or BOFT implementation files. Details of those variants beyond their role as adapter types in the base-class documentation are therefore not expanded here. [comfy/weight_adapter/base.py:9-21]()

| Adapter | File in source inventory | Details supported by supplied excerpts |
|---|---|---|
| `LoRAAdapter` | `comfy/weight_adapter/lora.py` | Loading, training conversion, low-rank weight calculation, and additive bypass implementation are shown. [comfy/weight_adapter/lora.py:16-49](), [comfy/weight_adapter/lora.py:51-121](), [comfy/weight_adapter/lora.py:127-155]() |
| `OFTAdapter` | `comfy/weight_adapter/oft.py` | Loading, training conversion, Cayley-transform weight calculation, and output transformation are shown. [comfy/weight_adapter/oft.py:14-58](), [comfy/weight_adapter/oft.py:79-130](), [comfy/weight_adapter/oft.py:137-186]() |
| LoHa | `comfy/weight_adapter/loha.py` | File is listed in the supplied inventory; implementation contents were not supplied. |
| LoKr | `comfy/weight_adapter/lokr.py` | File is listed in the supplied inventory; implementation contents were not supplied. |
| GLoRA | `comfy/weight_adapter/glora.py` | File is listed in the supplied inventory; implementation contents were not supplied. |
| BOFT | `comfy/weight_adapter/boft.py` | File is listed in the supplied inventory; implementation contents were not supplied. |

Sources: [comfy/weight_adapter/base.py:9-21](), [comfy/weight_adapter/lora.py:16-49](), [comfy/weight_adapter/oft.py:14-58]()

## LoRA Loading and Application

### `LoRAAdapter` and `LoraDiff`

`LoRAAdapter` stores `loaded_keys` and the loaded weight tuple. Its `to_train()` method constructs a `LoraDiff` from those weights; `create_train()` creates a new `LoraDiff` for a base weight, initializing the up matrix with Kaiming uniform initialization and the down matrix to zero. [comfy/weight_adapter/lora.py:127-146]()

`LoraDiff` constructs up and down projection modules from the supplied matrices. It selects a linear layer when there is no middle tensor, or a convolution layer based on the middle tensor’s dimensionality when one is present. For the ordinary linear case, its callable weight calculation forms the product of the up and down weights, scales it by `alpha / rank`, adds it to the base weight, reshapes the result to the base weight’s shape, and returns it in the original dtype. [comfy/weight_adapter/lora.py:16-49]()

For bypass execution, `LoraDiff.h(...)` computes the down projection followed by the up projection, then multiplies by `(alpha / rank) * multiplier`. It has separate functional-convolution and linear paths; the convolution path can reshape 2D adapter weights to convolutional form and can include a middle projection. [comfy/weight_adapter/lora.py:51-121]()

### Checkpoint Key Recognition

`LoRAAdapter.load(...)` searches for alternative key layouts, including standard `.lora_up.weight` / `.lora_down.weight`, Diffusers-style names, and other named formats. The loader excerpt shows it selecting the matching up-weight key and associated down and optional middle-weight keys; the provided contents stop before the full loading implementation ends. [comfy/weight_adapter/lora.py:147-179]()

### LoRA Weight and Bypass Data Flow

The weight-modification path builds a delta from the adapter matrices and adds it to the supplied base weight. The bypass path instead computes the adapter contribution from the input and adds it to the base layer output through the shared `h`/`g` interface. [comfy/weight_adapter/lora.py:39-49](), [comfy/weight_adapter/lora.py:51-121](), [comfy/weight_adapter/base.py:121-153]()

```mermaid
flowchart TD
    CKPT["LoRA checkpoint tensors"] --> LOAD["LoRAAdapter.load"]
    LOAD --> ADAPTER["LoRAAdapter weights and loaded_keys"]
    ADAPTER --> TRAIN["LoRAAdapter.to_train"]
    TRAIN --> DIFF["LoraDiff"]
    W["Base weight w"] --> CALC["LoraDiff weight calculation"]
    DIFF --> CALC
    CALC --> WP["Modified weight"]
    X["Input x"] --> DOWN["lora_down"]
    DOWN --> UP["lora_up"]
    UP --> SCALE["alpha / rank and multiplier"]
    SCALE --> H["LoraDiff.h"]
    F["Original layer forward"] --> BASE["base_out"]
    H --> ADD["base_out + adapter contribution"]
    BASE --> ADD
```

Sources: [comfy/weight_adapter/lora.py:16-49](), [comfy/weight_adapter/lora.py:51-121](), [comfy/weight_adapter/lora.py:127-179](), [comfy/weight_adapter/base.py:121-153]()

## OFT

`OFTAdapter.load(...)` looks for an `.oft_blocks` tensor and optionally a `.rescale` tensor. It accepts the blocks only when they are three-dimensional, records accepted keys in `loaded_keys`, and stores the tensors with `alpha` and `dora_scale`. `create_train()` uses `factorization` to determine block dimensions and initializes the OFT blocks to zero. [comfy/weight_adapter/oft.py:137-186](), [comfy/weight_adapter/oft.py:144-155]()

`OFTDiff.__call__(w)` constructs a skew-symmetric matrix from the trainable blocks and applies the Cayley transform, optionally constraining the matrix norm. It reshapes the weight into blocks, applies the resulting block rotations, optionally rescales, and restores the original dtype. In bypass mode, `h` returns zeros and `g` applies the block rotation to the layer output, with the adapter multiplier interpolating between the rotation and the identity transform. [comfy/weight_adapter/oft.py:31-58](), [comfy/weight_adapter/oft.py:79-130]()

Sources: [comfy/weight_adapter/oft.py:14-58](), [comfy/weight_adapter/oft.py:79-130](), [comfy/weight_adapter/oft.py:137-186]()

## Conversion Utilities

`comfy/lora_convert.py` contains format-specific state-dictionary converters and a `convert_lora(sd)` dispatcher. The dispatcher checks tensor-key patterns to route BFL Flux control LoRAs, MOSS-Image control LoRAs, Wan Fun LoRAs, and USO LoRAs to their respective converters; unmatched dictionaries are returned unchanged. [comfy/lora_convert.py:5-12](), [comfy/lora_convert.py:15-33](), [comfy/lora_convert.py:36-57]()

| Function | Conversion behavior |
|---|---|
| `convert_lora_bfl_control` | Renames keys into a `diffusion_model.` namespace and adds a reshape tensor based on the `img_in` LoRA tensors. [comfy/lora_convert.py:5-12]() |
| `convert_lora_wan_fun` | Replaces a state-dictionary prefix using `state_dict_prefix_replace`. [comfy/lora_convert.py:15-16]() |
| `convert_uso_lora` | Converts down/up and attention projection naming patterns into internal key names under `diffusion_model.`. [comfy/lora_convert.py:18-33]() |
| `convert_moss_control_lora` | Adds the `diffusion_model.` prefix and maps the video embedder weight and bias to `set_weight` keys. [comfy/lora_convert.py:36-45]() |
| `convert_lora` | Dispatches by identifying key patterns, otherwise returns the original state dictionary. [comfy/lora_convert.py:48-57]() |

### Conversion Dispatch: Natural Language to Code Entities

```mermaid
flowchart TD
    SD["Incoming LoRA state dictionary"] --> DISPATCH["convert_lora(sd)"]
    DISPATCH --> BFL["convert_lora_bfl_control"]
    DISPATCH --> MOSS["convert_moss_control_lora"]
    DISPATCH --> WAN["convert_lora_wan_fun"]
    DISPATCH --> USO["convert_uso_lora"]
    DISPATCH --> SAME["Return sd unchanged"]
    BFL --> BFLKEY["diffusion_model key mapping"]
    MOSS --> MOSSKEY["video_embedder set_weight mapping"]
    WAN --> WANKEY["state_dict_prefix_replace"]
    USO --> USOKEY["attention and up/down key mapping"]
```

Sources: [comfy/lora_convert.py:5-57]()

## Training Integration

### Training Nodes and Sampling

`TrainGuider` extends `Guider_Basic` and overrides `outer_sample`. It prepares sampling through `comfy.sampler_helpers.prepare_sampling`, with loading or offloading controlled by its `offloading` option, prepares a denoise mask when supplied, moves noise, latent, and sigmas to the model’s load device, and invokes `inner_sample` between the patcher’s `pre_run()` and `cleanup()` calls. It then cleans up sampling models and returns the output. [comfy_extras/nodes_train.py:29-95]()

`TrainSampler` stores the loss function, optimizer, batching and gradient-accumulation settings, training dtype, optional dataset or bucket latents, and an optional gradient scaler. When bucket latents are supplied, `_init_bucket_data` builds cumulative offsets, records the total image count, and creates bucket weights proportional to bucket sizes. [comfy_extras/nodes_train.py:135-182]()

The supplied excerpt also shows `TrainSampler.fwd_bwd` beginning by applying the model’s noise-scaling function to construct `xt` and `x0`; subsequent training-step behavior is not included in the supplied lines. [comfy_extras/nodes_train.py:184-205]()

### Training Data Flow: Natural Language to Code Entities

```mermaid
flowchart LR
    MODEL["model_patcher"] --> PREPARE["TrainGuider.outer_sample"]
    CONDS["conds"] --> PREPARE
    NOISE["noise and latent_image"] --> PREPARE
    PREPARE --> SAMPLE["inner_sample"]
    SAMPLE --> CLEANUP["cleanup_models"]
    DATA["real_dataset or bucket_latents"] --> TS["TrainSampler"]
    TS --> FWD["TrainSampler.fwd_bwd"]
    OPT["optimizer and loss_fn"] --> TS
```

Sources: [comfy_extras/nodes_train.py:29-95](), [comfy_extras/nodes_train.py:135-205]()

## LoRA Extraction

LoRA extraction is within this page’s scope, but the supplied file contents do not include the extraction node or its implementation. The extraction procedure, supported inputs, output format, and save behavior therefore cannot be documented reliably from the available source excerpts.

Sources: No supplied source excerpt for the LoRA extraction implementation.

## Implementation Boundaries

The supplied excerpts establish the adapter base interfaces, LoRA and OFT behavior, selected conversion paths, and the beginning of the training sampler implementation. They do not show the adapter registry and loader orchestration, the full `LoRAAdapter.load` implementation, the internals of LoHa, LoKr, GLoRA, or BOFT, bypass injection management, or LoRA extraction. Those implementation details are intentionally not inferred here.

Sources: [comfy/weight_adapter/base.py:9-69](), [comfy/weight_adapter/lora.py:147-179](), [comfy/weight_adapter/oft.py:137-186](), [comfy/lora_convert.py:48-57](), [comfy_extras/nodes_train.py:184-205]()

---

# Page: ControlNet and Spatial Control

# ControlNet and Spatial Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/cldm/cldm.py](comfy/cldm/cldm.py)
- [comfy/cldm/control_types.py](comfy/cldm/control_types.py)
- [comfy/cldm/dit_embedder.py](comfy/cldm/dit_embedder.py)
- [comfy/cldm/mmdit.py](comfy/cldm/mmdit.py)
- [comfy/controlnet.py](comfy/controlnet.py)
- [comfy/ldm/cascade/common.py](comfy/ldm/cascade/common.py)
- [comfy/ldm/cascade/controlnet.py](comfy/ldm/cascade/controlnet.py)
- [comfy/ldm/cascade/stage_b.py](comfy/ldm/cascade/stage_b.py)
- [comfy/ldm/cascade/stage_c.py](comfy/ldm/cascade/stage_c.py)
- [comfy/ldm/flux/controlnet.py](comfy/ldm/flux/controlnet.py)
- [comfy/ldm/models/autoencoder.py](comfy/ldm/models/autoencoder.py)
- [comfy/ldm/modules/attention.py](comfy/ldm/modules/attention.py)
- [comfy/ldm/modules/diffusionmodules/model.py](comfy/ldm/modules/diffusionmodules/model.py)
- [comfy/ldm/modules/diffusionmodules/openaimodel.py](comfy/ldm/modules/diffusionmodules/openaimodel.py)
- [comfy/ldm/modules/diffusionmodules/util.py](comfy/ldm/modules/diffusionmodules/util.py)
- [comfy/ldm/modules/sub_quadratic_attention.py](comfy/ldm/modules/sub_quadratic_attention.py)
- [comfy/ldm/modules/temporal_ae.py](comfy/ldm/modules/temporal_ae.py)
- [comfy/t2i_adapter/adapter.py](comfy/t2i_adapter/adapter.py)
- [comfy_extras/nodes_controlnet.py](comfy_extras/nodes_controlnet.py)
- [comfy_extras/nodes_sd3.py](comfy_extras/nodes_sd3.py)
- [comfy_extras/nodes_slg.py](comfy_extras/nodes_slg.py)
- [models/text_encoders/put_text_encoder_files_here](models/text_encoders/put_text_encoder_files_here)

</details>



## Purpose and Scope

This page explains how ComfyUI represents and applies spatial-control inputs: the shared `ControlBase` state, hint and mask handling, chaining multiple controls, T2I-Adapter feature extraction, Union ControlNet type selection, and the model-specific Flux implementation. It focuses on code entities visible in the supplied source excerpts; it does not infer behavior from files whose implementations were not included. [comfy/controlnet.py:48-180]()

Sources: [comfy/controlnet.py:48-180](), [comfy/t2i_adapter/adapter.py:103-162](), [comfy/ldm/flux/controlnet.py:52-159](), [comfy_extras/nodes_controlnet.py:7-35]()

## System Overview

A spatial-control workflow connects a control model and an image hint to conditioning. The apply operation stores the hint, strength, and sampling-percentage range on a control object; the object can also retain a previous control, VAE reference, and extra concatenated inputs. The supplied excerpts show the application path and shared state, but not the later sampler call that consumes the control object. [comfy/controlnet.py:81-124](), [comfy_extras/nodes_sd3.py:112-164]()

**Diagram: Natural-language workflow terms mapped to ControlNet code entities**

```mermaid
flowchart LR
    User["Control image and strength"]
    Apply["ControlNetApplySD3.execute"]
    Hint["ControlBase.set_cond_hint"]
    Chain["ControlBase.set_previous_controlnet"]
    Conditioning["conditioning entry: d['control']"]
    Run["ControlBase.pre_run"]
    Range["timestep_percent_range to timestep_range"]

    User --> Apply
    Apply --> Hint
    Apply --> Chain
    Hint --> Conditioning
    Chain --> Conditioning
    Conditioning --> Run
    Run --> Range
```

Sources: [comfy_extras/nodes_sd3.py:112-164](), [comfy/controlnet.py:81-124]()

## Core Data Structures

### `ControlBase`

`ControlBase` is the shared state and lifecycle interface for control objects in the provided excerpt. Its fields include the original and processed hint slots (`cond_hint_original`, `cond_hint`), scalar `strength`, percent and timestep ranges, optional `vae` and `latent_format`, mask/concatenation state, a `previous_controlnet` link, extra conditioning and hooks, and per-device clones. The excerpt defines these fields; it does not show all subclass implementations that populate or consume them. [comfy/controlnet.py:81-103]()

| Field or method | Role visible in the implementation |
|---|---|
| `cond_hint_original` | Stores the hint passed to `set_cond_hint`. [comfy/controlnet.py:81-85](), [comfy/controlnet.py:104-115]() |
| `cond_hint` | Holds a processed-hint slot; `cleanup()` clears it. [comfy/controlnet.py:81-84](), [comfy/controlnet.py:126-134]() |
| `strength` | Stores the control strength supplied to `set_cond_hint`. [comfy/controlnet.py:81-86](), [comfy/controlnet.py:104-115]() |
| `timestep_percent_range` | Stores the percentage interval passed to `set_cond_hint`. [comfy/controlnet.py:85-87](), [comfy/controlnet.py:104-108]() |
| `timestep_range` | Is assigned in `pre_run()` by converting both endpoints through `percent_to_timestep_function`. [comfy/controlnet.py:117-120]() |
| `vae`, `latent_format` | Support cases where a control requires a VAE/latent format; `set_cond_hint()` warns if such a control receives no VAE. [comfy/controlnet.py:87-88](), [comfy/controlnet.py:104-112]() |
| `concat_mask`, `extra_concat_orig` | Track whether mask concatenation is enabled and the extra tensors supplied or defaulted during hint setup. [comfy/controlnet.py:96-99](), [comfy/controlnet.py:104-115]() |
| `previous_controlnet` | Links to a prior control object; lifecycle and model lookup recurse through this link. [comfy/controlnet.py:94-95](), [comfy/controlnet.py:117-142]() |
| `multigpu_clones` | Maps devices to control clones; `get_instance_for_device()` looks up a clone or falls back to the current object. [comfy/controlnet.py:102-103](), [comfy/controlnet.py:149-159]() |

`set_cond_hint()` stores the original hint and configuration, copies the extra-concatenation list, and, when `concat_mask` is true and no extra tensor was provided, inserts a scalar-one tensor. It returns the control object to support chained setup. [comfy/controlnet.py:104-115]()

`pre_run()` converts the configured percentage endpoints to model timesteps, then calls `pre_run()` on `previous_controlnet` if present. `cleanup()` recursively cleans the chain and device clones, then clears temporary hint, concatenation, and timestep state. [comfy/controlnet.py:117-134]()

Sources: [comfy/controlnet.py:81-159]()

### Hint Broadcasting and Strength Types

`broadcast_image_to(tensor, target_batch_size, batched_number)` returns a single-item batch unchanged; otherwise it selects or repeats entries to construct a batch compatible with the requested target and number of batched groups. `StrengthType` declares `CONSTANT` and `LINEAR_UP`; the supplied excerpt does not show where the selected type is applied during sampling. [comfy/controlnet.py:48-67]()

Sources: [comfy/controlnet.py:48-68]()

## Applying Control and Chaining Controls

`ControlNetApplySD3.execute()` is an example node-side application path. A zero strength returns the original positive and negative conditioning unchanged. Otherwise, it moves the image’s last dimension to channel position, then processes positive and negative conditioning entries. For each entry it copies the conditioning metadata, obtains or creates a control object, stores that object under `d['control']`, and sets `control_apply_to_uncond` to `False`. [comfy_extras/nodes_sd3.py:136-164]()

The node uses a local `cnets` dictionary keyed by the prior control object. When the same prior control appears again, it reuses the corresponding newly constructed control object. Otherwise, it copies the supplied control model, calls `set_cond_hint()` with the image, strength, percentage range, and VAE, then links the prior control with `set_previous_controlnet()`. This is how the shown node preserves an existing control chain while adding a control. [comfy_extras/nodes_sd3.py:144-160]()

`ControlBase.get_models()` collects models from device clones and recursively from `previous_controlnet`. `get_models_only_self()` uses `ControlIsolation` to temporarily clear the previous link during lookup, then restores it when the context exits. [comfy/controlnet.py:69-79](), [comfy/controlnet.py:136-151]()

**Diagram: Application, hint setup, and multi-ControlNet chain**

```mermaid
flowchart TD
    Inputs["positive, negative, control_net, image"]
    Execute["ControlNetApplySD3.execute"]
    Zero{"strength == 0"}
    Return["Return original conditioning"]
    Copy["control_net.copy"]
    Hint["set_cond_hint(control_hint, strength, range, vae)"]
    Previous["set_previous_controlnet(prev_cnet)"]
    Metadata["conditioning metadata: d['control']"]
    Models["ControlBase.get_models"]
    Recurse["previous_controlnet.get_models"]

    Inputs --> Execute
    Execute --> Zero
    Zero -->|"yes"| Return
    Zero -->|"no"| Copy
    Copy --> Hint
    Hint --> Previous
    Previous --> Metadata
    Metadata --> Models
    Models --> Recurse
```

Sources: [comfy_extras/nodes_sd3.py:136-164](), [comfy/controlnet.py:69-79](), [comfy/controlnet.py:117-151]()

Sources: [comfy_extras/nodes_sd3.py:136-164](), [comfy/controlnet.py:69-79](), [comfy/controlnet.py:117-151]()

## Model-Specific Implementations

### Classic `comfy.cldm.cldm.ControlNet`

The classic implementation is defined in `comfy/cldm/cldm.py` as `ControlNet`. Its constructor requires spatial-transformer support and requires a context dimension when that support is enabled. It also configures model dimensions, timestep embedding, attention settings, and optional Union ControlNet mode count. [comfy/cldm/cldm.py:60-105](), [comfy/cldm/cldm.py:119-157]()

`ControlledUnetModel` is declared as a `UNetModel` subclass in the same file. The excerpt marks its implementation as residing in the LDM UNet, so this page does not infer its control-injection behavior from the empty subclass. [comfy/cldm/cldm.py:56-58]()

Sources: [comfy/cldm/cldm.py:19-32](), [comfy/cldm/cldm.py:56-105](), [comfy/cldm/cldm.py:119-157]()

### Flux `ControlNetFlux`

`ControlNetFlux` subclasses `Flux` and initializes it with `final_layer=False`. It creates control blocks corresponding to the Flux model’s double-block and single-block depths. In the standard configuration those are linear layers; when `mistoline=True`, it uses `MistolineControlnetBlock` instead. [comfy/ldm/flux/controlnet.py:52-78]()

For image-hint input, the model constructs a convolutional hint encoder (`input_hint_block`). The Mistoline variant instead constructs `input_cond_block` using `MistolineCondDownsamplBlock`. The class also defines `pos_embed_input` for control input projection; when `latent_input` is enabled, the image-hint encoder is not constructed. [comfy/ldm/flux/controlnet.py:80-107]()

In `forward_orig()`, the model projects the image sequence with `img_in`, projects `controlnet_cond` with `pos_embed_input`, and adds the projected control features to the image features. It builds the timestep and optional guidance embeddings, incorporates the vector input and text projection, and can prepend embeddings for `control_type` when a mode embedder is configured. The shown excerpt begins collecting control outputs after each double block and sets up a corresponding collection for single blocks. [comfy/ldm/flux/controlnet.py:109-159]()

**Diagram: Flux control features mapped to implementation symbols**

```mermaid
flowchart LR
    Hint["controlnet_cond"]
    HintEncoder["input_hint_block or input_cond_block"]
    HintProjection["pos_embed_input"]
    Image["img"]
    ImageProjection["img_in"]
    Add["img plus controlnet_cond projection"]
    Double["double_blocks"]
    DoubleControl["controlnet_blocks"]
    Single["single_blocks"]
    SingleControl["controlnet_single_blocks"]
    Mode["controlnet_mode_embedder"]
    Text["txt"]

    Hint --> HintEncoder
    HintEncoder --> HintProjection
    Image --> ImageProjection
    ImageProjection --> Add
    HintProjection --> Add
    Add --> Double
    Double --> DoubleControl
    Double --> Single
    Single --> SingleControl
    Mode --> Text
```

Sources: [comfy/ldm/flux/controlnet.py:52-107](), [comfy/ldm/flux/controlnet.py:109-159]()

### SD3 Application Node

`ControlNetApplySD3` declares positive and negative conditioning, a control model, VAE, image, strength, and start/end percentages as inputs. Its execution path moves the image channels and attaches copied control objects to conditioning entries as described above. The node is explicitly marked deprecated in its schema. [comfy_extras/nodes_sd3.py:112-139]()

Sources: [comfy_extras/nodes_sd3.py:112-164]()

### Other Model Families

`comfy/controlnet.py` imports implementation modules for T2I-Adapter, Stable Cascade, MMDiT, HyDiT, Flux, Qwen Image, and a DiT embedder. These imports establish that the core ControlNet module references those implementation families; the supplied excerpts do not include enough of their implementations to document their architectures or runtime data flow accurately. [comfy/controlnet.py:26-42]()

Sources: [comfy/controlnet.py:26-42]()

## Union ControlNet and Control Types

`SetUnionControlNetType` accepts a control model and a type name. It copies the control object, looks up the type in `UNION_CONTROLNET_TYPES`, and stores the resulting integer as the `control_type` extra argument. If the lookup does not produce a non-negative type number, it stores an empty list. [comfy_extras/nodes_controlnet.py:7-35]()

In the shown Flux implementation, a configured `controlnet_mode_embedder` embeds the supplied control type values and prepends those embeddings to the text sequence. The code therefore connects the node’s `control_type` extra argument conceptually to a model-side mode embedding, although the supplied excerpts do not show the intervening wrapper that passes the extra argument into `forward_orig()`. [comfy/ldm/flux/controlnet.py:74-78](), [comfy/ldm/flux/controlnet.py:109-143]()

**Diagram: Union type selection and model-side mode embedding**

```mermaid
flowchart LR
    UserType["SetUnionControlNetType.type"]
    Mapping["UNION_CONTROLNET_TYPES"]
    ExtraArg["control_net.set_extra_arg('control_type')"]
    Forward["ControlNetFlux.forward_orig(control_type)"]
    Embedder["controlnet_mode_embedder"]
    Text["txt sequence"]

    UserType --> Mapping
    Mapping --> ExtraArg
    ExtraArg -.-> Forward
    Forward --> Embedder
    Embedder --> Text
```

Sources: [comfy_extras/nodes_controlnet.py:7-35](), [comfy/ldm/flux/controlnet.py:74-78](), [comfy/ldm/flux/controlnet.py:109-143]()

The exact available type names and integer mappings are defined in `comfy/cldm/control_types.py`, whose contents were not included in the provided excerpts. Accordingly, this page does not enumerate type names or codes. [comfy/cldm/control_types.py:1-10]()

Sources: [comfy/cldm/control_types.py:1-10]()

## T2I-Adapter Architecture

The `Adapter` class in `comfy/t2i_adapter/adapter.py` extracts a collection of feature tensors from an input image. It applies `PixelUnshuffle` using a factor selected by the `xl` option, applies `conv_in`, then processes the result through a sequence of `ResnetBlock` instances. [comfy/t2i_adapter/adapter.py:103-143]()

The feature list is assembled as the model traverses its channel stages and reversed before return. In XL mode, the returned dictionary has `"input"` and `"middle"` keys; otherwise, the returned dictionary has an `"input"` key. Several feature positions are represented as `None` in the shown construction, so consumers must account for those placeholders. [comfy/t2i_adapter/adapter.py:140-162]()

A `ResnetBlock` can downsample before its convolutions, then combines its processed result with either a projected skip or the input tensor. The `Adapter` chooses which blocks downsample based on the configured stage and block index. [comfy/t2i_adapter/adapter.py:67-100](), [comfy/t2i_adapter/adapter.py:119-143]()

**Diagram: T2I-Adapter feature extraction**

```mermaid
flowchart LR
    Input["image tensor"]
    Unshuffle["Adapter.unshuffle"]
    Conv["Adapter.conv_in"]
    Blocks["Adapter.body: ResnetBlock sequence"]
    Collect["features per channel stage"]
    Reverse["features[::-1]"]
    Output["input and optional middle feature lists"]

    Input --> Unshuffle
    Unshuffle --> Conv
    Conv --> Blocks
    Blocks --> Collect
    Collect --> Reverse
    Reverse --> Output
```

Sources: [comfy/t2i_adapter/adapter.py:67-100](), [comfy/t2i_adapter/adapter.py:103-162]()

Sources: [comfy/t2i_adapter/adapter.py:67-100](), [comfy/t2i_adapter/adapter.py:103-162]()

## Spatial Masking and Inpainting

`ControlNetInpaintingAliMamaApply` accepts positive and negative conditioning, a control model, VAE, image, mask, strength, and percentage range. If the control model’s `concat_mask` flag is set, the node reshapes and inverts the mask, upscales it to the image dimensions, multiplies the image by the expanded mask, and passes the mask as an extra concatenated tensor. It then delegates to `nodes.ControlNetApplyAdvanced().apply_controlnet(...)`. [comfy_extras/nodes_controlnet.py:38-73]()

The shared `ControlBase.set_cond_hint()` stores extra concatenation inputs in `extra_concat_orig`; if mask concatenation is enabled but none are supplied, it inserts a default tensor. The supplied excerpts show these setup operations, but do not show how the advanced apply node or model consumes the extra tensor downstream. [comfy/controlnet.py:96-115]()

Sources: [comfy_extras/nodes_controlnet.py:38-73](), [comfy/controlnet.py:96-115]()

## Reference: Code Entities

| Concern | Code entity | What the supplied excerpt establishes |
|---|---|---|
| Shared control state and lifecycle | `ControlBase`, `ControlIsolation` | Stores hints, strength and ranges; chains prior controls; supports cleanup and model lookup. [comfy/controlnet.py:69-151]() |
| Batch handling | `broadcast_image_to` | Replicates or slices a tensor to fit batch/group sizes. [comfy/controlnet.py:48-63]() |
| Example control application | `ControlNetApplySD3.execute` | Copies a control, sets its hint and range, links prior control, and attaches it to conditioning metadata. [comfy_extras/nodes_sd3.py:136-164]() |
| Union type selection | `SetUnionControlNetType.execute` | Maps a type name to an extra `control_type` argument on a copied control. [comfy_extras/nodes_controlnet.py:7-35]() |
| Classic architecture | `comfy.cldm.cldm.ControlNet` | Defines a spatial-transformer ControlNet model and its constructor configuration. [comfy/cldm/cldm.py:60-105]() |
| Flux architecture | `ControlNetFlux.forward_orig` | Adds projected control features to image features and collects block-level control outputs. [comfy/ldm/flux/controlnet.py:109-159]() |
| T2I-Adapter | `Adapter.forward` | Extracts and returns reversed multi-stage feature lists. [comfy/t2i_adapter/adapter.py:103-162]() |
| Inpainting application | `ControlNetInpaintingAliMamaApply.execute` | Optionally masks an image and supplies a mask as extra concatenation input. [comfy_extras/nodes_controlnet.py:63-73]() |

Sources: [comfy/controlnet.py:48-151](), [comfy/cldm/cldm.py:60-105](), [comfy/ldm/flux/controlnet.py:109-159](), [comfy/t2i_adapter/adapter.py:103-162](), [comfy_extras/nodes_controlnet.py:7-73](), [comfy_extras/nodes_sd3.py:136-164]()

---

# Page: Mixed Precision and Quantization

# Mixed Precision and Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/float.py](comfy/float.py)
- [comfy/lora.py](comfy/lora.py)
- [comfy/model_patcher.py](comfy/model_patcher.py)
- [comfy/ops.py](comfy/ops.py)
- [comfy/quant_ops.py](comfy/quant_ops.py)
- [comfy/utils.py](comfy/utils.py)
- [comfy_api/torch_helpers/__init__.py](comfy_api/torch_helpers/__init__.py)
- [comfy_api/torch_helpers/torch_compile.py](comfy_api/torch_helpers/torch_compile.py)
- [comfy_extras/nodes_torch_compile.py](comfy_extras/nodes_torch_compile.py)
- [requirements.txt](requirements.txt)
- [tests-unit/comfy_quant/test_mixed_precision.py](tests-unit/comfy_quant/test_mixed_precision.py)

</details>



## Purpose and Scope

This page describes the mixed-precision and quantization mechanisms visible in the provided code: dtype-aware casting in `comfy/ops.py`, FP8/NVFP4/MXFP8 quantization layouts in `comfy/quant_ops.py`, stochastic rounding in `comfy/float.py`, and the `torch.compile` wrapper integration. It also identifies implementation boundaries: the available `comfy/ops.py` excerpt shows the start of `cast_modules_with_vbar()` but not its body, so details of its weight-preparation behavior are not inferred here. [comfy/ops.py:122-147](), [comfy/quant_ops.py:1-179](), [comfy/float.py:1-115](), [comfy_api/torch_helpers/torch_compile.py:12-69]()

Sources: [comfy/ops.py:122-147](), [comfy/quant_ops.py:1-179](), [comfy/float.py:1-115](), [comfy_api/torch_helpers/torch_compile.py:12-69]()

---

## Supported Quantization Formats

ComfyUI’s quantization module integrates with `comfy_kitchen` for quantized tensor types, layout classes, and operations. If `comfy_kitchen` cannot be imported, the module defines placeholder classes and logs that FP8 and FP4 support is unavailable. MXFP8 is detected separately; if its layout is absent, `_CKMxfp8Layout` is a placeholder. [comfy/quant_ops.py:7-21](), [comfy/quant_ops.py:44-82]()

| Format | Layout in `comfy/quant_ops.py` | Quantization characteristics shown in code |
|---|---|---|
| FP8 | `_TensorCoreFP8LayoutBase` and format-specific subclasses | Supports scalar/per-tensor scaling, optional scale recalculation, and optional stochastic rounding. [comfy/quant_ops.py:90-122]() |
| NVFP4 | `TensorCoreNVFP4Layout` | Requires a 2D tensor; uses a tensor-level scale and block scales, with padding determined by the layout’s padded shape. [comfy/quant_ops.py:150-179]() |
| MXFP8 | `TensorCoreMXFP8Layout` | Requires a 2D tensor; quantizes with block scales and may pad to the layout’s padded shape. [comfy/quant_ops.py:125-147]() |

The code imports backend layout types and registration helpers from `comfy_kitchen`, including `QuantizedTensor`, `QuantizedLayout`, `register_layout_op`, and `register_layout_class`. The visible excerpt establishes that these types and helpers are imported, but does not show the complete registration or dispatch lifecycle. [comfy/quant_ops.py:7-20]()

### FP8 scaling and quantization

`_TensorCoreFP8LayoutBase.quantize()` records the input dtype and shape before quantization. When `scale` is `"recalculate"`, it computes a scale from the maximum absolute value and the FP8 dtype’s maximum finite value; for source dtypes other than FP32 and BF16, it bounds the reciprocal scale using the source dtype’s limits. If no scale is given, it uses a scalar scale of one. [comfy/quant_ops.py:90-110]()

With stochastic rounding enabled, the method scales the tensor and calls `comfy.float.stochastic_rounding()` using the requested FP8 dtype and seed. Otherwise it calls `ck.quantize_per_tensor_fp8()`. It returns quantized data alongside layout parameters containing the scale, original dtype, and original shape. [comfy/quant_ops.py:112-122]()

### MXFP8 and NVFP4 scaling and padding

`TensorCoreMXFP8Layout.quantize()` rejects non-2D input. It obtains the padded shape from the layout, then selects either `comfy.float.stochastic_round_quantize_mxfp8_by_block()` or `ck.quantize_mxfp8()`. Its returned parameters retain the block scale and original tensor metadata. [comfy/quant_ops.py:125-147]()

`TensorCoreNVFP4Layout.quantize()` likewise requires a 2D tensor. If scale is absent or set to `"recalculate"`, it calculates one from the input’s maximum absolute value and the backend’s FP8 and FP4 maximum values. It then determines whether padding is needed and selects stochastic or backend NVFP4 block quantization. The returned parameters include the tensor-level scale, original dtype and shape, and block scale. [comfy/quant_ops.py:150-179]()

### Quantization dependency and backend selection

When `comfy_kitchen` is available, `comfy/quant_ops.py` disables its CUDA registry entry if PyTorch reports no CUDA version, or if the CUDA version is below 13. Triton is disabled unless `args.enable_triton_backend` is true and `args.disable_triton_backend` is false; if requested but Triton cannot be imported, its registry entry is disabled. [comfy/quant_ops.py:7-43]()

The module’s comment describes comfy-kitchen’s HIP backend as registering on supported AMD devices and CUDA as taking dispatch priority on NVIDIA; it also states that Triton is an opt-in override. This describes backend selection at import/registry setup, not a guarantee that a particular quantized operation will run on a particular backend. [comfy/quant_ops.py:30-43]()

**Sources**: [comfy/quant_ops.py:7-82](), [comfy/quant_ops.py:90-179]()

---

## QuantizedTensor Architecture

`comfy/quant_ops.py` imports `QuantizedTensor` and `QuantizedLayout` from `comfy_kitchen.tensor` when the dependency is available. If it is unavailable, the visible fallback defines `QuantizedTensor` as an empty placeholder class. The available source excerpt does not show the full `QuantizedTensor` implementation, its PyTorch dispatch behavior, or its complete metadata and serialization APIs. [comfy/quant_ops.py:7-20](), [comfy/quant_ops.py:44-70]()

The layout quantization methods return quantized data and a `Params` object. The visible FP8 implementation supplies `scale`, `orig_dtype`, and `orig_shape`; MXFP8 supplies a block scale and original tensor metadata; NVFP4 supplies a tensor scale, block scale, and original tensor metadata. [comfy/quant_ops.py:121-122](), [comfy/quant_ops.py:142-147](), [comfy/quant_ops.py:174-179]()

The unit test demonstrates one conversion path for older FP8 state-dict data: it calls `comfy.utils.convert_old_quants()`, loads the returned state dict into a module constructed with `ops.mixed_precision_ops({})`, and verifies that selected weights are `QuantizedTensor` instances using the `TensorCoreFP8E4M3Layout` layout name. It also verifies that the test’s configured FP8 scales are retained and that an unquantized layer remains an ordinary tensor. [tests-unit/comfy_quant/test_mixed_precision.py:67-126]()

### Quantized state-dict flow

The following diagram summarizes only the state-dict conversion and loading flow exercised by the test; it does not claim to describe every quantized checkpoint format or loading path. [tests-unit/comfy_quant/test_mixed_precision.py:67-126]()

**Diagram: Tested legacy FP8 state-dict conversion path**

```mermaid
flowchart LR
    Input["state_dict with FP8 weights and weight_scale"]
    Metadata["_quantization_metadata with layers configuration"]
    Convert["comfy.utils.convert_old_quants"]
    Ops["ops.mixed_precision_ops"]
    Load["Module.load_state_dict"]
    Wrapped["QuantizedTensor with TensorCoreFP8E4M3Layout"]
    Ordinary["Unconfigured layer remains ordinary tensor"]

    Input --> Convert
    Metadata --> Convert
    Convert --> Load
    Ops --> Load
    Load --> Wrapped
    Load --> Ordinary
```

Sources: [tests-unit/comfy_quant/test_mixed_precision.py:67-126]()

**Sources**: [comfy/quant_ops.py:7-20](), [comfy/quant_ops.py:44-70](), [comfy/quant_ops.py:121-179](), [tests-unit/comfy_quant/test_mixed_precision.py:67-126]()

---

## The Operations System (`comfy/ops.py`)

`comfy/ops.py` imports PyTorch and ComfyUI’s model-management, memory-management, pinned-memory, and dtype utilities. The visible dtype-related helpers include `cast_to`, an alias of `comfy.model_management.cast_to`, and `cast_to_input()`, which requests a cast to the input tensor’s dtype and device while forwarding `non_blocking` and `copy` options. [comfy/ops.py:19-31](), [comfy/ops.py:122-125]()

`cast_modules_with_vbar()` is defined with arguments for modules, weight dtype, device, bias dtype, non-blocking behavior, and an optional `return_faulted` result. The provided source ends shortly after the function begins, so the details of its casting, VBAR residency handling, weight modifications, return values, and cleanup behavior cannot be established from the available lines. [comfy/ops.py:135-147]()

### Input-dtype casting

`cast_to_input(weight, input, non_blocking=False, copy=True)` delegates to `comfy.model_management.cast_to()` using `input.dtype` and `input.device`. This is a helper for matching a weight tensor to the dtype and device of an input; the shown code does not itself define the broader policy for choosing the input dtype. [comfy/ops.py:122-125]()

### Mixed-precision operation construction and test coverage

The unit test constructs linear layers through `ops.mixed_precision_ops({})` and checks that a standard BF16 model produces BF16 output. Another test provides an explicit layer quantization configuration, converts an FP8 state dict, and verifies that selected layers are quantized while an unconfigured layer remains unquantized. These tests establish the tested behavior for those cases, not all operation classes or all supported dtype combinations. [tests-unit/comfy_quant/test_mixed_precision.py:24-37](), [tests-unit/comfy_quant/test_mixed_precision.py:40-65](), [tests-unit/comfy_quant/test_mixed_precision.py:67-126]()

### Operations and quantization data flow

**Diagram: From dtype-aware ops to tested quantized layer loading**

```mermaid
flowchart TD
    Module["ops.mixed_precision_ops"]
    Layer["Linear layer"]
    State["state_dict with configured FP8 weight"]
    Convert["comfy.utils.convert_old_quants"]
    Tensor["QuantizedTensor"]
    Forward["Layer forward with BF16 input"]
    Output["Output shape checked by unit test"]

    Module --> Layer
    State --> Convert
    Convert --> Tensor
    Tensor --> Layer
    Layer --> Forward
    Forward --> Output
```

Sources: [tests-unit/comfy_quant/test_mixed_precision.py:24-37](), [tests-unit/comfy_quant/test_mixed_precision.py:67-126]()

**Sources**: [comfy/ops.py:19-31](), [comfy/ops.py:122-147](), [tests-unit/comfy_quant/test_mixed_precision.py:24-37](), [tests-unit/comfy_quant/test_mixed_precision.py:40-126]()

---

## Stochastic Rounding

`comfy.float.stochastic_rounding(value, dtype, seed=0)` returns a tensor converted to the requested dtype. For FP8 E4M3 or E5M2, it creates a device-local generator seeded with `seed`. If comfy-kitchen’s stochastic FP8 function is available, it generates a random byte tensor and calls that backend function. Otherwise, it processes the input in slices using `manual_stochastic_round_to_float8()`. [comfy/float.py:5-15](), [comfy/float.py:29-35](), [comfy/float.py:65-86]()

`manual_stochastic_round_to_float8()` supports `torch.float8_e4m3fn` and `torch.float8_e5m2`. It selects the format’s exponent and mantissa parameters, calculates exponent and mantissa values, adds random offsets during mantissa rounding, clamps to the dtype’s finite range, and returns the result. [comfy/float.py:18-61]()

The quantization layouts use stochastic rounding when their `stochastic_rounding` argument is greater than zero: the FP8 layout calls `stochastic_rounding()`, while MXFP8 and NVFP4 call their respective block-quantization helpers. The seed-like argument is passed through to these functions. [comfy/quant_ops.py:112-120](), [comfy/quant_ops.py:137-140](), [comfy/quant_ops.py:169-172]()

The visible NVFP4 helper in `comfy/float.py` builds packed FP4 values from sign, exponent, and mantissa components, then packs pairs of values into bytes. The excerpt also shows block-wise NVFP4 quantization calculating FP8 block scales for groups of 16 values before calling the FP4 conversion helper. [comfy/float.py:90-115](), [comfy/float.py:159-173]()

**Sources**: [comfy/float.py:5-15](), [comfy/float.py:18-86](), [comfy/float.py:90-115](), [comfy/float.py:159-173](), [comfy/quant_ops.py:112-120](), [comfy/quant_ops.py:125-179]()

---

## Torch Compile Integration

ComfyUI exposes `TorchCompileModel`, an experimental node in `comfy_extras/nodes_torch_compile.py`. Its schema accepts a model and a backend chosen from `inductor` or `cudagraphs`. On execution, it clones the model with `disable_dynamic=True`, calls `set_torch_compile_wrapper()` with a guard-filter option, and returns the clone. [comfy_extras/nodes_torch_compile.py:8-30]()

The guard filter, `skip_torch_compile_dict()`, returns a boolean for each guard entry based on whether its name contains `"transformer_options"`. The filter is passed as `guard_filter_fn` in the node’s options. [comfy_extras/nodes_torch_compile.py:5-6](), [comfy_extras/nodes_torch_compile.py:26-30]()

`set_torch_compile_wrapper()` removes any existing wrapper registered under `WrappersMP.APPLY_MODEL` with the `COMPILE_KEY`, chooses `["diffusion_model"]` when no keys are supplied, and calls `torch.compile()` on each selected model object. It then creates and registers a wrapper and stores the compile keyword arguments in `model.model_options`. [comfy_api/torch_helpers/torch_compile.py:12-14](), [comfy_api/torch_helpers/torch_compile.py:33-69]()

At apply time, the wrapper created by `apply_torch_compile_factory()` temporarily replaces the selected attributes on `executor.class_obj` with their compiled versions, invokes the executor, and restores the original attributes in a `finally` block. This keeps attribute substitution scoped around the wrapped execution, including when execution raises an exception. [comfy_api/torch_helpers/torch_compile.py:16-30]()

**Diagram: `TorchCompileModel` to model-application wrapper**

```mermaid
flowchart LR
    Node["TorchCompileModel.execute"]
    Clone["model.clone(disable_dynamic=True)"]
    Setter["set_torch_compile_wrapper"]
    Compile["torch.compile on selected get_model_object"]
    Factory["apply_torch_compile_factory"]
    Wrapper["WrappersMP.APPLY_MODEL wrapper"]
    Apply["executor invocation with temporary compiled attributes"]
    Restore["Original attributes restored in finally"]

    Node --> Clone
    Clone --> Setter
    Setter --> Compile
    Compile --> Factory
    Factory --> Wrapper
    Wrapper --> Apply
    Apply --> Restore
```

Sources: [comfy_extras/nodes_torch_compile.py:8-30](), [comfy_api/torch_helpers/torch_compile.py:16-69]()

**Sources**: [comfy_extras/nodes_torch_compile.py:5-42](), [comfy_api/torch_helpers/torch_compile.py:12-69](), [comfy_api/torch_helpers/__init__.py:1-5]()

---

## VBAR and Memory Management Integration

`comfy/ops.py` imports `comfy_aimdo.model_vbar`, `comfy_aimdo.torch`, `comfy.memory_management`, and `comfy.pinned_memory`. The visible excerpt defines `vbar_above_watermark()`, which returns `False` when a module has a `_prefetch` object; otherwise it computes whether an allocation extends beyond the VBAR watermark. [comfy/ops.py:28-34](), [comfy/ops.py:135-141]()

The available excerpt does not show `cast_modules_with_vbar()`’s body or any call to `vbar_fault()`. Consequently, it does not support the earlier claim that this function performs a particular residency check, asynchronous transfer, quantized-weight dequantization, patch application, or cleanup sequence. The function’s name and parameters indicate its subject, but its implementation details require source lines beyond those provided. [comfy/ops.py:135-147]()

**Sources**: [comfy/ops.py:28-34](), [comfy/ops.py:135-147]()

---

## Summary of Key Classes and Functions

| Entity | Location | Role supported by the available source |
|---|---|---|
| `cast_to_input()` | `comfy/ops.py` | Casts a weight to an input tensor’s dtype and device through `comfy.model_management.cast_to()`. [comfy/ops.py:122-125]() |
| `cast_modules_with_vbar()` | `comfy/ops.py` | Defines a module-casting entry point with dtype, device, bias dtype, and non-blocking parameters; its body is not included. [comfy/ops.py:143-147]() |
| `vbar_above_watermark()` | `comfy/ops.py` | Checks the VBAR watermark unless prefetch management is present. [comfy/ops.py:135-141]() |
| `_TensorCoreFP8LayoutBase.quantize()` | `comfy/quant_ops.py` | Quantizes FP8 using a scale and optional stochastic rounding, retaining original dtype and shape in its parameters. [comfy/quant_ops.py:90-122]() |
| `TensorCoreMXFP8Layout.quantize()` | `comfy/quant_ops.py` | Quantizes 2D tensors using MXFP8 block scales, optionally with stochastic rounding. [comfy/quant_ops.py:125-147]() |
| `TensorCoreNVFP4Layout.quantize()` | `comfy/quant_ops.py` | Quantizes 2D tensors into NVFP4 using a tensor scale and block scales, optionally with stochastic rounding. [comfy/quant_ops.py:150-179]() |
| `QuantizedTensor` | `comfy/quant_ops.py` | Imported from comfy-kitchen when available; replaced with a placeholder when the dependency is unavailable. [comfy/quant_ops.py:7-20](), [comfy/quant_ops.py:44-50]() |
| `stochastic_rounding()` | `comfy/float.py` | Converts tensors to a requested dtype and provides stochastic FP8 rounding when requested. [comfy/float.py:65-86]() |
| `TorchCompileModel.execute()` | `comfy_extras/nodes_torch_compile.py` | Clones a model and installs a compile wrapper. [comfy_extras/nodes_torch_compile.py:26-30]() |
| `set_torch_compile_wrapper()` | `comfy_api/torch_helpers/torch_compile.py` | Compiles selected model objects and registers an apply-model wrapper. [comfy_api/torch_helpers/torch_compile.py:33-69]() |

Sources: [comfy/ops.py:122-147](), [comfy/quant_ops.py:7-20](), [comfy/quant_ops.py:44-50](), [comfy/quant_ops.py:90-179](), [comfy/float.py:65-86](), [comfy_extras/nodes_torch_compile.py:26-30](), [comfy_api/torch_helpers/torch_compile.py:33-69]()

---

These components provide dtype-aware casting helpers, quantization layouts for FP8, NVFP4, and MXFP8, optional stochastic rounding, and a wrapper-based `torch.compile` integration. The available tests additionally verify conversion and loading of selected FP8 weights as `QuantizedTensor` values while preserving non-quantized layers. [comfy/ops.py:122-125](), [comfy/quant_ops.py:90-179](), [comfy/float.py:65-115](), [comfy_api/torch_helpers/torch_compile.py:33-69](), [tests-unit/comfy_quant/test_mixed_precision.py:67-126]()

Sources: [comfy/ops.py:122-125](), [comfy/quant_ops.py:90-179](), [comfy/float.py:65-115](), [comfy_api/torch_helpers/torch_compile.py:33-69](), [tests-unit/comfy_quant/test_mixed_precision.py:67-126]()

---

# Page: Hooks and Dynamic Modifications

# Hooks and Dynamic Modifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/context_windows.py](comfy/context_windows.py)
- [comfy/hooks.py](comfy/hooks.py)
- [comfy/ldm/lightricks/av_model.py](comfy/ldm/lightricks/av_model.py)
- [comfy/ldm/lightricks/model.py](comfy/ldm/lightricks/model.py)
- [comfy/ldm/lumina/controlnet.py](comfy/ldm/lumina/controlnet.py)
- [comfy/ldm/lumina/model.py](comfy/ldm/lumina/model.py)
- [comfy/ldm/minimax/controlnet.py](comfy/ldm/minimax/controlnet.py)
- [comfy/ldm/modules/ema.py](comfy/ldm/modules/ema.py)
- [comfy/ldm/util.py](comfy/ldm/util.py)
- [comfy/patcher_extension.py](comfy/patcher_extension.py)
- [comfy/sampler_helpers.py](comfy/sampler_helpers.py)
- [comfy/taesd/taehv.py](comfy/taesd/taehv.py)
- [comfy/taesd/taesd.py](comfy/taesd/taesd.py)
- [comfy_extras/nodes_clip_sdxl.py](comfy_extras/nodes_clip_sdxl.py)
- [comfy_extras/nodes_context_windows.py](comfy_extras/nodes_context_windows.py)
- [comfy_extras/nodes_dataset.py](comfy_extras/nodes_dataset.py)
- [comfy_extras/nodes_hooks.py](comfy_extras/nodes_hooks.py)
- [comfy_extras/nodes_lt.py](comfy_extras/nodes_lt.py)
- [comfy_extras/nodes_minimax_h3.py](comfy_extras/nodes_minimax_h3.py)
- [comfy_extras/nodes_model_patch.py](comfy_extras/nodes_model_patch.py)
- [comfy_extras/nodes_train.py](comfy_extras/nodes_train.py)
- [latent_preview.py](latent_preview.py)
- [models/vae_approx/put_taesd_encoder_pth_and_taesd_decoder_pth_here](models/vae_approx/put_taesd_encoder_pth_and_taesd_decoder_pth_here)
- [tests-unit/comfy_extras_test/dataset_color_nodes_alpha_test.py](tests-unit/comfy_extras_test/dataset_color_nodes_alpha_test.py)
- [tests-unit/comfy_extras_test/nodes_dataset_test.py](tests-unit/comfy_extras_test/nodes_dataset_test.py)

</details>



## Purpose and scope

This page describes ComfyUI’s runtime hooks and related mechanisms for modifying model behavior during sampling. It covers hook types and scheduling, conditioning-driven hook collection, patcher extensions, sampler helpers, context windows, rotary embeddings, and representative model-patch nodes. [comfy/hooks.py:39-47]()

Sources: comfy/hooks.py

---

## Overview

Hooks associate runtime modifications with sampling and conditioning. The hook system includes weight patches, transformer-option changes, additional-model registration, object patches, and injections. `sampler_helpers` collects hooks from conditioning and ControlNet chains; the context-window system provides a separate mechanism for running model work on slices of temporal inputs. [comfy/hooks.py:39-47,131-136]()[comfy/sampler_helpers.py:31-57]()[comfy/context_windows.py:19-51]()

| Hook type | Role |
|---|---|
| `WeightHook` | Carries weight-patch behavior. [comfy/hooks.py:131-213]() |
| `TransformerOptionsHook` | Carries transformer-option modifications. [comfy/hooks.py:578-617]() |
| `AdditionalModelsHook` | Makes additional models discoverable from registered hooks. [comfy/sampler_helpers.py:108-116]() |
| `ObjectPatchHook` | Represents object-patching behavior in the hook system. [comfy/hooks.py:39-47]() |
| `InjectionsHook` | Represents injection behavior in the hook system. [comfy/hooks.py:39-47]() |

The core data path begins with hook-bearing conditioning, continues through hook collection and model preparation, and reaches model execution. The supplied excerpts show the conditioning collection and model-preparation helper; hook-class implementation details are cited to `comfy/hooks.py`. [comfy/sampler_helpers.py:31-57]()[comfy_extras/nodes_train.py:38-95]()

Sources: comfy/hooks.py, comfy/sampler_helpers.py, comfy_extras/nodes_train.py

### Natural-language concepts mapped to code entities

**Diagram: Hook system entities and sampling preparation**

```mermaid
flowchart LR
    Conditioning["Conditioning dictionaries"] --> GetHooks["get_hooks_from_cond"]
    ControlNet["ControlBase.extra_hooks chain"] --> GetHooks
    GetHooks --> HookGroup["HookGroup"]
    HookGroup --> Registered["model_options registered_hooks"]
    Registered --> AdditionalModels["AdditionalModelsHook.models"]
    Prepare["TrainGuider.outer_sample"] --> Sampling["sampler_helpers.prepare_sampling"]
    Sampling --> ModelPatcher["model_patcher"]
```

Conditioning hook groups are merged into a full `HookGroup`; extra hooks can be discovered by walking `ControlBase.previous_controlnet`. Registered hooks of type `AdditionalModels` are used to retrieve additional models. `TrainGuider.outer_sample` calls `prepare_sampling` before its inner sampling call. [comfy/sampler_helpers.py:31-57,108-116]()[comfy_extras/nodes_train.py:38-59]()

Sources: comfy/sampler_helpers.py, comfy_extras/nodes_train.py

---

## Hook Base Classes

### Hierarchy and key attributes

The hook hierarchy includes a shared `Hook` base and specialized hooks such as `WeightHook`, `TransformerOptionsHook`, and `AdditionalModelsHook`. Hook objects carry a type, reference, keyframe group, and scope; `HookGroup` provides collection and combination operations. [comfy/hooks.py:39-62,82-130]()

**Diagram: Hook classes and shared state**

```mermaid
classDiagram
    Hook <|-- WeightHook
    Hook <|-- TransformerOptionsHook
    Hook <|-- AdditionalModelsHook
    Hook <|-- ObjectPatchHook
    Hook <|-- InjectionsHook
    Hook : hook_type
    Hook : hook_ref
    Hook : hook_keyframe
    Hook : hook_scope
    HookGroup ..> Hook : collects
    HookKeyframeGroup ..> Hook : schedules
```

`hook_type` classifies the behavior, `hook_ref` identifies a hook, `hook_keyframe` holds its schedule, and `hook_scope` determines whether it applies broadly or only to the conditioning that owns it. [comfy/hooks.py:82-130]()

Sources: comfy/hooks.py

---

## Keyframe Scheduling

`HookKeyframe` and `HookKeyframeGroup` provide timestep-aware hook strengths. A keyframe specifies a start percentage and strength values; the group prepares the current keyframe and computes the strength used for the current sampling position. [comfy/hooks.py:215-360]()

**Diagram: Keyframe schedule to current hook strength**

```mermaid
flowchart LR
    Keyframe["HookKeyframe"] --> Group["HookKeyframeGroup"]
    Group --> Prepare["prepare_current_keyframe"]
    Prepare --> Interpolate["Interpolation"]
    Interpolate --> Strength["Current hook strength"]
    Strength --> Hook["Hook behavior at sampling step"]
```

A keyframe schedule allows the effect of a hook to vary during denoising rather than remaining fixed. The group’s current strength is prepared from the sampling position and its keyframes. [comfy/hooks.py:215-360]()

Sources: comfy/hooks.py

---

## WeightHook and Weight Adapters

`WeightHook` represents weight-patch behavior associated with hooks. The hook system supports keyframe-based strength modulation, while the training code imports the weight-adapter registry and `BypassInjectionManager`. The excerpts provided here do not include the full `WeightHook` implementation or bypass-manager implementation, so adapter formats and exact patch application details are not specified further. [comfy/hooks.py:131-213]()[comfy_extras/nodes_train.py:23-25]()

### Bypass and adapter integration

The training node module imports `adapters`, `adapter_maps`, and `BypassInjectionManager`; these are the visible integration points for weight adapters and bypass management in the supplied training excerpt. `TrainGuider.outer_sample` prepares sampling state, calls `model_patcher.pre_run()`, runs the inner sampler, then cleans up the patcher and loaded models. [comfy_extras/nodes_train.py:20-25,38-95]()

**Diagram: Training guider lifecycle**

```mermaid
sequenceDiagram
    participant Guider as "TrainGuider.outer_sample"
    participant Helpers as "comfy.sampler_helpers"
    participant Patcher as "model_patcher"
    participant Inner as "inner_sample"
    Guider->>Helpers: "prepare_sampling"
    Helpers-->>Guider: "inner_model, conds, loaded_models"
    Guider->>Patcher: "pre_run"
    Guider->>Inner: "sample"
    Guider->>Patcher: "cleanup"
    Guider->>Helpers: "cleanup_models"
```

The `try/finally` structure ensures `model_patcher.cleanup()` runs after the inner sampling attempt; subsequent cleanup releases condition-associated models and deletes references to the inner model and loaded-model list. [comfy_extras/nodes_train.py:50-95]()

Sources: comfy/hooks.py, comfy_extras/nodes_train.py

---

## TransformerOptionsHook

`TransformerOptionsHook` is a hook type for dynamic transformer-option changes. Transformer options are passed to attention implementations in model code: for example, Lumina’s `JointAttention.forward` accepts a `transformer_options` dictionary and forwards it to `optimized_attention_masked`. [comfy/hooks.py:578-617]()[comfy/ldm/lumina/model.py:127-184]()

The supplied excerpts establish that Lumina passes these options through to the attention function, but do not show the full hook-to-transformer-options merge path. [comfy/ldm/lumina/model.py:127-184]()[comfy/hooks.py:578-617]()

**Diagram: Transformer options from model block to attention**

```mermaid
flowchart LR
    ModelForward["JointAttention.forward"] --> Options["transformer_options"]
    Options --> Attention["optimized_attention_masked"]
    Hook["TransformerOptionsHook"] -. "runtime option modification" .-> Options
```

Sources: comfy/hooks.py, comfy/ldm/lumina/model.py

---

## Context Windows and ScaleROPE

### Context windows

`ContextWindowABC` defines an interface for extracting a window from a full tensor and adding window results back into the full tensor. `ContextHandlerABC` defines the corresponding decision, conditioning-resize, and execution interfaces. [comfy/context_windows.py:19-51]()

`IndexListContextWindow` implements indexed temporal selection. It stores window indices and metadata, selects the corresponding tensor positions in `get_tensor`, and adds window results into the full tensor in `add_window`. It can also select a modality-specific window and map a window’s center to a region index. [comfy/context_windows.py:55-100]()

**Diagram: Context-window slicing and result accumulation**

```mermaid
flowchart LR
    FullTensor["full tensor"] --> GetTensor["IndexListContextWindow.get_tensor"]
    Indices["index_list"] --> GetTensor
    GetTensor --> Window["window tensor"]
    Window --> Model["window model execution"]
    Model --> AddWindow["IndexListContextWindow.add_window"]
    AddWindow --> FullTensor
```

`slice_cond` handles conditioning tensors that have a temporal dimension. It checks tensor compatibility, slices directly when scale and offset are neutral, and accounts for temporal offsets or scales when needed. [comfy/context_windows.py:113-161]()

Sources: comfy/context_windows.py

### ScaleROPE and rotary embeddings

Rotary embeddings are applied in model attention paths. Lumina imports `apply_rope` and `EmbedND`; its `JointAttention.forward` applies RoPE to query and key tensors in the standard path, while an inference path can use fused `comfy.quant_ops.ck.rms_rope` or `rms_rope1` calls when QK normalization is enabled. [comfy/ldm/lumina/model.py:13-16,159-174]()

The supplied excerpts do not include a ScaleROPE class or its implementation. The diagram therefore traces only the visible rotary-embedding path and does not imply a specific ScaleROPE API. [comfy/ldm/lumina/model.py:13-16,159-184]()

**Diagram: Lumina rotary-embedding path**

```mermaid
flowchart LR
    QueryKey["xq, xk"] --> ApplyRoPE["apply_rope"]
    Frequencies["freqs_cis"] --> ApplyRoPE
    ApplyRoPE --> Attention["optimized_attention_masked"]
    QueryKey --> Fused["comfy.quant_ops.ck.rms_rope"]
    Frequencies --> Fused
    Fused --> Attention
```

Sources: comfy/ldm/lumina/model.py

---

## Sampler Helpers and Model Preparation

`comfy.sampler_helpers` collects hook and model information from conditioning and model options. `get_hooks_from_cond` adds conditioning hooks to a supplied `HookGroup`, traverses ControlNet chains for `extra_hooks`, combines those groups, and adds the resulting hooks. `get_additional_models_from_model_options` reads registered hooks of type `AdditionalModels` and collects their models. [comfy/sampler_helpers.py:31-57,108-116]()

Additional model discovery also examines conditioning entries for ControlNet, GLIGEN, and `additional_models`; ControlNet models contribute model instances and an inference-memory estimate. [comfy/sampler_helpers.py:83-106]()

**Diagram: Conditioning and model-option preparation**

```mermaid
flowchart TD
    Conds["conditioning entries"] --> Hooks["get_hooks_from_cond"]
    Conds --> Models["get_additional_models"]
    Options["model_options"] --> Registered["registered_hooks"]
    Registered --> Extra["get_additional_models_from_model_options"]
    Hooks --> Group["HookGroup"]
    Models --> ModelList["additional model list"]
    Extra --> ModelList
    ModelList --> Memory["inference memory estimate"]
```

`prepare_mask` reshapes a noise mask to the requested shape and moves it to the requested device. `preprocess_multigpu_conds` handles ControlNet clones when the model has additional models registered under the `multigpu` key. [comfy/sampler_helpers.py:18-19,124-163]()

Sources: comfy/sampler_helpers.py

---

## Patcher Extensions: Wrappers and Callbacks

The supplied file listing identifies `comfy/patcher_extension.py` as the patcher-extension module and shows that both `comfy/sampler_helpers.py` and several model files import it. The actual contents of `comfy/patcher_extension.py` were not included, so wrapper execution order, callback names, and lifecycle semantics cannot be verified from the supplied excerpts. [comfy/sampler_helpers.py:10-11]()[comfy/ldm/lumina/model.py:17]()[comfy/ldm/lightricks/model.py:12]()

Sources: comfy/sampler_helpers.py, comfy/ldm/lumina/model.py, comfy/ldm/lightricks/model.py

---

## Practical Node Implementations

### Model patch nodes

`comfy_extras/nodes_model_patch.py` contains model-patch components including `BlockWiseControlBlock`, `QwenImageBlockWiseControlNet`, and `SigLIPMultiFeatProjModel`. [comfy_extras/nodes_model_patch.py:26-41,44-75,77-171]()

| Entity | Visible role |
|---|---|
| `BlockWiseControlBlock` | Normalizes two inputs, sums them, then applies an input projection, GELU, and output projection. [comfy_extras/nodes_model_patch.py:26-41]() |
| `QwenImageBlockWiseControlNet` | Projects processed latent-image patches and dispatches a selected block through `control_block`. [comfy_extras/nodes_model_patch.py:44-75]() |
| `SigLIPMultiFeatProjModel` | Processes three SigLIP feature levels with separate embedding, normalization, and projection modules, then concatenates the results. [comfy_extras/nodes_model_patch.py:77-171]() |

**Diagram: Qwen image block-wise control path**

```mermaid
flowchart LR
    Latent["latent_image"] --> Process["process_input_latent_image"]
    Process --> Pad["pad_to_patch_size"]
    Pad --> Reshape["patch reshape and permutation"]
    Reshape --> ImgIn["img_in"]
    ImgIn --> Control["control_block"]
    Control --> Blocks["controlnet_blocks[block_id]"]
```

`process_input_latent_image` first applies the Wan 2.1 latent input transform to the first 16 channels, pads to a 2×2 patch size, rearranges the tensor into patch tokens, and applies `img_in`. `control_block` invokes the indexed control block. [comfy_extras/nodes_model_patch.py:63-75]()

Sources: comfy_extras/nodes_model_patch.py

### Model-patch entity map

**Diagram: Model patch components mapped to source entities**

```mermaid
flowchart LR
    "BlockWiseControlBlock" --> "QwenImageBlockWiseControlNet.controlnet_blocks"
    "QwenImageBlockWiseControlNet.process_input_latent_image" --> "img_in"
    "QwenImageBlockWiseControlNet.control_block" --> "controlnet_blocks[block_id]"
    "SigLIPMultiFeatProjModel.forward" --> "high_embedding"
    "SigLIPMultiFeatProjModel.forward" --> "mid_embedding"
    "SigLIPMultiFeatProjModel.forward" --> "low_embedding"
    "high_embedding" --> "torch.cat"
    "mid_embedding" --> "torch.cat"
    "low_embedding" --> "torch.cat"
```

Sources: comfy_extras/nodes_model_patch.py

### Context-window and video conditioning nodes

`comfy_extras/nodes_context_windows.py` is listed among related files, but its contents were not included. The supplied excerpts do show video conditioning data structures: `MiniMaxH3ImageToVideo` creates keyframe entries with resolved frame indices, encodes the images into latents, and places the keyframes into conditioning under `minimax_keyframes`. [comfy_extras/nodes_minimax_h3.py:116-163]()

The context-window implementation includes guide-overlap metadata on `IndexListContextWindow` and a `compute_guide_overlap` helper, but the helper’s complete behavior is not shown in the supplied excerpt. [comfy/context_windows.py:55-67,164-174]()

Sources: comfy/context_windows.py, comfy_extras/nodes_minimax_h3.py

### Training nodes with hook integration

`TrainGuider` extends `Guider_Basic`. Its `outer_sample` calls `comfy.sampler_helpers.prepare_sampling`, prepares an optional denoise mask, moves sampling tensors to the model device, invokes `pre_run`, runs `inner_sample`, and performs cleanup. [comfy_extras/nodes_train.py:29-95]()

`TrainSampler` extends `comfy.samplers.Sampler` and stores optimization, batching, gradient-accumulation, training-dtype, dataset, and optional gradient-scaler state. The shown excerpt also initializes bucket offsets and sampling weights when bucket latents are provided. [comfy_extras/nodes_train.py:135-182]()

Sources: comfy_extras/nodes_train.py

---

## Sources

- comfy/hooks.py:39-62,82-130,131-213,215-360,578-617
- comfy/sampler_helpers.py:18-19,31-57,83-116,124-163
- comfy/context_windows.py:19-51,55-100,102-161,164-174
- comfy/patcher_extension.py
- comfy_extras/nodes_train.py:20-25,29-95,135-182
- comfy_extras/nodes_model_patch.py:26-75,77-171
- comfy/ldm/lumina/model.py:13-17,127-184
- comfy/ldm/lightricks/model.py:12
- comfy_extras/nodes_minimax_h3.py:116-163

---

# Page: Conditioning Techniques

# Conditioning Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/gligen.py](comfy/gligen.py)
- [comfy/ldm/kandinsky5/model.py](comfy/ldm/kandinsky5/model.py)
- [comfy/text_encoders/kandinsky5.py](comfy/text_encoders/kandinsky5.py)
- [comfy_extras/nodes_cond.py](comfy_extras/nodes_cond.py)
- [comfy_extras/nodes_freelunch.py](comfy_extras/nodes_freelunch.py)
- [comfy_extras/nodes_hypernetwork.py](comfy_extras/nodes_hypernetwork.py)
- [comfy_extras/nodes_hypertile.py](comfy_extras/nodes_hypertile.py)
- [comfy_extras/nodes_kandinsky5.py](comfy_extras/nodes_kandinsky5.py)
- [comfy_extras/nodes_latent.py](comfy_extras/nodes_latent.py)
- [comfy_extras/nodes_marigold.py](comfy_extras/nodes_marigold.py)
- [comfy_extras/nodes_pag.py](comfy_extras/nodes_pag.py)
- [comfy_extras/nodes_perpneg.py](comfy_extras/nodes_perpneg.py)
- [comfy_extras/nodes_photomaker.py](comfy_extras/nodes_photomaker.py)
- [comfy_extras/nodes_sag.py](comfy_extras/nodes_sag.py)
- [comfy_extras/nodes_sdupscale.py](comfy_extras/nodes_sdupscale.py)
- [models/photomaker/put_photomaker_models_here](models/photomaker/put_photomaker_models_here)

</details>



## Purpose and scope

This section describes how ComfyUI represents and transforms conditioning, and how the supplied implementation adds model-level guidance or latent-space operations. The available source excerpts cover conditioning serialization and ControlNet-related encoding, Self-Attention Guidance (SAG), PerpNeg, and several latent operations. They do not include the implementations for regional-conditioning nodes, inpainting, Skip Layer Guidance (SLG), differential diffusion, or InstructPix2Pix; those topics are identified below without inferring behavior not shown in the supplied files. [comfy_extras/nodes_cond.py:13-39](); [comfy_extras/nodes_sag.py:110-183](); [comfy_extras/nodes_perpneg.py:12-151](); [comfy_extras/nodes_latent.py:10-16]()

Sources: `comfy_extras/nodes_cond.py`, `comfy_extras/nodes_sag.py`, `comfy_extras/nodes_perpneg.py`, `comfy_extras/nodes_latent.py`

---

## 1. Conditioning representation and manipulation

### Conditioning data flow

In the supplied nodes, conditioning is handled as a sequence of entries. Each entry is treated as a two-element structure: an embedding tensor and an options dictionary. For example, `CLIPTextEncodeControlnet.execute` copies each entry’s options dictionary before adding ControlNet-specific embedding values, while `SaveConditioning.execute` unpacks a single entry as `cond, options`. [comfy_extras/nodes_cond.py:29-39](); [comfy_extras/nodes_cond.py:114-134]()

The options dictionary is therefore not merely incidental metadata: these nodes use it to carry additional tensors and values alongside the conditioning embedding. The excerpts show the keys `cross_attn_controlnet`, `pooled_output_controlnet`, `concat_image`, and `noise_augmentation`; they do not establish a complete or canonical list of conditioning keys. [comfy_extras/nodes_cond.py:29-39](); [comfy_extras/nodes_sdupscale.py:28-50]()

| Data or option | Role shown in the supplied implementation |
|---|---|
| Conditioning embedding tensor | Stored as the first element of an entry and saved under the `conditioning` key. [comfy_extras/nodes_cond.py:114-134]() |
| Options dictionary | Stored as the second element; copied before node-specific options are added. [comfy_extras/nodes_cond.py:34-39]() |
| `cross_attn_controlnet` | Set to an encoded text tensor by `CLIPTextEncodeControlnet`. [comfy_extras/nodes_cond.py:29-39]() |
| `pooled_output_controlnet` | Set to the pooled text encoding by `CLIPTextEncodeControlnet`. [comfy_extras/nodes_cond.py:29-39]() |
| `concat_image` | Set on positive and negative conditioning entries by `SD_4XUpscale_Conditioning`. [comfy_extras/nodes_sdupscale.py:34-50]() |
| `noise_augmentation` | Set on positive and negative conditioning entries by `SD_4XUpscale_Conditioning`. [comfy_extras/nodes_sdupscale.py:34-50]() |

Sources: `comfy_extras/nodes_cond.py`, `comfy_extras/nodes_sdupscale.py`

### Conditioning encoding, loading, and saving

`CLIPTextEncodeControlnet.execute` tokenizes the supplied text, encodes the tokens with `return_pooled=True`, then copies each incoming conditioning entry’s options dictionary and attaches the new cross-attention and pooled tensors. It returns the modified conditioning sequence rather than replacing the original embedding tensor. [comfy_extras/nodes_cond.py:29-39]()

`ConditioningLoader.execute` loads a safetensors-compatible file from the `embeddings` model folder, removes the `conditioning` tensor from the loaded state, and reconstructs options from metadata and remaining tensors. Keys with numeric suffixes are grouped into ordered lists; other entries are added directly to the options dictionary. The result is returned as a single conditioning entry. [comfy_extras/nodes_cond.py:81-95]()

`SaveConditioning.execute` only accepts a conditioning sequence with exactly one entry. It saves the embedding tensor and tensor-valued options to a safetensors file, serializes supported scalar options into `conditioning_options` metadata, and raises an error for non-`None` option values that it cannot serialize. [comfy_extras/nodes_cond.py:114-134]()

Sources: `comfy_extras/nodes_cond.py`

### Tokenizer options and image-conditioned upscaling

`T5TokenizerOptions.execute` clones its incoming CLIP object and sets `min_padding` and `min_length` options for each of the listed T5 tokenizer types: `t5xxl`, `pile_t5xl`, `t5base`, `mt5xl`, and `umt5xxl`. [comfy_extras/nodes_cond.py:57-65]()

`SD_4XUpscale_Conditioning.execute` scales the input image dimensions, converts the image from channel-last to channel-first, maps pixel values from `[0, 1]` to `[-1, 1]`, and resizes the result. It adds that resized image as `concat_image` and attaches `noise_augmentation` to copies of both positive and negative conditioning entries. It also returns a zero-initialized four-channel latent with spatial dimensions derived from the scaled image dimensions. [comfy_extras/nodes_sdupscale.py:27-50]()

Sources: `comfy_extras/nodes_cond.py`, `comfy_extras/nodes_sdupscale.py`

---

## 2. Regional prompting and inpainting

Regional prompting and inpainting are part of the requested topic, but the supplied excerpts do not include the relevant node definitions or sampling code. Consequently, this page cannot verify specific node names, conditioning keys, mask resizing rules, latent preparation, or how regional information is consumed during denoising.

The supplied code does establish that conditioning options can carry tensors and other values, and that nodes may copy and extend those options. That mechanism is visible in the ControlNet text encoder and upscaler-conditioning node, but it is not evidence of the precise regional-prompting or inpainting implementations. [comfy_extras/nodes_cond.py:29-39](); [comfy_extras/nodes_sdupscale.py:34-50]()

| Topic | What can be confirmed from the supplied excerpts |
|---|---|
| Regional prompting | No regional-conditioning node implementation is included in the supplied excerpts. |
| Inpainting | No inpainting node or mask-processing implementation is included in the supplied excerpts. |
| Conditioning options | The shown nodes copy option dictionaries and attach additional values, including tensors. [comfy_extras/nodes_cond.py:34-39](); [comfy_extras/nodes_sdupscale.py:37-47]() |

Sources: `comfy_extras/nodes_cond.py`, `comfy_extras/nodes_sdupscale.py`

---

## 3. Guidance techniques

### Self-Attention Guidance (SAG)

`SelfAttentionGuidance` is an experimental model node. Its `execute` method clones the model, installs a sampler post-CFG callback, and replaces an attention operation in the model’s middle block. The node exposes `scale` and `blur_sigma` inputs. [comfy_extras/nodes_sag.py:110-126](); [comfy_extras/nodes_sag.py:128-183]()

The attention replacement, `attn_and_record`, identifies unconditional entries through `extra_options["cond_or_uncond"]`. For that pass, it computes attention with `attention_basic_with_sim`, stores the matching similarity scores in `attn_scores`, and returns the attention output. For other passes, it delegates to `optimized_attention`. `attention_basic_with_sim` computes scaled query-key similarities, applies an optional mask, softmaxes the similarities, and uses them to combine values. [comfy_extras/nodes_sag.py:15-54](); [comfy_extras/nodes_sag.py:136-152]()

At post-CFG time, the callback uses `create_blur_map` to derive a spatial mask from the recorded attention scores. It blurs the selected regions of `uncond_pred`, constructs `degraded_noised`, evaluates that input with `comfy.samplers.calc_cond_batch`, and adjusts the denoised result by `(degraded - sag) * sag_scale`. It skips this adjustment when either spatial dimension of the CFG result is at most four. [comfy_extras/nodes_sag.py:153-177]()

`create_blur_map` averages attention across heads, thresholds the resulting map, reshapes and upsamples it to the latent dimensions, then blends a Gaussian-blurred latent into the selected area. `gaussian_blur_2d` builds a separable Gaussian kernel and applies it with grouped convolution. [comfy_extras/nodes_sag.py:56-108]()

Sources: `comfy_extras/nodes_sag.py`

### Perpendicular Negative Guidance (PerpNeg)

The helper `perp_neg` derives positive and negative directions relative to an unconditional prediction. It projects the negative direction onto the positive direction, subtracts that component to obtain the perpendicular component, scales it by `neg_scale`, and combines it with the positive direction using `cond_scale`. [comfy_extras/nodes_perpneg.py:12-19]()

The legacy `PerpNeg` node is marked experimental and deprecated. Its `execute` method clones the model, converts the supplied empty conditioning, and installs a CFG callback. That callback encodes the empty conditioning, evaluates it with `calc_cond_batch`, applies `perp_neg`, and returns the resulting CFG output. [comfy_extras/nodes_perpneg.py:21-63]()

`PerpNegGuider` is the guider-based implementation. `Guider_PerpNeg` extends `comfy.samplers.CFGGuider`, stores positive, negative, and empty-negative conditioning, and keeps `cfg` and `neg_scale` as guider settings. Its `predict_noise` evaluates the three conditioning inputs in one `calc_cond_batch` call, applies registered pre-CFG functions, computes PerpNeg, and then applies registered post-CFG functions. The code can omit some conditioning passes under the stated optimization conditions—for example, when `neg_scale` is zero. [comfy_extras/nodes_perpneg.py:66-123]()

| Node or class | Role |
|---|---|
| `perp_neg` | Computes the PerpNeg combination from positive, negative, and unconditional predictions. [comfy_extras/nodes_perpneg.py:12-19]() |
| `PerpNeg` | Deprecated model-patching node that installs a CFG callback. [comfy_extras/nodes_perpneg.py:21-63]() |
| `Guider_PerpNeg` | `CFGGuider` subclass that evaluates positive, negative, and empty conditioning and applies PerpNeg. [comfy_extras/nodes_perpneg.py:66-123]() |
| `PerpNegGuider` | Exposes the guider through a node schema and configures its conditioning and scales. [comfy_extras/nodes_perpneg.py:125-151]() |

Sources: `comfy_extras/nodes_perpneg.py`

### Skip Layer Guidance (SLG)

SLG is in the requested scope, but no SLG node or implementation is present in the supplied file excerpts. Its node name, supported model architectures, layer-selection behavior, and sampling integration therefore cannot be documented here as verified implementation details.

Sources: No SLG implementation file was included in the supplied excerpts.

### Perturbed Attention Guidance (PAG)

`PerturbedAttentionGuidance.execute` clones the model and registers a sampler post-CFG callback. That callback creates model options with an `attn1` replacement at the `"middle"` UNet block, block ID `0`, then evaluates the positive conditioning through `calc_cond_batch`. The replacement function returns `v` directly, bypassing the ordinary attention computation for that patched call. The callback adds `(cond_pred - pag) * scale` to the CFG result; when `scale` is zero, it returns the original result. [comfy_extras/nodes_pag.py:13-57]()

Sources: `comfy_extras/nodes_pag.py`

---

## 4. Differential diffusion and InstructPix2Pix

Differential diffusion and InstructPix2Pix are included in the requested scope, but their implementation files are not present in the supplied excerpts. This page therefore does not assert how either technique modifies the denoising process, constructs masks, combines instruction and image conditioning, or registers sampler callbacks.

The available excerpts show related building blocks—conditioning entries with attached options, model cloning and callback registration for guidance nodes, and latent tensor operations—but they are not sufficient to establish the exact differential-diffusion or InstructPix2Pix data flow. [comfy_extras/nodes_cond.py:29-39](); [comfy_extras/nodes_sag.py:128-183](); [comfy_extras/nodes_perpneg.py:42-63](); [comfy_extras/nodes_latent.py:19-44]()

Sources: `comfy_extras/nodes_cond.py`, `comfy_extras/nodes_sag.py`, `comfy_extras/nodes_perpneg.py`, `comfy_extras/nodes_latent.py`

---

## 5. Latent-space manipulation relevant to conditioning workflows

The supplied latent nodes manipulate the `samples` tensor while copying the surrounding latent dictionary. `reshape_latent_to` bilinearly resizes spatial dimensions when they differ and, by default, repeats the batch to match the target batch size. [comfy_extras/nodes_latent.py:10-16]()

`LatentAdd`, `LatentSubtract`, and `LatentMultiply` perform elementwise arithmetic on latent samples. `LatentInterpolate` first reshapes the second latent to the first latent’s shape, normalizes both tensors by per-batch vector norms across channel dimension, interpolates the normalized tensors, then restores an interpolated norm. [comfy_extras/nodes_latent.py:19-44](); [comfy_extras/nodes_latent.py:46-95](); [comfy_extras/nodes_latent.py:97-134]()

These nodes operate on latent data, not conditioning embeddings. They may be composed with conditioning workflows, but the supplied code does not show them implementing regional prompting, inpainting, differential diffusion, or InstructPix2Pix. [comfy_extras/nodes_latent.py:19-44](); [comfy_extras/nodes_latent.py:97-134]()

Sources: `comfy_extras/nodes_latent.py`

---

## 6. Data-flow diagrams

### Diagram: Natural-language prompt to conditioning and sampler guidance code

```mermaid
flowchart LR
    Prompt["Natural-language text"] --> CLIPTextEncodeControlnet["CLIPTextEncodeControlnet.execute"]
    CLIPTextEncodeControlnet --> Tokenize["clip.tokenize"]
    Tokenize --> Encode["clip.encode_from_tokens"]
    Encode --> ControlnetOptions["cross_attn_controlnet and pooled_output_controlnet"]
    ControlnetOptions --> ConditioningEntry["conditioning entry: embedding and options"]
    ConditioningEntry --> PerpNegGuider["PerpNegGuider.execute"]
    PerpNegGuider --> Guider["Guider_PerpNeg.predict_noise"]
    Guider --> CalcBatch["comfy.samplers.calc_cond_batch"]
    CalcBatch --> PerpNeg["perp_neg"]
```

Sources: `comfy_extras/nodes_cond.py`, `comfy_extras/nodes_perpneg.py`

### Diagram: SAG and PAG model patches to post-CFG guidance

```mermaid
flowchart TD
    Model["Model input"] --> SAGExecute["SelfAttentionGuidance.execute"]
    SAGExecute --> CloneSAG["model.clone"]
    CloneSAG --> AttentionReplace["set_model_attn1_replace"]
    AttentionReplace --> Record["attn_and_record"]
    Record --> Similarity["attention_basic_with_sim"]
    Similarity --> AttentionMap["attn_scores"]
    AttentionMap --> BlurMap["create_blur_map"]
    BlurMap --> SAGPost["post_cfg_function"]
    SAGPost --> CondBatchSAG["comfy.samplers.calc_cond_batch"]

    Model --> PAGExecute["PerturbedAttentionGuidance.execute"]
    PAGExecute --> ClonePAG["model.clone"]
    ClonePAG --> PAGPost["set_model_sampler_post_cfg_function"]
    PAGPost --> ReplaceOptions["set_model_options_patch_replace"]
    ReplaceOptions --> Perturbed["perturbed_attention returns v"]
    Perturbed --> CondBatchPAG["comfy.samplers.calc_cond_batch"]
```

Sources: `comfy_extras/nodes_sag.py`, `comfy_extras/nodes_pag.py`

### Diagram: Conditioning serialization and reload

```mermaid
flowchart LR
    Conditioning["Conditioning entry"] --> Save["SaveConditioning.execute"]
    Save --> Split["conditioning tensor and options"]
    Split --> SafeTensors["safetensors.torch.save_file"]
    SafeTensors --> Loader["ConditioningLoader.execute"]
    Loader --> Metadata["conditioning_options metadata"]
    Loader --> Rebuild["Rebuild tensor lists from indexed keys"]
    Metadata --> Rebuild
    Rebuild --> Output["Single conditioning entry"]
```

Sources: `comfy_extras/nodes_cond.py`

---

## 7. Node and technique summary

| Technique or capability | Code entity | Verified behavior |
|---|---|---|
| ControlNet-related text conditioning | `CLIPTextEncodeControlnet` | Encodes text and adds `cross_attn_controlnet` and `pooled_output_controlnet` to copied conditioning options. [comfy_extras/nodes_cond.py:13-39]() |
| Conditioning persistence | `SaveConditioning`, `ConditioningLoader` | Saves and reloads a single conditioning entry with tensor options and scalar metadata. [comfy_extras/nodes_cond.py:67-95](); [comfy_extras/nodes_cond.py:97-134]() |
| T5 tokenizer configuration | `T5TokenizerOptions` | Clones a CLIP object and sets T5 minimum padding and length options. [comfy_extras/nodes_cond.py:41-65]() |
| Image-conditioned upscaling | `SD_4XUpscale_Conditioning` | Attaches a resized image and noise augmentation value to positive and negative conditioning entries, and returns a zero latent. [comfy_extras/nodes_sdupscale.py:7-50]() |
| Self-Attention Guidance | `SelfAttentionGuidance` | Records attention scores and uses a blurred unconditional prediction in a post-CFG adjustment. [comfy_extras/nodes_sag.py:110-183]() |
| Perpendicular Negative Guidance | `PerpNegGuider`, `Guider_PerpNeg` | Evaluates positive, negative, and empty conditioning and applies perpendicular-negative guidance. [comfy_extras/nodes_perpneg.py:66-151]() |
| Perturbed Attention Guidance | `PerturbedAttentionGuidance` | Replaces a middle-block `attn1` operation for an additional conditional prediction used in post-CFG guidance. [comfy_extras/nodes_pag.py:13-57]() |
| Regional prompting, inpainting, SLG, differential diffusion, InstructPix2Pix | Not present in supplied excerpts | Implementation details cannot be verified from the files provided. |

Sources: `comfy_extras/nodes_cond.py`, `comfy_extras/nodes_sdupscale.py`, `comfy_extras/nodes_sag.py`, `comfy_extras/nodes_perpneg.py`, `comfy_extras/nodes_pag.py`

---

# Page: Image and Video Processing

# Image and Video Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blueprints/.glsl/Color_Balance_15.frag](blueprints/.glsl/Color_Balance_15.frag)
- [blueprints/.glsl/Color_Curves_8.frag](blueprints/.glsl/Color_Curves_8.frag)
- [blueprints/Color Balance.json](blueprints/Color Balance.json)
- [blueprints/Color Curves.json](blueprints/Color Curves.json)
- [comfy/bg_removal_model.py](comfy/bg_removal_model.py)
- [comfy/ldm/lightricks/latent_upsampler.py](comfy/ldm/lightricks/latent_upsampler.py)
- [comfy_api/latest/_util/image_types.py](comfy_api/latest/_util/image_types.py)
- [comfy_extras/color_util.py](comfy_extras/color_util.py)
- [comfy_extras/nodes_align_your_steps.py](comfy_extras/nodes_align_your_steps.py)
- [comfy_extras/nodes_audio.py](comfy_extras/nodes_audio.py)
- [comfy_extras/nodes_bounding_boxes.py](comfy_extras/nodes_bounding_boxes.py)
- [comfy_extras/nodes_canny.py](comfy_extras/nodes_canny.py)
- [comfy_extras/nodes_color.py](comfy_extras/nodes_color.py)
- [comfy_extras/nodes_compositing.py](comfy_extras/nodes_compositing.py)
- [comfy_extras/nodes_glsl.py](comfy_extras/nodes_glsl.py)
- [comfy_extras/nodes_images.py](comfy_extras/nodes_images.py)
- [comfy_extras/nodes_json_prompt.py](comfy_extras/nodes_json_prompt.py)
- [comfy_extras/nodes_lt_upsampler.py](comfy_extras/nodes_lt_upsampler.py)
- [comfy_extras/nodes_mask.py](comfy_extras/nodes_mask.py)
- [comfy_extras/nodes_morphology.py](comfy_extras/nodes_morphology.py)
- [comfy_extras/nodes_painter.py](comfy_extras/nodes_painter.py)
- [comfy_extras/nodes_post_processing.py](comfy_extras/nodes_post_processing.py)
- [comfy_extras/nodes_preview_any.py](comfy_extras/nodes_preview_any.py)
- [comfy_extras/nodes_string.py](comfy_extras/nodes_string.py)
- [comfy_extras/nodes_upscale_model.py](comfy_extras/nodes_upscale_model.py)
- [node_helpers.py](node_helpers.py)
- [tests-unit/comfy_extras_test/__init__.py](tests-unit/comfy_extras_test/__init__.py)
- [tests-unit/comfy_extras_test/canny_alpha_test.py](tests-unit/comfy_extras_test/canny_alpha_test.py)
- [tests-unit/comfy_extras_test/image_blend_alpha_test.py](tests-unit/comfy_extras_test/image_blend_alpha_test.py)
- [tests-unit/comfy_extras_test/image_color_space_acescg_test.py](tests-unit/comfy_extras_test/image_color_space_acescg_test.py)
- [tests-unit/comfy_extras_test/image_quantize_alpha_test.py](tests-unit/comfy_extras_test/image_quantize_alpha_test.py)
- [tests-unit/comfy_extras_test/image_stitch_test.py](tests-unit/comfy_extras_test/image_stitch_test.py)
- [tests-unit/comfy_extras_test/nodes_bounding_boxes_test.py](tests-unit/comfy_extras_test/nodes_bounding_boxes_test.py)
- [tests-unit/comfy_extras_test/nodes_compositing_test.py](tests-unit/comfy_extras_test/nodes_compositing_test.py)
- [tests-unit/comfy_extras_test/nodes_preview_any_test.py](tests-unit/comfy_extras_test/nodes_preview_any_test.py)
- [tests-unit/comfy_extras_test/pad_image_test.py](tests-unit/comfy_extras_test/pad_image_test.py)
- [tests-unit/comfy_extras_test/rgb_yuv_alpha_test.py](tests-unit/comfy_extras_test/rgb_yuv_alpha_test.py)
- [tests-unit/comfy_extras_test/upscale_model_alpha_test.py](tests-unit/comfy_extras_test/upscale_model_alpha_test.py)

</details>



## Overview

This page documents the image, mask, compositing, audio, shader, upscaling, and utility-node implementations visible in this code cluster. It focuses on node schemas, tensor transformations, and the functions that connect user-facing node names to processing code. The supplied source excerpts do not expose the video-loading, video-saving, or frame-interpolation implementations, so those operations are not described here.

Sources: [comfy_extras/nodes_images.py:38-100](), [comfy_extras/nodes_audio.py:14-113](), [comfy_extras/nodes_post_processing.py:18-113](), [comfy_extras/nodes_mask.py:12-150](), [comfy_extras/nodes_glsl.py:72-109]()

---

## Data Structures and Node Interfaces

The processing nodes use ComfyUI’s schema-based `IO` types for inputs and outputs. The image-processing implementations shown use image tensors in batch-height-width-channel order at their node boundaries, while some internal operations switch to channel-first layout for PyTorch or Kornia operations. Masks are passed as `IO.Mask` values, and latent audio is represented by dictionaries containing a `"samples"` tensor and, where applicable, metadata such as `"type"` or `"downscale_ratio_temporal"`.

| Data or interface | Representation or behavior | Code reference |
|---|---|---|
| Image | Image nodes declare `IO.Image` inputs and outputs. Implementations index image tensors by batch, height, width, and channel dimensions. | [comfy_extras/nodes_images.py:48-65](), [comfy_extras/nodes_post_processing.py:27-52]() |
| Mask | `IO.Mask` inputs and outputs are used for channel extraction, color keying, and compositing. | [comfy_extras/nodes_mask.py:109-150]() |
| Latent audio | `EmptyLatentAudio` returns a dictionary with `"samples"`, `"type": "audio"`, and `"downscale_ratio_temporal"`. | [comfy_extras/nodes_audio.py:31-35]() |
| Audio waveform | Audio input is accessed through `"waveform"` and `"sample_rate"`; decoded audio is returned in the same form. | [comfy_extras/nodes_audio.py:82-94](), [comfy_extras/nodes_audio.py:99-113]() |
| Upscale model | `UpscaleModelLoader` returns an `ImageModelDescriptor` with a ComfyUI model patcher attached. | [comfy_extras/nodes_upscale_model.py:36-48]() |
| GLSL shader inputs | Shader constants define limits for image textures, uniforms, curve textures, and render outputs. | [comfy_extras/nodes_glsl.py:72-76]() |

Image layout is not fixed internally to a single convention: for example, `Blur.execute` changes an image from `[B,H,W,C]` to `[B,C,H,W]` for convolution, then changes it back before returning. `Canny.execute` and `Morphology.execute` also move the channel dimension before calling their image-processing operations. [comfy_extras/nodes_post_processing.py:102-113](), [comfy_extras/nodes_canny.py:31-35](), [comfy_extras/nodes_morphology.py:31-53]()

Sources: [comfy_extras/nodes_images.py:48-65](), [comfy_extras/nodes_audio.py:31-35](), [comfy_extras/nodes_audio.py:82-113](), [comfy_extras/nodes_mask.py:109-150](), [comfy_extras/nodes_upscale_model.py:36-48](), [comfy_extras/nodes_glsl.py:72-76](), [comfy_extras/nodes_post_processing.py:102-113](), [comfy_extras/nodes_canny.py:31-35](), [comfy_extras/nodes_morphology.py:31-53]()

---

## Image Cropping and Image-Processing Data Flow

`ImageCrop` and `ImageCropV2` expose image-transform nodes that crop by tensor slicing. `ImageCrop` accepts explicit `width`, `height`, `x`, and `y` inputs; `ImageCropV2` accepts a `BoundingBox` input and provides an intermediate preview output. Both clamp the crop origin to at least the last valid image coordinate, calculate the far edge from the requested dimensions, then slice the image tensor. [comfy_extras/nodes_images.py:38-65](), [comfy_extras/nodes_images.py:70-100]()

### Mapping User-Facing Nodes to Implementations

The diagram maps user-facing image operations to the concrete classes and functions shown in the supplied implementation excerpts.

```mermaid
flowchart LR
  subgraph NaturalLanguageSpace["Natural language space"]
    Crop["Crop image"]
    Blend["Blend images"]
    ConvertMask["Convert image to mask"]
    Upscale["Upscale image using model"]
    EncodeAudio["Encode audio"]
    DecodeAudio["Decode audio"]
  end

  subgraph CodeEntitySpace["Code entity space"]
    ImageCropV2["ImageCropV2.execute"]
    BlendExecute["Blend.execute"]
    ImageToMaskExecute["ImageToMask.execute"]
    UpscaleExecute["ImageUpscaleWithModel.execute"]
    VAEEncodeAudioExecute["VAEEncodeAudio.execute"]
    VAEDecodeAudioExecute["VAEDecodeAudio.execute"]
  end

  Crop --> ImageCropV2
  Blend --> BlendExecute
  ConvertMask --> ImageToMaskExecute
  Upscale --> UpscaleExecute
  EncodeAudio --> VAEEncodeAudioExecute
  DecodeAudio --> VAEDecodeAudioExecute
```

Sources: [comfy_extras/nodes_images.py:70-100](), [comfy_extras/nodes_post_processing.py:18-52](), [comfy_extras/nodes_mask.py:131-150](), [comfy_extras/nodes_upscale_model.py:53-109](), [comfy_extras/nodes_audio.py:67-94](), [comfy_extras/nodes_audio.py:116-133]()

---

## Image Filters and Post-Processing

### Blend Modes

`Blend` registers the `ImageBlend` node with a blend factor and one of six modes: `normal`, `multiply`, `screen`, `overlay`, `soft_light`, or `difference`. Its execution path first calls `node_helpers.image_alpha_fix`, moves the second image to the first image’s device, and resizes it with bicubic scaling and center cropping when the tensor shapes differ. It then applies the selected blend-mode function, interpolates between the first image and the mode result using `blend_factor`, clamps the output to `[0,1]`, and preserves the first image’s alpha channel when present. [comfy_extras/nodes_post_processing.py:18-52]()

`Blend.blend_mode` implements the mode-specific arithmetic. For example, `screen` computes `1 - (1 - img1) * (1 - img2)`, while `overlay` selects its arithmetic branch based on whether the first image is at or below `0.5`. `soft_light` uses the helper `Blend.g`. [comfy_extras/nodes_post_processing.py:54-73]()

### Blur

`Blur.execute` builds a normalized Gaussian kernel through `gaussian_kernel`, moves the image to the selected Torch device, converts to channel-first layout, reflect-pads the image, and applies grouped convolution so each channel is processed independently. The result is moved back to `[B,H,W,C]` and returned on the intermediate device. [comfy_extras/nodes_post_processing.py:74-78](), [comfy_extras/nodes_post_processing.py:80-113]()

### Quantization

`Quantize` exposes a color-count input and dithering options including Floyd–Steinberg and Bayer matrix sizes. The visible implementation begins by dropping any alpha channel (`image[..., :3]`), creates a PIL RGB image for each batch item, and creates a palette image using PIL quantization. The excerpt also defines `Quantize.bayer`, which constructs a normalized Bayer matrix, tiles it over the image, perturbs pixel values, and quantizes against the supplied palette. [comfy_extras/nodes_post_processing.py:116-168]()

### Edge Detection, Morphology, and Color Conversion

`Canny.execute` drops any alpha channel, converts the image to float32 on the selected Torch device, changes to channel-first layout, and calls Kornia’s `canny`. It returns the edge result as a three-channel image on the intermediate device and dtype. [comfy_extras/nodes_canny.py:9-35]()

`Morphology.execute` creates a square kernel of ones and dispatches the selected operation to Kornia: erosion, dilation, opening, closing, gradient, top-hat, or bottom-hat. It moves the image to channel-first layout for processing and returns it in channel-last layout. [comfy_extras/nodes_morphology.py:10-53]()

`ImageRGBToYUV.execute` trims inputs to three channels, converts channel-last RGB to channel-first form for `kornia.color.rgb_to_ycbcr`, and returns the three components as separate image outputs. `ImageYUVToRGB.execute` averages the first three channels of each supplied component image, concatenates those values, and calls `kornia.color.ycbcr_to_rgb`. [comfy_extras/nodes_morphology.py:56-78](), [comfy_extras/nodes_morphology.py:80-102]()

Sources: [comfy_extras/nodes_post_processing.py:18-73](), [comfy_extras/nodes_post_processing.py:74-113](), [comfy_extras/nodes_post_processing.py:116-168](), [comfy_extras/nodes_canny.py:9-35](), [comfy_extras/nodes_morphology.py:10-53](), [comfy_extras/nodes_morphology.py:56-102]()

---

## Masks and Compositing

### Mask Conversion

`ImageToMask` selects one of the image’s red, green, blue, or alpha channels and returns that channel as a mask. `MaskToImage` reshapes a mask into a single-channel image layout, moves the channel dimension to the end, and expands it to three channels. `ImageColorToMask` converts clamped RGB values into packed integer color values and compares each pixel against the requested integer color to produce a float mask. [comfy_extras/nodes_mask.py:109-150](), [comfy_extras/nodes_mask.py:155-174]()

### Masked Image and Latent Compositing

The shared `composite` helper supports both image and latent compositing. It moves the source to the destination device, optionally resizes it, repeats it to match the destination batch size, and clamps placement coordinates. The `multiplier` parameter translates coordinate values into the appropriate spatial scale; image compositing passes `1`, while latent compositing passes `8`. If no mask is supplied, the helper creates an all-ones mask. Otherwise, it resizes the mask to the source dimensions and repeats it to match the batch. It then blends visible source and destination regions using the mask and inverse mask. [comfy_extras/nodes_mask.py:12-47]()

`LatentCompositeMasked.execute` copies the destination dictionary, clones its `"samples"` tensor, and writes the result of `composite` into the copied latent. `ImageCompositeMasked.execute` first fixes source/destination alpha-channel compatibility with `node_helpers.image_alpha_fix`, changes images to channel-first layout for `composite`, and changes the output back to channel-last layout. [comfy_extras/nodes_mask.py:50-77](), [comfy_extras/nodes_mask.py:80-107](), [node_helpers.py:85-91]()

### Porter-Duff Compositing

`PorterDuffMode` lists 18 operations, including `SRC_OVER`, `DST_IN`, `XOR`, `MULTIPLY`, and `SCREEN`. `porter_duff_composite` converts masks to alpha values, premultiplies source and destination images, computes the output image and alpha according to the selected operation, unpremultiplies the result when output alpha is nonzero, clamps the image, and converts alpha back to mask form. [comfy_extras/nodes_compositing.py:11-29](), [comfy_extras/nodes_compositing.py:32-105]()

`PorterDuffImageComposite.execute` processes the minimum batch length across its four inputs. It asserts that source and destination channel counts match, resizes mismatched source images and alpha inputs with bicubic scaling, and applies the requested mode per batch item. [comfy_extras/nodes_compositing.py:108-154]()

### Compositing Data Flow

```mermaid
flowchart TD
  ImageInputs["Image inputs"] --> AlphaFix["node_helpers.image_alpha_fix"]
  AlphaFix --> ImageComposite["ImageCompositeMasked.execute"]
  MaskInput["Optional IO.Mask"] --> Composite["nodes_mask.composite"]
  ImageComposite --> Composite
  LatentInputs["Latent destination and source"] --> LatentComposite["LatentCompositeMasked.execute"]
  LatentComposite --> Composite
  Composite --> CompositeOutput["Masked image or latent output"]

  PorterDuffInputs["Source and destination image plus masks"] --> PorterDuffExecute["PorterDuffImageComposite.execute"]
  PorterDuffExecute --> PorterDuffMath["porter_duff_composite"]
  PorterDuffMath --> PorterDuffOutput["Image and mask outputs"]
```

Sources: [comfy_extras/nodes_mask.py:12-47](), [comfy_extras/nodes_mask.py:50-107](), [comfy_extras/nodes_compositing.py:32-105](), [comfy_extras/nodes_compositing.py:108-154](), [node_helpers.py:85-91]()

---

## Audio Handling

### Empty Audio Latents and Conditioning

`EmptyLatentAudio.execute` calculates the latent length from the requested seconds using a 44.1 kHz rate and temporal downscale ratio of 2048, rounds the result to an even length, and creates a zero tensor with shape `[batch_size, 64, length]` on the intermediate device. Its output dictionary includes `"samples"`, `"type": "audio"`, and `"downscale_ratio_temporal": 2048`. [comfy_extras/nodes_audio.py:14-37]()

`ConditioningStableAudio.execute` adds `seconds_start` and `seconds_total` values to both positive and negative conditioning entries using `node_helpers.conditioning_set_values`. That helper copies each conditioning entry’s metadata dictionary before applying the requested values. [comfy_extras/nodes_audio.py:40-64](), [node_helpers.py:9-23]()

### Audio VAE Encoding and Decoding

`VAEEncodeAudio.execute` rejects a missing audio input, compares the audio sample rate with the VAE’s `audio_sample_rate`, and resamples the waveform when they differ. It moves the waveform channel dimension to the end before calling `vae.encode`, then returns the encoded tensor under `"samples"`. [comfy_extras/nodes_audio.py:67-96]()

The utility `vae_decode_audio` unwraps nested latent samples when necessary and selects tiled or untiled decoding. It moves the decoded waveform into channel-first layout, normalizes its standard deviation with a minimum divisor of `1.0`, and returns the waveform with a sample rate chosen from the latent metadata or the VAE’s output/sample-rate attributes. `VAEDecodeAudio.execute` delegates to this helper. [comfy_extras/nodes_audio.py:99-135]()

### Audio Latent Inspection

`GetAudioLatentSize.execute` unwraps nested samples and determines batch size, latent length, and audio-channel count from the tensor rank. For four-dimensional samples, it reads an explicit audio-channel dimension; otherwise it reports one audio channel. If a unique node ID is available, it sends the dimensions through `PromptServer.instance.send_progress_text`. [comfy_extras/nodes_audio.py:138-174]()

### Audio Processing Flow

```mermaid
flowchart LR
  AudioInput["IO.Audio waveform and sample_rate"] --> Encode["VAEEncodeAudio.execute"]
  Encode --> Resample["comfy.audio.resample when rates differ"]
  Resample --> VAEEncode["vae.encode"]
  VAEEncode --> Latent["Latent samples"]

  Latent --> Decode["VAEDecodeAudio.execute"]
  Decode --> DecodeHelper["vae_decode_audio"]
  DecodeHelper --> TiledChoice["vae.decode or vae.decode_tiled"]
  TiledChoice --> Waveform["waveform and sample_rate"]
```

Sources: [comfy_extras/nodes_audio.py:67-113](), [comfy_extras/nodes_audio.py:116-135]()

---

## GLSL Shaders and GPU Acceleration

`nodes_glsl.py` preloads ANGLE’s EGL and GLES libraries before importing PyOpenGL. The setup sets `PYOPENGL_PLATFORM` to `egl`, disables OpenGL acceleration, and patches `ctypes.util.find_library` on platforms other than Linux so EGL and GLES lookups can resolve to the ANGLE library paths. [comfy_extras/nodes_glsl.py:19-64]()

`_get_egl_display` first tries the default EGL display. If that is unavailable, it tries the configured surfaceless and ANGLE Vulkan platform strategies, recording failures and raising a diagnostic `RuntimeError` if no display initializes. [comfy_extras/nodes_glsl.py:149-194]()

The shader module defines limits of five image inputs, twenty float/integer uniforms, ten boolean uniforms, four curve textures, and four outputs. Its vertex shader uses `gl_VertexID` to draw a full-screen triangle without a vertex buffer, while the default fragment shader samples `u_image0` and writes to `fragColor0`. [comfy_extras/nodes_glsl.py:72-109]()

Sources: [comfy_extras/nodes_glsl.py:19-64](), [comfy_extras/nodes_glsl.py:72-109](), [comfy_extras/nodes_glsl.py:149-194]()

---

## Model-Based Image Upscaling

`UpscaleModelLoader.execute` resolves the selected file from the `upscale_models` folder, loads its state dictionary, removes a `module.` prefix for a recognized key pattern, and passes the weights to `spandrel.ModelLoader`. It rejects results that are not an `ImageModelDescriptor`, then attaches a `CoreModelPatcher` configured with load and offload devices. [comfy_extras/nodes_upscale_model.py:21-50]()

`ImageUpscaleWithModel.execute` separates an alpha channel when present, estimates required memory, and loads the model through `model_management.load_models_gpu`. It moves the image to channel-first layout and performs tiled scaling with an initial tile size of 512 and overlap of 32. If an exception is recognized as an out-of-memory condition, the tile size is halved and processing is retried until the tile would be smaller than 128. The result is clamped, moved back to channel-last layout, converted to the intermediate dtype, and—if the input had alpha—the alpha is resized and reattached. [comfy_extras/nodes_upscale_model.py:53-111]()

Sources: [comfy_extras/nodes_upscale_model.py:21-50](), [comfy_extras/nodes_upscale_model.py:53-111]()

---

## Utility Nodes

### Text Formatting and Transformation

`StringFormat` creates an autogrowing set of named values and formats the supplied `f_string` with Python’s string-format operation. The other visible string nodes include `StringConcatenate`, `StringSubstring`, `StringLength`, `CaseConverter`, `StringTrim`, and `StringReplace`; their execute methods respectively join two strings, slice a string, return its length, change case, trim whitespace, and replace a substring. [comfy_extras/nodes_string.py:9-36](), [comfy_extras/nodes_string.py:39-59](), [comfy_extras/nodes_string.py:62-103](), [comfy_extras/nodes_string.py:106-190]()

### Arbitrary-Value Preview

`PreviewAny` is a legacy-style node that accepts `IO.ANY`, returns a string, and is marked as an output node. It displays strings directly, converts scalar values with `str`, attempts indented JSON serialization for other values, and falls back to `str` or a diagnostic message if serialization fails. Its result is included in both the UI text output and the returned result tuple. [comfy_extras/nodes_preview_any.py:8-40]()

Sources: [comfy_extras/nodes_string.py:9-36](), [comfy_extras/nodes_string.py:39-59](), [comfy_extras/nodes_string.py:62-103](), [comfy_extras/nodes_string.py:106-190](), [comfy_extras/nodes_preview_any.py:8-40]()

---

## Scope Notes: Video and Frame Interpolation

The supplied excerpts do not include the implementations of video loading, video encoding/saving, frame selection from a video batch, or frame interpolation. Although the provided file inventory names additional video-related files, their contents are not included here; implementation details for those operations therefore cannot be established from the available source excerpts.

Sources: [comfy_extras/nodes_images.py:1-178]()

---

## Summary

- Image nodes use schema-defined `IO.Image` and `IO.Mask` interfaces, with implementations that commonly transform between channel-last and channel-first tensor layouts. [comfy_extras/nodes_images.py:38-100](), [comfy_extras/nodes_post_processing.py:102-113]()
- Image filters shown here include blend modes, Gaussian blur, palette quantization, Canny edge detection, morphology, and RGB/YUV conversion. [comfy_extras/nodes_post_processing.py:18-168](), [comfy_extras/nodes_canny.py:9-35](), [comfy_extras/nodes_morphology.py:10-102]()
- Masked compositing shares a helper for image and latent inputs; Porter-Duff compositing provides a separate alpha-based operation set. [comfy_extras/nodes_mask.py:12-107](), [comfy_extras/nodes_compositing.py:11-154]()
- Audio nodes create audio latents, modify conditioning metadata, encode and decode waveforms with a VAE, and inspect latent dimensions. [comfy_extras/nodes_audio.py:14-174]()
- GLSL support initializes EGL through ANGLE and defines a full-screen shader path with bounded texture, uniform, curve, and output counts. [comfy_extras/nodes_glsl.py:19-109]()
- Model-based upscaling uses `spandrel`, tiled processing, and tile-size reduction on recognized out-of-memory failures. [comfy_extras/nodes_upscale_model.py:21-109]()
- The shown utility nodes include string formatting and transformation plus arbitrary-value text preview. [comfy_extras/nodes_string.py:9-190](), [comfy_extras/nodes_preview_any.py:8-40]()
- Video I/O and frame interpolation are outside the visible implementation excerpts and are intentionally not specified here. [comfy_extras/nodes_images.py:1-178]()

Sources: [comfy_extras/nodes_images.py:38-100](), [comfy_extras/nodes_post_processing.py:18-168](), [comfy_extras/nodes_mask.py:12-150](), [comfy_extras/nodes_compositing.py:11-154](), [comfy_extras/nodes_audio.py:14-174](), [comfy_extras/nodes_glsl.py:19-109](), [comfy_extras/nodes_upscale_model.py:21-109](), [comfy_extras/nodes_string.py:9-190](), [comfy_extras/nodes_preview_any.py:8-40]()

---

# Page: Extension and Customization

# Extension and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [custom_nodes/example_node.py.example](custom_nodes/example_node.py.example)

</details>



## Purpose and scope

This section introduces the extension points available to developers and links to focused child pages for their implementation details. The supplied example demonstrates a V3 node built with `ComfyNode`, an extension that returns nodes through `get_node_list()`, an asynchronous `comfy_entrypoint()`, and an optional HTTP route. [custom_nodes/example_node.py.example:3-6](), [custom_nodes/example_node.py.example:112-130]()

Sources: [custom_nodes/example_node.py.example:3-6](), [custom_nodes/example_node.py.example:112-130]()

## Extension architecture overview

An extension can expose node classes through `ComfyExtension.get_node_list()`. Each node describes its interface in `define_schema()` and implements its work in `execute()`. The example also shows lazy inputs controlled by `check_lazy_status()` and an optional `PromptServer` route. [custom_nodes/example_node.py.example:21-64](), [custom_nodes/example_node.py.example:66-94](), [custom_nodes/example_node.py.example:112-130]()

**From extension entry point to node execution**

```mermaid
flowchart LR
    Entry["comfy_entrypoint()"] --> Extension["ExampleExtension"]
    Extension --> NodeList["get_node_list()"]
    NodeList --> Node["Example: ComfyNode"]
    Node --> Schema["define_schema(): io.Schema"]
    Node --> Execute["execute(): io.NodeOutput"]
```

Sources: [custom_nodes/example_node.py.example:3-6](), [custom_nodes/example_node.py.example:21-64](), [custom_nodes/example_node.py.example:84-94](), [custom_nodes/example_node.py.example:121-130]()

The example’s schema connects familiar node concepts—image and scalar inputs, a combo selector, and an image output—to code entities such as `io.Image.Input`, `io.Int.Input`, `io.Combo.Input`, and `io.Image.Output`. For the full range of I/O patterns, see [Advanced Input Types](#6.4). [custom_nodes/example_node.py.example:29-64]()

**Node interface concepts mapped to code entities**

```mermaid
flowchart LR
    UserInput["Image input"] --> ImageInput["io.Image.Input"]
    UserInput --> ScalarInput["io.Int.Input"]
    UserInput --> ChoiceInput["io.Combo.Input"]
    Interface["Node interface"] --> Schema["io.Schema"]
    Schema --> Output["io.Image.Output"]
    Output --> Result["io.NodeOutput"]
```

Sources: [custom_nodes/example_node.py.example:29-64](), [custom_nodes/example_node.py.example:84-94]()

## Extension points

| Extension concern | Example code entity | Further reading |
|---|---|---|
| Defining a node and its interface | `ComfyNode`, `define_schema()`, `execute()` [custom_nodes/example_node.py.example:6-6](), [custom_nodes/example_node.py.example:21-64](), [custom_nodes/example_node.py.example:84-94]() | [Creating Custom Nodes](#6.1) |
| Bundling and exposing nodes | `ComfyExtension`, `get_node_list()`, `comfy_entrypoint()` [custom_nodes/example_node.py.example:121-130]() | [Built-in Extension Nodes](#6.2) |
| Adding an HTTP route | `PromptServer.instance.routes.get()` [custom_nodes/example_node.py.example:112-118]() | [External API Integration](#6.3) |
| Deferring input evaluation | `lazy=True`, `check_lazy_status()` [custom_nodes/example_node.py.example:35-59](), [custom_nodes/example_node.py.example:66-82]() | [Advanced Input Types](#6.4) |
| Extending caching | Not demonstrated in the supplied example | [Cache Provider System](#6.5) |

Sources: [custom_nodes/example_node.py.example:6-6](), [custom_nodes/example_node.py.example:21-64](), [custom_nodes/example_node.py.example:66-94](), [custom_nodes/example_node.py.example:112-130]()

## Child pages

- **[Creating Custom Nodes](#6.1)** — Learn how to define node schemas, implement execution, and register node classes. The example shows `io.Schema`, `io.NodeOutput`, and `get_node_list()`. [custom_nodes/example_node.py.example:21-64](), [custom_nodes/example_node.py.example:84-94](), [custom_nodes/example_node.py.example:121-130]()
- **[Built-in Extension Nodes](#6.2)** — Explore built-in node collections and the blueprints system.
- **[External API Integration](#6.3)** — Explore patterns for connecting nodes to external services; the example illustrates an extension route registered on `PromptServer`. [custom_nodes/example_node.py.example:112-118]()
- **[Advanced Input Types](#6.4)** — Explore richer I/O patterns. The example provides a starting point with typed inputs, configurable options, and lazy evaluation. [custom_nodes/example_node.py.example:29-59](), [custom_nodes/example_node.py.example:66-82]()
- **[Cache Provider System](#6.5)** — Explore the cache-provider interface and integration options.

Sources: [custom_nodes/example_node.py.example:21-64](), [custom_nodes/example_node.py.example:66-82](), [custom_nodes/example_node.py.example:112-130]()

---

# Page: Creating Custom Nodes

# Creating Custom Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [api_server/routes/internal/internal_routes.py](api_server/routes/internal/internal_routes.py)
- [comfy/comfy_types/node_typing.py](comfy/comfy_types/node_typing.py)
- [comfy_api/latest/_io.py](comfy_api/latest/_io.py)
- [comfy_config/config_parser.py](comfy_config/config_parser.py)
- [comfy_config/types.py](comfy_config/types.py)
- [comfy_extras/nodes_camera.py](comfy_extras/nodes_camera.py)
- [comfy_extras/nodes_gaussian_splat.py](comfy_extras/nodes_gaussian_splat.py)
- [custom_nodes/example_node.py.example](custom_nodes/example_node.py.example)
- [tests-unit/comfy_api_test/io_dynamic_group_test.py](tests-unit/comfy_api_test/io_dynamic_group_test.py)
- [tests-unit/execution_test/dynamic_group_test.py](tests-unit/execution_test/dynamic_group_test.py)

</details>



## Purpose and scope

This page explains how to define a custom node with the V3 API: subclass `io.ComfyNode`, describe its interface with `io.Schema` and typed inputs and outputs, implement `execute()`, and make the node available through a `ComfyExtension`. The supplied example uses the extension entrypoint pattern; it does not show registration through `NODE_CLASS_MAPPINGS`. [custom_nodes/example_node.py.example:3-6]()[custom_nodes/example_node.py.example:121-130]()

Sources: `custom_nodes/example_node.py.example:3-6,121-130`

---

## Core Architecture of Custom Nodes

A node class brings together an interface definition and its computation. In the example, `Example` subclasses `io.ComfyNode`, `define_schema()` returns an `io.Schema`, and `execute()` returns an `io.NodeOutput`. [custom_nodes/example_node.py.example:6-6]()[custom_nodes/example_node.py.example:21-64]()[custom_nodes/example_node.py.example:84-94]()

The schema describes the node identifier, UI label, category, inputs, and outputs. Its input and output declarations use typed IO classes such as `io.Image.Input`, `io.Int.Input`, and `io.Image.Output`. [custom_nodes/example_node.py.example:29-64]()

**Natural-language concepts mapped to code entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Concept["A workflow operation"]
        Interface["Inputs and outputs"]
        Behavior["Processing behavior"]
        Result["Values returned to the workflow"]
    end
    subgraph "Code Entity Space"
        Node["Example"]
        Base["io.ComfyNode"]
        Schema["define_schema"]
        Types["io.Image.Input and io.Image.Output"]
        Execute["execute"]
        Output["io.NodeOutput"]
    end
    Concept --> Node
    Node --> Base
    Interface --> Schema
    Schema --> Types
    Behavior --> Execute
    Result --> Output
    Node --> Schema
    Node --> Execute
```

Sources: `custom_nodes/example_node.py.example:6-6,21-64,84-94`

| Component | Role in the example |
|---|---|
| `io.ComfyNode` | Base class of the node. [custom_nodes/example_node.py.example:3-6]() |
| `define_schema()` | Declares node metadata, inputs, and outputs. [custom_nodes/example_node.py.example:21-64]() |
| Typed IO classes | Declare input and output types, with input options where applicable. [custom_nodes/example_node.py.example:33-64]() |
| `execute()` | Implements the node’s work and returns an `io.NodeOutput`. [custom_nodes/example_node.py.example:84-94]() |
| `ComfyExtension` | Provides a node list through `get_node_list()`. [custom_nodes/example_node.py.example:121-127]() |

Sources: `custom_nodes/example_node.py.example:3-6,21-64,84-94,121-127`

---

## Basic Node Class Structure

The supplied example is the reference implementation for the basic V3 node shape: it declares an `Example` class deriving from `io.ComfyNode`, supplies a class method `define_schema()`, and implements a class method `execute()`. [custom_nodes/example_node.py.example:3-6,21-22,84-85]()

The example’s schema includes an image input, integer and float inputs, a combo input, and a string input, with an image output. Its execution method optionally prints input values, inverts the image tensor with `1.0 - image`, and returns that result wrapped in `io.NodeOutput`. [custom_nodes/example_node.py.example:33-64,85-94]()

When implementing a node, keep the schema and execution signature aligned: the example’s `execute()` parameters correspond to the declared input names. The example also demonstrates defaults and UI configuration on widget inputs, including numeric bounds, steps, display mode, and multiline text configuration. [custom_nodes/example_node.py.example:35-59,85-85]()

Sources: `custom_nodes/example_node.py.example:3-6,21-64,85-94`

---

## Registering Custom Nodes via Extensions

The supplied V3 registration example defines `ExampleExtension` as a subclass of `ComfyExtension`. Its asynchronous `get_node_list()` method returns the node classes made available by that extension. [custom_nodes/example_node.py.example:121-127]()

The module-level asynchronous `comfy_entrypoint()` returns an extension instance. The example’s comment identifies this as the entrypoint ComfyUI calls to load the extension and its nodes. [custom_nodes/example_node.py.example:129-130]()

This is the registration mechanism demonstrated by the provided V3 example. It does not demonstrate `NODE_CLASS_MAPPINGS`; use the extension pattern shown here when following this example. [custom_nodes/example_node.py.example:121-130]()

**Natural-language registration flow mapped to code entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Define["Define a node"]
        Collect["Expose node classes"]
        Load["Provide extension entrypoint"]
    end
    subgraph "Code Entity Space"
        Example["Example"]
        Extension["ExampleExtension"]
        NodeList["get_node_list"]
        Entrypoint["comfy_entrypoint"]
        Return["ExampleExtension instance"]
    end
    Define --> Example
    Collect --> Extension
    Collect --> NodeList
    NodeList --> Example
    Load --> Entrypoint
    Entrypoint --> Return
    Return --> Extension
```

Sources: `custom_nodes/example_node.py.example:6-6,121-130`

---

## Defining Node Schema with `io.Schema`

`define_schema()` returns an `io.Schema` that describes the node’s interface. The example sets `node_id`, `display_name`, and `category`, then supplies lists of `inputs` and `outputs`. [custom_nodes/example_node.py.example:21-34,60-64]()

| Schema entry | Example usage |
|---|---|
| `node_id` | `"Example"` identifies the node in the schema. [custom_nodes/example_node.py.example:29-31]() |
| `display_name` | `"Example Node"` is the human-readable name shown in the schema. [custom_nodes/example_node.py.example:29-32]() |
| `category` | `"Example"` places the node in a category. [custom_nodes/example_node.py.example:29-33]() |
| `inputs` | The example declares typed image, integer, float, combo, and string inputs. [custom_nodes/example_node.py.example:33-60]() |
| `outputs` | The example declares an image output. [custom_nodes/example_node.py.example:61-64]() |

The V3 `Input` base class stores properties including the input `id`, display name, whether it is optional, tooltip, lazy-evaluation flag, raw-link flag, and advanced flag; its `as_dict()` method serializes these properties and any extra dictionary entries. [comfy_api/latest/_io.py:160-183]() The sample uses input-specific options such as `min`, `max`, `step`, `default`, `round`, and `multiline`. [custom_nodes/example_node.py.example:35-59]()

Sources: `custom_nodes/example_node.py.example:21-64` `comfy_api/latest/_io.py:160-183`

---

## Input and Output Types Overview

The example uses `io.Image`, `io.Int`, `io.Float`, `io.Combo`, and `io.String` for its schema. The core legacy typing module separately defines an `IO` string enum containing names such as `STRING`, `IMAGE`, `MASK`, `LATENT`, `BOOLEAN`, `INT`, `FLOAT`, `COMBO`, `CONDITIONING`, `MODEL`, `AUDIO`, and `VIDEO`. [custom_nodes/example_node.py.example:33-64]()[comfy/comfy_types/node_typing.py:16-52]()

These names indicate the available type vocabulary in the cited typing module; the provided files do not define the runtime value shapes for each type. For custom node interfaces, use the corresponding V3 IO classes in the schema, as the example does. [comfy/comfy_types/node_typing.py:16-63]()[custom_nodes/example_node.py.example:33-64]()

| Category | Types shown in the supplied files |
|---|---|
| Widget-style values in the example | `io.Int`, `io.Float`, `io.Combo`, `io.String` [custom_nodes/example_node.py.example:35-59]() |
| Data/socket values in the example | `io.Image` [custom_nodes/example_node.py.example:34,62-63]() |
| Names in the legacy `IO` enum | `STRING`, `IMAGE`, `MASK`, `LATENT`, `BOOLEAN`, `INT`, `FLOAT`, `COMBO`, `CONDITIONING`, `MODEL`, `AUDIO`, `VIDEO`, and others [comfy/comfy_types/node_typing.py:16-63]() |

Sources: `custom_nodes/example_node.py.example:33-64` `comfy/comfy_types/node_typing.py:16-63`

---

## Implementing Node Logic with `execute()`

`execute()` is the example node’s computation method. It is a class method, accepts the inputs by name, and returns an `io.NodeOutput`. [custom_nodes/example_node.py.example:84-94]()

In the example, `print_to_screen` controls whether the method prints the string, integer, and float inputs. The method then computes `1.0 - image` and returns the processed image. [custom_nodes/example_node.py.example:85-94]()

The provided example establishes the return pattern for its single image output. The supplied files do not document multiple-output or UI-update return conventions, so those behaviors are not specified here. [custom_nodes/example_node.py.example:61-64,84-94]()

Sources: `custom_nodes/example_node.py.example:61-64,84-94`

---

## Lazy Evaluation Support

The example marks `int_field`, `float_field`, and `string_field` as lazy inputs in the schema. [custom_nodes/example_node.py.example:35-59]() It implements `check_lazy_status()` to decide which of those inputs must be evaluated: when `print_to_screen` is enabled it returns their names; otherwise it returns an empty list. [custom_nodes/example_node.py.example:66-82]()

The example documents that `check_lazy_status()` is called when lazy inputs remain unevaluated, that unevaluated values are passed as `None`, and that the method may be called again after requested values become available. [custom_nodes/example_node.py.example:67-78]()

Sources: `custom_nodes/example_node.py.example:35-59,66-82`

---

## Advanced Input Patterns with Dynamic Types

The supplied example uses `io.DynamicCombo.Input` to define a mode-dependent interface. `CreateCameraInfo` declares options such as `"orbit"`, `"look_at"`, and `"quaternion"`, each with its own input definitions. [comfy_extras/nodes_camera.py:10-46]()

Its `execute()` method reads the selected option from `mode["mode"]` and uses the corresponding fields to construct camera information. This illustrates that dynamic input structures can be represented as a nested value rather than a flat scalar input. [comfy_extras/nodes_camera.py:65-81]()

The supplied tests exercise internal dynamic-group machinery, but explicitly verify that `DynamicGroup` and `_DynamicGroup` are not exported for node authors. They are therefore not presented here as a public authoring API. [tests-unit/comfy_api_test/io_dynamic_group_test.py:8-12]()

Sources: `comfy_extras/nodes_camera.py:10-46,65-81` `tests-unit/comfy_api_test/io_dynamic_group_test.py:8-12`

---

## Adding Custom API Endpoints

The example registers an HTTP GET route on `PromptServer.instance.routes` at `/hello`. The asynchronous handler returns a JSON response containing `"hello"`. [custom_nodes/example_node.py.example:112-118]()

This route is a separate extension capability from the node schema and execution method; the example places it in the same module as the node and extension definitions. [custom_nodes/example_node.py.example:112-130]()

Sources: `custom_nodes/example_node.py.example:112-130`

---

## Summary Diagram: Creating a Custom Node from Concept to Code

```mermaid
graph TD
    Concept["Workflow operation"]
    SchemaDesign["Declare interface"]
    Logic["Implement computation"]
    Extension["Expose node through extension"]
    Entry["Return extension from entrypoint"]
    Workflow["Use node in a workflow"]
    Node["io.ComfyNode subclass"]
    Schema["define_schema"]
    Input["Typed IO Input classes"]
    OutputType["Typed IO Output classes"]
    Execute["execute"]
    NodeOutput["io.NodeOutput"]
    GetNodeList["get_node_list"]
    Entrypoint["comfy_entrypoint"]

    Concept --> SchemaDesign
    SchemaDesign --> Logic
    Logic --> Extension
    Extension --> Entry
    Entry --> Workflow
    SchemaDesign -.-> Node
    SchemaDesign -.-> Schema
    Schema -.-> Input
    Schema -.-> OutputType
    Logic -.-> Execute
    Execute -.-> NodeOutput
    Extension -.-> GetNodeList
    Entry -.-> Entrypoint
```

Sources: `custom_nodes/example_node.py.example:6-6,21-64,84-94,121-130`

---

## Summary

A V3 custom node follows the pattern shown by the supplied example:

1. Subclass `io.ComfyNode`. [custom_nodes/example_node.py.example:3-6]()
2. Define `define_schema()` with a node identifier, metadata, typed inputs, and typed outputs. [custom_nodes/example_node.py.example:21-64]()
3. Implement `execute()` and return its output through `io.NodeOutput`. [custom_nodes/example_node.py.example:84-94]()
4. Add `check_lazy_status()` when lazy inputs need conditional evaluation. [custom_nodes/example_node.py.example:35-59,66-82]()
5. Expose the class through `ComfyExtension.get_node_list()` and return the extension from `comfy_entrypoint()`. [custom_nodes/example_node.py.example:121-130]()

The provided registration example uses the V3 extension entrypoint. It does not show `NODE_CLASS_MAPPINGS`. [custom_nodes/example_node.py.example:121-130]()

Sources: `custom_nodes/example_node.py.example:3-6,21-64,35-59,66-94,121-130`

---

# Page: Built-in Extension Nodes

# Built-in Extension Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blueprints/.glsl/Color_Balance_15.frag](blueprints/.glsl/Color_Balance_15.frag)
- [blueprints/.glsl/Color_Curves_8.frag](blueprints/.glsl/Color_Curves_8.frag)
- [blueprints/Color Balance.json](blueprints/Color Balance.json)
- [blueprints/Color Curves.json](blueprints/Color Curves.json)
- [comfy_api/latest/_util/image_types.py](comfy_api/latest/_util/image_types.py)
- [comfy_extras/nodes_audio.py](comfy_extras/nodes_audio.py)
- [comfy_extras/nodes_glsl.py](comfy_extras/nodes_glsl.py)
- [comfy_extras/nodes_images.py](comfy_extras/nodes_images.py)
- [comfy_extras/nodes_model_merging.py](comfy_extras/nodes_model_merging.py)
- [comfy_extras/nodes_model_merging_model_specific.py](comfy_extras/nodes_model_merging_model_specific.py)
- [comfy_extras/nodes_painter.py](comfy_extras/nodes_painter.py)
- [tests-unit/comfy_extras_test/__init__.py](tests-unit/comfy_extras_test/__init__.py)
- [tests-unit/comfy_extras_test/image_color_space_acescg_test.py](tests-unit/comfy_extras_test/image_color_space_acescg_test.py)
- [tests-unit/comfy_extras_test/image_stitch_test.py](tests-unit/comfy_extras_test/image_stitch_test.py)
- [tests-unit/comfy_extras_test/pad_image_test.py](tests-unit/comfy_extras_test/pad_image_test.py)

</details>



## Purpose and Scope

This page documents built-in node implementations and workflow templates in the supplied `comfy_extras` and `blueprints` files. The available source excerpts cover audio latent operations, image cropping and mask-based crop preparation, model merging, the `Painter` node, GLSL setup, and the Color Curves blueprint. They do not include the implementations needed to describe video-node or 3D-node collections, or the advanced sampler collection, in technical detail. [comfy_extras/nodes_audio.py:14-173](), [comfy_extras/nodes_images.py:38-178](), [comfy_extras/nodes_model_merging.py:14-169](), [comfy_extras/nodes_painter.py:24-126](), [comfy_extras/nodes_glsl.py:19-75](), [blueprints/Color Curves.json:1-127]()

The documented implementations show two node styles: V3 nodes declaring schemas with `IO.ComfyNode` or `io.ComfyNode`, and legacy model-merging nodes declaring `INPUT_TYPES`, `RETURN_TYPES`, and `FUNCTION`. The `Painter` implementation also shows extension registration through `ComfyExtension.get_node_list()` and `comfy_entrypoint()`. [comfy_extras/nodes_audio.py:14-35](), [comfy_extras/nodes_images.py:38-65](), [comfy_extras/nodes_model_merging.py:14-31](), [comfy_extras/nodes_painter.py:24-126]()

Sources: [comfy_extras/nodes_audio.py:14-173](), [comfy_extras/nodes_images.py:38-178](), [comfy_extras/nodes_model_merging.py:14-169](), [comfy_extras/nodes_painter.py:24-126](), [comfy_extras/nodes_glsl.py:19-75](), [blueprints/Color Curves.json:1-127]()

---

## Extension Architecture

The V3 node examples declare identity, category, inputs, and outputs in `define_schema()`. Execution methods return `IO.NodeOutput` (or `io.NodeOutput` in `nodes_painter.py`); some also attach UI output, such as `ImageCropV2` returning `UI.PreviewImage(img)`. [comfy_extras/nodes_audio.py:14-35](), [comfy_extras/nodes_images.py:70-100](), [comfy_extras/nodes_painter.py:24-68](), [comfy_extras/nodes_painter.py:70-104]()

`PainterNode` is exposed by `PainterExtension.get_node_list()`, and the module-level asynchronous `comfy_entrypoint()` returns a `PainterExtension`. This gives a concrete example of the extension entrypoint-to-node-list relationship; the supplied excerpts do not show the loader that discovers or invokes entrypoints. [comfy_extras/nodes_painter.py:119-126]()

**Diagram: V3 node declaration and Painter registration**

```mermaid
flowchart LR
    "comfy_entrypoint()" --> "PainterExtension"
    "PainterExtension.get_node_list()" --> "PainterNode"
    "PainterNode.define_schema()" --> "io.Schema"
    "PainterNode.execute()" --> "io.NodeOutput"
    "ImageCropV2.define_schema()" --> "IO.Schema"
    "ImageCropV2.execute()" --> "IO.NodeOutput"
```

Sources: [comfy_extras/nodes_painter.py:24-126](), [comfy_extras/nodes_images.py:70-100]()

---

## Audio Nodes

The audio nodes shown here operate on ComfyUI audio, conditioning, and latent values. `EmptyLatentAudio` creates an audio latent tensor; `ConditioningStableAudio` adds timing values to positive and negative conditioning; and `VAEEncodeAudio` converts an audio waveform into latent samples. [comfy_extras/nodes_audio.py:14-35](), [comfy_extras/nodes_audio.py:40-64](), [comfy_extras/nodes_audio.py:67-96]()

### Latent Creation and Conditioning

`EmptyLatentAudio.execute()` calculates the latent length from `seconds`, using a 44,100 Hz sample-rate assumption and a temporal ratio of 2,048, then rounds the result to an even length. It allocates zeros on `comfy.model_management.intermediate_device()` with shape `[batch_size, 64, length]` and returns a latent dictionary containing `samples`, `type: "audio"`, and `downscale_ratio_temporal: 2048`. [comfy_extras/nodes_audio.py:31-37]()

`ConditioningStableAudio.execute()` calls `node_helpers.conditioning_set_values()` for both conditioning inputs, adding `seconds_start` and `seconds_total`, then returns the updated positive and negative conditioning values. [comfy_extras/nodes_audio.py:58-64]()

### Audio VAE Encoding and Decoding

`VAEEncodeAudio.execute()` rejects a missing audio input, reads its sample rate, and compares it with the VAE’s `audio_sample_rate` (defaulting to 44,100). If they differ, it resamples the waveform with `comfy.audio.resample`; it then moves the channel dimension, calls `vae.encode()`, and returns the result under `samples`. [comfy_extras/nodes_audio.py:82-96]()

`vae_decode_audio()` reads `samples["samples"]`, selects the final member if the tensor is nested, and uses either `vae.decode()` or `vae.decode_tiled()` depending on whether a tile size was supplied. It moves the decoded channel dimension, normalizes by a standard-deviation-based factor with a minimum of 1, and returns a waveform and sample rate. `VAEDecodeAudio.execute()` delegates to this helper. [comfy_extras/nodes_audio.py:99-113](), [comfy_extras/nodes_audio.py:116-135]()

`GetAudioLatentSize.execute()` handles nested samples and distinguishes four-dimensional samples, which include an audio-channel dimension, from other shapes, which are treated as having one audio channel. If the node has a unique ID, it sends the measured values to `PromptServer.instance.send_progress_text()`. [comfy_extras/nodes_audio.py:138-173]()

**Diagram: Audio latent and VAE data flow**

```mermaid
flowchart LR
    "seconds + batch_size" --> "EmptyLatentAudio.execute()"
    "EmptyLatentAudio.execute()" --> "Latent samples"
    "positive + negative + timing" --> "ConditioningStableAudio.execute()"
    "ConditioningStableAudio.execute()" --> "Updated conditioning"
    "Audio waveform" --> "VAEEncodeAudio.execute()"
    "Vae.audio_sample_rate" --> "comfy.audio.resample()"
    "comfy.audio.resample()" --> "vae.encode()"
    "vae.encode()" --> "Latent samples"
    "Latent samples" --> "vae_decode_audio()"
    "vae_decode_audio()" --> "Audio waveform + sample_rate"
```

Sources: [comfy_extras/nodes_audio.py:31-64](), [comfy_extras/nodes_audio.py:82-135]()

---

## Image and Post-Processing Nodes

The supplied image-node excerpt includes the deprecated `ImageCrop`, the current `ImageCropV2`, and the beginning of `_crop_image_with_mask()`. `ImageCropV2` declares a `BoundingBox` input and enables intermediate output; its `execute()` method reads crop coordinates and dimensions from the region dictionary, clips the origin to the image bounds, slices the image, and returns the crop with a preview. [comfy_extras/nodes_images.py:38-65](), [comfy_extras/nodes_images.py:70-100]()

`_crop_image_with_mask()` converts the input image and mask into batched channel-first float tensors on the CPU, clamps them to the 0–1 range, and checks whether border and center mask values suggest inversion. It can offset and threshold the mask, downscale large images, find foreground pixels, and derive a padded crop box with a requested aspect ratio. The shown excerpt ends during out-of-bounds padding, so later behavior is not described here. [comfy_extras/nodes_images.py:103-178]()

The supplied excerpts do not include the implementations of the broader post-processing collection, so this page does not claim implementation details for blending, blur, quantization, masking, or other image-operation nodes.

Sources: [comfy_extras/nodes_images.py:38-100](), [comfy_extras/nodes_images.py:103-178]()

---

## Painter Node

`PainterNode` is an image node with an optional base image, a socketless mask string configured for a painter widget and image upload, width and height inputs, and a background color. It returns both an image and a mask and declares intermediate output. [comfy_extras/nodes_painter.py:24-68]()

When an image is supplied, `execute()` uses its first batch element and its dimensions. Otherwise it creates a one-image RGB tensor filled with the requested background color. If the mask string is non-empty, the node resolves it with `folder_paths.get_annotated_filepath()`, opens and converts the image to RGBA, resizes it to the base dimensions if necessary, and composites its RGB values over the base using its alpha channel. The output mask is the painter image’s alpha channel. With no mask file, it returns a zero mask and the base image. [comfy_extras/nodes_painter.py:70-104]()

`fingerprint_inputs()` hashes the mask file with SHA-256 when the path exists and otherwise returns an empty string. This makes the file contents the fingerprint for a populated mask input in the shown implementation. [comfy_extras/nodes_painter.py:106-115]()

Sources: [comfy_extras/nodes_painter.py:24-115]()

---

## GLSL Image Processing Support

`nodes_glsl.py` initializes EGL and GLES support for its GLSL processing path. `_preload_angle()` loads ANGLE libraries; the module calls it before importing PyOpenGL, sets `PYOPENGL_PLATFORM` to `egl` if unset, and patches library lookup on non-Linux platforms. The shown EGL display function tries the default display and then headless surfaceless and ANGLE Vulkan strategies. [comfy_extras/nodes_glsl.py:19-61](), [comfy_extras/nodes_glsl.py:63-75](), [comfy_extras/nodes_glsl.py:149-194]()

The module defines limits for image inputs, uniforms, boolean inputs, curve inputs, and outputs, along with a default vertex and fragment shader. The default fragment shader samples `u_image0` and writes `fragColor0`. [comfy_extras/nodes_glsl.py:72-109]()

The Color Curves blueprint’s fragment shader uses four curve lookup textures: an RGB master curve and one curve per red, green, and blue channel. `applyCurve()` clamps its input, computes neighboring indices in a 256-entry lookup table, fetches both samples with `texelFetch()`, and linearly interpolates. The shader applies channel curves before the master curve and preserves the original alpha. [blueprints/.glsl/Color_Curves_8.frag:4-48]()

Sources: [comfy_extras/nodes_glsl.py:19-109](), [comfy_extras/nodes_glsl.py:149-194](), [blueprints/.glsl/Color_Curves_8.frag:4-48]()

---

## Model Merging

The model-merging nodes shown in `nodes_model_merging.py` use the legacy node interface: `INPUT_TYPES`, `RETURN_TYPES`, `FUNCTION`, and `CATEGORY`. The model operations clone the first input and apply patches obtained from the second input. [comfy_extras/nodes_model_merging.py:14-31](), [comfy_extras/nodes_model_merging.py:33-68]()

### Whole-Model and CLIP Operations

`ModelMergeSimple.merge()` obtains patches under the `diffusion_model.` prefix and calls `add_patches()` with coefficients derived from `ratio`. `ModelSubtract.merge()` uses the multiplier and its negation; `ModelAdd.merge()` uses coefficients of 1.0 for both patch coefficients. [comfy_extras/nodes_model_merging.py:14-68]()

`CLIPMergeSimple`, `CLIPSubtract`, and `CLIPAdd` operate on patches returned by `clip2.get_key_patches()`. They skip keys ending in `.position_ids` or `.logit_scale`, then apply interpolation, subtraction, or addition coefficients respectively. [comfy_extras/nodes_model_merging.py:71-135]()

### Blockwise and Architecture-Specific Operations

`ModelMergeBlocks.merge()` obtains diffusion-model patches, selects a default ratio from the supplied keyword arguments, and checks each patch key against the argument prefixes. When more than one prefix matches, it uses the longest matching prefix to select the ratio, then adds the patch to a clone of `model1`. [comfy_extras/nodes_model_merging.py:138-169]()

The model-specific module subclasses `ModelMergeBlocks` and defines per-architecture block-prefix inputs. The shown classes include `ModelMergeSD1`, `ModelMergeSDXL`, `ModelMergeSD3_2B`, `ModelMergeAuraflow`, `ModelMergeFlux1`, `ModelMergeSD35_Large`, `ModelMergeMochiPreview`, and `ModelMergeLTXV`; their prefixes reflect their respective model component names and block collections. [comfy_extras/nodes_model_merging_model_specific.py:3-28](), [comfy_extras/nodes_model_merging_model_specific.py:29-76](), [comfy_extras/nodes_model_merging_model_specific.py:79-130](), [comfy_extras/nodes_model_merging_model_specific.py:132-197]()

**Diagram: Model merge data flow**

```mermaid
flowchart LR
    "model1" --> "model1.clone()"
    "model2" --> "get_key_patches('diffusion_model.')" 
    "ratio or multiplier" --> "add_patches()"
    "get_key_patches('diffusion_model.')" --> "add_patches()"
    "model1.clone()" --> "add_patches()"
    "add_patches()" --> "Merged MODEL"
    "ModelMergeSD1.INPUT_TYPES()" --> "ModelMergeBlocks.merge()"
    "ModelMergeFlux1.INPUT_TYPES()" --> "ModelMergeBlocks.merge()"
```

Sources: [comfy_extras/nodes_model_merging.py:14-68](), [comfy_extras/nodes_model_merging.py:138-169](), [comfy_extras/nodes_model_merging_model_specific.py:3-28](), [comfy_extras/nodes_model_merging_model_specific.py:106-130]()

---

## Blueprints System

The supplied Color Curves blueprint is a workflow JSON document with a top-level node whose type is the subgraph ID `d5c462c8-1372-4af8-84f2-547c83470d04`. Its `definitions.subgraphs` entry names the subgraph “Color Curves” and includes an image input named `images.image0`, an `IMAGE0` output, and internal nodes. [blueprints/Color Curves.json:1-5](), [blueprints/Color Curves.json:64-127]()

The top-level node’s `properties.proxyWidgets` associates internal widget identifiers with the `curve` widget. Within the subgraph, the visible `CurveEditor` nodes each have a curve input and a histogram input; their titles identify the RGB master and red channels in the shown excerpt. The supplied excerpt does not show the remainder of the subgraph, so the complete internal graph is not enumerated here. [blueprints/Color Curves.json:38-60](), [blueprints/Color Curves.json:130-180](), [blueprints/Color Curves.json:181-229]()

**Diagram: Color Curves blueprint from workflow template to shader entities**

```mermaid
flowchart LR
    "blueprints/Color Curves.json" --> "definitions.subgraphs"
    "definitions.subgraphs" --> "Color Curves"
    "Color Curves" --> "images.image0"
    "Color Curves" --> "CurveEditor"
    "CurveEditor" --> "curve"
    "CurveEditor" --> "histogram"
    "Color Curves" --> "IMAGE0"
    "blueprints/Color Curves.json properties.proxyWidgets" --> "curve widget"
    "blueprints/.glsl/Color_Curves_8.frag" --> "u_curve0 master"
    "blueprints/.glsl/Color_Curves_8.frag" --> "u_curve1 red"
    "blueprints/.glsl/Color_Curves_8.frag" --> "u_curve2 green"
    "blueprints/.glsl/Color_Curves_8.frag" --> "u_curve3 blue"
    "applyCurve()" --> "texelFetch() + interpolation"
```

Sources: [blueprints/Color Curves.json:1-127](), [blueprints/Color Curves.json:130-229](), [blueprints/.glsl/Color_Curves_8.frag:4-48]()

The visible blueprint JSON establishes a reusable subgraph structure and exposed widget metadata. The supplied files do not show a general blueprint loader or runtime expansion implementation, so those mechanics are outside this page’s documented scope. [blueprints/Color Curves.json:1-127]()

Sources: [blueprints/Color Curves.json:1-127]()

---

## Natural-Language Concepts Mapped to Code Entities

This mapping associates user-facing tasks with code identifiers from the supplied files. Audio latent creation, audio encoding, image cropping, model merging, and reusable Color Curves processing each correspond to named implementations or assets. [comfy_extras/nodes_audio.py:14-35](), [comfy_extras/nodes_audio.py:67-96](), [comfy_extras/nodes_images.py:70-100](), [comfy_extras/nodes_model_merging.py:14-31](), [blueprints/Color Curves.json:64-127]()

**Diagram: Audio and image tasks to code entities**

```mermaid
flowchart LR
    "Create empty audio latent" --> "EmptyLatentAudio.execute()"
    "Add Stable Audio timing" --> "ConditioningStableAudio.execute()"
    "Encode audio waveform" --> "VAEEncodeAudio.execute()"
    "Decode audio latent" --> "vae_decode_audio()"
    "Crop image by region" --> "ImageCropV2.execute()"
    "Prepare foreground crop from mask" --> "_crop_image_with_mask()"
    "Paint over image and emit mask" --> "PainterNode.execute()"
```

Sources: [comfy_extras/nodes_audio.py:31-64](), [comfy_extras/nodes_audio.py:82-135](), [comfy_extras/nodes_images.py:70-100](), [comfy_extras/nodes_images.py:103-178](), [comfy_extras/nodes_painter.py:70-104]()

Model-merging and blueprint concepts also map to concrete classes, methods, and files. The model-specific merge nodes inherit the block merge operation, while the Color Curves workflow asset identifies its subgraph by UUID and its shader implements curve lookup. [comfy_extras/nodes_model_merging.py:138-169](), [comfy_extras/nodes_model_merging_model_specific.py:3-28](), [blueprints/Color Curves.json:64-127](), [blueprints/.glsl/Color_Curves_8.frag:21-48]()

**Diagram: Merging and blueprint tasks to code entities**

```mermaid
flowchart LR
    "Interpolate diffusion model patches" --> "ModelMergeSimple.merge()"
    "Subtract diffusion model patches" --> "ModelSubtract.merge()"
    "Merge selected block prefixes" --> "ModelMergeBlocks.merge()"
    "Select SD1 block ratios" --> "ModelMergeSD1.INPUT_TYPES()"
    "Select Flux block ratios" --> "ModelMergeFlux1.INPUT_TYPES()"
    "Reuse Color Curves subgraph" --> "blueprints/Color Curves.json"
    "Apply curve lookup to channels" --> "applyCurve()"
    "Apply channel curves then master" --> "main() in Color_Curves_8.frag"
```

Sources: [comfy_extras/nodes_model_merging.py:14-68](), [comfy_extras/nodes_model_merging.py:138-169](), [comfy_extras/nodes_model_merging_model_specific.py:3-28](), [comfy_extras/nodes_model_merging_model_specific.py:106-130](), [blueprints/Color Curves.json:64-127](), [blueprints/.glsl/Color_Curves_8.frag:21-48]()

---

## Implementation Coverage

The source excerpts provided for this page support detailed descriptions of the audio, image, Painter, GLSL, model-merging, and Color Curves blueprint implementations above. They do not include video-node or 3D-node implementation files, the advanced sampler node implementations, or the remaining contents of the image and audio modules. Those collections are therefore not specified here beyond the file-backed examples. [comfy_extras/nodes_audio.py:14-182](), [comfy_extras/nodes_images.py:38-178](), [comfy_extras/nodes_glsl.py:19-109](), [comfy_extras/nodes_model_merging.py:14-169](), [comfy_extras/nodes_painter.py:24-126](), [blueprints/Color Curves.json:1-267]()

Sources: [comfy_extras/nodes_audio.py:14-182](), [comfy_extras/nodes_images.py:38-178](), [comfy_extras/nodes_glsl.py:19-109](), [comfy_extras/nodes_model_merging.py:14-169](), [comfy_extras/nodes_painter.py:24-126](), [blueprints/Color Curves.json:1-267]()

---

# Page: External API Integration

# External API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/comfy_api_env.py](app/comfy_api_env.py)
- [app/deploy_environment.py](app/deploy_environment.py)
- [comfy_api/feature_flags.py](comfy_api/feature_flags.py)
- [comfy_api_nodes/apis/anthropic.py](comfy_api_nodes/apis/anthropic.py)
- [comfy_api_nodes/apis/bria.py](comfy_api_nodes/apis/bria.py)
- [comfy_api_nodes/apis/openrouter.py](comfy_api_nodes/apis/openrouter.py)
- [comfy_api_nodes/apis/tripo.py](comfy_api_nodes/apis/tripo.py)
- [comfy_api_nodes/apis/veed.py](comfy_api_nodes/apis/veed.py)
- [comfy_api_nodes/nodes_anthropic.py](comfy_api_nodes/nodes_anthropic.py)
- [comfy_api_nodes/nodes_bria.py](comfy_api_nodes/nodes_bria.py)
- [comfy_api_nodes/nodes_openrouter.py](comfy_api_nodes/nodes_openrouter.py)
- [comfy_api_nodes/nodes_rodin.py](comfy_api_nodes/nodes_rodin.py)
- [comfy_api_nodes/nodes_sonilo.py](comfy_api_nodes/nodes_sonilo.py)
- [comfy_api_nodes/nodes_tripo.py](comfy_api_nodes/nodes_tripo.py)
- [comfy_api_nodes/nodes_veed.py](comfy_api_nodes/nodes_veed.py)
- [comfy_api_nodes/util/__init__.py](comfy_api_nodes/util/__init__.py)
- [comfy_api_nodes/util/_helpers.py](comfy_api_nodes/util/_helpers.py)
- [comfy_api_nodes/util/client.py](comfy_api_nodes/util/client.py)
- [comfy_api_nodes/util/conversions.py](comfy_api_nodes/util/conversions.py)
- [comfy_api_nodes/util/download_helpers.py](comfy_api_nodes/util/download_helpers.py)
- [comfy_api_nodes/util/request_logger.py](comfy_api_nodes/util/request_logger.py)
- [comfy_api_nodes/util/upload_helpers.py](comfy_api_nodes/util/upload_helpers.py)
- [comfy_api_nodes/util/validation_utils.py](comfy_api_nodes/util/validation_utils.py)
- [tests-unit/comfy_api_nodes_test/partner_node_token_test.py](tests-unit/comfy_api_nodes_test/partner_node_token_test.py)
- [tests-unit/deploy_environment_test.py](tests-unit/deploy_environment_test.py)
- [tests-unit/feature_flags_test.py](tests-unit/feature_flags_test.py)

</details>



## Purpose and scope

This page describes how ComfyUI API nodes represent external services in a workflow, how the `comfy_api_nodes` utilities support proxied requests, polling, and media transfer, and how provider-specific nodes connect those pieces. The examples below use the available Bria, Tripo, Anthropic, and Rodin implementations. [comfy_api_nodes/nodes_bria.py:74-80](), [comfy_api_nodes/nodes_tripo.py:80-106](), [comfy_api_nodes/nodes_anthropic.py:150-161](), [comfy_api_nodes/nodes_rodin.py:115-159]()

Sources: [comfy_api_nodes/nodes_bria.py:74-80](), [comfy_api_nodes/nodes_tripo.py:80-106](), [comfy_api_nodes/nodes_anthropic.py:150-161](), [comfy_api_nodes/nodes_rodin.py:115-159]()

---

## Architecture Overview

API-node implementations are `IO.ComfyNode` subclasses with schemas and asynchronous execution methods. Shared functions exported from `comfy_api_nodes.util` cover HTTP operations, uploads, downloads, conversions, and validation. Provider API modules supply request and response models; for example, `comfy_api_nodes.apis.bria` defines Pydantic request and response models. [comfy_api_nodes/nodes_bria.py:74-80](), [comfy_api_nodes/nodes_bria.py:162-175](), [comfy_api_nodes/util/__init__.py:1-64](), [comfy_api_nodes/apis/bria.py:12-46]()

### High-Level Execution Flow

**Diagram: From graph node to provider result**

```mermaid
graph LR
    Workflow["Workflow node inputs"] --> ProviderNode["BriaImageEditNode.execute"]
    ProviderNode --> Upload["upload_image_to_comfyapi"]
    ProviderNode --> Request["sync_op or poll_op"]
    Upload --> Proxy["Comfy API upload helpers"]
    Request --> Endpoint["ApiEndpoint path"]
    Endpoint --> Provider["Provider API"]
    Provider --> Response["Pydantic response model"]
    Response --> Download["download_url_to_image_tensor"]
    Download --> Output["IO.NodeOutput"]
```

Sources: [comfy_api_nodes/nodes_bria.py:74-80](), [comfy_api_nodes/nodes_bria.py:39-54](), [comfy_api_nodes/util/__init__.py:2-8](), [comfy_api_nodes/util/__init__.py:36-50](), [comfy_api_nodes/util/download_helpers.py:33-43]()

### API proxy and endpoint representation

`ApiEndpoint` stores a request path, HTTP method, query parameters, and headers. Its method defaults to `GET`; supported methods include `GET`, `POST`, `PUT`, `DELETE`, and `PATCH`. Provider nodes construct endpoints with paths such as `/proxy/tripo/v3/tasks/{task_id}` or `/proxy/anthropic/v1/messages`, then pass them to shared request helpers. [comfy_api_nodes/util/client.py:47-60](), [comfy_api_nodes/nodes_tripo.py:88-103](), [comfy_api_nodes/nodes_anthropic.py:26-26]()

The client module imports Comfy API header and base-URL helpers, token-refresh helpers, connectivity diagnosis, request logging, and interruption handling. The visible client configuration also supports endpoint-specific headers, data, files, timeouts, retry settings, progress labels, response-header validation, idempotency keys, and asset URL handling. [comfy_api_nodes/util/client.py:16-42](), [comfy_api_nodes/util/client.py:62-84]()

A request path beginning with `/proxy/` is used by provider integrations; the available client excerpt does not show the complete request implementation or the server-side proxy route, so proxy authentication and forwarding details are not specified here. [comfy_api_nodes/nodes_tripo.py:88-103](), [comfy_api_nodes/nodes_rodin.py:130-148](), [comfy_api_nodes/util/client.py:47-84]()

Sources: [comfy_api_nodes/util/client.py:16-84](), [comfy_api_nodes/nodes_tripo.py:88-103](), [comfy_api_nodes/nodes_anthropic.py:26-26](), [comfy_api_nodes/nodes_rodin.py:130-148]()

---

## API Communication Patterns

### Synchronous operation pattern: `sync_op`

`sync_op` is exported from `comfy_api_nodes.util` and is used for request-response operations. In the Tripo integration, `check_riggable` posts a `TripoAnimatePrerigcheckRequest` to `/proxy/tripo/v3/animations/rig-check`, declares `TripoTaskResponse` as the response model, and then polls the returned task. Rodin uses `sync_op` to submit a generation request with multipart image files. [comfy_api_nodes/util/__init__.py:2-8](), [comfy_api_nodes/nodes_tripo.py:122-130](), [comfy_api_nodes/nodes_rodin.py:130-148]()

The visible `sync_op` signature accepts a node class, an `ApiEndpoint`, a response model, optional price extraction, Pydantic request data, files, and further request options. `_RequestConfig` records configuration such as timeouts, content type, retry limits, retry delays, progress settings, idempotency, and asset URL behavior. [comfy_api_nodes/util/client.py:62-84](), [comfy_api_nodes/util/client.py:182-189]()

Sources: [comfy_api_nodes/util/__init__.py:2-8](), [comfy_api_nodes/util/client.py:62-84](), [comfy_api_nodes/util/client.py:182-189](), [comfy_api_nodes/nodes_tripo.py:122-130](), [comfy_api_nodes/nodes_rodin.py:130-148]()

### Polling pattern for long-running tasks: `poll_op`

`poll_op` is exported as a shared utility for long-running operations. Provider code supplies the polling endpoint, response model, status extraction, and optionally progress extraction and success/failure status sets. [comfy_api_nodes/util/__init__.py:2-8]()

Tripo’s `poll_task` checks that task creation succeeded, then calls `poll_op` with a task-specific endpoint, `TripoTaskResponse`, explicit success and failure statuses, status and progress extractors, and an optional estimated duration. It checks the returned status and raises an error unless it is successful. `poll_until_finished` then obtains the model URL, infers the file format, and downloads the 3D result. [comfy_api_nodes/nodes_tripo.py:80-106](), [comfy_api_nodes/nodes_tripo.py:109-119]()

Rodin’s `poll_for_task_status` supplies a POST status endpoint, a `Rodin3DCheckStatusResponse` model, a custom `check_rodin_status` status extractor, and an `extract_progress` callback. The status callback returns `"DONE"` when all jobs finish and raises if any job fails; the progress callback reports the completed-job percentage. [comfy_api_nodes/nodes_rodin.py:162-190]()

The client defines conventional completed, failed, and queued status strings, plus polling UI state fields for queue state, price, elapsed active time, and duration estimates. The available excerpt does not show the implementation of the polling loop itself. [comfy_api_nodes/util/client.py:86-97](), [comfy_api_nodes/util/client.py:131-134]()

Sources: [comfy_api_nodes/util/__init__.py:2-8](), [comfy_api_nodes/util/client.py:86-97](), [comfy_api_nodes/util/client.py:131-134](), [comfy_api_nodes/nodes_tripo.py:80-119](), [comfy_api_nodes/nodes_rodin.py:162-190]()

### Request and response models

Provider API modules hold typed request and response structures. For example, `BriaEditImageRequest` declares image, mask, prompts, guidance, model version, steps, seed, and moderation settings; response models include status and result structures. [comfy_api_nodes/apis/bria.py:12-46](), [comfy_api_nodes/apis/bria.py:151-172]()

Provider nodes assemble these models and pass them to request helpers. `BriaImageEditNode` defines graph-facing inputs and outputs, including image, prompt fields, seed, guidance, steps, moderation, an optional mask, and image and string outputs. [comfy_api_nodes/nodes_bria.py:74-160]()

Sources: [comfy_api_nodes/apis/bria.py:12-46](), [comfy_api_nodes/apis/bria.py:151-172](), [comfy_api_nodes/nodes_bria.py:74-160]()

---

## Data Flow and Helper Utilities

### Upload helpers

`comfy_api_nodes.util` exports helpers for uploading images, batches of images, audio, video, generic files, and 3D models. [comfy_api_nodes/util/__init__.py:43-50]()

| Helper | Input and behavior |
|---|---|
| `upload_images_to_comfyapi` | Accepts one image tensor or a list of tensors, expands batches, limits uploads to `max_images`, converts each image to a `BytesIO`, and returns download URLs. [comfy_api_nodes/util/upload_helpers.py:43-87]() |
| `upload_image_to_comfyapi` | Calls `upload_images_to_comfyapi` with `max_images=1` and returns the first URL. [comfy_api_nodes/util/upload_helpers.py:90-110]() |
| `upload_audio_to_comfyapi` | Converts the audio waveform to a contiguous array and then to encoded bytes before uploading. [comfy_api_nodes/util/upload_helpers.py:112-128]() |
| `upload_video_to_comfyapi` | Optionally checks duration, serializes the video using a requested container and codec, then uploads the resulting bytes. [comfy_api_nodes/util/upload_helpers.py:131-170]() |
| `upload_3d_model_to_comfyapi` | Uploads a `Types.File3D` payload and chooses a MIME type from the requested format where available. [comfy_api_nodes/util/upload_helpers.py:173-191]() |
| `upload_file_to_comfyapi` | Shared generic upload entry point used by the media helpers. [comfy_api_nodes/util/upload_helpers.py:194-201]() |

The image helper accepts batches and can report indexed upload progress through its wait label. Video uploads use a configured container and codec; audio uploads use a configured container, codec, and MIME type. [comfy_api_nodes/util/upload_helpers.py:43-87](), [comfy_api_nodes/util/upload_helpers.py:112-170]()

Sources: [comfy_api_nodes/util/__init__.py:43-50](), [comfy_api_nodes/util/upload_helpers.py:43-87](), [comfy_api_nodes/util/upload_helpers.py:90-128](), [comfy_api_nodes/util/upload_helpers.py:131-201]()

### Download helpers

`download_url_to_bytesio` streams a URL into a `BytesIO`, file-like object, or filesystem path. It validates the destination, supports retries for selected HTTP statuses, checks for processing interruption, and accepts an optional node class for relative cloud paths. For relative paths, it joins the path with the default API base URL, refreshes the partner token, and obtains Comfy API headers. [comfy_api_nodes/util/download_helpers.py:33-78](), [comfy_api_nodes/util/download_helpers.py:79-85](), [comfy_api_nodes/util/download_helpers.py:150-154]()

The utility package also exports higher-level download helpers for image tensors, video outputs, and 3D files. Tripo uses `download_url_to_file_3d` for generated models and `download_url_to_image_tensor` for multiview images. [comfy_api_nodes/util/__init__.py:36-42](), [comfy_api_nodes/nodes_tripo.py:109-119](), [comfy_api_nodes/nodes_tripo.py:138-155]()

Sources: [comfy_api_nodes/util/download_helpers.py:33-85](), [comfy_api_nodes/util/download_helpers.py:150-154](), [comfy_api_nodes/util/__init__.py:36-42](), [comfy_api_nodes/nodes_tripo.py:109-119](), [comfy_api_nodes/nodes_tripo.py:138-155]()

### Conversion utilities

The utility package exports conversions for image tensors, audio, video, masks, base64, and `BytesIO` representations. [comfy_api_nodes/util/__init__.py:9-35]()

`bytesio_to_image_tensor` decodes image bytes with PIL, selects RGB or RGBA by default based on transparency, normalizes pixel values to floating point in the 0–1 range, and returns a batched tensor. `tensor_to_bytesio` converts a tensor through PIL and produces a named byte buffer; by default, it limits the image to a configurable total-pixel threshold. [comfy_api_nodes/util/conversions.py:20-41](), [comfy_api_nodes/util/conversions.py:72-94]()

`downscale_image_tensor` computes dimensions that fit within a pixel limit and uses `common_upscale` when resizing is needed. [comfy_api_nodes/util/conversions.py:148-177]()

Sources: [comfy_api_nodes/util/__init__.py:9-35](), [comfy_api_nodes/util/conversions.py:20-41](), [comfy_api_nodes/util/conversions.py:72-94](), [comfy_api_nodes/util/conversions.py:148-177]()

### End-to-end asynchronous job flow

**Diagram: Tripo task submission, polling, and result download**

```mermaid
sequenceDiagram
    participant Node as "Tripo node"
    participant Client as "sync_op"
    participant API as "/proxy/tripo/v3/tasks"
    participant Poll as "poll_op"
    participant Download as "download_url_to_file_3d"
    Node->>Client: "Submit request with ApiEndpoint"
    Client->>API: "POST task request"
    API-->>Node: "TripoTaskResponse with task_id"
    Node->>Poll: "poll_task with status and progress extractors"
    Poll->>API: "GET task status"
    API-->>Poll: "Status and output"
    Poll-->>Node: "Successful task response"
    Node->>Download: "Download model_url"
    Download-->>Node: "Types.File3D"
```

Sources: [comfy_api_nodes/nodes_tripo.py:80-119](), [comfy_api_nodes/util/__init__.py:2-8](), [comfy_api_nodes/util/__init__.py:36-42]()

---

## The `comfy_api_nodes` Framework Structure

The framework separates graph-facing node definitions, provider request and response models, and reusable utilities. The utility package re-exports the HTTP client, upload and download helpers, conversions, and validation helpers for provider node modules. [comfy_api_nodes/util/__init__.py:1-64]()

- **Node implementations (`nodes_*.py`)** define `IO.ComfyNode` subclasses, schemas, and provider-specific orchestration. `BriaImageEditNode` is an example with `define_schema` and asynchronous `execute`. [comfy_api_nodes/nodes_bria.py:74-80](), [comfy_api_nodes/nodes_bria.py:162-175]()
- **Provider API models (`apis/*.py`)** define request and response shapes. Bria uses Pydantic `BaseModel` classes for request and response data. [comfy_api_nodes/apis/bria.py:1-4](), [comfy_api_nodes/apis/bria.py:12-46]()
- **Utilities (`util/`)** provide shared endpoint configuration, request helpers, uploads, downloads, conversions, and validation exports. [comfy_api_nodes/util/__init__.py:1-64]()

**Diagram: Framework modules and code entities**

```mermaid
graph LR
    subgraph "comfy_api_nodes"
        Node["nodes_bria.py:BriaImageEditNode"]
        Model["apis/bria.py:BriaEditImageRequest"]
        Client["util/client.py:ApiEndpoint"]
        Operations["util/client.py:sync_op and poll_op"]
        Upload["util/upload_helpers.py:upload_image_to_comfyapi"]
        Download["util/download_helpers.py:download_url_to_bytesio"]
        Conversions["util/conversions.py:bytesio_to_image_tensor"]
    end
    Node --> Model
    Node --> Client
    Node --> Operations
    Node --> Upload
    Node --> Download
    Upload --> Conversions
```

Sources: [comfy_api_nodes/nodes_bria.py:5-54](), [comfy_api_nodes/nodes_bria.py:74-80](), [comfy_api_nodes/apis/bria.py:12-46](), [comfy_api_nodes/util/client.py:47-60](), [comfy_api_nodes/util/__init__.py:2-42]()

### Provider-node examples

`ClaudeNode` defines a graph node for Anthropic Claude and uses utility functions including `sync_op` and `upload_images_to_comfyapi`. Its image-content helper uploads image tensors and represents the returned URLs as Anthropic image-content blocks. [comfy_api_nodes/nodes_anthropic.py:18-24](), [comfy_api_nodes/nodes_anthropic.py:136-148](), [comfy_api_nodes/nodes_anthropic.py:150-161]()

`BriaImageEditNode` declares an API-node schema with hidden authentication and unique-ID inputs, an API-node flag, and a price badge. Its execution method validates prompt selection and checks mask dimensions before proceeding with the operation. [comfy_api_nodes/nodes_bria.py:74-160](), [comfy_api_nodes/nodes_bria.py:162-185]()

Sources: [comfy_api_nodes/nodes_anthropic.py:18-24](), [comfy_api_nodes/nodes_anthropic.py:136-161](), [comfy_api_nodes/nodes_bria.py:74-185]()

---

## Summary of Key Classes and Functions

| Entity | Role |
|---|---|
| `ApiEndpoint` | Holds an API path, HTTP method, query parameters, and headers. [comfy_api_nodes/util/client.py:47-60]() |
| `sync_op` | Shared request operation used by provider nodes for immediate requests and task submission. [comfy_api_nodes/util/client.py:182-189]() |
| `poll_op` | Shared polling operation exported for provider nodes; providers supply endpoint and status extraction. [comfy_api_nodes/util/__init__.py:2-8](), [comfy_api_nodes/nodes_tripo.py:88-103]() |
| `upload_images_to_comfyapi` | Converts one or more image tensors to buffers, uploads up to a limit, and returns URLs. [comfy_api_nodes/util/upload_helpers.py:43-87]() |
| `upload_video_to_comfyapi` | Validates and serializes a video before upload. [comfy_api_nodes/util/upload_helpers.py:131-170]() |
| `download_url_to_bytesio` | Streams a URL into a byte buffer, file-like object, or path. [comfy_api_nodes/util/download_helpers.py:33-60]() |
| `IO.ComfyNode` provider classes | Define graph-facing API nodes, as in `BriaImageEditNode` and `ClaudeNode`. [comfy_api_nodes/nodes_bria.py:74-80](), [comfy_api_nodes/nodes_anthropic.py:150-161]() |
| Provider request and response models | Describe typed request and response data, as in Bria’s Pydantic models. [comfy_api_nodes/apis/bria.py:12-46](), [comfy_api_nodes/apis/bria.py:151-172]() |

Sources: [comfy_api_nodes/util/client.py:47-60](), [comfy_api_nodes/util/client.py:182-189](), [comfy_api_nodes/util/__init__.py:2-8](), [comfy_api_nodes/util/upload_helpers.py:43-87](), [comfy_api_nodes/util/upload_helpers.py:131-170](), [comfy_api_nodes/util/download_helpers.py:33-60](), [comfy_api_nodes/nodes_bria.py:74-80](), [comfy_api_nodes/nodes_anthropic.py:150-161](), [comfy_api_nodes/apis/bria.py:12-46](), [comfy_api_nodes/apis/bria.py:151-172]()

---

## Programmatic Integration: Mapping Concepts to Code Entities

The diagram maps integration tasks to the concrete symbols used in the available code. `sync_op` and `poll_op` are exported by the utility package; media upload and download helpers are exported alongside them. [comfy_api_nodes/util/__init__.py:2-50]()

**Diagram: Integration concepts mapped to implementation symbols**

```mermaid
graph LR
    subgraph "Natural language tasks"
        RequestTask["Make provider request"]
        JobTask["Wait for asynchronous task"]
        ImageTask["Send image input"]
        VideoTask["Send video input"]
        OutputTask["Retrieve generated output"]
    end
    subgraph "Code entities"
        Endpoint["ApiEndpoint"]
        Sync["sync_op"]
        Poll["poll_op"]
        ImageUpload["upload_image_to_comfyapi"]
        VideoUpload["upload_video_to_comfyapi"]
        Download["download_url_to_file_3d"]
    end
    RequestTask --> Endpoint
    RequestTask --> Sync
    JobTask --> Poll
    ImageTask --> ImageUpload
    VideoTask --> VideoUpload
    OutputTask --> Download
```

Sources: [comfy_api_nodes/util/client.py:47-60](), [comfy_api_nodes/util/__init__.py:2-8](), [comfy_api_nodes/util/__init__.py:43-50](), [comfy_api_nodes/util/__init__.py:36-42](), [comfy_api_nodes/nodes_tripo.py:109-119]()

---

## Connectivity and Interruption Handling

The client imports helpers for connectivity diagnosis, interruption checks, token refresh, and interruptible waits. The client also imports ComfyUI processing-interruption functions. These dependencies show the facilities available to client operations; the visible excerpt does not establish every call site or the complete retry and interruption behavior of `sync_op` and `poll_op`. [comfy_api_nodes/util/client.py:20-42]()

The download implementation checks interruption while waiting for the HTTP request and while reading the response stream. For relative cloud paths it refreshes the partner token and prepares Comfy API headers. [comfy_api_nodes/util/download_helpers.py:68-78](), [comfy_api_nodes/util/download_helpers.py:103-128](), [comfy_api_nodes/util/download_helpers.py:165-172]()

Sources: [comfy_api_nodes/util/client.py:20-42](), [comfy_api_nodes/util/download_helpers.py:68-78](), [comfy_api_nodes/util/download_helpers.py:103-128](), [comfy_api_nodes/util/download_helpers.py:165-172]()

---

## Summary

The `comfy_api_nodes` framework combines provider-specific `IO.ComfyNode` implementations and typed API models with shared endpoint, request, polling, upload, download, and conversion utilities. [comfy_api_nodes/nodes_bria.py:74-80](), [comfy_api_nodes/apis/bria.py:12-46](), [comfy_api_nodes/util/__init__.py:1-64]()

The visible implementation patterns include:

- Define a graph-facing schema and asynchronous node execution method. [comfy_api_nodes/nodes_bria.py:74-80](), [comfy_api_nodes/nodes_bria.py:162-175]()
- Use `ApiEndpoint` and shared request helpers for provider operations. [comfy_api_nodes/util/client.py:47-60](), [comfy_api_nodes/util/client.py:182-189]()
- Use `poll_op` with provider-specific status and progress extractors for long-running tasks. [comfy_api_nodes/nodes_tripo.py:80-106](), [comfy_api_nodes/nodes_rodin.py:181-190]()
- Convert and upload graph media through the shared helpers, then download provider results into ComfyUI-compatible types. [comfy_api_nodes/util/upload_helpers.py:43-87](), [comfy_api_nodes/nodes_tripo.py:109-119]()

Sources: [comfy_api_nodes/nodes_bria.py:74-80](), [comfy_api_nodes/nodes_bria.py:162-175](), [comfy_api_nodes/apis/bria.py:12-46](), [comfy_api_nodes/util/__init__.py:1-64](), [comfy_api_nodes/util/client.py:47-60](), [comfy_api_nodes/util/client.py:182-189](), [comfy_api_nodes/nodes_tripo.py:80-119](), [comfy_api_nodes/nodes_rodin.py:181-190](), [comfy_api_nodes/util/upload_helpers.py:43-87]()

---

## References

- `comfy_api_nodes/util/client.py` — endpoint and request configuration symbols. [comfy_api_nodes/util/client.py:47-84]()
- `comfy_api_nodes/util/upload_helpers.py` — media upload helpers. [comfy_api_nodes/util/upload_helpers.py:43-201]()
- `comfy_api_nodes/util/download_helpers.py` — streamed download helper. [comfy_api_nodes/util/download_helpers.py:33-85]()
- `comfy_api_nodes/util/conversions.py` — image conversion and scaling helpers. [comfy_api_nodes/util/conversions.py:20-41](), [comfy_api_nodes/util/conversions.py:72-94](), [comfy_api_nodes/util/conversions.py:148-177]()
- `comfy_api_nodes/nodes_tripo.py` — task polling and 3D result flow. [comfy_api_nodes/nodes_tripo.py:80-119]()
- `comfy_api_nodes/nodes_rodin.py` — multipart submission and status polling. [comfy_api_nodes/nodes_rodin.py:115-190]()
- `comfy_api_nodes/nodes_bria.py` and `comfy_api_nodes/apis/bria.py` — node schema and typed provider models. [comfy_api_nodes/nodes_bria.py:74-185](), [comfy_api_nodes/apis/bria.py:12-46]()

Sources: [comfy_api_nodes/util/client.py:47-84](), [comfy_api_nodes/util/upload_helpers.py:43-201](), [comfy_api_nodes/util/download_helpers.py:33-85](), [comfy_api_nodes/util/conversions.py:20-41](), [comfy_api_nodes/util/conversions.py:72-94](), [comfy_api_nodes/util/conversions.py:148-177](), [comfy_api_nodes/nodes_tripo.py:80-119](), [comfy_api_nodes/nodes_rodin.py:115-190](), [comfy_api_nodes/nodes_bria.py:74-185](), [comfy_api_nodes/apis/bria.py:12-46]()

---

# Page: Advanced Input Types

# Advanced Input Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [api_server/routes/internal/internal_routes.py](api_server/routes/internal/internal_routes.py)
- [comfy/comfy_types/node_typing.py](comfy/comfy_types/node_typing.py)
- [comfy_api/input/__init__.py](comfy_api/input/__init__.py)
- [comfy_api/input/basic_types.py](comfy_api/input/basic_types.py)
- [comfy_api/input/video_types.py](comfy_api/input/video_types.py)
- [comfy_api/input_impl/__init__.py](comfy_api/input_impl/__init__.py)
- [comfy_api/input_impl/video_types.py](comfy_api/input_impl/video_types.py)
- [comfy_api/latest/_input/__init__.py](comfy_api/latest/_input/__init__.py)
- [comfy_api/latest/_input/curve_types.py](comfy_api/latest/_input/curve_types.py)
- [comfy_api/latest/_input/range_types.py](comfy_api/latest/_input/range_types.py)
- [comfy_api/latest/_input/video_types.py](comfy_api/latest/_input/video_types.py)
- [comfy_api/latest/_input_impl/video_types.py](comfy_api/latest/_input_impl/video_types.py)
- [comfy_api/latest/_io.py](comfy_api/latest/_io.py)
- [comfy_api/latest/_util/video_types.py](comfy_api/latest/_util/video_types.py)
- [comfy_api/util/__init__.py](comfy_api/util/__init__.py)
- [comfy_api/util/video_types.py](comfy_api/util/video_types.py)
- [comfy_extras/nodes_camera.py](comfy_extras/nodes_camera.py)
- [comfy_extras/nodes_curve.py](comfy_extras/nodes_curve.py)
- [comfy_extras/nodes_gaussian_splat.py](comfy_extras/nodes_gaussian_splat.py)
- [comfy_extras/nodes_video.py](comfy_extras/nodes_video.py)
- [tests-unit/comfy_api_test/input_impl_test.py](tests-unit/comfy_api_test/input_impl_test.py)
- [tests-unit/comfy_api_test/io_dynamic_group_test.py](tests-unit/comfy_api_test/io_dynamic_group_test.py)
- [tests-unit/comfy_api_test/video_bit_depth_test.py](tests-unit/comfy_api_test/video_bit_depth_test.py)
- [tests-unit/comfy_api_test/video_types_test.py](tests-unit/comfy_api_test/video_types_test.py)
- [tests-unit/comfy_extras_test/test_video_preview_nodes.py](tests-unit/comfy_extras_test/test_video_preview_nodes.py)
- [tests-unit/execution_test/dynamic_group_test.py](tests-unit/execution_test/dynamic_group_test.py)

</details>



## Purpose and Scope

This page covers advanced V3 API input patterns, including flexible type declarations, dynamic input groups and combos, specialized video inputs, and the locations of curve-related APIs. It focuses on the implementation details visible in the supplied code excerpts; where an implementation is not included in those excerpts, the page identifies the relevant code location without inferring its behavior. [comfy_api/latest/_io.py:86-189]()

Sources: [comfy_api/latest/_io.py:86-189]()

---

## Overview of Advanced Types

V3 inputs are represented by `Input` objects. An input carries an ID and optional UI or execution metadata such as `display_name`, `optional`, `tooltip`, `lazy`, `rawLink`, and `advanced`; `as_dict()` serializes these fields together with `extra_dict`. [comfy_api/latest/_io.py:140-189]()

The supplied code also shows a `DynamicCombo` used for codec selection, a `_DynamicGroup` exercised by execution tests, the `VideoInput` abstraction, and specialized video save nodes. `MultiType`, `MatchType`, `Autogrow`, `PriceBadge`, and curve APIs are in scope for this page, but their implementation bodies are not included in the supplied excerpts; their exact contracts are therefore not specified here. [comfy_extras/nodes_video.py:76-132]()[tests-unit/execution_test/dynamic_group_test.py:21-57]()[comfy_api/latest/_input/video_types.py:9-22]()[comfy_extras/nodes_curve.py]()

| Pattern or type | What the supplied code establishes |
|---|---|
| `Input` | V3 input metadata and serialization. [comfy_api/latest/_io.py:140-189]() |
| `DynamicCombo` | Options can contain nested inputs; the video codec helper constructs such options. [comfy_extras/nodes_video.py:76-132]() |
| `_DynamicGroup` | A schema input can define a repeated template with minimum and maximum counts; execution tests cover missing fields and validation. [tests-unit/execution_test/dynamic_group_test.py:21-56]()[tests-unit/execution_test/dynamic_group_test.py:59-95]() |
| `VideoInput` | An abstract interface for video components and saving. [comfy_api/latest/_input/video_types.py:9-48]() |
| `MultiType`, `MatchType`, `Autogrow`, `PriceBadge`, curve types | Mentioned by the page scope and associated code paths, but implementation details are not present in the supplied excerpts. [comfy_api/latest/_io.py]()[comfy_api/latest/_input/curve_types.py]()[comfy_extras/nodes_curve.py]() |

Sources: [comfy_api/latest/_io.py:140-189](), [comfy_extras/nodes_video.py:76-132](), [tests-unit/execution_test/dynamic_group_test.py:21-95](), [comfy_api/latest/_input/video_types.py:9-48](), [comfy_api/latest/_input/curve_types.py](), [comfy_extras/nodes_curve.py]()

---

## V3 Input Metadata and Type Declarations

`_IO_V3` exposes `io_type` and `Type` through its parent `ComfyType`. The `comfytype()` decorator associates a type string with a class and, when the class defines `Input` or `Output`, assigns those nested classes’ `Parent` reference. This is the base mechanism through which a V3 input obtains its type metadata. [comfy_api/latest/_io.py:86-130]()[comfy_api/latest/_io.py:140-158]()

`Input` stores the input ID and UI/execution options. Its `get_io_type()` returns the associated `io_type`, and `get_all()` returns the input as a single-element list. `as_dict()` omits unset values through `prune_dict()` and merges in `extra_dict`. [comfy_api/latest/_io.py:160-189]()

The legacy typing module defines `IO` values including `VIDEO`, `AUDIO`, `IMAGE`, and `MASK`, as well as `ANY`, `NUMBER`, and `PRIMITIVE`. Its `ANY` documentation warns that wildcard matching can cause functionality issues such as reroutes and link types. The enum’s `__ne__` implementation treats `*` as matching and compares comma-separated type sets by subset relationships. [comfy/comfy_types/node_typing.py:16-71]()

Sources: [comfy_api/latest/_io.py:86-130](), [comfy_api/latest/_io.py:140-189](), [comfy/comfy_types/node_typing.py:16-71]()

---

## MultiType and MatchType

`MultiType` and `MatchType` are part of the advanced-type scope, but their class definitions and call sites are not included in the supplied excerpts. The visible V3 foundation is `ComfyType`, `comfytype()`, and the `Input` base class; those excerpts establish how type metadata is attached to inputs, but do not establish the detailed constructor contracts or frontend matching behavior of `MultiType` or `MatchType`. [comfy_api/latest/_io.py:86-130]()[comfy_api/latest/_io.py:140-189]()

For the same reason, this page does not specify a `MultiType.Input` signature, `MatchType.Template` behavior, or a type-inference algorithm. Consult the definitions in `comfy_api/latest/_io.py` when documenting or changing those contracts. [comfy_api/latest/_io.py]()

### Type metadata path: API classes to input serialization

```mermaid
flowchart LR
    comfytype["comfytype(io_type)"] --> comfytype_io["ComfyTypeIO / _ComfyType"]
    comfytype_io --> input_parent["Input.Parent"]
    input_parent --> io_type_prop["Input.io_type"]
    input_parent --> type_prop["Input.Type"]
    input_class["Input(id, options)"] --> input_dict["Input.as_dict()"]
    input_class --> get_io_type["Input.get_io_type()"]
```

Sources: [comfy_api/latest/_io.py:86-130](), [comfy_api/latest/_io.py:140-189]()

---

## Dynamic Inputs: DynamicCombo and Autogrow

### DynamicCombo

`_save_video_codec_input()` constructs a `DynamicCombo.Input` named `codec`. Its options are assembled according to the supplied `supported_codecs`: `auto`, `h264`, and `av1` are added only when present. The `h264` and `av1` options contain a nested `encoding` input with `auto` and `re-encode` choices; the re-encode choices expose a `crf` input. [comfy_extras/nodes_video.py:76-132]()

`SaveVideo.define_schema()` uses a `DynamicCombo.Input` for its `format` input and supplies codec-related choices as nested options. This illustrates a schema in which a selection controls which further inputs are presented. [comfy_extras/nodes_video.py:135-151]()

### Autogrow and dynamic groups

The supplied execution tests exercise `_DynamicGroup.Input` with a template containing a required float field `x` and an optional float field. The test schema sets `max=3`; another test sets `min=1` and `max=3`. [tests-unit/execution_test/dynamic_group_test.py:21-31]()[tests-unit/execution_test/dynamic_group_test.py:65-71]()

The tests pass dotted input names such as `rows.0.x` and `rows.2.x` to `execution.get_input_data()`. For an omitted middle row, the expected data contains a `None` value; the tests also exercise list-mode and lazy-mode variants. This documents the tested execution behavior of `_DynamicGroup`, without asserting that every dynamic-input API has the same behavior. [tests-unit/execution_test/dynamic_group_test.py:43-56]()

Validation tests confirm that an index exceeding the configured maximum, a non-numeric index, or a missing required group produces an `invalid_dynamic_input` error associated with the relevant input name. [tests-unit/execution_test/dynamic_group_test.py:59-95]()

| Mechanism | Code-level detail |
|---|---|
| `DynamicCombo.Option` | Options may contain nested inputs; shown in the codec schema helper. [comfy_extras/nodes_video.py:76-132]() |
| `_DynamicGroup.Input` | Defines a template and bounds in the tested schema. [tests-unit/execution_test/dynamic_group_test.py:24-31]()[tests-unit/execution_test/dynamic_group_test.py:65-71]() |
| Dotted group values | Tests use names such as `rows.0.x` and verify missing values and validation errors. [tests-unit/execution_test/dynamic_group_test.py:43-56]()[tests-unit/execution_test/dynamic_group_test.py:59-95]() |

### Diagram: schema definitions to execution data

```mermaid
flowchart LR
    save_video_schema["SaveVideo.define_schema()"] --> format_combo["DynamicCombo.Input(format)"]
    format_combo --> codec_options["_save_video_codec_input()"]
    codec_options --> encoding_options["encoding: auto or re-encode"]
    encoding_options --> crf_input["crf input"]

    group_schema["_DynamicGroup.Input(rows, template, min, max)"] --> dotted_values["rows.0.x / rows.2.x"]
    dotted_values --> get_input_data["execution.get_input_data()"]
    get_input_data --> async_map["_async_map_node_over_list()"]
    async_map --> group_execute["Group.execute(rows)"]
    dotted_values --> validation["validate_prompt()"]
    validation --> dynamic_error["invalid_dynamic_input"]
```

Sources: [comfy_extras/nodes_video.py:76-151](), [tests-unit/execution_test/dynamic_group_test.py:21-56](), [tests-unit/execution_test/dynamic_group_test.py:59-95]()

---

## PriceBadge

`PriceBadge` is in the requested advanced-type scope, but its definition, serialization, and usage sites are not included in the supplied code excerpts. Accordingly, this page does not specify its fields, evaluation behavior, or UI rendering contract. Its implementation should be documented from the corresponding definition in `comfy_api/latest/_io.py` and any actual node call sites. [comfy_api/latest/_io.py]()

Sources: [comfy_api/latest/_io.py]()

---

## Video and Audio Types

### `VideoInput`

`VideoInput` is an abstract base class. Subclasses must implement `get_components()`, `save_to()`, and `as_trimmed()`. `save_to()` accepts a path or byte stream, a container and codec selection, metadata, bit depth, CRF, color space, and preset. [comfy_api/latest/_input/video_types.py:9-67]()

The base class provides additional operations. `as_cropped()` materializes components by calling `get_components()`, normalizes the crop rectangle, and returns the input unchanged if the rectangle needs no crop. Otherwise, it builds a `VideoFromComponents` from cropped image and alpha tensors while carrying forward audio, frame rate, and metadata. [comfy_api/latest/_input/video_types.py:69-106]()

Other default methods include `get_stream_source()`, which serializes to a `BytesIO` buffer, `get_active_trim_window()`, and accessors for dimensions, bit depth, duration, frame count, and frame rate. The default dimension, duration, frame-count, and frame-rate implementations use `get_components()`. [comfy_api/latest/_input/video_types.py:108-186]()

### `VideoComponents` and concrete input implementations

`VideoComponents` is referenced by the abstract interface as the return type of `get_components()`. The supplied tests construct `VideoComponents` with image tensors, an `AudioInput`, a `Fraction` frame rate, and metadata; they also test duration calculations, dimensions, and color-space defaults for component-backed and file-backed videos. [tests-unit/comfy_api_test/video_types_test.py:26-45]()[tests-unit/comfy_api_test/video_types_test.py:81-119]()[tests-unit/comfy_api_test/video_types_test.py:176-184]()

The test imports identify `VideoFromFile` and `VideoFromComponents` as concrete implementations. The legacy `comfy_api/input_impl/video_types.py` module re-exports the latest implementation for backward compatibility. [tests-unit/comfy_api_test/video_types_test.py:10-12]()[comfy_api/input_impl/video_types.py:1-2]()

### Video node examples

`SaveWEBM.define_schema()` declares an image input, codec combo, frame rate, and CRF, and marks the node as an output node. Its `execute()` method encodes frames with PyAV and returns a `PreviewVideo` UI result pointing at the saved output. Its schema tooltip and implementation specify alpha preservation for RGBA input when using VP9. [comfy_extras/nodes_video.py:13-32]()[comfy_extras/nodes_video.py:34-74]()

`SaveVideo.define_schema()` declares a `Video` input and a `DynamicCombo` format input. The provided excerpt shows the start of that schema and its codec-option construction; it does not include the complete save execution path. [comfy_extras/nodes_video.py:135-151]()

### Diagram: video input API to node schema

```mermaid
flowchart LR
    video_input["VideoInput"] --> components["get_components()"]
    video_input --> save_to["save_to(path, format, codec, metadata)"]
    video_input --> trim_crop["as_trimmed() / as_cropped()"]
    components --> video_components["VideoComponents"]
    video_components --> image_frames["images"]
    video_components --> audio_data["audio"]
    video_components --> frame_rate["frame_rate"]
    video_components --> metadata["metadata"]

    save_video["SaveVideo.define_schema()"] --> video_socket["Video.Input(video)"]
    save_video --> format_combo["DynamicCombo.Input(format)"]
    save_webm["SaveWEBM.define_schema()"] --> image_socket["Image.Input(images)"]
    save_webm --> webm_execute["SaveWEBM.execute()"]
    webm_execute --> preview["ui.PreviewVideo"]
```

Sources: [comfy_api/latest/_input/video_types.py:9-186](), [tests-unit/comfy_api_test/video_types_test.py:26-45](), [comfy_extras/nodes_video.py:13-74](), [comfy_extras/nodes_video.py:135-151]()

---

## Curve Types

The supplied file list identifies `comfy_api/latest/_input/curve_types.py` and `comfy_extras/nodes_curve.py` as curve-related implementation paths, but their contents are not included in the excerpts. Consequently, this page does not claim a specific curve data structure, interpolation method, widget contract, or node execution flow. [comfy_api/latest/_input/curve_types.py]()[comfy_extras/nodes_curve.py]()

Sources: [comfy_api/latest/_input/curve_types.py](), [comfy_extras/nodes_curve.py]()

---

## Other Specialized I/O Patterns

The legacy `IO` enum includes data types beyond primitive values, including `CONDITIONING`, `MODEL`, `CLIP`, `VAE`, `AUDIO`, `VIDEO`, `POINT`, `BBOX`, `SEGS`, and `FACE_ANALYSIS`. It also defines the composite aliases `NUMBER` (`FLOAT,INT`) and `PRIMITIVE` (`STRING,FLOAT,INT,BOOLEAN`). [comfy/comfy_types/node_typing.py:16-62]()

V3 input metadata supports `lazy` and `rawLink` flags. The legacy `InputTypeOptions` describes `lazy` as lazy evaluation and `rawLink` as receiving a link reference rather than the evaluated value when a link exists. V3 `Input` stores the corresponding `lazy` and `rawLink` properties and includes them in its serialized representation when set. [comfy/comfy_types/node_typing.py:96-118]()[comfy_api/latest/_io.py:160-183]()

Sources: [comfy/comfy_types/node_typing.py:16-62](), [comfy/comfy_types/node_typing.py:96-118](), [comfy_api/latest/_io.py:160-183]()

---

## Code Entity Map

### Diagram: advanced I/O names and code entities

```mermaid
flowchart TB
    advanced_inputs["V3 input metadata"] --> input_class["Input"]
    input_class --> io_type["io_type"]
    input_class --> as_dict["as_dict()"]

    conditional_inputs["Conditional parameter selection"] --> dynamic_combo["DynamicCombo.Input"]
    dynamic_combo --> save_video_schema["SaveVideo.define_schema()"]
    dynamic_combo --> codec_helper["_save_video_codec_input()"]

    repeated_inputs["Repeated template inputs"] --> dynamic_group["_DynamicGroup.Input"]
    dynamic_group --> prompt_validation["execution.validate_prompt()"]
    dynamic_group --> input_data["execution.get_input_data()"]

    video_io["Video values"] --> video_input_class["VideoInput"]
    video_input_class --> components["VideoComponents"]
    video_nodes["Video output nodes"] --> save_webm["SaveWEBM.execute()"]
    video_nodes --> save_video["SaveVideo.define_schema()"]

    curve_io["Curve type implementation"] --> curve_types_file["comfy_api/latest/_input/curve_types.py"]
    curve_nodes["Curve nodes"] --> nodes_curve_file["comfy_extras/nodes_curve.py"]

    scoped_names["MultiType / MatchType / PriceBadge"] --> io_file["comfy_api/latest/_io.py"]
```

Sources: [comfy_api/latest/_io.py:140-189](), [comfy_extras/nodes_video.py:76-151](), [tests-unit/execution_test/dynamic_group_test.py:21-95](), [comfy_api/latest/_input/video_types.py:9-48](), [comfy_api/latest/_input/curve_types.py](), [comfy_extras/nodes_curve.py]()

### Diagram: V3 schema and legacy type-hint spaces

```mermaid
flowchart LR
    v3_schema["V3 schema inputs"] --> v3_input["comfy_api.latest._io.Input"]
    v3_input --> v3_type["ComfyType.io_type"]
    v3_input --> v3_metadata["optional / lazy / rawLink / advanced"]

    legacy_schema["Legacy input type hints"] --> legacy_options["InputTypeOptions"]
    legacy_options --> legacy_io["IO enum"]
    legacy_io --> wildcard["ANY (*)"]
    legacy_io --> aliases["NUMBER / PRIMITIVE"]
    legacy_io --> video["VIDEO"]
```

Sources: [comfy_api/latest/_io.py:86-130](), [comfy_api/latest/_io.py:140-183](), [comfy/comfy_types/node_typing.py:16-62](), [comfy/comfy_types/node_typing.py:96-118]()

---

## Summary

The supplied excerpts establish the V3 `Input` metadata model, dynamic combo construction for video codec options, tested dynamic-group execution and validation behavior, and the abstract video input contract. They also identify code paths for `MultiType`, `MatchType`, `PriceBadge`, and curve types, but do not include enough implementation detail to document those contracts precisely. [comfy_api/latest/_io.py:86-189]()[comfy_extras/nodes_video.py:76-151]()[tests-unit/execution_test/dynamic_group_test.py:21-95]()[comfy_api/latest/_input/video_types.py:9-186]()[comfy_api/latest/_input/curve_types.py]()[comfy_extras/nodes_curve.py]()

Sources: [comfy_api/latest/_io.py:86-189](), [comfy_extras/nodes_video.py:76-151](), [tests-unit/execution_test/dynamic_group_test.py:21-95](), [comfy_api/latest/_input/video_types.py:9-186](), [comfy_api/latest/_input/curve_types.py](), [comfy_extras/nodes_curve.py]()

---

# Page: Cache Provider System

# Cache Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/memory_management.py](comfy/memory_management.py)
- [comfy/model_prefetch.py](comfy/model_prefetch.py)
- [comfy/pinned_memory.py](comfy/pinned_memory.py)
- [comfy_api/latest/__init__.py](comfy_api/latest/__init__.py)
- [comfy_api/latest/_caching.py](comfy_api/latest/_caching.py)
- [comfy_execution/cache_provider.py](comfy_execution/cache_provider.py)
- [comfy_execution/caching.py](comfy_execution/caching.py)
- [comfy_execution/graph.py](comfy_execution/graph.py)
- [tests-unit/execution_test/dynamic_inputs_test.py](tests-unit/execution_test/dynamic_inputs_test.py)
- [tests-unit/execution_test/test_cache_provider.py](tests-unit/execution_test/test_cache_provider.py)

</details>



## Purpose and scope

This page documents ComfyUI’s external cache-provider API: its public provider types, registration entry points, and the cache-key serialization and registry utilities visible in the supplied source. The API is intended to let providers share cached node outputs across ComfyUI instances. Details of the full `BasicCache` lookup/store integration are outside the supplied source excerpts, so this page does not assume behavior beyond the provider interface and registration code shown. [comfy_api/latest/__init__.py:86-114](), [comfy_api/latest/_caching.py:19-42](), [comfy_execution/cache_provider.py:1-138]()

Sources: [comfy_api/latest/__init__.py:86-114](), [comfy_api/latest/_caching.py:19-42](), [comfy_execution/cache_provider.py:1-138]()

## Overview

`ComfyAPI_latest` exposes a nested `Caching` API, also exported as the top-level `Caching` alias. Its `CacheProvider`, `CacheContext`, and `CacheValue` types are imported from `comfy_api.latest._caching`. Providers implement asynchronous lookup and store methods; they may also override a synchronous policy method and prompt lifecycle hooks. [comfy_api/latest/__init__.py:18-26](), [comfy_api/latest/__init__.py:86-114](), [comfy_api/latest/__init__.py:151-153](), [comfy_api/latest/_caching.py:6-42]()

The registry in `comfy_execution/cache_provider.py` maintains providers in registration order and publishes a tuple snapshot after changes. The same module provides deterministic cache-key serialization utilities. [comfy_execution/cache_provider.py:13-53](), [comfy_execution/cache_provider.py:56-97]()

### Natural-language concepts mapped to code entities

**Diagram: Public cache-provider API and registry**

```mermaid
flowchart LR
    Extension["Extension code"] --> Caching["comfy_api.latest.Caching"]
    Caching --> Register["Caching.register_provider"]
    Register --> Registry["register_cache_provider"]
    Registry --> Providers["_providers"]
    Providers --> Snapshot["_providers_snapshot"]
    Provider["CacheProvider implementation"] --> Lookup["on_lookup"]
    Provider --> Store["on_store"]
    Provider --> Policy["should_cache"]
    Provider --> Lifecycle["on_prompt_start / on_prompt_end"]
    Context["CacheContext"] --> Lookup
    Context --> Policy
    Value["CacheValue"] --> Store
```

Sources: [comfy_api/latest/__init__.py:86-114](), [comfy_api/latest/_caching.py:6-42](), [comfy_execution/cache_provider.py:13-42]()

**Diagram: Cache-key representation mapped to serialization entities**

```mermaid
flowchart LR
    Key["Cache key"] --> Canonicalize["_canonicalize"]
    Canonicalize --> JSON["json.dumps with sorted keys"]
    JSON --> SHA["hashlib.sha256"]
    SHA --> Digest["_serialize_cache_key result"]
    Unsupported["Unsupported value"] --> Failure["ValueError during canonicalization"]
    Failure --> NoneResult["_serialize_cache_key returns None"]
    Digest --> Context["CacheContext.cache_key_hash"]
```

Sources: [comfy_execution/cache_provider.py:56-97](), [comfy_api/latest/_caching.py:6-11]()

### Provider contract at a glance

| Entity | Contract |
|---|---|
| `CacheContext` | Carries `node_id`, `class_type`, and a SHA256 hex digest in `cache_key_hash`. [comfy_api/latest/_caching.py:6-11]() |
| `CacheValue` | Carries an `outputs` list and optional `ui` dictionary. [comfy_api/latest/_caching.py:13-17]() |
| `CacheProvider.on_lookup` | Asynchronous lookup method; returns `CacheValue` when found or `None` otherwise. [comfy_api/latest/_caching.py:24-27]() |
| `CacheProvider.on_store` | Asynchronous store method; the interface documentation says it is dispatched via `asyncio.create_task`. [comfy_api/latest/_caching.py:29-32]() |
| `CacheProvider.should_cache` | Synchronous policy hook; defaults to `True`. [comfy_api/latest/_caching.py:34-36]() |
| `CacheProvider.on_prompt_start`, `on_prompt_end` | Synchronous lifecycle hooks with no-op base implementations. [comfy_api/latest/_caching.py:38-42]() |

Sources: [comfy_api/latest/_caching.py:6-42]()

## Provider interface

### `CacheContext` and `CacheValue`

`CacheContext` is a dataclass with three fields: `node_id`, `class_type`, and `cache_key_hash`. The hash field is documented as a SHA256 hex digest. The available type definition does not include prompt-wide metadata or the node’s input data. [comfy_api/latest/_caching.py:6-11]()

`CacheValue` is a dataclass containing `outputs: list` and `ui: dict = None`. The interface does not constrain the contents of either field further in the supplied definition. [comfy_api/latest/_caching.py:13-17]()

Sources: [comfy_api/latest/_caching.py:6-17]()

### `CacheProvider` methods

`CacheProvider` is an abstract base class. Implementations must provide both `on_lookup(context)` and `on_store(context, value)`. The lookup contract returns `Optional[CacheValue]`; the store contract returns `None`. [comfy_api/latest/_caching.py:19-32]()

The base class supplies `should_cache(context, value=None)`, which returns `True`, and no-op `on_prompt_start(prompt_id)` and `on_prompt_end(prompt_id)` hooks. These methods are synchronous in the interface. [comfy_api/latest/_caching.py:34-42]()

| Method | Required | Input | Interface behavior |
|---|---:|---|---|
| `on_lookup` | Yes | `CacheContext` | Asynchronously return a cached `CacheValue`, or `None` for no result. [comfy_api/latest/_caching.py:24-27]() |
| `on_store` | Yes | `CacheContext`, `CacheValue` | Asynchronously store a value; the interface documentation says dispatch uses `asyncio.create_task`. [comfy_api/latest/_caching.py:29-32]() |
| `should_cache` | No | `CacheContext`, optional `CacheValue` | Return `False` to opt out; base implementation returns `True`. [comfy_api/latest/_caching.py:34-36]() |
| `on_prompt_start` | No | `prompt_id` | Optional synchronous prompt-start hook; base implementation does nothing. [comfy_api/latest/_caching.py:38-39]() |
| `on_prompt_end` | No | `prompt_id` | Optional synchronous prompt-end hook; base implementation does nothing. [comfy_api/latest/_caching.py:41-42]() |

Provider methods are documented as isolated from execution-breaking exceptions in the abstract base class docstring. The supplied source does not show the caller-side exception handling, so implementations should still handle expected backend errors and operational concerns themselves. [comfy_api/latest/_caching.py:19-22]()

Sources: [comfy_api/latest/_caching.py:19-42]()

## Registration and lifecycle

### Public registration entry point

`ComfyAPI_latest` constructs a `Caching` API object and exports the nested class under the module-level `Caching` alias. `register_provider` and `unregister_provider` are asynchronous methods; each imports and delegates to the corresponding synchronous function in `comfy_execution.cache_provider`. [comfy_api/latest/__init__.py:18-26](), [comfy_api/latest/__init__.py:86-114](), [comfy_api/latest/__init__.py:151-153]()

The API documentation describes provider calls as occurring in registration order. In the registry, duplicate registration is detected and logged rather than appending a second instance; unregistering an absent provider is also logged. [comfy_api/latest/__init__.py:106-114](), [comfy_execution/cache_provider.py:18-38]()

### Registry behavior

The registry stores providers in `_providers`, protects updates with `_providers_lock`, and refreshes `_providers_snapshot` after each successful registration or removal. `_get_cache_providers()` returns the current tuple snapshot, while `_has_cache_providers()` checks whether that snapshot is nonempty. [comfy_execution/cache_provider.py:13-16](), [comfy_execution/cache_provider.py:18-46]()

**Diagram: Registration and registry state**

```mermaid
sequenceDiagram
    participant Extension as "Extension code"
    participant API as "Caching.register_provider"
    participant Register as "register_cache_provider"
    participant Lock as "_providers_lock"
    participant List as "_providers"
    participant Snapshot as "_providers_snapshot"

    Extension->>API: "register_provider(provider)"
    API->>Register: "register_cache_provider(provider)"
    Register->>Lock: "acquire"
    Register->>List: "check duplicate, append if new"
    Register->>Snapshot: "replace with tuple(_providers)"
    Register->>Lock: "release"
    Extension->>API: "unregister_provider(provider)"
    API->>Register: "unregister_cache_provider(provider)"
    Register->>Snapshot: "refresh after successful removal"
```

Sources: [comfy_api/latest/__init__.py:106-114](), [comfy_execution/cache_provider.py:13-46]()

### Extension initialization

`ComfyExtension.on_load()` is the extension load hook intended for initializing global resources. The supplied API file does not itself show cache-provider registration being invoked from `on_load`; an extension must arrange registration through its own initialization flow. [comfy_api/latest/__init__.py:116-122](), [comfy_api/latest/__init__.py:86-114]()

Sources: [comfy_api/latest/__init__.py:86-114](), [comfy_api/latest/__init__.py:116-122]()

## Cache-key serialization

### Canonicalization

`_canonicalize(obj)` converts supported values into deterministic JSON-serializable forms. It marks sets, frozensets, tuples, dictionaries, and bytes with tagged representations; primitive values include their Python type name. Set-like values and dictionary entries are sorted using JSON serialization as the ordering key. Unsupported types raise `ValueError`. [comfy_execution/cache_provider.py:56-85]()

| Input | Canonical representation |
|---|---|
| `frozenset` | Tagged `__frozenset__` form with sorted canonicalized items. [comfy_execution/cache_provider.py:61-65]() |
| `set` | Tagged `__set__` form with sorted canonicalized items. [comfy_execution/cache_provider.py:66-70]() |
| `tuple` | Tagged `__tuple__` form containing canonicalized items. [comfy_execution/cache_provider.py:71-72]() |
| `list` | List of recursively canonicalized items. [comfy_execution/cache_provider.py:73-74]() |
| `dict` | Tagged `__dict__` form containing sorted canonicalized key/value pairs. [comfy_execution/cache_provider.py:75-79]() |
| Primitive (`int`, `float`, `str`, `bool`, `None`) | Pair of type name and value. [comfy_execution/cache_provider.py:80-81]() |
| `bytes` | Tagged `__bytes__` form containing the hexadecimal bytes. [comfy_execution/cache_provider.py:82-83]() |
| Other types | Raise `ValueError`. [comfy_execution/cache_provider.py:84-85]() |

### `_serialize_cache_key`

`_serialize_cache_key(cache_key)` canonicalizes the key, serializes it as compact JSON with sorted keys, and returns a SHA256 hexadecimal digest. If canonicalization or serialization fails, it logs a warning and returns `None`; the module documents this result as the signal for skipping external caching. [comfy_execution/cache_provider.py:88-97]()

The canonical form is designed to avoid dependence on nondeterministic set iteration order and to use JSON rather than pickle for cross-session stability. [comfy_execution/cache_provider.py:56-60](), [comfy_execution/cache_provider.py:88-94]()

### Self-unequal values

`_contains_self_unequal(obj)` detects values for which equality with themselves is false, such as NaN, and recursively checks supported containers and objects with a `value` attribute. Its docstring explains that local equality-based matching and externally serialized matching can diverge for such values. The supplied excerpts show this helper but do not show where the cache integration applies it. [comfy_execution/cache_provider.py:100-114]()

Sources: [comfy_execution/cache_provider.py:56-114]()

## Cache execution context

### Node cache-key inputs

The visible portion of `comfy_execution/caching.py` defines `CacheKeySet` and two key strategies. `CacheKeySetID` keys nodes by `(node_id, class_type)`. `CacheKeySetInputSignature` derives a signature from a node and its ordered ancestry, incorporating node class, change state, and inputs. [comfy_execution/caching.py:27-49](), [comfy_execution/caching.py:68-108](), [comfy_execution/caching.py:110-150]()

Input signatures include a node ID when configured to do so, when the class is marked `NOT_IDEMPOTENT`, or when its legacy input declaration contains a `UNIQUE_ID` hidden input. Linked inputs are represented using an ancestor index and socket; constant inputs are included directly. [comfy_execution/caching.py:20-25](), [comfy_execution/caching.py:110-128]()

`to_hashable` recursively converts primitives, mappings, and sequences to hashable forms. For other objects, it returns an `Unhashable` sentinel containing NaN; the visible excerpt notes that tensors and other objects are not supported by this conversion. [comfy_execution/caching.py:51-66]()

Sources: [comfy_execution/caching.py:20-25](), [comfy_execution/caching.py:27-49](), [comfy_execution/caching.py:51-66](), [comfy_execution/caching.py:68-150]()

### Boundary between local cache and external provider API

The available source shows the external provider data contract (`CacheContext` and `CacheValue`) and the key-serialization utilities. It does not include the remainder of `BasicCache`, so the precise call sites that construct contexts, invoke provider lookup/store hooks, or populate local cache entries cannot be documented from these excerpts. The interface documentation states that lookup is called on a local cache miss and storage is called after local storage. [comfy_api/latest/_caching.py:24-32]()

**Diagram: Cache concepts mapped to provided code entities**

```mermaid
flowchart TD
    Prompt["DynamicPrompt"] --> KeySet["CacheKeySet"]
    KeySet --> IDKey["CacheKeySetID"]
    KeySet --> SignatureKey["CacheKeySetInputSignature"]
    SignatureKey --> Signature["get_node_signature"]
    Signature --> Hashable["to_hashable"]
    Key["External cache key"] --> Serialize["_serialize_cache_key"]
    Serialize --> Hash["SHA256 digest"]
    Hash --> Context["CacheContext.cache_key_hash"]
    Context --> Provider["CacheProvider.on_lookup / on_store"]
    Value["CacheValue.outputs / ui"] --> Provider
```

Sources: [comfy_execution/caching.py:10](), [comfy_execution/caching.py:27-49](), [comfy_execution/caching.py:51-66](), [comfy_execution/caching.py:68-108](), [comfy_execution/cache_provider.py:88-97](), [comfy_api/latest/_caching.py:6-32]()

## Implementing an external provider

A provider implementation should subclass `Caching.CacheProvider` (or the re-exported `CacheProvider` type), implement both required asynchronous methods, and register an instance through `Caching.register_provider`. The API’s own example uses this pattern. [comfy_api/latest/__init__.py:91-103](), [comfy_api/latest/__init__.py:104-109](), [comfy_api/latest/_caching.py:19-32]()

Implementation considerations grounded in the interface:

- Use `context.cache_key_hash` as the supplied deterministic key and retain the accompanying `node_id` and `class_type` metadata as needed by the backend. [comfy_api/latest/_caching.py:6-11]()
- Return `None` from `on_lookup` when the backend has no matching value; return a `CacheValue` when it does. [comfy_api/latest/_caching.py:24-27]()
- Store the complete `CacheValue` contract, including `outputs` and any `ui` data the provider intends to preserve. [comfy_api/latest/_caching.py:13-17](), [comfy_api/latest/_caching.py:29-32]()
- Override `should_cache` when a provider needs to reject particular contexts or values; the base policy accepts by default. [comfy_api/latest/_caching.py:34-36]()
- Use the prompt lifecycle hooks for provider-side prompt-scoped bookkeeping when appropriate; their base implementations are no-ops. [comfy_api/latest/_caching.py:38-42]()

The registry prevents duplicate instances according to equality membership in `_providers`; provider implementations should therefore register and unregister the same instance they manage. [comfy_execution/cache_provider.py:18-38]()

Sources: [comfy_api/latest/__init__.py:91-114](), [comfy_api/latest/_caching.py:6-42](), [comfy_execution/cache_provider.py:18-38]()

## Failure and value-size utilities

`_estimate_value_size(value)` estimates tensor payload size by recursively visiting outputs in a `CacheValue` and summing `numel() * element_size()` for PyTorch tensors. It traverses dictionary values and list/tuple elements; if PyTorch cannot be imported, it returns zero. The supplied source does not show this utility being called by the provider orchestration path. [comfy_execution/cache_provider.py:117-138]()

The provider base-class documentation says exceptions from provider methods are caught by the caller and do not break execution. The caller code is not present in the supplied excerpts, so no stronger claims about logging, retry behavior, task cleanup, or failure policy are made here. [comfy_api/latest/_caching.py:19-22]()

Sources: [comfy_execution/cache_provider.py:117-138](), [comfy_api/latest/_caching.py:19-22]()

## Key files and symbols

| File | Relevant entities |
|---|---|
| `comfy_api/latest/_caching.py` | `CacheContext`, `CacheValue`, `CacheProvider`. [comfy_api/latest/_caching.py:6-42]() |
| `comfy_api/latest/__init__.py` | `ComfyAPI_latest.Caching`, `register_provider`, `unregister_provider`, `Caching` alias. [comfy_api/latest/__init__.py:18-26](), [comfy_api/latest/__init__.py:86-114](), [comfy_api/latest/__init__.py:151-153]() |
| `comfy_execution/cache_provider.py` | Registry functions, `_canonicalize`, `_serialize_cache_key`, `_contains_self_unequal`, `_estimate_value_size`. [comfy_execution/cache_provider.py:13-138]() |
| `comfy_execution/caching.py` | `CacheKeySet`, `CacheKeySetID`, `CacheKeySetInputSignature`, and hashability conversion. [comfy_execution/caching.py:27-150]() |

Sources: [comfy_api/latest/_caching.py:6-42](), [comfy_api/latest/__init__.py:18-26](), [comfy_api/latest/__init__.py:86-114](), [comfy_api/latest/__init__.py:151-153](), [comfy_execution/cache_provider.py:13-138](), [comfy_execution/caching.py:27-150]()

---

# Page: API and Programmatic Usage

# API and Programmatic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [default_workflow.json](default_workflow.json)
- [openapi.yaml](openapi.yaml)
- [tests-unit/server_test/test_ws_workflow_metadata.py](tests-unit/server_test/test_ws_workflow_metadata.py)

</details>



## Purpose and scope

This page introduces the interfaces used to control ComfyUI programmatically and explains how they fit together: HTTP requests submit work and retrieve resources, WebSocket messages support live monitoring, workflow JSON represents the graph, and ComfyAPI Latest provides a framework for Python-side extensions. Detailed specifications belong to the child pages.

Sources: [openapi.yaml:3-86](), [tests-unit/server_test/test_ws_workflow_metadata.py:30-75]()

## Programmatic interface overview

The API topics form a path from a client’s workflow representation to execution and monitoring. Asset schemas also describe resources that clients may need to reference or manage. For endpoint details, see [REST API Reference](#7.1); for event details, see [WebSocket Protocol](#7.2); for graph structure, see [Workflow JSON Format](#7.3); and for Python extension interfaces, see [ComfyAPI Latest Framework](#7.4).

Sources: [openapi.yaml:3-86](), [tests-unit/server_test/test_ws_workflow_metadata.py:30-75]()

### From client intent to server-side entities

**Diagram: Workflow submission and live monitoring**

```mermaid
flowchart LR
    Client["Programmatic client"]
    Workflow["Workflow JSON"]
    Prompt["/prompt"]
    PromptServer["PromptServer"]
    Execution["Workflow execution"]
    WebSocket["WebSocket messages"]
    Events["executing / executed / execution_success"]
    Client --> Workflow --> Prompt --> PromptServer --> Execution
    PromptServer --> WebSocket --> Events --> Client
```

Sources: [tests-unit/server_test/test_ws_workflow_metadata.py:18-33](), [tests-unit/server_test/test_ws_workflow_metadata.py:42-75]()

### From generated output to asset representation

**Diagram: Asset concepts in the API schema**

```mermaid
flowchart LR
    Output["Generated output"]
    Asset["Asset"]
    Identity["id / hash"]
    Metadata["name / mime_type / tags"]
    Preview["preview_id / preview_url"]
    Loader["loader_path"]
    Output --> Asset
    Asset --> Identity
    Asset --> Metadata
    Asset --> Preview
    Asset --> Loader
```

Sources: [openapi.yaml:3-86]()

## REST API overview

The HTTP API is the request/response surface for programmatic interaction. The child reference covers workflow submission, queue and history queries, node information, output viewing, execution control, system statistics, model management, jobs, and assets. The provided OpenAPI schema defines an `Asset` with identifiers, content metadata, preview fields, and a `loader_path` intended for loader widgets. For details, see [REST API Reference](#7.1).

Sources: [openapi.yaml:3-86]()

## WebSocket protocol overview

The WebSocket protocol complements HTTP by carrying execution-related messages to clients. Tests exercise `PromptServer.send_sync` with events including `executing`, `executed`, and `execution_success`; they also verify that workflow metadata can be attached to eligible outgoing messages, while status and binary messages are left unchanged. For the event catalog and binary payload details, see [WebSocket Protocol](#7.2).

Sources: [tests-unit/server_test/test_ws_workflow_metadata.py:18-75]()

## Workflow JSON format

Workflow JSON is the graph representation used by programmatic workflows. The server-side tests show workflow metadata being read from `extra_pnginfo.workflow`, including an `id`, and carried as `workflow_id` when valid. The child page covers node definitions, connections, metadata, and blueprint/subgraph structures. For details, see [Workflow JSON Format](#7.3).

Sources: [tests-unit/server_test/test_ws_workflow_metadata.py:113-165]()

## ComfyAPI Latest Framework

ComfyAPI Latest is the Python-side framework topic in this API section. Its child page covers the execution and caching interfaces, UI helpers, feature flags, async-to-sync bridging, and API versioning. This overview does not prescribe implementation details; see [ComfyAPI Latest Framework](#7.4) for the framework reference.

Sources: [tests-unit/server_test/test_ws_workflow_metadata.py:9-10]()

## Related pages

- [REST API Reference](#7.1)
- [WebSocket Protocol](#7.2)
- [Workflow JSON Format](#7.3)
- [ComfyAPI Latest Framework](#7.4)

Sources: [openapi.yaml:3-86](), [tests-unit/server_test/test_ws_workflow_metadata.py:18-33]()

---

# Page: REST API Reference

# REST API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/asset_export.py](app/asset_export.py)
- [app/assets/services/asset_management.py](app/assets/services/asset_management.py)
- [app/assets/services/schemas.py](app/assets/services/schemas.py)
- [app/model_manager.py](app/model_manager.py)
- [app/user_manager.py](app/user_manager.py)
- [comfy/cli_args.py](comfy/cli_args.py)
- [comfy/model_management.py](comfy/model_management.py)
- [comfy_execution/jobs.py](comfy_execution/jobs.py)
- [comfy_extras/nodes_text.py](comfy_extras/nodes_text.py)
- [default_workflow.json](default_workflow.json)
- [execution.py](execution.py)
- [folder_paths.py](folder_paths.py)
- [main.py](main.py)
- [openapi.yaml](openapi.yaml)
- [server.py](server.py)
- [tests-unit/app_test/model_manager_test.py](tests-unit/app_test/model_manager_test.py)
- [tests-unit/asset_export_test/__init__.py](tests-unit/asset_export_test/__init__.py)
- [tests-unit/asset_export_test/test_asset_export.py](tests-unit/asset_export_test/test_asset_export.py)
- [tests-unit/assets_test/services/test_export_files.py](tests-unit/assets_test/services/test_export_files.py)
- [tests-unit/comfy_test/folder_path_test.py](tests-unit/comfy_test/folder_path_test.py)
- [tests-unit/prompt_server_test/user_manager_test.py](tests-unit/prompt_server_test/user_manager_test.py)
- [tests-unit/security_test/__init__.py](tests-unit/security_test/__init__.py)
- [tests-unit/security_test/test_ghsa_779p_02_preview_traversal.py](tests-unit/security_test/test_ghsa_779p_02_preview_traversal.py)
- [tests-unit/security_test/test_ghsa_779p_03_annotated_traversal.py](tests-unit/security_test/test_ghsa_779p_03_annotated_traversal.py)
- [tests-unit/security_test/test_ghsa_779p_04_userdata_xss.py](tests-unit/security_test/test_ghsa_779p_04_userdata_xss.py)
- [tests-unit/server_test/test_ws_workflow_metadata.py](tests-unit/server_test/test_ws_workflow_metadata.py)
- [tests/execution/test_jobs.py](tests/execution/test_jobs.py)

</details>



## Purpose and Scope

This page documents ComfyUI’s HTTP API for workflow submission, queue and job inspection, node and system introspection, file access, model discovery, and asset management. The server is built with `aiohttp`; its server module imports the execution engine, job helpers, model manager, user manager, asset services, and route managers [server.py:8-70](). The supplied code excerpts show server setup and supporting types, but do not include the endpoint-handler definitions for every route covered below. Where route-specific behavior is described, citations point to the implementation locations identified by the existing route references.

**Sources:** [server.py:8-70](), [comfy_execution/jobs.py:1-50]()

---

## API Architecture and Data Flow

`PromptServer` owns the HTTP application and routes requests to handlers. The server module imports `execution`, job utilities, `ModelFileManager`, `UserManager`, and the asset services, connecting the HTTP layer to those subsystems [server.py:8-70](). Request middleware can add CORS headers, compress JSON or plain-text responses when gzip is accepted, and emit warnings for deprecated frontend paths [server.py:127-174]().

The queue and job APIs use related but distinct data: queue entries are normalized from tuples, while history entries and outputs are normalized for job responses [comfy_execution/jobs.py:85-110](), [comfy_execution/jobs.py:186-194](). The job helpers define lifecycle status strings and validate client-supplied job IDs as canonical lowercase, hyphenated UUIDs [comfy_execution/jobs.py:23-50]().

### System Architecture Diagram

```mermaid
graph TB
    Client["HTTP client"] --> PromptServer["PromptServer in server.py"]
    PromptServer --> Middleware["aiohttp middleware"]
    Middleware --> Routes["HTTP route handlers"]
    Routes --> Execution["execution"]
    Routes --> Jobs["comfy_execution.jobs"]
    Routes --> UserManager["UserManager"]
    Routes --> ModelFileManager["ModelFileManager"]
    Routes --> AssetServices["app.assets services"]
    Execution --> Queue["PromptQueue"]
    Queue --> Worker["prompt_worker"]
    Worker --> ExecutionEngine["execution engine"]
```

**Sources:** [server.py:8-70](), [server.py:127-174](), [comfy_execution/jobs.py:23-50]()

### Request-to-Code Mapping

| HTTP concern | Code entities | Role |
|---|---|---|
| Request dispatch | `PromptServer`, `aiohttp.web` | Server and HTTP application layer [server.py:33-35](), [server.py:8-10]() |
| Job identity and status | `validate_job_id`, `JobStatus` | Enforce ID form and expose job lifecycle constants [comfy_execution/jobs.py:23-50]() |
| Queue/history response shaping | `normalize_queue_item`, `normalize_outputs` | Convert internal queue and output data for API use [comfy_execution/jobs.py:85-110](), [comfy_execution/jobs.py:186-194]() |
| Model inventory | `ModelFileManager`, `get_model_file_list` | Enumerate model folders and cached file listings [app/model_manager.py:15-28](), [app/model_manager.py:105-119]() |
| User-scoped data | `UserManager`, `get_request_user_filepath` | Resolve user identity and constrain user-data paths [app/user_manager.py:36-70](), [app/user_manager.py:72-103]() |
| Asset representation | `Asset` schema | Describe asset identifiers, hashes, metadata, MIME type, preview, and size [openapi.yaml:1-86]() |

**Sources:** [server.py:8-70](), [comfy_execution/jobs.py:23-50](), [app/model_manager.py:15-28](), [app/user_manager.py:36-103](), [openapi.yaml:1-86]()

---

## Core Endpoints Reference

### Workflow Execution

#### `POST /prompt`

Submits a workflow prompt for execution. The route uses prompt validation and queueing, and accepts a client-provided prompt identifier when supplied; job IDs are checked by `validate_job_id`, which rejects non-string values and UUID spellings that are not canonical lowercase hyphenated form [server.py:241-286](), [comfy_execution/jobs.py:34-50](). The jobs test suite also documents that invalid IDs raised by this validator cause `POST /prompt` to reject the request [tests/execution/test_jobs.py:21-43]().

The prompt route’s exact request schema and response fields are not present in the supplied server excerpt. Clients should treat the route implementation as authoritative for fields beyond the job-ID behavior documented here.

**Sources:** [server.py:241-286](), [comfy_execution/jobs.py:34-50](), [tests/execution/test_jobs.py:21-43]()

#### `GET /queue` and `POST /queue`

The queue endpoints expose queue state and queue-control operations. Queue items are represented internally as tuples; the job normalization helper expects a five-element item with sensitive data already removed, then extracts prompt ID and workflow metadata [comfy_execution/jobs.py:186-194](). The server also defines `_remove_sensitive_from_queue` to truncate queue item tuples before returning them [server.py:113-115]().

**Sources:** [server.py:113-115](), [server.py:716-917](), [comfy_execution/jobs.py:186-194]()

#### `POST /interrupt`

Interrupts execution, with job cancellation classified as running, pending, terminal, or unknown. The job utility constants describe running work as interruptible and pending work as removable from the queue; terminal cancellation is a no-op [comfy_execution/jobs.py:12-20](). The server imports `cancel_job`, `CANCEL_PENDING`, and `CANCEL_RUNNING` for job cancellation handling [server.py:11-20]().

**Sources:** [comfy_execution/jobs.py:12-20](), [server.py:11-20]()

### Jobs API

#### `/api/jobs`

The jobs API presents queued and historical work through a unified job representation. `JobStatus` defines `pending`, `in_progress`, `completed`, `failed`, and `cancelled` [comfy_execution/jobs.py:23-31](). Job helpers normalize queue items and history data, summarize outputs, and determine which output items can be previewed [comfy_execution/jobs.py:85-110](), [comfy_execution/jobs.py:142-170](), [comfy_execution/jobs.py:186-194]().

| Operation | Purpose |
|---|---|
| `GET /api/jobs` | List jobs from queue and history through normalized job data [server.py:716-917](), [comfy_execution/jobs.py:186-194]() |
| `GET /api/jobs/{id}` | Retrieve a job by ID and normalize its history representation [server.py:716-917](), [comfy_execution/jobs.py:130-139]() |
| `DELETE /api/jobs/{id}` | Cancel or remove a job according to its running/pending/terminal classification [server.py:716-917](), [comfy_execution/jobs.py:12-20]() |

Exact query parameters and response envelope fields are defined by the route handlers; those handler bodies are not included in the supplied excerpts.

#### Job normalization flow

```mermaid
graph LR
    QueueState["PromptQueue item"] --> RemoveSensitive["_remove_sensitive_from_queue"]
    RemoveSensitive --> NormalizeQueue["normalize_queue_item"]
    HistoryState["history item"] --> NormalizeHistory["normalize_history_item"]
    NormalizeQueue --> JobRecord["normalized job"]
    NormalizeHistory --> JobRecord
    JobRecord --> OutputSummary["get_outputs_summary"]
    OutputSummary --> PreviewTest["is_previewable"]
```

**Sources:** [server.py:113-115](), [server.py:716-917](), [comfy_execution/jobs.py:142-194]()

### History

#### `GET /history`

Returns execution history, with optional lookup by prompt identifier. The jobs subsystem includes helpers for normalizing history items and retrieving job creation times, and the server imports the job lookup functions used by job-oriented routes [comfy_execution/jobs.py:130-139](), [server.py:11-20](). The exact history query parameters and serialized response are not shown in the supplied handler excerpt.

**Sources:** [server.py:11-20](), [server.py:716-917](), [comfy_execution/jobs.py:130-139]()

### Node and System Information

#### `GET /object_info`

Returns node metadata for clients that need to inspect available node classes and their inputs and outputs. The route implementation is referenced at `server.py:652-714`; the corresponding handler body is not included in the supplied file excerpt, so response-shape details should be checked against that implementation.

**Sources:** [server.py:652-714]()

#### `GET /system_stats`

Provides runtime and device information for monitoring. The route implementation is referenced at `server.py:603-642`; the supplied excerpts do not include its response-building code. Device state definitions include `VRAMState` values such as `DISABLED`, `NO_VRAM`, `LOW_VRAM`, `NORMAL_VRAM`, `HIGH_VRAM`, and `SHARED`, and `CPUState` values `GPU`, `CPU`, and `MPS` [comfy/model_management.py:45-56]().

**Sources:** [server.py:603-642](), [comfy/model_management.py:45-56]()

### File Access

#### `GET /view`

Serves files from configured input, output, or temporary locations, with optional image transformation parameters documented by the route implementation. File roots are managed through `folder_paths`; the module defines separate input, output, and temporary directories and accessors [folder_paths.py:69-73](), [folder_paths.py:123-153](). The `/view` handler’s path checks and response logic are referenced at `server.py:476-578`; that handler body is not included in the supplied excerpt.

**Sources:** [server.py:476-578](), [folder_paths.py:69-73](), [folder_paths.py:123-153]()

#### `POST /upload/image`

Uploads an image or file for use as workflow input. The route implementation is referenced at `server.py:349-427`; its handler body is not included in the supplied excerpt. The configured input directory is exposed through `folder_paths.get_input_directory()` [folder_paths.py:131-149]().

**Sources:** [server.py:349-427](), [folder_paths.py:131-149]()

### Model Management

#### Experimental model routes

`ModelFileManager.add_routes` registers experimental endpoints for listing model folder categories, listing files within a category, and retrieving model previews [app/model_manager.py:28-56](). The folder listing omits `configs` and `custom_nodes`; file listings use the configured folder paths and cache results [app/model_manager.py:30-52](), [app/model_manager.py:105-119]().

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/experiment/models` | List model folder categories, their paths, and supported extensions [app/model_manager.py:30-43]() |
| `GET` | `/experiment/models/{folder}` | List model files in a configured folder category [app/model_manager.py:45-52]() |
| `GET` | `/experiment/models/preview/{folder}/{path_index}/{filename}` | Return a model preview as WebP [app/model_manager.py:54-103]() |

The preview handler validates the folder, filename, and path index, checks that the requested file remains within the configured model directory, and rechecks the resolved preview path before opening it [app/model_manager.py:54-95](). `get_model_file_list` maps legacy folder names before searching configured paths and reuses cached listings when valid [app/model_manager.py:105-136]().

**Sources:** [app/model_manager.py:28-56](), [app/model_manager.py:54-103](), [app/model_manager.py:105-136]()

### Assets API

The asset schema describes user-owned assets with fields including UUID `id`, content `hash`, name, MIME type, size, tags, timestamps, preview reference, and user metadata [openapi.yaml:1-86](). The `hash` schema specifies a Blake3-prefixed value [openapi.yaml:14-17](). Asset routes are feature-dependent: the server imports asset route services only when database dependencies are available [server.py:49-60]().

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/assets` | List assets with filtering and pagination [app/assets/api/routes.py:208-220]() |
| `HEAD` | `/api/assets/hash/{hash}` | Check whether an asset exists by content hash [app/assets/api/routes.py:194-205]() |
| `GET` | `/api/assets/tags` | Retrieve asset tag information [app/assets/api/routes.py:315-320]() |
| `PATCH` | `/api/assets/{id}` | Update asset metadata [app/assets/api/routes.py:272-283]() |
| `DELETE` | `/api/assets/{id}` | Delete an asset reference [app/assets/api/routes.py:283-300]() |
| `POST` | `/api/assets/hash` | Create an asset reference from existing content [app/assets/api/schemas_in.py:117-148]() |

These route details are based on the route and schema locations cited above; their handler definitions are not included in the supplied excerpts.

**Sources:** [server.py:49-60](), [openapi.yaml:1-86](), [app/assets/api/routes.py:194-220](), [app/assets/api/routes.py:272-320](), [app/assets/api/schemas_in.py:117-148]()

---

## Security and Middleware

### Middleware

The server defines middleware for deprecated-path warnings, response compression, and CORS behavior [server.py:127-174](). `compress_body` only enables compression for JSON or plain-text `web.Response` bodies when the request accepts gzip [server.py:146-156](). The CORS middleware answers `OPTIONS` requests and sets allowed origin, methods, headers, and credentials [server.py:159-174]().

**Sources:** [server.py:127-174]()

### User-scoped data

`UserManager` resolves the request user, using the `comfy-user` header when multi-user mode is enabled, and rejects system-prefixed or unknown user IDs [app/user_manager.py:59-70](). `get_request_user_filepath` resolves a requested path under the selected user directory and checks that it remains within the allowed root [app/user_manager.py:72-103](). The user manager registers `/users` and `/userdata` routes [app/user_manager.py:123-168]().

**Sources:** [app/user_manager.py:59-103](), [app/user_manager.py:123-168]()

### File and model path boundaries

The model preview route checks that the requested model and resolved preview remain inside the configured model folder [app/model_manager.py:76-95](). User-data path resolution also checks the requested path against the user root [app/user_manager.py:84-103](). The configured model categories and standard input/output/temp directories are defined in `folder_paths` [folder_paths.py:25-73]().

**Sources:** [app/model_manager.py:76-95](), [app/user_manager.py:84-103](), [folder_paths.py:25-73]()

---

## Implementation Notes for Clients

- Use canonical lowercase hyphenated UUIDs when supplying job IDs; `validate_job_id` returns the accepted ID unchanged and raises `ValueError` for noncanonical forms [comfy_execution/jobs.py:34-50]().
- Treat job statuses as the defined string values rather than inferring state from queue position [comfy_execution/jobs.py:23-31]().
- A job’s output summary may include previewable images, video, audio, 3D, or text; previewability also falls back to MIME prefixes and selected filename extensions [comfy_execution/jobs.py:53-60](), [comfy_execution/jobs.py:142-170]().
- Use the model manager’s experimental routes only where supported by the running server; they are explicitly marked experimental in their implementation [app/model_manager.py:28-46]().
- Asset response fields are described by the OpenAPI `Asset` schema; clients should account for nullable and optional fields such as `preview_id`, `loader_path`, and `short_url` [openapi.yaml:1-86]().

**Sources:** [comfy_execution/jobs.py:23-60](), [comfy_execution/jobs.py:142-170](), [app/model_manager.py:28-46](), [openapi.yaml:1-86]()

---

## Natural-Language Concepts to Code Entities

This map connects API concepts to names searchable in the codebase.

```mermaid
graph LR
    WorkflowSubmission["workflow submission"] --> PromptRoute["POST /prompt"]
    PromptRoute --> PromptServer["PromptServer in server.py"]
    PromptRoute --> ValidateID["validate_job_id"]
    ValidateID --> JobsModule["comfy_execution.jobs"]
    QueueInspection["queue inspection"] --> QueueRoute["GET /queue"]
    QueueRoute --> RemoveSensitive["_remove_sensitive_from_queue"]
    QueueRoute --> NormalizeQueue["normalize_queue_item"]
    HistoryInspection["history inspection"] --> HistoryRoute["GET /history"]
    HistoryRoute --> NormalizeHistory["normalize_history_item"]
    NodeDiscovery["node discovery"] --> ObjectInfoRoute["GET /object_info"]
    HealthMonitoring["health monitoring"] --> SystemStatsRoute["GET /system_stats"]
```

**Sources:** [server.py:113-115](), [server.py:241-286](), [server.py:603-714](), [comfy_execution/jobs.py:34-50](), [comfy_execution/jobs.py:186-194]()

```mermaid
graph LR
    ModelDiscovery["model discovery"] --> ModelRoutes["ModelFileManager.add_routes"]
    ModelRoutes --> ModelFiles["get_model_file_list"]
    ModelFiles --> FolderPaths["folder_paths.folder_names_and_paths"]
    UserFiles["user file access"] --> UserRoutes["UserManager.add_routes"]
    UserRoutes --> UserPath["get_request_user_filepath"]
    AssetLibrary["asset library"] --> AssetSchema["openapi.yaml Asset"]
    AssetSchema --> AssetRoutes["app.assets.api.routes"]
    FileRetrieval["file retrieval"] --> ViewRoute["GET /view"]
    ViewRoute --> InputDirectory["folder_paths.get_input_directory"]
```

**Sources:** [app/model_manager.py:28-56](), [app/model_manager.py:105-119](), [folder_paths.py:12-38](), [app/user_manager.py:72-103](), [app/user_manager.py:123-168](), [openapi.yaml:1-86](), [app/assets/api/routes.py:194-220](), [server.py:476-578](), [folder_paths.py:131-149]()

---

## Summary

ComfyUI’s HTTP API connects client requests to workflow execution, queue and history normalization, node and system introspection, model discovery, user-scoped file access, and asset management. The server imports the relevant execution, job, model, user, and asset components; the cited implementation locations provide the detailed route behavior and schemas for each surface [server.py:8-70](), [comfy_execution/jobs.py:23-50](), [app/model_manager.py:15-28](), [app/user_manager.py:36-70](), [openapi.yaml:1-86]().

**Sources:** [server.py:8-70](), [comfy_execution/jobs.py:23-50](), [app/model_manager.py:15-28](), [app/user_manager.py:36-70](), [openapi.yaml:1-86]()

---

# Page: WebSocket Protocol

# WebSocket Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/cli_args.py](comfy/cli_args.py)
- [comfy/model_management.py](comfy/model_management.py)
- [custom_nodes/websocket_image_save.py](custom_nodes/websocket_image_save.py)
- [execution.py](execution.py)
- [folder_paths.py](folder_paths.py)
- [main.py](main.py)
- [script_examples/basic_api_example.py](script_examples/basic_api_example.py)
- [script_examples/websockets_api_example.py](script_examples/websockets_api_example.py)
- [script_examples/websockets_api_example_ws_images.py](script_examples/websockets_api_example_ws_images.py)
- [server.py](server.py)

</details>



## Purpose and Scope

ComfyUI’s WebSocket protocol provides clients with a persistent connection for receiving execution events and preview data. This page describes the connection lifecycle, JSON events, progress updates, binary preview messages, and the `BinaryEventTypes` identifiers used to distinguish binary payloads. [server.py:70-70](), [script_examples/websockets_api_example.py:1-3]()

Sources: [server.py:70-70](), [script_examples/websockets_api_example.py:1-3]()

---

## Connection Lifecycle

### WebSocket Server Endpoint

Clients connect to the `/ws` endpoint and identify themselves with a `clientId` query parameter. The example client opens `ws://{server_address}/ws?clientId={client_id}` and submits work separately through the HTTP `/prompt` endpoint. It then listens for WebSocket messages while execution proceeds. [script_examples/websockets_api_example.py:10-17](), [script_examples/websockets_api_example.py:155-158]()

The example associates the submitted prompt with a `prompt_id`, then treats an `executing` event with a matching ID and a `node` value of `None` as the completion signal. This lets a client monitor a particular execution rather than treating any completion event on the connection as its own. [script_examples/websockets_api_example.py:13-17](), [script_examples/websockets_api_example.py:29-40]()

### Session ID (`sid`) Management

The example client uses a UUID as its `client_id`; it sends that ID when submitting the prompt and includes it in the WebSocket connection URL. On the server, `BinaryEventTypes` is imported from `protocol`, and outgoing socket sends are wrapped by `send_socket_catch_exception`, which catches common connection and transport errors. [script_examples/websockets_api_example.py:10-17](), [script_examples/websockets_api_example.py:155-158](), [server.py:70-70](), [server.py:118-122]()

| Identifier or structure | Role |
|---|---|
| `client_id` | Client-supplied identifier used in both the prompt request and the WebSocket URL. [script_examples/websockets_api_example.py:10-17](), [script_examples/websockets_api_example.py:155-158]() |
| `prompt_id` | Identifier used by the client to correlate execution events with a submitted prompt. [script_examples/websockets_api_example.py:13-17](), [script_examples/websockets_api_example.py:29-40]() |
| `BinaryEventTypes` | Server-side protocol enum imported by `server.py` for binary event handling. [server.py:70-70]() |

Sources: [server.py:70-70](), [server.py:118-122](), [script_examples/websockets_api_example.py:10-17](), [script_examples/websockets_api_example.py:29-40](), [script_examples/websockets_api_example.py:155-158]()

### Connection Flow Diagram

**From API request to completion event**

```mermaid
sequenceDiagram
    participant Client["Client"]
    participant HTTP["HTTP /prompt"]
    participant WS["WebSocket /ws"]
    participant Exec["Prompt execution"]

    Client->>WS: "Connect with clientId"
    Client->>HTTP: "Submit prompt with client_id and prompt_id"
    HTTP->>Exec: "Queue prompt"
    Exec-->>WS: "Send execution events"
    WS-->>Client: "Deliver JSON or binary messages"
    Client->>Client: "Match event prompt_id"
    WS-->>Client: "executing with node null"
    Client->>Client: "Treat matching event as completion"
```

The client example connects to the WebSocket and submits the prompt through HTTP; it reads WebSocket events until it sees a matching completion event. [script_examples/websockets_api_example.py:13-17](), [script_examples/websockets_api_example.py:29-45](), [script_examples/websockets_api_example.py:155-158]()

Sources: [script_examples/websockets_api_example.py:13-17](), [script_examples/websockets_api_example.py:29-45](), [script_examples/websockets_api_example.py:155-158]()

---

## Feature Flags Negotiation

The supplied code excerpts establish the server’s use of `BinaryEventTypes` and its socket-send exception wrapper, but do not include the WebSocket handler’s feature-flag negotiation logic. Accordingly, this page does not specify a handshake message format or claim particular negotiated capabilities. [server.py:70-70](), [server.py:118-122]()

Sources: [server.py:70-70](), [server.py:118-122]()

---

## WebSocket Message Formats and Events

### Text Messages (JSON)

The example client treats text frames as JSON and reads their `type` and `data` fields. It handles `executing` messages and checks the message’s `prompt_id` and `node` values to detect completion. [script_examples/websockets_api_example.py:33-40]()

The server imports `BinaryEventTypes` from `protocol`; the supplied server excerpt does not include the event handler or the implementation that serializes and dispatches JSON messages. [server.py:70-70]()

Sources: [script_examples/websockets_api_example.py:33-40](), [server.py:70-70]()

### Standard WebSocket Events

| Event or message | Direction | Use shown in the provided code |
|---|---|---|
| `executing` | Server → client | Carries execution information; the example uses `data.prompt_id` and `data.node`, with `node: None` indicating completion for the matching prompt. [script_examples/websockets_api_example.py:37-40]() |
| Binary frame | Server → client | The example distinguishes non-string frames from JSON text frames and treats them as preview data. [script_examples/websockets_api_example.py:33-45]() |

Other event names and payload details are not described here because their implementations are not present in the provided file excerpts.

Sources: [script_examples/websockets_api_example.py:33-45]()

### Binary Messages

WebSocket binary frames are used for image data in the provided examples. The general WebSocket example skips binary frames while waiting for completion and notes that latent previews can be decoded from the bytes following an eight-byte header. [script_examples/websockets_api_example.py:41-45]()

A separate example uses the `SaveImageWebsocket` node to receive full-size image data directly over the WebSocket rather than retrieving images from disk. It interprets the first eight bytes as header data and appends the remaining bytes as the image payload. [script_examples/websockets_api_example_ws_images.py:1-2](), [script_examples/websockets_api_example_ws_images.py:33-50]()

Sources: [script_examples/websockets_api_example.py:41-45](), [script_examples/websockets_api_example_ws_images.py:1-2](), [script_examples/websockets_api_example_ws_images.py:33-50]()

### `BinaryEventTypes` Enum

`server.py` imports `BinaryEventTypes` from `protocol`. The provided contents do not include `protocol.py`, so they do not establish the enum’s members, numeric values, or exact wire representation. [server.py:70-70]()

The examples document the practical framing assumption used by their clients: the initial eight bytes are header data, and the image bytes follow. The `SaveImageWebsocket` node’s comments describe the header as two four-byte fields: a binary message type and an image format. [script_examples/websockets_api_example.py:42-45](), [script_examples/websockets_api_example_ws_images.py:42-48](), [custom_nodes/websocket_image_save.py:6-11]()

| Protocol detail | Supported statement |
|---|---|
| Enum name | `BinaryEventTypes` is imported by the server from `protocol`. [server.py:70-70]() |
| Header size | The examples skip the first eight bytes before consuming the image payload. [script_examples/websockets_api_example.py:42-45](), [script_examples/websockets_api_example_ws_images.py:44-48]() |
| Header fields | The `SaveImageWebsocket` comments describe a four-byte type field followed by a four-byte image-format field. [custom_nodes/websocket_image_save.py:6-11]() |
| Enum members and values | Not verifiable from the provided excerpts. |

Sources: [server.py:70-70](), [script_examples/websockets_api_example.py:42-45](), [script_examples/websockets_api_example_ws_images.py:44-48](), [custom_nodes/websocket_image_save.py:6-11]()

---

## Progress Updates Integration

The provided examples demonstrate receiving execution events and binary previews, but do not include the progress-handler implementation or the server’s execution-to-WebSocket dispatch call sites. Therefore, this page does not assert a specific progress event payload or describe how sampler progress is forwarded to sockets. [script_examples/websockets_api_example.py:33-45](), [server.py:70-70]()

Sources: [script_examples/websockets_api_example.py:33-45](), [server.py:70-70]()

### Execution and Preview Data Flow

**Execution monitoring and image retrieval paths**

```mermaid
flowchart LR
    Client["websockets_api_example.py client"]
    Prompt["HTTP /prompt"]
    Execution["Prompt execution"]
    Events["WebSocket executing events"]
    Preview["Binary preview frame"]
    History["HTTP /history/{prompt_id}"]
    View["HTTP /view"]
    Images["Image bytes"]

    Client --> Prompt
    Prompt --> Execution
    Execution --> Events
    Events --> Client
    Execution --> Preview
    Preview --> Client
    Client --> History
    History --> View
    View --> Images
    Images --> Client
```

The first example waits for a matching `executing` completion event and then retrieves output image metadata through `/history/{prompt_id}` and image bytes through `/view`. Binary frames may arrive during the WebSocket receive loop. [script_examples/websockets_api_example.py:29-55]()

Sources: [script_examples/websockets_api_example.py:29-55]()

---

## Message Routing and Delivery

### Send Methods

`send_socket_catch_exception(function, message)` awaits the supplied send function and catches common transport failures, including `aiohttp.ClientError`, connection resets, broken pipes, and other connection errors. On failure, it logs a warning rather than propagating the listed exceptions from that wrapper. [server.py:118-122]()

The supplied excerpt does not include the server’s `send_sync` method or the WebSocket handler’s dispatch logic, so their behavior and signatures are not specified here.

Sources: [server.py:118-122]()

### Robustness

The socket-send wrapper handles several common client-disconnect and network error classes and logs the error. The code shown does not establish retry behavior or guarantee delivery after a connection failure. [server.py:118-122]()

Sources: [server.py:118-122]()

---

## Summary Table of WebSocket Events

| Event or format | Direction | Description |
|---|---|---|
| `executing` | Server → client | The example checks this event for the matching `prompt_id`; `node: None` marks completion. [script_examples/websockets_api_example.py:37-40]() |
| Binary frame | Server → client | Carries preview or image data; the examples treat the first eight bytes as header data. [script_examples/websockets_api_example.py:41-45](), [script_examples/websockets_api_example_ws_images.py:44-48]() |
| `BinaryEventTypes` | Server protocol identifier | Imported from `protocol`; its member values are not present in the supplied excerpts. [server.py:70-70]() |

Sources: [server.py:70-70](), [script_examples/websockets_api_example.py:37-45](), [script_examples/websockets_api_example_ws_images.py:44-48]()

---

## Summary

The examples use the WebSocket connection for real-time execution monitoring and binary image delivery, while HTTP endpoints submit prompts and retrieve saved outputs. A client can correlate events by `prompt_id`; the demonstrated completion condition is an `executing` event for that prompt with `node` set to `None`. Binary image examples use an eight-byte header followed by image bytes, and the server imports `BinaryEventTypes` from `protocol`. [script_examples/websockets_api_example.py:13-17](), [script_examples/websockets_api_example.py:29-55](), [script_examples/websockets_api_example_ws_images.py:33-50](), [server.py:70-70]()

Sources: [server.py:70-70](), [script_examples/websockets_api_example.py:13-17](), [script_examples/websockets_api_example.py:29-55](), [script_examples/websockets_api_example_ws_images.py:33-50]()

---

## References

Sources: [server.py:70-70](), [server.py:118-122](), [script_examples/websockets_api_example.py:10-55](), [script_examples/websockets_api_example.py:155-158](), [script_examples/websockets_api_example_ws_images.py:1-2](), [script_examples/websockets_api_example_ws_images.py:29-50](), [custom_nodes/websocket_image_save.py:6-11](), [custom_nodes/websocket_image_save.py:13-44]()

---

# Page: Workflow JSON Format

# Workflow JSON Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blueprints/.glsl/Color_Balance_15.frag](blueprints/.glsl/Color_Balance_15.frag)
- [blueprints/.glsl/Color_Curves_8.frag](blueprints/.glsl/Color_Curves_8.frag)
- [blueprints/Color Balance.json](blueprints/Color Balance.json)
- [blueprints/Color Curves.json](blueprints/Color Curves.json)
- [comfy_extras/nodes_glsl.py](comfy_extras/nodes_glsl.py)
- [comfy_extras/nodes_painter.py](comfy_extras/nodes_painter.py)
- [default_workflow.json](default_workflow.json)
- [openapi.yaml](openapi.yaml)
- [tests-unit/server_test/test_ws_workflow_metadata.py](tests-unit/server_test/test_ws_workflow_metadata.py)

</details>



## Purpose and scope

This page describes the workflow JSON structures visible in the supplied ComfyUI examples: the editor-oriented graph representation, node and connection fields, embedded metadata, and the `definitions.subgraphs` blueprint representation. It also covers the workflow metadata contract tested for outgoing WebSocket messages. The available sources do not include the implementation of workflow loading, prompt conversion, or subgraph expansion, so this page does not specify those internal algorithms.

Sources: [default_workflow.json:1-34](), [blueprints/Color Curves.json:1-130](), [tests-unit/server_test/test_ws_workflow_metadata.py:1-168]()

## Workflow JSON Structure Overview

The supplied workflow files show a JSON object with graph-level fields and a `nodes` array. In `default_workflow.json`, the graph includes `last_node_id`, `last_link_id`, and `nodes`; in `blueprints/Color Curves.json`, it also includes `revision`, `links`, `version`, and `definitions`. These examples demonstrate persisted graph data, including UI layout and node socket metadata. They do not establish the full schema or requiredness rules for every workflow version. [default_workflow.json:1-5](), [blueprints/Color Curves.json:1-5](), [blueprints/Color Curves.json:61-65]()

Sources: [default_workflow.json:1-5](), [blueprints/Color Curves.json:1-5](), [blueprints/Color Curves.json:61-65]()

### Workflow graph fields

| Field | Observed representation | Example |
|---|---|---|
| `last_node_id` | Integer graph-level counter | `71` in `default_workflow.json` |
| `last_link_id` | Integer graph-level counter | `82` in `default_workflow.json` |
| `nodes` | Array of node objects | Contains `SaveImage`, `CLIPLoader`, and other nodes |
| `links` | Array | Present as an empty array in the `Color Curves` blueprint file’s outer graph |
| `version` | Numeric format/version marker | `0.4` in the `Color Curves` blueprint file |
| `definitions` | Object containing embedded definitions | Includes `subgraphs` in the `Color Curves` blueprint file |

These are observed fields in the supplied samples, not a claim that every workflow must contain them. [default_workflow.json:1-5](), [blueprints/Color Curves.json:61-67]()

Sources: [default_workflow.json:1-5](), [blueprints/Color Curves.json:61-67]()

### Prompt execution format and saved graph format

The supplied `default_workflow.json` is an editor-style graph: it stores nodes in an array, identifies each node with `id` and `type`, and records socket connections in input and output objects. The file also stores layout coordinates, widget state, and node properties. [default_workflow.json:1-34](), [default_workflow.json:35-71]()

The available files do not show the `/prompt` request schema or the conversion from a saved workflow to an execution prompt. Consequently, fields such as `class_type` and input references of the form `[node_id, output_index]` cannot be documented from these sources. [default_workflow.json:1-34]()

Sources: [default_workflow.json:1-34](), [default_workflow.json:35-71]()

### Diagram: Saved workflow graph fields

```mermaid
graph TD
  Workflow["default_workflow.json"]
  Workflow --> LastNode["last_node_id"]
  Workflow --> LastLink["last_link_id"]
  Workflow --> Nodes["nodes"]
  Nodes --> Node["Node object"]
  Node --> ID["id"]
  Node --> Type["type"]
  Node --> Inputs["inputs"]
  Node --> Outputs["outputs"]
  Node --> Properties["properties"]
  Node --> Widgets["widgets_values"]
```

Sources: [default_workflow.json:1-34](), [default_workflow.json:35-71]()

## Node Definitions and Data Flow

A node object in the supplied saved workflow includes an integer `id`, a string `type`, UI placement such as `pos` and `size`, `flags`, `order`, socket arrays, `properties`, and `widgets_values`. For example, node `65` has type `VAEDecode`, two inputs, an `IMAGE` output, and an empty widget-value array. [default_workflow.json:109-150]()

The type value identifies the node in the examples: the standard nodes use names such as `SaveImage`, `CLIPLoader`, and `VAEDecode`, while a blueprint instance in `Color Curves.json` uses a UUID-like string as its type. [default_workflow.json:5-8](), [default_workflow.json:35-38](), [default_workflow.json:109-112](), [blueprints/Color Curves.json:5-8]()

Sources: [default_workflow.json:5-34](), [default_workflow.json:35-71](), [default_workflow.json:109-150](), [blueprints/Color Curves.json:5-8]()

### Inputs, outputs, and links

In the saved workflow representation, an input object can identify its socket with `name` and `type`, and refer to a connection using `link`. For instance, `VAEDecode.samples` has type `LATENT` and link ID `73`; `VAEDecode.vae` has type `VAE` and link ID `74`. [default_workflow.json:117-127]()

Output socket objects include a name and type, with `links` listing link IDs connected to that output. `VAEDecode` exposes an `IMAGE` output with link `80`, and `SaveImage.images` consumes link `80`. This demonstrates the connection between those example sockets through a shared link ID; the provided files do not define the complete link-record schema. [default_workflow.json:129-135](), [default_workflow.json:13-19]()

A blueprint subgraph uses the same general socket vocabulary, but its boundary declarations include `linkIds` arrays. The `Color Curves` subgraph declares an `IMAGE` input and output, with their associated link IDs listed in the subgraph definition. [blueprints/Color Curves.json:96-128]()

Sources: [default_workflow.json:13-19](), [default_workflow.json:117-135](), [blueprints/Color Curves.json:96-128]()

### Diagram: Example connection through link IDs

```mermaid
graph LR
  VAEDecodeSamples["VAEDecode.samples: LATENT, link 73"]
  VAEDecodeVAE["VAEDecode.vae: VAE, link 74"]
  VAEDecodeOutput["VAEDecode.IMAGE: link 80"]
  SaveImageInput["SaveImage.images: IMAGE, link 80"]
  VAEDecodeOutput --> SaveImageInput
```

Sources: [default_workflow.json:13-19](), [default_workflow.json:109-135]()

### UI and widget state

The samples persist display-related and editing-related information alongside graph sockets. Nodes have `pos` and `size` arrays, and can carry `title`, `properties`, and `widgets_values`. For example, `SaveImage` has a `ComfyUI` widget value and properties including `Node name for S&R`, `cnr_id`, and `ver`. [default_workflow.json:5-34]()

The `Color Curves` blueprint instance has a `properties.proxyWidgets` list mapping internal node IDs to widget names. Its top-level node also carries a `title`, while the subgraph’s internal `CurveEditor` nodes have their own titles and widget values. [blueprints/Color Curves.json:5-60](), [blueprints/Color Curves.json:130-179]()

Sources: [default_workflow.json:5-34](), [blueprints/Color Curves.json:5-60](), [blueprints/Color Curves.json:130-179]()

## Blueprint and Subgraph System

The supplied blueprint example embeds a reusable graph in `definitions.subgraphs`. The outer graph contains a node whose `type` is the same UUID-like identifier as the subgraph’s `id`. The subgraph definition includes a `version`, `state`, `revision`, `config`, a human-readable `name`, boundary-node descriptions, input and output declarations, widgets, and internal `nodes`. [blueprints/Color Curves.json:5-8](), [blueprints/Color Curves.json:64-130]()

The `Color Curves` example exposes an `IMAGE` input named `images.image0` and an `IMAGE` output named `IMAGE0`. Its internal graph contains `CurveEditor` nodes and additional processing nodes; the supplied excerpt shows the first internal node declarations. [blueprints/Color Curves.json:96-130](), [blueprints/Color Curves.json:130-179]()

Sources: [blueprints/Color Curves.json:5-8](), [blueprints/Color Curves.json:64-130]()

### Subgraph boundary and internal node structure

The `inputNode` and `outputNode` entries identify the subgraph’s boundary nodes using IDs `-10` and `-20` in the example. The declared subgraph inputs and outputs specify names, types, labels, positions, and link IDs. Internal nodes are listed separately under the subgraph’s `nodes` array. [blueprints/Color Curves.json:78-95](), [blueprints/Color Curves.json:96-130]()

The outer blueprint node exposes its own socket arrays. Its input name is `images.image0` and its output name is `IMAGE0`; its `type` matches the `id` of the embedded subgraph definition. [blueprints/Color Curves.json:5-37](), [blueprints/Color Curves.json:64-78]()

Sources: [blueprints/Color Curves.json:5-37](), [blueprints/Color Curves.json:64-130]()

### Proxy widgets

The outer `Color Curves` node’s `properties.proxyWidgets` contains pairs mapping internal node IDs to the widget name `curve`. The visible entries map IDs `4`, `5`, `6`, and `7` to that widget name. The corresponding internal `CurveEditor` node has a `curve` input associated with a widget. [blueprints/Color Curves.json:38-58](), [blueprints/Color Curves.json:130-179]()

This example shows the stored mapping between a parent node’s exposed widget configuration and internal node/widget identifiers. It does not, by itself, specify the frontend behavior that resolves or updates those mappings. [blueprints/Color Curves.json:38-58](), [blueprints/Color Curves.json:130-179]()

Sources: [blueprints/Color Curves.json:38-58](), [blueprints/Color Curves.json:130-179]()

### Diagram: Blueprint structure

```mermaid
graph LR
  OuterNode["Color Curves outer node"]
  Definition["definitions.subgraphs entry"]
  InputBoundary["inputNode id -10"]
  InternalNodes["subgraph nodes"]
  OutputBoundary["outputNode id -20"]
  ProxyMap["properties.proxyWidgets"]
  CurveEditor["CurveEditor id 4"]

  OuterNode -->|"type UUID matches definition id"| Definition
  Definition --> InputBoundary
  InputBoundary --> InternalNodes
  InternalNodes --> OutputBoundary
  OuterNode --> ProxyMap
  ProxyMap -->|"4, curve"| CurveEditor
```

Sources: [blueprints/Color Curves.json:5-8](), [blueprints/Color Curves.json:38-58](), [blueprints/Color Curves.json:64-130](), [blueprints/Color Curves.json:130-179]()

### Diagram: Natural-language concepts mapped to code entities

```mermaid
graph LR
  subgraph "Natural Language Space"
    SavedWorkflow["Saved editor workflow"]
    NodeSocket["Node input and output sockets"]
    ReusableGraph["Blueprint or subgraph"]
    WidgetExposure["Exposed blueprint widget"]
  end

  subgraph "Code Entity Space"
    DefaultJSON["default_workflow.json"]
    SaveImageNode["SaveImage id 9"]
    VAEDecodeNode["VAEDecode id 65"]
    CurveBlueprint["blueprints/Color Curves.json"]
    Definitions["definitions.subgraphs"]
    ProxyWidgets["properties.proxyWidgets"]
    CurveEditor["CurveEditor id 4"]
  end

  SavedWorkflow --> DefaultJSON
  NodeSocket --> SaveImageNode
  NodeSocket --> VAEDecodeNode
  ReusableGraph --> CurveBlueprint
  ReusableGraph --> Definitions
  WidgetExposure --> ProxyWidgets
  ProxyWidgets --> CurveEditor
```

Sources: [default_workflow.json:1-34](), [default_workflow.json:109-150](), [blueprints/Color Curves.json:38-58](), [blueprints/Color Curves.json:64-130]()

## Metadata Embedding and UI Layer

The supplied workflow examples show metadata embedded at both graph and node levels. Graph-level examples include `revision`, `last_node_id`, `last_link_id`, and `version`; node-level examples include layout fields, flags, order, properties, titles, and widget values. The exact field set varies between the supplied files. [default_workflow.json:1-5](), [default_workflow.json:5-34](), [blueprints/Color Curves.json:1-5](), [blueprints/Color Curves.json:61-65]()

Node `properties` can hold values such as `Node name for S&R`, package/version identifiers (`cnr_id`, `ver`), model descriptors, and blueprint `proxyWidgets`. In `default_workflow.json`, model loader nodes include a `models` array with model name and directory information. [default_workflow.json:21-33](), [default_workflow.json:51-70]()

Sources: [default_workflow.json:1-5](), [default_workflow.json:5-34](), [default_workflow.json:51-70](), [blueprints/Color Curves.json:38-58]()

## Workflow metadata in WebSocket messages

The supplied tests specify behavior for a `workflow_metadata` dictionary associated with `PromptServer`. When present, it is merged into eligible outgoing message data; the message’s own fields take precedence over metadata keys. Tests also show that status messages, binary messages, and events without a `prompt_id` are not modified by this metadata behavior. [tests-unit/server_test/test_ws_workflow_metadata.py:30-68]()

The tests cover two ways to obtain metadata: an explicit `workflow_metadata` field and an ID read from `extra_pnginfo.workflow.id`. The workflow-derived form is accepted only when the relevant values are dictionaries and the ID is a non-empty string within the tested size limit. The explicit metadata validator accepts dictionaries up to 256 serialized JSON characters in the tested cases. [tests-unit/server_test/test_ws_workflow_metadata.py:77-110](), [tests-unit/server_test/test_ws_workflow_metadata.py:113-165]()

The tests establish precedence: a validated explicit metadata value is preferred over the workflow-derived ID. They also verify that metadata is captured when the outgoing message is queued, rather than being replaced by a later change to the server’s metadata field. [tests-unit/server_test/test_ws_workflow_metadata.py:70-75](), [tests-unit/server_test/test_ws_workflow_metadata.py:157-165]()

Sources: [tests-unit/server_test/test_ws_workflow_metadata.py:30-75](), [tests-unit/server_test/test_ws_workflow_metadata.py:77-110](), [tests-unit/server_test/test_ws_workflow_metadata.py:113-165]()

### Diagram: Workflow ID metadata path

```mermaid
flowchart LR
  SubmittedPrompt["Submitted prompt"]
  ExtraPNGInfo["extra_pnginfo.workflow"]
  WorkflowID["workflow.id"]
  ValidatedMetadata["workflow_metadata"]
  ServerMetadata["PromptServer.workflow_metadata"]
  OutgoingMessage["Outgoing message data"]

  SubmittedPrompt --> ExtraPNGInfo
  ExtraPNGInfo --> WorkflowID
  WorkflowID -->|"validated fallback"| ValidatedMetadata
  ValidatedMetadata --> ServerMetadata
  ServerMetadata -->|"eligible message merge"| OutgoingMessage
```

Sources: [tests-unit/server_test/test_ws_workflow_metadata.py:21-23](), [tests-unit/server_test/test_ws_workflow_metadata.py:30-68](), [tests-unit/server_test/test_ws_workflow_metadata.py:113-165]()

## Workflow JSON and API boundaries

The supplied files document a saved workflow graph and test workflow metadata handling at the prompt/WebSocket boundary. They do not include the route implementation for `/prompt`, a request schema for execution prompts, or the code that translates editor graph fields into execution inputs. Treat the saved graph examples and the tested message metadata contract as separate documented surfaces rather than assuming a conversion or transport detail not shown here. [default_workflow.json:1-34](), [tests-unit/server_test/test_ws_workflow_metadata.py:77-165]()

Sources: [default_workflow.json:1-34](), [tests-unit/server_test/test_ws_workflow_metadata.py:77-165]()

## Summary diagram: Natural-language concepts to code entities

```mermaid
graph TD
  subgraph "Natural Language Space"
    WorkflowGraph["Workflow graph"]
    ImageGenerationFlow["Image generation node flow"]
    ReusableBlueprint["Reusable blueprint"]
    WorkflowContext["Workflow execution context"]
  end

  subgraph "Code Entity Space"
    DefaultWorkflow["default_workflow.json"]
    CLIPLoader["CLIPLoader id 62"]
    TextEncode["CLIPTextEncode id 67"]
    VAEDecode["VAEDecode id 65"]
    SaveImage["SaveImage id 9"]
    ColorCurvesJSON["blueprints/Color Curves.json"]
    SubgraphDefinition["definitions.subgraphs"]
    PromptMetadataTests["tests-unit/server_test/test_ws_workflow_metadata.py"]
    WorkflowMetadata["PromptServer.workflow_metadata"]
  end

  WorkflowGraph --> DefaultWorkflow
  ImageGenerationFlow --> CLIPLoader
  ImageGenerationFlow --> TextEncode
  ImageGenerationFlow --> VAEDecode
  ImageGenerationFlow --> SaveImage
  ReusableBlueprint --> ColorCurvesJSON
  ReusableBlueprint --> SubgraphDefinition
  WorkflowContext --> PromptMetadataTests
  WorkflowContext --> WorkflowMetadata
```

Sources: [default_workflow.json:35-71](), [default_workflow.json:109-150](), [blueprints/Color Curves.json:64-130](), [tests-unit/server_test/test_ws_workflow_metadata.py:21-23](), [tests-unit/server_test/test_ws_workflow_metadata.py:113-165]()

---

# Page: ComfyAPI Latest Framework

# ComfyAPI Latest Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/comfy_api_env.py](app/comfy_api_env.py)
- [app/deploy_environment.py](app/deploy_environment.py)
- [comfy/ldm/hunyuan3d/vae.py](comfy/ldm/hunyuan3d/vae.py)
- [comfy/memory_management.py](comfy/memory_management.py)
- [comfy/model_prefetch.py](comfy/model_prefetch.py)
- [comfy/pinned_memory.py](comfy/pinned_memory.py)
- [comfy_api/feature_flags.py](comfy_api/feature_flags.py)
- [comfy_api/latest/__init__.py](comfy_api/latest/__init__.py)
- [comfy_api/latest/_caching.py](comfy_api/latest/_caching.py)
- [comfy_api/latest/_ui.py](comfy_api/latest/_ui.py)
- [comfy_api/latest/_util/__init__.py](comfy_api/latest/_util/__init__.py)
- [comfy_api/latest/_util/geometry_types.py](comfy_api/latest/_util/geometry_types.py)
- [comfy_api_nodes/nodes_sonilo.py](comfy_api_nodes/nodes_sonilo.py)
- [comfy_api_nodes/util/_helpers.py](comfy_api_nodes/util/_helpers.py)
- [comfy_api_nodes/util/client.py](comfy_api_nodes/util/client.py)
- [comfy_api_nodes/util/download_helpers.py](comfy_api_nodes/util/download_helpers.py)
- [comfy_api_nodes/util/request_logger.py](comfy_api_nodes/util/request_logger.py)
- [comfy_api_nodes/util/upload_helpers.py](comfy_api_nodes/util/upload_helpers.py)
- [comfy_execution/cache_provider.py](comfy_execution/cache_provider.py)
- [comfy_execution/caching.py](comfy_execution/caching.py)
- [comfy_execution/graph.py](comfy_execution/graph.py)
- [comfy_extras/nodes_hunyuan3d.py](comfy_extras/nodes_hunyuan3d.py)
- [comfy_extras/nodes_load_3d.py](comfy_extras/nodes_load_3d.py)
- [comfy_extras/nodes_save_3d.py](comfy_extras/nodes_save_3d.py)
- [tests-unit/comfy_api_nodes_test/partner_node_token_test.py](tests-unit/comfy_api_nodes_test/partner_node_token_test.py)
- [tests-unit/comfy_api_test/preview_ui_3d_test.py](tests-unit/comfy_api_test/preview_ui_3d_test.py)
- [tests-unit/deploy_environment_test.py](tests-unit/deploy_environment_test.py)
- [tests-unit/execution_test/dynamic_inputs_test.py](tests-unit/execution_test/dynamic_inputs_test.py)
- [tests-unit/execution_test/test_cache_provider.py](tests-unit/execution_test/test_cache_provider.py)
- [tests-unit/feature_flags_test.py](tests-unit/feature_flags_test.py)

</details>



## Purpose and scope

This page describes the ComfyAPI Latest Framework’s execution and caching concepts, UI output helpers, feature flags, async-to-sync bridge, and API compatibility. The available implementation excerpts show parts of the execution graph, cache-key generation, and UI output serialization; details not established by those excerpts are identified as implementation areas rather than inferred behavior.

**Sources:** [comfy_execution/graph.py:23-73](), [comfy_execution/caching.py:17-25](), [comfy_api/latest/_ui.py:23-69]()

---

## Framework Architecture

ComfyUI’s execution graph represents submitted nodes through `DynamicPrompt`, which retains the original prompt and can track runtime overrides and ephemeral nodes. Cache-key generation can then inspect that graph, while UI helpers package saved assets as serializable outputs. The framework entry-point and singleton details are not shown in the provided implementation excerpts.

### System Entity Mapping

This diagram maps the available system names to code entities shown in the provided files. It does not imply unshown call relationships.

**Natural-language systems and code entities**

```mermaid
graph TB
    subgraph "Execution graph"
        DynamicPrompt["DynamicPrompt"]
        TopologicalSort["TopologicalSort"]
        get_input_info["get_input_info"]
    end

    subgraph "Cache key generation"
        CacheKeySet["CacheKeySet"]
        CacheKeySetID["CacheKeySetID"]
        CacheKeySetInputSignature["CacheKeySetInputSignature"]
        to_hashable["to_hashable"]
    end

    subgraph "UI output helpers"
        SavedResult["SavedResult"]
        SavedImages["SavedImages"]
        SavedAudios["SavedAudios"]
        ImageSaveHelper["ImageSaveHelper"]
    end

    DynamicPrompt --> TopologicalSort
    DynamicPrompt --> CacheKeySetID
    DynamicPrompt --> CacheKeySetInputSignature
    CacheKeySetInputSignature --> to_hashable
    ImageSaveHelper --> SavedResult
    SavedResult --> SavedImages
    SavedResult --> SavedAudios
```

Sources: [comfy_execution/graph.py:23-73](), [comfy_execution/graph.py:75-115](), [comfy_execution/graph.py:117-168](), [comfy_execution/caching.py:27-108](), [comfy_api/latest/_ui.py:23-62](), [comfy_api/latest/_ui.py:72-163]()

**Sources:** [comfy_execution/graph.py:23-73](), [comfy_execution/caching.py:27-108](), [comfy_api/latest/_ui.py:23-163]()

---

## Execution Interface

### Dynamic prompt representation

`DynamicPrompt` separates the submitted graph from runtime graph changes. It stores the original prompt, node overrides, and ephemeral nodes. `get_node()` checks those stores in override, ephemeral, then original-prompt order; `override_node()` rejects IDs that are not already present according to `has_node()`. Ephemeral nodes record parent and display IDs, allowing the graph to map runtime nodes back to their real or displayed node IDs. [comfy_execution/graph.py:23-67]()

`TopologicalSort` operates on a `DynamicPrompt`. Its input lookup resolves a node’s class through `nodes.NODE_CLASS_MAPPINGS`, obtains the node’s declared inputs, and uses finalized inputs for internal Comfy nodes. It also represents dependencies with `pendingNodes`, `blockCount`, and `blocking` structures. [comfy_execution/graph.py:117-168]()

### Execution-to-code mapping

**Natural-language execution concepts and code entities**

```mermaid
flowchart LR
    SubmittedPrompt["original_prompt"]
    DynamicPrompt["DynamicPrompt"]
    RuntimeChanges["node_overrides"]
    EphemeralNodes["ephemeral_prompt"]
    NodeLookup["get_node"]
    Sort["TopologicalSort"]
    Inputs["get_input_info"]

    SubmittedPrompt --> DynamicPrompt
    RuntimeChanges --> DynamicPrompt
    EphemeralNodes --> DynamicPrompt
    DynamicPrompt --> NodeLookup
    NodeLookup --> Sort
    Sort --> Inputs
```

Sources: [comfy_execution/graph.py:23-67](), [comfy_execution/graph.py:75-115](), [comfy_execution/graph.py:117-168]()

**Sources:** [comfy_execution/graph.py:23-67](), [comfy_execution/graph.py:75-115](), [comfy_execution/graph.py:117-168]()

### Progress reporting

The existing page describes `Execution.set_progress()` and `ProgressState`, but their implementation is not included in the provided file contents. This excerpt therefore does not establish the method signature, preview conversion behavior, or the dispatch path to frontend progress updates.

**Sources:** [comfy_api/latest/__init__.py:34-85](), [comfy_execution/progress.py:1-50]()

---

## Caching System

### Cache-key interfaces

`CacheKeySet` defines an abstract `add_keys()` operation and exposes the generated node-key and subcache-key mappings through accessors such as `get_data_key()` and `get_subcache_key()`. `CacheKeySetID` assigns keys from `(node_id, class_type)`. [comfy_execution/caching.py:27-49](), [comfy_execution/caching.py:68-81]()

`CacheKeySetInputSignature` builds a signature for each node from the node’s class type, its `is_changed_cache` value, and its inputs. Linked inputs are represented using an ancestor’s deterministic order index and output socket; constant inputs contribute their values. Node IDs are included when the key policy requires them, when the node is marked `NOT_IDEMPOTENT`, or when the class’s hidden inputs include `UNIQUE_ID`. [comfy_execution/caching.py:83-128]()

The helper `to_hashable()` recursively converts primitives, mappings, and sequences into hashable structures. Unsupported object types produce an `Unhashable` marker, so this implementation does not claim to hash arbitrary objects such as tensors. [comfy_execution/caching.py:51-66]()

### Key-generation flow

```mermaid
flowchart TD
    Prompt["DynamicPrompt"]
    KeySet["CacheKeySetInputSignature"]
    Node["get_node"]
    Signature["get_node_signature"]
    Immediate["get_immediate_node_signature"]
    Ancestry["get_ordered_ancestry"]
    Hashable["to_hashable"]
    Keys["keys and subcache_keys"]

    Prompt --> KeySet
    KeySet --> Node
    Node --> Signature
    Signature --> Immediate
    Signature --> Ancestry
    Immediate --> Hashable
    Ancestry --> Immediate
    Hashable --> Keys
```

Sources: [comfy_execution/caching.py:83-108](), [comfy_execution/caching.py:110-150]()

**Sources:** [comfy_execution/caching.py:83-150]()

### Cache storage and external providers

`BasicCache` stores its selected key class, cache data, subcaches, and pending store tasks. `set_prompt()` associates the cache with a dynamic prompt, constructs the key set, asks it to generate keys for the requested nodes, and marks the cache initialized. [comfy_execution/caching.py:151-167]()

The previous page describes an external `CacheProvider` interface and registration through `Caching`. The provided excerpts do not include the definitions or call sites for those interfaces, so their method contracts and provider lifecycle cannot be detailed here. [comfy_execution/cache_provider.py:1-50](), [comfy_api/latest/__init__.py:86-112]()

**Sources:** [comfy_execution/caching.py:151-167](), [comfy_execution/cache_provider.py:1-50](), [comfy_api/latest/__init__.py:86-112]()

---

## UI Helper System

The UI helper module defines `SavedResult`, a dictionary-backed representation of a saved file’s filename, subfolder, and folder type. `SavedImages` serializes results under the `images` key and can add an animated marker; `SavedAudios` serializes results under `audio`. [comfy_api/latest/_ui.py:23-62]()

`ImageSaveHelper` selects an input, output, or temporary directory from `FolderType`, converts image tensors to PIL images, and builds PNG, APNG, or WebP metadata from the executing node’s hidden prompt and extra PNG info when metadata is enabled. `save_images()` writes individual PNG files and returns `SavedResult` objects; `get_save_images_ui()` wraps those results in `SavedImages`. [comfy_api/latest/_ui.py:64-91](), [comfy_api/latest/_ui.py:93-163]()

### Saved image data flow

```mermaid
flowchart LR
    TensorBatch["image tensors"]
    ImageSaveHelper["ImageSaveHelper"]
    FolderType["FolderType"]
    SavedFiles["SavedResult list"]
    SavedImages["SavedImages"]
    UIData["as_dict images"]

    TensorBatch --> ImageSaveHelper
    FolderType --> ImageSaveHelper
    ImageSaveHelper --> SavedFiles
    SavedFiles --> SavedImages
    SavedImages --> UIData
```

Sources: [comfy_api/latest/_ui.py:23-51](), [comfy_api/latest/_ui.py:64-69](), [comfy_api/latest/_ui.py:72-163]()

**Sources:** [comfy_api/latest/_ui.py:23-69](), [comfy_api/latest/_ui.py:72-163]()

---

## Feature Flags and Negotiation

The previous page documents server and connection feature flags in `comfy_api/feature_flags.py`. That file’s contents are not included in the provided implementation excerpts, so flag defaults, command-line parsing, negotiation behavior, and runtime helper contracts cannot be verified or expanded here.

**Sources:** [comfy_api/feature_flags.py:1-166]()

---

## Async-to-Sync Bridge

The previous page identifies `create_sync_class()` and a `ComfyAPISync` wrapper in `comfy_api/internal/async_to_sync.py`. The implementation is not included in the provided excerpts. Consequently, the event-loop selection, coroutine submission mechanism, blocking behavior, and exported API surface cannot be specified from the available code.

**Sources:** [comfy_api/internal/async_to_sync.py:1-50](), [comfy_api/latest/__init__.py:155-159]()

---

## API Versioning and Compatibility

This page concerns the `comfy_api.latest` API namespace, but the provided excerpts do not show its version declarations or compatibility rules. The excerpts do establish that `DynamicPrompt` supports runtime node overrides and ephemeral nodes without mutating the original submitted prompt, and that the UI helper layer serializes saved results into dictionaries. Those behaviors are useful implementation boundaries, but do not by themselves define API version negotiation or compatibility guarantees. [comfy_execution/graph.py:23-53](), [comfy_api/latest/_ui.py:23-62]()

**Sources:** [comfy_execution/graph.py:23-53](), [comfy_api/latest/_ui.py:23-62](), [comfy_api/latest/__init__.py:1-159]()

---

## IO and Type System

The provided excerpts show V3-style node schemas using `IO.Schema`, typed input and output declarations, and `IO.NodeOutput`. For example, `Load3D.define_schema()` declares typed inputs and outputs, while `execute()` returns values through `IO.NodeOutput`. [comfy_extras/nodes_load_3d.py:15-52](), [comfy_extras/nodes_load_3d.py:54-82]()

The execution graph excerpt also retains legacy `INPUT_TYPES()` access through `get_input_info()` and `TopologicalSort.get_input_info()`. Internal nodes use `_io.get_finalized_class_inputs()` to obtain finalized inputs before lookup. [comfy_execution/graph.py:75-115](), [comfy_execution/graph.py:127-133]()

**Sources:** [comfy_extras/nodes_load_3d.py:15-52](), [comfy_extras/nodes_load_3d.py:54-82](), [comfy_execution/graph.py:75-115](), [comfy_execution/graph.py:127-133]()

---

## Summary

The excerpts establish three concrete framework areas: dynamic execution-graph representation through `DynamicPrompt` and `TopologicalSort`; cache-key construction through `CacheKeySetInputSignature` and `to_hashable()`; and UI serialization and image saving through `SavedResult`, `SavedImages`, and `ImageSaveHelper`. Feature-flag negotiation, the async-to-sync bridge, and API version declarations are referenced by the existing page, but their implementations are not present in the supplied excerpts. [comfy_execution/graph.py:23-73](), [comfy_execution/caching.py:27-128](), [comfy_api/latest/_ui.py:23-163]()

**Sources:** [comfy_execution/graph.py:23-73](), [comfy_execution/caching.py:27-128](), [comfy_api/latest/_ui.py:23-163]()

---

## References and Source Files

- [comfy_api/latest/__init__.py:1-159]()
- [comfy_api/latest/_ui.py:23-163]()
- [comfy_api/feature_flags.py:1-166]()
- [comfy_api/internal/async_to_sync.py:1-50]()
- [comfy_execution/graph.py:23-168]()
- [comfy_execution/caching.py:17-167]()
- [comfy_execution/cache_provider.py:1-50]()
- [comfy_execution/progress.py:1-50]()
- [comfy_extras/nodes_load_3d.py:15-82]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE/api-node.md](.github/PULL_REQUEST_TEMPLATE/api-node.md)
- [.github/workflows/api-node-template.yml](.github/workflows/api-node-template.yml)
- [.github/workflows/pullrequest-ci-run.yml](.github/workflows/pullrequest-ci-run.yml)
- [.github/workflows/test-ci.yml](.github/workflows/test-ci.yml)
- [.github/workflows/update-version.yml](.github/workflows/update-version.yml)
- [CODEOWNERS](CODEOWNERS)
- [comfyui_version.py](comfyui_version.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page is a high-level entry point for contributors working on ComfyUI’s code, build and release processes, and tests. The project metadata defines ComfyUI as a Python project requiring Python 3.10 or later; detailed setup and subsystem guidance belongs in the child pages linked below. [pyproject.toml:1-6]()

**Sources:** [pyproject.toml:1-6]()

## Development Overview

Contributor work spans code changes, project checks, and CI validation. The repository configures Ruff and Pylint in `pyproject.toml`; GitHub Actions workflows describe GPU-enabled workflow tests for stable and nightly PyTorch builds and a labeled pull-request test workflow. [pyproject.toml:13-75](), [.github/workflows/test-ci.yml:1-49](), [.github/workflows/pullrequest-ci-run.yml:1-38]()

**Development flow: from contribution to validation**

```mermaid
flowchart LR
    contribution["Contributor change"] --> python_project["ComfyUI Python project"]
    python_project --> ruff_config["pyproject.toml Ruff configuration"]
    python_project --> pylint_config["pyproject.toml Pylint configuration"]
    contribution --> pr_workflow["pullrequest-ci-run.yml"]
    pr_workflow --> workflow_tests["Test Workflows"]
    workflow_tests --> validation["CI results"]
```

Sources: [pyproject.toml:1-6](), [pyproject.toml:13-75](), [.github/workflows/pullrequest-ci-run.yml:1-38]()

### Code Quality and Project Checks

Ruff is configured with selected naming, security-related, error, warning, and Pyflakes rules, alongside explicit exclusions. Pylint is also configured, with a list of disabled messages. These settings document the project’s configured static-analysis rules; they do not, by themselves, establish that every contribution is automatically checked by CI. [pyproject.toml:13-75]()

**Sources:** [pyproject.toml:13-75]()

### Contribution Paths

The supplied contribution-specific guidance concerns changes under `comfy_api_nodes/`: a GitHub Actions workflow appends the API-node pull request template when matching files change. That template asks contributors to identify the change scope and address pricing, QA, and communications checklist items. [`.github/workflows/api-node-template.yml:1-7` ](), [`.github/PULL_REQUEST_TEMPLATE/api-node.md:1-21` ]()

**API-node contribution path: from change location to review checklist**

```mermaid
flowchart LR
    api_node_change["comfy_api_nodes/ change"] --> path_filter["api-node-template.yml path filter"]
    path_filter --> template_workflow["Append API Node PR template"]
    template_workflow --> api_node_checklist["api-node.md checklist"]
    api_node_checklist --> scope["Scope"]
    api_node_checklist --> pricing["Pricing and billing"]
    api_node_checklist --> qa["QA"]
    api_node_checklist --> comms["Communications"]
```

Sources: [.github/workflows/api-node-template.yml:1-7](), [.github/PULL_REQUEST_TEMPLATE/api-node.md:1-21]()

## Build and Release System

The project version is declared in `pyproject.toml`, and `comfyui_version.py` identifies itself as generated from that version. A GitHub Actions workflow handles version-file updates for qualifying pull requests that change `pyproject.toml`; it does not document the full release or packaging process. [pyproject.toml:1-6](), [comfyui_version.py:1-3](), [.github/workflows/update-version.yml:1-59]()

For details on versioning, frontend compilation, packaging, and release workflows, see [Build and Release System](#8.2).

**Sources:** [pyproject.toml:1-6](), [comfyui_version.py:1-3](), [.github/workflows/update-version.yml:1-59]()

## Testing

The supplied CI configuration runs a `Test Workflows` step through `comfy-org/comfy-action`. The main workflow defines stable and nightly configurations, while the pull-request workflow runs when the `Run-CI-Test` label is applied and defines an operating-system and Python-version matrix. These workflow files describe CI coverage, not the full local test suite. [.github/workflows/test-ci.yml:1-49](), [.github/workflows/test-ci.yml:74-99](), [.github/workflows/pullrequest-ci-run.yml:1-38]()

For test infrastructure and test types, see [Testing](#8.3).

**Sources:** [.github/workflows/test-ci.yml:1-49](), [.github/workflows/test-ci.yml:74-99](), [.github/workflows/pullrequest-ci-run.yml:1-38]()

## Project Structure

This overview does not prescribe a directory layout. The available contribution-specific reference is the API-node path filter and PR checklist described above; broader details on core modules, application components, migrations, and middleware are covered on the child page. [.github/workflows/api-node-template.yml:1-7](), [.github/PULL_REQUEST_TEMPLATE/api-node.md:1-21]()

For directory layout and module responsibilities, see [Project Structure](#8.1).

**Sources:** [.github/workflows/api-node-template.yml:1-7](), [.github/PULL_REQUEST_TEMPLATE/api-node.md:1-21]()

## Child Pages

- [Project Structure](#8.1) — Directory layout and major codebase components.
- [Build and Release System](#8.2) — Versioning, compilation, packaging, and release workflows.
- [Testing](#8.3) — Test infrastructure and CI validation.

**Sources:** [pyproject.toml:1-6](), [.github/workflows/update-version.yml:1-59](), [.github/workflows/test-ci.yml:1-49]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alembic.ini](alembic.ini)
- [alembic_db/README.md](alembic_db/README.md)
- [alembic_db/env.py](alembic_db/env.py)
- [alembic_db/script.py.mako](alembic_db/script.py.mako)
- [alembic_db/versions/0009_created_at_from_mtime.py](alembic_db/versions/0009_created_at_from_mtime.py)
- [app/__init__.py](app/__init__.py)
- [app/assets/database/queries/__init__.py](app/assets/database/queries/__init__.py)
- [app/assets/database/queries/records.py](app/assets/database/queries/records.py)
- [app/assets/docs/README.md](app/assets/docs/README.md)
- [app/assets/event_log.py](app/assets/event_log.py)
- [app/assets/helpers.py](app/assets/helpers.py)
- [app/assets/scanner.py](app/assets/scanner.py)
- [app/assets/scanner_admission.py](app/assets/scanner_admission.py)
- [app/assets/scanner_changes.py](app/assets/scanner_changes.py)
- [app/assets/seeder.py](app/assets/seeder.py)
- [app/assets/services/__init__.py](app/assets/services/__init__.py)
- [app/assets/services/file_utils.py](app/assets/services/file_utils.py)
- [app/assets/services/ingest.py](app/assets/services/ingest.py)
- [app/database/db.py](app/database/db.py)
- [app/database/models.py](app/database/models.py)
- [app/frontend_management.py](app/frontend_management.py)
- [app/logger.py](app/logger.py)
- [app/model_manager.py](app/model_manager.py)
- [app/user_manager.py](app/user_manager.py)
- [comfy/internal_logging.py](comfy/internal_logging.py)
- [pytest.ini](pytest.ini)
- [tests-unit/README.md](tests-unit/README.md)
- [tests-unit/app_test/__init__.py](tests-unit/app_test/__init__.py)
- [tests-unit/app_test/database_path_test.py](tests-unit/app_test/database_path_test.py)
- [tests-unit/app_test/frontend_manager_test.py](tests-unit/app_test/frontend_manager_test.py)
- [tests-unit/app_test/model_manager_test.py](tests-unit/app_test/model_manager_test.py)
- [tests-unit/app_test/test_db_init_locking.py](tests-unit/app_test/test_db_init_locking.py)
- [tests-unit/app_test/test_db_lock_wait.py](tests-unit/app_test/test_db_lock_wait.py)
- [tests-unit/app_test/test_db_write_txn.py](tests-unit/app_test/test_db_write_txn.py)
- [tests-unit/app_test/test_migration_0009.py](tests-unit/app_test/test_migration_0009.py)
- [tests-unit/assets_test/services/conftest.py](tests-unit/assets_test/services/conftest.py)
- [tests-unit/assets_test/services/test_admission_gate.py](tests-unit/assets_test/services/test_admission_gate.py)
- [tests-unit/assets_test/services/test_created_at_from_mtime.py](tests-unit/assets_test/services/test_created_at_from_mtime.py)
- [tests-unit/assets_test/services/test_detection_gate.py](tests-unit/assets_test/services/test_detection_gate.py)
- [tests-unit/assets_test/services/test_many_scan_prefixes.py](tests-unit/assets_test/services/test_many_scan_prefixes.py)
- [tests-unit/assets_test/services/test_offline_drive_recovery.py](tests-unit/assets_test/services/test_offline_drive_recovery.py)
- [tests-unit/assets_test/services/test_output_rescan.py](tests-unit/assets_test/services/test_output_rescan.py)
- [tests-unit/assets_test/services/test_recovery_gate.py](tests-unit/assets_test/services/test_recovery_gate.py)
- [tests-unit/assets_test/services/test_scan_lifecycle.py](tests-unit/assets_test/services/test_scan_lifecycle.py)
- [tests-unit/assets_test/services/test_scan_walk_pause.py](tests-unit/assets_test/services/test_scan_walk_pause.py)
- [tests-unit/assets_test/services/test_scanner_b.py](tests-unit/assets_test/services/test_scanner_b.py)
- [tests-unit/assets_test/services/test_scanner_seed_resilience.py](tests-unit/assets_test/services/test_scanner_seed_resilience.py)
- [tests-unit/assets_test/services/test_transition_drain.py](tests-unit/assets_test/services/test_transition_drain.py)
- [tests-unit/assets_test/test_event_log.py](tests-unit/assets_test/test_event_log.py)
- [tests-unit/assets_test/test_intended_behaviour.py](tests-unit/assets_test/test_intended_behaviour.py)
- [tests-unit/assets_test/test_scanner_ingest_event_log.py](tests-unit/assets_test/test_scanner_ingest_event_log.py)
- [tests-unit/comfy_test/folder_path_test.py](tests-unit/comfy_test/folder_path_test.py)
- [tests-unit/conftest.py](tests-unit/conftest.py)
- [tests-unit/prompt_server_test/user_manager_test.py](tests-unit/prompt_server_test/user_manager_test.py)
- [tests-unit/security_test/__init__.py](tests-unit/security_test/__init__.py)
- [tests-unit/security_test/test_ghsa_779p_02_preview_traversal.py](tests-unit/security_test/test_ghsa_779p_02_preview_traversal.py)
- [tests-unit/security_test/test_ghsa_779p_03_annotated_traversal.py](tests-unit/security_test/test_ghsa_779p_03_annotated_traversal.py)
- [tests-unit/security_test/test_ghsa_779p_04_userdata_xss.py](tests-unit/security_test/test_ghsa_779p_04_userdata_xss.py)
- [tests-unit/seeder_test/test_insert_batches.py](tests-unit/seeder_test/test_insert_batches.py)
- [tests-unit/seeder_test/test_seeder.py](tests-unit/seeder_test/test_seeder.py)
- [tests-unit/test_assets_event_log_static.py](tests-unit/test_assets_event_log_static.py)
- [utils/install_util.py](utils/install_util.py)

</details>



## Purpose and scope

This page describes the repository areas and application components evidenced by the supplied source excerpts: core and extension package names, the `app/` layer, asset cataloging, frontend and user management, database initialization, and migration configuration. The excerpts do not include the middleware implementation or enough code to document its request-processing behavior, so that layer is identified without inferring details. [app/user_manager.py:1-15](), [app/frontend_management.py:1-22](), [app/assets/scanner.py:20-80](), [app/database/db.py:16-34]()

---

## Directory Layout

The repository separates application management and asset-catalog code under `app/` from other packages referenced by that code, such as `comfy`, `folder_paths`, and `utils`. The supplied excerpts establish the roles of the named application modules and the asset/database components; they do not provide a complete inventory of the repository root. [app/user_manager.py:12-15](), [app/assets/scanner.py:20-80](), [app/database/db.py:8-10](), [app/frontend_management.py:19-22]()

### Repository areas

| Area | Role evidenced by the supplied code |
|---|---|
| `app/` | Application services include user management, frontend management, database initialization, and asset cataloging. [app/user_manager.py:1-15](), [app/frontend_management.py:1-22](), [app/database/db.py:1-10](), [app/assets/scanner.py:20-80]() |
| `app/assets/` | Asset scanning and seeding coordinate filesystem discovery, catalog writes, metadata enrichment, and scan progress. [app/assets/scanner.py:1-8](), [app/assets/seeder.py:1-6]() |
| `app/assets/database/` | Asset models and query helpers are imported by the scanner and related asset services. [app/assets/scanner.py:26-32]() |
| `app/assets/services/` | File walking, metadata extraction, path handling, and hashing services are used during asset scans. [app/assets/scanner.py:61-80]() |
| `app/database/` | Database setup selects a URL, configures SQLAlchemy and Alembic, and provides database/session availability checks. [app/database/db.py:16-34](), [app/database/db.py:40-78]() |
| `alembic_db/` | The migration script directory is configured by `get_alembic_config`. [app/database/db.py:66-78]() |
| `comfy/`, `folder_paths`, `utils/` | These are imported dependencies used by the shown application code; their internal organization is outside the supplied excerpts. [app/user_manager.py:12-14](), [app/assets/scanner.py:20-24](), [app/frontend_management.py:19-22]() |

### Directory relationships

**Diagram: Repository areas mapped to code entities**

```mermaid
graph TB
    Root["Repository"]
    App["app/"]
    Assets["app/assets/"]
    AssetServices["app/assets/services/"]
    AssetDatabase["app/assets/database/"]
    Database["app/database/"]
    Migrations["alembic_db/"]
    Frontend["app/frontend_management.py"]
    Users["app/user_manager.py"]
    Scanner["app/assets/scanner.py"]
    Seeder["app/assets/seeder.py"]
    DbModule["app/database/db.py"]
    Comfy["comfy"]
    FolderPaths["folder_paths"]
    Utils["utils"]

    Root --> App
    App --> Assets
    Assets --> AssetServices
    Assets --> AssetDatabase
    App --> Database
    Database --> Migrations
    App --> Frontend
    App --> Users
    Assets --> Scanner
    Assets --> Seeder
    Database --> DbModule
    Root --> Comfy
    Root --> FolderPaths
    Root --> Utils
```

Sources: [app/user_manager.py:12-15](), [app/frontend_management.py:19-22](), [app/assets/scanner.py:20-80](), [app/assets/seeder.py:17-39](), [app/database/db.py:16-34](), [app/database/db.py:66-78]()

---

## Application Layer (`app/`)

The shown application code handles server-side user state, frontend package/release management, database setup, and the asset catalog. These responsibilities are implemented by separate modules rather than one central manager. [app/user_manager.py:36-55](), [app/frontend_management.py:25-41](), [app/database/db.py:16-34](), [app/assets/seeder.py:174-200]()

### User management (`user_manager.py`)

`UserManager` initializes the user directory, creates `AppSettings`, and configures its in-memory user mapping. In multi-user mode it loads `users.json` when present; otherwise it starts with an empty mapping. Without multi-user mode, it uses a single `"default"` user. [app/user_manager.py:36-55]()

For requests, `get_request_user_id` reads the `comfy-user` header only when multi-user mode is enabled. It rejects reserved system-user prefixes and IDs absent from the configured user mapping. [app/user_manager.py:59-70]()

`get_request_user_filepath` currently accepts the `"userdata"` type, resolves a path beneath the selected public user directory, and checks that both the user directory and final path remain within their allowed roots. It can create the containing directory when requested. [app/user_manager.py:72-103]()

`add_routes` delegates settings route setup and registers user and user-data handlers, including `GET /users`, `POST /users`, and `GET /userdata`. [app/user_manager.py:123-151]()

### Frontend management (`frontend_management.py`)

The frontend manager code treats the frontend as a separately versioned package. `get_required_frontend_version` reads the required `comfyui-frontend-package` version from the package requirements, while `get_comfy_package_versions` collects installed and required versions for packages whose names start with `comfy`. [app/frontend_management.py:40-58]()

`check_comfy_packages_versions` compares installed versions with required versions and emits a startup warning for outdated packages. [app/frontend_management.py:61-97]()

`FrontEndProvider` represents a release source by owner and repository. Its cached properties retrieve paginated releases and the latest release; `get_release` supports `"latest"`, `"prerelease"`, or a matching release tag. [app/frontend_management.py:117-172]()

The available excerpt also defines `download_release_asset_zip`, which locates a release asset named `dist.zip` and downloads it before extraction by later code. [app/frontend_management.py:175-200]()

### Asset catalog and background seeding

`app/assets/scanner.py` performs the scan-side work: it obtains model/input/output roots, walks listings, builds asset specifications, inserts records, and enriches candidates using metadata and hash-related services. Its imports show the boundaries between filesystem services, database models and queries, metadata extraction, and path utilities. [app/assets/scanner.py:20-80](), [app/assets/scanner.py:186-197]()

`app/assets/seeder.py` runs scans in background threads and exposes scan state and progress. Its state machine includes `IDLE`, `RUNNING`, `PAUSED`, and `CANCELLING`; scan phases include fast filesystem scanning, enrichment, and the combined full phase. [app/assets/seeder.py:55-90](), [app/assets/seeder.py:174-200]()

The scan flow separates discovery/seeding from enrichment. The scanner’s batch-writing helper opens a write session, applies a batch, commits it, and yields between batches; the seeder imports these operations and coordinates scan lifecycle. [app/assets/scanner.py:147-177](), [app/assets/seeder.py:17-39]()

Asset registration also has an ingest path distinct from background scanning. `app/assets/services/ingest.py` imports file hashing, metadata extraction, path handling, lookup, and database session helpers to register incoming or already-present files. [app/assets/services/ingest.py:23-55]()

### Model management

`app/model_manager.py` is part of the application layer, as indicated by the supplied file inventory, but its contents were not included. Accordingly, this page does not infer its classes, routes, caching behavior, or interactions.  

Sources: [app/user_manager.py:36-55](), [app/user_manager.py:59-103](), [app/user_manager.py:123-151](), [app/frontend_management.py:40-58](), [app/frontend_management.py:61-97](), [app/frontend_management.py:117-172](), [app/assets/scanner.py:20-80](), [app/assets/scanner.py:147-177](), [app/assets/seeder.py:17-39](), [app/assets/seeder.py:55-90](), [app/assets/seeder.py:174-200](), [app/assets/services/ingest.py:23-55]()

---

## Module Organization

### Core, extras, and API nodes

The supplied source excerpts reference `comfy` modules but do not include implementations or registration code for core nodes, `comfy_extras`, or `comfy_api_nodes`. These names should therefore be read here as repository-level package distinctions rather than a complete description of their loading or registration behavior. The excerpts do establish that application modules import core utilities such as `comfy.cli_args`, and that the asset scanner works through separate service and database modules. [app/user_manager.py:12-15](), [app/frontend_management.py:19-22](), [app/assets/scanner.py:20-80]()

| Group | What can be stated from the supplied excerpts |
|---|---|
| Core package references | Application code imports `comfy.cli_args` for CLI configuration. [app/user_manager.py:12-15](), [app/frontend_management.py:19-22]() |
| Asset subsystem | Scanner, seeder, database queries/models, and asset services are separated into modules under `app/assets/`. [app/assets/scanner.py:20-80](), [app/assets/seeder.py:17-39]() |
| Extras and API nodes | Their registration and implementation details are not present in the supplied excerpts. |

### Natural-language to code-entity mapping

This mapping connects user-visible application concepts to the corresponding symbols and routes in the provided code. The route handlers are defined in `UserManager.add_routes`; user identity and safe path resolution are methods on `UserManager`. [app/user_manager.py:59-103](), [app/user_manager.py:123-151]()

**Diagram: User-data operations mapped to implementation symbols**

```mermaid
graph LR
    Request["Request with comfy-user"]
    UsersRoute["GET /users"]
    AddUserRoute["POST /users"]
    UserDataRoute["GET /userdata"]
    UserManager["UserManager"]
    UserId["get_request_user_id"]
    UserPath["get_request_user_filepath"]
    AddUser["add_user"]
    Settings["AppSettings"]

    Request --> UserId
    UserId --> UserManager
    UserManager --> Settings
    UsersRoute --> UserManager
    AddUserRoute --> AddUser
    AddUser --> UserManager
    UserDataRoute --> UserPath
    UserPath --> UserId
```

Sources: [app/user_manager.py:36-55](), [app/user_manager.py:59-103](), [app/user_manager.py:105-121](), [app/user_manager.py:123-151]()

The asset-catalog concepts map to the seeder lifecycle, scanner operations, database sessions, and persisted asset models. The seeder imports scan operations from `scanner.py`; the scanner imports the database models and session helpers used to persist and enrich catalog rows. [app/assets/seeder.py:17-39](), [app/assets/scanner.py:26-32](), [app/assets/scanner.py:79-80]()

**Diagram: Asset scanning concepts mapped to implementation symbols**

```mermaid
graph LR
    ScanRequest["Asset scan"]
    Seeder["_AssetSeeder"]
    State["State"]
    Phase["ScanPhase"]
    Roots["get_scan_prefixes_for_root"]
    Walk["collect_paths_for_roots"]
    Specs["build_asset_specs"]
    Insert["insert_asset_specs"]
    Enrich["enrich_assets_batch"]
    Session["create_write_session"]
    Models["Asset and AssetContent"]

    ScanRequest --> Seeder
    Seeder --> State
    Seeder --> Phase
    Seeder --> Roots
    Seeder --> Walk
    Walk --> Specs
    Specs --> Insert
    Insert --> Session
    Session --> Models
    Seeder --> Enrich
    Enrich --> Session
```

Sources: [app/assets/seeder.py:17-39](), [app/assets/seeder.py:55-90](), [app/assets/scanner.py:26-32](), [app/assets/scanner.py:79-80](), [app/assets/scanner.py:186-197]()

### Model and asset paths

`folder_paths` supplies the model, input, and output directories used by the asset scanner. For the `"models"` root, `get_scan_prefixes_for_root` gathers paths from `get_comfy_models_folders`; for `"input"` and `"output"`, it uses the corresponding `folder_paths` directory getters. [app/assets/scanner.py:186-197]()

The folder-path tests show that model paths are organized by named folders such as `checkpoints`, `loras`, `vae`, and `controlnet`, and that additional model folders can be registered through `add_model_folder_path`. [tests-unit/comfy_test/folder_path_test.py:55-80](), [tests-unit/comfy_test/folder_path_test.py:115-130]()

`extra_model_paths.yaml` parsing is not covered by the supplied excerpts, so its startup loading and path-expansion behavior are not described here.

Sources: [app/assets/scanner.py:186-197](), [tests-unit/comfy_test/folder_path_test.py:55-80](), [tests-unit/comfy_test/folder_path_test.py:115-130]()

---

## Middleware and Database Migrations

### Middleware layer

The supplied files do not include middleware definitions or application setup that installs middleware. The request-level behaviors that can be verified here are implemented directly in `UserManager`: the request user is resolved from the `comfy-user` header in multi-user mode, and user-data paths are checked for containment before use. These facts do not establish whether or how middleware invokes those methods. [app/user_manager.py:59-103]()

Path safety is also tested for folder-path helpers: the tests verify annotated paths and model folder registration, including base-directory-derived model, input, output, temporary, and user paths. The middleware implementation itself is outside the available source. [tests-unit/comfy_test/folder_path_test.py:41-64](), [tests-unit/comfy_test/folder_path_test.py:115-130]()

### Database initialization and Alembic

`app/database/db.py` conditionally imports SQLAlchemy, Alembic, and BLAKE3 dependencies. It registers the application database models and asset database models with SQLAlchemy metadata when these imports succeed; `dependencies_available` reports whether that initialization succeeded. [app/database/db.py:16-44]()

`get_alembic_config` locates `alembic.ini` and sets the migration script location to `alembic_db`. It also supplies the database URL to Alembic’s configuration. [app/database/db.py:66-78]()

By default, `get_database_url` constructs a SQLite URL for `comfyui.db` inside the user directory; when `args.database_url` is set, that value takes precedence. [app/database/db.py:81-90]()

The database module also contains legacy-database relocation and file-locking logic. The shown relocation helper checks whether a legacy database can be copied to the configured location, and the locking code uses a `.lock` path and bounded waiting. [app/database/db.py:93-140](), [app/database/db.py:169-191]()

**Diagram: Database configuration and migration path**

```mermaid
graph LR
    Args["args.database_url"]
    UserDirectory["folder_paths.get_user_directory"]
    DatabaseUrl["get_database_url"]
    Config["get_alembic_config"]
    AlembicIni["alembic.ini"]
    ScriptLocation["alembic_db"]
    SqlAlchemy["create_engine and sessionmaker"]
    Models["Base.metadata"]
    Migrations["Alembic commands"]

    Args --> DatabaseUrl
    UserDirectory --> DatabaseUrl
    DatabaseUrl --> Config
    AlembicIni --> Config
    ScriptLocation --> Config
    Config --> Migrations
    DatabaseUrl --> SqlAlchemy
    Models --> SqlAlchemy
```

Sources: [app/database/db.py:16-34](), [app/database/db.py:66-90](), [app/database/db.py:169-191]()

---

## Summary

- The supplied excerpts show an application layer under `app/` for user management, frontend package management, database setup, and asset cataloging. [app/user_manager.py:1-15](), [app/frontend_management.py:1-22](), [app/database/db.py:1-10](), [app/assets/scanner.py:20-80]()
- Asset scanning and seeding are split across `app/assets/scanner.py` and `app/assets/seeder.py`; the former performs discovery and persistence operations, while the latter manages background execution and scan state. [app/assets/scanner.py:1-8](), [app/assets/seeder.py:1-8](), [app/assets/seeder.py:174-200]()
- `UserManager` owns user identity and user-data path resolution, and registers the shown user-related HTTP routes. [app/user_manager.py:59-103](), [app/user_manager.py:123-151]()
- `app/database/db.py` configures database URLs and Alembic’s `alembic_db` script location. [app/database/db.py:66-90]()
- The supplied excerpts do not establish the internals of middleware, `comfy_extras`, `comfy_api_nodes`, model management, or `extra_model_paths.yaml` loading; those implementation details are intentionally not inferred.

Sources: [app/user_manager.py:1-15](), [app/user_manager.py:59-103](), [app/user_manager.py:123-151](), [app/frontend_management.py:40-58](), [app/assets/scanner.py:20-80](), [app/assets/seeder.py:17-39](), [app/database/db.py:16-34](), [app/database/db.py:66-90]()

---

# Page: Build and Release System

# Build and Release System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/update_windows/update.py](.ci/update_windows/update.py)
- [.ci/update_windows/update_comfyui.bat](.ci/update_windows/update_comfyui.bat)
- [.ci/update_windows/update_comfyui_stable.bat](.ci/update_windows/update_comfyui_stable.bat)
- [.ci/windows_amd_base_files/run_amd_gpu.bat](.ci/windows_amd_base_files/run_amd_gpu.bat)
- [.ci/windows_nvidia_base_files/README_VERY_IMPORTANT.txt](.ci/windows_nvidia_base_files/README_VERY_IMPORTANT.txt)
- [.ci/windows_nvidia_base_files/advanced/run_nvidia_gpu_disable_api_nodes.bat](.ci/windows_nvidia_base_files/advanced/run_nvidia_gpu_disable_api_nodes.bat)
- [.ci/windows_nvidia_base_files/run_cpu.bat](.ci/windows_nvidia_base_files/run_cpu.bat)
- [.ci/windows_nvidia_base_files/run_nvidia_gpu.bat](.ci/windows_nvidia_base_files/run_nvidia_gpu.bat)
- [.ci/windows_nvidia_base_files/run_nvidia_gpu_fast_fp16_accumulation.bat](.ci/windows_nvidia_base_files/run_nvidia_gpu_fast_fp16_accumulation.bat)
- [.github/PULL_REQUEST_TEMPLATE/api-node.md](.github/PULL_REQUEST_TEMPLATE/api-node.md)
- [.github/workflows/api-node-template.yml](.github/workflows/api-node-template.yml)
- [.github/workflows/pullrequest-ci-run.yml](.github/workflows/pullrequest-ci-run.yml)
- [.github/workflows/release-stable-all.yml](.github/workflows/release-stable-all.yml)
- [.github/workflows/stable-release.yml](.github/workflows/stable-release.yml)
- [.github/workflows/test-ci.yml](.github/workflows/test-ci.yml)
- [.github/workflows/update-version.yml](.github/workflows/update-version.yml)
- [.github/workflows/windows_arm64_release_dependencies.yml](.github/workflows/windows_arm64_release_dependencies.yml)
- [.github/workflows/windows_release_dependencies.yml](.github/workflows/windows_release_dependencies.yml)
- [.github/workflows/windows_release_dependencies_manual.yml](.github/workflows/windows_release_dependencies_manual.yml)
- [.github/workflows/windows_release_nightly_pytorch.yml](.github/workflows/windows_release_nightly_pytorch.yml)
- [.github/workflows/windows_release_package.yml](.github/workflows/windows_release_package.yml)
- [README.md](README.md)
- [comfyui_version.py](comfyui_version.py)
- [pyproject.toml](pyproject.toml)
- [tests-unit/server_test/test_offline_flag.py](tests-unit/server_test/test_offline_flag.py)

</details>



This page describes the project version metadata, Windows portable build and update paths, and the GitHub Actions workflows represented in the supplied repository files. Frontend compilation is not documented here: the available files do not show a frontend build or compilation workflow.

Sources: [pyproject.toml:1-11](), [comfyui_version.py:1-3](), [.github/workflows/stable-release.yml:1-187]()

---

## 1. Project Configuration and Metadata

### 1.1 Project Metadata Structure

`pyproject.toml` declares the Python project name, version, README, license file, and minimum Python version. It also contains project URLs and configuration for Ruff and Pylint. The metadata currently identifies the project as `ComfyUI` version `0.42.0`, requiring Python `>=3.10`. [pyproject.toml:1-11]()

The Ruff configuration selects naming, security-related, error, warning, print-usage, and Pyflakes rules, then lists explicit lint exclusions. Pylint is configured for Python 3.10 and includes an extension allow-list and disabled-message list. [pyproject.toml:13-75]()

| Area | Configuration |
|---|---|
| Package identity | `name = "ComfyUI"` and `version = "0.42.0"` [pyproject.toml:1-4]() |
| Python compatibility | `requires-python = ">=3.10"` [pyproject.toml:6]() |
| Project links | Homepage, repository, and documentation URLs [pyproject.toml:8-11]() |
| Static analysis | Ruff lint selection and ignores; Pylint version, extension, and message settings [pyproject.toml:13-75]() |

Sources: [pyproject.toml:1-75]()

### 1.2 Version Synchronization

`comfyui_version.py` states that it is automatically generated by the build process when the version in `pyproject.toml` is updated. Its current `__version__` value is `0.42.0`, matching the project version declared in `pyproject.toml`. [comfyui_version.py:1-3](), [pyproject.toml:1-4]()

The supplied files establish the generated-file relationship and the matching current values; they do not show the workflow or function that performs version synchronization. [comfyui_version.py:1-3]()

| File | Current value or role |
|---|---|
| `pyproject.toml` | Project version source: `0.42.0` [pyproject.toml:1-4]() |
| `comfyui_version.py` | Generated runtime version declaration: `__version__ = "0.42.0"` [comfyui_version.py:1-3]() |

Sources: [pyproject.toml:1-4](), [comfyui_version.py:1-3]()

---

## 2. Windows Portable Packaging System

The supplied workflows build Windows portable archives by combining a ComfyUI checkout, embedded Python, installed Python dependencies, Windows support files, and update scripts. Stable packaging is implemented in `.github/workflows/stable-release.yml`; additional workflows build regular and nightly portable archives. [.github/workflows/stable-release.yml:91-187](), [.github/workflows/windows_release_package.yml:27-105](), [.github/workflows/windows_release_nightly_pytorch.yml:27-93]()

### 2.1 Overview of Packaging

The stable package job checks out a specified Git tag, restores cached dependency artifacts, obtains an embedded Python distribution for the selected version and architecture, and installs dependencies into it. The workflow then copies the source tree, adds TAESD approximation files and Windows support files, creates a 7-Zip archive, and—when enabled—runs a quick CPU test and the portable updater. [.github/workflows/stable-release.yml:91-187]()

The stable workflow supports selecting the Python minor and patch versions, Python architecture, dependency cache tag, release name, extra release-name suffix, and whether to run the release test. [.github/workflows/stable-release.yml:4-89]()

Sources: [.github/workflows/stable-release.yml:4-187]()

### 2.2 Portable Build Workflow (GitHub Actions)

The stable release uses a reusable workflow. The dispatch workflow fans out into backend and platform variants by calling `stable-release.yml` with different cache keys, Python versions, release names, and test settings. The regular packaging workflow instead targets the current checked-out source and uploads to the `latest` tag. [.github/workflows/release-stable-all.yml:1-96](), [.github/workflows/stable-release.yml:91-187](), [.github/workflows/windows_release_package.yml:27-105]()

**Diagram: Stable release dispatch and Windows package assembly**

```mermaid
graph TD
    Dispatch["release-stable-all.yml workflow_dispatch"]
    Default["release_nvidia_default"]
    ARM["release_nvidia_arm64"]
    CUDA["release_nvidia_cu126"]
    ROCm["release_amd_rocm"]
    XPU["release_xpu"]
    Reusable["stable-release.yml"]
    Checkout["actions/checkout at git_tag"]
    Cache["actions/cache/restore"]
    Python["python_embeded"]
    Portable["ComfyUI_windows_portable"]
    Archive["ComfyUI_windows_portable .7z"]
    Test["--quick-test-for-ci --cpu"]
    Upload["action-gh-release draft asset"]

    Dispatch --> Default
    Dispatch --> ARM
    Dispatch --> CUDA
    Dispatch --> ROCm
    Dispatch --> XPU
    Default --> Reusable
    ARM --> Reusable
    CUDA --> Reusable
    ROCm --> Reusable
    XPU --> Reusable
    Reusable --> Checkout
    Checkout --> Cache
    Cache --> Python
    Python --> Portable
    Portable --> Archive
    Archive --> Test
    Test --> Upload
```

Sources: [.github/workflows/release-stable-all.yml:1-96](), [.github/workflows/stable-release.yml:91-187]()

### 2.3 Key Build Steps

- **Select source revision and build inputs:** The reusable stable workflow accepts `git_tag`, cache tag, Python version, architecture, release naming, and test selection. It checks out `git_tag` with a fetch depth of 150. [.github/workflows/stable-release.yml:4-89](), [.github/workflows/stable-release.yml:97-103]()

- **Restore dependencies:** The stable package job restores the dependency archive and update batch file from the Actions cache, and extracts the archive before assembling the portable environment. Cache misses are configured to fail the stable packaging job. [.github/workflows/stable-release.yml:104-119]()

- **Prepare embedded Python:** The workflow downloads and extracts the requested embedded Python ZIP, enables `site` in its `._pth` file, installs cached wheels and ComfyUI requirements, then adds the relative ComfyUI path to the Python path file. [.github/workflows/stable-release.yml:121-139]()

- **Trim selected library files:** If `torch/lib/dnnl.lib` exists, the stable workflow removes it along with `libprotoc.lib` and `libprotobuf.lib`. The regular packaging workflow removes those files directly. [.github/workflows/stable-release.yml:141-145](), [.github/workflows/windows_release_package.yml:68-70]()

- **Add approximation models:** The stable and regular packaging workflows shallow-clone `taesd` and copy its `.safetensors` files into `ComfyUI/models/vae_approx/`. [.github/workflows/stable-release.yml:149-150](), [.github/workflows/windows_release_package.yml:73-75]()

- **Assemble support files:** The stable workflow copies `.ci/update_windows/*`, the selected `.ci/windows_${rel_name}_base_files/*` directory, and the cached dependency-update batch file into the portable package. It writes `local-portable` to `ComfyUI/.comfy_environment`. [.github/workflows/stable-release.yml:152-165]()

- **Archive and test:** Stable packaging creates a 7-Zip archive with LZMA2 and BCJ2 options. If `test_release` is true, it runs `ComfyUI/main.py --quick-test-for-ci --cpu` and then invokes `update/update.py ComfyUI/`. [.github/workflows/stable-release.yml:167-179]()

- **Upload:** Stable artifacts are uploaded using `softprops/action-gh-release@v2` against the requested Git tag as a draft, with file overwrite enabled. The regular packaging workflow uploads its archive to the `latest` tag with overwrite enabled. [.github/workflows/stable-release.yml:181-187](), [.github/workflows/windows_release_package.yml:99-105]()

Sources: [.github/workflows/stable-release.yml:4-187](), [.github/workflows/windows_release_package.yml:27-105]()

---

## 3. CI/CD and Release Workflow Orchestration

The supplied GitHub Actions files show manually dispatched packaging workflows, a reusable stable packaging workflow, and GPU-enabled CI workflows. The CI workflow comments describe intended push triggers, but those trigger entries are commented out; the active trigger shown is `workflow_dispatch`. [.github/workflows/test-ci.yml:1-18](), [.github/workflows/pullrequest-ci-run.yml:1-10]()

### 3.1 Continuous Testing Pipelines

`test-ci.yml` defines stable and nightly workflow-test jobs. The stable matrix shown uses Linux, Python 3.10–3.12, and stable PyTorch; the nightly matrix uses Linux, Python 3.11, and nightly PyTorch. Both invoke `comfy-org/comfy-action@main`, pass a self-hosted Linux runner label, and provide Google credentials from a GitHub secret. [.github/workflows/test-ci.yml:19-49](), [.github/workflows/test-ci.yml:74-99]()

`pullrequest-ci-run.yml` listens for labeled pull-request events. Its stable test job runs only when the label name is `Run-CI-Test`, uses a macOS/Linux/Windows and Python 3.9–3.12 matrix, and calls the same external action with `use_prior_commit: 'true'`. A separate job posts a comment indicating that CI tests are running. [.github/workflows/pullrequest-ci-run.yml:1-53]()

| Workflow | Active trigger or condition | Work performed |
|---|---|---|
| `test-ci.yml` | `workflow_dispatch` [`.github/workflows/test-ci.yml:3-18`]() | Stable and nightly workflow test matrices using `comfy-org/comfy-action@main` [`.github/workflows/test-ci.yml:19-49`](), [`.github/workflows/test-ci.yml:74-100`]() |
| `pullrequest-ci-run.yml` | Labeled pull request; job gated on `Run-CI-Test` [`.github/workflows/pullrequest-ci-run.yml:1-10`]() | OS/Python test matrix and a CI-status comment [`.github/workflows/pullrequest-ci-run.yml:8-53`]() |
| `stable-release.yml` | `workflow_call` or `workflow_dispatch` [`.github/workflows/stable-release.yml:4-46`]() | Builds and uploads a tagged stable Windows portable release [`.github/workflows/stable-release.yml:91-187`]() |

Sources: [.github/workflows/test-ci.yml:1-99](), [.github/workflows/pullrequest-ci-run.yml:1-53](), [.github/workflows/stable-release.yml:4-46]()

### 3.2 Stable Release Workflow

`stable-release.yml` is both callable by another workflow and manually dispatchable. It packages the Git revision named by `git_tag`, consumes a cached dependency bundle, and constructs an architecture- and release-name-specific Windows portable archive. The optional test path runs a CPU quick test and executes the portable updater before uploading a draft release asset to that tag. [.github/workflows/stable-release.yml:4-89](), [.github/workflows/stable-release.yml:91-187]()

`release-stable-all.yml` is a manual dispatcher that calls the reusable workflow for NVIDIA default, NVIDIA ARM64, NVIDIA CUDA 12.6, AMD ROCm 7.2, and Intel XPU variants. The ROCm job sets `test_release: false`; the other shown variants enable the test. [.github/workflows/release-stable-all.yml:1-96]()

Sources: [.github/workflows/stable-release.yml:4-187](), [.github/workflows/release-stable-all.yml:1-96]()

### 3.3 Nightly Windows PyTorch Releases

`windows_release_nightly_pytorch.yml` is manually dispatched with CUDA and Python-version inputs. It builds a portable directory using embedded Python and pre-release PyTorch wheels from the CUDA-specific nightly index, copies Windows update and base files, compresses the directory, runs `--quick-test-for-ci --cpu`, and uploads the archive to the `latest` tag with overwrite enabled. [.github/workflows/windows_release_nightly_pytorch.yml:1-22](), [.github/workflows/windows_release_nightly_pytorch.yml:27-93]()

The workflow’s generated update batch file first invokes `update_comfyui.bat nopause`, then installs or upgrades nightly PyTorch packages and the ComfyUI requirements. [.github/workflows/windows_release_nightly_pytorch.yml:69-76]()

Sources: [.github/workflows/windows_release_nightly_pytorch.yml:1-93]()

### 3.4 Multi-Platform Release Support

The stable dispatcher configures five package variants: NVIDIA default (`cu130`), NVIDIA ARM64, NVIDIA `cu126`, AMD ROCm 7.2, and Intel XPU. Each job selects a dependency cache key and Python version and passes a release name or suffix to `stable-release.yml`. These are workflow-defined package variants; the supplied files do not establish a complete inventory of all supported platforms or release artifacts. [.github/workflows/release-stable-all.yml:11-96]()

Sources: [.github/workflows/release-stable-all.yml:11-96]()

---

## 4. Update and Maintenance System

### 4.1 User-Updatable Portable Distribution

The dependency workflow generates `update_comfyui_and_python_dependencies.bat`. The script calls `update_comfyui.bat nopause` and then runs pip to install or upgrade PyTorch packages, optional `xformers`, the ComfyUI requirements, and `pygit2`. The workflow packages this batch file with the cached dependency archive. [.github/workflows/windows_release_dependencies.yml:46-72]()

The portable updater in `.ci/update_windows/update.py` opens the supplied repository path with `pygit2`, stashes changes where possible, creates a timestamped backup branch, checks out `master`, and fetches and integrates the remote branch. It supports fast-forward and normal merge cases and raises an assertion if the normal merge produces conflicts. [.ci/update_windows/update.py:8-45](), [.ci/update_windows/update.py:47-93]()

When invoked with `--stable`, the updater searches tags named `vX.Y.Z`, sorts parsed numeric versions, and checks out the highest version found. It can also copy a changed updater script into `update_new.py`, install requirements when they differ from the saved copy, and copy the repository’s stable-update batch file into the updater directory. [.ci/update_windows/update.py:95-114](), [.ci/update_windows/update.py:116-163]()

Sources: [.github/workflows/windows_release_dependencies.yml:46-72](), [.ci/update_windows/update.py:8-45](), [.ci/update_windows/update.py:47-114](), [.ci/update_windows/update.py:116-163]()

### 4.2 Dependency Pre-Build and Caching

`windows_release_dependencies.yml` is manually dispatched with CUDA version, Python version, optional `xformers`, and optional extra-dependency inputs. It filters ComfyUI-specific requirements from the requirements file, builds wheels for PyTorch and the remaining dependencies, installs the wheels in the job environment, and archives the wheel directory as a CUDA-named `.tar` file. It saves that archive and the generated update batch file to the Actions cache. [.github/workflows/windows_release_dependencies.yml:3-35](), [.github/workflows/windows_release_dependencies.yml:37-72]()

`windows_release_package.yml` restores the corresponding dependency cache, extracts it, installs the cached wheels into embedded Python, and proceeds with portable assembly. The stable workflow likewise restores a cache using its `cache_tag` input and fails on a cache miss. [.github/workflows/windows_release_package.yml:27-66](), [.github/workflows/stable-release.yml:104-119]()

Sources: [.github/workflows/windows_release_dependencies.yml:3-72](), [.github/workflows/windows_release_package.yml:27-66](), [.github/workflows/stable-release.yml:104-119]()

---

## 5. Release Cadence and Repository Structure

The README describes a weekly release cycle targeting Monday, with timing subject to change due to model releases or large codebase changes. It says ComfyUI Core issues a new major stable version roughly every two weeks and that patch versions for fixes backported to the current stable release are used starting from `v0.4.0`. The README identifies Core, Desktop, and Frontend as three interconnected repositories; only the Core cadence and patch-version statement are visible in the supplied README excerpt. [README.md:88-94]()

The supplied files do not document the frontend compilation process or provide the remaining repository-specific release details. [README.md:88-94]()

Sources: [README.md:88-94]()

---

## 6. Summary and Developer Notes

- The project version is declared in `pyproject.toml`; `comfyui_version.py` identifies itself as generated from that version and currently matches it. [pyproject.toml:1-4](), [comfyui_version.py:1-3]()
- Stable Windows portable releases use a reusable workflow, cached dependency artifacts, embedded Python, an optional test-and-update phase, and a draft GitHub release upload. [.github/workflows/stable-release.yml:91-187]()
- Dependency prebuilding and portable packaging are separate workflow responsibilities; the packaging workflows restore the dependency cache created by the dependency workflow. [.github/workflows/windows_release_dependencies.yml:59-72](), [.github/workflows/windows_release_package.yml:35-66]()
- The CI workflow’s push configuration is commented out in the supplied file, while `workflow_dispatch` is active. Pull-request GPU testing is gated by the `Run-CI-Test` label. [.github/workflows/test-ci.yml:4-18](), [.github/workflows/pullrequest-ci-run.yml:1-10]()
- The supplied files do not show frontend compilation, so no frontend build commands or artifact flow are specified here. [README.md:88-94]()

Sources: [pyproject.toml:1-4](), [comfyui_version.py:1-3](), [.github/workflows/stable-release.yml:91-187](), [.github/workflows/windows_release_dependencies.yml:59-72](), [.github/workflows/windows_release_package.yml:35-66](), [.github/workflows/test-ci.yml:4-18](), [.github/workflows/pullrequest-ci-run.yml:1-10](), [README.md:88-94]()

---

# Key Files and Locations

| Purpose | File |
|---|---|
| Project metadata and lint configuration | `pyproject.toml` [pyproject.toml:1-75]() |
| Generated runtime version | `comfyui_version.py` [comfyui_version.py:1-3]() |
| Reusable stable release packaging | `.github/workflows/stable-release.yml` [.github/workflows/stable-release.yml:1-187]() |
| Stable release variant dispatcher | `.github/workflows/release-stable-all.yml` [.github/workflows/release-stable-all.yml:1-96]() |
| Regular Windows portable packaging | `.github/workflows/windows_release_package.yml` [.github/workflows/windows_release_package.yml:1-106]() |
| Nightly PyTorch portable packaging | `.github/workflows/windows_release_nightly_pytorch.yml` [.github/workflows/windows_release_nightly_pytorch.yml:1-93]() |
| Dependency prebuild and cache | `.github/workflows/windows_release_dependencies.yml` [.github/workflows/windows_release_dependencies.yml:1-72]() |
| Windows portable updater | `.ci/update_windows/update.py` [.ci/update_windows/update.py:1-164]() |
| GPU-enabled workflow CI | `.github/workflows/test-ci.yml` [.github/workflows/test-ci.yml:1-99]() |
| Labeled pull-request CI | `.github/workflows/pullrequest-ci-run.yml` [.github/workflows/pullrequest-ci-run.yml:1-53]() |

Sources: [pyproject.toml:1-75](), [comfyui_version.py:1-3](), [.github/workflows/stable-release.yml:1-187](), [.github/workflows/release-stable-all.yml:1-96](), [.github/workflows/windows_release_package.yml:1-106](), [.github/workflows/windows_release_nightly_pytorch.yml:1-93](), [.github/workflows/windows_release_dependencies.yml:1-72](), [.ci/update_windows/update.py:1-164](), [.github/workflows/test-ci.yml:1-99](), [.github/workflows/pullrequest-ci-run.yml:1-53]()

---

# Diagram: Natural Language Components to Code Entities in Build System

```mermaid
graph TD
    Metadata["pyproject.toml"]
    Version["version = 0.42.0"]
    Runtime["comfyui_version.py"]
    Dependencies["windows_release_dependencies.yml"]
    Cache["cu130_python_deps.tar"]
    Package["stable-release.yml"]
    Python["python_embeded"]
    Update[".ci/update_windows/update.py"]
    Dispatch["release-stable-all.yml"]
    Archive["ComfyUI_windows_portable .7z"]

    Metadata --> Version
    Version --> Runtime
    Dependencies --> Cache
    Cache --> Package
    Dispatch --> Package
    Package --> Python
    Package --> Archive
    Package --> Update
```

Sources: [pyproject.toml:1-4](), [comfyui_version.py:1-3](), [.github/workflows/windows_release_dependencies.yml:59-72](), [.github/workflows/stable-release.yml:104-187](), [.github/workflows/release-stable-all.yml:1-96](), [.ci/update_windows/update.py:1-10]()

---

# Diagram: CI and Release Workflow Code Mappings

```mermaid
graph TD
    ManualCI["workflow_dispatch"]
    TestCI["test-ci.yml"]
    PRLabel["pull_request_target labeled"]
    PRWorkflow["pullrequest-ci-run.yml"]
    ReleaseDispatch["release-stable-all.yml"]
    Stable["stable-release.yml"]
    Nightly["windows_release_nightly_pytorch.yml"]
    DependencyBuild["windows_release_dependencies.yml"]
    Package["Windows portable .7z"]
    UploadStable["action-gh-release@v2"]
    UploadLatest["svenstaro/upload-release-action@v2"]

    ManualCI --> TestCI
    PRLabel --> PRWorkflow
    ReleaseDispatch --> Stable
    DependencyBuild --> Stable
    Stable --> Package
    Package --> UploadStable
    Nightly --> Package
    Package --> UploadLatest
```

Sources: [.github/workflows/test-ci.yml:3-18](), [.github/workflows/pullrequest-ci-run.yml:1-10](), [.github/workflows/release-stable-all.yml:1-20](), [.github/workflows/stable-release.yml:91-187](), [.github/workflows/windows_release_dependencies.yml:37-72](), [.github/workflows/windows_release_nightly_pytorch.yml:27-93](), [.github/workflows/windows_release_package.yml:89-105]()

---

# References

- `README.md` release cadence description [README.md:88-94]()
- `pyproject.toml` project metadata and tooling [pyproject.toml:1-75]()
- `comfyui_version.py` generated version declaration [comfyui_version.py:1-3]()
- Stable packaging and upload workflow [.github/workflows/stable-release.yml:1-187]()
- Stable release variant dispatcher [.github/workflows/release-stable-all.yml:1-96]()
- Windows portable packaging workflow [.github/workflows/windows_release_package.yml:1-106]()
- Nightly PyTorch portable workflow [.github/workflows/windows_release_nightly_pytorch.yml:1-93]()
- Windows dependency build and cache workflow [.github/workflows/windows_release_dependencies.yml:1-72]()
- Portable updater implementation [.ci/update_windows/update.py:1-164]()
- GPU workflow CI [.github/workflows/test-ci.yml:1-99]()
- Labeled pull-request CI [.github/workflows/pullrequest-ci-run.yml:1-53]()

Sources: [README.md:88-94](), [pyproject.toml:1-75](), [comfyui_version.py:1-3](), [.github/workflows/stable-release.yml:1-187](), [.github/workflows/release-stable-all.yml:1-96](), [.github/workflows/windows_release_package.yml:1-106](), [.github/workflows/windows_release_nightly_pytorch.yml:1-93](), [.github/workflows/windows_release_dependencies.yml:1-72](), [.ci/update_windows/update.py:1-164](), [.github/workflows/test-ci.yml:1-99](), [.github/workflows/pullrequest-ci-run.yml:1-53]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [.github/workflows/test-build.yml](.github/workflows/test-build.yml)
- [.github/workflows/test-execution.yml](.github/workflows/test-execution.yml)
- [.github/workflows/test-launch.yml](.github/workflows/test-launch.yml)
- [.github/workflows/test-unit.yml](.github/workflows/test-unit.yml)
- [app/assets/api/routes.py](app/assets/api/routes.py)
- [app/assets/api/schemas_in.py](app/assets/api/schemas_in.py)
- [app/assets/api/schemas_out.py](app/assets/api/schemas_out.py)
- [app/assets/lifecycle.py](app/assets/lifecycle.py)
- [app/assets/manager.py](app/assets/manager.py)
- [comfy/audio.py](comfy/audio.py)
- [comfy/audio_encoders/whisper.py](comfy/audio_encoders/whisper.py)
- [comfy/ldm/ace/vae/music_dcae_pipeline.py](comfy/ldm/ace/vae/music_dcae_pipeline.py)
- [comfy/ldm/ace/vae/music_log_mel.py](comfy/ldm/ace/vae/music_log_mel.py)
- [comfy/ldm/lightricks/vocoders/vocoder.py](comfy/ldm/lightricks/vocoders/vocoder.py)
- [tests-unit/app_test/test_assets_default_on_processes.py](tests-unit/app_test/test_assets_default_on_processes.py)
- [tests-unit/app_test/test_db_assets_off.py](tests-unit/app_test/test_db_assets_off.py)
- [tests-unit/app_test/test_db_lock_processes.py](tests-unit/app_test/test_db_lock_processes.py)
- [tests-unit/assets_test/conftest.py](tests-unit/assets_test/conftest.py)
- [tests-unit/assets_test/fixtures/assets_event_lines.txt](tests-unit/assets_test/fixtures/assets_event_lines.txt)
- [tests-unit/assets_test/queries/test_asset_info.py](tests-unit/assets_test/queries/test_asset_info.py)
- [tests-unit/assets_test/services/test_batched_marking.py](tests-unit/assets_test/services/test_batched_marking.py)
- [tests-unit/assets_test/services/test_manager_isolated.py](tests-unit/assets_test/services/test_manager_isolated.py)
- [tests-unit/assets_test/services/test_noassets_parity.py](tests-unit/assets_test/services/test_noassets_parity.py)
- [tests-unit/assets_test/test_assets_missing_sync.py](tests-unit/assets_test/test_assets_missing_sync.py)
- [tests-unit/assets_test/test_crud.py](tests-unit/assets_test/test_crud.py)
- [tests-unit/assets_test/test_downloads.py](tests-unit/assets_test/test_downloads.py)
- [tests-unit/assets_test/test_event_log_sites.py](tests-unit/assets_test/test_event_log_sites.py)
- [tests-unit/assets_test/test_list_filter.py](tests-unit/assets_test/test_list_filter.py)
- [tests-unit/assets_test/test_no_assets_regression.py](tests-unit/assets_test/test_no_assets_regression.py)
- [tests-unit/assets_test/test_prompt_id_enforcement.py](tests-unit/assets_test/test_prompt_id_enforcement.py)
- [tests-unit/assets_test/test_startup_without_asset_dependencies.py](tests-unit/assets_test/test_startup_without_asset_dependencies.py)
- [tests-unit/assets_test/test_tags_api.py](tests-unit/assets_test/test_tags_api.py)
- [tests-unit/assets_test/test_uploads.py](tests-unit/assets_test/test_uploads.py)
- [tests/execution/test_execution.py](tests/execution/test_execution.py)

</details>



## Purpose and scope

This page documents the test infrastructure evidenced by the supplied code: the unit-test CI job, the execution-test CI job, the server-launch smoke test, and representative unit and execution test files. The available material does not include the implementation of the inference-test suite or the testing node pack, so their internal behavior cannot be specified here. [`.github/workflows/test-unit.yml:1-30`](), [`.github/workflows/test-execution.yml:1-30`](), [`.github/workflows/test-launch.yml:1-47`](), [`tests/execution/test_execution.py:1-20`]()

Sources: `.github/workflows/test-unit.yml`, `.github/workflows/test-execution.yml`, `.github/workflows/test-launch.yml`, `tests/execution/test_execution.py`

## Test layers

The supplied tests show two principal test locations: `tests-unit/` and `tests/`. The unit-test workflow installs `tests-unit/requirements.txt` and runs `python -m pytest tests-unit`; the execution-test workflow runs `python -m pytest tests/execution -v --skip-timing-checks`. Both workflows use Python 3.12 and install CPU-only PyTorch wheels. [`.github/workflows/test-unit.yml:18-30`](), [`.github/workflows/test-execution.yml:18-30`]()

The execution test imports `GraphBuilder` and `Node` from `comfy_execution.graph_utils`, along with WebSocket, HTTP, image, NumPy, and PyTorch dependencies. The visible portion also defines asset-scan health-check constants and helpers, indicating that this execution test file covers server-facing asset health checks in addition to graph-related testing. [`tests/execution/test_execution.py:1-27`]()

| Layer | Entry point shown in supplied files | What the evidence establishes |
|---|---|---|
| Unit tests | `tests-unit/` | Pytest is run over the directory by the unit CI job. [`.github/workflows/test-unit.yml:27-30`]() |
| Execution tests | `tests/execution/` | Pytest is run with verbose output and timing checks skipped by the execution CI job. [`.github/workflows/test-execution.yml:27-30`]() |
| Launch smoke test | `.github/workflows/test-launch.yml` | Starts the server in CPU mode, waits for port 8188, and checks the captured log for exception/error text. [`.github/workflows/test-launch.yml:28-40`]() |
| Inference tests | Not shown | The supplied files do not include inference-test source or a workflow invoking it. |
| Testing node pack | Not shown | The supplied files do not include the testing node pack source or tests that identify its nodes. |

Sources: `.github/workflows/test-unit.yml`, `.github/workflows/test-execution.yml`, `.github/workflows/test-launch.yml`, `tests/execution/test_execution.py`

## CI workflows

### Unit-test workflow

`.github/workflows/test-unit.yml` runs on pushes and pull requests targeting `main`, `master`, or `release/**`. Its OS matrix includes Ubuntu, Windows 2022, macOS, and Ubuntu ARM. The job is marked `continue-on-error: true`, installs Python 3.12, CPU PyTorch, the project requirements, and `tests-unit/requirements.txt`, then invokes pytest on `tests-unit/`. [`.github/workflows/test-unit.yml:1-30`]()

### Execution-test workflow

`.github/workflows/test-execution.yml` uses the same push and pull-request branch filters and a multi-platform matrix of Ubuntu, Windows, macOS, and Ubuntu ARM. It is also marked `continue-on-error: true`. After installing Python 3.12, CPU PyTorch, project requirements, and unit-test requirements, it runs the execution tests with `--skip-timing-checks`. [`.github/workflows/test-execution.yml:1-30`]()

### Build and launch checks

The build workflow is triggered by pushes affecting `requirements.txt` or the workflow itself. It installs project requirements across Python 3.10 through 3.14; the supplied workflow does not show a package-build command after dependency installation. [`.github/workflows/test-build.yml:1-32`]()

The launch workflow checks out ComfyUI, installs Python 3.10 dependencies and `wait-for-it`, launches `main.py --cpu`, and waits up to 30 seconds for `127.0.0.1:8188`. It filters two known `comfy_kitchen` Triton-unavailable log messages, then fails if the remaining log matches `Exception|Error`. It uploads the unfiltered console log as an artifact even when the job fails. [`.github/workflows/test-launch.yml:13-47`]()

**Diagram: CI workflow names mapped to workflow files**

```mermaid
flowchart LR
    UnitCI["Unit Tests"] --> UnitFile[".github/workflows/test-unit.yml"]
    ExecCI["Execution Tests"] --> ExecFile[".github/workflows/test-execution.yml"]
    LaunchCI["Test server launches without errors"] --> LaunchFile[".github/workflows/test-launch.yml"]
    BuildCI["Build package"] --> BuildFile[".github/workflows/test-build.yml"]
    UnitFile --> UnitPytest["python -m pytest tests-unit"]
    ExecFile --> ExecPytest["python -m pytest tests/execution -v --skip-timing-checks"]
    LaunchFile --> MainCPU["python main.py --cpu"]
    BuildFile --> Requirements["pip install -r requirements.txt"]
```

Sources: `.github/workflows/test-unit.yml`, `.github/workflows/test-execution.yml`, `.github/workflows/test-launch.yml`, `.github/workflows/test-build.yml`

## Unit tests

The supplied unit-test examples focus on the assets subsystem. `tests-unit/assets_test/services/test_noassets_parity.py` exercises `NoAssets` and `AssetsEnabled`, including disabled-route behavior, startup and shutdown cleanup, no-op callbacks, and registration methods. The tests use pytest fixtures and monkeypatching, and some tests use an aiohttp test client to request `/api/assets`. [`tests-unit/assets_test/services/test_noassets_parity.py:1-20`()] (corrected below)

For example, `test_noassets_register_routes_returns_service_disabled_and_disables_seeder` checks that registering routes with assets disabled produces a 503 response with the `SERVICE_DISABLED` error code and disables the seeder. Other tests verify that startup and shutdown clean temporary files and database rows, including a shutdown path where a seeder shutdown attempt fails. [`tests-unit/assets_test/services/test_noassets_parity.py:37-54`](), [`tests-unit/assets_test/services/test_noassets_parity.py:56-146`]()

`tests-unit/assets_test/services/test_manager_isolated.py` provides isolated tests for enabled-manager scanning. Its fixtures create an in-memory SQLite database with `StaticPool`, route scanner and seeder session creation to that database, and provide temporary input, output, and temp directories. The visible tests verify that an output scan discovers undeclared files, does not duplicate a previously registered output, and passes the configured hashing flag to the full output scan. [`tests-unit/assets_test/services/test_manager_isolated.py:39-89`](), [`tests-unit/assets_test/services/test_manager_isolated.py:92-183`]()

`tests-unit/assets_test/services/test_batched_marking.py` tests scanner pruning and marking behavior. Its fixture patches scanner and seeder database sessions, while tests cover batch counts, preservation of rows under owned prefixes, concurrent registration between batches, and write-lock availability to a foreground writer. [`tests-unit/assets_test/services/test_batched_marking.py:38-73`](), [`tests-unit/assets_test/services/test_batched_marking.py:99-185`]()

**Diagram: Unit-test names mapped to asset-manager and scanner entities**

```mermaid
flowchart LR
    NoAssetsTests["test_noassets_parity.py"] --> NoAssets["NoAssets"]
    NoAssetsTests --> AssetsEnabled["AssetsEnabled"]
    NoAssetsTests --> Lifecycle["app.assets.lifecycle"]
    ManagerTests["test_manager_isolated.py"] --> AssetsEnabled
    ManagerTests --> Seeder["asset_seeder"]
    ManagerTests --> Scanner["app.assets.scanner"]
    BatchedTests["test_batched_marking.py"] --> MarkMissing["mark_missing_outside_prefixes_safely"]
    BatchedTests --> AssetContent["AssetContent"]
    BatchedTests --> Asset["Asset"]
```

Sources: `tests-unit/assets_test/services/test_noassets_parity.py`, `tests-unit/assets_test/services/test_manager_isolated.py`, `tests-unit/assets_test/services/test_batched_marking.py`

## Execution tests

The execution-test workflow runs `tests/execution/` with verbose pytest output and skips timing checks. In the visible portion of `tests/execution/test_execution.py`, imports include `GraphBuilder` and `Node`, WebSocket and HTTP clients, image and tensor libraries, and asset-scanning utilities. This establishes that the file combines graph-related test dependencies with client/server and asset-test dependencies; the supplied excerpt does not include enough of the file to document the complete test client or graph-execution scenarios. [`.github/workflows/test-execution.yml:27-30`](), [`tests/execution/test_execution.py:1-20`]()

The visible asset health-check helpers set a 120-second overall timeout, retry asset seeding up to ten times, and poll asset status. `_asset_json_request` bounds the request timeout by the remaining deadline, handles HTTP errors, parses the response as JSON, and rejects malformed or non-dictionary payloads. [`tests/execution/test_execution.py:23-27`](), [`tests/execution/test_execution.py:56-92`]()

`_seed_output_assets` posts `{"roots": ["output"]}` to `/api/assets/seed?wait=true`. It retries a 409 response only when the returned status is `already_running`; a successful response must have status 200, a `completed` state, integer scan counters (`scanned`, `total`, `created`, `skipped`), and an `errors` list with no entries. [`tests/execution/test_execution.py:95-150`]()

`_wait_for_stable_asset_idle` polls `/api/assets/seed/status` until its deadline and validates the response fields shown in the supplied excerpt. The helper’s full completion criteria are not included in the supplied lines. [`tests/execution/test_execution.py:153-171`]()

**Diagram: Execution-test asset health-check flow mapped to helper names and routes**

```mermaid
flowchart TD
    Pytest["pytest tests/execution"] --> SeedHelper["_seed_output_assets"]
    SeedHelper --> SeedRoute["/api/assets/seed?wait=true"]
    SeedRoute --> RequestHelper["_asset_json_request"]
    RequestHelper --> PayloadValidation["JSON object and HTTP status validation"]
    SeedRoute --> ConflictCheck["409 status equals already_running"]
    ConflictCheck --> Retry["ASSET_SEED_RETRY_ATTEMPTS"]
    SeedRoute --> CompletedCheck["completed progress and empty errors"]
    CompletedCheck --> IdleHelper["_wait_for_stable_asset_idle"]
    IdleHelper --> StatusRoute["/api/assets/seed/status"]
```

Sources: `.github/workflows/test-execution.yml`, `tests/execution/test_execution.py`

## Inference tests and testing node pack

The supplied material does not include files under `tests/inference/`, a workflow that invokes inference tests, or the source for a testing node pack. Consequently, it does not establish their entry points, fixtures, model requirements, node names, or execution behavior. Those details should be documented from the corresponding source files rather than inferred from the existing page text.

Sources: `.github/workflows/test-unit.yml`, `.github/workflows/test-execution.yml`, `tests/execution/test_execution.py`

## Test behavior for the assets subsystem

The assets test examples exercise both HTTP-visible behavior and lower-level service behavior. The routes module defines an assets feature gate that returns a 503 error response when assets are disabled, while `NoAssets.register_routes` registers the routes when database dependencies are available and disables the seeder. The parity test verifies the externally visible response and seeder state. [`app/assets/api/routes.py:89-100`](), [`app/assets/manager.py:101-107`](), [`tests-unit/assets_test/services/test_noassets_parity.py:37-54`]()

For enabled assets, `AssetsEnabled.queue_output_scan` enqueues a full scan of the output root unless the seeder is disabled; it passes the configured asset-hashing flag to the scan. The isolated manager tests verify those arguments and check that the scan registers undeclared output without duplicating a declared output. [`app/assets/manager.py:173-180`](), [`tests-unit/assets_test/services/test_manager_isolated.py:117-183`]()

The scanner tests establish an additional concurrency property: pruning occurs in batches, and the test checks that a separate foreground writer can acquire the SQLite write lock between batches. [`tests-unit/assets_test/services/test_batched_marking.py:1-4`](), [`tests-unit/assets_test/services/test_batched_marking.py:145-185`]()

**Diagram: Asset manager behavior connected to its test assertions**

```mermaid
flowchart LR
    NoAssets["NoAssets.register_routes"] --> Routes["register_assets_routes"]
    Routes --> DisabledGate["_require_assets_feature_enabled"]
    DisabledGate --> ServiceDisabled["503 SERVICE_DISABLED"]
    ParityTest["test_noassets_register_routes_returns_service_disabled_and_disables_seeder"] --> ServiceDisabled
    EnabledManager["AssetsEnabled.queue_output_scan"] --> Seeder["asset_seeder.enqueue_scan"]
    Seeder --> OutputRoot["roots equals output"]
    ManagerTest["test_queue_output_scan_queues_a_full_output_walk_with_the_hashing_setting"] --> Seeder
    BatchTest["test_a_foreground_write_gets_the_lock_between_batches"] --> Scanner["mark_missing_outside_prefixes_safely"]
```

Sources: `app/assets/manager.py`, `app/assets/api/routes.py`, `tests-unit/assets_test/services/test_noassets_parity.py`, `tests-unit/assets_test/services/test_manager_isolated.py`, `tests-unit/assets_test/services/test_batched_marking.py`

## Sources

- [`.github/workflows/test-unit.yml:1-30`]()
- [`.github/workflows/test-execution.yml:1-30`]()
- [`.github/workflows/test-launch.yml:1-47`]()
- [`.github/workflows/test-build.yml:1-32`]()
- [`tests/execution/test_execution.py:1-27`]()
- [`tests/execution/test_execution.py:56-171`]()
- [`tests-unit/assets_test/services/test_noassets_parity.py:1-193`]()
- [`tests-unit/assets_test/services/test_manager_isolated.py:39-183`]()
- [`tests-unit/assets_test/services/test_batched_marking.py:1-185`]()
- [`app/assets/manager.py:89-180`]()
- [`app/assets/api/routes.py:89-100`]()

---

# Page: Text and Vision Encoders

# Text and Vision Encoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/sd1_clip.py](comfy/sd1_clip.py)
- [comfy/sdxl_clip.py](comfy/sdxl_clip.py)
- [comfy/text_encoders/aura_t5.py](comfy/text_encoders/aura_t5.py)
- [comfy/text_encoders/hidream.py](comfy/text_encoders/hidream.py)
- [comfy/text_encoders/hunyuan_video.py](comfy/text_encoders/hunyuan_video.py)
- [comfy/text_encoders/hydit.py](comfy/text_encoders/hydit.py)
- [comfy/text_encoders/sa_t5.py](comfy/text_encoders/sa_t5.py)
- [comfy/text_encoders/sd2_clip.py](comfy/text_encoders/sd2_clip.py)
- [comfy/text_encoders/sd3_clip.py](comfy/text_encoders/sd3_clip.py)
- [comfy/text_encoders/spiece_tokenizer.py](comfy/text_encoders/spiece_tokenizer.py)

</details>



## Purpose and scope

ComfyUI’s text-encoding implementations turn tokenized prompts into model-specific embeddings and related outputs used for conditioning. This page gives an overview of the encoder families and how they fit together; it does not document individual architectures or tokenization behavior in depth. For details, see [Text Encoder Architectures](#9.1), [Tokenization System](#9.2), and [Multi-Encoder Integration](#9.3). [comfy/sd1_clip.py:27-79]()

Sources: [comfy/sd1_clip.py:27-79]()

## High-level architecture

The shared `SDClipModel` base wraps transformer text models, while `ClipTokenWeightEncoder` provides a common path for encoding token-weight pairs. Model-specific wrappers configure that base for different architectures and outputs. Multi-encoder wrappers tokenize and encode the same prompt through multiple components, then combine or expose their outputs for conditioning. [comfy/sd1_clip.py:27-45](), [comfy/sd1_clip.py:81-91](), [comfy/sdxl_clip.py:41-62](), [comfy/text_encoders/sd3_clip.py:60-84]()

**Diagram: Shared encoder components and representative wrappers**

```mermaid
graph LR
    Prompt["Prompt text"] --> Tokenizers["Model-specific tokenizers"]
    Tokenizers --> WeightedTokens["Token-weight pairs"]
    WeightedTokens --> EncoderBase["SDClipModel"]
    EncoderBase --> SingleOutput["Encoder output"]
    WeightedTokens --> SDXLModel["SDXLClipModel"]
    WeightedTokens --> SD3Model["SD3ClipModel"]
    WeightedTokens --> HiDreamModel["HiDreamTEModel"]
    WeightedTokens --> HunyuanModel["HunyuanVideoClipModel"]
    SDXLModel --> CombinedOutput["Combined conditioning outputs"]
    SD3Model --> CombinedOutput
    HiDreamModel --> CombinedOutput
    HunyuanModel --> CombinedOutput
```

Sources: [comfy/sd1_clip.py:27-45](), [comfy/sd1_clip.py:81-91](), [comfy/sdxl_clip.py:41-62](), [comfy/text_encoders/sd3_clip.py:60-84](), [comfy/text_encoders/hidream.py:33-65](), [comfy/text_encoders/hunyuan_video.py:87-107]()

## Encoder families and model-specific combinations

ComfyUI includes CLIP-derived implementations and wrappers for T5, Llama, and BERT-based encoders. Some model families combine several encoders: SDXL combines CLIP-L and CLIP-G outputs; SD3 can combine CLIP-L, CLIP-G, and T5-XXL; HiDream provides optional CLIP-L, CLIP-G, T5-XXL, and Llama components. For architecture-specific details, see [Text Encoder Architectures](#9.1). [comfy/sdxl_clip.py:41-62](), [comfy/text_encoders/sd3_clip.py:60-84](), [comfy/text_encoders/hidream.py:33-65](), [comfy/text_encoders/hydit.py:9-25]()

| Example family | Encoder components shown in code | Implementation |
|---|---|---|
| SDXL | CLIP-L and CLIP-G | `SDXLClipModel` [comfy/sdxl_clip.py:41-62]() |
| SD3 | Optional CLIP-L, CLIP-G, and T5-XXL | `SD3ClipModel` [comfy/text_encoders/sd3_clip.py:60-84]() |
| Hunyuan Video | CLIP-L and Llama | `HunyuanVideoClipModel` [comfy/text_encoders/hunyuan_video.py:87-107]() |
| HiDream | Optional CLIP-L, CLIP-G, T5-XXL, and Llama | `HiDreamTEModel` [comfy/text_encoders/hidream.py:33-65]() |
| HyDiT | BERT-based encoder and MT5-XL | `HyditModel` [comfy/text_encoders/hydit.py:54-67]() |

Sources: [comfy/sdxl_clip.py:41-62](), [comfy/text_encoders/sd3_clip.py:60-84](), [comfy/text_encoders/hunyuan_video.py:87-107](), [comfy/text_encoders/hidream.py:33-65](), [comfy/text_encoders/hydit.py:54-67]()

## Tokenization and weighted prompting

Tokenizers produce model-specific token-weight pairs that are passed to encoder wrappers. The shared weighted-encoding path applies non-default weights relative to an empty-text embedding baseline. Some model tokenizers also assemble multiple token streams: for example, `SD3Tokenizer` returns streams for CLIP-L, CLIP-G, and T5-XXL, while `HiDreamTokenizer` returns streams for four encoder components. For details, see [Tokenization System](#9.2). [comfy/sd1_clip.py:27-79](), [comfy/text_encoders/sd3_clip.py:41-55](), [comfy/text_encoders/hidream.py:10-24]()

Sources: [comfy/sd1_clip.py:27-79](), [comfy/text_encoders/sd3_clip.py:41-55](), [comfy/text_encoders/hidream.py:10-24]()

## Text and image inputs in multimodal encoding

The encoding interfaces are not limited to plain text: `HunyuanVideoTokenizer.tokenize_with_weights` accepts optional image embeddings and can insert them into the Llama token stream. This is one example of image information entering a text-encoder pathway; broader vision-encoder and model-specific integration details belong in [Multi-Encoder Integration](#9.3). [comfy/text_encoders/hunyuan_video.py:47-70]()

Sources: [comfy/text_encoders/hunyuan_video.py:47-70]()

## Natural-language concepts mapped to code entities

This map connects common terms in the encoding pipeline to symbols used by the implementation.

**Diagram: Prompt encoding concepts and shared code entities**

```mermaid
graph LR
    NaturalLanguage["Natural Language Space"]
    Prompt["Prompt"]
    Tokenization["Tokenization"]
    WeightedPrompt["Weighted prompting"]
    TextEncoding["Text encoding"]
    NaturalLanguage --> Prompt
    NaturalLanguage --> Tokenization
    NaturalLanguage --> WeightedPrompt
    NaturalLanguage --> TextEncoding
    Prompt --> SDTokenizer["SDTokenizer"]
    Tokenization --> TokenizeWithWeights["tokenize_with_weights"]
    WeightedPrompt --> ClipTokenWeightEncoder["ClipTokenWeightEncoder"]
    TextEncoding --> SDClipModel["SDClipModel"]
```

Sources: [comfy/sd1_clip.py:27-45](), [comfy/sd1_clip.py:81-91]()

**Diagram: Model names and their multi-encoder code entities**

```mermaid
graph LR
    ModelFamilies["Model families"]
    SDXL["SDXL"]
    SD3["SD3"]
    HiDream["HiDream"]
    HunyuanVideo["Hunyuan Video"]
    ModelFamilies --> SDXL
    ModelFamilies --> SD3
    ModelFamilies --> HiDream
    ModelFamilies --> HunyuanVideo
    SDXL --> SDXLTokenizer["SDXLTokenizer"]
    SDXL --> SDXLClipModel["SDXLClipModel"]
    SD3 --> SD3Tokenizer["SD3Tokenizer"]
    SD3 --> SD3ClipModel["SD3ClipModel"]
    HiDream --> HiDreamTokenizer["HiDreamTokenizer"]
    HiDream --> HiDreamTEModel["HiDreamTEModel"]
    HunyuanVideo --> HunyuanVideoTokenizer["HunyuanVideoTokenizer"]
    HunyuanVideo --> HunyuanVideoClipModel["HunyuanVideoClipModel"]
```

Sources: [comfy/sdxl_clip.py:24-62](), [comfy/text_encoders/sd3_clip.py:41-84](), [comfy/text_encoders/hidream.py:10-65](), [comfy/text_encoders/hunyuan_video.py:47-107]()

## Child pages

- [Text Encoder Architectures](#9.1) — CLIP, T5, Llama, BERT and specialized encoder implementations.
- [Tokenization System](#9.2) — Tokenizer variants, custom embeddings, templates, and weighted prompting.
- [Multi-Encoder Integration](#9.3) — Combining text and vision encoders and model-specific multimodal conditioning.

Sources: [comfy/sd1_clip.py:27-45](), [comfy/sdxl_clip.py:24-62](), [comfy/text_encoders/sd3_clip.py:41-84](), [comfy/text_encoders/hunyuan_video.py:47-107]()

---

# Page: Text Encoder Architectures

# Text Encoder Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/audio_encoders/mert2.py](comfy/audio_encoders/mert2.py)
- [comfy/audio_encoders/sheetsage2.py](comfy/audio_encoders/sheetsage2.py)
- [comfy/audio_encoders/sheetsage2_abc.py](comfy/audio_encoders/sheetsage2_abc.py)
- [comfy/ldm/ace/model.py](comfy/ldm/ace/model.py)
- [comfy/ldm/anima/lllite.py](comfy/ldm/anima/lllite.py)
- [comfy/ldm/cosmos/predict2.py](comfy/ldm/cosmos/predict2.py)
- [comfy/ldm/hunyuan3d/model.py](comfy/ldm/hunyuan3d/model.py)
- [comfy/ldm/yue2/model.py](comfy/ldm/yue2/model.py)
- [comfy/text_encoders/ace15.py](comfy/text_encoders/ace15.py)
- [comfy/text_encoders/boogu.py](comfy/text_encoders/boogu.py)
- [comfy/text_encoders/flux.py](comfy/text_encoders/flux.py)
- [comfy/text_encoders/gemma4.py](comfy/text_encoders/gemma4.py)
- [comfy/text_encoders/ideogram4.py](comfy/text_encoders/ideogram4.py)
- [comfy/text_encoders/jina_clip_2.py](comfy/text_encoders/jina_clip_2.py)
- [comfy/text_encoders/joyimage.py](comfy/text_encoders/joyimage.py)
- [comfy/text_encoders/krea2.py](comfy/text_encoders/krea2.py)
- [comfy/text_encoders/lt.py](comfy/text_encoders/lt.py)
- [comfy/text_encoders/lumina2.py](comfy/text_encoders/lumina2.py)
- [comfy/text_encoders/mage_flow.py](comfy/text_encoders/mage_flow.py)
- [comfy/text_encoders/moss_image.py](comfy/text_encoders/moss_image.py)
- [comfy/text_encoders/newbie.py](comfy/text_encoders/newbie.py)
- [comfy/text_encoders/qwen35.py](comfy/text_encoders/qwen35.py)
- [comfy/text_encoders/qwen3vl.py](comfy/text_encoders/qwen3vl.py)
- [comfy/text_encoders/qwen_image21.py](comfy/text_encoders/qwen_image21.py)
- [comfy/text_encoders/yue2.py](comfy/text_encoders/yue2.py)
- [comfy/text_encoders/z_image.py](comfy/text_encoders/z_image.py)
- [comfy_extras/nodes_ace.py](comfy_extras/nodes_ace.py)
- [comfy_extras/nodes_textgen.py](comfy_extras/nodes_textgen.py)
- [comfy_extras/nodes_yue2.py](comfy_extras/nodes_yue2.py)
- [tests-unit/comfy_test/qwen35_decode_test.py](tests-unit/comfy_test/qwen35_decode_test.py)

</details>



## Purpose and scope

This page describes text-encoder implementations evidenced by the supplied ComfyUI source excerpts. It focuses on encoder wrappers, token-to-embedding flow, multimodal input handling, and generation paths. The excerpts do not include the core CLIP, BERT/Roberta, Anima, Ernie, or base Llama implementation files, so this page does not infer their internal architecture or claim unsupported variant details. [comfy/text_encoders/flux.py:12-73](), [comfy/text_encoders/lumina2.py:7-73](), [comfy/text_encoders/qwen3vl.py:25-136]()

Sources: [comfy/text_encoders/flux.py:12-73](), [comfy/text_encoders/lumina2.py:7-73](), [comfy/text_encoders/qwen3vl.py:25-136]()

## Overview

ComfyUI exposes multiple encoder families through `clip`-style interfaces. The supplied code shows wrappers built on `sd1_clip.SDTokenizer`, `sd1_clip.SDClipModel`, and `sd1_clip.SD1ClipModel`; encoder implementations include T5, Llama-derived Gemma and Qwen, Mistral3, and multimodal Qwen3-VL. Other supplied excerpts show model-specific tokenizer and generation paths for YuE2, ACE Step, and text generation. [comfy/text_encoders/flux.py:12-73](), [comfy/text_encoders/flux.py:75-128](), [comfy/text_encoders/lumina2.py:7-73](), [comfy/text_encoders/qwen3vl.py:25-136](), [comfy/text_encoders/yue2.py:68-127](), [comfy_extras/nodes_textgen.py:4-93]()

The common high-level path is: prepare model-specific token data, pass it through an encoder wrapper, and either return encoded conditioning or invoke an autoregressive generation method. The exact interface varies by encoder: for example, `FluxClipModel.encode_token_weights` returns T5 sequence output with the CLIP pooled result, while `TextGenerate.execute` calls `clip.tokenize`, `clip.generate`, and `clip.decode`. [comfy/text_encoders/flux.py:52-58](), [comfy_extras/nodes_textgen.py:51-93]()

### Text encoder entity mapping

This diagram maps user-facing prompt concepts to code entities in the supplied excerpts. It is an implementation map, not a claim that every encoder follows the same internal pathway.

**Diagram: Prompt and encoder entities**

```mermaid
flowchart LR
    Prompt["Prompt text"]
    FluxTokenizer["FluxTokenizer.tokenize_with_weights"]
    FluxClip["FluxClipModel.encode_token_weights"]
    T5Tokenizer["T5XXLTokenizer"]
    MistralTokenizer["Flux2Tokenizer.tokenize_with_weights"]
    MistralModel["Mistral3_24BModel"]
    TextGenerate["TextGenerate.execute"]
    QwenClip["Qwen3VLClipModel"]
    QwenVisual["Qwen3VLVisionModel"]

    Prompt --> FluxTokenizer
    FluxTokenizer --> FluxClip
    FluxTokenizer --> T5Tokenizer
    Prompt --> MistralTokenizer
    MistralTokenizer --> MistralModel
    Prompt --> TextGenerate
    TextGenerate --> QwenClip
    QwenClip --> QwenVisual
```

Sources: [comfy/text_encoders/flux.py:12-58](), [comfy/text_encoders/flux.py:94-128](), [comfy/text_encoders/qwen3vl.py:25-68](), [comfy/text_encoders/qwen3vl.py:123-136](), [comfy_extras/nodes_textgen.py:51-82]()

## Base text-encoder interface patterns

### `SDClipModel` and `SD1ClipModel` wrappers

The supplied architecture wrappers use `sd1_clip` classes as an integration layer. For example, `Gemma2_2BModel` and `Gemma3_4BModel` subclass `sd1_clip.SDClipModel`, configure special tokens and attention-mask behavior, and select a Llama-family model class. `LuminaModel` subclasses `sd1_clip.SD1ClipModel` and delegates construction to a selected clip model. The excerpts do not include `sd1_clip.py`, so the base classes’ complete internal token processing and layer-selection behavior cannot be documented here. [comfy/text_encoders/lumina2.py:30-55]()

A separate multimodal pattern appears in `Qwen3VLClipModel`: it also subclasses `sd1_clip.SDClipModel`, but selects a model class created by `_make_qwen3vl_model`. Its `generate` method converts token-weight pairs to token IDs, calls `process_tokens`, builds image inputs, and delegates to `transformer.generate`. [comfy/text_encoders/qwen3vl.py:116-136]()

Sources: [comfy/text_encoders/lumina2.py:30-55](), [comfy/text_encoders/qwen3vl.py:116-136]()

## CLIP variants

The requested CLIP-L, CLIP-G, and CLIP-H variants are not defined in the supplied excerpts. The available code does show CLIP integration within the Flux wrapper: `FluxTokenizer` owns an `SDTokenizer` as `clip_l`, and `FluxClipModel` constructs an `SDClipModel` for that branch. The wrapper encodes both CLIP-L and T5 token-weight pairs, returning T5 sequence output and the CLIP pooled output. [comfy/text_encoders/flux.py:18-27](), [comfy/text_encoders/flux.py:36-58]()

**Diagram: Flux CLIP-L and T5 branches**

```mermaid
flowchart LR
    Text["Prompt text"]
    FluxTokenizer["FluxTokenizer"]
    ClipBranch["clip_l: SDTokenizer"]
    T5Branch["t5xxl: T5XXLTokenizer"]
    FluxModel["FluxClipModel"]
    ClipModel["SDClipModel"]
    T5Model["T5XXLModel"]
    Return["Return: t5_out and l_pooled"]

    Text --> FluxTokenizer
    FluxTokenizer --> ClipBranch
    FluxTokenizer --> T5Branch
    ClipBranch --> FluxModel
    T5Branch --> FluxModel
    FluxModel --> ClipModel
    FluxModel --> T5Model
    ClipModel --> Return
    T5Model --> Return
```

Sources: [comfy/text_encoders/flux.py:18-27](), [comfy/text_encoders/flux.py:36-58]()

## T5 encoder family

### T5XXL tokenizer wrappers

The supplied files define two `T5XXLTokenizer` classes. The Flux version uses `T5TokenizerFast`, embedding size 4096, embedding key `t5xxl`, no start token, and a minimum length of 256. The LTX version uses the same tokenizer class and embedding size, with minimum length 128. Both configure long maximum lengths and disable padding to a fixed maximum length. [comfy/text_encoders/flux.py:12-15](), [comfy/text_encoders/lt.py:11-14]()

`FluxTokenizer.tokenize_with_weights` invokes the CLIP-L and T5 tokenizers independently and returns a mapping keyed by `"l"` and `"t5xxl"`. `FluxClipModel.encode_token_weights` encodes each branch and returns `t5_out` alongside `l_pooled`; the T5 pooled result is not used in that return value. [comfy/text_encoders/flux.py:18-27](), [comfy/text_encoders/flux.py:52-58]()

### LTX T5 path

`LTXVT5Tokenizer` adapts the T5 tokenizer through `SD1Tokenizer` using the name `t5xxl`. The `ltxv_te` factory delegates to `comfy.text_encoders.genmo.mochi_te`; the implementation of that factory is not included in the supplied excerpt. [comfy/text_encoders/lt.py:17-23]()

**Diagram: T5 tokenizer and Flux encoding path**

```mermaid
flowchart LR
    Text["Input text"]
    FluxTok["FluxTokenizer.tokenize_with_weights"]
    T5Tok["T5XXLTokenizer"]
    T5Weights["token_weight_pairs_t5"]
    FluxModel["FluxClipModel.encode_token_weights"]
    T5Model["T5XXLModel.encode_token_weights"]
    T5Out["t5_out"]

    Text --> FluxTok
    FluxTok --> T5Tok
    T5Tok --> T5Weights
    T5Weights --> FluxModel
    FluxModel --> T5Model
    T5Model --> T5Out
```

Sources: [comfy/text_encoders/flux.py:12-27](), [comfy/text_encoders/flux.py:52-58]()

The supplied excerpts do not show MT5XL or PT5XL implementations, so their tokenizer or model behavior is not specified here. [comfy/text_encoders/flux.py:12-15](), [comfy/text_encoders/lt.py:11-23]()

Sources: [comfy/text_encoders/flux.py:12-27](), [comfy/text_encoders/flux.py:52-58](), [comfy/text_encoders/lt.py:11-23]()

## Llama-derived and autoregressive encoders

### Mistral3 in the Flux2 path

`Mistral3Tokenizer` uses tokenizer data under the `tekken_model` key and constructs a tokenizer object with `from_tekken_json`. It disables prompt weighting, configures padding and start-token IDs, and exposes the tokenizer data through `state_dict`. `Flux2Tokenizer` applies a default system/instruction template before tokenization unless a caller supplies a different template. [comfy/text_encoders/flux.py:75-106]()

`Mistral3_24BModel` configures `sd1_clip.SDClipModel` with the model class `comfy.text_encoders.llama.Mistral3Small24B`, special tokens, optional attention masks, and a configurable layer list. `Flux2TEModel.encode_token_weights` reshapes the base output by stacking three positions, moving dimensions, and flattening the result’s feature dimensions. [comfy/text_encoders/flux.py:108-128]()

### Gemma-backed Lumina encoders

`LuminaTokenizer` selects the `gemma2_2b` tokenizer; `NTokenizer` selects `gemma3_4b`. The corresponding model wrappers select `Gemma2_2B`, `Gemma3_4B`, or `Gemma3_4B_Vision` from `comfy.text_encoders.llama`. The `te` factory chooses among these model wrappers from its `model_type` argument and returns a configured `LuminaTEModel_` class. [comfy/text_encoders/lumina2.py:7-28](), [comfy/text_encoders/lumina2.py:30-73]()

### Gemma3 12B and generation

`Gemma3_12BTokenizer` uses `SPieceTokenizer`, defines `<image_soft_token>` and `<end_of_turn>` IDs, disables weighting, and supports image tokens. `Gemma3_Tokenizer.tokenize_with_weights` can apply a chat template and, when an image is provided, resizes it to a target area before replacing the matching token with an image payload. [comfy/text_encoders/lt.py:26-79]()

`Gemma3_12BModel` selects `comfy.text_encoders.llama.Gemma3_12B`. Its `generate` method removes weights from token pairs, calls `process_tokens`, and delegates to `transformer.generate`, using token `106` as the stop token. [comfy/text_encoders/lt.py:97-110]()

### Shared decoder and cache behavior

The supplied Qwen3.5 excerpt shows `LinearKV` as a `FixedKV`-compatible cache structure for DeltaNet state. It tracks convolution and recurrent state, has a `decode_step` condition based on token count, and prepares deferred commit control data before a layer executes. The excerpt also defines `VerifyTree`, which builds parent/child relationships, attention masks, positions, and control data for a verification tree. These details belong to the shown Qwen3.5 decoding implementation and should not be generalized to all Llama-derived encoders. [comfy/text_encoders/qwen35.py:23-93](), [comfy/text_encoders/qwen35.py:96-159]()

**Diagram: Llama-derived model wrappers**

```mermaid
flowchart TB
    Input["Token data"]
    SDClip["sd1_clip.SDClipModel"]
    Mistral["Mistral3_24BModel"]
    Gemma2["Gemma2_2BModel"]
    Gemma3["Gemma3_4BModel"]
    Gemma12["Gemma3_12BModel"]
    LlamaMistral["llama.Mistral3Small24B"]
    LlamaGemma2["llama.Gemma2_2B"]
    LlamaGemma3["llama.Gemma3_4B"]
    LlamaGemma12["llama.Gemma3_12B"]

    Input --> SDClip
    SDClip --> Mistral
    SDClip --> Gemma2
    SDClip --> Gemma3
    SDClip --> Gemma12
    Mistral --> LlamaMistral
    Gemma2 --> LlamaGemma2
    Gemma3 --> LlamaGemma3
    Gemma12 --> LlamaGemma12
```

Sources: [comfy/text_encoders/flux.py:108-120](), [comfy/text_encoders/lumina2.py:30-50](), [comfy/text_encoders/lt.py:97-110]()

## Specialized and multimodal encoders

### Lumina

The supplied Lumina-specific wrapper uses Gemma2 2B: `LuminaTokenizer` selects `gemma2_2b`, `Gemma2_2BModel` selects `llama.Gemma2_2B`, and `LuminaModel` wraps the selected clip model. The `te` factory also supports `gemma3_4b` and `gemma3_4b_vision` model types. The excerpts do not establish additional Lumina transformer internals. [comfy/text_encoders/lumina2.py:7-24](), [comfy/text_encoders/lumina2.py:30-73]()

### Gemma3 and Gemma4

The Gemma3 tokenizer path uses SentencePiece model data and explicit chat-turn and image tokens. `Gemma3_Tokenizer` optionally constructs a system/user/model template; image input is resized and inserted as an image-typed token payload. [comfy/text_encoders/lt.py:26-79]()

The supplied Gemma4 excerpt defines configurations for text, vision, audio, and encoder-free unified multimodal embeddings. It defines `Gemma4Attention`, including query and key projections and an optional separate value projection: when `k_eq_v` is enabled, `v_proj` is `None`. `RingKV` implements a sliding-window cache by wrapping writes at capacity. These are details from the provided Gemma4 excerpt, not a complete account of its forward path. [comfy/text_encoders/gemma4.py:27-71](), [comfy/text_encoders/gemma4.py:73-115](), [comfy/text_encoders/gemma4.py:117-159]()

### Qwen3-VL

`Qwen3VLVisionModel` extends `Qwen35VisionModel` and creates one `Qwen3VLDeepstackMerger` per configured deep-stack visual index. Each merger normalizes merged features, applies two linear layers with GELU between them, and projects to the configured output size. [comfy/text_encoders/qwen3vl.py:25-47]()

For image payloads, `Qwen3VL.preprocess_embed` calls `process_qwen2vl_images`, runs the visual model, and returns merged features plus grid and deep-stack metadata. `build_image_inputs` sorts image metadata by token index, creates multimodal position IDs, marks image-token positions, and combines per-image deep-stack features. `forward` supplies these values to the Llama-style model. [comfy/text_encoders/qwen3vl.py:62-113]()

**Diagram: Qwen3-VL image and text flow**

```mermaid
flowchart LR
    Image["Image payload"]
    Preprocess["Qwen3VL.preprocess_embed"]
    ImageProcessor["process_qwen2vl_images"]
    Vision["Qwen3VLVisionModel"]
    Merger["Qwen3VLDeepstackMerger"]
    Metadata["grid and deepstack metadata"]
    BuildInputs["Qwen3VL.build_image_inputs"]
    Position["position_ids"]
    Masks["visual_pos_masks"]
    Text["Text token embeddings"]
    Forward["Qwen3VL.forward"]
    Model["Llama2_"]

    Image --> Preprocess
    Preprocess --> ImageProcessor
    ImageProcessor --> Vision
    Vision --> Merger
    Merger --> Metadata
    Metadata --> BuildInputs
    BuildInputs --> Position
    BuildInputs --> Masks
    Text --> Forward
    Position --> Forward
    Masks --> Forward
    Metadata --> Forward
    Forward --> Model
```

Sources: [comfy/text_encoders/qwen3vl.py:25-47](), [comfy/text_encoders/qwen3vl.py:62-113]()

### ACE Step and YuE2 audio-oriented text paths

`TextEncodeAceStepAudio.execute` tokenizes tags and lyrics, calls `encode_from_tokens_scheduled`, and attaches `lyrics_strength` to the resulting conditioning. The ACE Step 1.5 node passes additional generation and music metadata options to `clip.tokenize` before scheduled encoding. [comfy_extras/nodes_ace.py:9-29](), [comfy_extras/nodes_ace.py:31-61]()

The supplied ACE 1.5 encoder code defines `_audio_logits`, `_sample_audio_token`, and `sample_manual_loop_no_classes`. The manual loop processes prompt tokens, initializes a KV cache, repeatedly runs the transformer and samples from the audio-token range, and stops when it emits the configured EOS token. [comfy/text_encoders/ace15.py:12-28](), [comfy/text_encoders/ace15.py:31-83](), [comfy/text_encoders/ace15.py:86-154]()

YuE2’s `YuE2Tokenizer` builds structured tokens from instructions, tags, lyrics, optional ABC notation, and generation settings. `YuE2TEModel` constructs a `Llama2_` model and provides prefill and memory-estimation logic. The node layer exposes separate ABC-generation and music-generation paths. [comfy/text_encoders/yue2.py:16-26](), [comfy/text_encoders/yue2.py:68-110](), [comfy/text_encoders/yue2.py:129-148](), [comfy_extras/nodes_yue2.py:9-38](), [comfy_extras/nodes_yue2.py:41-76]()

### BERT/Roberta, Anima, and Ernie

The supplied excerpts do not show BERT/Roberta, Anima, or Ernie class definitions or execution paths. Their architecture, tokenizer behavior, and integration therefore cannot be described reliably from this source set.

Sources: [comfy/text_encoders/lumina2.py:7-73](), [comfy/text_encoders/lt.py:26-110](), [comfy/text_encoders/gemma4.py:27-159](), [comfy/text_encoders/qwen3vl.py:25-113](), [comfy/text_encoders/ace15.py:12-154](), [comfy_extras/nodes_ace.py:9-61](), [comfy/text_encoders/yue2.py:16-148](), [comfy_extras/nodes_yue2.py:9-76]()

## Multi-encoder integration

### Flux dual encoder

Flux tokenization produces separate `"l"` and `"t5xxl"` entries. `FluxClipModel` owns a CLIP-L `SDClipModel` and a T5XXL model, applies clip options to both, and encodes both branches. Its return value is `(t5_out, l_pooled)`, so the sequence output comes from T5 and the pooled output comes from CLIP-L. [comfy/text_encoders/flux.py:18-27](), [comfy/text_encoders/flux.py:36-58]()

### Flux2 Mistral3 path

Flux2 uses `Mistral3Tokenizer` through `Flux2Tokenizer`, which adds a default instruction template and disables weighting during tokenization. The model wrapper is `Flux2TEModel`; its encoding override reshapes the output tensor after the base implementation returns. [comfy/text_encoders/flux.py:86-106](), [comfy/text_encoders/flux.py:108-128]()

### Qwen3-VL multimodal integration

Qwen3-VL integrates text and image payloads within one model path. Image payload preprocessing yields visual features and metadata; `build_image_inputs` derives position IDs, visual-position masks, and deep-stack embeddings, which `forward` passes to `Llama2_`. [comfy/text_encoders/qwen3vl.py:62-113]()

**Diagram: Multi-encoder and multimodal integration points**

```mermaid
flowchart LR
    Prompt["Prompt"]
    FluxTokenize["FluxTokenizer.tokenize_with_weights"]
    ClipWeights["token_weight_pairs l"]
    T5Weights["token_weight_pairs t5xxl"]
    FluxEncode["FluxClipModel.encode_token_weights"]
    ClipPool["l_pooled"]
    T5Sequence["t5_out"]
    QwenTokens["Qwen3VL token stream"]
    QwenImage["Qwen3VL image payload"]
    QwenBuild["Qwen3VL.build_image_inputs"]
    QwenModel["Qwen3VL.forward"]

    Prompt --> FluxTokenize
    FluxTokenize --> ClipWeights
    FluxTokenize --> T5Weights
    ClipWeights --> FluxEncode
    T5Weights --> FluxEncode
    FluxEncode --> ClipPool
    FluxEncode --> T5Sequence
    Prompt --> QwenTokens
    QwenImage --> QwenBuild
    QwenTokens --> QwenModel
    QwenBuild --> QwenModel
```

Sources: [comfy/text_encoders/flux.py:18-58](), [comfy/text_encoders/qwen3vl.py:70-113]()

## LLM-based text generation node

`TextGenerate` is a V3 node with a `Clip` input, text prompt, optional image/video/audio inputs, generation length, sampling configuration, template controls, and optional system prompt. The schema exposes sampling parameters through a dynamic combo. [comfy_extras/nodes_textgen.py:4-49]()

In `execute`, the node tokenizes with available multimodal inputs and template options, extracts sampling parameters, calls `clip.generate`, and decodes the generated IDs. It splits output at `</think>` to separate reasoning from the user-facing text, then returns both as node outputs. [comfy_extras/nodes_textgen.py:51-93]()

**Diagram: `TextGenerate.execute` data flow**

```mermaid
flowchart LR
    Inputs["clip, prompt, image, video, audio"]
    Tokenize["clip.tokenize"]
    Sampling["sampling_mode parameters"]
    Generate["clip.generate"]
    Decode["clip.decode"]
    Split["partition at think end token"]
    Outputs["generated_text and thinking"]

    Inputs --> Tokenize
    Tokenize --> Generate
    Sampling --> Generate
    Generate --> Decode
    Decode --> Split
    Split --> Outputs
```

Sources: [comfy_extras/nodes_textgen.py:27-49](), [comfy_extras/nodes_textgen.py:51-93]()

## Summary

The supplied code shows several distinct implementation patterns: CLIP/T5 dual tokenization and encoding in Flux; Gemma and Mistral3 wrappers over Llama-family model classes; multimodal token and image handling in Gemma and Qwen3-VL; and autoregressive generation workflows for text and audio-oriented models. The supplied excerpts do not establish the internals of CLIP-L/G/H, MT5XL/PT5XL, BERT/Roberta, Anima, or Ernie, so those architectures are intentionally left unspecified rather than inferred. [comfy/text_encoders/flux.py:18-73](), [comfy/text_encoders/flux.py:75-128](), [comfy/text_encoders/lumina2.py:7-73](), [comfy/text_encoders/lt.py:26-110](), [comfy/text_encoders/qwen3vl.py:25-136](), [comfy_extras/nodes_textgen.py:4-93]()

Sources: [comfy/text_encoders/flux.py:18-73](), [comfy/text_encoders/flux.py:75-128](), [comfy/text_encoders/lumina2.py:7-73](), [comfy/text_encoders/lt.py:26-110](), [comfy/text_encoders/qwen3vl.py:25-136](), [comfy_extras/nodes_textgen.py:4-93]()

---

# Page: Tokenization System

# Tokenization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/sd1_clip.py](comfy/sd1_clip.py)
- [comfy/sdxl_clip.py](comfy/sdxl_clip.py)
- [comfy/text_encoders/aura_t5.py](comfy/text_encoders/aura_t5.py)
- [comfy/text_encoders/hidream.py](comfy/text_encoders/hidream.py)
- [comfy/text_encoders/hunyuan_video.py](comfy/text_encoders/hunyuan_video.py)
- [comfy/text_encoders/hydit.py](comfy/text_encoders/hydit.py)
- [comfy/text_encoders/sa_t5.py](comfy/text_encoders/sa_t5.py)
- [comfy/text_encoders/sd2_clip.py](comfy/text_encoders/sd2_clip.py)
- [comfy/text_encoders/sd3_clip.py](comfy/text_encoders/sd3_clip.py)
- [comfy/text_encoders/spiece_tokenizer.py](comfy/text_encoders/spiece_tokenizer.py)

</details>



## Purpose and scope

ComfyUI tokenization adapts text prompts to the tokenizer interfaces expected by different text encoders. The available implementations show a shared `SDTokenizer` interface used by CLIP-, T5-, Llama-, and BERT-family tokenizers, plus model-specific wrappers that coordinate multiple tokenizer outputs. This page covers those interfaces, custom-embedding integration where visible, prompt templates, tokenizer variants, and the downstream application of token weights. [comfy/sd1_clip.py:27-79](), [comfy/sdxl_clip.py:19-33](), [comfy/text_encoders/sd3_clip.py:35-58](), [comfy/text_encoders/hunyuan_video.py:26-70](), [comfy/text_encoders/hydit.py:15-52]()

Sources: [comfy/sd1_clip.py:27-79](), [comfy/sdxl_clip.py:19-33](), [comfy/text_encoders/sd3_clip.py:35-58](), [comfy/text_encoders/hunyuan_video.py:26-70](), [comfy/text_encoders/hydit.py:15-52]()

---

## Core Tokenizer Architecture

`SDTokenizer` is the common tokenizer interface used by the model-specific wrappers shown here. Those wrappers provide configuration such as tokenizer backend, embedding dimension and key, sequence length behavior, special-token settings, and embedding-directory access. The implementation of `SDTokenizer` itself is not included in the supplied source excerpt, so details of its internal prompt parsing and embedding-file loading are not specified here. [comfy/sdxl_clip.py:19-21](), [comfy/text_encoders/sd3_clip.py:35-38](), [comfy/text_encoders/hunyuan_video.py:26-29](), [comfy/text_encoders/hydit.py:15-18]()

`SDXLTokenizer`, `SD3Tokenizer`, `HunyuanVideoTokenizer`, `HiDreamTokenizer`, and `HyditTokenizer` are composite interfaces: their `tokenize_with_weights()` methods invoke component tokenizers and return the results under encoder-specific keys. For example, SD3 returns `l`, `g`, and `t5xxl`; Hunyuan Video returns `l` and `llama`. [comfy/sdxl_clip.py:24-33](), [comfy/text_encoders/sd3_clip.py:41-52](), [comfy/text_encoders/hunyuan_video.py:47-70](), [comfy/text_encoders/hidream.py:10-24](), [comfy/text_encoders/hydit.py:36-46]()

### Tokenizer-to-code map

**Natural language to tokenizer code entities**

```mermaid
flowchart LR
    Prompt["Natural language prompt"]
    SDXLTokenizer["SDXLTokenizer"]
    SD3Tokenizer["SD3Tokenizer"]
    HunyuanVideoTokenizer["HunyuanVideoTokenizer"]
    HiDreamTokenizer["HiDreamTokenizer"]
    HyditTokenizer["HyditTokenizer"]
    SDTokenizer["SDTokenizer"]
    SPieceTokenizer["SPieceTokenizer"]
    CLIPTokenizer["CLIPTokenizer"]
    T5TokenizerFast["T5TokenizerFast"]
    LlamaTokenizerFast["LlamaTokenizerFast"]
    BertTokenizer["BertTokenizer"]

    Prompt --> SDXLTokenizer
    Prompt --> SD3Tokenizer
    Prompt --> HunyuanVideoTokenizer
    Prompt --> HiDreamTokenizer
    Prompt --> HyditTokenizer

    SDXLTokenizer --> SDTokenizer
    SD3Tokenizer --> SDTokenizer
    HunyuanVideoTokenizer --> SDTokenizer
    HiDreamTokenizer --> SDTokenizer
    HyditTokenizer --> SDTokenizer

    SDTokenizer --> CLIPTokenizer
    SDTokenizer --> T5TokenizerFast
    SDTokenizer --> LlamaTokenizerFast
    SDTokenizer --> BertTokenizer
    SDTokenizer --> SPieceTokenizer
```

Sources: [comfy/sdxl_clip.py:19-33](), [comfy/text_encoders/sd3_clip.py:3-4,35-52](), [comfy/text_encoders/hunyuan_video.py:1-5,26-29,47-70](), [comfy/text_encoders/hidream.py:10-24](), [comfy/text_encoders/hydit.py:1-3,15-18,36-46](), [comfy/text_encoders/spiece_tokenizer.py:4-22]()

### Configuration and output conventions

| Tokenizer | Backend or component | Selected configuration and output |
|---|---|---|
| `SDXLClipGTokenizer` | `SDTokenizer` | Embedding size `1280`, embedding key `clip_g`, and `pad_with_end=False`. [comfy/sdxl_clip.py:19-22]() |
| `T5XXLTokenizer` | `T5TokenizerFast` | Embedding size `4096`, key `t5xxl`, no start token, no fixed maximum-length padding, and a configurable minimum and maximum length. [comfy/text_encoders/sd3_clip.py:35-39]() |
| `LLAMA3Tokenizer` | `LlamaTokenizerFast` | Embedding size `4096`, key `llama`, start token enabled, end token disabled, and configurable minimum length and padding token. [comfy/text_encoders/hunyuan_video.py:26-29]() |
| `HyditBertTokenizer` | `BertTokenizer` | Embedding size `1024`, key `chinese_roberta`, maximum length `512`, and minimum length `77`. [comfy/text_encoders/hydit.py:15-18]() |
| `MT5XLTokenizer` | `SPieceTokenizer` | Embedding size `2048`, key `mt5xl`, no start token, no fixed maximum-length padding, and minimum length `256`. [comfy/text_encoders/hydit.py:27-34]() |
| `PT5XlTokenizer` | `SPieceTokenizer` | Embedding size `2048`, key `pile_t5xl`, no start token, padding token `1`, and minimum length `256`. [comfy/text_encoders/aura_t5.py:11-18]() |
| `T5BaseTokenizer` | `T5TokenizerFast` | Embedding size `768`, key `t5base`, no start token, and minimum length `128`. [comfy/text_encoders/sa_t5.py:11-18]() |

Sources: [comfy/sdxl_clip.py:19-22](), [comfy/text_encoders/sd3_clip.py:35-39](), [comfy/text_encoders/hunyuan_video.py:26-29](), [comfy/text_encoders/hydit.py:15-34](), [comfy/text_encoders/aura_t5.py:11-18](), [comfy/text_encoders/sa_t5.py:11-18]()

---

## Text Preprocessing Pipeline

The visible interface-level data flow starts with a prompt string, invokes one or more `tokenize_with_weights()` methods, and produces token/weight sequences keyed for the relevant encoder. Composite tokenizers can apply model-specific formatting before dispatching text to a component tokenizer. The downstream encoder consumes these token/weight pairs through `encode_token_weights()`. The supplied excerpt does not include the body of `SDTokenizer.tokenize_with_weights()`, so its internal parsing, padding, and custom-embedding lookup steps cannot be detailed from these sources. [comfy/sdxl_clip.py:24-33,56-62](), [comfy/text_encoders/sd3_clip.py:41-55,102-106](), [comfy/text_encoders/hunyuan_video.py:47-70,103-107]()

**Prompt-to-encoder data flow**

```mermaid
flowchart LR
    Text["Prompt text"]
    Wrapper["Model-specific tokenizer"]
    Component["Component SDTokenizer"]
    Pairs["Token/weight pairs"]
    Encoder["encode_token_weights"]
    Conditioning["Encoder output and pooled output"]

    Text --> Wrapper
    Wrapper --> Component
    Component --> Pairs
    Pairs --> Encoder
    Encoder --> Conditioning
```

Sources: [comfy/sdxl_clip.py:24-33,56-62](), [comfy/text_encoders/sd3_clip.py:41-55,102-106](), [comfy/text_encoders/hunyuan_video.py:47-70,103-107]()

### Model-specific dispatch

- `SDXLTokenizer.tokenize_with_weights()` sends the same text to `clip_g` and `clip_l`, returning results under keys `g` and `l`. [comfy/sdxl_clip.py:24-33]()
- `SD3Tokenizer.tokenize_with_weights()` dispatches to `clip_g`, `clip_l`, and `t5xxl`, returning keys `g`, `l`, and `t5xxl`. [comfy/text_encoders/sd3_clip.py:41-52]()
- `HiDreamTokenizer.tokenize_with_weights()` dispatches to four tokenizers. It retains only the first T5 token sequence by assigning `[t5xxl[0]]` to the `t5xxl` output. [comfy/text_encoders/hidream.py:10-24]()
- `HyditTokenizer.tokenize_with_weights()` returns separate `hydit_clip` and `mt5xl` tokenizations. [comfy/text_encoders/hydit.py:36-46]()

Sources: [comfy/sdxl_clip.py:24-33](), [comfy/text_encoders/sd3_clip.py:41-52](), [comfy/text_encoders/hidream.py:10-24](), [comfy/text_encoders/hydit.py:36-46]()

---

## Token Weight System: Weighted Prompting

The provided implementation shows how token weights are applied during encoding. `ClipTokenWeightEncoder.encode_token_weights()` extracts token IDs from each token/weight sequence and records whether any weight differs from `1.0`. It calls `self.encode()` on the sequences; when weights are present, it also includes an empty-token sequence as a reference. [comfy/sd1_clip.py:27-45]()

For each weighted token position, the encoder interpolates between the encoded token representation and the corresponding empty-reference representation:

`(token_embedding - empty_embedding) * weight + empty_embedding`

When all weights equal `1.0`, this adjustment is skipped. Encoded sections are concatenated along the token dimension and moved to the intermediate device. If the underlying encode result includes an additional output dictionary, that dictionary is retained; an `attention_mask` is flattened and moved to the intermediate device. [comfy/sd1_clip.py:45-79]()

### Weight application flow

```mermaid
flowchart TD
    Pairs["token_weight_pairs"]
    Inspect["Extract token IDs and detect non-unit weights"]
    Empty["gen_empty_tokens"]
    Encode["self.encode token batches"]
    Reference["Select empty-reference output"]
    Adjust["Apply (token_embedding - empty_embedding) * weight + empty_embedding"]
    Join["Concatenate token sections"]
    Result["Return embeddings, pooled output, optional extras"]

    Pairs --> Inspect
    Inspect --> Empty
    Inspect --> Encode
    Empty --> Encode
    Encode --> Reference
    Reference --> Adjust
    Adjust --> Join
    Join --> Result
```

Sources: [comfy/sd1_clip.py:15-25,27-79]()

### Empty reference and pooled output

`gen_empty_tokens()` constructs the reference sequence from configured `start`, `end`, and `pad` special-token IDs. It appends available start and end tokens, then fills the remainder with the pad token. `encode_token_weights()` uses the first pooled output as the pooled result when one exists; when there are no token sections, it returns the final encoded sequence as the output. [comfy/sd1_clip.py:15-25,38-51,53-68]()

Sources: [comfy/sd1_clip.py:15-25,38-51,53-68]()

---

## Custom Embeddings System

The available tokenizer constructors pass an `embedding_directory` into `SDTokenizer`, establishing the configuration point through which model-specific tokenizers can receive an embedding directory. The shown `SDTokenizer` call sites also configure an `embedding_size` and `embedding_key`, for example `1280` and `clip_g` for `SDXLClipGTokenizer`, or `4096` and `t5xxl` for `T5XXLTokenizer`. [comfy/sdxl_clip.py:19-22](), [comfy/text_encoders/sd3_clip.py:35-39](), [comfy/text_encoders/hydit.py:27-32]()

The supplied source excerpt does not include the `SDTokenizer` implementation or its embedding-loading functions. Consequently, file formats, directory traversal, dimension validation, and the exact representation of an inserted embedding cannot be established from the available lines.

Sources: [comfy/sdxl_clip.py:19-22](), [comfy/text_encoders/sd3_clip.py:35-39](), [comfy/text_encoders/hydit.py:27-32]()

---

## Tokenizer Variants By Architecture

ComfyUI uses different tokenizer backends and model-specific wrappers according to the encoder family. The table below describes only the configurations visible in the provided code. [comfy/sdxl_clip.py:19-33](), [comfy/text_encoders/sd3_clip.py:35-52](), [comfy/text_encoders/hunyuan_video.py:26-29,47-70](), [comfy/text_encoders/hydit.py:15-46]()

| Model-specific tokenizer | Tokenizer backend or components | Notable behavior |
|---|---|---|
| `SDXLTokenizer` | `SDTokenizer` for CLIP-L and `SDXLClipGTokenizer` for CLIP-G | Returns separate `l` and `g` tokenizations. [comfy/sdxl_clip.py:19-33]() |
| `SD3Tokenizer` | CLIP-L, CLIP-G, and `T5XXLTokenizer` | Returns `l`, `g`, and `t5xxl` tokenizations. [comfy/text_encoders/sd3_clip.py:35-52]() |
| `HunyuanVideoTokenizer` | CLIP-L and `LLAMA3Tokenizer` | Formats text using a Llama-oriented template by default; supports an optional template override. [comfy/text_encoders/hunyuan_video.py:47-61]() |
| `HiDreamTokenizer` | CLIP-L, CLIP-G, T5-XXL, and Llama 3 | Uses fixed 128-token settings for T5 and Llama and keeps the first T5 sequence. [comfy/text_encoders/hidream.py:10-24]() |
| `HyditTokenizer` | `HyditBertTokenizer` and `MT5XLTokenizer` | Returns separate `hydit_clip` and `mt5xl` results. [comfy/text_encoders/hydit.py:15-18,27-46]() |
| `AuraT5Tokenizer` | `PT5XlTokenizer` using `SPieceTokenizer` | Wraps the tokenizer as an `SD1Tokenizer` with the name `pile_t5xl`. [comfy/text_encoders/aura_t5.py:11-18]() |
| `SAT5Tokenizer` | `T5BaseTokenizer` using `T5TokenizerFast` | Wraps the tokenizer as an `SD1Tokenizer` with the name `t5base`. [comfy/text_encoders/sa_t5.py:11-18]() |

Sources: [comfy/sdxl_clip.py:19-33](), [comfy/text_encoders/sd3_clip.py:35-52](), [comfy/text_encoders/hunyuan_video.py:26-29,47-70](), [comfy/text_encoders/hidream.py:10-24](), [comfy/text_encoders/hydit.py:15-46](), [comfy/text_encoders/aura_t5.py:11-18](), [comfy/text_encoders/sa_t5.py:11-18]()

---

## Multi-Encoder Tokenization and Integration

Composite tokenizers provide a single prompt-facing method while preserving separately keyed inputs for each text encoder. Corresponding model classes then retrieve those keys and call the relevant encoder’s `encode_token_weights()`. [comfy/sdxl_clip.py:24-33,56-62](), [comfy/text_encoders/sd3_clip.py:41-52,102-140](), [comfy/text_encoders/hunyuan_video.py:47-70,103-107](), [comfy/text_encoders/hidream.py:10-24,87-132]()

### Natural language to encoder code entities

```mermaid
flowchart LR
    Prompt["Prompt text"]

    SDXLTokenizer["SDXLTokenizer"]
    SDXLClipModel["SDXLClipModel"]
    ClipL["clip_l"]
    ClipG["clip_g"]

    SD3Tokenizer["SD3Tokenizer"]
    SD3ClipModel["SD3ClipModel"]
    T5XXLModel["T5XXLModel"]

    HunyuanTokenizer["HunyuanVideoTokenizer"]
    HunyuanModel["HunyuanVideoClipModel"]
    LlamaModel["LLAMAModel"]

    Prompt --> SDXLTokenizer
    SDXLTokenizer --> SDXLClipModel
    SDXLClipModel --> ClipL
    SDXLClipModel --> ClipG

    Prompt --> SD3Tokenizer
    SD3Tokenizer --> SD3ClipModel
    SD3ClipModel --> T5XXLModel

    Prompt --> HunyuanTokenizer
    HunyuanTokenizer --> HunyuanModel
    HunyuanModel --> LlamaModel
```

Sources: [comfy/sdxl_clip.py:24-33,41-62](), [comfy/text_encoders/sd3_clip.py:41-52,60-82,102-140](), [comfy/text_encoders/hunyuan_video.py:47-70,87-107]()

### Encoder-specific result handling

- `SDXLClipModel.encode_token_weights()` encodes the `g` and `l` token pairs independently, truncates both outputs to the shorter sequence length, concatenates their feature dimensions, and returns the CLIP-G pooled output. [comfy/sdxl_clip.py:56-62]()
- `SD3ClipModel.encode_token_weights()` encodes available CLIP-L and CLIP-G inputs, combines their token features, pads the combined feature dimension to `4096`, and may append T5-XXL token features along the sequence dimension. [comfy/text_encoders/sd3_clip.py:102-142]()
- `HunyuanVideoClipModel.encode_token_weights()` separately retrieves the `l` and `llama` token pairs and invokes the corresponding encoders. [comfy/text_encoders/hunyuan_video.py:103-107]()
- `HiDreamTEModel.encode_token_weights()` processes the `l`, `g`, `t5xxl`, and `llama` inputs. Its output includes `conditioning_llama3` in an extras dictionary. [comfy/text_encoders/hidream.py:87-132]()
- `HyditModel.encode_token_weights()` returns the HyDiT BERT output as the primary output and places the MT5 output and its attention mask in extras. [comfy/text_encoders/hydit.py:64-67]()

Sources: [comfy/sdxl_clip.py:56-62](), [comfy/text_encoders/sd3_clip.py:102-142](), [comfy/text_encoders/hunyuan_video.py:103-107](), [comfy/text_encoders/hidream.py:87-132](), [comfy/text_encoders/hydit.py:64-67]()

---

## Template Processors and LLM Integration

The supplied code shows template processing in `HunyuanVideoTokenizer`. It defines a default Llama-style system/user prompt template containing `{}` as the insertion point for the user’s text. `tokenize_with_weights()` uses that default unless a `llama_template` argument is supplied, formats the selected template with the prompt, and tokenizes the result using `LLAMA3Tokenizer`. [comfy/text_encoders/hunyuan_video.py:47-61]()

The same method also tokenizes the unformatted input with CLIP-L. Thus the CLIP and Llama components receive different text forms: CLIP-L receives `text`, while the Llama tokenizer receives the formatted `llama_text`. [comfy/text_encoders/hunyuan_video.py:53-61]()

### Template and image-token handling

`HunyuanVideoTokenizer` can accept `image_embeds` and `image_interleave`. After tokenizing the formatted Llama text, it scans token entries for token ID `128257`. When an image embedding is available for that position, it replaces the token entry with an embedding descriptor containing the tensor, the original type `"image"`, and the interleave setting. [comfy/text_encoders/hunyuan_video.py:53-70]()

`HunyuanVideo15Tokenizer` specializes the Hunyuan Image tokenizer with a video-description template and calls its parent tokenizer with `prevent_empty_text=True`. [comfy/text_encoders/hunyuan_video.py:79-85]()

**Template processing from prompt to Llama tokens**

```mermaid
flowchart LR
    Prompt["Prompt text"]
    TemplateChoice["llama_template argument or default llama_template"]
    Format["Format template with prompt"]
    LlamaTokenizer["LLAMA3Tokenizer.tokenize_with_weights"]
    Scan["Scan token ID 128257"]
    ImageData["Optional image_embeds entry"]
    Output["out llama token pairs"]

    Prompt --> TemplateChoice
    TemplateChoice --> Format
    Format --> LlamaTokenizer
    LlamaTokenizer --> Scan
    ImageData --> Scan
    Scan --> Output
```

Sources: [comfy/text_encoders/hunyuan_video.py:47-70]()

---

## Tokenizer Variants: SentencePiece, BPE, WordPiece

The supplied code identifies several tokenizer backends by their implementation classes. It does not provide enough detail to establish every backend’s underlying segmentation algorithm, so the table distinguishes what is directly shown from algorithm-level terminology. [comfy/text_encoders/spiece_tokenizer.py:4-59](), [comfy/text_encoders/hydit.py:1-3,15-18](), [comfy/text_encoders/sd3_clip.py:1-4,35-39](), [comfy/text_encoders/hunyuan_video.py:1-5,26-29]()

| Variant or backend | Code entity | Evidence from implementation |
|---|---|---|
| SentencePiece | `SPieceTokenizer` | Wraps the `sentencepiece` package, accepts a model file path or serialized model bytes, exposes vocabulary and encode/decode methods, and can serialize the model. [comfy/text_encoders/spiece_tokenizer.py:4-59]() |
| CLIP tokenizer backend | `CLIPTokenizer` | Imported by `comfy/sd1_clip.py`; model-specific tokenizers use `SDTokenizer`. The provided excerpt does not show the tokenizer invocation or its segmentation algorithm. [comfy/sd1_clip.py:1-3]() |
| T5 tokenizer backend | `T5TokenizerFast` | Used by `T5XXLTokenizer` and `T5BaseTokenizer`; the supplied code establishes the backend class, not its segmentation details. [comfy/text_encoders/sd3_clip.py:3,35-39](), [comfy/text_encoders/sa_t5.py:1-2,11-14]() |
| Llama tokenizer backend | `LlamaTokenizerFast` | Used by `LLAMA3Tokenizer`; its configuration specifies special-token and sequence-length behavior. [comfy/text_encoders/hunyuan_video.py:5,26-29]() |
| BERT tokenizer backend | `BertTokenizer` | Used by `HyditBertTokenizer`; the supplied code does not document its segmentation internals. [comfy/text_encoders/hydit.py:1-3,15-18]() |

`SPieceTokenizer` supports explicit special-token strings. When configured with `special_tokens`, it builds a matching pattern, splits the input around matching strings, maps those strings to their configured IDs, and encodes intervening text with BOS/EOS disabled. Otherwise, it encodes the complete string using the configured SentencePiece processor. [comfy/text_encoders/spiece_tokenizer.py:30-48]()

Sources: [comfy/text_encoders/spiece_tokenizer.py:4-59](), [comfy/sd1_clip.py:1-3](), [comfy/text_encoders/sd3_clip.py:3,35-39](), [comfy/text_encoders/hunyuan_video.py:5,26-29](), [comfy/text_encoders/hydit.py:1-3,15-18](), [comfy/text_encoders/sa_t5.py:1-2,11-14]()

---

## Summary

The shown tokenization architecture has three principal layers:

1. **Model-specific tokenizer wrappers** dispatch a prompt to one or more configured tokenizer instances and return results under encoder-specific keys. [comfy/sdxl_clip.py:24-33](), [comfy/text_encoders/sd3_clip.py:41-52]()
2. **Tokenizer backends** include `CLIPTokenizer`, `T5TokenizerFast`, `LlamaTokenizerFast`, `BertTokenizer`, and the local `SPieceTokenizer` wrapper. [comfy/sd1_clip.py:1-3](), [comfy/text_encoders/sd3_clip.py:3,35-39](), [comfy/text_encoders/hunyuan_video.py:5,26-29](), [comfy/text_encoders/hydit.py:1-3,15-18](), [comfy/text_encoders/spiece_tokenizer.py:4-22]()
3. **Token-weight encoding** applies non-unit weights relative to an empty-reference encoding and returns concatenated token features with pooled output and optional extra data. [comfy/sd1_clip.py:27-79]()

Template processing is visible in the Hunyuan Video tokenizer, while the exact internal implementation of `SDTokenizer` prompt parsing and custom-embedding loading is outside the supplied source excerpt. [comfy/text_encoders/hunyuan_video.py:47-70](), [comfy/sd1_clip.py:27-79]()

Sources: [comfy/sd1_clip.py:1-3,27-79](), [comfy/sdxl_clip.py:24-33](), [comfy/text_encoders/sd3_clip.py:3,35-52](), [comfy/text_encoders/hunyuan_video.py:5,26-29,47-70](), [comfy/text_encoders/hydit.py:1-3,15-18](), [comfy/text_encoders/spiece_tokenizer.py:4-48]()

---

# Page: Multi-Encoder Integration

# Multi-Encoder Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/audio_encoders/audio_encoders.py](comfy/audio_encoders/audio_encoders.py)
- [comfy/audio_encoders/wav2vec2.py](comfy/audio_encoders/wav2vec2.py)
- [comfy/clip_model.py](comfy/clip_model.py)
- [comfy/clip_vision.py](comfy/clip_vision.py)
- [comfy/clip_vision_siglip2_base_naflex.json](comfy/clip_vision_siglip2_base_naflex.json)
- [comfy/ldm/hydit/controlnet.py](comfy/ldm/hydit/controlnet.py)
- [comfy/ldm/hydit/models.py](comfy/ldm/hydit/models.py)
- [comfy/ldm/joyimage/model.py](comfy/ldm/joyimage/model.py)
- [comfy/ldm/pixeldit/model.py](comfy/ldm/pixeldit/model.py)
- [comfy/ldm/pixeldit/modules.py](comfy/ldm/pixeldit/modules.py)
- [comfy/ldm/pixeldit/pid.py](comfy/ldm/pixeldit/pid.py)
- [comfy/text_encoders/bert.py](comfy/text_encoders/bert.py)
- [comfy/text_encoders/flux.py](comfy/text_encoders/flux.py)
- [comfy/text_encoders/gemma4.py](comfy/text_encoders/gemma4.py)
- [comfy/text_encoders/jina_clip_2.py](comfy/text_encoders/jina_clip_2.py)
- [comfy/text_encoders/lt.py](comfy/text_encoders/lt.py)
- [comfy/text_encoders/lumina2.py](comfy/text_encoders/lumina2.py)
- [comfy/text_encoders/newbie.py](comfy/text_encoders/newbie.py)
- [comfy/text_encoders/pixeldit.py](comfy/text_encoders/pixeldit.py)
- [comfy/text_encoders/qwen35.py](comfy/text_encoders/qwen35.py)
- [comfy/text_encoders/qwen3vl.py](comfy/text_encoders/qwen3vl.py)
- [comfy/text_encoders/qwen_vl.py](comfy/text_encoders/qwen_vl.py)
- [comfy/text_encoders/t5.py](comfy/text_encoders/t5.py)
- [comfy/text_encoders/z_image.py](comfy/text_encoders/z_image.py)
- [comfy_extras/nodes_audio_encoder.py](comfy_extras/nodes_audio_encoder.py)
- [comfy_extras/nodes_joyimage.py](comfy_extras/nodes_joyimage.py)
- [comfy_extras/nodes_textgen.py](comfy_extras/nodes_textgen.py)
- [tests-unit/comfy_test/model_detection_test.py](tests-unit/comfy_test/model_detection_test.py)
- [tests-unit/comfy_test/qwen35_decode_test.py](tests-unit/comfy_test/qwen35_decode_test.py)
- [tests-unit/comfy_test/qwen_vl_image_channels_test.py](tests-unit/comfy_test/qwen_vl_image_channels_test.py)

</details>



## Purpose and scope

This page describes how ComfyUI combines text and vision encoders, with emphasis on the visible implementations for CLIP Vision, DINOv2/DINOv3, Flux’s CLIP-L plus T5-XXL text path, the `TextGenerate` node, and Qwen3-VL image conditioning. [comfy/clip_vision.py:24-86](), [comfy/text_encoders/flux.py:18-64](), [comfy/text_encoders/qwen3vl.py:39-113](), [comfy_extras/nodes_textgen.py:4-93]()

**Sources:** [comfy/clip_vision.py:24-86](), [comfy/text_encoders/flux.py:18-64](), [comfy/text_encoders/qwen3vl.py:39-113](), [comfy_extras/nodes_textgen.py:4-93]()

---

## Overview

ComfyUI’s multi-encoder integration is model-specific: a composite wrapper can dispatch text tokens to multiple encoders and select or return their outputs according to that model’s expected conditioning format. For example, `FluxTokenizer` tokenizes the same text with CLIP-L and T5-XXL tokenizers, while `FluxClipModel.encode_token_weights()` encodes both branches and returns the T5 sequence output with the CLIP-L pooled output. [comfy/text_encoders/flux.py:18-27](), [comfy/text_encoders/flux.py:36-58]()

Vision integration uses different paths. `ClipVisionModel` selects an image model from `IMAGE_ENCODERS`, preprocesses the image, runs the model, and returns a structured `Output`; Qwen3-VL instead preprocesses image patches as part of a text-generation model’s multimodal token stream. [comfy/clip_vision.py:24-30](), [comfy/clip_vision.py:32-86](), [comfy/text_encoders/qwen3vl.py:62-113]()

The code shown supports these distinctions:

| Integration path | Code entities | Output or role |
|---|---|---|
| Flux dual text encoder | `FluxTokenizer`, `FluxClipModel` | Tokenizes for CLIP-L and T5-XXL; returns T5 sequence output and CLIP-L pooled output. [comfy/text_encoders/flux.py:18-27](), [comfy/text_encoders/flux.py:36-58]() |
| Standalone image encoder | `IMAGE_ENCODERS`, `ClipVisionModel.encode_image()` | Returns image features including hidden states and image embeddings. [comfy/clip_vision.py:24-30](), [comfy/clip_vision.py:66-86]() |
| Multimodal text generation | `TextGenerate.execute()` | Tokenizes optional text, image, video, and audio inputs, then calls `clip.generate()`. [comfy_extras/nodes_textgen.py:33-56](), [comfy_extras/nodes_textgen.py:68-93]() |
| Qwen3-VL image path | `Qwen3VLVisionModel`, `build_image_inputs()` | Creates image features and image-position metadata for the language model. [comfy/text_encoders/qwen3vl.py:39-48](), [comfy/text_encoders/qwen3vl.py:70-113]() |

**Sources:** [comfy/text_encoders/flux.py:18-64](), [comfy/clip_vision.py:24-86](), [comfy/text_encoders/qwen3vl.py:39-113](), [comfy_extras/nodes_textgen.py:33-93]()

---

## Text Encoder Orchestration

### Flux: CLIP-L and T5-XXL

`FluxTokenizer` owns `clip_l` and `t5xxl` tokenizer instances. Its `tokenize_with_weights()` method invokes both and returns a dictionary with `"l"` and `"t5xxl"` entries. `FluxClipModel` similarly owns a CLIP-L model and a T5-XXL model; its `encode_token_weights()` method sends each dictionary entry to the corresponding encoder, then returns `t5_out` and `l_pooled`. [comfy/text_encoders/flux.py:18-27](), [comfy/text_encoders/flux.py:36-58]()

This is an asymmetric output contract: although both text encoders run, the returned sequence output is the T5 result and the returned pooled output is from CLIP-L. The T5 pooled result is computed but is not included in the returned pair. [comfy/text_encoders/flux.py:52-58]()

`load_sd()` routes a state dictionary to CLIP-L if it contains `text_model.encoder.layers.1.mlp.fc1.weight`; otherwise it routes the dictionary to T5-XXL. [comfy/text_encoders/flux.py:60-64]()

**Sources:** [comfy/text_encoders/flux.py:18-27](), [comfy/text_encoders/flux.py:36-64]()

### Diagram: Flux tokenizer and encoder flow

```mermaid
flowchart LR
    Prompt["prompt"]
    Tokenizer["FluxTokenizer"]
    CLIPTokenizer["clip_l"]
    T5Tokenizer["t5xxl"]
    TokenDict["token_weight_pairs"]
    FluxModel["FluxClipModel"]
    CLIPEncoder["self.clip_l.encode_token_weights"]
    T5Encoder["self.t5xxl.encode_token_weights"]
    Sequence["t5_out"]
    Pooled["l_pooled"]

    Prompt --> Tokenizer
    Tokenizer --> CLIPTokenizer
    Tokenizer --> T5Tokenizer
    CLIPTokenizer --> TokenDict
    T5Tokenizer --> TokenDict
    TokenDict --> FluxModel
    FluxModel --> CLIPEncoder
    FluxModel --> T5Encoder
    CLIPEncoder --> Pooled
    T5Encoder --> Sequence
```

**Sources:** [comfy/text_encoders/flux.py:18-27](), [comfy/text_encoders/flux.py:36-58]()

---

## Vision Encoder Integration

### CLIP Vision, SigLIP, and DINO

`IMAGE_ENCODERS` maps model-type strings to their implementation classes: CLIP Vision, SigLIP, and SigLIP2 use `CLIPVisionModelProjection`; `"dinov2"` maps to `Dinov2Model`; and `"dinov3"` maps to `DINOv3ViTModel`. `ClipVisionModel` reads configuration, selects the mapped class, obtains text-encoder device and dtype settings, constructs the model, and wraps it in `CoreModelPatcher`. [comfy/clip_vision.py:24-58]()

`encode_image()` loads the patcher onto the GPU, applies `siglip2_preprocess()` for SigLIP2 or `clip_preprocess()` for other listed model types, and calls the model with an intermediate-output selection. It places the main hidden state, image embedding, and penultimate hidden state on the intermediate device; it also returns image sizes and, when configured, all hidden states. [comfy/clip_vision.py:66-86]()

The standard preprocessing path removes channels beyond RGB, changes the image layout, resizes and optionally center-crops to the configured size, then applies configured mean and standard-deviation normalization. SigLIP2’s flexible-resolution path calculates a patch-aligned resolution subject to a maximum patch count before resizing and normalizing. [comfy/clip_model.py:6-23](), [comfy/clip_model.py:25-56]()

For SigLIP, `ClipVisionModel` enables `return_all_hidden_states`; SigLIP2 uses the special preprocessing branch but does not receive that flag from the shown constructor logic. [comfy/clip_vision.py:43-49](), [comfy/clip_vision.py:68-83]()

**Sources:** [comfy/clip_vision.py:24-86](), [comfy/clip_model.py:6-56]()

### Diagram: Standalone vision encoder flow

```mermaid
flowchart LR
    Image["image"]
    Wrapper["ClipVisionModel.encode_image"]
    TypeCheck{"model_type"}
    CLIPPrep["clip_preprocess"]
    Siglip2Prep["siglip2_preprocess"]
    Model["self.model"]
    Output["Output"]
    Hidden["last_hidden_state"]
    Embeds["image_embeds"]
    Penultimate["penultimate_hidden_states"]
    AllStates["all_hidden_states"]

    Image --> Wrapper
    Wrapper --> TypeCheck
    TypeCheck -->|"siglip2_vision_model"| Siglip2Prep
    TypeCheck -->|"other listed types"| CLIPPrep
    Siglip2Prep --> Model
    CLIPPrep --> Model
    Model --> Output
    Output --> Hidden
    Output --> Embeds
    Output --> Penultimate
    Output --> AllStates
```

**Sources:** [comfy/clip_vision.py:24-30](), [comfy/clip_vision.py:66-86](), [comfy/clip_model.py:6-56]()

---

## Qwen3-VL Multimodal Image Conditioning

Qwen3-VL uses a vision encoder integrated with its language model. `Qwen3VLVisionModel` subclasses `Qwen35VisionModel` and adds a list of `Qwen3VLDeepstackMerger` modules at configured visual-layer indexes. Each merger normalizes spatially merged features, applies two linear layers with GELU between them, and projects to the configured output hidden size. [comfy/text_encoders/qwen3vl.py:25-48]()

When `preprocess_embed()` receives an image embed, it calls `process_qwen2vl_images()` with patch size 16 and mean and standard deviation values of 0.5. It sends the resulting image tensor and grid to the vision model and returns merged image features plus grid and deepstack metadata. [comfy/text_encoders/qwen3vl.py:62-68]()

`build_image_inputs()` finds image entries in `embeds_info`, sorts them by token index, and returns no image-specific metadata if there are no images. Otherwise it creates MRoPE position IDs, marks image-token spans in `visual_pos_masks`, and combines the per-image deepstack tensors at corresponding layers. [comfy/text_encoders/qwen3vl.py:70-92]()

In `forward()`, if embeddings are present and explicit position IDs were not supplied, the model builds the image inputs. It then passes the embeddings, position IDs, visual-position mask, and deepstack embeddings to the underlying language model. This is the integration point where visual features and text sequence processing meet. [comfy/text_encoders/qwen3vl.py:94-113]()

The shown implementation establishes the image-feature and language-model conditioning path; it does not by itself define a separate image-edit node or describe the complete downstream image-generation workflow. [comfy/text_encoders/qwen3vl.py:62-113]()

**Sources:** [comfy/text_encoders/qwen3vl.py:25-48](), [comfy/text_encoders/qwen3vl.py:62-113]()

### Diagram: Qwen3-VL image features into language-model inputs

```mermaid
flowchart LR
    ImageEmbed["embed[type=image]"]
    Preprocess["Qwen3VL.preprocess_embed"]
    ImageProcessor["process_qwen2vl_images"]
    Vision["Qwen3VLVisionModel"]
    Merged["merged"]
    Deepstack["deepstack"]
    Info["embeds_info"]
    Builder["Qwen3VL.build_image_inputs"]
    MRoPE["qwen2vl_mrope_position_ids"]
    Mask["visual_pos_masks"]
    DeepstackList["deepstack_embeds"]
    Forward["Qwen3VL.forward"]
    LanguageModel["self.model"]

    ImageEmbed --> Preprocess
    Preprocess --> ImageProcessor
    ImageProcessor --> Vision
    Vision --> Merged
    Vision --> Deepstack
    Merged --> Info
    Deepstack --> Info
    Info --> Builder
    Builder --> MRoPE
    Builder --> Mask
    Builder --> DeepstackList
    MRoPE --> Forward
    Mask --> Forward
    DeepstackList --> Forward
    Forward --> LanguageModel
```

**Sources:** [comfy/text_encoders/qwen3vl.py:39-48](), [comfy/text_encoders/qwen3vl.py:62-113]()

---

## TextGenerate LLM Node

`TextGenerate` is a V3 node with a `Clip` input, prompt, optional image, video, and audio inputs, generation length, sampling-mode options, thinking/template controls, MTP selection, and optional system prompt. Its outputs are generated text and a separate thinking string. [comfy_extras/nodes_textgen.py:4-49]()

`execute()` converts `"off"` and `"auto"` MTP values to booleans, then calls `clip.tokenize()` with the prompt and multimodal inputs. The default template is disabled when `use_default_template` is false; the system prompt is passed only when the default template is enabled. [comfy_extras/nodes_textgen.py:51-57]()

The node derives sampling parameters from the dynamic-combo dictionary, with sampling enabled only when `sampling_mode` is `"on"`, and passes the resulting values to `clip.generate()`. It decodes the generated IDs and partitions the decoded text at `</think>` to return the user-facing text separately from reasoning content. [comfy_extras/nodes_textgen.py:58-93]()

The node delegates model-specific multimodal tokenization, generation, and decoding to the supplied `clip` object. For example, Qwen3-VL’s `generate()` converts token tuples to IDs, processes tokens into embeddings and metadata, builds image inputs, and invokes the transformer’s generation path. [comfy_extras/nodes_textgen.py:56-82](), [comfy/text_encoders/qwen3vl.py:130-136]()

**Sources:** [comfy_extras/nodes_textgen.py:4-93](), [comfy/text_encoders/qwen3vl.py:130-136]()

### Diagram: TextGenerate node call path

```mermaid
flowchart LR
    Inputs["TextGenerate inputs"]
    Execute["TextGenerate.execute"]
    Tokenize["clip.tokenize"]
    Tokens["tokens"]
    Sampling["sampling_mode values"]
    Generate["clip.generate"]
    IDs["generated_ids"]
    Decode["clip.decode"]
    Split["partition at </think>"]
    Outputs["NodeOutput text and thinking"]

    Inputs --> Execute
    Execute --> Tokenize
    Tokenize --> Tokens
    Tokens --> Generate
    Sampling --> Generate
    Generate --> IDs
    IDs --> Decode
    Decode --> Split
    Split --> Outputs
```

**Sources:** [comfy_extras/nodes_textgen.py:27-49](), [comfy_extras/nodes_textgen.py:51-93]()

---

## Natural Language Space to Code Entity Space

The following diagrams map user-facing concepts—paired text encoders, image-feature extraction, and multimodal generation—to the code entities implementing them.

### Diagram: Text encoder concepts mapped to code

```mermaid
flowchart LR
    Prompt["one prompt"]
    DualTokenization["dual tokenization"]
    FluxTokenizer["FluxTokenizer"]
    CLIPBranch["clip_l"]
    T5Branch["t5xxl"]
    CompositeEncoding["composite encoding"]
    FluxClipModel["FluxClipModel"]
    CLIPEncode["encode_token_weights"]
    T5Encode["encode_token_weights"]
    ModelConditioning["model conditioning"]
    T5Output["t5_out"]
    CLIPPooled["l_pooled"]

    Prompt --> DualTokenization
    DualTokenization --> FluxTokenizer
    FluxTokenizer --> CLIPBranch
    FluxTokenizer --> T5Branch
    CLIPBranch --> CompositeEncoding
    T5Branch --> CompositeEncoding
    CompositeEncoding --> FluxClipModel
    FluxClipModel --> CLIPEncode
    FluxClipModel --> T5Encode
    CLIPEncode --> CLIPPooled
    T5Encode --> T5Output
    CLIPPooled --> ModelConditioning
    T5Output --> ModelConditioning
```

**Sources:** [comfy/text_encoders/flux.py:18-27](), [comfy/text_encoders/flux.py:36-58]()

### Diagram: Vision concepts mapped to code

```mermaid
flowchart LR
    UserImage["input image"]
    VisionFeatureExtraction["vision feature extraction"]
    ClipVisionModel["ClipVisionModel"]
    EncoderRegistry["IMAGE_ENCODERS"]
    ClipPreprocess["clip_preprocess"]
    Siglip2Preprocess["siglip2_preprocess"]
    VisionForward["self.model"]
    Output["Output"]
    HiddenState["last_hidden_state"]
    ImageEmbeds["image_embeds"]
    QwenImagePath["Qwen3-VL image conditioning"]
    PreprocessEmbed["preprocess_embed"]
    BuildInputs["build_image_inputs"]
    QwenForward["Qwen3VL.forward"]

    UserImage --> VisionFeatureExtraction
    VisionFeatureExtraction --> ClipVisionModel
    EncoderRegistry --> ClipVisionModel
    ClipVisionModel --> ClipPreprocess
    ClipVisionModel --> Siglip2Preprocess
    ClipPreprocess --> VisionForward
    Siglip2Preprocess --> VisionForward
    VisionForward --> Output
    Output --> HiddenState
    Output --> ImageEmbeds
    UserImage --> QwenImagePath
    QwenImagePath --> PreprocessEmbed
    PreprocessEmbed --> BuildInputs
    BuildInputs --> QwenForward
```

**Sources:** [comfy/clip_vision.py:24-86](), [comfy/text_encoders/qwen3vl.py:62-113]()

---

## Implementation Notes and Boundaries

- `ClipVisionModel` supports the model types explicitly present in `IMAGE_ENCODERS`; the shown mapping includes CLIP Vision, SigLIP, SigLIP2, DINOv2, and DINOv3. [comfy/clip_vision.py:24-30]()
- Flux’s wrapper demonstrates that “multiple encoders” does not necessarily mean concatenating every encoder output: its returned sequence and pooled outputs are selected from different branches. [comfy/text_encoders/flux.py:52-58]()
- Qwen3-VL integrates visual representations into the language-model input path using image metadata, MRoPE position IDs, visual-position masks, and deepstack features. [comfy/text_encoders/qwen3vl.py:70-113]()
- `TextGenerate` exposes image, video, and audio inputs at the node schema and forwards them to `clip.tokenize()`; the actual modality-specific processing depends on the selected encoder implementation. [comfy_extras/nodes_textgen.py:27-43](), [comfy_extras/nodes_textgen.py:51-57]()

**Sources:** [comfy/clip_vision.py:24-30](), [comfy/text_encoders/flux.py:52-58](), [comfy/text_encoders/qwen3vl.py:70-113](), [comfy_extras/nodes_textgen.py:27-57]()

---

# Page: Cloud API Nodes

# Cloud API Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy_api_nodes/apis/__init__.py](comfy_api_nodes/apis/__init__.py)
- [comfy_api_nodes/apis/gemini.py](comfy_api_nodes/apis/gemini.py)
- [comfy_api_nodes/apis/ideogram.py](comfy_api_nodes/apis/ideogram.py)
- [comfy_api_nodes/apis/kling.py](comfy_api_nodes/apis/kling.py)
- [comfy_api_nodes/apis/luma.py](comfy_api_nodes/apis/luma.py)
- [comfy_api_nodes/apis/openai.py](comfy_api_nodes/apis/openai.py)
- [comfy_api_nodes/apis/recraft.py](comfy_api_nodes/apis/recraft.py)
- [comfy_api_nodes/nodes_gemini.py](comfy_api_nodes/nodes_gemini.py)
- [comfy_api_nodes/nodes_ideogram.py](comfy_api_nodes/nodes_ideogram.py)
- [comfy_api_nodes/nodes_kling.py](comfy_api_nodes/nodes_kling.py)
- [comfy_api_nodes/nodes_openai.py](comfy_api_nodes/nodes_openai.py)
- [comfy_api_nodes/nodes_recraft.py](comfy_api_nodes/nodes_recraft.py)

</details>



## Purpose and scope

`comfy_api_nodes` contains built-in nodes that connect ComfyUI workflows to external AI services. This parent page summarizes the provider areas and shared integration patterns; provider-specific behavior is covered in the child pages. The supplied code shows integrations using the V3 node API, provider request/response models, proxy endpoints, and shared helpers for operations such as polling and media transfer. [comfy_api_nodes/nodes_gemini.py:16-62](), [comfy_api_nodes/nodes_kling.py:13-79]()

Sources: [comfy_api_nodes/nodes_gemini.py:16-62](), [comfy_api_nodes/nodes_kling.py:13-79]()

---

## Architecture overview

Provider node modules connect ComfyUI node inputs to provider-specific API models and endpoints. For example, the Kling integration declares proxy route paths and imports request and response types, while Gemini imports `IO`, `ComfyExtension`, and shared helpers such as `sync_op`, `poll_op`, and media upload/download functions. The OpenAI and Ideogram modules similarly pair node definitions with provider request and response types. [comfy_api_nodes/nodes_kling.py:13-79](), [comfy_api_nodes/nodes_kling.py:106-110](), [comfy_api_nodes/nodes_gemini.py:16-62](), [comfy_api_nodes/nodes_openai.py:13-38](), [comfy_api_nodes/nodes_ideogram.py:10-33]()

The details vary by service: some operations are expressed as request/response models, and some use asynchronous polling. The shared utility names indicate common support for these patterns, but this overview does not prescribe a single provider-independent request lifecycle. [comfy_api_nodes/nodes_gemini.py:43-62](), [comfy_api_nodes/nodes_kling.py:60-79](), [comfy_api_nodes/nodes_openai.py:28-38]()

Sources: [comfy_api_nodes/nodes_kling.py:13-79](), [comfy_api_nodes/nodes_kling.py:106-110](), [comfy_api_nodes/nodes_gemini.py:16-62](), [comfy_api_nodes/nodes_openai.py:13-38](), [comfy_api_nodes/nodes_ideogram.py:10-33]()

### Provider request path

This diagram maps user-facing provider integrations to code entities visible in the supplied files.

```mermaid
graph LR
    User["Workflow inputs"]
    Kling["Kling API Nodes"]
    KlingPath["PATH_TEXT_TO_VIDEO"]
    Gemini["Gemini multimodal API nodes"]
    GeminiEndpoint["GEMINI_BASE_ENDPOINT"]
    OpenAI["OpenAI image and response nodes"]
    OpenAIEndpoint["RESPONSES_ENDPOINT"]
    User --> Kling
    Kling --> KlingPath
    User --> Gemini
    Gemini --> GeminiEndpoint
    User --> OpenAI
    OpenAI --> OpenAIEndpoint
```

Sources: [comfy_api_nodes/nodes_kling.py:1-4](), [comfy_api_nodes/nodes_kling.py:106-110](), [comfy_api_nodes/nodes_gemini.py:1-4](), [comfy_api_nodes/nodes_gemini.py:64-69](), [comfy_api_nodes/nodes_openai.py:40-41]()

### Inputs, provider models, and shared helpers

Provider-specific API models describe request and response shapes. Node modules import these models alongside shared utilities; for example, Gemini includes upload, conversion, polling, and download helpers, while OpenAI imports response and image-generation types plus polling and conversion helpers. [comfy_api_nodes/nodes_gemini.py:18-62](), [comfy_api_nodes/nodes_openai.py:14-38]()

```mermaid
graph LR
    Workflow["ComfyUI workflow"]
    Node["IO.ComfyNode"]
    Models["Provider request and response models"]
    Helpers["comfy_api_nodes.util helpers"]
    ProxyRoute["Provider proxy endpoint"]
    Result["Workflow output"]
    Workflow --> Node
    Node --> Models
    Node --> Helpers
    Models --> ProxyRoute
    ProxyRoute --> Helpers
    Helpers --> Result
```

Sources: [comfy_api_nodes/nodes_gemini.py:16-62](), [comfy_api_nodes/nodes_kling.py:13-79](), [comfy_api_nodes/nodes_openai.py:13-38]()

---

## Core functionality areas

### 1. Image and video generation providers

The image and video provider group includes integrations for services such as Kling, OpenAI, Recraft, Ideogram, and Gemini, alongside the additional providers listed in the child-page scope. The supplied examples show differing capabilities: Kling declares video-generation endpoints, OpenAI defines image-generation and response-related types, Ideogram includes image generation and editing node schemas, and Gemini supports multimodal request models. [comfy_api_nodes/nodes_kling.py:106-110](), [comfy_api_nodes/nodes_openai.py:14-26](), [comfy_api_nodes/nodes_ideogram.py:206-236](), [comfy_api_nodes/nodes_gemini.py:18-42]()

These integrations may accept prompts and media inputs and return media or other model responses. For example, Gemini’s helpers include image, video, and audio upload and conversion functions; Kling imports image, video, and audio helpers. Provider details and supported node variants belong on the child page. [comfy_api_nodes/nodes_gemini.py:43-62](), [comfy_api_nodes/nodes_kling.py:60-79]()

For details, see [Image and Video Generation Providers](#10.1).

Sources: [comfy_api_nodes/nodes_kling.py:60-79](), [comfy_api_nodes/nodes_kling.py:106-110](), [comfy_api_nodes/nodes_openai.py:14-26](), [comfy_api_nodes/nodes_ideogram.py:206-236](), [comfy_api_nodes/nodes_gemini.py:18-62]()

### 2. 3D generation and specialized providers

The second child page covers integrations for Hunyuan3D, Meshy, Rodin, Tripo, and Topaz video upscaling, including their specialized outputs and workflows. Those provider implementations are outside the supplied file excerpts, so this parent page does not describe their node classes, data formats, or execution behavior.

For details, see [3D Generation and Specialized Providers](#10.2).

Sources: [comfy_api_nodes/nodes_gemini.py:1-4]()

---

## Provider entities at a glance

The diagram associates provider names with concrete node classes, endpoint constants, and request model names present in the supplied files.

```mermaid
graph LR
    KlingName["Kling"]
    KlingClass["Kling API Nodes"]
    KlingRoute["PATH_IMAGE_TO_VIDEO"]
    GeminiName["Gemini"]
    GeminiClass["nodes_gemini.py"]
    GeminiRoute["GEMINI_INTERACTIONS_ENDPOINT"]
    OpenAIName["OpenAI"]
    OpenAIClass["OpenAIGPTImage1"]
    OpenAIRoute["RESPONSES_ENDPOINT"]
    IdeogramName["Ideogram"]
    IdeogramClass["IdeogramV3"]
    IdeogramRoute["IDEOGRAM_45_GENERATE_PATH"]
    KlingName --> KlingClass --> KlingRoute
    GeminiName --> GeminiClass --> GeminiRoute
    OpenAIName --> OpenAIClass --> OpenAIRoute
    IdeogramName --> IdeogramClass --> IdeogramRoute
```

Sources: [comfy_api_nodes/nodes_kling.py:106-110](), [comfy_api_nodes/nodes_gemini.py:64-65](), [comfy_api_nodes/nodes_openai.py:40-41](), [comfy_api_nodes/nodes_openai.py:141-150](), [comfy_api_nodes/nodes_ideogram.py:128-130](), [comfy_api_nodes/nodes_ideogram.py:206-215]()

---

## Shared code entities

| Area | Example code entities | Role in the integration |
|---|---|---|
| Node API | `IO`, `ComfyExtension`, `Input` | Imported by provider node modules for node definitions. [comfy_api_nodes/nodes_gemini.py:16-17](), [comfy_api_nodes/nodes_kling.py:13-13]() |
| API models | `GeminiGenerateContentRequest`, `OpenAIImageGenerationRequest`, `IdeogramV3Request` | Provider-specific request and response types. [comfy_api_nodes/nodes_gemini.py:18-42](), [comfy_api_nodes/nodes_openai.py:14-27](), [comfy_api_nodes/nodes_ideogram.py:10-21]() |
| Operation helpers | `sync_op`, `poll_op` | Imported for request and polling workflows. [comfy_api_nodes/nodes_gemini.py:43-62](), [comfy_api_nodes/nodes_kling.py:60-79]() |
| Media helpers | `upload_image_to_comfyapi`, `download_url_to_image_tensor`, `download_url_to_video_output` | Imported by provider modules for media transfer and conversion. [comfy_api_nodes/nodes_gemini.py:43-62](), [comfy_api_nodes/nodes_kling.py:60-79]() |
| Endpoint declarations | `GEMINI_BASE_ENDPOINT`, `PATH_TEXT_TO_VIDEO`, `RESPONSES_ENDPOINT` | Provider proxy route constants declared in node modules. [comfy_api_nodes/nodes_gemini.py:64-65](), [comfy_api_nodes/nodes_kling.py:106-110](), [comfy_api_nodes/nodes_openai.py:40-41]() |

Sources: [comfy_api_nodes/nodes_gemini.py:16-65](), [comfy_api_nodes/nodes_kling.py:13-79](), [comfy_api_nodes/nodes_kling.py:106-110](), [comfy_api_nodes/nodes_openai.py:13-41](), [comfy_api_nodes/nodes_ideogram.py:10-21]()

---

## Child pages

- **[Image and Video Generation Providers](#10.1)** — Provider-specific documentation for image, video, audio, and multimodal integrations, including Kling, OpenAI, Recraft, Ideogram, Gemini, and the other providers in scope.
- **[3D Generation and Specialized Providers](#10.2)** — Documentation for Hunyuan3D, Meshy, Rodin, Tripo, Topaz video upscaling, and related specialized workflows.

Sources: [comfy_api_nodes/nodes_kling.py:1-4](), [comfy_api_nodes/nodes_openai.py:14-26](), [comfy_api_nodes/nodes_recraft.py:12-42](), [comfy_api_nodes/nodes_ideogram.py:10-21](), [comfy_api_nodes/nodes_gemini.py:18-42]()

---

# Page: Image and Video Generation Providers

# Image and Video Generation Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy_api_nodes/apis/__init__.py](comfy_api_nodes/apis/__init__.py)
- [comfy_api_nodes/apis/anthropic.py](comfy_api_nodes/apis/anthropic.py)
- [comfy_api_nodes/apis/beeble.py](comfy_api_nodes/apis/beeble.py)
- [comfy_api_nodes/apis/bfl.py](comfy_api_nodes/apis/bfl.py)
- [comfy_api_nodes/apis/bytedance.py](comfy_api_nodes/apis/bytedance.py)
- [comfy_api_nodes/apis/bytedance_llm.py](comfy_api_nodes/apis/bytedance_llm.py)
- [comfy_api_nodes/apis/elevenlabs.py](comfy_api_nodes/apis/elevenlabs.py)
- [comfy_api_nodes/apis/gemini.py](comfy_api_nodes/apis/gemini.py)
- [comfy_api_nodes/apis/grok.py](comfy_api_nodes/apis/grok.py)
- [comfy_api_nodes/apis/ideogram.py](comfy_api_nodes/apis/ideogram.py)
- [comfy_api_nodes/apis/kling.py](comfy_api_nodes/apis/kling.py)
- [comfy_api_nodes/apis/krea.py](comfy_api_nodes/apis/krea.py)
- [comfy_api_nodes/apis/luma.py](comfy_api_nodes/apis/luma.py)
- [comfy_api_nodes/apis/minimax.py](comfy_api_nodes/apis/minimax.py)
- [comfy_api_nodes/apis/openai.py](comfy_api_nodes/apis/openai.py)
- [comfy_api_nodes/apis/openrouter.py](comfy_api_nodes/apis/openrouter.py)
- [comfy_api_nodes/apis/quiver.py](comfy_api_nodes/apis/quiver.py)
- [comfy_api_nodes/apis/recraft.py](comfy_api_nodes/apis/recraft.py)
- [comfy_api_nodes/apis/reve.py](comfy_api_nodes/apis/reve.py)
- [comfy_api_nodes/apis/vidu.py](comfy_api_nodes/apis/vidu.py)
- [comfy_api_nodes/apis/wan.py](comfy_api_nodes/apis/wan.py)
- [comfy_api_nodes/nodes_anthropic.py](comfy_api_nodes/nodes_anthropic.py)
- [comfy_api_nodes/nodes_beeble.py](comfy_api_nodes/nodes_beeble.py)
- [comfy_api_nodes/nodes_bfl.py](comfy_api_nodes/nodes_bfl.py)
- [comfy_api_nodes/nodes_bytedance.py](comfy_api_nodes/nodes_bytedance.py)
- [comfy_api_nodes/nodes_bytedance_llm.py](comfy_api_nodes/nodes_bytedance_llm.py)
- [comfy_api_nodes/nodes_elevenlabs.py](comfy_api_nodes/nodes_elevenlabs.py)
- [comfy_api_nodes/nodes_gemini.py](comfy_api_nodes/nodes_gemini.py)
- [comfy_api_nodes/nodes_grok.py](comfy_api_nodes/nodes_grok.py)
- [comfy_api_nodes/nodes_ideogram.py](comfy_api_nodes/nodes_ideogram.py)
- [comfy_api_nodes/nodes_kling.py](comfy_api_nodes/nodes_kling.py)
- [comfy_api_nodes/nodes_krea.py](comfy_api_nodes/nodes_krea.py)
- [comfy_api_nodes/nodes_ltxv.py](comfy_api_nodes/nodes_ltxv.py)
- [comfy_api_nodes/nodes_luma.py](comfy_api_nodes/nodes_luma.py)
- [comfy_api_nodes/nodes_minimax.py](comfy_api_nodes/nodes_minimax.py)
- [comfy_api_nodes/nodes_openai.py](comfy_api_nodes/nodes_openai.py)
- [comfy_api_nodes/nodes_openrouter.py](comfy_api_nodes/nodes_openrouter.py)
- [comfy_api_nodes/nodes_pixverse.py](comfy_api_nodes/nodes_pixverse.py)
- [comfy_api_nodes/nodes_quiver.py](comfy_api_nodes/nodes_quiver.py)
- [comfy_api_nodes/nodes_recraft.py](comfy_api_nodes/nodes_recraft.py)
- [comfy_api_nodes/nodes_reve.py](comfy_api_nodes/nodes_reve.py)
- [comfy_api_nodes/nodes_runway.py](comfy_api_nodes/nodes_runway.py)
- [comfy_api_nodes/nodes_veo2.py](comfy_api_nodes/nodes_veo2.py)
- [comfy_api_nodes/nodes_vidu.py](comfy_api_nodes/nodes_vidu.py)
- [comfy_api_nodes/nodes_wan.py](comfy_api_nodes/nodes_wan.py)
- [comfy_api_nodes/util/validation_utils.py](comfy_api_nodes/util/validation_utils.py)
- [tests-unit/comfy_api_nodes_test/gemini_response_images_test.py](tests-unit/comfy_api_nodes_test/gemini_response_images_test.py)
- [tests-unit/comfy_api_nodes_test/image_conversions_test.py](tests-unit/comfy_api_nodes_test/image_conversions_test.py)

</details>



## Purpose and scope

This page describes ComfyUI’s cloud-provider API-node pattern and the implementations that can be verified from the supplied source excerpts. The integrations shown use V3 node schemas, proxy endpoints, shared request helpers, and—in long-running tasks—polling followed by asset download. The provider names in the page scope include Kling, OpenAI, Recraft, Stability, Runway, Veo, Ideogram, Pixverse, MiniMax, Luma, BFL, ByteDance, Grok, Reve, Vidu, Gemini, Quiver, Bria, Sora, LTXV, ElevenLabs, Anthropic/OpenRouter, Krea, Beeble, Hitpaw, and Magnific; detailed behavior below is limited to implementations visible in the supplied excerpts. [comfy_api_nodes/nodes_kling.py:1-5]() [comfy_api_nodes/nodes_openai.py:40-41]() [comfy_api_nodes/nodes_veo2.py:32-42]() [comfy_api_nodes/nodes_bytedance.py:90-114]()

Sources: `comfy_api_nodes/nodes_kling.py`, `comfy_api_nodes/nodes_openai.py`, `comfy_api_nodes/nodes_veo2.py`, `comfy_api_nodes/nodes_bytedance.py`

---

## System architecture

Provider nodes are `IO.ComfyNode` implementations that define inputs and outputs with `IO.Schema`, then perform provider-specific work in `execute`. The shown nodes call shared `sync_op` and `poll_op` helpers through `ApiEndpoint`; input/output utilities handle uploads, downloads, and tensor conversions. [comfy_api_nodes/nodes_bfl.py:53-61]() [comfy_api_nodes/nodes_bfl.py:121-168]() [comfy_api_nodes/nodes_gemini.py:43-62]() [comfy_api_nodes/nodes_kling.py:60-79]()

The common data path is: node inputs are validated and adapted, external references may be uploaded or serialized, a request is submitted through a proxy endpoint, and the response is converted into a ComfyUI output. The specific stages vary by provider and modality. [comfy_api_nodes/nodes_bfl.py:121-168]() [comfy_api_nodes/nodes_minimax.py:49-116]() [comfy_api_nodes/nodes_gemini.py:95-153]()

Sources: `comfy_api_nodes/nodes_bfl.py`, `comfy_api_nodes/nodes_gemini.py`, `comfy_api_nodes/nodes_kling.py`, `comfy_api_nodes/nodes_minimax.py`

### Provider request and result flow

This diagram maps provider-facing terms to code symbols visible in the supplied excerpts. [comfy_api_nodes/nodes_bfl.py:53-61]() [comfy_api_nodes/nodes_bfl.py:139-168]() [comfy_api_nodes/nodes_gemini.py:95-153]() [comfy_api_nodes/nodes_minimax.py:49-116]() [comfy_api_nodes/nodes_veo2.py:32-42]()

**Diagram: provider node to request, polling, and output entities**

```mermaid
flowchart LR
    User["Provider node inputs"] --> Node["IO.ComfyNode.execute"]
    Node --> Prepare["tensor_to_base64_string or upload_images_to_comfyapi"]
    Prepare --> Submit["sync_op with ApiEndpoint"]
    Submit --> Proxy["Provider /proxy endpoint"]
    Proxy -->| "task_id or polling_url" | Poll["poll_op"]
    Poll --> Status["Provider status response"]
    Status -->| "completed result URL" | Download["download_url_to_image_tensor or download_url_to_video_output"]
    Proxy -->| "direct response" | Decode["validate_and_cast_response or response-part parsing"]
    Download --> Output["IO.NodeOutput"]
    Decode --> Output
```

Sources: `comfy_api_nodes/nodes_bfl.py`, `comfy_api_nodes/nodes_gemini.py`, `comfy_api_nodes/nodes_minimax.py`, `comfy_api_nodes/nodes_openai.py`

### Natural-language names mapped to code entities

The diagram connects provider names and generation tasks to the concrete node classes, helper functions, and endpoint constants visible in the supplied source. It does not infer class names or endpoint paths for providers whose node implementations were not shown. [comfy_api_nodes/nodes_kling.py:82-110]() [comfy_api_nodes/nodes_openai.py:40-41]() [comfy_api_nodes/nodes_bfl.py:53-61]() [comfy_api_nodes/nodes_grok.py:90-100]() [comfy_api_nodes/nodes_veo2.py:32-42]() [comfy_api_nodes/nodes_minimax.py:119-126]() [comfy_api_nodes/nodes_wan.py:96-103]()

**Diagram: provider names associated with code symbols**

```mermaid
flowchart LR
    Kling["Kling video and image generation"] --> KlingClass["nodes_kling.py"]
    KlingClass --> KlingPath["PATH_TEXT_TO_VIDEO"]
    KlingPath --> KlingEndpoint["/proxy/kling/v1/videos/text2video"]

    OpenAI["OpenAI image and response APIs"] --> OpenAIClass["OpenAIGPTImage1"]
    OpenAIClass --> OpenAIPath["RESPONSES_ENDPOINT"]
    OpenAIPath --> OpenAIEndpoint["/proxy/openai/v1/responses"]

    BFL["Black Forest Labs Flux image generation"] --> BFLClass["FluxProUltraImageNode"]
    BFLClass --> BFLPath["ApiEndpoint path"]
    BFLPath --> BFLEndpoint["/proxy/bfl/flux-pro-1.1-ultra/generate"]

    Google["Google Veo video generation"] --> VeoClass["Veo3VideoGenerationNode"]
    VeoClass --> VeoMap["MODELS_MAP"]

    ByteDance["ByteDance Seedream and Seedance"] --> ByteDanceFile["nodes_bytedance.py"]
    ByteDanceFile --> ByteDanceImage["BYTEPLUS_IMAGE_ENDPOINT"]
    ByteDanceFile --> ByteDanceTask["BYTEPLUS_TASK_ENDPOINT"]

    Grok["Grok image and video"] --> GrokClass["GrokImageNode"]
    GrokClass --> GrokRewrite["_normalize_grok_reference_prompt"]

    MiniMax["MiniMax video generation"] --> MiniMaxClass["MinimaxTextToVideoNode"]
    MiniMaxClass --> MiniMaxHelper["_generate_mm_video"]
    MiniMaxHelper --> MiniMaxPath["/proxy/minimax/video_generation"]

    Wan["Wan text-to-image"] --> WanClass["WanTextToImageApi"]
    WanClass --> WanPath["/proxy/wan/api/v1/services/aigc/text2image/image-synthesis"]
```

Sources: `comfy_api_nodes/nodes_bfl.py`, `comfy_api_nodes/nodes_bytedance.py`, `comfy_api_nodes/nodes_grok.py`, `comfy_api_nodes/nodes_kling.py`, `comfy_api_nodes/nodes_minimax.py`, `comfy_api_nodes/nodes_openai.py`, `comfy_api_nodes/nodes_veo2.py`, `comfy_api_nodes/nodes_wan.py`

---

## Implementation details by provider

### Kling

`nodes_kling.py` defines Kling proxy paths for text-to-video, image-to-video, lip-sync, and image generation. `_generate_storyboard_inputs()` constructs prompt and duration widgets for a requested number of storyboard segments. The module imports `sync_op`, `poll_op`, upload helpers, download helpers, and validation utilities for provider operations. [comfy_api_nodes/nodes_kling.py:60-103]() [comfy_api_nodes/nodes_kling.py:106-121]()

The provided excerpt establishes the endpoint constants and input-generation helper but does not show the corresponding node execution methods, so further request and result behavior is not specified here. [comfy_api_nodes/nodes_kling.py:82-121]()

Sources: `comfy_api_nodes/nodes_kling.py`

### OpenAI

`nodes_openai.py` sets `RESPONSES_ENDPOINT` to `/proxy/openai/v1/responses` and defines `SupportedOpenAIModel` plus per-model reasoning-effort options. `validate_and_cast_response()` accepts image payloads as base64 or URLs, converts them to RGBA tensors, resizes images to the first image’s dimensions when necessary, and stacks them into a batch. [comfy_api_nodes/nodes_openai.py:40-88]() [comfy_api_nodes/nodes_openai.py:91-138]()

`OpenAIGPTImage1` defines an image-category node schema and is marked deprecated in the shown schema. The excerpt does not establish the behavior of every OpenAI node in the module. [comfy_api_nodes/nodes_openai.py:141-150]()

Sources: `comfy_api_nodes/nodes_openai.py`

### Google Veo

`Veo3VideoGenerationNode` exposes prompt, aspect ratio, resolution, duration, optional reference image, model, and audio-generation inputs, with a video output. `MODELS_MAP` translates the UI model values into model IDs. Its execution code rejects 4K for the lite model, adds an optional image to the request as base64, and constructs generation parameters including aspect ratio, duration, audio, and resolution. [comfy_api_nodes/nodes_veo2.py:24-29]() [comfy_api_nodes/nodes_veo2.py:32-150]() [comfy_api_nodes/nodes_veo2.py:152-188]()

Sources: `comfy_api_nodes/nodes_veo2.py`

### Gemini

Gemini nodes use `/proxy/vertexai/gemini` and `/proxy/gemini-interactions` endpoint constants. `create_image_parts()` accepts one image or a list, counts batched images, uploads up to ten as file URLs, and represents any additional images as inline base64 data. `get_parts_by_type()` checks for response candidates and raises an error when the API returns no candidates, including a prompt-block reason when present. [comfy_api_nodes/nodes_gemini.py:64-69]() [comfy_api_nodes/nodes_gemini.py:95-153]() [comfy_api_nodes/nodes_gemini.py:163-182]()

The module also defines `GEMINI_IMAGE_SYS_PROMPT` and a price badge dependent on model and resolution widgets. [comfy_api_nodes/nodes_gemini.py:70-91]()

Sources: `comfy_api_nodes/nodes_gemini.py`

### ByteDance: Seedream and Seedance

`nodes_bytedance.py` defines image-generation and long-running task endpoint constants, model maps for Seedream and Seedance, and recommended Seedream presets. `_validate_ref_video_pixels()` checks a reference video’s pixel count against model- and resolution-specific limits when those limits are available. `_prepare_seedance_image()` validates aspect ratio, downsizes to a maximum side length of 6000, and validates dimensions. [comfy_api_nodes/nodes_bytedance.py:90-129]() [comfy_api_nodes/nodes_bytedance.py:135-168]()

The request models in `apis/bytedance.py` describe Seedream image-generation requests and Seedance task content, including text, image, video, audio, and draft-task items. `TaskStatusResponse` carries a status and optional video result, error, and usage data. [comfy_api_nodes/apis/bytedance.py:15-50]() [comfy_api_nodes/apis/bytedance.py:53-149]()

Sources: `comfy_api_nodes/nodes_bytedance.py`, `comfy_api_nodes/apis/bytedance.py`

### Black Forest Labs (BFL)

`FluxProUltraImageNode` defines a BFL image-generation schema with prompt, seed, aspect ratio, raw mode, and optional image-prompt inputs. Its `execute()` method validates the prompt when no image prompt is supplied, submits a request to `/proxy/bfl/flux-pro-1.1-ultra/generate`, polls the returned URL, treats moderation and error statuses as failures, then downloads the result image. [comfy_api_nodes/nodes_bfl.py:53-119]() [comfy_api_nodes/nodes_bfl.py:121-168]()

The module imports request and response models for additional Flux image and video operations, but those operations are not described here because their implementations are outside the supplied excerpt. [comfy_api_nodes/nodes_bfl.py:9-31]()

Sources: `comfy_api_nodes/nodes_bfl.py`

### Grok

`GrokImageNode` defines image-generation inputs including model, prompt, aspect ratio, image count, seed, resolution, and optional quality. `_normalize_grok_reference_prompt()` rewrites shared `@ImageN` and `@AudioN` reference syntax into Grok-native tags, validates that the referenced image or voice slot exists, and repeats substitution until the prompt is stable. [comfy_api_nodes/nodes_grok.py:90-126]() [comfy_api_nodes/nodes_grok.py:129-208]()

The module also declares image and video model IDs and the maximum reference-image counts for supported image-edit models. [comfy_api_nodes/nodes_grok.py:35-57]()

Sources: `comfy_api_nodes/nodes_grok.py`

### Recraft

`handle_recraft_file_request()` converts the input image and optional mask to file bytes, sends them with a multipart request through `sync_op`, and downloads the returned image URL or URLs. `recraft_multipart_parser()` converts nested dictionaries and lists into multipart field names and values, including the bracketed array naming scheme used by the request format. [comfy_api_nodes/nodes_recraft.py:46-77]() [comfy_api_nodes/nodes_recraft.py:80-161]()

`handle_recraft_image_output` handles `UnidentifiedImageError` with a diagnostic indicating that a response may be SVG rather than a raster image. [comfy_api_nodes/nodes_recraft.py:163-179]()

Sources: `comfy_api_nodes/nodes_recraft.py`

### MiniMax

`_generate_mm_video()` is shared by MiniMax video nodes. It validates a text-only prompt, uploads optional image or subject inputs, submits a `MinimaxVideoGenerationRequest`, polls the task query endpoint, retrieves the resulting file, and downloads its video URL. If the primary download fails and a backup URL exists, it attempts the backup. [comfy_api_nodes/nodes_minimax.py:49-116]()

`MinimaxTextToVideoNode` exposes prompt and model inputs and delegates to `_generate_mm_video()` with the text-to-video estimated duration. [comfy_api_nodes/nodes_minimax.py:119-179]()

Sources: `comfy_api_nodes/nodes_minimax.py`

### Wan

`WanTextToImageApi` defines a text-to-image schema with prompt, negative prompt, dimensions, seed, prompt extension, and watermark inputs. Its execution path submits a `Text2ImageTaskCreationRequest` to `/proxy/wan/api/v1/services/aigc/text2image/image-synthesis`. The excerpt shows request construction but not the full task-completion handling. [comfy_api_nodes/nodes_wan.py:96-177]() [comfy_api_nodes/nodes_wan.py:179-199]()

Sources: `comfy_api_nodes/nodes_wan.py`

### Other providers in this page’s scope

The supplied file list identifies additional provider modules, including Runway, Pixverse, Luma, Reve, Vidu, Quiver, Krea, Beeble, ElevenLabs, Anthropic, and OpenRouter. Their source excerpts were not included, so their node classes, endpoints, inputs, polling behavior, and output conversions cannot be documented reliably from the available evidence. The same limitation applies to Stability, Sora, LTXV, Bria, Hitpaw, Magnific, and any provider-specific behavior not shown in the excerpts. [comfy_api_nodes/nodes_runway.py:1-1]() [comfy_api_nodes/nodes_pixverse.py:1-1]() [comfy_api_nodes/nodes_luma.py:1-1]() [comfy_api_nodes/nodes_reve.py:1-1]() [comfy_api_nodes/nodes_vidu.py:1-1]() [comfy_api_nodes/nodes_quiver.py:1-1]() [comfy_api_nodes/nodes_krea.py:1-1]() [comfy_api_nodes/nodes_beeble.py:1-1]() [comfy_api_nodes/nodes_elevenlabs.py:1-1]() [comfy_api_nodes/nodes_anthropic.py:1-1]() [comfy_api_nodes/nodes_openrouter.py:1-1]()

Sources: `comfy_api_nodes/nodes_runway.py`, `comfy_api_nodes/nodes_pixverse.py`, `comfy_api_nodes/nodes_luma.py`, `comfy_api_nodes/nodes_reve.py`, `comfy_api_nodes/nodes_vidu.py`, `comfy_api_nodes/nodes_quiver.py`, `comfy_api_nodes/nodes_krea.py`, `comfy_api_nodes/nodes_beeble.py`, `comfy_api_nodes/nodes_elevenlabs.py`, `comfy_api_nodes/nodes_anthropic.py`, `comfy_api_nodes/nodes_openrouter.py`

---

## Shared execution patterns

### Inputs, validation, and request models

Provider schemas declare typed inputs such as `IO.String.Input`, `IO.Image.Input`, `IO.Video.Output`, and hidden authentication or node-identity inputs. Provider implementations use validation helpers for strings, dimensions, aspect ratios, and media duration, while request models describe the payload shape sent to APIs. [comfy_api_nodes/nodes_bfl.py:57-115]() [comfy_api_nodes/nodes_veo2.py:37-131]() [comfy_api_nodes/nodes_bytedance.py:135-168]() [comfy_api_nodes/apis/bytedance.py:15-43]()

Sources: `comfy_api_nodes/nodes_bfl.py`, `comfy_api_nodes/nodes_veo2.py`, `comfy_api_nodes/nodes_bytedance.py`, `comfy_api_nodes/apis/bytedance.py`

### Asset preparation and conversion

The shown integrations use different media-transfer strategies: Gemini uploads image references and may inline additional images as base64; Veo embeds an optional image as base64; MiniMax uploads image inputs and later downloads a video; BFL converts its result URL into an image tensor. [comfy_api_nodes/nodes_gemini.py:95-153]() [comfy_api_nodes/nodes_veo2.py:170-185]() [comfy_api_nodes/nodes_minimax.py:59-116]() [comfy_api_nodes/nodes_bfl.py:139-168]()

Sources: `comfy_api_nodes/nodes_gemini.py`, `comfy_api_nodes/nodes_veo2.py`, `comfy_api_nodes/nodes_minimax.py`, `comfy_api_nodes/nodes_bfl.py`

### Long-running task lifecycle

BFL and MiniMax illustrate a submit–poll–download pattern. BFL polls a URL returned by the initial submission; MiniMax polls using the returned task ID, retrieves a file record, and downloads the resulting video. [comfy_api_nodes/nodes_bfl.py:139-168]() [comfy_api_nodes/nodes_minimax.py:71-116]()

**Diagram: BFL and MiniMax asynchronous request paths**

```mermaid
sequenceDiagram
    participant Node as "Provider node execute"
    participant Client as "sync_op and poll_op"
    participant Proxy as "Provider proxy endpoint"
    participant Asset as "Result asset URL"

    Node->>Client: "Submit generation request"
    Client->>Proxy: "POST generation endpoint"
    Proxy-->>Client: "Polling URL or task ID"
    Client-->>Node: "Initial response"

    loop "Wait for task status"
        Node->>Client: "poll_op"
        Client->>Proxy: "GET status endpoint"
        Proxy-->>Client: "Status and result metadata"
        Client-->>Node: "Completed response"
    end

    Node->>Asset: "Download completed image or video"
    Asset-->>Node: "Media bytes"
    Node-->>Node: "Return IO.NodeOutput"
```

Sources: `comfy_api_nodes/nodes_bfl.py`, `comfy_api_nodes/nodes_minimax.py`

---

## Pricing and schema metadata

Some shown schemas define price badges. The Veo node computes its displayed price from model, audio setting, resolution, and duration widgets. The BFL Flux Pro Ultra schema defines a fixed USD badge. Gemini also defines a badge expression that depends on model and resolution. [comfy_api_nodes/nodes_veo2.py:130-150]() [comfy_api_nodes/nodes_bfl.py:109-119]() [comfy_api_nodes/nodes_gemini.py:79-91]()

Sources: `comfy_api_nodes/nodes_veo2.py`, `comfy_api_nodes/nodes_bfl.py`, `comfy_api_nodes/nodes_gemini.py`

---

## Summary

The verified provider implementations use typed ComfyUI node schemas and provider-specific adapters around shared request, polling, upload, download, and conversion utilities. Image and video workflows differ in request shape and result handling: examples include Gemini image parts, BFL image-task polling, Veo video request construction, ByteDance typed task payloads, and MiniMax video-task polling and file retrieval. [comfy_api_nodes/nodes_gemini.py:95-153]() [comfy_api_nodes/nodes_bfl.py:121-168]() [comfy_api_nodes/nodes_veo2.py:152-188]() [comfy_api_nodes/apis/bytedance.py:97-149]() [comfy_api_nodes/nodes_minimax.py:49-116]()

Sources: `comfy_api_nodes/nodes_gemini.py`, `comfy_api_nodes/nodes_bfl.py`, `comfy_api_nodes/nodes_veo2.py`, `comfy_api_nodes/apis/bytedance.py`, `comfy_api_nodes/nodes_minimax.py`

---

# Page: 3D Generation and Specialized Providers

# 3D Generation and Specialized Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy/image_encoders/dino3_large.json](comfy/image_encoders/dino3_large.json)
- [comfy/image_encoders/naf.py](comfy/image_encoders/naf.py)
- [comfy/ldm/trellis2/model.py](comfy/ldm/trellis2/model.py)
- [comfy/ldm/trellis2/vae.py](comfy/ldm/trellis2/vae.py)
- [comfy_api_nodes/apis/bria.py](comfy_api_nodes/apis/bria.py)
- [comfy_api_nodes/apis/heygen.py](comfy_api_nodes/apis/heygen.py)
- [comfy_api_nodes/apis/hitpaw.py](comfy_api_nodes/apis/hitpaw.py)
- [comfy_api_nodes/apis/hunyuan3d.py](comfy_api_nodes/apis/hunyuan3d.py)
- [comfy_api_nodes/apis/magnific.py](comfy_api_nodes/apis/magnific.py)
- [comfy_api_nodes/apis/meshy.py](comfy_api_nodes/apis/meshy.py)
- [comfy_api_nodes/apis/topaz.py](comfy_api_nodes/apis/topaz.py)
- [comfy_api_nodes/apis/tripo.py](comfy_api_nodes/apis/tripo.py)
- [comfy_api_nodes/apis/veed.py](comfy_api_nodes/apis/veed.py)
- [comfy_api_nodes/nodes_bria.py](comfy_api_nodes/nodes_bria.py)
- [comfy_api_nodes/nodes_heygen.py](comfy_api_nodes/nodes_heygen.py)
- [comfy_api_nodes/nodes_hitpaw.py](comfy_api_nodes/nodes_hitpaw.py)
- [comfy_api_nodes/nodes_hunyuan3d.py](comfy_api_nodes/nodes_hunyuan3d.py)
- [comfy_api_nodes/nodes_magnific.py](comfy_api_nodes/nodes_magnific.py)
- [comfy_api_nodes/nodes_meshy.py](comfy_api_nodes/nodes_meshy.py)
- [comfy_api_nodes/nodes_rodin.py](comfy_api_nodes/nodes_rodin.py)
- [comfy_api_nodes/nodes_topaz.py](comfy_api_nodes/nodes_topaz.py)
- [comfy_api_nodes/nodes_tripo.py](comfy_api_nodes/nodes_tripo.py)
- [comfy_api_nodes/nodes_veed.py](comfy_api_nodes/nodes_veed.py)
- [comfy_api_nodes/util/__init__.py](comfy_api_nodes/util/__init__.py)
- [comfy_api_nodes/util/conversions.py](comfy_api_nodes/util/conversions.py)
- [comfy_extras/mesh3d/postprocess/qem_decimate.py](comfy_extras/mesh3d/postprocess/qem_decimate.py)
- [comfy_extras/mesh3d/postprocess/remesh.py](comfy_extras/mesh3d/postprocess/remesh.py)
- [comfy_extras/mesh3d/uv_unwrap/pack.py](comfy_extras/mesh3d/uv_unwrap/pack.py)
- [comfy_extras/nodes_mesh_postprocess.py](comfy_extras/nodes_mesh_postprocess.py)
- [comfy_extras/nodes_seedvr.py](comfy_extras/nodes_seedvr.py)
- [comfy_extras/nodes_trellis2.py](comfy_extras/nodes_trellis2.py)

</details>



## Purpose and scope

This page documents the provided code for ComfyUI’s Hunyuan3D, Meshy, Rodin, and Tripo API nodes, plus the available Topaz image and video-enhancement integration points. It focuses on node inputs and outputs, provider request and polling flows, typed 3D file handling, and the image/video conversion and transfer utilities visible in the supplied files. [comfy_api_nodes/nodes_hunyuan3d.py:119-184](), [comfy_api_nodes/nodes_meshy.py:41-171](), [comfy_api_nodes/nodes_rodin.py:40-56](), [comfy_api_nodes/nodes_tripo.py:74-120](), [comfy_api_nodes/nodes_topaz.py:8-47]()

Sources: [comfy_api_nodes/nodes_hunyuan3d.py:119-184](), [comfy_api_nodes/nodes_meshy.py:41-171](), [comfy_api_nodes/nodes_rodin.py:40-56](), [comfy_api_nodes/nodes_tripo.py:74-120](), [comfy_api_nodes/nodes_topaz.py:8-47]()

---

## 3D Infrastructure and Data Handling

The provider nodes expose 3D assets through `Types.File3D`-based outputs and shared utility functions for model uploads and downloads. The supplied code also shows Hunyuan3D returning explicit GLB and OBJ outputs, while Tripo’s polling helper downloads a result into a `Types.File3D` using the format inferred from the result URL. [comfy_api_nodes/nodes_hunyuan3d.py:22-35](), [comfy_api_nodes/nodes_hunyuan3d.py:161-166](), [comfy_api_nodes/nodes_tripo.py:109-120]()

Sources: [comfy_api_nodes/nodes_hunyuan3d.py:22-35](), [comfy_api_nodes/nodes_hunyuan3d.py:161-166](), [comfy_api_nodes/nodes_tripo.py:109-120]()

### 3D Data Types and API-node I/O

| Type or output | Role evidenced in the supplied code | Source |
|---|---|---|
| `Types.File3D` | A typed 3D file used for downloaded provider results and Hunyuan3D OBJ results. | [comfy_api_nodes/nodes_tripo.py:109-120](), [comfy_api_nodes/nodes_hunyuan3d.py:46-61](), [comfy_api_nodes/nodes_hunyuan3d.py:99-105]() |
| `IO.File3DGLB.Output` | Hunyuan3D’s explicit GLB output; Meshy’s explicit GLB output. | [comfy_api_nodes/nodes_hunyuan3d.py:161-166](), [comfy_api_nodes/nodes_meshy.py:103-108]() |
| `IO.File3DOBJ.Output` | Hunyuan3D’s explicit OBJ output. | [comfy_api_nodes/nodes_hunyuan3d.py:161-166]() |
| `IO.File3DFBX.Output` | Meshy’s explicit FBX output. | [comfy_api_nodes/nodes_meshy.py:103-108]() |
| `IO.Image.Output` | Used for image outputs such as Hunyuan3D’s texture image. | [comfy_api_nodes/nodes_hunyuan3d.py:161-166]() |
| `IO.Custom("MESHY_TASK_ID").Output` | Meshy task identifier output, alongside model files. | [comfy_api_nodes/nodes_meshy.py:103-108]() |

The shared utility package exports `upload_3d_model_to_comfyapi`, `download_url_to_file_3d`, and image/video transfer helpers. The supplied excerpts establish these as available integration utilities, but do not show the internals of their implementations. [comfy_api_nodes/util/__init__.py:36-50](), [comfy_api_nodes/util/__init__.py:73-85]()

Sources: [comfy_api_nodes/util/__init__.py:36-50](), [comfy_api_nodes/util/__init__.py:73-85]()

### Hunyuan3D result formats and OBJ ZIP extraction

`TencentTextToModelNode` declares model versions `3.0` and `3.1`, prompt and face-count inputs, and a `generate_type` dynamic combo with `Normal`, `LowPoly`, and `Geometry` options. Its outputs include a legacy string output, GLB, OBJ, and texture image. [comfy_api_nodes/nodes_hunyuan3d.py:119-166]()

For OBJ results, `download_and_extract_obj_zip` downloads the result into a `BytesIO`. If the content is not a ZIP archive, it returns it directly as an OBJ `Types.File3D`; otherwise it searches the archive for an `.obj` and image files. Image suffixes `_metallic`, `_normal`, and `_roughness` identify corresponding PBR maps, while other supported images are treated as the base texture. An archive without an OBJ raises `ValueError`. [comfy_api_nodes/nodes_hunyuan3d.py:46-61](), [comfy_api_nodes/nodes_hunyuan3d.py:64-105]()

Sources: [comfy_api_nodes/nodes_hunyuan3d.py:46-61](), [comfy_api_nodes/nodes_hunyuan3d.py:64-105](), [comfy_api_nodes/nodes_hunyuan3d.py:119-166]()

### Image conversion and transfer utilities

`bytesio_to_image_tensor` decodes image bytes using PIL, selects RGB or RGBA based on transparency unless a mode is specified, converts pixel values to `float32` in the `[0, 1]` range, and returns a batched tensor. `tensor_to_bytesio` converts a tensor to PIL and serializes it using the requested MIME type; by default, conversion may downscale to a pixel budget. [comfy_api_nodes/util/conversions.py:20-41](), [comfy_api_nodes/util/conversions.py:72-94]()

`downscale_image_tensor` preserves images that already fit the pixel budget and otherwise computes even output dimensions before resizing with Lanczos. Even dimensions are documented as useful for codecs that require dimensions divisible by two. [comfy_api_nodes/util/conversions.py:148-177]()

Sources: [comfy_api_nodes/util/conversions.py:20-41](), [comfy_api_nodes/util/conversions.py:72-94](), [comfy_api_nodes/util/conversions.py:148-177]()

---

## Cloud 3D Service Orchestration

The supplied provider nodes use asynchronous execution methods and shared API helpers such as `sync_op` and `poll_op`. Provider-specific code constructs requests, submits them through `/proxy/...` paths, polls for terminal status where applicable, then retrieves result assets. [comfy_api_nodes/nodes_meshy.py:128-171](), [comfy_api_nodes/nodes_rodin.py:115-159](), [comfy_api_nodes/nodes_rodin.py:181-201](), [comfy_api_nodes/nodes_tripo.py:80-120]()

Sources: [comfy_api_nodes/nodes_meshy.py:128-171](), [comfy_api_nodes/nodes_rodin.py:115-159](), [comfy_api_nodes/nodes_rodin.py:181-201](), [comfy_api_nodes/nodes_tripo.py:80-120]()

### Hunyuan3D (Tencent) API integration

`TencentTextToModelNode` is an API node in the `partner/3d/Tencent` category and is marked as an output node. The schema includes the model selector, prompt, face count, generation mode, and seed. The `LowPoly` option exposes polygon type (`triangle` or `quadrilateral`) and PBR selection; `Normal` exposes PBR selection, while `Geometry` has no additional dynamic inputs. The node declares GLB, OBJ, and texture image outputs in addition to a backward-compatibility string output. [comfy_api_nodes/nodes_hunyuan3d.py:119-184]()

`download_and_extract_obj_zip` handles the provider’s ZIP-wrapped OBJ results and associated texture maps. Its `ObjZipResult` packages the `Types.File3D` OBJ and optional base-color, metallic, normal, and roughness images. [comfy_api_nodes/nodes_hunyuan3d.py:46-61](), [comfy_api_nodes/nodes_hunyuan3d.py:64-105]()

Sources: [comfy_api_nodes/nodes_hunyuan3d.py:46-61](), [comfy_api_nodes/nodes_hunyuan3d.py:64-105](), [comfy_api_nodes/nodes_hunyuan3d.py:119-184]()

### Rodin3D (Deemos) API integration

Rodin’s common node parameters include an optional seed, material type (`PBR` or `Shaded`), and polygon-count preset. `get_quality_mode` maps preset labels to a mesh mode and quality override, with a fallback of `("Quad", 18000)` for unknown labels. [comfy_api_nodes/nodes_rodin.py:40-79]()

`tensor_to_filelike` converts an image tensor to RGB PNG and downsizes it when the pixel count exceeds its configured maximum. `create_generate_task` accepts image inputs, enforces a range of one to five images, and submits a multipart request to `/proxy/rodin/api/v2/rodin`. The returned task UUID and subscription key are used by the later status and download helpers. [comfy_api_nodes/nodes_rodin.py:82-112](), [comfy_api_nodes/nodes_rodin.py:115-159]()

`poll_for_task_status` calls `/proxy/rodin/api/v2/status` with the subscription key. `check_rodin_status` reports completion only when all jobs are done and raises when any job fails; `extract_progress` derives an integer percentage from the fraction of completed jobs. `get_rodin_download_list` submits the task UUID to `/proxy/rodin/api/v2/download`. [comfy_api_nodes/nodes_rodin.py:162-201]()

Sources: [comfy_api_nodes/nodes_rodin.py:40-79](), [comfy_api_nodes/nodes_rodin.py:82-112](), [comfy_api_nodes/nodes_rodin.py:115-159](), [comfy_api_nodes/nodes_rodin.py:162-201]()

### Tripo API integration

Tripo defines enums for model versions, geometry and texture quality, output formats, rig types, and task statuses. These API types include GLB and FBX output formats and terminal task statuses such as success, failure, cancellation, and expiry. [comfy_api_nodes/apis/tripo.py:7-73](), [comfy_api_nodes/apis/tripo.py:199-228]()

`poll_task` polls `/proxy/tripo/v3/tasks/{task_id}`, extracts status and progress from the response, and treats `SUCCESS` as the completed state. Failed, cancelled, unknown, banned, or expired statuses are configured as failures; a non-success result raises `RuntimeError`. `poll_until_finished` then extracts the model URL, infers the file extension (falling back to `glb` if none is present), and downloads the result through `download_url_to_file_3d`. [comfy_api_nodes/nodes_tripo.py:74-120]()

For image-conditioned tasks, `upload_image_reference` uploads one image and wraps its URL in a `TripoFileReference` marked as `jpeg`. `multiview_output` polls for generated views, optionally fills missing view URLs from a source task, errors if any required view remains absent, then downloads the four views as image tensors. [comfy_api_nodes/nodes_tripo.py:133-155]()

`part_names_from_glb` checks for the GLB magic header and reads the JSON chunk to return named nodes. `split_part_names` parses comma-separated names, trims whitespace, and removes duplicates while preserving order. [comfy_api_nodes/nodes_tripo.py:158-168]()

Sources: [comfy_api_nodes/apis/tripo.py:7-73](), [comfy_api_nodes/apis/tripo.py:199-228](), [comfy_api_nodes/nodes_tripo.py:74-120](), [comfy_api_nodes/nodes_tripo.py:133-168]()

### Meshy API integration

`MeshyTextToModelNode` accepts a model choice, prompt, style, remesh settings, symmetry and pose options, seed, and optional ultra-mode settings. Its outputs include a legacy model-file string, a custom task ID, GLB, and FBX. `validate_ultra_mode` restricts ultra mode to selected model names and requires `meshy-7.1` or `latest` for 4K resolution. [comfy_api_nodes/nodes_meshy.py:32-39](), [comfy_api_nodes/nodes_meshy.py:41-126]()

The execution path validates the prompt and ultra-mode options, sends a `MeshyTextToModelRequest` to `/proxy/meshy/openapi/v2/text-to-3d`, and polls `/proxy/meshy/openapi/v2/text-to-3d/{task_id}` for status and progress. The request carries remesh, topology, polycount, symmetry, pose, ultra-mode, and seed options. [comfy_api_nodes/nodes_meshy.py:128-168]()

`MeshyTextToModelRequest` specifies the request fields and constraints, including a prompt limit of 600 characters and a target polycount range of 100–300,000. `MeshyModelResult` describes status, progress, model URLs, optional texture URLs, and optional task error information. [comfy_api_nodes/apis/meshy.py:26-43](), [comfy_api_nodes/apis/meshy.py:146-183]()

Sources: [comfy_api_nodes/nodes_meshy.py:32-39](), [comfy_api_nodes/nodes_meshy.py:41-126](), [comfy_api_nodes/nodes_meshy.py:128-168](), [comfy_api_nodes/apis/meshy.py:26-43](), [comfy_api_nodes/apis/meshy.py:146-183]()

### Provider-to-code mapping

This diagram maps provider concepts to the implementation identifiers visible in the supplied code. [comfy_api_nodes/nodes_hunyuan3d.py:119-184](), [comfy_api_nodes/nodes_rodin.py:115-201](), [comfy_api_nodes/nodes_tripo.py:80-120](), [comfy_api_nodes/nodes_meshy.py:128-171]()

**Diagram: Provider names and code entities**

```mermaid
graph LR
    Tencent["Hunyuan3D"] --> TencentNode["TencentTextToModelNode"]
    TencentNode --> ObjZip["download_and_extract_obj_zip"]
    TencentNode --> File3DGLB["IO.File3DGLB.Output"]
    TencentNode --> File3DOBJ["IO.File3DOBJ.Output"]
    Rodin["Rodin3D"] --> RodinSubmit["create_generate_task"]
    RodinSubmit --> RodinPoll["poll_for_task_status"]
    RodinPoll --> RodinDownload["get_rodin_download_list"]
    Tripo["Tripo"] --> TripoPoll["poll_task"]
    TripoPoll --> TripoDownload["poll_until_finished"]
    TripoDownload --> TripoFile["download_url_to_file_3d"]
    Meshy["Meshy"] --> MeshyNode["MeshyTextToModelNode"]
    MeshyNode --> MeshyRequest["MeshyTextToModelRequest"]
    MeshyNode --> MeshyPoll["poll_op"]
```

Sources: [comfy_api_nodes/nodes_hunyuan3d.py:119-184](), [comfy_api_nodes/nodes_rodin.py:115-201](), [comfy_api_nodes/nodes_tripo.py:80-120](), [comfy_api_nodes/nodes_meshy.py:128-171]()

### Cloud 3D task lifecycle

The specific stages differ by provider. Rodin returns a UUID and subscription key before status polling; Tripo returns a task response used by its polling helper; Meshy returns a task ID and polls a task-specific endpoint. The diagram summarizes these observed patterns rather than defining a shared provider protocol. [comfy_api_nodes/nodes_rodin.py:130-159](), [comfy_api_nodes/nodes_rodin.py:181-201](), [comfy_api_nodes/nodes_tripo.py:80-120](), [comfy_api_nodes/nodes_meshy.py:143-168]()

**Diagram: Submission, polling, and 3D result retrieval**

```mermaid
flowchart LR
    Input["Prompt or image input"] --> Submit["Provider request submission"]
    Submit --> Task["Provider task identifier"]
    Task --> Poll["Provider-specific status polling"]
    Poll --> Complete{"Task successful?"}
    Complete -->|"Yes"| Download["Download result asset"]
    Complete -->|"No"| Error["Raise failure"]
    Download --> File3D["Types.File3D"]
    Download --> MeshyFiles["Meshy GLB and FBX outputs"]
    Download --> TencentFiles["Hunyuan3D GLB or OBJ outputs"]
```

Sources: [comfy_api_nodes/nodes_rodin.py:130-159](), [comfy_api_nodes/nodes_rodin.py:181-201](), [comfy_api_nodes/nodes_tripo.py:80-120](), [comfy_api_nodes/nodes_meshy.py:143-171](), [comfy_api_nodes/nodes_hunyuan3d.py:161-166]()

---

## Specialized Providers: Video Enhancement Workflows

The supplied Topaz file includes image-enhancement node code and API request/response types associated with video upload and enhancement. The excerpt does not include the implementation of the Topaz video nodes’ execution methods, so this section documents only the visible integration points and does not assert unshown upload, polling, or output behavior. [comfy_api_nodes/nodes_topaz.py:8-37]()

Sources: [comfy_api_nodes/nodes_topaz.py:8-37]()

### Topaz image enhancement

`TopazImageEnhance` is a deprecated API node for image enhancement. Its schema includes a single image input, optional prompt, subject detection, face enhancement controls, output dimensions, creativity, face preservation, and color preservation. It declares an image output and hidden Comfy API credentials and unique ID. [comfy_api_nodes/nodes_topaz.py:50-167]()

The visible execution excerpt validates that exactly one image is supplied, uploads it through `upload_images_to_comfyapi` with a PNG MIME type and a `4096 × 4096` total-pixel limit, and begins an asynchronous request to `/proxy/topaz/image/v1/enhance-gen/async`. The remainder of the execution method is not included in the supplied excerpt. [comfy_api_nodes/nodes_topaz.py:169-193]()

Sources: [comfy_api_nodes/nodes_topaz.py:50-167](), [comfy_api_nodes/nodes_topaz.py:169-193]()

### Topaz video enhancement integration points

The Topaz module imports request and response types for video creation, multipart upload completion, video status, output information, enhancement filters, and frame-interpolation filters. It also imports video upload/download helpers and `validate_container_format_is_mp4`. These imports identify the visible interfaces for video workflows, but the provided excerpt does not show their call sites or complete node schemas. [comfy_api_nodes/nodes_topaz.py:8-37]()

The model mapping defines `Astra 2`, `Starlight (Astra) Fast`, `Starlight (Astra) Creative`, and `Starlight Precise 2.5`, with internal identifiers `ast-2`, `slf-1`, `slc-1`, and `slp-2.5`. Constants in the module set frame limits of 9,000 for Astra 2 and 450 when a prompt is used. [comfy_api_nodes/nodes_topaz.py:39-47]()

Sources: [comfy_api_nodes/nodes_topaz.py:8-47]()

### Video conversion and enhancement data flow

The utility exports include `upload_video_to_comfyapi`, `download_url_to_video_output`, `video_to_base64_string`, and `downscale_video_to_max_pixels`. The Topaz node module imports video upload/download helpers and video request/filter types. Together, these identifiers establish available video transfer and conversion entry points; the provided source excerpts do not show a complete Topaz video execution sequence. [comfy_api_nodes/util/__init__.py:9-34](), [comfy_api_nodes/util/__init__.py:43-50](), [comfy_api_nodes/nodes_topaz.py:8-37]()

**Diagram: Video-related utility and Topaz code interfaces**

```mermaid
flowchart LR
    VideoInput["ComfyUI video input"] --> Upload["upload_video_to_comfyapi"]
    Upload --> TopazAPI["Topaz video API types"]
    TopazAPI --> Enhancement["VideoEnhancementFilter"]
    TopazAPI --> Interpolation["VideoFrameInterpolationFilter"]
    TopazAPI --> Status["VideoStatusResponse"]
    Status --> Download["download_url_to_video_output"]
    Download --> VideoOutput["ComfyUI video output"]
```

Sources: [comfy_api_nodes/util/__init__.py:43-50](), [comfy_api_nodes/util/__init__.py:9-34](), [comfy_api_nodes/nodes_topaz.py:8-37]()

---

## Essential Utilities and Functions

| Symbol | Documented role in the supplied excerpts | Source |
|---|---|---|
| `sync_op` | Used by provider node code to submit requests and retrieve typed responses. | [comfy_api_nodes/nodes_meshy.py:143-160](), [comfy_api_nodes/nodes_rodin.py:130-148]() |
| `poll_op` | Used for asynchronous task-status polling, with provider-specific status and progress extractors. | [comfy_api_nodes/nodes_meshy.py:162-168](), [comfy_api_nodes/nodes_rodin.py:181-190]() |
| `download_url_to_file_3d` | Downloads a provider URL into a typed 3D file in the Tripo result path. | [comfy_api_nodes/nodes_tripo.py:109-120]() |
| `upload_images_to_comfyapi` | Used to upload images for Tripo references, Meshy requests, and Topaz image enhancement. | [comfy_api_nodes/nodes_tripo.py:133-135](), [comfy_api_nodes/nodes_topaz.py:186-193]() |
| `upload_3d_model_to_comfyapi` | Exported by the shared utility package for 3D model upload. | [comfy_api_nodes/util/__init__.py:36-50]() |
| `bytesio_to_image_tensor` | Converts decoded image bytes to an image tensor; used when extracting Hunyuan3D texture images. | [comfy_api_nodes/util/conversions.py:20-41](), [comfy_api_nodes/nodes_hunyuan3d.py:79-96]() |
| `download_url_to_video_output` | Exported as a video download helper. | [comfy_api_nodes/util/__init__.py:36-42]() |
| `upload_video_to_comfyapi` | Exported as a video upload helper. | [comfy_api_nodes/util/__init__.py:43-50]() |

Sources: [comfy_api_nodes/nodes_meshy.py:143-168](), [comfy_api_nodes/nodes_rodin.py:130-190](), [comfy_api_nodes/nodes_tripo.py:109-135](), [comfy_api_nodes/nodes_topaz.py:186-193](), [comfy_api_nodes/util/__init__.py:36-50](), [comfy_api_nodes/util/conversions.py:20-41](), [comfy_api_nodes/nodes_hunyuan3d.py:79-96]()

---

## Summary

The supplied code shows API-node integrations for Hunyuan3D, Rodin, Tripo, and Meshy, with provider-specific request construction and task handling. Their 3D outputs use explicit API I/O types or downloaded `Types.File3D` assets; Hunyuan3D’s OBJ path additionally extracts mesh and PBR image files from ZIP results. [comfy_api_nodes/nodes_hunyuan3d.py:46-61](), [comfy_api_nodes/nodes_hunyuan3d.py:64-105](), [comfy_api_nodes/nodes_hunyuan3d.py:161-166](), [comfy_api_nodes/nodes_tripo.py:109-120](), [comfy_api_nodes/nodes_meshy.py:103-108]()

Topaz’s visible code covers a deprecated image-enhancement node, video-related request and filter types, model identifiers, frame-limit constants, and shared video transfer utilities. The supplied excerpt does not show the full Topaz video workflow implementation, so details beyond these interfaces are intentionally not inferred. [comfy_api_nodes/nodes_topaz.py:8-47](), [comfy_api_nodes/nodes_topaz.py:50-193](), [comfy_api_nodes/util/__init__.py:36-50]()

Sources: [comfy_api_nodes/nodes_hunyuan3d.py:46-61](), [comfy_api_nodes/nodes_hunyuan3d.py:64-105](), [comfy_api_nodes/nodes_hunyuan3d.py:161-166](), [comfy_api_nodes/nodes_tripo.py:109-120](), [comfy_api_nodes/nodes_meshy.py:103-108](), [comfy_api_nodes/nodes_topaz.py:8-47](), [comfy_api_nodes/nodes_topaz.py:50-193](), [comfy_api_nodes/util/__init__.py:36-50]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [api_server/routes/internal/internal_routes.py](api_server/routes/internal/internal_routes.py)
- [comfy/cli_args.py](comfy/cli_args.py)
- [comfy/comfy_types/node_typing.py](comfy/comfy_types/node_typing.py)
- [comfy/extra_samplers/uni_pc.py](comfy/extra_samplers/uni_pc.py)
- [comfy/float.py](comfy/float.py)
- [comfy/k_diffusion/sa_solver.py](comfy/k_diffusion/sa_solver.py)
- [comfy/k_diffusion/sampling.py](comfy/k_diffusion/sampling.py)
- [comfy/latent_formats.py](comfy/latent_formats.py)
- [comfy/ldm/wan/model.py](comfy/ldm/wan/model.py)
- [comfy/lora.py](comfy/lora.py)
- [comfy/model_base.py](comfy/model_base.py)
- [comfy/model_detection.py](comfy/model_detection.py)
- [comfy/model_management.py](comfy/model_management.py)
- [comfy/model_patcher.py](comfy/model_patcher.py)
- [comfy/ops.py](comfy/ops.py)
- [comfy/quant_ops.py](comfy/quant_ops.py)
- [comfy/sample.py](comfy/sample.py)
- [comfy/samplers.py](comfy/samplers.py)
- [comfy/sd.py](comfy/sd.py)
- [comfy/supported_models.py](comfy/supported_models.py)
- [comfy/text_encoders/llama.py](comfy/text_encoders/llama.py)
- [comfy/utils.py](comfy/utils.py)
- [comfy_api/latest/_io.py](comfy_api/latest/_io.py)
- [comfy_extras/nodes_ar_video.py](comfy_extras/nodes_ar_video.py)
- [comfy_extras/nodes_camera.py](comfy_extras/nodes_camera.py)
- [comfy_extras/nodes_camera_trajectory.py](comfy_extras/nodes_camera_trajectory.py)
- [comfy_extras/nodes_custom_sampler.py](comfy_extras/nodes_custom_sampler.py)
- [comfy_extras/nodes_gaussian_splat.py](comfy_extras/nodes_gaussian_splat.py)
- [comfy_extras/nodes_scail.py](comfy_extras/nodes_scail.py)
- [comfy_extras/nodes_wan.py](comfy_extras/nodes_wan.py)
- [execution.py](execution.py)
- [folder_paths.py](folder_paths.py)
- [main.py](main.py)
- [nodes.py](nodes.py)
- [requirements.txt](requirements.txt)
- [server.py](server.py)
- [tests-unit/comfy_api_test/io_dynamic_group_test.py](tests-unit/comfy_api_test/io_dynamic_group_test.py)
- [tests-unit/comfy_quant/test_mixed_precision.py](tests-unit/comfy_quant/test_mixed_precision.py)
- [tests-unit/execution_test/dynamic_group_test.py](tests-unit/execution_test/dynamic_group_test.py)

</details>



## Purpose and scope

This page defines core ComfyUI terms and maps user-facing concepts to code entities. It focuses on concepts visible in the supplied source excerpts; pointers identify the relevant implementation locations. [nodes.py:58-79](), [execution.py:57-80](), [comfy/model_management.py:45-61]()

Sources: [nodes.py:58-79](), [execution.py:57-80](), [comfy/model_management.py:45-61]()

## Core Domain Concepts

### Conditioning

**Conditioning** is guidance data supplied to a model during sampling. The built-in `CLIPTextEncode` node tokenizes text with `clip.tokenize(text)` and encodes the tokens with `clip.encode_from_tokens_scheduled(tokens)`, returning an `IO.CONDITIONING` value. [nodes.py:58-79]()

The conditioning-transform nodes demonstrate common operations:

- `ConditioningCombine.combine` concatenates the two conditioning lists. [nodes.py:82-94]()
- `ConditioningAverage.addWeighted` interpolates embedding tensors and, when present, pooled outputs according to `conditioning_to_strength`. [nodes.py:96-134]()
- `ConditioningConcat.concat` appends the source embedding tensor along its sequence dimension. [nodes.py:136-162]()
- `ConditioningMultiply.multiply` scales embedding and pooled-output values; its implementation continues beyond the supplied excerpt, so this page does not describe its full behavior. [nodes.py:164-183]()

At sampling time, `get_area_and_mult` reads optional timestep bounds, spatial `area`, `strength`, and `mask` metadata, then constructs a conditioning object containing processed model conditions and related control data. [comfy/samplers.py:33-116]()

Sources: [nodes.py:58-79](), [nodes.py:82-94](), [nodes.py:96-134](), [nodes.py:136-162](), [nodes.py:164-183](), [comfy/samplers.py:33-116]()

### Latent

A **latent** is a tensor representation used as model input or output instead of directly operating on image pixels. The available excerpts show that `BaseModel` stores a model configuration’s `latent_format`, and that the SD15 model configuration selects `latent_formats.SD15`. [comfy/model_base.py:171-180](), [comfy/supported_models.py:54-69]()

Sampling-side area and mask handling operates on dimensions of the input tensor and can narrow the tensor to a specified conditioning area. [comfy/samplers.py:33-79]()

Sources: [comfy/model_base.py:171-180](), [comfy/supported_models.py:54-69](), [comfy/samplers.py:33-79]()

### ModelPatcher

`ModelPatcher` is the model-management abstraction imported by the execution and model code. Its supplied definition excerpt shows helper functions and state-management machinery around patching, but does not include the class declaration itself. [comfy/model_patcher.py:34-52]()

`load_lora_for_models` demonstrates its use: it clones the model patcher and applies loaded patches with `add_patches`; the CLIP object is cloned and patched separately. [comfy/sd.py:110-142]() A separate bypass path identifies `WeightAdapterBase` patches and routes them through `BypassInjectionManager`, while other patch types use regular patching. [comfy/sd.py:145-197]()

Sources: [comfy/model_patcher.py:34-52](), [comfy/sd.py:110-142](), [comfy/sd.py:145-197]()

## Codebase Entities & Systems

### Memory and Device Management

`VRAMState` names memory operating modes: `DISABLED`, `NO_VRAM`, `LOW_VRAM`, `NORMAL_VRAM`, `HIGH_VRAM`, and `SHARED`. The module initializes the current state to `NORMAL_VRAM`; this excerpt does not show the later logic that determines or changes the state. [comfy/model_management.py:45-64]()

`CPUState` distinguishes GPU, CPU, and MPS modes. `get_torch_device()` returns the configured DirectML device when enabled, otherwise selects MPS or CPU where configured, and checks XPU, NPU, and MLU before falling back to the current CUDA device. [comfy/model_management.py:53-56](), [comfy/model_management.py:195-214]()

`get_all_torch_devices()` documents that both NVIDIA and AMD/ROCm GPUs are exposed through `torch.cuda`, and enumerates devices for CUDA, XPU, and NPU in the shown implementation. [comfy/model_management.py:215-230]()

The operations module delegates weight casting to `comfy.model_management.cast_to` through `cast_to_input`; it also contains `cast_modules_with_vbar` for module casting with VBar-related buffer handling. [comfy/ops.py:122-145]()

Sources: [comfy/model_management.py:45-64](), [comfy/model_management.py:195-230](), [comfy/ops.py:122-145]()

### Model Types and Sampling

`ModelType` is an enum used to distinguish prediction and sampling families, including `EPS`, `V_PREDICTION`, `EDM`, `FLOW`, `FLUX`, `FLOW_COSMOS`, and `FLOW_AV`. [comfy/model_base.py:102-115]()

`model_sampling(model_config, model_type)` maps those enum values to sampling and prediction classes, then creates a `ModelSampling` class combining the selected sampling implementation and prediction class. For example, `FLOW` selects `ModelSamplingDiscreteFlow` with `CONST`, while `FLUX` selects `ModelSamplingFlux` with `CONST`. [comfy/model_base.py:118-159]()

`BaseModel` stores its `model_config`, `latent_format`, manual-cast dtype, device, and current patcher reference. [comfy/model_base.py:171-180]()

Sources: [comfy/model_base.py:102-115](), [comfy/model_base.py:118-159](), [comfy/model_base.py:171-180]()

### Attention and GQA

**SDPA** means scaled dot-product attention in this code: `scaled_dot_product_attention` ultimately delegates to PyTorch’s `torch.nn.functional.scaled_dot_product_attention`. On supported CUDA configurations, the module sets a backend priority that includes Flash, cuDNN, efficient, and math attention. [comfy/ops.py:58-63](), [comfy/ops.py:66-105]()

**GQA** means grouped-query attention in the helper names and validation logic. `gqa_repeat_factor` checks key/value head agreement and whether query heads are divisible by key heads; `repeat_kv_for_gqa` repeats key/value tensors when required. [comfy/ops.py:42-56]()

Sources: [comfy/ops.py:42-63](), [comfy/ops.py:66-105]()

### Execution and Caching

`DynamicPrompt` and `ExecutionList` are graph-execution entities imported by `execution.py`; `get_input_data` inspects node inputs and resolves linked inputs against execution context. [execution.py:36-44](), [execution.py:164-184]()

`CacheSet` groups output and object caches. It can initialize a null cache, hierarchical cache, LRU output cache, or RAM-pressure output cache; the default branch initializes the classic hierarchical caches. [execution.py:114-160]()

`IsChangedCache` consults a node’s `fingerprint_inputs` override or legacy `IS_CHANGED` method when available, and stores the result per node. [execution.py:65-106]()

Sources: [execution.py:36-44](), [execution.py:65-106](), [execution.py:114-160](), [execution.py:164-184]()

### Node API and Input Types

`CLIPTextEncode` illustrates a node using `ComfyNodeABC`, `InputTypeDict`, and `IO` symbols imported by `nodes.py`. It declares its input schema with `INPUT_TYPES`, its output type with `RETURN_TYPES`, and its execution method with `FUNCTION = "encode"`. [nodes.py:29-33](), [nodes.py:58-79]()

The execution engine identifies a V3 node by checking whether its class derives from `_ComfyNodeInternal`; for such nodes, it finalizes inputs through `_io.get_finalized_class_inputs`. [execution.py:164-171]()

Sources: [nodes.py:29-33](), [nodes.py:58-79](), [execution.py:48-50](), [execution.py:164-171]()

## Technical Architecture Diagrams

### Workflow Submission: Natural Language Space to Code Entity Space

The diagram maps a user-submitted workflow and its node connections to the server and execution symbols shown in the supplied excerpts. The `/prompt` route is named in the supplied wiki scope, but the route’s handler is not included in the excerpts; the diagram therefore treats `/prompt` as the user-facing submission concept, not as a verified call-site detail. [server.py:8-15](), [execution.py:36-44](), [execution.py:121-160]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        Workflow["Workflow JSON"]
        Connections["Node connections"]
        Submit["Submit prompt"]
    end

    subgraph "Code Entity Space"
        Server["server.py: PromptServer context"]
        Graph["execution.py: DynamicPrompt"]
        List["execution.py: ExecutionList"]
        Inputs["execution.py: get_input_data"]
        Cache["execution.py: CacheSet"]
    end

    Workflow --> Connections
    Connections --> Submit
    Submit --> Server
    Server --> Graph
    Graph --> List
    List --> Inputs
    List --> Cache
```

**Sources:** [server.py:8-15](), [execution.py:36-44](), [execution.py:121-160](), [execution.py:164-184]()

### Prompt Encoding: Natural Language Space to Code Entity Space

This diagram connects a prompt string to the node methods that tokenize and encode it, then to the conditioning type consumed by the sampling subsystem. [nodes.py:58-79](), [comfy/samplers.py:33-116]()

```mermaid
graph LR
    subgraph "Natural Language Space"
        Text["Prompt text"]
        Guidance["Guidance for generation"]
    end

    subgraph "Code Entity Space"
        Encode["nodes.py: CLIPTextEncode.encode"]
        Tokenize["clip.tokenize"]
        Scheduled["clip.encode_from_tokens_scheduled"]
        Type["IO.CONDITIONING"]
        Sampling["comfy/samplers.py: get_area_and_mult"]
    end

    Text --> Encode
    Encode --> Tokenize
    Tokenize --> Scheduled
    Scheduled --> Type
    Type --> Sampling
    Sampling --> Guidance
```

**Sources:** [nodes.py:58-79](), [comfy/samplers.py:33-116]()

### Model and LoRA Patching Lifecycle

The diagram associates model and LoRA concepts with the concrete classes and functions visible in the supplied excerpts. `BaseModel` is shown as the model abstraction; the excerpt establishes that `ModelPatcher` is used to clone and patch models, but does not show the complete checkpoint-loading pipeline. [comfy/model_base.py:171-180](), [comfy/sd.py:110-142](), [comfy/sd.py:145-197]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        Model["Base model"]
        Adapter["LoRA adapter"]
        Patched["Model with adapter behavior"]
    end

    subgraph "Code Entity Space"
        Base["comfy/model_base.py: BaseModel"]
        Load["comfy/sd.py: load_lora_for_models"]
        Convert["comfy.lora_convert.convert_lora"]
        LoadWeights["comfy.lora.load_lora"]
        Patcher["ModelPatcher.clone"]
        Add["ModelPatcher.add_patches"]
        Bypass["load_bypass_lora_for_models"]
        AdapterType["WeightAdapterBase"]
    end

    Model --> Base
    Adapter --> Load
    Load --> Convert
    Convert --> LoadWeights
    LoadWeights --> Patcher
    Patcher --> Add
    Add --> Patched
    Adapter --> Bypass
    Bypass --> AdapterType
```

**Sources:** [comfy/model_base.py:171-180](), [comfy/sd.py:110-142](), [comfy/sd.py:145-197]()

## Glossary Table

| Term | Definition | Code pointer |
|---|---|---|
| **BaseModel** | Model abstraction that stores model configuration, latent format, device, and a current patcher reference. | [comfy/model_base.py:171-180]() |
| **CacheSet** | Execution cache coordinator that selects cache implementations for outputs and objects. | [execution.py:114-160]() |
| **Conditioning** | Encoded guidance data represented by the `IO.CONDITIONING` node type and processed by sampling code. | [nodes.py:58-79](), [comfy/samplers.py:33-116]() |
| **DynamicPrompt** | Runtime graph abstraction imported by the execution engine. | [execution.py:36-44]() |
| **ExecutionList** | Execution scheduling abstraction imported by the execution engine. | [execution.py:36-44]() |
| **GQA** | Grouped-query attention helper logic that validates and expands key/value heads as needed. | [comfy/ops.py:42-56]() |
| **Latent format** | Model-family-specific latent representation selected through a model configuration. | [comfy/model_base.py:171-180](), [comfy/supported_models.py:54-69]() |
| **ModelPatcher** | Model patching abstraction used by LoRA-loading code to clone models and add patches. | [comfy/sd.py:110-142]() |
| **ModelType** | Enum identifying prediction or flow families used to select sampling implementations. | [comfy/model_base.py:102-159]() |
| **SDPA** | Scaled-dot-product attention implementation delegated to PyTorch, with CUDA backend selection where supported. | [comfy/ops.py:58-105]() |
| **V3 node** | Node recognized by the execution engine through `_ComfyNodeInternal`, with inputs finalized through `_io.get_finalized_class_inputs`. | [execution.py:164-171]() |
| **VRAMState** | Enum for memory modes such as `LOW_VRAM`, `NORMAL_VRAM`, and `SHARED`. | [comfy/model_management.py:45-52]() |
| **WeightAdapterBase** | Adapter base type used by the bypass-LoRA path to distinguish adapter patches from regular patches. | [comfy/sd.py:164-179]() |

Sources: [comfy/model_base.py:102-180](), [comfy/supported_models.py:54-69](), [execution.py:36-44](), [execution.py:114-160](), [nodes.py:58-79](), [comfy/samplers.py:33-116](), [comfy/ops.py:42-105](), [comfy/model_management.py:45-52](), [comfy/sd.py:110-179]()

## Additional Notes

- **Execution context:** The engine imports graph, validation, progress, and current-node-context utilities. The supplied excerpts show `get_input_data` resolving links and `IsChangedCache` checking node fingerprints or `IS_CHANGED`; they do not establish the complete execution lifecycle. [execution.py:36-50](), [execution.py:65-106](), [execution.py:164-184]()
- **Node compatibility:** The supplied code includes both an `INPUT_TYPES`-based node declaration and a V3 path that finalizes inputs for `_ComfyNodeInternal` subclasses. [nodes.py:58-79](), [execution.py:164-171]()
- **Model-family coverage:** `supported_models.py` defines model-family classes such as `SD15`; `model_base.py` provides model-type and sampling selection abstractions. [comfy/supported_models.py:54-69](), [comfy/model_base.py:102-159]()

Sources: [execution.py:36-50](), [execution.py:65-106](), [execution.py:164-184](), [nodes.py:58-79](), [comfy/supported_models.py:54-69](), [comfy/model_base.py:102-159]()