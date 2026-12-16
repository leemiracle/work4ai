# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/latest.yaml](.github/workflows/latest.yaml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [api/client.go](api/client.go)
- [api/client_test.go](api/client_test.go)
- [api/types.go](api/types.go)
- [cmd/cmd.go](cmd/cmd.go)
- [cmd/cmd_test.go](cmd/cmd_test.go)
- [cmd/interactive.go](cmd/interactive.go)
- [cmd/interactive_test.go](cmd/interactive_test.go)
- [docs/README.md](docs/README.md)
- [docs/api.md](docs/api.md)
- [docs/cloud.mdx](docs/cloud.mdx)
- [docs/cloud/api.mdx](docs/cloud/api.mdx)
- [docs/cloud/faq.mdx](docs/cloud/faq.mdx)
- [docs/cloud/model-lifecycle.mdx](docs/cloud/model-lifecycle.mdx)
- [docs/cloud/models.mdx](docs/cloud/models.mdx)
- [docs/development.md](docs/development.md)
- [docs/faq.mdx](docs/faq.mdx)
- [llama/server/CMakePresets.json](llama/server/CMakePresets.json)
- [scripts/build_docker.sh](scripts/build_docker.sh)
- [scripts/push_docker.sh](scripts/push_docker.sh)
- [scripts/tag_latest.sh](scripts/tag_latest.sh)
- [server/images.go](server/images.go)
- [server/images_test.go](server/images_test.go)
- [server/routes.go](server/routes.go)
- [server/routes_test.go](server/routes_test.go)

</details>



## Purpose and Scope

This page provides a high-level overview of Ollama's architecture, core components, and how they interact. It introduces the system from user-facing interfaces down to model execution, storage, and hardware abstraction.

Since this is a parent page, high-level summaries are provided below. For detailed information, see the respective child pages:
- **Key Concepts**: Core concepts like models, manifests, blobs, runners, schedulers, KV cache, cloud models, and content-addressable storage. For details, see [Key Concepts](#1.1).
- **System Requirements**: Platform requirements, supported operating systems, GPU requirements, and hardware recommendations. For details, see [System Requirements](#1.2).
- **Command Line Interface**: Comprehensive guide to `ollama` CLI commands and interactive mode features. For details, see [Command Line Interface](#1.3).

Sources: [README.md:1-50](), [server/routes.go:1-117]()

## What is Ollama?

Ollama is a local LLM runtime designed to run large language models on consumer hardware with minimal setup. It serves as both a model manager and an inference server [README.md:7-10](), [server/routes.go:110-116]().

**Core Capabilities**:
- **Model Management**: Pull models from the library, create custom models using `Modelfile` syntax, and manage local storage [README.md:82-86](), [cmd/cmd.go:148-166]().
- **Inference Execution**: Support for text generation (`/api/generate`), chat (`/api/chat`), and embeddings (`/api/embed`) [server/routes.go:110-116](), [api/types.go:62-185](), [docs/api.md:7-18]().
- **Hardware Acceleration**: Automatic detection and utilization of NVIDIA (CUDA), AMD (ROCm), Apple Silicon (Metal), and Vulkan backends [docs/development.md:19-56]().
- **API Compatibility**: Native REST API alongside compatibility layers for OpenAI and Anthropic message formats [docs/api.md:1-18](), [server/routes.go:34-54](), [README.md:58-68]().
- **Cloud Integration**: Support for remote inference via cloud models (using the `:cloud` suffix) and web search integration [server/routes.go:59-67](), [server/images.go:1-38]().

**Architecture Pattern**: Ollama follows a client-server model. The `ollama serve` command starts a background process (the server) that manages model lifecycles and hardware resources. The `ollama` CLI and other applications act as clients communicating over HTTP [api/client.go:36-41](), [server/routes.go:110-116]().

Sources: [README.md:7-40](), [server/routes.go:30-55](), [docs/api.md:1-20](), [docs/development.md:1-56](), [api/client.go:36-41]()

## Core System Components

### System Architecture Diagram
The following diagram bridges the high-level functional areas with specific code entities.

Title: "Ollama System Architecture and Code Entity Mapping"

```mermaid
graph TB
    subgraph ClientInterfaces["Client Interfaces"]
        CLI["cmd/cmd.go"]
        APIClient["api/client.go"]
        TUI["cmd/tui"]
    end
    
    subgraph APILayer["API Layer"]
        Routes["server/routes.go"]
        CloudProxy["internal/cloud"]
    end
    
    subgraph CoreServices["Core Services"]
        Scheduler["server.Scheduler"]
        ModelMgmt["server.Model"]
        Registry["manifest.Manifest"]
    end
    
    subgraph ExecutionLayer["Execution Layer"]
        LlamaServer["llm.LlamaServer"]
        Backends["llama.cpp / MLX"]
    end
    
    subgraph StorageLayer["Storage Layer"]
        Blobs["Content-Addressed Blobs"]
    end
    
    subgraph HardwareLayer["Hardware Layer"]
        Discovery["discover.GetGPUInfo"]
    end
    
    CLI --> Routes
    APIClient --> Routes
    Routes --> CloudProxy
    Routes --> Scheduler
    Routes --> ModelMgmt
    Scheduler --> LlamaServer
    LlamaServer --> Backends
    ModelMgmt --> Registry
    Registry --> Blobs
    Scheduler --> Discovery
```

Sources: [server/routes.go:30-116](), [cmd/cmd.go:1-60](), [server/images.go:66-100](), [api/client.go:36-41]()

**Core Components by Layer**:

| Layer | Component | File Location | Role |
|-------|-----------|---------------|------|
| **CLI** | Command Handlers | [cmd/cmd.go:1-60]() | Processes user commands like `run`, `create`, `pull`. |
| **API** | `Server` | [server/routes.go:110-116]() | Gin-based HTTP server handling `/api/*` and compatibility routes. |
| **Orchestration** | `Scheduler` | [server/routes.go:112]() | Manages the lifecycle of runners, including loading/unloading and VRAM allocation. |
| **Model Logic** | `Model` Struct | [server/images.go:66-100]() | Aggregates manifests, configuration, and layer paths (GGUF, adapters). |
| **Execution** | `LlamaServer` | [server/routes.go:43-55]() | Interface for interacting with the underlying inference backends. |
| **Discovery** | `GetGPUInfo` | [discover/discover.go:1-50]() | Logic for discovering GPU memory and compute capabilities. |

Sources: [server/routes.go:30-116](), [cmd/cmd.go:1-60](), [server/images.go:66-100](), [api/client.go:36-41]()

## High-Level Architecture

### Request Flow
When a user sends a prompt, the request traverses multiple layers to reach the hardware-accelerated runner.

Title: "Request Processing and Runner Scheduling Sequence"

```mermaid
sequenceDiagram
    participant User
    participant CLI as "cmd/cmd.go"
    participant Routes as "server/routes.go"
    participant Sched as "server/routes.go"
    participant Runner as "llm.LlamaServer"
    
    User->>CLI: "ollama run"
    CLI->>Routes: "POST /api/generate"
    Routes->>Routes: "GetModel()"
    Routes->>Sched: "scheduleRunner()"
    Sched->>Sched: "Check loaded runners"
    alt Model not loaded
        Sched->>Sched: "s.sched.getRunner()"
    end
    Sched-->>Routes: "runnerRef"
    Routes->>Runner: "Completion()"
    loop Streaming
        Runner-->>Routes: "Token"
        Routes-->>CLI: "JSON Chunk"
        CLI-->>User: "Display Text"
    end
```

**Key Interactions**:
- **Model Resolution**: The server resolves a name to a manifest and associated blobs via configuration lookups [server/routes.go:69-78]().
- **Runner Allocation**: `scheduleRunner` ensures a model is loaded and ready for inference, handling potential evictions of idle models [server/routes.go:110-116]().
- **Streaming**: Responses are typically streamed as newline-delimited JSON (ndjson) to provide real-time feedback [docs/api.md:30-33](), [api/client.go:170-210]().

Sources: [server/routes.go:69-116](), [api/client.go:170-210](), [docs/api.md:30-41]()

### Model Storage and Naming
Ollama uses a content-addressable storage (CAS) system. Models are defined by a **Manifest** which lists the digests of individual **Blobs** (layers) [server/images.go:66-100]().

- **Naming Convention**: `model:tag` (e.g., `gemma4:latest`). Tags default to `latest` [docs/api.md:22-25]().
- **Layer Types**: A model consists of multiple layers including base weights (GGUF or Safetensors), prompt templates, system messages, and configuration [server/images.go:66-100]().
- **Cloud Models**: Names suffixed with `:cloud` bypass local storage and are routed through a cloud proxy [server/routes.go:59-67](), [server/images.go:1-38]().

Sources: [server/images.go:66-100](), [docs/api.md:22-25](), [server/routes.go:59-67]()

## API Surface

The Ollama server exposes a REST API on port `11434` by default.

- **Native API**: `/api/generate`, `/api/chat`, `/api/embed`, `/api/pull`, `/api/push`, `/api/create`, `/api/tags` [docs/api.md:5-19]().
- **Compatibility Layers**:
  - **OpenAI**: Supports `/v1/chat/completions` and `/v1/embeddings` [server/routes.go:34-55]().
  - **Anthropic**: Supports the Messages API for compatibility with coding assistants [README.md:58-68]().
- **Streaming**: Most generation endpoints support streaming by default, which can be disabled via `stream: false` [api/types.go:86-88](), [docs/api.md:30-33]().

Sources: [docs/api.md:5-19](), [api/types.go:62-185](), [server/routes.go:34-55]()

## Scheduler and Memory Management

The `Scheduler` is responsible for resource management and orchestration [server/routes.go:110-116]().

- **Runner Lifecycle**: It tracks active instances, managing loading states and `keep_alive` durations [server/routes.go:110-116]().
- **Concurrency**: It handles concurrent requests and can manage multiple loaded models if VRAM capacity permits [api/types.go:114-121]().
- **Eviction**: When memory is full, the scheduler unloads least recently used models that have no active requests. Orphaned blobs are eligible for pruning after a grace period [server/images.go:40-43]().

Sources: [server/routes.go:110-116](), [api/types.go:114-121](), [server/images.go:40-43]()

## Summary of Key Features

| Feature | Description |
|---------|-------------|
| **Multi-Platform** | Native support for macOS, Windows, and Linux [README.md:11-35](). |
| **Tool Calling** | Models can interact with external tools via `/api/chat` [api/types.go:156-158](), [server/images.go:45-53](). |
| **Thinking Support** | Integration for reasoning models with specialized thinking output [api/types.go:107-112](), [server/images.go:45-53](). |
| **Multimodal** | Support for vision models that process images alongside text [api/types.go:99-102](), [server/images.go:45-53](). |
| **Image Generation** | Experimental support for diffusion-based image generation models [docs/api.md:1-19](), [server/images.go:53](). |

Sources: [README.md:11-35](), [api/types.go:59-185](), [server/images.go:40-53]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yaml](.golangci.yaml)
- [api/client.go](api/client.go)
- [api/client_test.go](api/client_test.go)
- [api/types.go](api/types.go)
- [cmd/cmd.go](cmd/cmd.go)
- [cmd/cmd_test.go](cmd/cmd_test.go)
- [cmd/interactive.go](cmd/interactive.go)
- [cmd/interactive_test.go](cmd/interactive_test.go)
- [create/qwen35_decision.go](create/qwen35_decision.go)
- [docs/api.md](docs/api.md)
- [manifest/manifest.go](manifest/manifest.go)
- [manifest/manifest_test.go](manifest/manifest_test.go)
- [manifest/paths.go](manifest/paths.go)
- [mlx/stream.go](mlx/stream.go)
- [mlxrunner/cache/cache.go](mlxrunner/cache/cache.go)
- [mlxrunner/score.go](mlxrunner/score.go)
- [mlxrunner/score_hidden_test.go](mlxrunner/score_hidden_test.go)
- [mlxrunner/score_test.go](mlxrunner/score_test.go)
- [server/capabilities_test.go](server/capabilities_test.go)
- [server/gguf_metadata.go](server/gguf_metadata.go)
- [server/images.go](server/images.go)
- [server/images_test.go](server/images_test.go)
- [server/model_list.go](server/model_list.go)
- [server/routes.go](server/routes.go)
- [server/routes_test.go](server/routes_test.go)
- [types/model/config.go](types/model/config.go)
- [types/model/name.go](types/model/name.go)
- [types/model/name_test.go](types/model/name_test.go)

</details>



This page defines the fundamental technical concepts and terminology used throughout the Ollama system. Understanding these entities is essential for navigating the codebase, as they form the foundation for model management, execution, and storage.

## Models and Model Names

A **model** in Ollama is a logical identifier that maps to a collection of layers (blobs) comprising weights, templates, and metadata. In the codebase, model names are parsed into structured representations via `model.ParseName` [types/model/name.go:140-142]() which produce a `model.Name` struct [types/model/name.go:93-99]().

### Model Naming and Parsing

| Component | Default Value | Source |
|-----------|---------------|--------|
| **Host** | `registry.ollama.ai` | [types/model/name.go:39]() |
| **Namespace** | `library` | [types/model/name.go:40]() |
| **Tag** | `latest` | [types/model/name.go:41]() |
| **Protocol** | `https` | [types/model/name.go:43]() |

### Model Naming Logic
```mermaid
graph TD
    Input["Input String: 'registry.ollama.ai/library/llama3:latest'"] --> Parse["model.ParseName()"]
    Parse --> Merge["model.Merge() with model.DefaultName()"]
    Merge --> NameStruct["model.Name struct"]
    
    subgraph "Code Entity: model.Name"
    NameStruct --> Host["Host: 'registry.ollama.ai'"]
    NameStruct --> Namespace["Namespace: 'library'"]
    NameStruct --> Model["Model: 'llama3'"]
    NameStruct --> Tag["Tag: 'latest'"]
    end
```
Sources: [types/model/name.go:38-59](), [types/model/name.go:88-176]()

---

## Content-Addressable Storage (CAS)

Ollama uses a content-addressable storage system where every file is a **blob** identified by its SHA256 digest.

### Manifests and Blobs
- **Manifest**: A JSON structure defined in `manifest.Manifest` that outlines configuration and layer blobs [manifest/manifest.go:43-57](). Manifest lists support multi-runner architectures by grouping runner-specific child manifests.
- **Blob**: The raw binary data for a layer or configuration (e.g., GGUF weights, Safetensors tensors, or JSON configs). Blobs are stored under paths determined by `manifest.BlobsPath` [manifest/manifest_test.go:127-130]().
- **Metadata Cache**: Extracted GGUF or model metadata is cached in a sidecar store to avoid expensive re-parsing on startup [server/gguf_metadata.go:21-39]().

### Data Flow for Storage
```mermaid
graph LR
    subgraph "Registry / Local FS"
    Manifest["manifest.Manifest (JSON)"] --> L1["manifest.Layer: Weights"]
    Manifest --> L2["manifest.Layer: Config"]
    end

    subgraph "Content Addressing"
    L1 --> D1["Digest: sha256:123..."]
    L2 --> D2["Digest: sha256:456..."]
    end

    D1 --> B1["/blobs/sha256-123..."]
    D2 --> B2["/blobs/sha256-456..."]
```
Sources: [manifest/manifest.go:43-57](), [manifest/manifest_test.go:127-130](), [server/gguf_metadata.go:21-39]()

---

## Runners and Execution Backends

A **runner** is the subprocess or library-bound execution environment responsible for loading model weights and driving forward passes, tokenization, scoring, and generation.

### Backends and Runners
- **llama.cpp / LlamaServer**: Vendored backend integrating `llama.cpp` for GGUF model execution across CPU, CUDA, ROCm, and Vulkan devices.
- **MLX Runner**: Apple Silicon-native runner utilizing MLX Go bindings (`mlx/`) and custom thread loops (`mlxthread`) for high-performance generation and prefix caching [mlxrunner/score.go:40-57]().
- **Backend Selection**: Manifest runners (`manifest.RunnerMLX`, `manifest.RunnerGGML`, `manifest.RunnerLlamaCPP`) dictate how the scheduler provisions execution environments [manifest/manifest.go:35-38]().
Sources: [manifest/manifest.go:35-38](), [mlxrunner/score.go:40-57]()

---

## Scheduler and Runner Management

The **scheduler** arbitrates concurrent inference requests, manages model reference counting, dictates session durations, handles VRAM/memory placement, and recovers from out-of-memory (OOM) conditions.

### Key Responsibilities
1. **Runner Lifecycle**: Tracking active model references and ensuring idle runners are gracefully terminated after keep-alive timeouts.
2. **Batching and Scoring**: Coordinating specialized operations like batch prefix scoring (`mlxrunner.scoreRows`) across shared prompt prefixes [mlxrunner/score.go:150]().

Sources: [mlxrunner/score.go:150]()

---

## KV Cache System

The **KV Cache** (Key-Value Cache) optimizes transformer inference by retaining intermediate key and value tensor activations across generation steps.

- **Cache Architectures**: Managed via specialized cache structs (e.g., `cache.KVCache`, `cache.RecurrentCache`, and `cache.HiddenCache`) to support sliding windows, prefix caching, and state restoration during branching evaluations [mlxrunner/score.go:35-38]().
- **Scoring Cache**: Separate cache layers isolate scoring requests from standard generation targets to preserve working context and avoid memory pollution [mlxrunner/score.go:142-150]().
Sources: [mlxrunner/score.go:35-38](), [mlxrunner/score.go:142-150]()

---

## Cloud Models

Ollama supports **Cloud Models** (denoted by suffixes like `:cloud`) which route inference requests through `ollama.com` or configured remote proxy endpoints.

- **Proxy Architecture**: The client and server handle signature generation, authentication challenges, and balance/usage reporting transparently through cloud proxy routes.
Sources: [types/model/name.go:38-59]()

---

## Capabilities and Model Metadata

Models expose functional traits through capabilities recorded in model metadata and configs [server/gguf_metadata.go:30-39]().

| Capability | Identifier | Description |
|------------|----------|-------------|
| **Completion** | `completion` | Standard text generation |
| **Tools** | `tools` | Function execution and tool calling |
| **Vision** | `vision` | Multimodal image and text processing |
| **Embedding** | `embedding` | Text and vector embedding generation |
| **Thinking** | `thinking` | Reasoning token generation and parsing |
| **Decision** | `decision` | System One scoring and decision logic |

Sources: [server/gguf_metadata.go:30-39](), [server/images.go:170-201]()

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [discover/cuda_compat.go](discover/cuda_compat.go)
- [discover/cuda_compat_test.go](discover/cuda_compat_test.go)
- [discover/gpu.go](discover/gpu.go)
- [discover/gpu_darwin.go](discover/gpu_darwin.go)
- [discover/runner.go](discover/runner.go)
- [discover/runner_test.go](discover/runner_test.go)
- [discover/types.go](discover/types.go)
- [docs/docker.mdx](docs/docker.mdx)
- [docs/gpu.mdx](docs/gpu.mdx)
- [docs/import.mdx](docs/import.mdx)
- [docs/linux.mdx](docs/linux.mdx)
- [docs/modelfile.mdx](docs/modelfile.mdx)
- [docs/template.mdx](docs/template.mdx)
- [docs/troubleshooting.mdx](docs/troubleshooting.mdx)
- [docs/windows.mdx](docs/windows.mdx)
- [llm/server_wait_test.go](llm/server_wait_test.go)
- [llm/status.go](llm/status.go)
- [llm/status_test.go](llm/status_test.go)
- [ml/device.go](ml/device.go)
- [ml/device_test.go](ml/device_test.go)

</details>



This document specifies the platform, operating system, hardware, and driver requirements for running and deploying Ollama. It details how the codebase inspects system properties, handles hardware acceleration discovery via the `discover` package, manages memory through `ml` abstractions, and configures runtime installation paths across supported operating systems.

Sources: [docs/gpu.mdx:1-38](), [docs/windows.mdx:11-25](), [discover/runner.go:36-43]()

## Platform and Architecture Detection

Ollama inspects the host platform and architecture at runtime and installation time to resolve appropriate execution binaries and hardware acceleration libraries [scripts/install.sh:34-40](). The `discover` package coordinates hardware inventory tasks across operating systems, querying system memory via `discover.GetSystemInfo()` [discover/gpu.go:21-38]() and enumerating available graphics accelerators via `discover.GPUDevices()` [discover/runner.go:36-43]().

### Platform Discovery Code Mapping

The following diagram associates natural language platform targets with the specific code structures and functions responsible for platform and hardware enumeration.

**Platform Discovery Code Mapping**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        LinuxOS["LinuxOperatingSystem"]
        WindowsOS["WindowsOperatingSystem"]
        MacOS["macOSAppleSiliconOrIntel"]
    end
    
    subgraph "CodeEntitySpace"
        InstallScript["scripts/install.sh"]
        InstallPS1["scripts/install.ps1"]
        GetSysInfo["discover.GetSystemInfo()"]
        GetCPUMem["discover.GetCPUMem()"]
        GPUDevices["discover.GPUDevices()"]
    end

    LinuxOS --> InstallScript
    WindowsOS --> InstallPS1
    MacOS --> GetSysInfo
    GetSysInfo --> GetCPUMem
    MacOS --> GPUDevices
```
Sources: [scripts/install.sh:34-40](), [scripts/install.ps1:48-52](), [discover/gpu.go:21-38](), [discover/runner.go:36-43]()

## Operating System Requirements

### macOS
- **Supported Architectures:** `arm64` (Apple Silicon) and `amd64` (Intel).
- **Backend:** Metal framework for hardware-accelerated tensor operations, utilizing `discover.GetCPUMem()` and Darwin-specific system metrics [discover/gpu_darwin.go:23-29]().
- **Installation:** Managed via `/Applications/Ollama.app` and linked via `/usr/local/bin/ollama` [scripts/install.sh:48-93]().

Sources: [scripts/install.sh:48-93](), [discover/gpu_darwin.go:23-29]()

### Windows
- **Minimum Version:** Windows 10 22H2 or newer (Home or Pro) [docs/windows.mdx:13]().
- **Architectures:** `amd64` (x64) and `arm64` [docs/windows.mdx:13-15]().
- **Installation:** Executed via `OllamaSetup.exe` or `scripts/install.ps1` [scripts/install.ps1:1-40](), storing user binaries in `%LOCALAPPDATA%\Programs\Ollama` and model data in `%HOMEPATH%\.ollama` [docs/windows.mdx:30-41]().

Sources: [docs/windows.mdx:13-41](), [scripts/install.ps1:1-40]()

### Linux
- **Distributions:** Modern Linux distributions via `scripts/install.sh` or manual extraction [scripts/install.sh:96-108](), [docs/linux.mdx:5-25]().
- **Dependencies:** Requires standard POSIX tools (`curl`, `awk`, `grep`, `sed`, `tee`, `xargs`) and `zstd` for package extraction [scripts/install.sh:120-143]().
- **WSL2:** Supported with GPU passthrough; WSL1 is explicitly unsupported [scripts/install.sh:101-108]().

Sources: [scripts/install.sh:96-143](), [docs/linux.mdx:5-25]()

## GPU Requirements and Compatibility Filtering

Ollama utilizes hardware acceleration libraries discovered through runtime probes managed by `discover.GPUDevices` [discover/runner.go:36-43](). Device capability validation is handled by driver-specific routines that populate `ml.DeviceInfo` structs [ml/device.go:28-82]().

### NVIDIA CUDA Compatibility

- **Compute Capability:** Requires compute capability 5.0 or higher [docs/gpu.mdx:5]().
- **Driver Versions:** Requires driver version 550 or newer. Compute capabilities 5.0 through 6.2 require driver version 570 or newer [docs/gpu.mdx:5-7]().
- **Driver Filtering Logic:** The discovery loop evaluates runtime library versions and device capabilities to exclude unsupported or legacy drivers, storing parameters in `ml.DeviceInfo` [discover/runner.go:116-124](), [ml/device.go:28-82]().

Sources: [docs/gpu.mdx:5-7](), [discover/runner.go:116-124](), [ml/device.go:28-82]()

### GPU Device Structure and Validation Code Mapping

The following diagram maps hardware target types to the Go structures and functions within the `discover` and `ml` packages that perform discovery, validation, and metadata extraction.

**GPU Discovery and Device Struct Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NvidiaGPU["NvidiaCUDAHardware"]
        AmdGPU["AMDRoCmHardware"]
        AppleSilicon["AppleMetalHardware"]
    end

    subgraph "CodeEntitySpace"
        GPUDevices["discover.GPUDevices()"]
        DeviceInfo["ml.DeviceInfo"]
        DeviceID["ml.DeviceID"]
        LogDetails["discover.LogDetails()"]
    end

    NvidiaGPU --> GPUDevices
    AmdGPU --> GPUDevices
    AppleSilicon --> GPUDevices
    GPUDevices --> DeviceInfo
    DeviceInfo --> DeviceID
    DeviceInfo --> LogDetails
```
Sources: [discover/runner.go:36-124](), [ml/device.go:16-82](), [discover/types.go:19-46]()

### AMD ROCm and Vulkan
- **ROCm Support:** Requires ROCm v7 driver stack on Linux and Windows [docs/gpu.mdx:65-79]().
- **Vulkan Support:** Integrated as a fallback acceleration backend for AMD and Intel graphics controllers via Vulkan runtimes [docs/gpu.mdx:60](), [docs/docker.mdx:71-78]().

Sources: [docs/gpu.mdx:55-82](), [docs/docker.mdx:71-78]()

## Hardware Recommendations and Memory Sizing

Memory allocation constraints depend on model parameter sizes, quantization levels, and the context window (`num_ctx`) [docs/modelfile.mdx:148](). The `ml.DeviceInfo` struct calculates device-specific memory headroom and minimum overhead requirements via `MinimumMemory()` [ml/device.go:110-115]().

| Model Parameter Size | Minimum System RAM / VRAM | Recommended Hardware Profile |
|----------------------|---------------------------|------------------------------|
| 1B - 4B              | 4 GB                      | Entry-level discrete GPU or Apple M1 |
| 7B - 12B             | 8 GB - 12 GB              | Mid-range GPU (e.g., RTX 3060) or Apple M2 |
| 14B - 20B            | 16 GB - 24 GB             | High-end consumer GPU (e.g., RTX 3090 / 4080) |
| 70B+                 | 48 GB+                    | Multi-GPU workstation or Enterprise Accelerator (A100/H100) |

Sources: [docs/modelfile.mdx:148](), [ml/device.go:110-115]()

## Runtime Environment, Storage, and Memory Management

### File System Paths
- **macOS:** Models, manifests, and blobs reside in `~/.ollama` [docs/windows.mdx:32]().
- **Linux:** System service models are stored under `/usr/share/ollama`, and dynamic libraries in `/usr/lib/ollama` [scripts/install.sh:170](), [docs/linux.mdx:62]().
- **Windows:** User configuration and model weights default to `%HOMEPATH%\.ollama`, with logs in `%LOCALAPPDATA%\Ollama` [docs/windows.mdx:66-71]().

Sources: [scripts/install.sh:170](), [docs/linux.mdx:62](), [docs/windows.mdx:66-71]()

### Environment Variables
- `OLLAMA_MODELS`: Overrides the default model storage directory [docs/windows.mdx:41]().
- `OLLAMA_TMPDIR`: Specifies an alternate path for temporary executable extraction when `/tmp` is mounted with the `noexec` flag [docs/troubleshooting.mdx:78]().
- `OLLAMA_LLM_LIBRARY`: Forces a specific LLM execution library (e.g., `cpu_avx2`, `cpu_avx`) to bypass autodetection failures [docs/troubleshooting.mdx:46-60]().
- `OLLAMA_NO_CLOUD`: Disables cloud proxy routing and remote model features when set to `1`.

Sources: [docs/windows.mdx:41](), [docs/troubleshooting.mdx:46-78]()

### Out-of-Memory (OOM) Handling
When hardware memory limits are exceeded during runtime execution, `llm.IsOutOfMemory()` and related routines in `llm/status.go` inspect stderr outputs from subprocess runner execution to detect memory exhaustion and handle recovery flags [llm/status.go:106-118]().

Sources: [llm/status.go:106-118]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/client.go](api/client.go)
- [api/client_test.go](api/client_test.go)
- [api/types.go](api/types.go)
- [cmd/cmd.go](cmd/cmd.go)
- [cmd/cmd_test.go](cmd/cmd_test.go)
- [cmd/config/config.go](cmd/config/config.go)
- [cmd/config/config_test.go](cmd/config/config_test.go)
- [cmd/editor_unix.go](cmd/editor_unix.go)
- [cmd/editor_windows.go](cmd/editor_windows.go)
- [cmd/interactive.go](cmd/interactive.go)
- [cmd/interactive_test.go](cmd/interactive_test.go)
- [cmd/launch/spinner.go](cmd/launch/spinner.go)
- [cmd/tui/selector.go](cmd/tui/selector.go)
- [cmd/tui/selector_test.go](cmd/tui/selector_test.go)
- [cmd/tui/signin.go](cmd/tui/signin.go)
- [cmd/tui/signin_test.go](cmd/tui/signin_test.go)
- [cmd/tui/spinner.go](cmd/tui/spinner.go)
- [cmd/tui/tui.go](cmd/tui/tui.go)
- [cmd/tui/tui_test.go](cmd/tui/tui_test.go)
- [cmd/tui/welcome.go](cmd/tui/welcome.go)
- [cmd/tui/welcome_test.go](cmd/tui/welcome_test.go)
- [cmd/welcome.go](cmd/welcome.go)
- [cmd/welcome_test.go](cmd/welcome_test.go)
- [create/inventory.go](create/inventory.go)
- [create/phonon.go](create/phonon.go)
- [create/phonon_test.go](create/phonon_test.go)
- [docs/api.md](docs/api.md)
- [docs/capabilities/speech.mdx](docs/capabilities/speech.mdx)
- [docs/cli.mdx](docs/cli.mdx)
- [format/bytes.go](format/bytes.go)
- [mlxrunner/model/phonon/model.go](mlxrunner/model/phonon/model.go)
- [mlxrunner/model/phonon/model_test.go](mlxrunner/model/phonon/model_test.go)
- [progress/bar.go](progress/bar.go)
- [progress/progress.go](progress/progress.go)
- [progress/progress_test.go](progress/progress_test.go)
- [progress/spinner.go](progress/spinner.go)
- [readline/buffer.go](readline/buffer.go)
- [readline/errors.go](readline/errors.go)
- [readline/history.go](readline/history.go)
- [readline/readline.go](readline/readline.go)
- [readline/readline_unix.go](readline/readline_unix.go)
- [readline/readline_windows.go](readline/readline_windows.go)
- [readline/term.go](readline/term.go)
- [readline/term_bsd.go](readline/term_bsd.go)
- [readline/term_linux.go](readline/term_linux.go)
- [readline/term_windows.go](readline/term_windows.go)
- [readline/types.go](readline/types.go)
- [server/images.go](server/images.go)
- [server/images_test.go](server/images_test.go)
- [server/routes.go](server/routes.go)
- [server/routes_test.go](server/routes_test.go)
- [server/speech.go](server/speech.go)
- [types/syncmap/syncmap.go](types/syncmap/syncmap.go)

</details>



This document provides a comprehensive technical guide to Ollama's command-line interface (CLI), covering standard command routing, interactive chat mode mechanics, `readline` terminal input handling, progress reporting pipelines, the TUI launcher architecture, speech/multimodal features, and decision CLI plumbing.

## Overview

The Ollama CLI provides single-command execution, file management, model downloading, and an interactive conversational mode. All CLI commands communicate with the local Ollama server via HTTP API calls through `api.Client` [api/client.go:38-41]().

**Main Commands:**
- `ollama run <model>` — Run and interact with a model [cmd/cmd.go:1-2914]().
- `ollama create <name>` — Create a model from a Modelfile [cmd/cmd.go:212-245]().
- `ollama pull <model>` — Download a model from the registry [cmd/cmd.go:1-2914]().
- `ollama push <model>` — Upload a model to the registry [cmd/cmd.go:1-2914]().
- `ollama list` — List locally available models [cmd/cmd.go:1-2914]().
- `ollama show <model>` — Display model architecture and parameters [cmd/cmd.go:1-2914]().
- `ollama cp <source> <dest>` — Copy an existing model [cmd/cmd.go:1-2914]().
- `ollama rm <model>` — Delete a local model [cmd/cmd.go:1-2914]().
- `ollama serve` — Start the Ollama server process [cmd/cmd.go:1-2914]().
- `ollama launch [integration]` — Launch the TUI menu or a specific integration [cmd/cmd.go:41-43]().
- `ollama signin` — Authenticate with ollama.com for cloud model access [server/routes.go:57-58]().

Sources: [cmd/cmd.go:1-2914](), [server/routes.go:1-100](), [api/client.go:36-86]()

## Interactive Mode Architecture

Interactive mode is entered automatically when executing `ollama run <model>` or running `ollama` without arguments. Multi-turn chat sessions are managed by `generateInteractive` [cmd/interactive.go:34-138]() using raw terminal capabilities provided by `readline.Instance` [readline/readline.go:39-46](), `readline.Buffer` [readline/buffer.go:12-22](), and `readline.History` [readline/history.go:15-22]().

### Interactive Logic Flow and Code Entity Bridge

The following diagram bridges natural language prompt entry and interactive chat commands in user space to the underlying Go code entities (`readline.Instance`, `readline.Buffer`, `History`, and API chat handlers).

Title: "Natural Language to Code Entity Space: Interactive Chat Execution"
```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL_Run["ollama run <model>"] --> NL_Input["User types prompt or /command"]
        NL_Input --> NL_Edit["Press Ctrl+G to edit in $EDITOR"]
        NL_Input --> NL_Multi["Multiline input via \"\"\""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        NL_Run --> InitReadline["readline.New(prompt) <br/> readline/readline.go:48"]
        InitReadline --> NewHist["readline.NewHistory() <br/> readline/history.go"]
        
        NL_Input --> ReadlineExec["Instance.Readline() <br/> readline/readline.go:66"]
        ReadlineExec --> BufAdd["Buffer.Add(r) <br/> readline/buffer.go"]
        BufAdd --> TermRead["Terminal.Read() <br/> readline/readline.go:142"]
        
        NL_Edit --> EditPrompt["ErrEditPrompt / editInExternalEditor <br/> cmd/interactive.go"]
        EditPrompt --> PrefillBuf["Instance.Prefill <br/> readline/readline.go:94"]
        
        NL_Multi --> MultiState["multiline state machine <br/> cmd/interactive.go:135"]
        MultiState --> Accumulate["strings.Builder <br/> cmd/interactive.go:134"]
        
        ReadlineExec --> ParseCmd["Route Command Handler <br/> cmd/interactive.go"]
        ParseCmd --> ChatAPI["chat(cmd, opts) <br/> cmd/interactive.go"]
    end

    NL_Run -.-> CodeEntitySpace
    NL_Input -.-> CodeEntitySpace
```

Sources: [cmd/interactive.go:34-169](), [readline/readline.go:39-142](), [readline/buffer.go:12-22]()

## Interactive Commands

### Session Control Commands

| Command | Description | Implementation |
|---------|-------------|----------------|
| `/set history` | Enable command history | [cmd/interactive.go:60]() |
| `/set nohistory` | Disable command history | [cmd/interactive.go:61]() |
| `/set wordwrap` | Enable word wrapping | [cmd/interactive.go:62]() |
| `/set nowordwrap` | Disable word wrapping | [cmd/interactive.go:63]() |
| `/set verbose` | Show LLM generation statistics | [cmd/interactive.go:66]() |
| `/set quiet` | Hide LLM statistics | [cmd/interactive.go:67]() |
| `/set think` | Enable thinking mode | [cmd/interactive.go:68]() |
| `/set nothink` | Disable thinking mode | [cmd/interactive.go:69]() |
| `/set format json` | Enable JSON response mode | [cmd/interactive.go:64]() |
| `/set noformat` | Disable response formatting | [cmd/interactive.go:65]() |

Sources: [cmd/interactive.go:56-71]()

### Model Information Commands

| Command | Description | Output Details |
|---------|-------------|----------------|
| `/show info` | Display model details | Architecture, parameters, quantization [cmd/cmd_test.go:116-140]() |
| `/show license` | Display model license | License text [cmd/cmd_test.go:1-100]() |
| `/show modelfile` | Display the Modelfile | Complete specification [cmd/cmd.go:148-166]() |
| `/show parameters` | Display model parameters | Parameter values [cmd/cmd_test.go:214-247]() |
| `/show system` | Display system message | Current system prompt [cmd/cmd_test.go:1-100]() |
| `/show template` | Display prompt template | Template formatting string [cmd/cmd.go:148-166]() |

Sources: [cmd/interactive.go:90-99](), [cmd/cmd_test.go:116-247]()

### Parameter Configuration

Parameters can be adjusted dynamically during a session using `/set parameter <name> <value>` [cmd/interactive.go:58]().

**Common Parameters:**
- `seed` — Random number seed for reproducibility [cmd/interactive.go:104]().
- `num_predict` — Maximum tokens to predict [cmd/interactive.go:105]().
- `num_ctx` — Context window size [cmd/interactive.go:109]().
- `temperature` — Sampling temperature [cmd/interactive.go:110]().
- `repeat_penalty` — Repetition penalty strength [cmd/interactive.go:111]().
- `stop` — Set stop sequences (multiple allowed) [cmd/interactive.go:114]().

Sources: [cmd/interactive.go:100-116]()

## Keyboard Shortcuts

The interactive mode uses a custom `readline` engine (`readline.Instance`) with specialized keybindings executed in terminal raw mode [readline/readline.go:39-89]().

| Shortcut | Action | Description |
|----------|--------|-------------|
| **Ctrl+A** | Move to beginning of line | Home [cmd/interactive.go:75]() |
| **Ctrl+E** | Move to end of line | End [cmd/interactive.go:76]() |
| **Alt+B** | Move backward one word | Word left [cmd/interactive.go:77]() |
| **Alt+F** | Move forward one word | Word right [cmd/interactive.go:78]() |
| **Ctrl+K** | Delete sentence after cursor | Kill forward [cmd/interactive.go:79]() |
| **Ctrl+U** | Delete sentence before cursor | Kill backward [cmd/interactive.go:80]() |
| **Ctrl+W** | Delete word before cursor | Delete word [cmd/interactive.go:81]() |
| **Ctrl+L** | Clear the screen | Clear terminal [cmd/interactive.go:83]() |
| **Ctrl+G** | Open external editor | Compose prompt in `$EDITOR` [cmd/interactive.go:84]() |
| **Ctrl+C** | Stop model response | Interrupt / Cancel [cmd/interactive.go:85]() |
| **Ctrl+D** | Exit Ollama | EOF / Bye [cmd/interactive.go:86]() |

Sources: [cmd/interactive.go:73-88](), [readline/readline.go:66-89]()

## Progress Reporting and Rendering

Model downloads, pushes, and pulls utilize the `progress` package to render synchronized progress bars and spinners in the terminal [progress/progress.go:23-44]().

- **`progress.Progress`**: Manages a buffered output loop running on a background ticker (100ms) that prevents terminal flicker using ANSI escape sequences (`\033[?2026h` synchronized output) [progress/progress.go:23-44](), [progress/progress.go:125-163]().
- **`progress.Bar`**: Implements `progress.State` to track transfer byte counts, estimated time remaining, download speed via sliding buckets, and a visual progress bar [progress/progress.go:19-21]().
- **`progress.Spinner`**: Implements `progress.State` for indeterminate operations with animated braille characters [progress/progress.go:19-21]().

### Progress Reporting and Code Entity Bridge

The following diagram bridges natural language progress outputs (e.g., pulling layer blobs) to the corresponding `progress` package code structures.

Title: "Natural Language to Code Entity Space: Progress Reporting Pipeline"
```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL_Pull["ollama pull gemma4"] --> NL_Bar["Terminal progress bar <br/> showing 45% [████░░░░░░] 2.1 GB/4.5 GB"]
        NL_Pull --> NL_Spin["Terminal spinner <br/> retrieving manifest ⠋"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        NL_Bar --> NewBar["progress.NewBar() <br/> progress/progress.go"]
        NewBar --> BarStruct["progress.Bar <br/> progress/progress.go"]
        
        NL_Spin --> NewSpin["progress.NewSpinner() <br/> progress/spinner.go"]
        NewSpin --> SpinStruct["progress.Spinner <br/> progress/spinner.go"]
        
        BarStruct -.- ProgressLoop["progress.Progress <br/> progress/progress.go:23"]
        SpinStruct -.- ProgressLoop
        ProgressLoop --> RenderLoop["Progress.start() ticker <br/> progress/progress.go:150"]
        RenderLoop --> RenderLocked["Progress.renderLocked() <br/> progress/progress.go:117"]
        RenderLocked --> FlushOut["bufio.Writer flush & ANSI Sync <br/> progress/progress.go:123"]
    end

    NL_Bar -.-> CodeEntitySpace
    NL_Spin -.-> CodeEntitySpace
```

Sources: [progress/progress.go:23-163]()

## TUI Launcher Menu and Selector Architecture

The `ollama launch` command (and running `ollama` without arguments) invokes a Bubbletea-based Terminal User Interface (TUI) for model and integration selection [cmd/cmd.go:61-78]().

### TUI and Selector Data Flow

Title: "TUI Launcher and Selector Integration Architecture"
```mermaid
graph TD
    CLI_Entry["ollama launch"] --> InitTUI["cmd.init() Hooks<br/>cmd/cmd.go:62"]
    InitTUI --> SetSelectors["launch.DefaultSingleSelector = runTUISingleSelector"]
    SetSelectors --> StartTUI["tui.SelectSingleWithUpdates()"]
    
    subgraph TUI_Package ["Package: cmd/tui"]
        TModel["tui.model<br/>cmd/tui/tui.go"]
        SModel["tui.selectorModel<br/>cmd/tui/selector.go"]
        RunSignIn["tui.RunSignIn()"]
    end

    subgraph Launch_Package ["Package: cmd/launch"]
        LState["launch.LauncherState<br/>cmd/launch"]
        IPolicy["launch.LaunchPolicy"]
        LRunner["launch.Runner"]
    end

    StartTUI --> TModel
    TModel --> LState
    SModel --> LState
    LState --> LRunner
    StartTUI --> RunSignIn
```

Sources: [cmd/cmd.go:61-91](), [cmd/interactive.go:34-169]()

**Key Launcher Components:**
- **Bubbletea Integration**: The CLI overrides default selectors in `cmd/launch` with TUI implementations using `launch.DefaultSingleSelector` and `launch.DefaultMultiSelector` [cmd/cmd.go:64-78]().
- **Interactive Validation**: Selectors require an interactive terminal and fail in headless mode unless a model is specified [cmd/cmd.go:94-96]().
- **Sign-in Flow**: `launch.DefaultSignIn` uses `tui.RunSignIn` [cmd/cmd.go:80-86]() to handle browser-based authentication for cloud access.

Sources: [cmd/cmd.go:61-115]()

## Multimodal, Speech, and Decision CLI Support

### Multimodal Input
For models with vision capabilities (detected via capabilities checks), the CLI supports file attachments [server/images.go:169-186]().
- Users can include paths to `.jpg`, `.png`, `.webp` images, or `.wav` audio files [cmd/interactive.go:50]().
- The CLI extracts file data and encodes it as base64 for `api.Message` during chat interactions [api/types.go:139-160]().

Sources: [server/images.go:169-186](), [cmd/interactive.go:49-51](), [api/types.go:139-160]()

### Speech Models
Speech models stream synthesized audio directly through system audio playback or write to files when output is redirected [api/types.go:1-196]().
- Handled at the API level via server endpoints and streamed through response handlers [server/routes.go:1-100]().

Sources: [server/routes.go:1-100](), [api/types.go:1-196]()

### Decision Model CLI
When invoking decision models with `--ask`, the CLI plumbing formats structured scoring, choice, or yes/no questions to system endpoints [server/routes.go:88-89]().
- Outputs are rendered as formatted classification probabilities and scores [server/routes_test.go:88-89]().

Sources: [server/routes.go:80-95](), [server/routes_test.go:73-97]()

## Implementation Detail: External Editor

When `Ctrl+G` is pressed in interactive mode, the CLI suspends the `readline` loop and invokes an external editor [cmd/interactive.go:84]().

1.  **Shortcut Trigger**: The `readline` component detects the shortcut and triggers the corresponding action [readline/readline.go:66-89]().
2.  **Execution**: The CLI reads the user's preferred editor from `EDITOR` or `VISUAL` environment variables [cmd/interactive.go:34-169]().
3.  **Prefill**: After editor closure, modified content is read and injected back into the buffer for submission [readline/readline.go:94-112]().

Sources: [cmd/interactive.go:34-169](), [readline/readline.go:66-112]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/client.go](api/client.go)
- [api/client_test.go](api/client_test.go)
- [api/types.go](api/types.go)
- [cmd/cmd.go](cmd/cmd.go)
- [cmd/cmd_test.go](cmd/cmd_test.go)
- [cmd/interactive.go](cmd/interactive.go)
- [cmd/interactive_test.go](cmd/interactive_test.go)
- [docs/api.md](docs/api.md)
- [envconfig/config.go](envconfig/config.go)
- [envconfig/config_test.go](envconfig/config_test.go)
- [llm/server.go](llm/server.go)
- [server/images.go](server/images.go)
- [server/images_test.go](server/images_test.go)
- [server/routes.go](server/routes.go)
- [server/routes_generate_test.go](server/routes_generate_test.go)
- [server/routes_test.go](server/routes_test.go)
- [server/sched.go](server/sched.go)
- [server/sched_test.go](server/sched_test.go)

</details>



This page provides a high-level overview of Ollama's system architecture, covering the layered design from HTTP API endpoints through request scheduling, model execution backends, storage layers, and cloud proxy capabilities.

For deep technical details, see the child pages:
- [HTTP Server and API Layer](#2.1) — Gin-based HTTP server, route handlers, middleware stack, cloud proxy passthrough, and request flow.
- [Request Scheduling and Runner Management](#2.2) — Scheduler role in model loading, runner lifecycle, refcounting, session duration, VRAM placement, OOM retry, and concurrency.
- [Model Execution Pipeline](#2.3) — Inference pipeline from prompt construction and token input through batching, forward passes, sampling, and streaming.
- [Storage and Blob Transfer](#2.4) — Content-addressable storage, manifest structure, blob organization, transfer/ package, and download/upload with auth.

## System Overview

Ollama is organized as a layered Go application where each layer interacts via well-defined interfaces and Go channels.

Title: "High-Level Architecture Component Flow"
```mermaid
graph TB
    subgraph "ClientLayer"
        CLI["cmd.cmd"]
        HTTPAPI["api.Client"]
    end
    
    subgraph "APILayer"
        Routes["server.Server"]
        Middleware["middleware"]
    end
    
    subgraph "OrchestrationLayer"
        Scheduler["server.Scheduler"]
        RunnerRef["server.runnerRef"]
    end
    
    subgraph "ExecutionLayer"
        LlamaServer["llm.LlamaServer"]
        OServer["llm.NewLlamaServerRunner"]
        LServer["llm.NewLlamaServer"]
    end
    
    subgraph "StorageLayer"
        ModelEntity["server.Model"]
        Blobs["envconfig.Models"]
    end
    
    CLI --> Routes
    HTTPAPI --> Routes
    Routes --> Scheduler
    Scheduler --> RunnerRef
    RunnerRef --> LlamaServer
    LlamaServer --> OServer
    LlamaServer --> LServer
    Scheduler --> ModelEntity
    ModelEntity --> Blobs
```

Sources: [server/routes.go:110-116](), [server/sched.go:62-83](), [llm/server.go:58-77](), [server/images.go:66-100]()

### Layer Responsibilities

| Layer | Primary Components | Responsibilities |
|-------|-------------------|------------------|
| **Client** | `cmd/cmd.go`, `api/client.go` | CLI commands, API client requests, TUI management, and streaming response handling [api/client.go:170-248](). |
| **API** | `server/routes.go`, `middleware/` | Route handling via Gin, request validation, cloud proxying, and authentication challenges [server/routes.go:1-54](). |
| **Orchestration** | `server/sched.go` | Model scheduling, runner lifecycle, concurrency control, and GPU/VRAM allocation [server/sched.go:62-83](). |
| **Execution** | `llm/server.go`, `llm/` | Subprocess management, model loading, tokenizer integration, and inference execution [llm/server.go:104-118](). |
| **Storage** | `server/images.go`, `manifest/` | Content-addressable blob storage, manifest parsing, and model capability detection [server/images.go:101-130](). |

Sources: [server/routes.go:34-54](), [server/sched.go:62-83](), [llm/server.go:104-118](), [api/client.go:170-248](), [server/images.go:101-130]()

## HTTP Server and API Layer

The HTTP server is constructed using the Gin web framework inside `server/routes.go`. It registers native Ollama endpoints (`/api/generate`, `/api/chat`, `/api/embeddings`) as well as compatibility layers, handling CORS, error formatting, and cloud model proxying passthrough via `internal/cloud` [server/routes.go:34-54]().

For implementation details, request validation flow, and middleware stacks, see [HTTP Server and API Layer](#2.1).

Sources: [server/routes.go:34-54](), [server/routes.go:110-116]()

## Request Scheduling and Runner Management

The `Scheduler` struct defined in `server/sched.go` manages the queue of inference requests and coordinates runner instantiation. It tracks loaded models via `runnerRef` instances, manages reference counting, enforces concurrency limits, and handles automatic keep-alive expiration timers [server/sched.go:62-83]().

For details on scheduling algorithms, OOM recovery, and session duration management, see [Request Scheduling and Runner Management](#2.2).

Sources: [server/sched.go:62-83](), [server/sched.go:131-146]()

## Model Execution Pipeline

The execution engine abstracts inference runtimes behind the `llm.LlamaServer` interface (`llm/server.go`), dispatching calls to either external `llama-server` binaries for GGUF models or platform-specific runner bindings [llm/server.go:58-77]().

Title: "Execution Subsystem Dispatch Pipeline"
```mermaid
graph LR
    subgraph "LLMPackage"
        LS["llm.LlamaServer"]
        NLR["llm.NewLlamaServerRunner"]
        NLS["llm.NewLlamaServer"]
    end

    subgraph "Backends"
        LC["llama-server"]
        MLX["mlxrunner"]
        IMG["server.images"]
    end

    LS --> NLR
    LS --> NLS
    NLS --> LC
    NLR --> MLX
    NLR --> IMG
```

Sources: [llm/server.go:58-77](), [llm/server.go:104-118](), [server/sched.go:27-27]()

For details on tokenization, batching, forward passes, streaming responses, and sampling, see [Model Execution Pipeline](#2.3).

Sources: [llm/server.go:58-77](), [llm/server.go:104-118]()

## Storage and Blob Transfer

Ollama uses a content-addressable storage (CAS) model residing under the path configured by `envconfig.Models()` (`~/.ollama/models`) [envconfig/config.go:111-124](). Model layers, configurations, and adapters are stored as content-hashed blobs, referenced by JSON manifests [server/images.go:27]().

For details on manifest schemas, blob verification, WWW-Authenticate challenge-response transfer flows, and quantization types, see [Storage and Blob Transfer](#2.4).

Sources: [envconfig/config.go:111-124](), [server/images.go:27](), [server/images.go:66-100]()

---

# Page: HTTP Server and API Layer

# HTTP Server and API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [anthropic/anthropic.go](anthropic/anthropic.go)
- [anthropic/anthropic_test.go](anthropic/anthropic_test.go)
- [anthropic/deferred_tools_test.go](anthropic/deferred_tools_test.go)
- [anthropic/trace.go](anthropic/trace.go)
- [api/client.go](api/client.go)
- [api/client_test.go](api/client_test.go)
- [api/types.go](api/types.go)
- [cmd/cmd.go](cmd/cmd.go)
- [cmd/cmd_test.go](cmd/cmd_test.go)
- [cmd/interactive.go](cmd/interactive.go)
- [cmd/interactive_test.go](cmd/interactive_test.go)
- [docs/api.md](docs/api.md)
- [docs/api/balance.mdx](docs/api/balance.mdx)
- [docs/api/cloud-usage.mdx](docs/api/cloud-usage.mdx)
- [middleware/anthropic.go](middleware/anthropic.go)
- [middleware/anthropic_test.go](middleware/anthropic_test.go)
- [middleware/responses_errors_test.go](middleware/responses_errors_test.go)
- [middleware/responses_web_search_test.go](middleware/responses_web_search_test.go)
- [middleware/test_home_test.go](middleware/test_home_test.go)
- [middleware/web_search.go](middleware/web_search.go)
- [middleware/web_search_test.go](middleware/web_search_test.go)
- [openai/responses_errors.go](openai/responses_errors.go)
- [server/cloud_proxy.go](server/cloud_proxy.go)
- [server/cloud_proxy_anthropic_test.go](server/cloud_proxy_anthropic_test.go)
- [server/cloud_proxy_test.go](server/cloud_proxy_test.go)
- [server/images.go](server/images.go)
- [server/images_test.go](server/images_test.go)
- [server/routes.go](server/routes.go)
- [server/routes_cloud_test.go](server/routes_cloud_test.go)
- [server/routes_remote_test.go](server/routes_remote_test.go)
- [server/routes_reporting_test.go](server/routes_reporting_test.go)
- [server/routes_test.go](server/routes_test.go)
- [server/routes_web_experimental_test.go](server/routes_web_experimental_test.go)

</details>



This document describes Ollama's HTTP server architecture and API layer, including request routing, middleware processing, endpoint handlers, and streaming response mechanisms. The server is built using the Gin web framework and provides native Ollama endpoints, OpenAI-compatible endpoints, and Anthropic-compatible endpoints.

Sources: `[server/routes.go:101-107]()`, `[api/client.go:36-41]()`

## Overview

The HTTP server is the primary interface for all client interactions with Ollama. It exposes REST API endpoints for model management (pull, push, create, delete), inference (generate, chat, embed), and introspection (show, list). The server handles both streaming and non-streaming responses, manages authentication, and provides cross-provider compatibility through a specialized middleware stack.

Sources: `[server/routes.go:101-107]`, `[api/client.go:36-41]()`

## Server Initialization and Core Components

### Server Structure

The `Server` struct encapsulates the HTTP server state and its dependencies:

```go
type Server struct {
	addr          net.Addr
	sched         *Scheduler
	defaultNumCtx int
	requestLogger *inferenceRequestLogger
	modelCaches   *modelCaches
}
```

Key fields:
- `addr`: Network address the server listens on `[server/routes.go:111]()`.
- `sched`: Reference to the `Scheduler` that manages model loading and runner lifecycles `[server/routes.go:112]()`.
- `defaultNumCtx`: Default context window size used if not specified in the request `[server/routes.go:113]()`.
- `requestLogger`: Component for logging inference requests `[server/routes.go:114]()`.
- `modelCaches`: Caches for model information to optimize repeated requests `[server/routes.go:115]()`.

Sources: `[server/routes.go:110-116]()`

### Initialization

The server initializes Gin mode and configures global rendering settings:

```go
func init() {
	switch mode {
	case gin.DebugMode:
	case gin.ReleaseMode:
	case gin.TestMode:
	default:
		mode = gin.DebugMode
	}

	gin.SetMode(mode)

	// Tell renderers to use [img] tags
	renderers.RenderImgTags = true
}
```

Sources: `[server/routes.go:118-131]()`

## Request Routing Architecture

Ollama uses a layered routing approach where middleware intercepts requests to compatibility endpoints (OpenAI/Anthropic) and transforms them into native Ollama API calls or proxies them.

### Route to Entity Mapping

The following diagram bridges the natural language API concepts to the specific Go functions and files that implement them.

```mermaid
graph TD
    subgraph Public_API_Layer
        Native["Native /api/*"]
        OAI["OpenAI /v1/*"]
        Ant["Anthropic /v1/*"]
    end

    subgraph Code_Entities
        GenHandler["GenerateHandler()"]
        ChatHandler["ChatHandler()"]
        EmbedHandler["EmbedHandler()"]
        TagsHandler["ListHandler()"]
        CreateHandler["CreateHandler()"]
        ShowHandler["ShowHandler()"]
        PullHandler["PullHandler()"]
        DeleteHandler["DeleteHandler()"]
        CopyHandler["CopyHandler()"]
        HeartbeatHandler["HeartbeatHandler()"]
        VersionHandler["VersionHandler()"]
    end

    subgraph Compatibility_And_Proxy_Logic
        OAIMid["middleware/openai.go"]
        AntMid["middleware/anthropic.go"]
        CloudMid["server/cloud_proxy.go:cloudPassthroughMiddleware"]
    end

    Native --> GenHandler
    Native --> ChatHandler
    Native --> EmbedHandler
    Native --> TagsHandler
    Native --> CreateHandler
    Native --> ShowHandler
    Native --> PullHandler
    Native --> DeleteHandler
    Native --> CopyHandler
    Native --> HeartbeatHandler
    Native --> VersionHandler

    OAI --> OAIMid
    OAIMid --> ChatHandler

    Ant --> AntMid
    AntMid --> ChatHandler
    
    OAI --> CloudMid
    Ant --> CloudMid
    CloudMid --> Remote["ollama.com"]
```

Sources: `[server/routes.go:1-55]`, `[server/cloud_proxy.go:74-137]()`

## Native Ollama API Endpoints

| Endpoint | Method | Handler Function | Purpose |
|----------|--------|------------------|---------|
| `/api/generate` | POST | `GenerateHandler` | Text completion from prompt |
| `/api/chat` | POST | `ChatHandler` | Interactive chat with history |
| `/api/embed` | POST | `EmbedHandler` | Generate embeddings for text |
| `/api/tags` | GET | `ListHandler` | List local models |
| `/api/show` | POST | `ShowHandler` | Detailed model information |
| `/api/pull` | POST | `PullHandler` | Download model from registry |
| `/api/create` | POST | `CreateHandler` | Create a model from a Modelfile |
| `/api/delete` | DELETE | `DeleteHandler` | Delete a model |
| `/api/copy` | POST | `CopyHandler` | Copy a model |
| `/` | HEAD | `HeartbeatHandler` | Check server status |
| `/api/version` | GET | `VersionHandler` | Get server version |

Sources: `[server/routes.go:1-55]`, `[server/routes_test.go:71-95]()`

## Compatibility Layers and Cloud Proxy

Ollama provides compatibility layers that allow it to act as a drop-in replacement for cloud providers and remote instances.

### OpenAI and Anthropic Compatibility
Middleware intercepts `/v1/` prefix requests. OpenAI's chat completion requests are mapped to Ollama's `api.ChatRequest` `[api/types.go:136-185]()`. For Anthropic, requests are similarly adapted into internal structures via `middleware.AnthropicWriter` `[middleware/anthropic.go:23-30]()`.

### Cloud Proxy Passthrough
If a model name includes a `:cloud` suffix or points to a remote cloud configuration, `cloudPassthroughMiddleware` decompresses zstd payloads if necessary `[server/cloud_proxy.go:74-92]()`, reads the model field, and routes requests via `proxyCloudRequest` to `ollama.com` `[server/cloud_proxy.go:74-137]()`.

The proxy logic handles:
- Request signing using the host's public key `[api/client.go:88-94]()`.
- Header forwarding including `User-Agent` and `X-Ollama-Client-Version` `[server/cloud_proxy.go:203-206]()`.
- Request transformation for normalized model names and target paths via `proxyCloudRequestWithPath` `[server/cloud_proxy.go:117-122]`, `[server/cloud_proxy.go:176-180]()`.

Sources: `[server/cloud_proxy.go:74-184]`, `[api/client.go:88-143]`, `[middleware/anthropic.go:23-30]()`

## Request Processing Flow

The following sequence diagram illustrates the lifecycle of a request from the HTTP layer down to the execution runner.

```mermaid
sequenceDiagram
    participant C as "Client"
    participant H as "Server:GenerateHandler"
    participant S as "Scheduler"
    participant R as "LlamaServer"

    C->>H: "POST /api/generate {model: \"llama3\"}"
    H->>H: "s.modelOptions(model, requestOpts)"
    H->>S: "sched.GetRunner(ctx, model, opts, ...)"
    S-->>H: "Return runnerRef"
    H->>R: "Predict(ctx, req, fn)"
    R-->>H: "Yield Token/Response"
    H-->>C: "HTTP Stream Chunk (NDJSON)"
```

Sources: `[server/routes.go:135-188]`, `[api/client.go:170-221]()`

### 1. Request Parsing & Validation
Handlers bind incoming JSON payloads to internal types like `api.GenerateRequest` and `api.ChatRequest` `[api/types.go:62-185]()`. Options are validated and merged using `modelOptions` where request overrides take precedence over Modelfile options `[server/routes.go:135-173]()`.

Sources: `[server/routes.go:135-188]`, `[api/types.go:62-185]()`

### 2. Runner Scheduling
The request handler interacts with the `Scheduler` to secure a loaded model runner instance, accounting for keep-alive timeouts and VRAM availability `[server/routes.go:110-116]()`.

Sources: `[server/routes.go:110-116]()`

## Prompt Rendering and Truncation

Before dispatching tokens or inference instructions to runners, the API layer renders templates and handles flags such as `DebugRenderOnly` `[api/types.go:124]()`.

### Harmony Parser
For specific model families like `gptoss` or `gpt-oss`, `shouldUseHarmony` evaluates templates for presence of `<|start|>` and `<|end|>` tags to determine formatting paths `[server/routes.go:80-90]()`. `parserNameForModel` determines which parser implementation handles token extraction `[server/routes.go:92-100]()`.

Sources: `[server/routes.go:80-100]`, `[api/types.go:119-124]()`

## Response Handling and Streaming

### NDJSON Streaming
Ollama uses Newline Delimited JSON (NDJSON) for streaming responses. The client's `stream` method reads response bodies line by line utilizing a `bufio.Scanner` with a buffer size up to `maxBufferSize` (8MB) `[api/client.go:170-221]()`.

Sources: `[api/client.go:170-221]()`

### Thinking and Reasoning Support
For reasoning-capable models, capability verification passes through `Model.Capabilities()` which inspects GGUF metadata and configuration parameters `[server/images.go:160-168]()`.

Sources: `[server/images.go:160-168]()`

## Client-Side API Implementation

The `api` package provides a Go `Client` structure mirroring server endpoints `[api/client.go:36-41]()`:

```go
type Client struct {
	base *url.URL
	http *http.Client
}
```

- **do()**: Executes standard request cycles, marshaling JSON payloads and adding authorization signatures derived from environment or host configurations `[api/client.go:96-166]()`.
- **stream()**: Handles NDJSON streams and dispatches chunks to callbacks `[api/client.go:170-267]()`.
- **Authentication**: Signs challenge strings containing method, path, and timestamp metrics `[api/client.go:88-94]()`.

Sources: `[api/client.go:36-166]`, `[api/client.go:170-267]()`

---

# Page: Request Scheduling and Runner Management

# Request Scheduling and Runner Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envconfig/config.go](envconfig/config.go)
- [envconfig/config_test.go](envconfig/config_test.go)
- [llm/server.go](llm/server.go)
- [mlxrunner/cache/rotating.go](mlxrunner/cache/rotating.go)
- [mlxrunner/scheduler.go](mlxrunner/scheduler.go)
- [mlxrunner/scheduler_test.go](mlxrunner/scheduler_test.go)
- [mlxrunner/speculate.go](mlxrunner/speculate.go)
- [mlxrunner/speculate_batch_test.go](mlxrunner/speculate_batch_test.go)
- [mlxrunner/speculate_depth.go](mlxrunner/speculate_depth.go)
- [mlxrunner/speculate_depth_test.go](mlxrunner/speculate_depth_test.go)
- [mlxrunner/speculate_probe_test.go](mlxrunner/speculate_probe_test.go)
- [server/routes_generate_test.go](server/routes_generate_test.go)
- [server/sched.go](server/sched.go)
- [server/sched_test.go](server/sched_test.go)

</details>



## Purpose and Scope

This page describes Ollama's request scheduling system and how it manages model runners. The scheduler is responsible for allocating model inference runners to incoming requests, managing the lifecycle of these runners, and optimizing resource utilization through intelligent loading, unloading, and concurrency control.

The scheduler handles concurrent inference requests, manages VRAM allocations across GPUs, and implements an eviction policy to stay within configured memory limits. It specifically oversees the lifecycle of `llama-server` subprocesses [llm/server.go:106-120]() and execution backends, coordinating synchronization through buffered channels [server/sched.go:64-67]() and mutexes [server/sched.go:69-70]().

Sources: [llm/server.go:1-18](), [server/sched.go:1-30]()

## Architecture Overview

The scheduling system consists of three principal layers: HTTP route handlers that dispatch requests, the `Scheduler` orchestrator that manages model queues and execution state [server/sched.go:63-84](), and the runner implementations complying with the `LlamaServer` interface [llm/server.go:58-77]() that handle underlying hardware execution.

### Core Components and Code Entities

The following diagram maps natural language system components to their corresponding Go code entities within the codebase.

Title: "Scheduler Code Entity Mapping"
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Scheduler["Scheduler Orchestrator"]
        Request["LLM Inference Request"]
        RunnerRef["Runner Reference and State"]
        ServerInterface["LLM Runner Interface"]
    end

    subgraph "Code_Entity_Space"
        CodeSched["type Scheduler struct<br/>server/sched.go:63"]
        CodeReq["type LlmRequest struct<br/>server/sched.go:32"]
        CodeInterface["type LlamaServer interface<br/>llm/server.go:58"]
    end

    Scheduler --> CodeSched
    Request --> CodeReq
    ServerInterface --> CodeInterface
```

Sources: [llm/server.go:58-77](), [server/sched.go:32-84]()

## Request Scheduling Flow

### getRunner Method and Queuing

When an inference request arrives, the HTTP server invokes `getRunner` to acquire a usable model runner instance [server/sched.go:212]().

1.  **Normalization & Validation**: Ensures minimum context sizes (at least 4 tokens, or 2048 tokens for multimodal models with `CapabilityVision`) [server/sched.go:213-219]().
2.  **Context Shift Resolution**: Resolves context shifting behavior based on model compatibility [server/sched.go:172-190]().
3.  **Request Encapsulation**: Packages parameters into an `LlmRequest` struct containing channels `successCh` and `errCh` [server/sched.go:32-61]().
4.  **Fast Path (Already Loaded)**: Checks the `loaded` map under `loadedMu` protection [server/sched.go:69-77](). If the model is already loaded and compatible, reference counting is incremented and returned immediately.
5.  **Pending Queue**: If not loaded, the request is pushed into `pendingReqCh` [server/sched.go:64](). If the queue is saturated, it returns `ErrMaxQueue` [server/sched.go:123]().

Title: "Scheduler Request Flow"
```mermaid
graph TD
    Start["Incoming Request"] --> CheckLoaded["Check loaded map under loadedMu"]
    CheckLoaded --> IsLoaded{"Model loaded and compatible?"}
    
    IsLoaded -->|"Yes"| UseLoaded["Increment refCount and return runner"]
    IsLoaded -->|"No"| CheckQueue{"Pending queue full?"}
    
    CheckQueue -->|"Yes"| ReturnErr["Return ErrMaxQueue"]
    CheckQueue -->|"No"| PushPending["Send request to pendingReqCh"]
    
    PushPending --> ProcPend["processPending loop"]
    ProcPend --> LoadModel["Load model and spawn subprocess"]
```

Sources: [server/sched.go:32-84](), [server/sched.go:123-123](), [server/sched.go:212-221]()

### processPending Loop and Initialization Data Flow

The `processPending` loop serializes model loading and capacity eviction. Because hardware limits allow only one active model loading sequence at a time, `activeLoading` tracks ongoing initialization states [server/sched.go:72-76](). 

The following diagram bridges the high-level model loading concept to the concrete functions invoked during scheduler execution.

Title: "Model Loading Code Entity Mapping"
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Loader["Scheduler Load Trigger"]
        ServerFactory["Llama-Server Subprocess Factory"]
        MetadataReader["GGUF Metadata Reader"]
    end

    subgraph "Code_Entity_Space"
        CodeLoad["Scheduler.load<br/>server/sched.go:138"]
        CodeNewServer["llm.NewLlamaServer<br/>llm/server.go:106"]
        CodeReadModel["gguf.ReadModel<br/>llm/server.go:100"]
    end

    Loader --> CodeLoad
    ServerFactory --> CodeNewServer
    MetadataReader --> CodeReadModel
```

Sources: [llm/server.go:100-118](), [server/sched.go:138-138]()

## Runner Lifecycle Management

### Reference Counting and Session Duration

Each active runner is wrapped in a structure that maintains a reference counter (`refCount`). 

-   **Increment**: Occurs whenever a request reuses an active runner instance.
-   **Decrement**: Occurs when an inference request finishes and returns via `finishedReqCh` [server/sched.go:65]().
-   **Expiration Timer**: When `refCount` drops to zero, a timer is scheduled using the requested `sessionDuration` or `OLLAMA_KEEP_ALIVE` [envconfig/config.go:126-144]().
-   **Immediate Unloading**: If keep-alive is configured to zero, the model unloads immediately upon completion [envconfig/config.go:126-144]().

Sources: [envconfig/config.go:126-144](), [server/sched.go:65-66]()

### Capacity Management and Eviction Priority

Ollama bounds concurrent model execution through `OLLAMA_MAX_LOADED_MODELS` (defaulting to 3 times the number of detected GPUs via `defaultModelsPerGPU`) [server/sched.go:121](). When space must be reclaimed:
1. Runners with `refCount == 0` are targeted first.
2. Runners closest to their session expiration deadline are selected next.
3. Least recently used runners act as the final fallback.

Sources: [server/sched.go:118-122]()

## Model Loading Implementation

### LlamaServer Subprocess Management

Model execution relies on external subprocess binaries communicating over local loopback interfaces. The `LlamaServer` interface abstracts these execution backends [llm/server.go:58-77]():

-   **Process Launch**: Configures process parameters, CLI flags, and environment variables [llm/server.go:106-118]().
-   **Context Verification**: Validates that requested context sizes do not exceed model training limits (`trainCtx := f.KV().ContextLength()`) [llm/server.go:109-114]().
-   **Health Probing**: Polls initialization health endpoints via `WaitUntilRunning()` to verify readiness [llm/server.go:62]().

Sources: [llm/server.go:58-118]()

## Error Handling, OOM Recovery, and Timeouts

-   **Load Timeout**: Bounded by `OLLAMA_LOAD_TIMEOUT` (default 5 minutes) [envconfig/config.go:149-164](). If initialization stalls, the loader aborts.
-   **OOM Retry State**: Requests track `oomRetryAttempted` to prevent infinite loops when a llama-server load crash triggers an eviction-all-and-retry sequence [server/sched.go:41-43]().
-   **Queue Limits**: Exceeding `OLLAMA_MAX_QUEUE` immediately rejects incoming requests with `ErrMaxQueue` [server/sched.go:123]().

Sources: [envconfig/config.go:149-164](), [server/sched.go:41-43](), [server/sched.go:123-123]()

---

# Page: Model Execution Pipeline

# Model Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlxrunner/cache/kvcache.go](mlxrunner/cache/kvcache.go)
- [mlxrunner/cache/lazy_test.go](mlxrunner/cache/lazy_test.go)
- [mlxrunner/client.go](mlxrunner/client.go)
- [mlxrunner/client_test.go](mlxrunner/client_test.go)
- [mlxrunner/embed.go](mlxrunner/embed.go)
- [mlxrunner/evaluation.go](mlxrunner/evaluation.go)
- [mlxrunner/evaluation_test.go](mlxrunner/evaluation_test.go)
- [mlxrunner/media.go](mlxrunner/media.go)
- [mlxrunner/mtp_test.go](mlxrunner/mtp_test.go)
- [mlxrunner/parallel_test.go](mlxrunner/parallel_test.go)
- [mlxrunner/pipeline.go](mlxrunner/pipeline.go)
- [mlxrunner/pipeline_panic_test.go](mlxrunner/pipeline_panic_test.go)
- [mlxrunner/pipeline_test.go](mlxrunner/pipeline_test.go)
- [mlxrunner/prefix_cache.go](mlxrunner/prefix_cache.go)
- [mlxrunner/prefix_cache_shared_test.go](mlxrunner/prefix_cache_shared_test.go)
- [mlxrunner/request_test.go](mlxrunner/request_test.go)
- [mlxrunner/runner.go](mlxrunner/runner.go)
- [model/parsers/inkling2.go](model/parsers/inkling2.go)
- [model/parsers/inkling2_test.go](model/parsers/inkling2_test.go)
- [server/prompt.go](server/prompt.go)
- [server/prompt_test.go](server/prompt_test.go)
- [template/template.go](template/template.go)
- [template/template_test.go](template/template_test.go)

</details>



This page describes the complete inference pipeline from prompt construction and token input through batching, forward passes, sampling, and response streaming in Ollama.

## Pipeline Overview & Architecture

The execution pipeline processes inference requests through discrete stages managed by both the Go server layer (`server.chatPrompt` [server/prompt.go:23-103](), `server.renderPrompt` [server/prompt.go:146-167]()) and the underlying execution backends (`llama-server` subprocess or the native `mlxrunner` package).

Sources: [server/prompt.go:23-103](), [server/prompt.go:146-167]()

## Prompt Construction and Template Rendering

When a generation or chat request arrives, Ollama translates structured messages into a linear prompt string using `server.chatPrompt` [server/prompt.go:23-103]() and `server.renderPrompt` [server/prompt.go:146-167]().

*   **Template Execution**: `template.Template.Execute` [template/template.go:257-285]() converts `api.Message` slices, tools, and options into prompt text via Go's `text/template` engine [template/template.go:145-165]().
*   **Custom Renderers**: Models with specific architectures (such as `inkling2`) invoke specialized rendering pipelines via `renderers.RenderWithRenderer` [server/prompt.go:147-154]() instead of standard Go templates.

### Diagram: Natural Language Space to Code Entity Space (Prompt Construction)
```mermaid
graph TB
    NaturalLanguageMessages["NaturalLanguageMessages"] --> ChatPrompt["server.chatPrompt"]
    ChatPrompt --> RenderPrompt["server.renderPrompt"]
    RenderPrompt --> CustomRenderer["renderers.RenderWithRenderer"]
    RenderPrompt --> TemplateExec["template.Template.Execute"]
    CustomRenderer --> FinalString["RenderedPromptString"]
    TemplateExec --> FinalString
```
Sources: [server/prompt.go:23-103](), [server/prompt.go:146-167](), [template/template.go:145-165](), [template/template.go:257-285]()

## Multimodal Processing and Image Tagging

For multimodal models, `server.imageTaggedMessages` [server/prompt.go:105-144]() handles inline image processing.
*   **Media Data Wrapping**: Images are encapsulated using `llm.NewMediaData` [server/prompt.go:118-119]().
*   **Placeholder Insertion**: Images are inserted into the prompt using `[img-N]` tags [server/prompt.go:127-132]().
*   **Context Truncation**: `server.chatPrompt` [server/prompt.go:35-74]() evaluates context limits, accounting for fixed image token budgets (e.g., `imageNumTokens := 768`) [server/prompt.go:30]().

Sources: [server/prompt.go:30](), [server/prompt.go:35-74](), [server/prompt.go:105-144](), [server/prompt.go:118-119](), [server/prompt.go:127-132]()

## Runner Interaction, Batching, and Prefill

The core execution pipeline relies on execution backends like the native Apple Silicon MLX runner (`mlxrunner.Runner`) [mlxrunner/runner.go:105-126]() or the `llama-server` subprocess wrapper.
*   **Token Preparation**: `Runner.Prepare` [mlxrunner/pipeline.go:99-161]() tokenizes prompt inputs, expands media inputs, validates context lengths, and bounds token generation budgets.
*   **Chunked Prefill**: In the MLX pipeline, `planPrefill` [mlxrunner/pipeline.go:31-52]() and `prefillCursor` [mlxrunner/pipeline.go:177-225]() evaluate prompts in chunks (using `prefillChunkSize` [mlxrunner/pipeline.go:23-25]()), generating periodic cache snapshots to optimize recovery.
*   **Prefix Caching**: `prefixCache.begin` [mlxrunner/prefix_cache.go:103-110]() searches or initializes compressed prefix tries to reuse cached key-value states across chat turns.

### Diagram: Natural Language Space to Code Entity Space (Inference Execution & Streaming)
```mermaid
graph TB
    PromptInput["RenderedPromptString"] --> RunnerPrepare["mlxrunner.Runner.Prepare"]
    RunnerPrepare --> PrefixCache["prefixCache.begin"]
    PrefixCache --> PrefillCursor["mlxrunner.prefillCursor.step"]
    PrefillCursor --> ModelForward["mlx.Eval / Model Forward"]
    ModelForward --> Sampler["sample.Sampler"]
    Sampler --> SSEStream["Streaming Response Output"]
```
Sources: [mlxrunner/pipeline.go:23-25](), [mlxrunner/pipeline.go:31-52](), [mlxrunner/pipeline.go:99-161](), [mlxrunner/pipeline.go:177-225](), [mlxrunner/runner.go:105-126](), [mlxrunner/prefix_cache.go:103-110]()

## Sampling, Grammar Constraints, and Response Streaming

Responses from execution backends are streamed back enforcing sampling rules and structural grammars.
*   **Grammar Compilation**: `requestGrammar` [mlxrunner/client.go:164-207]() compiles JSON schemas and thinking block constraints into structural tagging engines for token-level filtering.
*   **Stream Parsers**: Specialized parsers like `parsers.inkling2Parser` [model/parsers/inkling2.go:67-74]() handle stream chunk formatting, distinguishing between thought blocks, text outputs, and tool calls using `StructuredOutputFrames` [model/parsers/inkling2.go:98-127]().

Sources: [mlxrunner/client.go:164-207](), [model/parsers/inkling2.go:67-74](), [model/parsers/inkling2.go:98-127]()

---

# Page: Storage and Blob Transfer

# Storage and Blob Transfer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auth/auth.go](auth/auth.go)
- [create/qwen35_decision.go](create/qwen35_decision.go)
- [manifest/manifest.go](manifest/manifest.go)
- [manifest/manifest_test.go](manifest/manifest_test.go)
- [manifest/paths.go](manifest/paths.go)
- [mlx/stream.go](mlx/stream.go)
- [mlxrunner/cache/cache.go](mlxrunner/cache/cache.go)
- [mlxrunner/score.go](mlxrunner/score.go)
- [mlxrunner/score_hidden_test.go](mlxrunner/score_hidden_test.go)
- [mlxrunner/score_test.go](mlxrunner/score_test.go)
- [server/auth.go](server/auth.go)
- [server/auth_test.go](server/auth_test.go)
- [server/capabilities_test.go](server/capabilities_test.go)
- [server/download.go](server/download.go)
- [server/download_test.go](server/download_test.go)
- [server/gguf_metadata.go](server/gguf_metadata.go)
- [server/model_list.go](server/model_list.go)
- [server/upload.go](server/upload.go)
- [transfer/download.go](transfer/download.go)
- [transfer/redirect.go](transfer/redirect.go)
- [transfer/redirect_test.go](transfer/redirect_test.go)
- [transfer/sparse_other.go](transfer/sparse_other.go)
- [transfer/sparse_windows.go](transfer/sparse_windows.go)
- [transfer/transfer.go](transfer/transfer.go)
- [transfer/transfer_test.go](transfer/transfer_test.go)
- [transfer/upload.go](transfer/upload.go)
- [types/errtypes/errtypes.go](types/errtypes/errtypes.go)
- [types/model/config.go](types/model/config.go)

</details>



This document details Ollama's content-addressable storage system and blob transfer mechanisms. It covers manifest-based model organization, binary blob storage, concurrent download and upload protocols implemented in `server/download.go` and `server/upload.go`, registry authentication via Ed25519 signatures (`server/auth.go`, `auth/auth.go`), sparse file optimizations, and security hardening against Server-Side Request Forgery (SSRF) during blob redirects (`transfer/redirect.go`).

Sources: [server/download.go:1-273](), [server/upload.go:1-262](), [server/auth.go:1-100](), [transfer/redirect.go:1-192]()

---

## Storage Architecture and Manifest Structure

Ollama uses a content-addressed storage system where model components are stored as immutable blobs identified by SHA256 digests. Storage is organized into primary directories managed by the `manifest` package:

| Directory | Purpose | Content |
|-----------|---------|---------|
| `manifests-v2/` and `manifests/` | Model metadata | JSON manifests describing model composition and references [manifest/paths.go:23-24]() |
| `blobs/` | Binary content | Model weights, templates, parameters, and configuration [manifest/paths.go:109-110]() |

Each model is defined by a `Manifest` structure [manifest/manifest.go:43-57](). Manifests are resolved to digests and stored in the blob store to ensure they are fully addressable by digest [manifest/manifest_test.go:93-138](). The `manifest` package provides functions to locate these files, such as `manifest.BlobsPath(digest)` [server/upload.go:56-59]().

### Manifest Structure
A manifest contains a configuration layer (`Config`) and a list of layers (`Layers`) referencing underlying blobs (weights, templates, manifests lists). Each layer specifies a `Digest` (SHA256 hash), a `MediaType`, and a `Size` [manifest/manifest.go:43-57]().

### Storage Organization Diagram

```mermaid
graph TB
    subgraph "Natural Language Space"
        ModelStorage[""Model Storage System""]
        ManifestMeta[""Manifest Metadata""]
        BlobStore[""Content-Addressed Blobs""]
    end

    subgraph "Code Entity Space"
        ManifestPkg[""manifest package (manifest/manifest.go)""]
        PathPkg[""manifest paths (manifest/paths.go)""]
        ManifestStruct[""manifest.Manifest struct""]
        LayerStruct[""manifest.Layer struct""]
        BlobsPathFunc[""manifest.BlobsPath()""]
        V2PathFunc[""manifest.V2PathForName()""]
    end

    ModelStorage --> ManifestPkg
    ModelStorage --> PathPkg
    ManifestMeta --> ManifestStruct
    ManifestMeta --> LayerStruct
    PathPkg --> V2PathFunc
    BlobStore --> BlobsPathFunc
    ManifestStruct -.uses.-> LayerStruct
```

Sources: [manifest/manifest.go:43-57](), [manifest/paths.go:23-28](), [server/upload.go:56-59]()

---

## Blob Download System and Redirection Safety

The blob download system (`server/download.go`) implements concurrent, resumable downloads with automatic retry logic and stall detection. Downloads are partitioned into multiple parallel parts.

### Download Configuration
Downloads are divided into a maximum of 16 parts, with individual part sizes constrained between 100 MB and 1000 MB [server/download.go:100-104]().

```go
const (
	numDownloadParts          = 16
	minDownloadPartSize int64 = 100 * format.MegaByte
	maxDownloadPartSize int64 = 1000 * format.MegaByte
)
```

### Download Data Structures
The `blobDownload` struct manages the overall download lifecycle, tracking completion progress across multiple `blobDownloadPart` instances [server/download.go:42-68]().

### Security and SSRF Prevention in Redirects
When registries respond with HTTP redirect locations (e.g., pointing to CDN endpoints), Ollama validates the redirect target through `transfer.ValidateRedirectTarget` [transfer/redirect.go:160-191](). This enforces:
- **Scheme Validation**: Prevents HTTPS-to-HTTP downgrades [transfer/redirect.go:116-130]().
- **IP Blocklists**: Blocks private IP ranges, loopback addresses, link-local addresses, and cloud metadata endpoints (e.g., `169.254.169.254`) unless `AllowPrivateHosts` is explicitly enabled [transfer/redirect.go:47-109]().
- **Allowed Hosts**: Trusted registry CDN domains (`ollama.com`, `huggingface.co`, `cloudflarestorage.com`) are permitted without explicit local DNS resolution overhead [transfer/redirect.go:137-152]().

### Concurrent Download Flow

```mermaid
sequenceDiagram
    participant Client as ""server/download.go (blobDownload)""
    participant Manager as ""server/download.go (blobDownloadManager)""
    participant Registry as ""Remote Registry / CDN""

    Client->>Manager: LoadOrStore(digest)
    alt New Download
        Client->>Registry: HEAD request for total size
        Registry-->>Client: Content-Length header
        Client->>Client: Prepare() partition parts
        Client->>Client: Run() open partial file and set sparse
        par Concurrent Part Downloads
            Client->>Registry: GET range request with redirect policy
            Registry-->>Client: Byte stream chunk
            Client->>Client: blobDownloadPart.Write()
        end
    end
```

Sources: [server/download.go:40-68](), [server/download.go:100-186](), [server/download.go:219-272](), [transfer/redirect.go:1-192]()

---

## Blob Upload System

The upload system (`server/upload.go`) supports concurrent multi-part chunk uploads and cross-repository blob mounting to minimize redundant bandwidth consumption.

### Upload Data Structures
The `blobUpload` struct embeds `manifest.Layer` and tracks total bytes, completion state using `atomic.Int64`, active parts (`[]blobUploadPart`), and synchronization channels like `nextURL` [server/upload.go:30-47]().

### Upload Process Flow
1. **Initiation & Mount**: `blobUpload.Prepare` issues a POST request, attaching `mount` and `from` query parameters if cross-repository mounting is eligible [server/upload.go:55-66](). If the registry responds with `201 Created`, the blob is successfully mounted without uploading payload data [server/upload.go:88-92]().
2. **Multi-Part Chunking**: If mounting is not supported, the file is sliced into parts (100 MB to 1000 MB) [server/upload.go:94-100]().
3. **Patch & Commit**: `blobUpload.Run` spawns worker goroutines up to `numUploadParts` (16) via an `errgroup` to push chunks using `HTTP PATCH` with `Content-Range` headers [server/upload.go:129-176](). Once completed, an `HTTP PUT` commit request is sent containing the final digest and an MD5-based `etag` [server/upload.go:184-212]().

Sources: [server/upload.go:30-47](), [server/upload.go:55-125](), [server/upload.go:129-216]()

---

## Registry Authentication

Ollama implements a registry challenge-response flow utilizing Ed25519 keys for request signing (`server/auth.go`, `auth/auth.go`).

1. **Challenge**: Unauthenticated requests to registries trigger a `401 Unauthorized` response with a `WWW-Authenticate` header providing a `realm`, `service`, and `scope` [server/auth.go:22-26]().
2. **Key Signing**: The `auth.Sign` function reads the local Ed25519 private key from `~/.ollama/id_ed25519` and signs the encoded request parameters [auth/auth.go:53-85]().
3. **Token Acquisition**: `getAuthorizationToken` submits the signed request to the authentication realm URL to retrieve an `api.TokenResponse` Bearer token [server/auth.go:53-100]().

### Authentication Flow Diagram

```mermaid
graph TB
    subgraph "Natural Language Space"
        AuthChallenge[""Registry Challenge (401 Unauthorized)""]
        KeySigning[""Ed25519 Private Key Signing""]
        TokenAcquisition[""Bearer Token Acquisition""]
    end

    subgraph "Code Entity Space"
        ChallengeStruct[""server.registryChallenge struct""]
        SignFunc[""auth.Sign()""]
        GetTokenFunc[""server.getAuthorizationToken()""]
        TokenResp[""api.TokenResponse struct""]
    end

    AuthChallenge --> ChallengeStruct
    KeySigning --> SignFunc
    TokenAcquisition --> GetTokenFunc
    GetTokenFunc --> TokenResp
    SignFunc -.uses.-> KeySigning
```

Sources: [server/auth.go:22-100](), [auth/auth.go:53-85]()

---

## Sparse File Optimization and Error Handling

To avoid consuming full disk allocation immediately for multi-gigabyte model weights, Ollama configures downloaded files as sparse files:

- **Windows**: Utilizes `windows.FSCTL_SET_SPARSE` via `DeviceIoControl` through helper routines [server/download.go:228]() (`server/sparse_windows.go`).
- **Non-Windows**: Handled via standard file creation and truncation on Unix-like filesystems [server/download.go:229-230]() (`server/sparse_common.go`).

### Retry and Backoff Strategies
Both downloads and uploads implement robust backoff and recovery strategies to handle transient network interruptions:
- **Download Backoff**: Uses an $n^2$ multiplier timer (`newBackoff`) scaled with random jitter to prevent thundering herd issues [server/download.go:193-216]().
- **Upload Backoff**: Uses exponential delays (`math.Pow(2, try)`) across attempts [server/upload.go:155-165]().
- **Retry Limits**: Both systems enforce a maximum retry threshold (`maxRetries = 6`) [server/download.go:32](), [server/upload.go:155]().
- **Stall Detection**: Downloads monitor chunk throughput with a watchdog timer (`downloadStallTimeout = 30 * time.Second`), throwing `errPartStalled` if progress halts [server/download.go:36-37](), [server/download.go:106]().

Sources: [server/download.go:31-38](), [server/download.go:106](), [server/download.go:193-230](), [server/upload.go:155-172]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/client.go](api/client.go)
- [api/client_test.go](api/client_test.go)
- [api/types.go](api/types.go)
- [cmd/cmd.go](cmd/cmd.go)
- [cmd/cmd_test.go](cmd/cmd_test.go)
- [cmd/interactive.go](cmd/interactive.go)
- [cmd/interactive_test.go](cmd/interactive_test.go)
- [docs/api.md](docs/api.md)
- [docs/api/introduction.mdx](docs/api/introduction.mdx)
- [docs/capabilities/decision.mdx](docs/capabilities/decision.mdx)
- [docs/openapi.yaml](docs/openapi.yaml)
- [server/images.go](server/images.go)
- [server/images_test.go](server/images_test.go)
- [server/routes.go](server/routes.go)
- [server/routes_test.go](server/routes_test.go)

</details>



## Purpose and Scope

This page is a high-level guide to Ollama’s HTTP API: native model and inference endpoints, compatibility layers, and authentication. It connects each area to a child page for endpoint schemas and implementation details. The Go `api` package provides client-side access to the service, and `api/types.go` defines request types such as `GenerateRequest` and `ChatRequest`. [api/client.go:1-5](), [api/types.go:62-68](), [api/types.go:138-147]()

Sources: [api/client.go:1-5](), [api/types.go:62-68](), [api/types.go:138-147]()

## API Overview

Ollama’s server package uses Gin, and its `Server` type holds the scheduler and request-related state. The API includes native inference and model-management areas, compatibility APIs, and the System One decision endpoint; the child pages below cover each area. [server/routes.go:29-46](), [server/routes.go:108-116](), [server/routes_test.go:73-89]()

The client sends JSON requests and can consume streaming responses. Its `do` method sets JSON headers, while `stream` requests NDJSON and scans the response incrementally. [api/client.go:96-166](), [api/client.go:170-221]()

**Diagram: API concepts mapped to code entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Caller["API caller"]
        Inference["Text generation or chat"]
        Decisions["Decision questions"]
    end

    subgraph "Code Entity Space"
        Client["api.Client"]
        GenerateRequest["api.GenerateRequest"]
        ChatRequest["api.ChatRequest"]
        GenerateHandler["Server.GenerateHandler"]
        ChatHandler["Server.ChatHandler"]
        SystemOneHandler["Server.SystemOneHandler"]
    end

    Caller --> Client
    Inference --> GenerateRequest
    Inference --> ChatRequest
    Client --> GenerateHandler
    Client --> ChatHandler
    Decisions --> SystemOneHandler
```

Sources: [api/client.go:36-41](), [api/types.go:62-68](), [api/types.go:138-147](), [server/routes_test.go:73-89]()

## Request and Response Conventions

- **Base URL**: The client can be configured from `OLLAMA_HOST`; the API documentation describes the local server default as `http://localhost:11434`. [api/client.go:65-79](), [docs/openapi.yaml:10-13]()
- **Content types**: The client sets `Content-Type: application/json` for requests. Non-streaming calls request JSON; streaming calls request `application/x-ndjson`. [api/client.go:132-139](), [api/client.go:198-205]()
- **Streaming**: The API documentation describes streaming JSON responses and notes that supported endpoints can return a single object when `stream` is false. [docs/api.md:30-32]()
- **Durations**: The API documentation states that durations are returned in nanoseconds. [docs/api.md:26-28]()
- **Model names**: Names use a `model:tag` convention; a namespace may also be present, and the tag may be omitted. [docs/api.md:22-25]()

Sources: [api/client.go:65-79](), [api/client.go:132-139](), [api/client.go:198-205](), [docs/api.md:22-32](), [docs/openapi.yaml:10-13]()

## Model Management API

For details on model creation, pull, push, copy, delete, and listing—including schemas—see [Model Management API](#3.1). The API documentation lists these operations alongside inference and model-information endpoints. [docs/api.md:5-18]()

Sources: [docs/api.md:5-18]()

## Generation and Chat API

For `/api/generate` and `/api/chat`, including streaming, message formats, thinking, log probabilities, and response fields, see [Generation and Chat API](#3.2). The request types expose options such as `Think`, `Logprobs`, and `TopLogprobs`; generation also accepts a prompt and optional images. [api/types.go:62-135](), [api/types.go:138-187]()

**Diagram: Inference requests mapped to code entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Prompt["Prompt completion"]
        Conversation["Chat conversation"]
    end

    subgraph "Code Entity Space"
        GenerateRequest["api.GenerateRequest"]
        ChatRequest["api.ChatRequest"]
        GenerateHandler["Server.GenerateHandler"]
        ChatHandler["Server.ChatHandler"]
        Stream["Client.stream"]
    end

    Prompt --> GenerateRequest
    Conversation --> ChatRequest
    GenerateRequest --> GenerateHandler
    ChatRequest --> ChatHandler
    GenerateHandler --> Stream
    ChatHandler --> Stream
```

Sources: [api/types.go:62-135](), [api/types.go:138-187](), [api/client.go:170-221](), [server/routes_test.go:73-89]()

## Embedding API

For `/api/embed`, including text and multimodal inputs, truncation, and normalization, see [Embedding API](#3.3). The server tests exercise `EmbedHandler` with an `api.EmbedRequest`; the API documentation also lists embedding generation as an endpoint. [server/routes_test.go:73-89](), [docs/api.md:5-18]()

Sources: [server/routes_test.go:73-89](), [docs/api.md:5-18]()

## OpenAI Compatibility Layer

For OpenAI-compatible endpoints, request transformation, response compaction, and streaming, see [OpenAI Compatibility Layer](#3.4). The supplied API documentation identifies native endpoints; consult the child page for the compatibility layer’s endpoint and behavior details.

Sources: [docs/api.md:5-18]()

## Anthropic Compatibility Layer

For Anthropic Messages API compatibility—including thinking blocks, tool calling, web search, and streaming—see [Anthropic Compatibility Layer](#3.5). The supplied code excerpts establish the broader server and client API context but do not show the Anthropic route implementation.

Sources: [server/routes.go:29-46](), [api/client.go:36-41]()

## Authentication and API Keys

For `ollama signin`, SSH key signing, API keys, and `OLLAMA_API_KEY`, see [Authentication and API Keys](#3.6). The client signs a timestamped challenge when authentication is enabled or when its destination hostname is `ollama.com`, and sends the resulting token in the `Authorization` header. [api/client.go:88-94](), [api/client.go:116-143]()

Sources: [api/client.go:88-94](), [api/client.go:116-143]()

## Decision and Scoring API (System One)

For `/v1/systemone`, the `decision/` package, and choice, score, and noul question types, see [Decision and Scoring API (System One)](#3.7). The server test suite exercises `SystemOneHandler`, and the decision capability documentation describes the endpoint’s classification and scoring use cases. [server/routes_test.go:73-89](), [docs/capabilities/decision.mdx:5-6](), [docs/capabilities/decision.mdx:71-110]()

Sources: [server/routes_test.go:73-89](), [docs/capabilities/decision.mdx:5-6](), [docs/capabilities/decision.mdx:71-110]()

---

# Page: Model Management API

# Model Management API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/client.go](api/client.go)
- [api/client_test.go](api/client_test.go)
- [api/types.go](api/types.go)
- [cmd/cmd.go](cmd/cmd.go)
- [cmd/cmd_test.go](cmd/cmd_test.go)
- [cmd/interactive.go](cmd/interactive.go)
- [cmd/interactive_test.go](cmd/interactive_test.go)
- [docs/api.md](docs/api.md)
- [parser/expandpath_test.go](parser/expandpath_test.go)
- [parser/parser.go](parser/parser.go)
- [parser/parser_test.go](parser/parser_test.go)
- [server/create.go](server/create.go)
- [server/images.go](server/images.go)
- [server/images_test.go](server/images_test.go)
- [server/model.go](server/model.go)
- [server/model_caches.go](server/model_caches.go)
- [server/model_recommendations.go](server/model_recommendations.go)
- [server/model_recommendations_test.go](server/model_recommendations_test.go)
- [server/model_show_cache.go](server/model_show_cache.go)
- [server/model_show_cache_test.go](server/model_show_cache_test.go)
- [server/routes.go](server/routes.go)
- [server/routes_create_test.go](server/routes_create_test.go)
- [server/routes_delete_test.go](server/routes_delete_test.go)
- [server/routes_list_test.go](server/routes_list_test.go)
- [server/routes_test.go](server/routes_test.go)

</details>



This page documents the REST API endpoints for managing models in Ollama, including pulling models from registries, pushing models to registries, listing local models, creating custom models, and performing other model lifecycle operations.

For information about text generation and chat APIs, see [3.2 Generation and Chat API](). For embedding generation, see [3.3 Embedding API](). For OpenAI-compatible endpoints, see [3.4 OpenAI Compatibility Layer]().

## Overview

The Model Management API provides HTTP endpoints for all model lifecycle operations. These endpoints are implemented as HTTP handlers in the `server` package [server/routes.go:110-116]() and support both streaming and non-streaming responses depending on the operation. The API uses standard HTTP methods and JSON for request/response bodies.

### Endpoint Categories

The model management endpoints fall into several categories:

| Category | Endpoints | Purpose |
|----------|-----------|---------|
| **Registry Operations** | `POST /api/pull`, `POST /api/push` | Download/upload models from/to registries |
| **Local Management** | `GET /api/tags`, `POST /api/show`, `DELETE /api/delete`, `POST /api/copy` | Manage locally stored models |
| **Model Creation** | `POST /api/create`, `HEAD /api/blobs/:digest`, `POST /api/blobs/:digest` | Create custom models and upload/verify files |

Sources: [server/routes.go:110-116](), [server/model.go:27-97]()

## API Endpoint Mapping

Title: "ModelManagementRouteToHandlerMapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
        POST_pull["POST /api/pull"]
        POST_push["POST /api/push"]
        GET_tags["GET /api/tags"]
        POST_show["POST /api/show"]
        DELETE_delete["DELETE /api/delete"]
        POST_create["POST /api/create"]
        POST_copy["POST /api/copy"]
        HEAD_blob["HEAD /api/blobs/:digest"]
        POST_blob["POST /api/blobs/:digest"]
    end

    subgraph "Code Entity Space"
        PullHandler["server.PullHandler"]
        PushHandler["server.PushHandler"]
        ListHandler["server.ListHandler"]
        ShowHandler["server.ShowHandler"]
        DeleteHandler["server.DeleteHandler"]
        CreateHandler["server.CreateHandler"]
        CopyHandler["server.CopyHandler"]
        HeadBlobHandler["server.HeadBlobHandler"]
        CreateBlobHandler["server.CreateBlobHandler"]
    end

    subgraph "Core Logic Space"
        PullModel["server.PullModel"]
        PushModel["server.PushModel"]
        GetModel["server.GetModel"]
        ParseNamedManifest["manifest.ParseNamedManifest"]
        CopyModel["server.CopyModel"]
        BlobsPath["manifest.BlobsPath"]
    end

    POST_pull --> PullHandler
    POST_push --> PushHandler
    GET_tags --> ListHandler
    POST_show --> ShowHandler
    DELETE_delete --> DeleteHandler
    POST_create --> CreateHandler
    POST_copy --> CopyHandler
    HEAD_blob --> HeadBlobHandler
    POST_blob --> CreateBlobHandler

    PullHandler --> PullModel
    PushHandler --> PushModel
    ShowHandler --> GetModel
    DeleteHandler --> ParseNamedManifest
    CopyHandler --> CopyModel
    HeadBlobHandler --> BlobsPath
    CreateBlobHandler --> BlobsPath
```

Sources: [server/routes.go:110-116](), [server/model.go:27-97]()

## Registry Operations

### Pull Model

Downloads a model from a registry with progress tracking.

* **Endpoint:** `POST /api/pull`
* **Request Type:** `api.PullRequest`
* **Response Type:** `api.ProgressResponse` (streaming NDJSON)

The pull handler processes registry requests by parsing and validating the target model reference, establishing a connection with the remote registry, streaming manifest layers, and saving blobs into content-addressable local storage.

Sources: [server/model.go:27-35]()

### Push Model

Uploads a local model to a registry with progress tracking.

* **Endpoint:** `POST /api/push`
* **Request Type:** `api.PushRequest`
* **Response Type:** `api.ProgressResponse` (streaming NDJSON)

The push handler validates that the requested model exists locally before authenticating against the remote registry and uploading manifest and blob layers.

Sources: [server/images.go:57-65]()

## Local Model Management

### List Models

Retrieves all locally available models.

* **Endpoint:** `GET /api/tags`
* **Response Type:** `api.ListResponse`

The list handler discovers local model manifests, extracts configuration details from `model.ConfigV2`, handles manifest lists as separate rows, and sorts models by modification time.

Sources: [server/model.go:27-57]()

### Show Model Information

Retrieves detailed metadata about a specific model.

* **Endpoint:** `POST /api/show`
* **Request Type:** `api.ShowRequest`

The show handler loads the model representation, builds a `parser.Modelfile` projection, and evaluates model capabilities such as vision, tool calling, and thinking support.

Sources: [server/images.go:161-201]()

### Delete Model

Removes a model manifest and unreferenced blobs.

* **Endpoint:** `DELETE /api/delete`
* **Request Type:** `api.DeleteRequest`

The delete handler parses the named manifest via `manifest.ParseNamedManifest()` and removes associated storage entries while cleaning up orphaned blobs.

Sources: [server/images_test.go:65-104]()

### Copy Model

Creates a reference copy of an existing model under a new name.

* **Endpoint:** `POST /api/copy`
* **Request Type:** `api.CopyRequest`

The copy handler duplicates the manifest file reference and assigns the new model identifier.

Sources: [server/routes.go:110-116]()

## Model Creation and Blob Management

### Create Model

Creates a new model from a Modelfile specification or file references.

* **Endpoint:** `POST /api/create`
* **Request Type:** `api.CreateRequest` [parser/parser.go:58-65]()

The create handler parses incoming JSON payloads, validates parameters, verifies capability strings [parser/parser.go:136-140](), and checks file lists for mixed model types. It supports importing GGUF and safetensors formats, handling draft configurations for speculative decoding, and pruning unreferenced blobs [server/images_test.go:65-104]().

Sources: [parser/parser.go:58-188]()

### Blob Management

* **`HEAD /api/blobs/:digest`**: Checks if a blob corresponding to the specified digest exists in the local content-addressable storage.
* **`POST /api/blobs/:digest`**: Uploads binary payload data directly into the local blobs directory.

Sources: [server/images_test.go:65-79]()

## Model Management Flow

Title: "ModelPullAndStorageLogicFlow"
```mermaid
sequenceDiagram
    participant Client
    participant CreateHandler as "server.CreateHandler"
    participant DetectType as "server.detectModelTypeFromFiles"
    participant Storage as "manifest.RemoveUnreferencedBlobs"

    Client->>CreateHandler: "POST /api/create"
    CreateHandler->>CreateHandler: "ShouldBindJSON(&r)"
    CreateHandler->>CreateHandler: "validateCreateFiles(r.Files)"
    CreateHandler->>DetectType: "detectModelTypeFromFiles(r.Files)"
    DetectType-->>CreateHandler: "fileType (gguf / safetensors)"
    
    alt "Safetensors Import"
        CreateHandler->>Storage: "server.createSafetensorsModel()"
    else "GGUF / Base Import"
        CreateHandler->>Storage: "Process Layers & Manifests"
    end

    Storage-->>CreateHandler: "Success / Progress Event"
    CreateHandler-->>Client: "Stream Status Response (NDJSON)"
```

Sources: [server/model.go:27-97](), [parser/parser.go:58-188]()

## Error Handling

The API uses standard HTTP status codes accompanied by JSON error payloads [api/client.go:43-63]().

| Status Code | Description | Example Scenario |
|-------------|-------------|------------------|
| `400` | Bad Request | Invalid model name formatting, mixed model file types, or deprecated parameter usage [parser/parser.go:155-158]() |
| `401` | Unauthorized | Registry request lacking required authorization [api/client.go:48-52]() |
| `404` | Not Found | Target model does not exist locally [server/routes_test.go:84-89]() |
| `500` | Internal Server Error | File system access failures or unhandled exceptions [server/routes_test.go:114-116]() |

### Error Response Schema

```json
{
  "error": "typical_p is deprecated and cannot be set as a model parameter"
}
```

Sources: [api/client.go:43-63](), [server/routes_test.go:84-116]()

---

# Page: Generation and Chat API

# Generation and Chat API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/client.go](api/client.go)
- [api/client_test.go](api/client_test.go)
- [api/types.go](api/types.go)
- [cmd/cmd.go](cmd/cmd.go)
- [cmd/cmd_test.go](cmd/cmd_test.go)
- [cmd/interactive.go](cmd/interactive.go)
- [cmd/interactive_test.go](cmd/interactive_test.go)
- [docs/api.md](docs/api.md)
- [docs/api/errors.mdx](docs/api/errors.mdx)
- [docs/api/streaming.mdx](docs/api/streaming.mdx)
- [docs/api/usage.mdx](docs/api/usage.mdx)
- [docs/capabilities/vision.mdx](docs/capabilities/vision.mdx)
- [server/images.go](server/images.go)
- [server/images_test.go](server/images_test.go)
- [server/routes.go](server/routes.go)
- [server/routes_test.go](server/routes_test.go)

</details>



This page details the core text generation and conversational endpoints (`/api/generate` and `/api/chat`) provided by Ollama. These endpoints handle prompt completion, multi-turn chat dialogues, streaming responses, multimodal inputs, structured outputs, tool execution, and thinking/reasoning models.

For model lifecycle operations, see **Model Management API (3.1)**. For embeddings, see **Embedding API (3.3)**. For OpenAI-compatible endpoints, see **OpenAI Compatibility Layer (3.4)**.

Sources: [server/routes.go:1-56](), [api/client.go:1-34]()

---

## 1. Overview

Ollama exposes two primary native inference endpoints managed by the Gin HTTP server framework [server/routes.go:30-30]() and coordinated through the execution scheduler `Server` [server/routes.go:110-116]():

- **`/api/generate`**: Single-turn prompt completion [server/routes.go:235-235]().
- **`/api/chat`**: Multi-turn conversational interaction utilizing structured message lists [server/routes.go:779-779]().

Both endpoints support streaming responses via Newline-Delimited JSON (NDJSON) [api/client.go:217-221](), runtime options overrides [api/types.go:102-105](), context window management (`truncate`, `shift`) [api/types.go:113-120](), and multimodal payloads [api/types.go:98-101]().

**API Endpoints Summary**

| Endpoint | Method | Description | Stream Support |
|----------|--------|-------------|----------------|
| `/api/generate` | POST | Single-turn text completion | Yes (default: true) [api/types.go:84-87]() |
| `/api/chat` | POST | Multi-turn chat message completion | Yes (default: true) [api/types.go:141-147]() |

Sources: [server/routes.go:30-30](), [server/routes.go:110-116](), [api/types.go:62-185](), [api/client.go:217-221]()

---

## 2. Generate Endpoint

### Request Format (`GenerateRequest`)

The `/api/generate` endpoint accepts a JSON payload matching `api.GenerateRequest` [api/types.go:62-133]().

* **Required Fields:**
  * `model` (string): The name of the model to load or query [api/types.go:65-65]().
  * `prompt` (string): The textual prompt string supplied to the model [api/types.go:71-71]().
* **Optional Fields:**
  * `suffix` (string): Text that comes after the inserted text for infilling [api/types.go:74-74]().
  * `system` (string): Overrides the model's default system prompt [api/types.go:77-77]().
  * `template` (string): Overrides the model's prompt rendering template [api/types.go:80-80]().
  * `context` ([]int): Token context array from prior generations for state preservation [api/types.go:84-84]().
  * `stream` (*bool): Toggles streaming response chunks (defaults to `true`) [api/types.go:87-87]().
  * `raw` (bool): When `true`, suppresses template formatting applied to the prompt [api/types.go:90-90]().
  * `format` (json.RawMessage): Enforces structured outputs (e.g., `"json"` or a JSON schema object) [api/types.go:93-93]().
  * `keep_alive` (*Duration): Controls how long the model remains loaded in memory post-request [api/types.go:97-97]().
  * `images` ([]ImageData): Raw binary or base64-encoded image payloads for multimodal vision models [api/types.go:101-101]().
  * `options` (map[string]any): Hyperparameter overrides parsed via `Server.modelOptions` [server/routes.go:135-173]().
  * `think` (*ThinkValue): Controls reasoning token emission for thinking models (`true`, `false`, or string depth levels) [api/types.go:112-112]().
  * `truncate` (*bool): Automatically truncates chat history if token length exceeds model limits [api/types.go:116-116]().
  * `shift` (*bool): Shifts the context window when bounds are reached rather than returning an error [api/types.go:120-120]().
  * `logprobs` (bool): Returns token log probabilities alongside generated text [api/types.go:127-127]().
  * `top_logprobs` (int): Specifies top-k log probability alternatives per position [api/types.go:132-132]().

Sources: [api/types.go:62-133](), [server/routes.go:135-173]()

### Response Structure

Responses are emitted as JSON objects or streamed via NDJSON [api/client.go:217-221]().

* **`model`** (string): Identifier of the responding model.
* **`created_at`** (string/time.Time): Timestamp of token generation.
* **`response`** (string): The incremental text chunk (empty when complete if metadata-only).
* **`thinking`** (string): Extracted reasoning content from thinking-capable models.
* **`done`** (bool): `true` when generation is finished.
* **`done_reason`** (string): Reason for termination (`"stop"`, `"length"`, etc.).
* **`context`** ([]int): Updated token context array.
* **`total_duration`**, **`load_duration`**, **`prompt_eval_count`**, **`eval_count`** (int64/int): Performance metrics.

Sources: [api/client.go:217-267]()

### Generate Handler Flow

Title: "Generate Handler Execution Flow"
```mermaid
graph TD
    Req["POST /api/generate"] --> Validate["Server.GenerateHandler"]
    Validate --> Resolve["parseAndValidateModelRef"]
    Resolve --> CheckCloud{{"Is Cloud Model?"}}
    CheckCloud -- "Yes" --> Proxy["proxyCloudJSONRequest"]
    CheckCloud -- "No" --> GetMdl["GetModel (Manifest & Files)"]
    GetMdl --> CheckUnload{{"Prompt empty &<br/>keep_alive == 0?"}}
    CheckUnload -- "Yes" --> Unload["sched.expireRunner"]
    CheckUnload -- "No" --> PromptPrep["renderPrompt / Built-in Renderer"]
    PromptPrep --> Schedule["Server.scheduleRunner"]
    Schedule --> Inference["llm.LlamaServer.Completion"]
    Inference --> Stream["Stream NDJSON Response"]
```
Sources: [server/routes.go:235-353](), [server/routes.go:425-500]()

---

## 3. Chat Endpoint

### Request Format (`ChatRequest`)

The `/api/chat` endpoint handles multi-turn conversational histories using `api.ChatRequest` [api/types.go:135-185]().

* **Required Fields:**
  * `model` (string): Model identifier [api/types.go:138-138]().
  * `messages` ([]Message): Ordered list of conversation messages [api/types.go:144-144]().
* **Message Structure (`api.Message`):**
  * `role` (string): Message sender role (`"system"`, `"user"`, `"assistant"`, or `"tool"`) [api/types.go:198-198]().
  * `content` (string): Main text payload of the message [api/types.go:199-199]().
  * `thinking` (string): Internal reasoning text generated by reasoning models [api/types.go:202-202]().
  * `images` ([]ImageData): Associated multimodal images [api/types.go:203-203]().
  * `tool_calls` ([]ToolCall): Structured tool invocation requests produced by the model [api/types.go:204-204]().
* **Optional Fields:**
  * `stream` (*bool), `format`, `keep_alive`, `options`, `think`, `truncate`, `shift`, `logprobs`, `top_logprobs`: Identical capabilities to `GenerateRequest`.
  * `tools` (Tools): List of function/tool definitions available to the model during inference [api/types.go:157-157]().

Sources: [api/types.go:135-185](), [api/types.go:197-205]()

### Chat Handler Flow

Title: "Chat Handler Execution Flow"
```mermaid
graph TB
    Req["POST /api/chat"] --> Validate["Server.ChatHandler"]
    Validate --> Resolve["parseAndValidateModelRef"]
    Resolve --> GetMdl["GetModel"]
    GetMdl --> CheckCaps["Model.CheckCapabilities (Tools / Vision)"]
    CheckCaps --> Prompt["chatPrompt (Truncate & Render Templates)"]
    Prompt --> Schedule["Server.scheduleRunner"]
    Schedule --> Run["llm.LlamaServer.Chat"]
    Run --> Parser{{"Parser Selection (Harmony / Built-in)"}}
    Parser --> Stream["Stream Chat Message Chunks"]
```
Sources: [server/routes.go:779-891](), [server/routes.go:957-1010]()

---

## 4. Thinking, Reasoning, and Structured Outputs / Tool Calling

Ollama supports specialized reasoning models (such as DeepSeek-R1 variants) which output explicit thinking states prior to final answers.

- **Detection**: Capability flags and chat templates are inspected to determine whether a model supports reasoning blocks. The server evaluates features via capability checks [server/images.go:161-198]().
- **Tag Extraction**: Streamed outputs are passed through parser modules like `thinking.InferTags` to segregate raw reasoning payloads from standard output text [server/routes.go:50-51]().
- **Parameter Controls**: Users fine-tune reasoning behavior using the `think` parameter in generation requests [api/types.go:112-112]().
- **CLI Verification**: The command-line client validates capability compliance and prints warnings via `ensureThinkingSupport` if reasoning is requested on incompatible architectures [cmd/cmd.go:133-146]().

### Structured Output and Tool Calling
- **JSON Mode**: Passing a JSON schema or `"json"` string to the `format` field constrains token sampling to valid JSON structures. This is enforced at the runner layer [api/types.go:93-93](), [api/types.go:150-150]().
- **Tool Calling**: The `/api/chat` endpoint supports function calling protocols via the `tools` field [api/types.go:157-157]().
  1. **Definition**: Clients supply `api.Tool` declarations detailing function names, descriptions, and JSON schema property definitions [api/types.go:182-192]().
  2. **Capability Validation**: The server verifies that the target model advertises tool use capabilities via template or parser capability checks [server/images.go:185-204]().
  3. **Execution Routing**: Invocations generated by the backend are parsed and delivered within the `tool_calls` property of the response message [api/types.go:204-204]().

Sources: [server/routes.go:50-51](), [server/images.go:161-204](), [api/types.go:93-93](), [api/types.go:112-112](), [api/types.go:150-157](), [api/types.go:182-204](), [cmd/cmd.go:133-146]()

---

## 5. Data Flow and Execution Pipelines

The following diagrams map high-level request structures across Natural Language Space, Code Entity Space, and Execution Space, connecting user prompts directly to `server` and `llm` entities.

### Diagram: API Request to Execution Pipeline (Bridging Spaces)

Title: "Natural Language Space to Code Entity Space Request Pipeline"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserPrompt["User Prompt and Chat Messages"]
        ModelParams["Model Options and Hyperparameters"]
    end

    subgraph "Code_Entity_Space"
        Handler["server.Server.GenerateHandler / ChatHandler"]
        ModelStruct["server.Model"]
        PromptFn["server.chatPrompt / renderPrompt"]
        Sched["server.Scheduler"]
    end

    subgraph "Execution_Space"
        LlamaSrv["llm.LlamaServer"]
        TmplEngine["template.Template"]
    end

    UserPrompt --> Handler
    ModelParams --> Handler
    Handler --> ModelStruct
    ModelStruct --> PromptFn
    PromptFn --> TmplEngine
    TmplEngine --> Sched
    Sched --> LlamaSrv
```
Sources: [server/routes.go:235-779](), [server/images.go:66-100](), [api/types.go:62-185]()

### Diagram: Token Streaming and Parsing Pipeline

Title: "Token Streaming and Parsing Pipeline"
```mermaid
graph LR
    subgraph "Backend_Execution"
        Runner["llm.LlamaServer<br/>(Completion / Chat)"]
    end

    subgraph "Server_Routing_and_Parsing"
        Chan["Server Response Channels"]
        Parser["thinking.InferTags / Harmony Parser"]
    end

    subgraph "Client_Output"
        NDJSON["NDJSON Stream<br/>(api.GenerateResponse / api.ChatResponse)"]
    end

    Runner --> Chan
    Chan --> Parser
    Parser --> NDJSON
```
Sources: [server/routes.go:50-51](), [api/client.go:217-267]()

---

# Page: Embedding API

# Embedding API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration/README.md](integration/README.md)
- [integration/api_test.go](integration/api_test.go)
- [integration/basic_test.go](integration/basic_test.go)
- [integration/concurrency_test.go](integration/concurrency_test.go)
- [integration/context_test.go](integration/context_test.go)
- [integration/embed_test.go](integration/embed_test.go)
- [integration/llm_image_test.go](integration/llm_image_test.go)
- [integration/max_queue_test.go](integration/max_queue_test.go)
- [integration/quantization_test.go](integration/quantization_test.go)
- [integration/tools_test.go](integration/tools_test.go)
- [integration/utils_test.go](integration/utils_test.go)
- [integration/vision_test.go](integration/vision_test.go)
- [mlxrunner/cache/kvcache.go](mlxrunner/cache/kvcache.go)
- [mlxrunner/cache/lazy_test.go](mlxrunner/cache/lazy_test.go)
- [mlxrunner/embed.go](mlxrunner/embed.go)
- [mlxrunner/evaluation.go](mlxrunner/evaluation.go)
- [mlxrunner/evaluation_test.go](mlxrunner/evaluation_test.go)
- [mlxrunner/prefix_cache.go](mlxrunner/prefix_cache.go)
- [mlxrunner/prefix_cache_shared_test.go](mlxrunner/prefix_cache_shared_test.go)
- [mlxrunner/request_test.go](mlxrunner/request_test.go)
- [mlxrunner/runner.go](mlxrunner/runner.go)
- [server/logprob.go](server/logprob.go)

</details>



The Embedding API provides HTTP endpoints for generating vector embeddings from text and multimodal inputs using specialized models. These vector representations capture semantic meaning for tasks like semantic search, RAG retrieval, and document clustering.

Sources: [server/routes.go:1-55](), [mlxrunner/embed.go:37-115]()

## Endpoints and Routing

Ollama provides multiple endpoints for embedding generation across different architecture layers:

| Endpoint | Description | Status | Source |
|----------|-------------|--------|--------|
| `/api/embed` | Modern multi-input batch embedding API | Recommended | [server/routes.go:1-55]() |
| `/api/embeddings` | Legacy single-prompt embedding API | Deprecated | [api/types.go:59-134]() |
| `/v1/embeddings` | OpenAI-compatible embedding endpoint | Supported | [server/routes.go:1-55]() |
| `POST /v1/embeddings` (MLX) | MLX native runner embedding handler (`handleEmbed`) | Internal | [mlxrunner/embed.go:37-115]() |

Sources: [server/routes.go:1-55](), [mlxrunner/embed.go:37-115](), [api/types.go:59-134]()

## Request Flow Architecture

The following sequence diagram bridges natural language concepts to code entities involved in dispatching and executing an embedding request through the server and execution backends.

Title: "Embedding Request Flow and Code Entity Mapping"

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant EmbedHandler as "EmbedHandler<br/>server/routes.go"
    participant scheduleRunner as "scheduleRunner<br/>server/routes.go"
    participant Scheduler as "Scheduler<br/>server/sched.go"
    participant RunnerServer as "LlamaServer<br/>llm/server.go"
    participant MLXRunner as "Runner.handleEmbed<br/>mlxrunner/embed.go"

    Client->>EmbedHandler: "POST /api/embed"
    Note over EmbedHandler: "Parse api.EmbedRequest"
    EmbedHandler->>scheduleRunner: "Resolve runner reference"
    scheduleRunner->>Scheduler: "getRunner(model, opts)"
    Scheduler-->>scheduleRunner: "runnerRef"
    scheduleRunner-->>EmbedHandler: "llm.LlamaServer, Model, Options"

    alt "Standard Llama Backend"
        loop "Concurrent Input Iteration"
            EmbedHandler->>RunnerServer: "Embedding(ctx, text)"
            RunnerServer-->>EmbedHandler: "[]float32"
        end
    else "MLX Backend"
        EmbedHandler->>MLXRunner: "handleEmbed(w, req)"
        Note over MLXRunner: "Runner.runEmbed()"
        MLXRunner-->>EmbedHandler: "embedWireResponse"
    end

    EmbedHandler-->>Client: "api.EmbedResponse"
```

Sources: [server/routes.go:1-233](), [mlxrunner/embed.go:37-115](), [api/types.go:1-20]()

## Request and Response Schemas

### Request Schema (`api.EmbedRequest`)
The `/api/embed` endpoint accepts an `api.EmbedRequest` object where `Input` supports polymorphism (either a single `string` or an array `[]string`).

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `Model` | string | Yes | Model name |
| `Input` | any | Yes | Text string or array of strings to embed |
| `Truncate` | *bool | No | Truncate inputs exceeding context limit (default: `true`) |
| `Options` | map[string]any | No | Model configuration options (`num_ctx`, etc.) |
| `KeepAlive` | *api.Duration | No | Duration to keep model resident in memory |

Sources: [api/types.go:1-20](), [server/routes.go:135-173]()

### Response Schema (`api.EmbedResponse`)
Returns the computed embeddings along with execution metrics.

| Field | Type | Description |
|-------|------|-------------|
| `Model` | string | Model identifier used |
| `Embeddings` | [][]float32 | Slice of normalized embedding vectors |
| `TotalDuration` | time.Duration | Total execution time |
| `LoadDuration` | time.Duration | Model load duration |
| `PromptEvalCount` | int | Total tokens processed across inputs |

Sources: [api/types.go:1-20](), [server/routes.go:1-55]()

## Input Processing and Truncation Pipeline

The following diagram illustrates input parsing, error handling, automatic context length truncation, and embedding generation logic.

Title: "Embedding Input Processing and Truncation Pipeline"

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UserInput["Raw Client Prompt or String Array"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        UserInput --> EmbedHandler["EmbedHandler<br/>server/routes.go"]
        EmbedHandler --> Parse["Parse JSON to api.EmbedRequest"]
        Parse --> Sched["scheduleRunner()<br/>server/routes.go"]
        Sched --> WorkerLoop["errgroup.Group worker loop"]
        
        WorkerLoop --> TryEmbed["runner.Embedding()"]
        TryEmbed -- "Success" --> Norm["normalize()<br/>server/routes.go"]
        
        TryEmbed -- "400 Context Error" --> TruncCheck{"truncate == true?"}
        TruncCheck -- "Yes" --> Tokenize["runner.Tokenize()"]
        Tokenize --> Slice["Slice tokens to Context Length"]
        Slice --> Detokenize["runner.Detokenize()"]
        Detokenize --> RetryEmbed["runner.Embedding()"]
        RetryEmbed --> Norm
    end

    subgraph OutputSpace ["Output Space"]
        Norm --> Response["api.EmbedResponse"]
    end
```

Sources: [server/routes.go:1-233](), [api/types.go:1-20]()

## Vector Normalization

Embeddings generated via `/api/embed` undergo L2-normalization to produce unit vectors suitable for cosine similarity calculations:
1. **Validation:** Checks vector elements for `NaN` or `Inf` representations [server/routes.go:1-55]().
2. **Magnitude Computation:** Accumulates the sum of squared components [server/routes.go:1-55]().
3. **Scaling:** Divides each vector component by the calculated L2 norm [server/routes.go:1-55]().

Sources: [server/routes.go:1-55]()

## Matryoshka Dimensions and Multimodal Embeddings

The MLX runner backend supports advanced embedding features including Matryoshka dimension reduction and multimodal inputs:
- **Matryoshka Validation:** Validates requested `Dimensions` against the model's declared dimension set (`EmbeddingDimensions()`) [mlxrunner/embed.go:60-83]().
- **Multimodal Embedding:** Decodes base64-encoded `Media` items and forwards them alongside content through `runEmbed` [mlxrunner/embed.go:87-110]().
- **Memory Budgeting:** Predicts transient tensor allocation requirements (`PredictedEmbedAllocationBytes`) against available working set limits (`EmbedCapacityBudget`) [mlxrunner/embed.go:128-148]().

Sources: [mlxrunner/embed.go:37-148]()

## Concurrent Batch Processing

Batch inputs are processed concurrently using worker goroutines managed by `golang.org/x/sync/errgroup` [server/routes.go:1-33](). Token metrics across parallel executions are aggregated safely via atomic operations (`atomic.AddUint64`) [server/routes.go:1-28]().

Sources: [server/routes.go:1-33]()

---

# Page: OpenAI Compatibility Layer

# OpenAI Compatibility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/anthropic-compatibility.mdx](docs/api/anthropic-compatibility.mdx)
- [docs/api/openai-compatibility.mdx](docs/api/openai-compatibility.mdx)
- [docs/capabilities/thinking.mdx](docs/capabilities/thinking.mdx)
- [middleware/openai.go](middleware/openai.go)
- [middleware/openai_test.go](middleware/openai_test.go)
- [middleware/responses_input_content_test.go](middleware/responses_input_content_test.go)
- [middleware/responses_tool_search_test.go](middleware/responses_tool_search_test.go)
- [model/renderers/thinking.go](model/renderers/thinking.go)
- [model/renderers/thinking_test.go](model/renderers/thinking_test.go)
- [openai/openai.go](openai/openai.go)
- [openai/openai_test.go](openai/openai_test.go)
- [openai/responses.go](openai/responses.go)
- [openai/responses_compact.go](openai/responses_compact.go)
- [openai/responses_compact_foreign_test.go](openai/responses_compact_foreign_test.go)
- [openai/responses_compact_names_test.go](openai/responses_compact_names_test.go)
- [openai/responses_compact_test.go](openai/responses_compact_test.go)
- [openai/responses_input_content_test.go](openai/responses_input_content_test.go)
- [openai/responses_test.go](openai/responses_test.go)
- [server/model_thinking_test.go](server/model_thinking_test.go)
- [server/responses_compact.go](server/responses_compact.go)
- [server/responses_compact_test.go](server/responses_compact_test.go)
- [server/responses_compact_truncation_test.go](server/responses_compact_truncation_test.go)

</details>



## Purpose and Scope

The OpenAI Compatibility Layer provides partial API compatibility with OpenAI's REST API, allowing clients built for OpenAI to interact with Ollama with minimal modifications [openai/openai.go:1-2](). This layer handles the transformation of requests and responses between OpenAI's format and Ollama's native API format [middleware/openai.go:1-22]().

The compatibility layer implements a subset of the OpenAI API specification, focusing on:
- Chat completions (`/v1/chat/completions`) [openai/openai.go:111-132]()
- Text completions (`/v1/completions`) [openai/openai.go:170-185]()
- Embeddings (`/v1/embeddings`) [openai/openai.go:96-101]()
- Model listings (`/v1/models`) [openai/openai.go:131-140]()
- Realtime-style responses and compaction (`/v1/responses`, `/v1/responses/compact`) [openai/responses_compact.go:123-164]()

The layer performs bidirectional transformations: converting incoming OpenAI-formatted requests to Ollama's native format, and converting Ollama responses back to OpenAI's format [middleware/openai.go:81-176]().

Sources: [openai/openai.go:1-20](), [middleware/openai.go:1-22]()

---

## Architecture Overview and Routing

The compatibility layer is implemented as a set of Gin middleware writers and transformation utilities that intercept requests to `/v1/*` routes and map them to internal Ollama logic [middleware/openai.go:31-64]().

Title: "Compatibility Layer Data Flow"
```mermaid
graph TB
    Client["OpenAIClient"]
    
    subgraph "middleware/openai.go"
        ChatWriter["middleware.ChatWriter"]
        CompleteWriter["middleware.CompleteWriter"]
        EmbedWriter["middleware.EmbedWriter"]
        ListWriter["middleware.ListWriter"]
        RetrieveWriter["middleware.RetrieveWriter"]
    end
    
    subgraph "openai/openai.go"
        FromFuncs["openai.FromChatRequest<br/>openai.FromCompleteRequest<br/>openai.FromEmbedRequest"]
        ToFuncs["openai.ToChatCompletion<br/>openai.ToCompletion<br/>openai.ToStreamChunks"]
    end
    
    subgraph "Ollama Core"
        NativeAPI["api.ChatRequest"]
        Server["ServerHandlers"]
    end
    
    Client -->|"POST /v1/chat/completions"| ChatWriter
    ChatWriter -->|"openai.FromChatRequest"| FromFuncs
    FromFuncs -->|"api.ChatRequest"| NativeAPI
    NativeAPI --> Server
    Server -->|"api.ChatResponse"| ToFuncs
    ToFuncs -->|"openai.ToChatCompletion"| ChatWriter
    ChatWriter -->|"OpenAI JSON/SSE"| Client
```

**Request/Response Flow Through Compatibility Layer**

### HTTP Endpoints Table

| OpenAI Endpoint | Middleware Writer | Ollama Native Equivalent |
|-----------------|-------------------|--------------------------|
| `POST /v1/chat/completions` | `middleware.ChatWriter` | `/api/chat` |
| `POST /v1/completions` | `middleware.CompleteWriter` | `/api/generate` |
| `POST /v1/embeddings` | `middleware.EmbedWriter` | `/api/embed` |
| `GET /v1/models` | `middleware.ListWriter` | `/api/tags` |
| `GET /v1/models/:model` | `middleware.RetrieveWriter` | `/api/show` |
| `POST /v1/responses` | `middleware.ResponsesWriter` | `/api/responses` |
| `POST /v1/responses/compact` | `middleware.ResponsesWriter` | `/api/responses/compact` |

Sources: [middleware/openai.go:31-64](), [openai/openai.go:96-185]()

---

## Streaming and SSE Handling

Streaming is supported for chat and text completions via Server-Sent Events (SSE). The `middleware.ChatWriter` and `middleware.CompleteWriter` manage the lifecycle of the stream, including usage chunks and the `[DONE]` terminator [middleware/openai.go:31-48]().

Title: "Streaming Response Transformation Sequence"
```mermaid
sequenceDiagram
    participant Client as "OpenAIClient"
    participant Writer as "middleware.ChatWriter"
    participant Core as "api.ChatResponse"
    
    Client->>Writer: "Request stream=true"
    Writer->>Core: "ForwardedRequest"
    
    loop For each token
        Core->>Writer: "api.ChatResponse"
        Note over Writer: "openai.ToStreamChunks()"
        Writer->>Client: "data: JSONChunk"
    end
    
    opt include_usage: true
        Writer->>Client: "data: usagechunk"
    end
    Writer->>Client: "data: [DONE]"
```

**Streaming Sequence Diagram**

Sources: [middleware/openai.go:81-166](), [middleware/openai.go:187-243]()

---

## Request Transformation

### Chat Completion Requests

The `openai.FromChatRequest` function maps OpenAI fields to Ollama's `api.ChatRequest`.

Title: "Natural Language Space to Code Entity Space: Request Mapping"
```mermaid
graph LR
    subgraph "Natural Language & OpenAI Entities"
        Req["openai.ChatCompletionRequest"]
        Msg["openai.Message"]
    end
    
    subgraph "Code Implementation"
        From["openai.FromChatRequest"]
    end
    
    subgraph "Ollama Core Entities"
        ApiReq["api.ChatRequest"]
        ApiMsg["api.Message"]
    end
    
    Req --> From
    Msg --> From
    From --> ApiReq
    From --> ApiMsg
```

**Mapping Chat Completion Request Entities**

| OpenAI Field | Ollama `api.ChatRequest` Mapping | Transformation Logic |
|--------------|---------------------------------|----------------------|
| `messages` | `Messages` | Converted via role parsing and content unpacking [openai/openai.go:33-40]() |
| `max_tokens` | `Options["num_predict"]` | Integer mapping to runner options |
| `stop` | `Options["stop"]` | Supports string or `[]string` |
| `temperature` | `Options["temperature"]` | Cast to `float32` |
| `response_format`| `Format` | Maps `json_schema` to native JSON format [openai/openai.go:87-94]() |
| `tools` | `Tools` | Direct mapping to `api.Tool` |
| `reasoning_effort`| `Think` | Maps `high`, `medium`, `low` to `api.ThinkValue` [openai/openai.go:107-126]() |

Sources: [openai/openai.go:33-132](), [openai/openai_test.go:39-63]()

### Multimodal Content

OpenAI's array-based message content is parsed via `openai.FromChatRequest`. If an `image_url` or file content is encountered, base64 data is extracted and placed into the message structure of the Ollama request [openai/openai_test.go:119-158]().

Sources: [openai/openai_test.go:119-158]()

---

## Response Transformation

### Chat Completion Responses

`openai.ToChatCompletion` and `openai.ToStreamChunks` handle the conversion from `api.ChatResponse`.

- **Thinking/Reasoning**: Ollama's `Thinking` field is mapped to OpenAI's `reasoning` field in the message delta or choice [openai/openai.go:36-49]().
- **Usage Metrics**: `openai.ToUsage` aggregates `PromptEvalCount` and `EvalCount` into `prompt_tokens`, `completion_tokens`, and `total_tokens` [openai/openai.go:80-85]().
- **Finish Reasons**: Maps Ollama's completion state to OpenAI standard strings like `"stop"`, `"length"`, or `"tool_calls"`.

Sources: [openai/openai.go:33-85](), [middleware/openai.go:81-176]()

---

## Tool Calling Support

Ollama supports OpenAI-compatible tool calling by transforming function definitions and calls.

Title: "Tool Call Entity Mapping"
```mermaid
graph LR
    subgraph "Ollama Core"
        OTC["api.ToolCall"]
        OArgs["api.ToolCallFunctionArguments"]
    end
    
    subgraph "openai/openai.go"
        Conv["openai.ToToolCalls"]
    end
    
    subgraph "OpenAI Format"
        OATC["openai.ToolCall"]
        OAArgs["ArgumentsString"]
    end
    
    OTC --> Conv
    OArgs --> Conv
    Conv --> OATC
    Conv --> OAArgs
```

**Tool Call Entity Space Mapping**

When a model triggers a tool call, `middleware.ChatWriter` tracks `toolCallSent` to ensure correct chunking during streaming [middleware/openai.go:35]().

Sources: [api/types_test.go:30-50](), [middleware/openai.go:121-124]()

---

## Embeddings Transformation

The `/v1/embeddings` endpoint supports single string inputs or arrays of strings via `openai.EmbedRequest`.

| Feature | Implementation |
|---------|----------------|
| Input Handling | Supports `string` or `[]string` in `openai.EmbedRequest` [openai/openai.go:96-101]() |
| Base64 Encoding | If `encoding_format` is `"base64"`, floats are converted to little-endian bytes and encoded |
| Usage Tracking | Sums token counts across inputs |

Sources: [openai/openai.go:96-101](), [middleware/openai.go:59-64]()

---

## Realtime/Responses API and Compaction

Ollama provides implementations of the OpenAI `/v1/responses` and `/v1/responses/compact` structures via `openai.ResponsesCompactionPlan` and associated input parsers [openai/responses_compact.go:91-164](). This includes support for:
- `openai.ResponsesInputMessage`: role-based conversation history [openai/responses.go:78-83]()
- `openai.ResponsesFunctionCall`: assistant-generated tool calls [openai/responses.go:196-203]()
- `openai.ResponsesFunctionCallOutput`: client-provided tool results [openai/responses.go:209-211]()
- `openai.PrepareTriggeredCompaction` / `openai.PrepareStandaloneCompaction`: context limit management and stateless summary/continuation payloads [openai/responses_compact.go:123-164]()

Title: "Natural Language Space to Code Entity Space: Responses Compaction Pipeline"
```mermaid
graph TB
    subgraph "Natural Language & Client Input"
        Req["openai.rawResponsesRequest"]
        Plan["openai.ResponsesCompactionPlan"]
    end
    
    subgraph "Code Implementation"
        Trigger["openai.PrepareTriggeredCompaction"]
        Standalone["openai.PrepareStandaloneCompaction"]
        Trim["TrimForContextLimit"]
    end
    
    subgraph "Continuation Entities"
        Payload["openai.OllamaCompactionPayload"]
        Item["openai.ResponsesCompactionItem"]
    end
    
    Req --> Trigger
    Req --> Standalone
    Trigger --> Plan
    Standalone --> Plan
    Plan --> Trim
    Trim --> Payload
    Payload --> Item
```

**Responses Compaction Pipeline Entities**

Sources: [openai/responses.go:15-83](), [openai/responses_compact.go:91-164]()

---

## Error Mapping

The compatibility layer ensures that Ollama's internal errors are surfaced in the standard OpenAI error format using `openai.ErrorResponse` and `openai.Error` structures [openai/openai.go:22-31]().

| HTTP Status | OpenAI Error Type |
|-------------|-------------------|
| 400 | `invalid_request_error` |
| 404 | `not_found_error` |
| 500 | `api_error` |

Sources: [openai/openai.go:22-31](), [middleware/openai.go:65-79]()

---

# Page: Anthropic Compatibility Layer

# Anthropic Compatibility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [anthropic/anthropic.go](anthropic/anthropic.go)
- [anthropic/anthropic_test.go](anthropic/anthropic_test.go)
- [anthropic/deferred_tools_test.go](anthropic/deferred_tools_test.go)
- [anthropic/trace.go](anthropic/trace.go)
- [docs/api/anthropic-compatibility.mdx](docs/api/anthropic-compatibility.mdx)
- [docs/api/openai-compatibility.mdx](docs/api/openai-compatibility.mdx)
- [docs/capabilities/thinking.mdx](docs/capabilities/thinking.mdx)
- [middleware/anthropic.go](middleware/anthropic.go)
- [middleware/anthropic_test.go](middleware/anthropic_test.go)
- [middleware/test_home_test.go](middleware/test_home_test.go)
- [middleware/web_search.go](middleware/web_search.go)
- [middleware/web_search_test.go](middleware/web_search_test.go)
- [model/renderers/thinking.go](model/renderers/thinking.go)
- [model/renderers/thinking_test.go](model/renderers/thinking_test.go)
- [server/model_thinking_test.go](server/model_thinking_test.go)
- [server/routes_remote_test.go](server/routes_remote_test.go)

</details>



The Anthropic Compatibility Layer implements Anthropic's Messages API (`/v1/messages`), allowing Ollama to accept requests formatted for Claude models and return responses in Anthropic's native format. This enables client SDKs and integrations built for Anthropic's API (such as Claude Code, OpenCode, and Droid) to work with local or cloud-hosted Ollama models seamlessly.

Sources: [middleware/anthropic.go:1-22](), [anthropic/anthropic.go:1-24]()

## Purpose and Scope

The compatibility layer provides:
- Request and response transformation via `anthropic.FromMessagesRequest()` and `anthropic.ToMessagesResponse()` [anthropic/anthropic.go:67-82]().
- Server-Sent Events (SSE) streaming with Anthropic-specific event types (`message_start`, `content_block_delta`, `message_delta`, etc.) via `anthropic.StreamConverter` [middleware/anthropic.go:24-30]().
- Multi-turn server-side web search orchestration through `middleware.WebSearchAnthropicWriter` [middleware/anthropic.go:105-131]().
- Tool calling translation between Anthropic schemas and Ollama conventions [middleware/anthropic_test.go:136-216]().
- Extended thinking and reasoning support through `anthropic.ThinkingConfig` [anthropic/anthropic.go:194-198]().

Sources: [anthropic/anthropic.go:67-82](), [middleware/anthropic.go:24-30](), [middleware/anthropic.go:105-131]()

## API Endpoint and Routing

The compatibility layer exposes the `/v1/messages` endpoint, intercepted by Gin middleware before reaching Ollama's core chat handler [server/routes_remote_test.go:54]().

| Endpoint | Method | Handler / Middleware Chain | Purpose |
|----------|--------|----------------------------|---------|
| `/v1/messages` | POST | `middleware.AnthropicMessagesMiddleware()` → `api.ChatHandler()` | Accepts Anthropic Messages API requests and translates them to `api.ChatRequest`. |

Title: "Anthropic Request Routing (Natural Language to Code Entity Space)"
```mermaid
graph TB
    ClientRequest["Client Anthropic API Request /v1/messages"] --> GinRouter["gin.Engine.POST"]
    GinRouter --> Middleware["middleware.AnthropicMessagesMiddleware"]
    Middleware --> CheckWebSearch{"findWebSearchToolCall"}
    CheckWebSearch -->|Yes| WSWriter["middleware.WebSearchAnthropicWriter"]
    CheckWebSearch -->|No| AWriter["middleware.AnthropicWriter"]
    WSWriter --> ChatHandler["api.ChatHandler"]
    AWriter --> ChatHandler
    ChatHandler --> Runner["llama.cpp / MLX Runner Subprocess"]

    subgraph CodeEntitySpace
        GinRouter
        Middleware
        CheckWebSearch
        WSWriter
        AWriter
        ChatHandler
    end

    subgraph NaturalLanguageSpace
        ClientRequest
        Runner
    end
```

Sources: [server/routes_remote_test.go:54](), [middleware/anthropic.go:24-30](), [middleware/anthropic.go:105-131](), [middleware/web_search.go:57-73]()

## Request Transformation & Data Structures

Incoming payloads are unmarshaled into `anthropic.MessagesRequest` [anthropic/anthropic.go:67-82]() and normalized via `anthropic.MessageParam` and `anthropic.ContentBlock`, which automatically convert plain strings into structured content blocks [anthropic/anthropic.go:89-111]().

Title: "Anthropic Request Structures"
```mermaid
classDiagram
    class MessagesRequest {
        +string Model
        +int MaxTokens
        +[]MessageParam Messages
        +any System
        +bool Stream
        +float64 Temperature
        +float64 TopP
        +float64 TopK
        +[]string StopSequences
        +[]Tool Tools
        +ToolChoice ToolChoice
        +ThinkingConfig Thinking
    }
    
    class MessageParam {
        +string Role
        +[]ContentBlock Content
        +UnmarshalJSON(data []byte) error
    }
    class ContentBlock {
        +string Type
        +string Text
        +[]Citation Citations
        +ImageSource Source
        +string ID
        +string Name
        +api.ToolCallFunctionArguments Input
        +string ToolUseID
        +any Content
        +bool IsError
        +string Thinking
    }
    
    MessagesRequest --> MessageParam
    MessageParam --> ContentBlock
```

Sources: [anthropic/anthropic.go:67-111]()

The mapping between Anthropic fields and internal Ollama `api.ChatRequest` parameters includes:
- `model` maps directly to `Model` [anthropic/anthropic.go:69]()
- `max_tokens` maps to `Options["num_predict"]` [anthropic/anthropic_test.go:118-120]()
- `system` prompts are normalized and prepended as system messages [anthropic/anthropic_test.go:141-145]()
- `thinking` configurations map to `api.ThinkValue` [middleware/anthropic_test.go:227-235]()

Sources: [anthropic/anthropic.go:67-111](), [anthropic/anthropic_test.go:118-235]()

## Response Transformation & Streaming

The `middleware.AnthropicWriter` wraps the response writer, inspecting HTTP status codes and transforming `api.ChatResponse` objects into either JSON `MessagesResponse` payloads or SSE streams via `anthropic.StreamConverter` [middleware/anthropic.go:24-91]().

Title: "Stream Conversion Sequence"
```mermaid
sequenceDiagram
    participant AW as "middleware.AnthropicWriter"
    participant SC as "anthropic.StreamConverter"
    participant Client

    AW->>SC: "Process(api.ChatResponse)"
    SC->>SC: "Verify message_start emitted"
    SC->>SC: "Detect content block type"
    SC->>Client: "event: content_block_start"
    SC->>Client: "event: content_block_delta"
    Note over SC,Client: "Streaming token deltas..."
    SC->>Client: "event: content_block_stop"
    SC->>Client: "event: message_delta"
    SC->>Client: "event: message_stop"
```

The stream converter emits events such as `message_start`, `content_block_start`, `content_block_delta`, `content_block_stop`, `message_delta`, and `message_stop` [middleware/anthropic.go:57-83]().

Sources: [middleware/anthropic.go:24-91]()

## Web Search Integration

When models receive requests containing the Anthropic web search tool (`web_search_20250305`), `middleware.WebSearchAnthropicWriter` intercepts the output, executes the search loop via `doFollowUpChat`, appends results as `web_search_tool_result` blocks, and re-invokes the model [middleware/anthropic.go:105-131](), [middleware/web_search.go:13-31]().

Title: "Web Search Orchestration (Natural Language to Code Entity Space)"
```mermaid
graph TD
    UserQuery["User Prompt requesting Web Search"] --> MiddlewareWrite["middleware.WebSearchAnthropicWriter.Write"]
    MiddlewareWrite --> FindTool{"middleware.findWebSearchToolCall"}
    FindTool -->|Yes| StartLoop["middleware.WebSearchAnthropicWriter.startLoopWorker"]
    StartLoop --> FollowUp["middleware.doFollowUpChat"]
    FollowUp --> ClientAPI["api.ClientFromEnvironment"]
    ClientAPI --> ModelExec["Execute Follow-up Chat on Local Model"]
    ModelExec --> ResponseAssembly["Assemble server_tool_use & web_search_tool_result"]
    ResponseAssembly --> ClientResponse["Stream Final Anthropic SSE Payload"]

    subgraph CodeEntitySpace
        MiddlewareWrite
        FindTool
        StartLoop
        FollowUp
        ClientAPI
        ResponseAssembly
    end

    subgraph NaturalLanguageSpace
        UserQuery
        ModelExec
        ClientResponse
    end
```

Sources: [middleware/anthropic.go:105-131](), [middleware/web_search.go:13-73]()

## Tool Calling and Extended Thinking

- **Tool Calling**: Anthropic `input_schema` specifications are mapped to Ollama's `api.ToolFunctionParameters` [middleware/anthropic_test.go:146-152](). Model-generated `tool_use` blocks become `api.ToolCall` items [middleware/anthropic_test.go:199-210](), and client `tool_result` responses are translated into `api.Message` structs with the `tool` role [middleware/anthropic_test.go:211-212]().
- **Extended Thinking**: `ThinkingConfig` with `budget_tokens` maps to the internal reasoning engine [anthropic/anthropic.go:194-198](), emitting `thinking` content blocks and reasoning deltas during streaming [anthropic/anthropic.go:139-142]().

Sources: [anthropic/anthropic.go:139-198](), [middleware/anthropic_test.go:136-216]()

## Integration Support & Configuration

The Anthropic compatibility layer powers integrations like Claude Code and local API gateways. Integration configurations and parameters are handled across CLI and server components to align authorization parameters.

Sources: [anthropic/anthropic.go:1-24](), [middleware/anthropic.go:1-22]()

---

# Page: Authentication and API Keys

# Authentication and API Keys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auth/auth.go](auth/auth.go)
- [cmd/launch/spinner.go](cmd/launch/spinner.go)
- [cmd/tui/selector.go](cmd/tui/selector.go)
- [cmd/tui/selector_test.go](cmd/tui/selector_test.go)
- [cmd/tui/signin.go](cmd/tui/signin.go)
- [cmd/tui/signin_test.go](cmd/tui/signin_test.go)
- [cmd/tui/spinner.go](cmd/tui/spinner.go)
- [server/auth.go](server/auth.go)
- [server/auth_test.go](server/auth_test.go)
- [server/download.go](server/download.go)
- [server/upload.go](server/upload.go)
- [types/errtypes/errtypes.go](types/errtypes/errtypes.go)

</details>



This page documents Ollama's authentication framework, detailing how identity verification, token acquisition, registry authorization, and API key management are implemented across the codebase. Ollama supports both local operations and secure cloud-based access to `ollama.com` using asymmetric cryptography (Ed25519) and a challenge-response protocol.

Sources: [auth/auth.go:1-85](), [server/auth.go:1-100]()

---

## 1. Overview of Authentication Methods

Ollama's authentication subsystem handles three distinct operational contexts:
1. **Cloud Access & Sign-in**: Authenticating local Ollama instances with `ollama.com` via public key cryptography (`ollama signin` / `signInModel`) [cmd/tui/signin.go:22-29]() to access hosted models or private repositories.
2. **Registry Operations**: Authorizing model layer (blob) uploads and downloads using a challenge-response mechanism (`registryChallenge`) [server/auth.go:22-26]() and bearer token exchange (`getAuthorizationToken`) [server/auth.go:53-100]().
3. **Programmatic API Access**: Managing the `OLLAMA_API_KEY` environment variable and handling missing or unauthorized key rejections via structured error types (`errtypes.UnknownOllamaKey`) [types/errtypes/errtypes.go:15-21]().

| Authentication Method | Primary Use Case | Key Functions / Structs |
| :--- | :--- | :--- |
| `ollama signin` | Interactive login & account verification | `auth.GetPublicKey()` [auth/auth.go:21-42](), `checkSignIn()` [cmd/tui/signin.go:113-125]() |
| Challenge-Response | Registry blob transfer & bearer tokens | `registryChallenge` [server/auth.go:22-26](), `getAuthorizationToken()` [server/auth.go:53-100]() |
| `OLLAMA_API_KEY` | Environment-based API authentication | `api.ClientFromEnvironment()` [cmd/tui/signin.go:114-114]() |
| Request Signing | Cryptographic proof-of-possession | `auth.Sign()` [auth/auth.go:53-85]() |

Sources: [server/auth.go:22-26](), [auth/auth.go:21-42](), [types/errtypes/errtypes.go:15-21](), [cmd/tui/signin.go:22-125]()

---

## 2. Interactive Sign-in Flow and TUI Implementation

The interactive sign-in flow associates a local machine's Ed25519 public key with an `ollama.com` account. The private key resides locally at `~/.ollama/id_ed25519` [auth/auth.go:19-27]().

### Implementation Detail
The Terminal User Interface (TUI) model (`signInModel`) manages sign-in states by periodically checking verification status using `checkSignIn()`, which queries the user identity via client APIs [cmd/tui/signin.go:22-29](), [cmd/tui/signin.go:113-125]().

Title: "CLI to Code Entity Mapping: Interactive Sign-In and Verification"
```mermaid
sequenceDiagram
    participant TUI as "signInModel [cmd/tui/signin.go:22]"
    participant API as "api package [api/]"
    participant Auth as "auth package [auth/auth.go:21]"
    participant Server as "Server [server/]"

    TUI->>API: "checkSignIn() invokes client.Whoami(ctx)"
    API->>Server: "HTTP GET /api/whoami"
    Server->>Auth: "auth.GetPublicKey()"
    Note over Auth: "Reads ~/.ollama/id_ed25519 & parses SSH key"
    Auth-->>Server: "Returns authorized public key string"
    Server-->>API: "Returns user identification"
    API-->>TUI: "Returns signInCheckMsg{signedIn: true, userName}"
```

**Key Functions and Structs:**
- `auth.GetPublicKey()`: Loads and marshals the local SSH-style private key into an authorized public key [auth/auth.go:21-42]().
- `signInModel`: Bubbletea model managing the sign-in polling loop and terminal rendering [cmd/tui/signin.go:22-29]().
- `checkSignIn()`: Executes periodic checks against the Ollama API client [cmd/tui/signin.go:113-125]().

Sources: [auth/auth.go:19-42](), [cmd/tui/signin.go:22-125]()

---

## 3. Cryptographic Signing and Registry Authentication

When interacting with remote registries (such as during `ollama pull` or `ollama push`), Ollama uses a challenge-response workflow to acquire bearer tokens for secure blob transfers [server/auth.go:22-100]().

### Challenge-Response Flow
1. **Challenge Parsing**: The server parses `WWW-Authenticate` headers into a `registryChallenge` struct containing `Realm`, `Service`, and `Scope` [server/auth.go:22-26]().
2. **URL Construction**: `challenge.URL()` generates a target auth realm URL appending a timestamp and a cryptographic nonce created by `auth.NewNonce()` [server/auth.go:28-51](), [auth/auth.go:44-51]().
3. **Request Signing**: `getAuthorizationToken()` signs the request payload using `auth.Sign()` [server/auth.go:68-68](), [auth/auth.go:53-85]().
4. **Token Response**: The auth server returns an `api.TokenResponse` containing the bearer token [server/auth.go:94-99]().

Title: "Code Entity Data Flow: Registry Authorization and Token Exchange"
```mermaid
graph TD
    subgraph ClientEntitySpace ["Client Entity Space [server/auth.go]"]
        GetAuth["getAuthorizationToken() [server/auth.go:53]"]
        Chal["registryChallenge.URL() [server/auth.go:28]"]
        Nonce["auth.NewNonce() [auth/auth.go:44]"]
        Sign["auth.Sign(ctx, data) [auth/auth.go:53]"]
    end

    subgraph RemoteAuthRealm ["Remote Auth Realm"]
        AuthServer["ollama.com Auth Realm"]
    end

    GetAuth -->|"1. Parse Challenge"| Chal
    Chal -->|"2. Add Nonce & Timestamp"| Nonce
    Chal -->|"3. Build Request Data"| Sign
    Sign -->|"4. HTTP GET + Signature Header"| AuthServer
    AuthServer -->|"5. api.TokenResponse"| GetAuth
    GetAuth -->|"6. Return Bearer Token"| Registry["Registry Blob Transfer"]
```

**Key Structures and Functions:**
- `registryChallenge`: Holds realm parameters for authentication challenges [server/auth.go:22-26]().
- `registryChallenge.URL()`: Constructs the query-encoded realm endpoint with a fresh nonce [server/auth.go:28-51]().
- `getAuthorizationToken()`: Performs cryptographic signing and exchanges signatures for bearer tokens [server/auth.go:53-100]().

Sources: [server/auth.go:22-100](), [auth/auth.go:44-51](), [auth/auth.go:53-85]()

---

## 4. API Key Management and Environment Variables

Programmatic interactions rely on environment variables and structured error definitions when credentials are missing or invalid.

### The `OLLAMA_API_KEY` Environment Variable
- **Cloud Authorization**: For hosted endpoints on `ollama.com`, `OLLAMA_API_KEY` supplies the necessary bearer credentials.
- **Local Compatibility**: Client libraries targeting OpenAI or Anthropic compatibility layers require an API key parameter. When interacting with local Ollama instances, `"ollama"` acts as a standard placeholder value.

### Structured Error Handling
When an unknown or malformed API key is provided, Ollama raises an `errtypes.UnknownOllamaKey` error, which formats a standardized unauthorized response [types/errtypes/errtypes.go:15-21]().

```go
type UnknownOllamaKey struct {
	Key string
}

func (e *UnknownOllamaKey) Error() string {
	return fmt.Sprintf("unauthorized: %s %q", UnknownOllamaKeyErrMsg, strings.TrimSpace(e.Key))
}
```

Sources: [types/errtypes/errtypes.go:9-21]()

---

## 5. Security Constraints and Transfer Logic

Ollama enforces security validations and storage optimizations during authenticated file transfers.

### Cross-Origin Host Validation
To prevent credential leakage across origins, `getAuthorizationToken()` validates that the host of the resolved `redirectURL` matches the `originalHost` before transmitting signed authorization headers [server/auth.go:59-62](). This is verified by unit tests in [server/auth_test.go:10-40]().

### Redirects and Sparse Storage
- **Download Redirects**: `blobDownload.run()` handles HTTP redirects up to a maximum limit of 10 redirects, ensuring hostname consistency before following direct download URLs [server/download.go:243-268]().
- **Upload Redirects**: `blobUpload.uploadPart()` handles `StatusTemporaryRedirect` responses by updating destination pointers and retrying part uploads securely [server/upload.go:251-263]().

Sources: [server/auth.go:59-62](), [server/auth_test.go:10-40](), [server/download.go:243-268](), [server/upload.go:251-263]()

---

# Page: Decision and Scoring API (System One)

# Decision and Scoring API (System One)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/decide.go](cmd/decide.go)
- [cmd/decide_test.go](cmd/decide_test.go)
- [decision/clef.go](decision/clef.go)
- [decision/clef_test.go](decision/clef_test.go)
- [decision/prompts.go](decision/prompts.go)
- [decision/prompts_test.go](decision/prompts_test.go)
- [decision/strands.go](decision/strands.go)
- [decision/strands_test.go](decision/strands_test.go)
- [decision/systemone.go](decision/systemone.go)
- [decision/systemone_test.go](decision/systemone_test.go)
- [decision/types.go](decision/types.go)
- [llm/score.go](llm/score.go)
- [mlxrunner/model/clef/encode.go](mlxrunner/model/clef/encode.go)
- [mlxrunner/model/clef/encode_test.go](mlxrunner/model/clef/encode_test.go)
- [mlxrunner/model/clef/score.go](mlxrunner/model/clef/score.go)
- [mlxrunner/model/laya/score.go](mlxrunner/model/laya/score.go)
- [mlxrunner/model/laya/score_test.go](mlxrunner/model/laya/score_test.go)
- [model/renderers/json.go](model/renderers/json.go)
- [model/renderers/json_test.go](model/renderers/json_test.go)
- [server/systemone_test.go](server/systemone_test.go)

</details>



## Purpose and Scope

This document details Ollama's **System One / Decision and Scoring API**, an optimized capability designed for structured evaluation and decision-making tasks (such as binary classification, multi-choice categorization, and rubric scoring). Rather than generating free-form text tokens autoregressively, System One models evaluate candidate answers or option logits over a given state context. 

This page covers the `/v1/systemone` Gin HTTP route handler, the `decision/` package compilation logic [decision/systemone.go:67-170]() and encodings (`tev1`, `clef`, `strands`, `kev`, `pplx`, `d3`, `autotrust-decision`, `d1`) [decision/systemone.go:67-72](), the underlying `llm.Scorer` plumbing [llm/score.go:10-14](), and how various backends execute scoring passes [llm/score.go:59-68]().

Sources: [decision/systemone.go:1-3](), [server/systemone_test.go:76-108](), [llm/score.go:10-14]()

---

## 1. The `/v1/systemone` Endpoint and Request Lifecycle

The System One API exposes model-native decision heads or candidate logit scoring via the `/v1/systemone` endpoint. Requests are received by the server, checked for model capabilities (`decision`), validated against supported question types, and compiled into scoring structures [server/systemone_test.go:76-171](), [decision/systemone.go:35-55]().

```mermaid
graph TD
    ClientReq["ClientHTTPRequest"] --> SystemOneHandler["Server.SystemOneHandler"]
    SystemOneHandler --> CapabilityCheck["ModelCapabilityCheck"]
    CapabilityCheck --> CompileLogic["decision.Compile"]
    CompileLogic --> ScoreExecution["llm.Scorer.Score"]
    ScoreExecution --> JSONResponse["decision.Answer / JSONResponse"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for incoming System One decision requests, tracing path from HTTP routing through `decision.Compile()` and backend execution [server/systemone_test.go:144](), [decision/systemone.go:67-170]().*

Sources: [server/systemone_test.go:76-171](), [decision/systemone.go:35-170]()

---

## 2. The `decision/` Package and Encodings

The `decision` package compiles typed decision requests into candidate-scoring prompts and converts the resulting logits into structured `/v1/systemone` responses [decision/systemone.go:1-3]().

### Request Compilation and Encodings
The `Compile` function in `decision/systemone.go` parses the input request and supports multiple encodings (`""` default, `"tev1"`, `"clef"`, `"strands"`, `"kev"`, `"pplx"`, `"d3"`, `"autotrust-decision"`, `"d1"`) [decision/systemone.go:67-72]():
- **Default / `tev1`**: Formats questions into structured text prompts containing schema definitions and context, utilizing `renderers.PythonJSON` [decision/systemone.go:140](), [decision/prompts.go:55-70]().
- **`strands`**: Alternative structural encoding layout using `encodeStrands` [decision/strands.go:17-52]().

```mermaid
graph TD
    RequestPayload["api.SystemOneRequest"] --> Compile["decision.Compile"]
    Compile --> EncodingChoice{"EncodingType"}
    EncodingChoice -->|"d1"| D1Encode["encodeD1()"]
    EncodingChoice -->|"kev"| KevEncode["encodeKev() & validateKevLimits()"]
    EncodingChoice -->|"pplx"| PplxEncode["encodePPLX()"]
    EncodingChoice -->|"d3"| D3Encode["encodeD3()"]
    EncodingChoice -->|"autotrust-decision"| AutoTrustEncode["encodeAutoTrustDecision()"]
    EncodingChoice -->|"strands"| StrandsEncode["encodeStrands()"]
    EncodingChoice -->|"clef"| ClefEncode["encodeClef()"]
    EncodingChoice -->|"default / tev1"| DefaultEncode["compileField() & decisionPrompts()"]
    D1Encode --> ScoreReq["Compiled.Request (llm.ScoreRequest)"]
    KevEncode --> ScoreReq
    PplxEncode --> ScoreReq
    D3Encode --> ScoreReq
    AutoTrustEncode --> ScoreReq
    StrandsEncode --> ScoreReq
    ClefEncode --> ScoreReq
    DefaultEncode --> ScoreReq

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2: Compilation flow in the `decision` package mapping request schemas to execution formats using `decision.Compile()` [decision/systemone.go:67-170]().*

Sources: [decision/systemone.go:35-170](), [decision/types.go:10-15]()

### Question Types
Three primary question types are supported by `compileField`:
1. `noul`: Boolean statement verification mapping to `false` / `true` (or custom descriptions via criteria) [decision/systemone.go:219-225]().
2. `choice`: Multi-choice categorical selection mapping keys to text descriptions [decision/systemone.go:219](), [decision/strands.go:88-102]().
3. `score`: Rubric-based numerical scoring across sequential levels [decision/systemone.go:46-54](), [decision/strands.go:103-114]().

Sources: [decision/systemone.go:35-56](), [decision/strands.go:68-117]()

---

## 3. Core Scoring Data Structures

The backend inference engine communicates with the decision layer via shared abstractions defined in `decision/types.go` and `llm/score.go`.

### Key Structs and Answers
- `Request` / `Question`: Aliased from `api.SystemOneRequest` and `api.SystemOneQuestion` [decision/types.go:13-14]().
- `Compiled`: Holds the compiled `llm.ScoreRequest`, compiled fields, messages, and encoding identifier [decision/systemone.go:27-33]().
- `Response`: Returns the target model name, ordered map of `Answers`, `Usage` statistics, and optional cached token counts [decision/types.go:37-42]().
- `NoulAnswer`, `ChoiceAnswer`, `ScoreAnswer`: Structured answer formats containing probabilities, confidence scores, and legends [decision/types.go:46-64]().
- `ScoreRequest`, `ScoreResponse`, `ScoreRow`, `ScoreQuestion`, `ScoreField`, `ScorePointerRow`: Low-level scoring payload structures defined in `llm/score.go` [llm/score.go:17-86]().

Sources: [decision/types.go:1-64](), [llm/score.go:17-86]()

---

## 4. Backend Execution and Runner Plumbing

Different backends implement scoring execution using their respective runtime optimizations through the `llm.Scorer` interface.

### Runner Interface and Native Decisions
The `llm.Scorer` interface defines an optional runner capability for bounded decision scoring [llm/score.go:10-14]():
- **`Score(context.Context, ScoreRequest) (ScoreResponse, error)`**: Evaluates pre-compiled prompt rows or model-native decision head inputs (`NativeDecision`) [llm/score.go:13](), [llm/score.go:31]().
- **`NativeDecision`**: Carries an entire System One request directly to a model that renders and answers it internally [llm/score.go:31-38]().
- **`ScoreResponse`**: Returns calculated logits, input token counts, output token counts, cached token metrics, and raw JSON answers [llm/score.go:59-68]().

### Scorer Implementations (e.g. `laya` Model Architecture)
Specialized runners like the `laya` MLX runner implement the `model.Scorer` interface directly [mlxrunner/model/laya/score.go:16]():
- **`PrepareScore`**: Validates token constraints and builds bidirectional input sequences and marker positions [mlxrunner/model/laya/score.go:110-132]().
- **`FinishScore`**: Takes hidden states at marker positions, applies temperature scaling, and extracts float logits [mlxrunner/model/laya/score.go:136-141]().

Sources: [llm/score.go:1-86](), [server/systemone_test.go:27-74](), [mlxrunner/model/laya/score.go:1-170]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [create/qwen35_decision.go](create/qwen35_decision.go)
- [manifest/manifest.go](manifest/manifest.go)
- [manifest/manifest_test.go](manifest/manifest_test.go)
- [manifest/paths.go](manifest/paths.go)
- [mlx/stream.go](mlx/stream.go)
- [mlxrunner/cache/cache.go](mlxrunner/cache/cache.go)
- [mlxrunner/score.go](mlxrunner/score.go)
- [mlxrunner/score_hidden_test.go](mlxrunner/score_hidden_test.go)
- [mlxrunner/score_test.go](mlxrunner/score_test.go)
- [parser/expandpath_test.go](parser/expandpath_test.go)
- [parser/parser.go](parser/parser.go)
- [parser/parser_test.go](parser/parser_test.go)
- [server/capabilities_test.go](server/capabilities_test.go)
- [server/create.go](server/create.go)
- [server/gguf_metadata.go](server/gguf_metadata.go)
- [server/model.go](server/model.go)
- [server/model_list.go](server/model_list.go)
- [server/routes_create_test.go](server/routes_create_test.go)
- [server/routes_delete_test.go](server/routes_delete_test.go)
- [server/routes_list_test.go](server/routes_list_test.go)
- [types/model/config.go](types/model/config.go)

</details>



Model management in Ollama handles how models are defined, imported, converted, stored, and synchronized across local storage and cloud registries. This parent page provides a high-level overview of Ollama's model lifecycle architecture.

For comprehensive details, see the child pages:
- [Modelfiles](#4.1) — Complete reference for Modelfile syntax, parameters, templates, and the parser state machine [parser/parser.go:32-188]().
- [Model Registry and Layers](#4.2) — Manifest/layer architecture, manifest lists, content addressing, and name parsing [manifest/manifest.go:31-58]().
- [Model Conversion and Import](#4.3) — HuggingFace/Safetensors format conversion pipeline and MLX model builders [server/create.go:132-207]().
- [Model File Formats](#4.4) — GGUF format, GGML tensor types, metadata, and per-tensor safetensors blobs [manifest/manifest.go:39-41]().
- [Blob Transfer and Authentication](#4.5) — Blob upload/download protocols, sparse files, progress, and challenge-response flows [server/create.go:55-58]().
- [Quantization](#4.6) — Quantization types, process, MLX quantization support, and impact on performance [server/routes_create_test.go:232-269]().
- [Cloud Models](#4.7) — `:cloud` suffixes, signin integration, `OLLAMA_NO_CLOUD`, and cloud proxy routing [server/routes_delete_test.go:109-134]().
- [Legacy Store Compatibility Migration](#4.8) — The `compatmigrate/` package converting older GGUF manifests into llama.cpp-compatible manifest-list children [server/create.go:28-38]().

Sources: [parser/parser.go:32-188](), [server/create.go:28-207](), [manifest/manifest.go:31-58](), [server/routes_create_test.go:232-269](), [server/routes_delete_test.go:109-134]()

---

## Modelfiles

Modelfiles define model configurations, base parameters, system prompts, chat templates, and adapters using a declarative script format. The server parses incoming model creation payloads via `Server.CreateHandler` [server/create.go:72-82]() and resolves model names using `model.ParseName` [server/create.go:120-124](). Capabilities and configuration metadata are bound directly into `model.ConfigV2` structures [server/create.go:73-97]().

Title: "Modelfile Creation Pipeline"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    MF["ModelfileScript"]
    end

    subgraph "CodeEntitySpace"
    CH["server.Server.CreateHandler"]
    MN["model.ParseName"]
    CV["model.ConfigV2"]
    end

    MF --> CH
    CH --> MN
    CH --> CV
```
Sources: [server/create.go:72-124]()

For complete syntax and command definitions, see [Modelfiles](#4.1).

---

## Model Registry and Layers

Ollama employs a content-addressable storage model inspired by OCI image specifications. Models consist of a JSON manifest (`manifest.Manifest`) and immutable binary layers stored as content-addressable blobs [manifest/manifest.go:43-58](). Manifest lists support multi-runner configurations via `MediaTypeManifestList`, allowing single model names to resolve to runner-specific variants like GGUF or Safetensors [manifest/manifest.go:31-38](). Path resolution handles legacy and v2 directory structures [manifest/manifest.go:43-106]().

Title: "Content-Addressable Model Registry Flow"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
    ModelRef["ModelReference"]
    end

    subgraph "CodeEntitySpace"
    PN["model.ParseName"]
    PM["manifest.ParseNamedManifest"]
    NL["manifest.NewLayer"]
    end

    ModelRef --> PN
    PN --> PM
    PM --> NL
```
Sources: [manifest/manifest.go:31-106]()

For details on manifests, layer media types, and registry layouts, see [Model Registry and Layers](#4.2).

---

## Model Conversion and Import

Ollama supports importing model weights from external formats such as HuggingFace Safetensors and standard GGUF files. The conversion pipeline inspects user-supplied file maps via `detectModelTypeFromFiles`, validates options, and builds appropriate layers via `createSafetensorsModel` or manifest lists [server/create.go:132-207]().

For details on the conversion pipeline, supported architectures, and MLX builders, see [Model Conversion and Import](#4.3).

Sources: [server/create.go:132-207]()

---

## Model File Formats

Model weights are predominantly structured around the GGUF binary specification, embedding key-value metadata alongside tensor descriptors. For Apple Silicon environments, Ollama also utilizes content-addressable safetensors blob formats [manifest/manifest.go:39-41](). Configuration structures track format metadata, family types, and quantization levels [server/model.go:27-97]().

For deep dives into tensor layouts, quantization identifiers, and metadata parsing, see [Model File Formats](#4.4).

Sources: [manifest/manifest.go:39-41](), [server/model.go:27-97]()

---

## Blob Transfer and Authentication

Pushing and pulling models requires robust blob transfer protocols incorporating content hashing, resume capabilities, and authentication challenges. Ollama interacts with registries via chunked upload/download handlers validating blobs against canonical digests [server/create.go:55-58]().

For protocol specifications, retry strategies, and progress reporting, see [Blob Transfer and Authentication](#4.5).

Sources: [server/create.go:55-58]()

---

## Quantization

Quantization reduces memory footprints and accelerates inference by casting high-precision weights down to lower-bit representations (e.g., `Q4_K_M`). Ollama validates create-time quantization options and rejects unsupported configurations during model creation requests [server/routes_create_test.go:232-269]().

For mathematical breakdowns of quantization types and their performance impacts, see [Quantization](#4.6).

Sources: [server/routes_create_test.go:232-269]()

---

## Cloud Models

Cloud-hosted models enable seamless execution through remote proxy infrastructure, often designated by `:cloud` suffixes [server/routes_delete_test.go:109-134](). Authentication is managed via signin workflows, routing execution securely through cloud proxy endpoints.

For configuration flags like `OLLAMA_NO_CLOUD` and proxy routing mechanics, see [Cloud Models](#4.7).

Sources: [server/routes_delete_test.go:109-134]()

---

## Legacy Store Compatibility Migration

Ollama includes migration machinery via the `compatmigrate/` package to update older Ollama-format GGUF manifests found on disk into llama.cpp-compatible manifest-list children [server/create.go:28-38](). This handles family-specific converters, tensor layout rewrites, and background storage verification.

For implementation details on disk migrations and headroom checks, see [Legacy Store Compatibility Migration](#4.8).

Sources: [server/create.go:28-38]()

---

# Page: Modelfiles

# Modelfiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [discover/cuda_compat.go](discover/cuda_compat.go)
- [discover/cuda_compat_test.go](discover/cuda_compat_test.go)
- [docs/docker.mdx](docs/docker.mdx)
- [docs/gpu.mdx](docs/gpu.mdx)
- [docs/import.mdx](docs/import.mdx)
- [docs/linux.mdx](docs/linux.mdx)
- [docs/modelfile.mdx](docs/modelfile.mdx)
- [docs/template.mdx](docs/template.mdx)
- [docs/troubleshooting.mdx](docs/troubleshooting.mdx)
- [docs/windows.mdx](docs/windows.mdx)
- [parser/expandpath_test.go](parser/expandpath_test.go)
- [parser/parser.go](parser/parser.go)
- [parser/parser_test.go](parser/parser_test.go)
- [server/create.go](server/create.go)
- [server/model.go](server/model.go)
- [server/routes_create_test.go](server/routes_create_test.go)
- [server/routes_delete_test.go](server/routes_delete_test.go)
- [server/routes_list_test.go](server/routes_list_test.go)

</details>



## Purpose and Scope

A Modelfile is a text-based configuration file that serves as the blueprint for creating, customizing, and sharing models in Ollama. It defines base model weights, runtime parameters, system messages, prompt templates, fine-tuning adapters, speculative decoding drafts, parsers, renderers, and version requirements. 

This reference details the complete Modelfile syntax, internal parser implementation, instruction semantics, and the data flow that transforms a human-readable Modelfile into an `api.CreateRequest` processed by the Ollama server.

Sources: [parser/parser.go:30-183](), [docs/modelfile.mdx:1-45]()

## Modelfile Structure and Syntax

A Modelfile consists of a sequence of instruction lines. The basic format is:

```
INSTRUCTION arguments
```

- Instructions are case-insensitive and can appear in any order, with the exception that `FROM` is required.
- Comments begin with `#`.
- Multiline values are supported using triple quotes (`"""`).

### Syntax to Code Entity Mapping

The following diagram maps high-level conceptual Modelfile instructions to their internal Go data structures within the `parser` package.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_FROM["FROM Instruction"]
        NL_PARAM["PARAMETER Instruction"]
        NL_TEMPLATE["TEMPLATE Instruction"]
        NL_SYSTEM["SYSTEM Instruction"]
    end
    
    subgraph "CodeEntitySpace"
        CE_MOD["parser.Modelfile"]
        CE_CMD["parser.Command"]
        CE_NAME["Command.Name"]
        CE_ARGS["Command.Args"]
    end

    NL_FROM --> CE_MOD
    NL_PARAM --> CE_MOD
    NL_TEMPLATE --> CE_MOD
    NL_SYSTEM --> CE_MOD
    CE_MOD -- "contains" --> CE_CMD
    CE_CMD -- "stores" --> CE_NAME
    CE_CMD -- "stores" --> CE_ARGS
```

Sources: [parser/parser.go:30-41](), [parser/parser.go:56-183]()

## Parsing Architecture and State Machine

The parsing subsystem processes raw text readers into structured `Modelfile` representations.

### Core Parser Components

- `parser.Modelfile`: Holds a slice of `Command` structs representing every instruction line [parser/parser.go:30-32]().
- `parser.Command`: Represents a parsed instruction with a `Name` string and an `Args` string [parser/parser.go:34-41]().
- `ParseFile(r io.Reader) (*Modelfile, error)`: Entry point for reading and parsing streams, handling character encoding detection (UTF-8 and UTF-16 with BOM) [parser/parser.go:1-480]().
- `isValidCommand(cmd string) bool`: Validates recognized instruction tokens.
- `isValidMessageRole(role string) bool`: Validates message roles (`system`, `user`, `assistant`) for `MESSAGE` commands.

### Parser State Machine Flow

The parser operates as a state machine processing character streams line-by-line or token-by-token to handle quotes, whitespace, and multiline block delimiters.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_STREAM["Raw Modelfile Stream"]
    end

    subgraph "CodeEntitySpace"
        PF["parser.ParseFile()"]
        IVC["parser.isValidCommand()"]
        CMD["parser.Command"]
        MF["parser.Modelfile"]
    end

    NL_STREAM --> PF
    PF --> IVC
    IVC -->|Valid| CMD
    CMD -->|Appended| MF
```

Sources: [parser/parser.go:30-32](), [parser/parser.go:1-480]()

## Command Reference

| Instruction | Description | Example |
| --- | --- | --- |
| [`FROM`](#from-required) | Defines the base model (required). | `FROM llama3.2` |
| [`PARAMETER`](#parameter) | Sets runtime inference parameters. | `PARAMETER temperature 0.7` |
| [`DRAFT`](#draft) | Specifies a speculative decoding draft model. | `DRAFT ./assistant.gguf` |
| [`TEMPLATE`](#template) | Defines the prompt template structure. | `TEMPLATE """{{ .Prompt }}"""` |
| [`SYSTEM`](#system) | Sets the default system prompt message. | `SYSTEM You are an assistant.` |
| [`ADAPTER`](#adapter) | Applies LoRA or QLoRA fine-tuning adapters. | `ADAPTER ./adapter.safetensors` |
| [`MESSAGE`](#message) | Pre-populates chat message history. | `MESSAGE user: Hello` |
| [`RENDERER`](#renderer) | Selects a specific tool-calling renderer. | `RENDERER qwen3.5` |
| [`PARSER`](#parser) | Selects a specific thinking/tool parser. | `PARSER harmony` |
| [`CAPABILITY`](#capability) | Declares an additional model capability. | `CAPABILITY vision` |
| [`REQUIRES`](#requires) | Specifies the minimum Ollama server version. | `REQUIRES 0.14.0` |
| `LICENSE` | Specifies licensing terms. | `LICENSE MIT` |

Sources: [parser/parser.go:56-183](), [docs/modelfile.mdx:35-45]()

### FROM (Required)

The `FROM` instruction defines the base model. It maps to the internal `model` command [parser/parser.go:67-76]().

- **Existing Model:** `FROM llama3.2`
- **Safetensors Directory:** `FROM /path/to/safetensors/dir`
- **GGUF File:** `FROM ./model.gguf`

The parser expands local paths using `expandPath()` [parser/parser.go:68]() and computes file SHA256 hashes via `fileDigestMap()` [parser/parser.go:73]().

Sources: [parser/parser.go:65-91](), [parser/parser.go:218-278]()

### PARAMETER

The `PARAMETER` instruction configures inference behavior. Values are formatted and validated using `api.FormatParams()` [parser/parser.go:155]().

Common parameters include `num_ctx`, `temperature`, `top_k`, `top_p`, `repeat_penalty`, `num_predict`, and `stop`. Deprecated parameters (`penalize_newline`, `low_vram`, `f16_kv`, `mirostat`, etc.) trigger warnings [parser/parser.go:45-55]().

Sources: [parser/parser.go:45-55](), [parser/parser.go:150-174]()

### DRAFT

The `DRAFT` instruction specifies a speculative decoding companion model [parser/parser.go:93-113](). 

Enforcement prevents referencing the same local path as `FROM` via `rejectMatchingLocalPath()` [parser/parser.go:83-86]().

Sources: [parser/parser.go:83-86](), [parser/parser.go:93-113](), [parser/parser_test.go:90-103]()

### TEMPLATE and SYSTEM

- **TEMPLATE**: Sets the Go-template string assigned to `api.CreateRequest.Template` [parser/parser.go:126-127]().
- **SYSTEM**: Sets the default system prompt assigned to `api.CreateRequest.System` [parser/parser.go:128-129]().

Sources: [parser/parser.go:126-129]()

### ADAPTER

Applies fine-tuned LoRA weights. Computes file digests and populates `api.CreateRequest.Adapters` [parser/parser.go:114-125]().

Sources: [parser/parser.go:114-125]()

### MESSAGE, RENDERER, PARSER, CAPABILITY, and REQUIRES

- **MESSAGE**: Parses historical chat turns separated by `: ` into `api.Message` structs [parser/parser.go:151-153]().
- **RENDERER**: Configures custom output renderers (e.g., `gemma4`, `qwen3.5`) [parser/parser.go:132-133]().
- **PARSER**: Configures reasoning/thinking extraction parsers (e.g., `harmony`, `deepseek3`) [parser/parser.go:134-135]().
- **CAPABILITY**: Validates model capabilities using `model.Capability.IsValid()` and appends to `api.CreateRequest.Capabilities` [parser/parser.go:136-140]().
- **REQUIRES**: Validates minimum version semver constraints using `golang.org/x/mod/semver` [parser/parser.go:141-150]().

Sources: [parser/parser.go:132-153]()

## Data Flow: Modelfile to CreateRequest

The following diagram illustrates the transformation pipeline from raw Modelfile text sources to the server-consumable `api.CreateRequest`.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        TXT["Modelfile Text Source"]
    end

    subgraph "CodeEntitySpace"
        PARSE["parser.ParseFile()"]
        MF["parser.Modelfile"]
        CR["parser.Modelfile.CreateRequest()"]
        FDM["parser.fileDigestMap()"]
        REQ["api.CreateRequest"]
    end

    TXT --> PARSE
    PARSE --> MF
    MF --> CR
    CR --> FDM
    CR --> REQ
```

Sources: [parser/parser.go:56-183]()

## Implementation Details

### File Digest Calculation
When local paths (`FROM`, `DRAFT`, `ADAPTER`) are supplied, `fileDigestMap()` concurrently computes SHA256 hashes for each file using bounded goroutines via `golang.org/x/sync/errgroup` [parser/parser.go:218-278]().

Sources: [parser/parser.go:218-278]()

### Multiline Handling
Triple quotes (`"""`) allow multiline block arguments for templates and system instructions [parser/parser_test.go:32-38](). 

Sources: [parser/parser_test.go:32-38]()

---

# Page: Model Registry and Layers

# Model Registry and Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yaml](.golangci.yaml)
- [create/qwen35_decision.go](create/qwen35_decision.go)
- [manifest/manifest.go](manifest/manifest.go)
- [manifest/manifest_test.go](manifest/manifest_test.go)
- [manifest/paths.go](manifest/paths.go)
- [mlx/stream.go](mlx/stream.go)
- [mlxrunner/cache/cache.go](mlxrunner/cache/cache.go)
- [mlxrunner/score.go](mlxrunner/score.go)
- [mlxrunner/score_hidden_test.go](mlxrunner/score_hidden_test.go)
- [mlxrunner/score_test.go](mlxrunner/score_test.go)
- [server/capabilities_test.go](server/capabilities_test.go)
- [server/gguf_metadata.go](server/gguf_metadata.go)
- [server/model_list.go](server/model_list.go)
- [types/model/config.go](types/model/config.go)
- [types/model/name.go](types/model/name.go)
- [types/model/name_test.go](types/model/name_test.go)

</details>



## Purpose and Scope

This page provides full technical documentation for Ollama's model registry, content-addressable storage system, manifest/layer architecture, and model name parsing. It details how models are structured as content-addressed blobs, how manifest lists enable multi-runner support across different hardware execution backends (`mlx`, `ggml`, `llamacpp`), and how model names are parsed and resolved into local filesystem paths.

Sources: `[manifest/manifest.go:1-42]`, `[types/model/name.go:1-13]`, `[manifest/paths.go:1-42]`

---

## Model Name Parsing and Resolution

Model references provided by users or APIs are parsed into structured components using the `types/model` package `[types/model/name.go:1-3]()`. The core representation is the `Name` struct `[types/model/name.go:93-99]()`, which encapsulates the host, namespace, model name, tag, digest, and protocol scheme.

### Name Structure and Defaulting

When a model reference lacks fully qualified components (e.g., `llama3`), Ollama applies default values via `DefaultName()` `[types/model/name.go:52-59]()`:
- **Host**: `registry.ollama.ai` `[types/model/name.go:39]()`
- **Namespace**: `library` `[types/model/name.go:40]()`
- **Tag**: `latest` `[types/model/name.go:41]()`
- **Protocol Scheme**: `https` `[types/model/name.go:42]()`

The parsing flow is handled by `ParseName(s)` which merges bare parsed parts with defaults `[types/model/name.go:140-142]()`, or `ParseNameBare(s)` which performs raw string tokenization `[types/model/name.go:146-176]()`. Filepath conversions are handled by `ParseNameFromFilepath` `[types/model/name.go:178-197]()`.

### Diagram: Natural Language to Code Entity Space: Name Parsing Pipeline

```mermaid
graph TB
    subgraph "Natural Language Space"
        Input["UserInput: 'llama3' or 'host/ns/model:tag'"]
    end

    subgraph "Code Entity Space types/model"
        ParseBare["types/model.ParseNameBare(s)<br/>types/model/name.go:146"]
        RawName["types/model.Name struct<br/>types/model/name.go:93"]
        Def["types/model.DefaultName()<br/>types/model/name.go:52"]
        MergeOp["types/model.Merge(a, b)<br/>types/model/name.go:199"]
        FullyQual["Fully Qualified types.Name<br/>Host: registry.ollama.ai, Namespace: library"]
    end

    Input --> ParseBare
    ParseBare --> RawName
    RawName --> MergeOp
    Def --> MergeOp
    MergeOp --> FullyQual
```

Sources: `[types/model/name.go:38-207]`, `[types/model/name_test.go:15-141]`

---

## Manifest and Layer Architecture

Ollama's storage model is inspired by OCI/Docker distribution specifications. A model is defined by a `Manifest` structure `[manifest/manifest.go:43-57]()` which references a configuration blob and an ordered slice of immutable `Layer` objects.

### Manifest Fields

- `SchemaVersion`: Version integer (typically `2`) `[manifest/manifest.go:44]()`.
- `MediaType`: OCI or Ollama media type string `[manifest/manifest.go:45]()`.
- `Config`: A `Layer` object pointing to the model configuration JSON blob `[manifest/manifest.go:46]()`.
- `Layers`: An ordered slice of `Layer` objects representing weights, templates, and parameters `[manifest/manifest.go:47]()`.
- `Runner`: Optional target runner identifier `[manifest/manifest.go:48]()`.
- `Format`: Weight format, such as `safetensors` or `gguf` `[manifest/manifest.go:49-50]()`.
- `Manifests`: Child manifests if the object is a manifest list `[manifest/manifest.go:50]()`.

Sources: `[manifest/manifest.go:43-105]`

---

## Manifest Lists for Multiple Runners

Ollama supports serving multiple execution backends for the same model tag using manifest lists (`MediaTypeManifestList`, `[manifest/manifest.go:33]()`). A parent manifest list contains references to child manifests, each targeting a specific runner:
- `RunnerMLX`: `mlx` `[manifest/manifest.go:35]()`
- `RunnerGGML`: `ggml` `[manifest/manifest.go:36]()`
- `RunnerLlamaCPP`: `llamacpp` `[manifest/manifest.go:37]()`

When listing models via `/api/tags`, `server.listModels` and `server.describeModelRows` inspect manifest lists and expand child runner entries into distinct rows.

### Diagram: Natural Language to Code Entity Space: Manifest List Resolution

```mermaid
graph TB
    subgraph "API Client Space"
        API["GET /api/tags<br/>server/model_list.go:22"]
    end

    subgraph "Code Entity Space manifest and server Packages"
        ListModels["server.listModels(ctx)<br/>server/model_list.go:22"]
        ReadList["server.readManifestList(name)<br/>server/model_list.go:126"]
        ManifestStruct["manifest.Manifest struct<br/>manifest/manifest.go:43"]
        ChildIter["manifest.Manifests Child Iteration<br/>server/model_list.go:80"]
        GetModelRunner["server.GetModelForRunner(name, runner)<br/>server/model_list.go:102"]
    end

    API --> ListModels
    ListModels --> ReadList
    ReadList --> ManifestStruct
    ManifestStruct --> ChildIter
    ChildIter --> GetModelRunner
```

Sources: `[manifest/manifest.go:31-57]`, `[server/model_list.go:22-121]`

---

## Content-Addressable Storage and Registry Structure

All model layers and manifests are stored in a content-addressable blob store under the root models directory `[manifest/paths.go:43-58]()`.

### Directory Layout

- `manifests-v2/`: Stores version 2 manifests organized by canonical host, namespace, model name, and tag `[manifest/paths.go:24]`, `[manifest/paths.go:78-90]()`. Host names with ports have colons encoded as `%3A` `[manifest/paths.go:275-277]()`.
- `manifests/`: Legacy manifest storage directory `[manifest/paths.go:23]`, `[manifest/paths.go:43-45]()`.
- `blobs/`: Immutable content blobs named after their SHA256 content hashes `[manifest/manifest.go:22-24]()`.
- `metadata/`: Cached GGUF file metadata blocks extracted per blob digest for fast model inspection via `server.ggufMetadata` `[server/gguf_metadata.go:30-40]()`.

### Content Addressing Mechanism

Each blob filename matches the pattern `sha256-<64 hex chars>`, ensuring strict cryptographic integrity and automatic deduplication across different models and tags `[manifest/manifest.go:23]`, `[manifest/paths.go:32]()`.

Sources: `[manifest/paths.go:1-278]`, `[manifest/manifest.go:22-30]`, `[server/gguf_metadata.go:30-110]`

---

## Layer Types and Media Types

Ollama utilizes specific media types to differentiate the role of each layer in the manifest:

| Media Type | Description | Code Handling |
| :--- | :--- | :--- |
| `application/vnd.ollama.image.model` | Model weights (`gguf` or `safetensors`) | Resolved to weight path `[manifest/manifest.go:39-40]()` |
| `application/vnd.ollama.image.projector` | Vision encoder / projector weights | Appended to projector paths |
| `application/vnd.ollama.image.adapter` | LoRA adapter weights | Appended to adapter paths |
| `application/vnd.ollama.image.template` | Go prompt template | Read and compiled by template engine |
| `application/vnd.ollama.image.params` | Model parameters (JSON) | Decoded into inference options |
| `application/vnd.ollama.image.json` | Model configuration layer | Read via `Manifest.ReadConfigJSON` `[manifest/manifest.go:235-242]()` |

Sources: `[manifest/manifest.go:197-246]`

---

## Summary of Key Code Entities

| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `model.Name` | `types/model/name.go` | Structured model reference parser and container `[types/model/name.go:93-99]()` |
| `manifest.Manifest` | `manifest/manifest.go` | Manifest and manifest-list JSON descriptor struct `[manifest/manifest.go:43-57]()` |
| `manifest.V2PathForName` | `manifest/paths.go` | Resolves on-disk V2 manifest paths for given model names `[manifest/paths.go:78-90]()` |
| `server.ggufMetadata` | `server/gguf_metadata.go` | Extracts and caches GGUF key-value metadata per blob `[server/gguf_metadata.go:30-40]()` |

Sources: `[types/model/name.go:93-99]`, `[manifest/manifest.go:43-57]`, `[manifest/paths.go:78-90]`, `[server/gguf_metadata.go:30-40]`

---

# Page: Model Conversion and Import

# Model Conversion and Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [create/autotrust_decision_test.go](create/autotrust_decision_test.go)
- [create/classify.go](create/classify.go)
- [create/create.go](create/create.go)
- [create/inkling2.go](create/inkling2.go)
- [create/inkling_test.go](create/inkling_test.go)
- [create/metadata.go](create/metadata.go)
- [create/metadata_test.go](create/metadata_test.go)
- [create/pipeline.go](create/pipeline.go)
- [create/pipeline_test.go](create/pipeline_test.go)
- [create/prequant.go](create/prequant.go)
- [create/qwen35_decision_test.go](create/qwen35_decision_test.go)
- [decision/autotrust_decision_test.go](decision/autotrust_decision_test.go)
- [decision/d3.go](decision/d3.go)
- [integration/mlx_batching_test.go](integration/mlx_batching_test.go)
- [integration/vision_ocr_test.go](integration/vision_ocr_test.go)
- [mlxrunner/model/architectures/architectures.go](mlxrunner/model/architectures/architectures.go)
- [mlxrunner/model/autotrustdecision/config.go](mlxrunner/model/autotrustdecision/config.go)
- [mlxrunner/model/autotrustdecision/config_test.go](mlxrunner/model/autotrustdecision/config_test.go)
- [mlxrunner/model/phonon/mimi.go](mlxrunner/model/phonon/mimi.go)
- [mlxrunner/nn/sdpa.go](mlxrunner/nn/sdpa.go)
- [parser/expandpath_test.go](parser/expandpath_test.go)
- [parser/parser.go](parser/parser.go)
- [parser/parser_test.go](parser/parser_test.go)
- [server/create.go](server/create.go)
- [server/model.go](server/model.go)
- [server/routes_create_test.go](server/routes_create_test.go)
- [server/routes_delete_test.go](server/routes_delete_test.go)
- [server/routes_list_test.go](server/routes_list_test.go)

</details>



This page documents the model conversion and import system in Ollama, which transforms models from external formats (primarily HuggingFace/Safetensors) into Ollama's internal formats. The system supports traditional GGUF conversion for standard backends and a specialized safetensors-based import pipeline for the MLX-based runner on Apple Silicon.

## Overview

The conversion and import system serves as the entry point for bringing external weights and configurations into Ollama's content-addressable storage. It extracts configuration metadata via `inferSafetensorsConfig`, processes tokenizers, validates tensor shapes, plans transformations, and builds the manifest layer structure required by runtime executors.

Sources: [create/pipeline.go:35-174](), [create/metadata.go:19-113]()

## Supported Input Formats and Architectures

Ollama detects input formats by inspecting directory layouts, configuration files, and binary headers.

| Format | Description | Detection Method | Use Case |
|---|---|---|---|
| **Safetensors** | HuggingFace tensor serialization | `config.json` + `*.safetensors` files | HuggingFace imports & Apple Silicon MLX runner |
| **GGUF** | GGML Universal File Format | File extension or manifest definition | Standard cross-platform inference |

```mermaid
graph TB
    Input["FileInput"]
    CheckDir["create.IsSafetensorsModelDir"]
    Safetensors["SafetensorsFormat"]
    GGUF["GGUFFormat"]
    
    Input --> CheckDir
    CheckDir -->|true| Safetensors
    CheckDir -->|false| GGUF
```

**Diagram: File Format Detection Flow**

Sources: [create/pipeline.go:35-174]()

### Supported MLX Architectures
Ollama's MLX runner and conversion pipelines support a wide array of architectures registered via anonymous imports in `mlxrunner/model/architectures/architectures.go`:
- **Qwen Families**: `Qwen3ForCausalLM`, `Qwen3_5ForCausalLM`, `Qwen3_5MoeForConditionalGeneration`, `Qwen3_5Model` (Perplexity/d3 decision sidecars), `Qwen4ExpForConditionalGeneration` [mlxrunner/model/architectures/architectures.go:8-26](), [create/metadata.go:27-46]()
- **Decision Models**: `ClefForDecision`, `StrandsDeciderForDecision`, `KevForDecision`, `LayaForDecision`, `D1Model` [mlxrunner/model/architectures/architectures.go:4-18](), [create/metadata.go:47-63]()
- **Multimodal & Speech**: `Lfm3ForCausalLM`, `Lfm3VlForConditionalGeneration`, `Lfm3OmniForConditionalGeneration`, `Lfm3AudioForConditionalGeneration`, and `Phonon` [mlxrunner/model/architectures/architectures.go:19-22](), [create/metadata.go:87-94]()

Sources: [mlxrunner/model/architectures/architectures.go:1-29](), [create/metadata.go:27-94]()

## The Safetensors Import Pipeline (`create.Create`)

The core import pipeline is coordinated by `create.Create` [create/pipeline.go:35-174](). It reads model inventories via `ReadInventory`, infers metadata configurations via `inferSafetensorsConfig`, validates architectures, plans tensor distributions, and writes individual blob layers into content-addressable storage.

```mermaid
graph LR
    subgraph SourceDirectory
        Dir["ModelDirectory"]
        Cfg["config.json"]
        Weights["SafetensorsFiles"]
    end
    
    subgraph CreatePipeline
        ReadInv["ReadInventory"]
        InferCfg["inferSafetensorsConfig"]
        Classify["Classify"]
        Plan["Plan"]
        Write["WriteBlobs"]
    end
    
    subgraph BlobStore
        Store["StoreWriteBlob"]
        Manifest["ManifestWriter"]
    end
    
    Dir --> ReadInv
    Cfg --> InferCfg
    Weights --> Plan
    ReadInv --> Classify
    Classify --> Plan
    Plan --> Write
    Write --> Store
    Store --> Manifest
```

**Diagram: Safetensors Import Pipeline Data Flow**

Sources: [create/pipeline.go:35-174](), [create/metadata.go:19-113]()

## Configuration Inference and Capabilities

`inferSafetensorsConfig` inspects the configuration file, chat templates (`readChatTemplateStrict`), and generation parameters (`readHFGenerationDefaults`) to establish the target `model.ConfigV2` structure [create/metadata.go:19-113](). 

- **Capabilities Detection**: `detectCapabilitiesFromConfig` evaluates whether a model includes vision components, audio configurations, or thinking blocks (such as Qwen 3.5/4 families) [create/metadata.go:158-181]().
- **Specialized Deciders**: Architectures like `Qwen3_5Model` or `ClefForDecision` require specific decision sidecars and assign corresponding renderer names (`pplx`, `d3`, `clef`, `strands`, `kev`, `d1`) [create/metadata.go:27-63]().

Sources: [create/metadata.go:19-128](), [create/metadata.go:158-181]()

## Tensor Planning and Quantization Policy (`create.Plan`)

The planner turns an inventory and its classification into an ordered list of `BlobSpec` entities without reading the actual weight data [create/pipeline.go:131-134](). 

- **Float Models**: Standard linear weights are mapped to specific `BlobSpec` definitions.
- **Quantization Rules**: Dynamic quantization determines whether weights should be quantized, skipping sensitive regions like routing gates, RMS norms, layer norms, biases, and audio encoders [create/pipeline.go:95-100]().
- **Specialized Transforms**: Multimodal models like LFM3 use dedicated transforms to quantize only the language backbone while keeping vision, audio encoders, and speech decoders at source precision [create/pipeline.go:51-54]().

Sources: [create/pipeline.go:51-134]()

## Bridging Natural Language Space to Code Entity Space

### Local Import and Manifest Code Mapping
The following diagram connects user-facing model import concepts to their concrete Go functions in the `create` and `server` packages.

```mermaid
graph TB
    NLImport["ImportSafetensorsDirectory"] --> CodeCreateModel["server.CreateHandler"]
    CodeCreateModel --> CodePipeline["create.Create"]
    CodePipeline --> CodeReadInv["create.ReadInventory"]
    CodePipeline --> CodeInferCfg["create.inferSafetensorsConfig"]
    CodePipeline --> CodePlan["create.Plan"]
    CodePipeline --> CodeWriteBlobs["create.WriteBlobs"]
    
    subgraph CodeEntitySpace
        CodeCreateModel
        CodePipeline
        CodeReadInv
        CodeInferCfg
        CodePlan
        CodeWriteBlobs
    end
```

**Diagram: Safetensors Creation Code Mapping**

Sources: [server/create.go:192-207](), [create/pipeline.go:35-174]()

### Metadata Inference and Capability Detection Flow
The following diagram links metadata parsing workflows and configuration extraction steps to internal package code entities.

```mermaid
graph TB
    NLInfer["InferModelConfiguration"] --> CodeInferCfg["create.inferSafetensorsConfig"]
    CodeInferCfg --> CodeTemplate["create.readChatTemplateStrict"]
    CodeInferCfg --> CodeDefaults["create.readHFGenerationDefaults"]
    CodeInferCfg --> CodeCaps["create.detectCapabilitiesFromConfig"]
    
    subgraph CodeEntitySpace
        CodeInferCfg
        CodeTemplate
        CodeDefaults
        CodeCaps
    end
```

**Diagram: Metadata Inference Code Mapping**

Sources: [create/metadata.go:19-128](), [create/metadata.go:158-196]()

---

# Page: Model File Formats

# Model File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [create/qwen35_decision.go](create/qwen35_decision.go)
- [fs/gguf/file_type.go](fs/gguf/file_type.go)
- [fs/gguf/gguf.go](fs/gguf/gguf.go)
- [fs/gguf/gguf_internal_test.go](fs/gguf/gguf_internal_test.go)
- [fs/gguf/gguf_test.go](fs/gguf/gguf_test.go)
- [fs/gguf/keyvalue.go](fs/gguf/keyvalue.go)
- [fs/gguf/keyvalue_test.go](fs/gguf/keyvalue_test.go)
- [fs/gguf/lazy.go](fs/gguf/lazy.go)
- [fs/gguf/reader.go](fs/gguf/reader.go)
- [fs/gguf/tensor.go](fs/gguf/tensor.go)
- [manifest/manifest.go](manifest/manifest.go)
- [manifest/manifest_test.go](manifest/manifest_test.go)
- [manifest/paths.go](manifest/paths.go)
- [mlx/stream.go](mlx/stream.go)
- [mlxrunner/cache/cache.go](mlxrunner/cache/cache.go)
- [mlxrunner/score.go](mlxrunner/score.go)
- [mlxrunner/score_hidden_test.go](mlxrunner/score_hidden_test.go)
- [mlxrunner/score_test.go](mlxrunner/score_test.go)
- [server/capabilities_test.go](server/capabilities_test.go)
- [server/gguf_metadata.go](server/gguf_metadata.go)
- [server/model_list.go](server/model_list.go)
- [types/model/config.go](types/model/config.go)

</details>



This page documents the file formats used by Ollama for storing and loading models, focusing on the GGUF format and the `fs/gguf` reader implementation, GGML tensor types, metadata access via the lazy loading system, and per-tensor safetensors blob handling used in model conversion and MLX-based workflows.

Sources: [fs/gguf/gguf.go:40-54](), [fs/gguf/tensor.go:93-154](), [fs/gguf/lazy.go:9-18]()

---

## GGUF Binary Structure and Container Implementation

Ollama uses GGUF as its primary model file format. A GGUF file begins with a 4-byte magic number (`GGUF` for little-endian or `FUGG` for big-endian), a 32-bit version number, tensor and key-value counts, followed by metadata key-values, tensor metadata headers, alignment padding, and raw tensor data blocks.

Title: GGUF Binary Layout and Code Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Header["File Header (Magic & Version)"]
        NL_KV["Metadata KV Pairs"]
        NL_Tensor["Tensor Metadata & Shape"]
        NL_Data["Raw Tensor Weight Blocks"]
    end

    subgraph "Code Entity Space"
        ContainerGGUF["File struct<br/>fs/gguf/gguf.go"]
        GGUFStruct["TensorInfo struct<br/>fs/gguf/tensor.go"]
        FileOpen["gguf.Open()<br/>fs/gguf/gguf.go"]
        LazyLoad["lazy[T] type<br/>fs/gguf/lazy.go"]
    end

    NL_Header --> ContainerGGUF
    NL_KV --> FileOpen
    NL_Tensor --> GGUFStruct
    NL_Data --> LazyLoad
    
    ContainerGGUF -.-> GGUFStruct
    FileOpen -.-> LazyLoad
```

The container implementation is managed by the `File` struct (`fs/gguf/gguf.go`), which initializes a buffered reader (`bufferedReader` in `fs/gguf/reader.go`) to stream chunks, validates magic bytes and version constraints, and computes section alignments based on the `general.alignment` key-value property.

Sources: [fs/gguf/gguf.go:40-135](), [fs/gguf/lazy.go:20-59](), [fs/gguf/reader.go:8-23]()

---

## GGML Tensor Types and Quantization Formats

GGUF files encode weights using specific tensor data types (`TensorType`). Ollama supports various quantization levels and tensor layouts to optimize VRAM usage and inference speed.

### Supported Tensor Types

The `TensorType` type represents scalar and quantized block layouts such as full precision floats (`TensorTypeF32`), half-precision floats (`TensorTypeF16`), and various K-quantization formats (e.g., `TensorTypeQ4_0`, `TensorTypeQ4_1`, `TensorTypeQ8_0`, `TensorTypeQ4_K`, `TensorTypeMXFP4`, `TensorTypeNVFP4`).

Sources: [fs/gguf/tensor.go:93-154](), [fs/gguf/file_type.go:3-51]()

### Tensor Byte Calculation

The `TensorInfo` struct computes byte sizes and value counts dynamically based on tensor dimensions (`Shape`) and `TensorType` block characteristics (`blockSize()` and `typeSize()`).

Title: Tensor Metadata and Byte Calculation Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Query["Query Tensor Shape & Quantization Type"]
        NL_Compute["Compute Block Size & Byte Offsets"]
    end

    subgraph "Code Entity Space"
        TensorInfoStruct["TensorInfo struct<br/>fs/gguf/tensor.go"]
        NumBytesFunc["TensorInfo.NumBytes()<br/>fs/gguf/tensor.go"]
        TypeSizeFunc["TensorType.typeSize()<br/>fs/gguf/tensor.go"]
        BlockSizeFunc["TensorType.blockSize()<br/>fs/gguf/tensor.go"]
    end

    NL_Query --> TensorInfoStruct
    NL_Compute --> NumBytesFunc
    NumBytesFunc -.-> TypeSizeFunc
    NumBytesFunc -.-> BlockSizeFunc
```

`TensorInfo.NumBytes()` validates that row sizes are multiples of block sizes, checking against integer overflows during block multiplication.

Sources: [fs/gguf/tensor.go:8-80](), [fs/gguf/tensor.go:156-258]()

---

## Metadata Access and Lazy Loading

Metadata is stored as a key-value dictionary within the GGUF structure. Ollama implements a lazy loading mechanism (`fs/gguf/lazy.go`) to defer parsing of key-values and tensor information until requested, utilizing `iter.Pull` iterators.

Title: Metadata and Tensor Access Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Query["Request Architecture / Block Count / Tensors"]
        NL_Iterate["Iterate Key-Values & Tensor Infos"]
    end

    subgraph "Code Entity Space"
        GGML_KV["KeyValue struct<br/>fs/gguf/keyvalue.go"]
        GGFile_Open["gguf.Open()<br/>fs/gguf/gguf.go"]
        LazyStruct["lazy[T]<br/>fs/gguf/lazy.go"]
        ReadTensor["gguf.readTensor()<br/>fs/gguf/gguf.go"]
    end

    NL_Query --> GGML_KV
    NL_Iterate --> LazyStruct
    GGML_KV -.-> GGFile_Open
    GGFile_Open -.-> ReadTensor
    ReadTensor -.-> LazyStruct
```

The `lazy[T]` struct maintains an iterator that parses items on-demand, caching successfully read elements and executing success callbacks (such as boundary alignment verification via `File.alignment()`) upon completion. Key values are wrapped in the `Value` type, providing type-safe accessor methods such as `Int()`, `Uint()`, `Float()`, `Bool()`, `String()`, and their slice variants (`Ints()`, `Strings()`, etc.) using reflection helpers.

Sources: [fs/gguf/gguf.go:120-135](), [fs/gguf/keyvalue.go:8-122](), [fs/gguf/lazy.go:9-59]()

---

## Safetensors and Per-Tensor Blob Formats

In addition to GGUF, Ollama parses `safetensors` files during model conversion and utilizes per-tensor safetensors blob representations for specialized architectures and Apple Silicon runners (`manifest.FormatSafetensors`).

A safetensors file consists of an 8-byte little-endian integer representing the JSON header length, followed by the JSON header containing tensor dtypes, shapes, and byte offsets, and finally the raw binary tensor payload.

Sources: [manifest/manifest.go:39-41](), [server/images_test.go:30-63]()

---

# Page: Blob Transfer and Authentication

# Blob Transfer and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auth/auth.go](auth/auth.go)
- [server/auth.go](server/auth.go)
- [server/auth_test.go](server/auth_test.go)
- [server/download.go](server/download.go)
- [server/download_test.go](server/download_test.go)
- [server/upload.go](server/upload.go)
- [transfer/download.go](transfer/download.go)
- [transfer/redirect.go](transfer/redirect.go)
- [transfer/redirect_test.go](transfer/redirect_test.go)
- [transfer/sparse_other.go](transfer/sparse_other.go)
- [transfer/sparse_windows.go](transfer/sparse_windows.go)
- [transfer/transfer.go](transfer/transfer.go)
- [transfer/transfer_test.go](transfer/transfer_test.go)
- [transfer/upload.go](transfer/upload.go)
- [types/errtypes/errtypes.go](types/errtypes/errtypes.go)

</details>



## Purpose and Scope

This page details Ollama's blob download and upload protocol, including parallel transfer mechanisms, resume capabilities, randomized exponential backoff retry strategies, the `WWW-Authenticate` challenge-response flow, progress reporting, sparse file optimizations, and security validations against Server-Side Request Forgery (SSRF) during redirects. Blobs are the fundamental storage units for model data in Ollama's content-addressable storage system. For information about how blobs fit into the model registry structure, see [Model Registry and Layers](). For details on the GGUF blob format, see [Model File Formats]().

Sources: [server/download.go:1-29](), [server/upload.go:1-26](), [transfer/transfer.go:1-42]()

---

## Content-Addressable Storage and Sparse Files

Ollama stores blobs in a content-addressable system where each blob is identified by its SHA256 digest. Blobs are stored in the `~/.ollama/blobs/` directory with filenames matching their digest.

### Partial File Management

During downloads, the system creates temporary files with naming conventions that support resume:

| File Type | Naming Pattern | Purpose |
|-----------|---------------|---------|
| Main partial file | `<blob-path>-partial` | Sparse file containing all download parts [server/download.go:222]() |
| Part metadata | `<blob-path>-partial-<N>` | JSON metadata for resume capability [server/download.go:107-111]() |

Sources: [server/download.go:107-111](), [server/download.go:222-225]()

### Sparse File Optimization

On Windows, downloaded files are marked as sparse using `windows.FSCTL_SET_SPARSE` via the `setSparse` function in [transfer/sparse_windows.go:11-31]() and [server/download.go:228]() to avoid allocating disk space for unfilled regions. This optimization allows immediate truncation to the full blob size without consuming disk space until data is written. On Unix-like systems, filesystems typically handle this automatically via [transfer/sparse_other.go:7-12]().

Sources: [transfer/sparse_windows.go:11-31](), [transfer/sparse_other.go:7-12](), [server/download.go:228]()

---

## Download Protocol

### Download Architecture

The download process is managed by the `server.blobDownload` struct [server/download.go:42-56](), which coordinates multiple `server.blobDownloadPart` workers [server/download.go:58-68]() via `Prepare` [server/download.go:131-186](), `Run` [server/download.go:188-191](), and `run` [server/download.go:219-272]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DL["BlobDownloadProcess"]
    end
    subgraph "CodeEntitySpace"
        blobDL["server.blobDownload"]
        Prepare["blobDownload.Prepare()"]
        Run["blobDownload.Run()"]
        runInternal["blobDownload.run()"]
        parts["server.blobDownloadPart"]
        partialFile["os.File"]
    end
    DL --> blobDL
    blobDL --> Prepare
    Prepare --> Run
    Run --> runInternal
    runInternal --> parts
    parts --> partialFile
```

Sources: [server/download.go:42-68](), [server/download.go:131-191](), [server/download.go:219-272]()

### Part Size Calculation

The download system divides blobs into parallel parts based on total size, governed by constants defined in [server/download.go:100-104]():
- `numDownloadParts`: `16` [server/download.go:101]()
- `minDownloadPartSize`: `100 * format.MegaByte` [server/download.go:102]()
- `maxDownloadPartSize`: `1000 * format.MegaByte` [server/download.go:103]()

**Part Size Algorithm:**
1. Calculate `size = total / numDownloadParts` [server/download.go:159]()
2. Clamp to range `[minDownloadPartSize, maxDownloadPartSize]` [server/download.go:160-165]()
3. Divide blob into parts of this size via [server/download.go:167-178]()

Sources: [server/download.go:100-104](), [server/download.go:159-178]()

### Resume Capability

The download system supports resuming interrupted downloads by persisting part metadata in JSON format via `blobDownloadPart.MarshalJSON` [server/download.go:77-84]() and `UnmarshalJSON` [server/download.go:86-98](). During `Prepare`, existing partial part files are scanned and loaded [server/download.go:132-148]().

Sources: [server/download.go:77-98](), [server/download.go:132-148]()

### Retry and Backoff Strategy

The download system implements randomized exponential backoff via `newBackoff` [server/download.go:193-217]() and stall detection via `downloadStallTimeout` [server/download.go:106]() (defaulting to 30 seconds).

**Backoff Characteristics (`server/download.go`):**
- Formula: `min(n^2 * 10ms, maxBackoff)` [server/download.go:204]()
- Randomization: `d = time.Duration(float64(d) * (rand.Float64() + 0.5))` to prevent thundering herds [server/download.go:207-208]()
- Max retries limit: `maxRetries = 6` [server/download.go:32]()

Sources: [server/download.go:32-38](), [server/download.go:193-217](), [server/download.go:236-272]()

### Redirect Validation and Security

Blob downloads and uploads frequently receive redirect responses (HTTP 301, 302, 307, 308) pointing to content delivery networks (CDNs). To prevent Server-Side Request Forgery (SSRF) and security bypasses, Ollama validates redirect targets via `transfer.ValidateRedirectTarget` [transfer/redirect.go:160-191]() and `transfer.ValidateRedirectScheme` [transfer/redirect.go:116-130]().
- **Scheme Check:** HTTPS session redirects cannot downgrade to cleartext HTTP unless the base URL was already insecure [transfer/redirect.go:116-130]().
- **IP Resolution:** Redirect targets are checked against blocked IPv4/IPv6 private and special-purpose ranges unless `AllowPrivateHosts` is explicitly enabled [transfer/redirect.go:47-70](), [transfer/redirect.go:160-191]().

Sources: [transfer/redirect.go:47-191](), [server/download.go:264]()

---

## Upload Protocol

### Upload Architecture

The `server.blobUpload` struct [server/upload.go:30-47]() manages the lifecycle of a blob upload, including cross-repository mounting via `Prepare` [server/upload.go:55-125]() and chunked PATCH/PUT requests executed in `Run` [server/upload.go:129-216]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UL["BlobUploadProcess"]
    end
    subgraph "CodeEntitySpace"
        blobUL["server.blobUpload"]
        PrepareUL["blobUpload.Prepare()"]
        RunUL["blobUpload.Run()"]
        uploadPart["blobUpload.uploadPart()"]
        Commit["Final PUT Commit Request"]
    end
    UL --> blobUL
    blobUL --> PrepareUL
    PrepareUL --> RunUL
    RunUL --> uploadPart
    RunUL --> Commit
```

Sources: [server/upload.go:30-47](), [server/upload.go:55-125](), [server/upload.go:129-216]()

### Cross-Repository Blob Mounting

Before uploading, the system attempts to mount the blob from another repository if it already exists in the registry by appending `mount` and `from` query parameters to the request URL [server/upload.go:61-66]() and inspecting the response status code (`http.StatusCreated`) [server/upload.go:88-92]().

Sources: [server/upload.go:61-66](), [server/upload.go:88-92]()

### MD5 Checksum and ETag

The upload system generates a multi-part MD5 ETag for integrity verification [server/upload.go:185-193](). Each part's MD5 is accumulated and formatted into an ETag sent during the commit request [server/upload.go:190-193]().

Sources: [server/upload.go:185-193](), [server/upload.go:230-233]()

---

## Authentication Protocol and Code Entity Mapping

### Registry Challenge-Response Flow

Ollama implements the OCI/Docker registry authentication flow. When a request returns a `401 Unauthorized`, the client parses the `WWW-Authenticate` header into a `registryChallenge` struct [server/auth.go:22-26]().

```mermaid
sequenceDiagram
    participant Client as "server/auth.go"
    participant Registry as "Registry Server"
    participant Auth as "Auth Realm"
    
    Client->>Registry: "Request (no auth)"
    Registry-->>Client: "401 Unauthorized (WWW-Authenticate)"
    
    Note over Client: "registryChallenge struct parsed (22-26)"
    
    Client->>Auth: "getAuthorizationToken() (53)"
    Note over Client: "Sign with ~/.ollama/id_ed25519 via auth.Sign()"
    Auth-->>Client: "api.TokenResponse (JWT)"
    
    Client->>Registry: "Retry with Authorization: Bearer {token}"
```

Sources: [server/auth.go:22-51](), [server/auth.go:53-100]()

### SSH Key-Based Signing

Ollama uses SSH key signing to authenticate with the registry auth server [auth/auth.go:53-85](). It signs a string containing the method, URL, and a hash of the body using `auth.Sign` [server/auth.go:68]().

- **Key Location:** `~/.ollama/id_ed25519` [auth/auth.go:19-27]()
- **Signature Format:** `{pubkey_blob}:{signature_blob}` [auth/auth.go:84]()

Sources: [auth/auth.go:53-85](), [server/auth.go:64-73]()

---

## Progress Tracking

### Progress Bar Logic

The progress system handles rate calculation and human-readable formatting of transfer speeds via terminal renderers and progress buffers.

| Feature | Implementation |
|---------|----------------|
| Rate Calculation | Throttled time-bucket sampling via progress bar components |
| Rate & Speed Calculation | Evaluated across sliding time windows |
| Unit Formatting | `format.HumanBytes` |
| Terminal Rendering | ANSI escape sequences and buffer control |

Sources: [server/download.go:122-129](), [server/upload.go:231]()

---

# Page: Quantization

# Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [create/classify.go](create/classify.go)
- [create/inkling2.go](create/inkling2.go)
- [create/inkling_test.go](create/inkling_test.go)
- [create/prequant.go](create/prequant.go)
- [fs/gguf/file_type.go](fs/gguf/file_type.go)
- [fs/gguf/gguf.go](fs/gguf/gguf.go)
- [fs/gguf/gguf_internal_test.go](fs/gguf/gguf_internal_test.go)
- [fs/gguf/gguf_test.go](fs/gguf/gguf_test.go)
- [fs/gguf/keyvalue.go](fs/gguf/keyvalue.go)
- [fs/gguf/keyvalue_test.go](fs/gguf/keyvalue_test.go)
- [fs/gguf/lazy.go](fs/gguf/lazy.go)
- [fs/gguf/reader.go](fs/gguf/reader.go)
- [fs/gguf/tensor.go](fs/gguf/tensor.go)
- [integration/README.md](integration/README.md)
- [integration/api_test.go](integration/api_test.go)
- [integration/basic_test.go](integration/basic_test.go)
- [integration/concurrency_test.go](integration/concurrency_test.go)
- [integration/context_test.go](integration/context_test.go)
- [integration/embed_test.go](integration/embed_test.go)
- [integration/llm_image_test.go](integration/llm_image_test.go)
- [integration/max_queue_test.go](integration/max_queue_test.go)
- [integration/mlx_batching_test.go](integration/mlx_batching_test.go)
- [integration/quantization_test.go](integration/quantization_test.go)
- [integration/tools_test.go](integration/tools_test.go)
- [integration/utils_test.go](integration/utils_test.go)
- [integration/vision_ocr_test.go](integration/vision_ocr_test.go)
- [integration/vision_test.go](integration/vision_test.go)
- [mlxrunner/nn/sdpa.go](mlxrunner/nn/sdpa.go)
- [server/logprob.go](server/logprob.go)

</details>



This page details the implementation, data flow, formats, and planning processes associated with quantization in Ollama. Quantization reduces the precision of model weights and runtime data structures to decrease memory usage and improve inference performance. Ollama handles quantization across GGUF-based execution backends (`fs/gguf/tensor.go`) and local/server-side import pipelines with MLX and GPU acceleration support.

## Overview

Quantization represents floating-point values using fewer bits. Instead of storing each weight as a 32-bit float (`F32`) or 16-bit float (`F16`), quantization schemes use as few as 2 to 8 bits per value. Ollama supports quantization in several contexts:
- **Model Weight Quantization (GGUF)**: Weights stored in GGUF files using block-based tensor types and size calculations defined in `fs/gguf/tensor.go` [fs/gguf/tensor.go:8-80]().
- **File Opening and Parsing**: Low-level GGUF header, metadata, and tensor directory parsing implemented in `fs/gguf/gguf.go` [fs/gguf/gguf.go:56-118]().
- **Safetensors Import and Pre-quantization**: Converting and planning pre-quantized weights (such as NVFP4, MXFP4, and modelopt formats) or applying dynamic quantization during model creation via `create.Plan` and `create.planPrequantized` [create/plan.go:96-118](), [create/prequant.go:94-182]().
- **MLX Per-Tensor Quantization & Metadata Scanning**: Pre-scanned tensor quantization metadata managed by `model.Root` and read via `model.Open` during model building and loading [mlxrunner/model/root.go:13-64]().

Sources: [fs/gguf/tensor.go:8-80](), [fs/gguf/gguf.go:56-118](), [create/plan.go:96-118](), [create/prequant.go:94-182](), [mlxrunner/model/root.go:13-64]()

## Quantization Format Taxonomy

Ollama supports a wide range of quantization types, normalization aliases, and pre-quantized file layouts. GGUF tensor types are enumerated in `fs/gguf/tensor.go`, categorizing high-precision floats, legacy block formats, K-quant variants, and advanced microscaling formats [fs/gguf/tensor.go:93-155]().

Title: "Quantization Format Taxonomy and Classification"
```mermaid
graph TB
    subgraph "Quantization Formats"
        Float["Floating Point"]
        Legacy["Legacy GGML"]
        KSeries["K-Series"]
        Advanced["Advanced / Microscaling"]
    end
    
    Float --> F32["TensorTypeF32 (32-bit)"]
    Float --> F16["TensorTypeF16 (16-bit)"]
    Float --> BF16["TensorTypeBF16 (BFloat16)"]
    
    Legacy --> Q4_0["TensorTypeQ4_0 (4-bit)"]
    Legacy --> Q8_0["TensorTypeQ8_0 (8-bit)"]
    
    KSeries --> Q2_K["TensorTypeQ2_K"]
    KSeries --> Q4_K["TensorTypeQ4_K"]
    KSeries --> Q6_K["TensorTypeQ6_K"]
    
    Advanced --> NVFP4["TensorTypeNVFP4"]
    Advanced --> MXFP4["TensorTypeMXFP4"]
    Advanced --> Q1_0["TensorTypeQ1_0"]
```
Sources: [fs/gguf/tensor.go:93-155]()

## Quantization Planning and Process Flow

Model creation and conversion through `create.Plan` orchestrates inventory classification, transform policy selection, and blob planning before writing layers to storage [create/plan.go:96-118]().

Title: "Quantization Planning Architecture (Natural Language to Code Entity Space)"
```mermaid
graph TD
    subgraph "Natural Language Space"
        ReadModel["Read source model inventory and config"]
        ClassifySource["Classify source model weight format"]
        PlanBlobs["Plan output blobs and tensor transforms"]
        WriteBlobs["Execute transforms and write blobs"]
    end

    subgraph "Code Entity Space"
        ReadInv["create.ReadInventory()"]
        Classify["create.Classify()"]
        Plan["create.Plan()"]
        WriteBlobsFn["create.WriteBlobs()"]
    end

    ReadModel --> ReadInv
    ReadInv --> Classify
    Classify --> Plan
    Plan --> PlanBlobs
    PlanBlobs --> WriteBlobsFn
```
Sources: [create/plan.go:96-118](), [create/classify.go:43-81]()

## Tensor Quantization Policies, Metadata Scanning, and Global Scales

Not all tensors in a model are quantized. Policies inspect tensor names, shapes, and block dimensions (`fs/gguf/tensor.go`) to determine block size, type size, and byte allocations via `TensorInfo.NumBytes()` [fs/gguf/tensor.go:43-80](), [fs/gguf/tensor.go:234-261](). Furthermore, runtime loading scans tensor blobs for per-tensor quantization metadata using `model.Root` and `gguf.Open` [mlxrunner/model/root.go:25-64](), [fs/gguf/gguf.go:56-118]().

Title: "Metadata Scanning and Parameter Resolution (Natural Language to Code Entity Space)"
```mermaid
graph TD
    subgraph "Natural Language Space"
        ScanManifest["Open manifest and scan tensor blobs"]
        ExtractQuantMeta["Extract global and per-tensor quant type & group size"]
        ReadGlobalScale["Read NVFP4 global scale and companions"]
        ResolveParams["Resolve linear quantization parameters"]
    end

    subgraph "Code Entity Space"
        OpenRoot["mlxrunner/model.Open()"]
        ReadBlobInfo["mlxrunner/model.ReadBlobTensorQuantInfo()"]
        ReadGlobalScaleFn["mlxrunner/model.ReadGlobalScale()"]
        ResolveLinear["mlxrunner/model.ResolveLinearQuantParams()"]
    end

    ScanManifest --> OpenRoot
    OpenRoot --> ReadBlobInfo
    ReadBlobInfo --> ReadGlobalScaleFn
    ReadGlobalScaleFn --> ResolveLinear
```

Key functions governing tensor quantization resolution and GGUF parsing include:
- `gguf.Open`: Initializes GGUF file parsing, validates magic bytes (`GGUF` or `FUGG`), and sets up lazy loading for key-values and tensor directories [fs/gguf/gguf.go:56-118]().
- `TensorInfo.NumBytes`: Computes total tensor byte footprint based on element count, block size (`blockSize()`), and type size (`typeSize()`) [fs/gguf/tensor.go:43-80]().
- `model.Open`: Parses named manifests and scans tensor blobs for quantization metadata (`quantType`, `groupSize`, `tensorQuant`) [mlxrunner/model/root.go:27-64]().
- `model.ReadBlobTensorQuantInfo`: Parses header metadata, determines main tensor names, and infers quantization types and group sizes from tensor shapes [mlxrunner/model/quant.go:23-97]().
- `model.ResolveLinearQuantParams`: Prefers per-tensor metadata when available, falling back to shape-based inference for affine packed tensors [mlxrunner/model/quant.go:219-243]().

Sources: [fs/gguf/tensor.go:43-80](), [fs/gguf/tensor.go:234-261](), [fs/gguf/gguf.go:56-118](), [mlxrunner/model/root.go:25-64](), [mlxrunner/model/quant.go:23-97]()

## Pre-Quantized Formats and Prequant Patterns

For models that arrive pre-quantized (such as those from ModelOpt or compressed-tensors), `create.planPrequantized` and `create.prequantPatterns` match source weights with their scale companions (`.scales`, `.weight_scale`, `.weight_global_scale`, `.biases`) and fuse them into a single `.weight` blob with appropriate transforms [create/prequant.go:48-106]().

- **Prequant Patterns**: Defined in `create.prequantPatterns`, supporting `mlx`, `compressed-tensors-nvfp4`, `modelopt-mxfp8`, and `modelopt-nvfp4` with custom weight suffixes, scale suffixes, and bit-repacking rules [create/prequant.go:48-88]().
- **Repacking Transforms**: Transforms such as `TransformRepackFP4` and `TransformRepackFP8` repack one-byte or packed representations into `U32` words for backend matrix multiplication [create/plan.go:18-26](), [create/transform.go:15-35]().
- **Scale Relabeling**: Relabeling raw scale dtypes (e.g., `F8_E4M3` to `U8`) allows loaders to consume raw companion bytes correctly [create/transform.go:22-35](), [create/prequant.go:56-66]().

Sources: [create/prequant.go:48-106](), [create/plan.go:18-26](), [create/transform.go:15-35]()

## Impact on Size and Performance

Quantization significantly reduces memory bandwidth requirements, allowing larger models to run efficiently within available RAM and VRAM limits based on tensor sizing equations defined in `fs/gguf/tensor.go` [fs/gguf/tensor.go:43-80]().

| Quantization Type | Typical Bits/Weight | Size Reduction (vs F16) | Performance & Quality Notes |
| :--- | :--- | :--- | :--- |
| `F16` / `BF16` | 16 | 1x | Baseline precision for weights and sensitive embeddings (`TensorTypeF16`, `TensorTypeBF16`) [fs/gguf/tensor.go:96-135](). |
| `Q8_0` | 8.5 | ~0.5x | Minimal quality loss; frequently used for MTP or MLA projection floors (`TensorTypeQ8_0`) [fs/gguf/tensor.go:107](). |
| `Q4_K_M` | 4.5-4.8 | ~0.3x | Standard balanced K-quant mix across layers (`TensorTypeQ4_K`) [fs/gguf/tensor.go:111](). |
| `NVFP4` / `MXFP4` | 4 | ~0.25x | Modern microscaling formats with hardware-accelerated paths on MLX/GPU backends (`TensorTypeNVFP4`, `TensorTypeMXFP4`) [fs/gguf/tensor.go:151-152](). |

Sources: [fs/gguf/tensor.go:43-80](), [fs/gguf/tensor.go:96-155](), [create/plan.go:96-118](), [mlxrunner/model/root.go:13-64]()

---

# Page: Cloud Models

# Cloud Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/api/balance.mdx](docs/api/balance.mdx)
- [docs/api/cloud-usage.mdx](docs/api/cloud-usage.mdx)
- [docs/cloud.mdx](docs/cloud.mdx)
- [docs/cloud/api.mdx](docs/cloud/api.mdx)
- [docs/cloud/faq.mdx](docs/cloud/faq.mdx)
- [docs/cloud/model-lifecycle.mdx](docs/cloud/model-lifecycle.mdx)
- [docs/cloud/models.mdx](docs/cloud/models.mdx)
- [docs/faq.mdx](docs/faq.mdx)
- [middleware/responses_errors_test.go](middleware/responses_errors_test.go)
- [middleware/responses_web_search_test.go](middleware/responses_web_search_test.go)
- [openai/responses_errors.go](openai/responses_errors.go)
- [server/cloud_proxy.go](server/cloud_proxy.go)
- [server/cloud_proxy_anthropic_test.go](server/cloud_proxy_anthropic_test.go)
- [server/cloud_proxy_test.go](server/cloud_proxy_test.go)
- [server/routes_cloud_test.go](server/routes_cloud_test.go)
- [server/routes_reporting_test.go](server/routes_reporting_test.go)
- [server/routes_web_experimental_test.go](server/routes_web_experimental_test.go)

</details>



## Purpose and Scope

Ollama provides native support for cloud-hosted models alongside local inference execution. These models are identified by a `:cloud` suffix (e.g., `gemma4:cloud`, `kimi-k2.5:cloud`, `clef:cloud`) [docs/cloud/models.mdx:18-36](). Requests targeting cloud models are proxied securely through `ollama.com` via an authenticated HTTP proxy subsystem implemented in `server/cloud_proxy.go` [server/cloud_proxy.go:28-34](). This architecture allows users to execute high-parameter or proprietary models that exceed local hardware capabilities while maintaining a unified API contract across native Ollama endpoints and compatibility layers [docs/cloud.mdx:6-9]().

Sources: [docs/cloud.mdx:6-9](), [docs/cloud/models.mdx:18-36](), [server/cloud_proxy.go:28-34]()

---

## Proxy Architecture and Request Flow

The cloud proxy layer intercepts HTTP traffic targeting cloud models, inspects and decompresses payloads, signs requests, and forwards them upstream [server/cloud_proxy.go:74-137](), [server/cloud_proxy.go:176-216]().

### Middleware Pipeline

The core proxy routing logic is handled by `server.cloudPassthroughMiddleware` and `server.cloudModelPathPassthroughMiddleware`:

1. **Decompression & Inspection**: If a POST request includes a `Content-Encoding: zstd` header, `server.cloudPassthroughMiddleware` decompresses the body using `zstd.NewReader` (bounded by `maxDecompressedBodySize = 20 << 20`) to inspect the target model without hitting memory limits [server/cloud_proxy.go:81-92]().
2. **Model Extraction & Validation**: `server.extractModelField` extracts the model string [server/cloud_proxy.go:104-109](), and `server.parseAndValidateModelRef` validates whether the reference carries a cloud source (`modelSourceCloud`) [server/cloud_proxy.go:111-115]().
3. **Payload Normalization**: `server.replaceJSONModelField` strips the `:cloud` suffix from the model name in the JSON body so upstream infrastructure receives the base model name (e.g., `kimi-k2.5:cloud` becomes `kimi-k2.5`) [server/cloud_proxy.go:116-122]().
4. **Web Search Orchestration**: Requests with web search tools (`server.hasWebSearchTool`) are flagged with `cloudWebSearchOrchestrationKey` and routed through local compatibility middleware [server/cloud_proxy.go:124-132]().
5. **Signing and Forwarding**: `server.proxyCloudRequestWithPath` resolves the target URL using `cloudProxyBaseURL`, appends client version headers (`X-Ollama-Client-Version`), signs the request using `server.cloudProxySignRequest` (building a challenge via `server.buildCloudSignatureChallenge`), and proxies the response [server/cloud_proxy.go:180-216](), [server/cloud_proxy_test.go:128-142]().

### Diagram: Cloud Request Routing Pipeline

Title: "Cloud Request Routing Pipeline"
```mermaid
graph TD
    ClientReq["http.Request"] --> PassthroughMW["server.cloudPassthroughMiddleware"]
    PassthroughMW --> Decompress["zstd.NewReader / maxDecompressedBodySize"]
    Decompress --> ExtractModel["server.extractModelField"]
    ExtractModel --> ValidateRef["server.parseAndValidateModelRef"]
    ValidateRef --> Normalize["server.replaceJSONModelField"]
    Normalize --> ProxyReq["server.proxyCloudRequestWithPath"]
    ProxyReq --> SignReq["server.cloudProxySignRequest"]
    SignReq --> Upstream["Upstream /api/chat or /v1/models"]
    Upstream --> ProxyReq
    ProxyReq --> ClientReq
```

Sources: [server/cloud_proxy.go:74-137](), [server/cloud_proxy.go:180-216](), [server/cloud_proxy_test.go:128-142]()

---

## Authentication and Signin

Accessing cloud models requires valid credentials associated with an Ollama user account [docs/cloud/models.mdx:8-15]().

- **Interactive Signin**: Running `ollama signin` initiates an OAuth browser authentication flow that provisions an SSH key pair (`id_ed25519` / `id_ed25519.pub`) in the local configuration directory (`~/.ollama/`) [docs/cloud/faq.mdx:16-49]().
- **API Keys**: Programmatic workflows can bypass interactive login by setting the `OLLAMA_API_KEY` environment variable as a bearer token when calling `https://ollama.com/api` directly [docs/cloud/api.mdx:8-19]().
- **Authentication Errors**: Unauthorized requests targeting cloud models trigger `openai.NewResponsesAuthenticationError`, which returns an authentication error response containing a `signin_url` [openai/responses_errors.go:3-17](), [middleware/responses_errors_test.go:120-153]().

Sources: [docs/cloud/api.mdx:8-19](), [docs/cloud/faq.mdx:16-49](), [docs/cloud/models.mdx:8-15](), [openai/responses_errors.go:3-17](), [middleware/responses_errors_test.go:120-153]()

---

## Disabling Cloud Features (`OLLAMA_NO_CLOUD`)

Ollama can run in a fully offline or local-only mode by disabling cloud features [docs/faq.mdx:184-198](). When disabled, any remote cloud operation, model pull, or proxy request immediately returns an HTTP `403 Forbidden` response with a standardized error generated by `internalcloud.DisabledError` [server/routes_cloud_test.go:49-106]().

Cloud features are disabled by:
1. Setting the environment variable `OLLAMA_NO_CLOUD=1` [server/routes_cloud_test.go:27-28]().
2. Configuring `"disable_ollama_cloud": true` in `~/.ollama/server.json` [docs/faq.mdx:184-198]().

Sources: [docs/faq.mdx:184-198](), [server/routes_cloud_test.go:25-106]()

---

## Code Entity Mapping

Title: "Cloud Subsystem Code Entity Mapping"
```mermaid
classDiagram
    class CloudProxyModule {
        +cloudPassthroughMiddleware()
        +cloudModelPathPassthroughMiddleware()
        +proxyCloudRequestWithPath()
        +cloudProxySignRequest()
        +buildCloudSignatureChallenge()
    }

    class InternalCloudModule {
        +Status()
        +DisabledError()
    }

    class OpenAIResponsesErrors {
        +NewResponsesAuthenticationError()
        +ResponsesSignInMessage string
    }

    class ServerRoutesCloudTest {
        +TestStatusHandler()
        +TestCloudDisabledBlocksRemoteOperations()
        +TestExplicitCloudPassthroughAPIAndV1()
    }

    CloudProxyModule --> InternalCloudModule : "checks internalcloud.Status()"
    InternalCloudModule --> ServerRoutesCloudTest : "verified by TestCloudDisabledBlocksRemoteOperations"
    OpenAIResponsesErrors --> CloudProxyModule : "emits auth error on failure"
```

Sources: [server/cloud_proxy.go:28-44](), [server/cloud_proxy.go:74-157](), [openai/responses_errors.go:3-17](), [server/routes_cloud_test.go:25-106]()

---

# Page: Legacy Store Compatibility Migration

# Legacy Store Compatibility Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLAMA_CPP_VERSION](LLAMA_CPP_VERSION)
- [cmake/apply-git-patches.cmake](cmake/apply-git-patches.cmake)
- [cmake/windows-arm64-llvm-mingw.cmake](cmake/windows-arm64-llvm-mingw.cmake)
- [create/qwen35_decision.go](create/qwen35_decision.go)
- [llama/compat/001-llama-cpp-hooks.patch](llama/compat/001-llama-cpp-hooks.patch)
- [llama/compat/README.md](llama/compat/README.md)
- [llama/compat/compat.cmake](llama/compat/compat.cmake)
- [llama/compat/llama-ollama-compat.cpp](llama/compat/llama-ollama-compat.cpp)
- [llama/compat/llama-ollama-compat.h](llama/compat/llama-ollama-compat.h)
- [llama/server/CMakeLists.txt](llama/server/CMakeLists.txt)
- [llm/llama_server.go](llm/llama_server.go)
- [llm/llama_server_test.go](llm/llama_server_test.go)
- [manifest/manifest.go](manifest/manifest.go)
- [manifest/manifest_test.go](manifest/manifest_test.go)
- [manifest/paths.go](manifest/paths.go)
- [mlx/stream.go](mlx/stream.go)
- [mlxrunner/cache/cache.go](mlxrunner/cache/cache.go)
- [mlxrunner/score.go](mlxrunner/score.go)
- [mlxrunner/score_hidden_test.go](mlxrunner/score_hidden_test.go)
- [mlxrunner/score_test.go](mlxrunner/score_test.go)
- [server/capabilities_test.go](server/capabilities_test.go)
- [server/gguf_metadata.go](server/gguf_metadata.go)
- [server/model_list.go](server/model_list.go)
- [types/model/config.go](types/model/config.go)

</details>



## Purpose and Scope

This document details the compatibility migration subsystem within Ollama, centered around the conversion and adaptation of legacy model storage formats and metadata into modern, runner-compatible manifest lists and in-memory translation layers. As Ollama evolved to support multiple execution runners (such as `llamacpp`, `mlx`, and `ggml`), storage structures transitioned from flat, single-manifest GGUF layouts to manifest lists (`application/vnd.ollama.manifest.list.v2+json`) [manifest/manifest.go:31-51](). The compatibility migration logic ensures that older models present on disk are correctly interpreted, indexed, and transformed without requiring manual user re-imports, supported further by load-time compatibility hooks in the inference engine [llama/compat/README.md:1-12]().

Sources: `manifest/manifest.go:31-51`, `llama/compat/README.md:1-12`

---

## 1. Migration Architecture and Storage Transition

Ollama organizes local models using a content-addressable storage layout [manifest/manifest.go:153-170](). Legacy models were stored as single manifests pointing directly to a config layer and weight blobs. Modern configurations encapsulate platform- or runner-specific child manifests within a parent manifest list [manifest/manifest.go:31-51]().

When listing models or resolving paths, `server.listModels` invokes `manifest.Manifests` to load stored manifests, subsequently describing each model row via `server.describeModelRows` [server/model_list.go:22-50]().

Title: Migration Architecture Data Flow
```mermaid
graph TD
    UserRequest["api.ListModelsRequest"] --> ListModels["server.listModels"]
    ListModels --> ManifestsScan["manifest.Manifests"]
    ManifestsScan --> DescribeRows["server.describeModelRows"]
    DescribeRows --> ReadList["server.readManifestList"]
    ReadList -->|LegacyManifest| FallbackFlow["describeModelFromManifest"]
    ReadList -->|ManifestList| ChildResolution["resolveLocalShowManifestChild"]

    style UserRequest fill:none
    style ListModels fill:none
    style ManifestsScan fill:none
    style DescribeRows fill:none
    style ReadList fill:none
    style FallbackFlow fill:none
    style ChildResolution fill:none
```
Sources: `server/model_list.go:22-121`, `manifest/manifest.go:31-51`

---

## 2. Manifest Resolution and Code Entity Mapping

When listing models or inspecting storage via API endpoints, the server evaluates whether a given model path contains a legacy manifest or a modern manifest list [server/model_list.go:56-121](). The function `server.readManifestList` unmarshals the JSON data and checks the `mediaType` field against `manifest.MediaTypeManifestList` [server/model_list.go:126-150]().

Title: Manifest Resolution Control Flow
```mermaid
graph TD
    ReadManifestList["server.readManifestList"] --> ReadData["manifest.ReadManifestData"]
    ReadData --> UnmarshalJSON["json.Unmarshal"]
    UnmarshalJSON --> CheckMediaType{"parent.MediaType == MediaTypeManifestList?"}
    CheckMediaType -->|Yes| ReturnParent["Return *manifest.Manifest, ModTime, true"]
    CheckMediaType -->|No| ReturnLegacy["Return ok = false (Legacy Fallback)"]

    style ReadManifestList fill:none
    style ReadData fill:none
    style UnmarshalJSON fill:none
    style CheckMediaType fill:none
    style ReturnParent fill:none
    style ReturnLegacy fill:none
```
Sources: `server/model_list.go:126-150`, `manifest/manifest.go:31-51`

---

## 3. Load-Time Compatibility Translation Layers

In addition to manifest-level grouping, older published GGUF models whose metadata or tensor layouts do not match llama.cpp's current loaders are translated in memory at load time via the compatibility layer defined in `llama/compat/` [llama/compat/README.md:1-12](). 

The layer runs at loader hook points such as `translate_metadata`, `should_skip_tensor`, and `maybe_load_text_tensor`, ensuring seamless execution without requiring users to re-pull or re-create models [llama/compat/README.md:38-65]().

Sources: `llama/compat/README.md:1-70`, `llama/compat/001-llama-cpp-hooks.patch:1-55`

---

# Page: Inference Engine

# Inference Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLAMA_CPP_VERSION](LLAMA_CPP_VERSION)
- [cmake/apply-git-patches.cmake](cmake/apply-git-patches.cmake)
- [cmake/windows-arm64-llvm-mingw.cmake](cmake/windows-arm64-llvm-mingw.cmake)
- [llama/compat/001-llama-cpp-hooks.patch](llama/compat/001-llama-cpp-hooks.patch)
- [llama/compat/README.md](llama/compat/README.md)
- [llama/compat/compat.cmake](llama/compat/compat.cmake)
- [llama/compat/llama-ollama-compat.cpp](llama/compat/llama-ollama-compat.cpp)
- [llama/compat/llama-ollama-compat.h](llama/compat/llama-ollama-compat.h)
- [llama/server/CMakeLists.txt](llama/server/CMakeLists.txt)
- [llm/llama_server.go](llm/llama_server.go)
- [llm/llama_server_test.go](llm/llama_server_test.go)
- [mlxrunner/cache/kvcache.go](mlxrunner/cache/kvcache.go)
- [mlxrunner/cache/lazy_test.go](mlxrunner/cache/lazy_test.go)
- [mlxrunner/embed.go](mlxrunner/embed.go)
- [mlxrunner/evaluation.go](mlxrunner/evaluation.go)
- [mlxrunner/evaluation_test.go](mlxrunner/evaluation_test.go)
- [mlxrunner/prefix_cache.go](mlxrunner/prefix_cache.go)
- [mlxrunner/prefix_cache_shared_test.go](mlxrunner/prefix_cache_shared_test.go)
- [mlxrunner/request_test.go](mlxrunner/request_test.go)
- [mlxrunner/runner.go](mlxrunner/runner.go)

</details>



The inference engine is the core execution system responsible for loading models into memory, processing input tokens and embeddings, and generating predictions. It encompasses backend abstraction layers that interface with hardware accelerators (`ml` package), subprocess runners (`llm.llamaServerRunner`, `mlxrunner.Runner`) that orchestrate batch processing and sequence generation, and scheduling logic that manages concurrent model requests.

For information about how requests flow from the HTTP API to execution, see [Model Execution Pipeline](#2.3). For details on model file formats and quantization, see [Model File Formats](#4.4). For GPU hardware detection and configuration, see [GPU Discovery and Backend Loading](#6.1).

## Architecture Overview

The inference engine follows a modular architecture where requests move from the HTTP server through the scheduler into runner instances, which delegate tensor computation to specific hardware backends:

```mermaid
graph TB
    subgraph "API Layer"
        HTTPHandler["Route Handlers<br/>server/routes.go"]
    end
    
    subgraph "Scheduling Layer"
        Scheduler["Scheduler<br/>server/sched.go"]
        LlmRequest["LlmRequest<br/>server/sched.go"]
    end
    
    subgraph "Runner Layer"
        LlamaServerIface["LlamaServer interface<br/>llm/llama_server.go"]
        LlamaServerRunner["llamaServerRunner<br/>llm/llama_server.go"]
        MLXClient["mlxrunner.Client<br/>mlxrunner/client.go"]
    end
    
    subgraph "Backend Layer"
        LlamaCpp["llama.cpp Subprocess<br/>llm/llama_server.go"]
        MLXBackend["mlxrunner.Runner<br/>mlxrunner/runner.go"]
    end
    
    HTTPHandler -->|getRunner| Scheduler
    Scheduler -->|pendingReqCh| LlmRequest
    LlmRequest --> LlamaServerIface
    
    LlamaServerIface --> LlamaServerRunner
    LlamaServerIface --> MLXClient
    
    LlamaServerRunner --> LlamaCpp
    MLXClient --> MLXBackend
```

**Sources:** [llm/llama_server.go:147-197]()

---

## 5.1. llama.cpp Backend and Compatibility Layer

The backend integration relies on vendored `llama.cpp` builds integrated via the `llm/` package and version pinning (`LLAMA_CPP_VERSION`) [LLAMA_CPP_VERSION:1](). It handles CMake compilation for `llama-server`, compatibility patches (`llama/compat/`), and hooks required for cross-platform execution [llama/compat/README.md:1-35](). The shared device abstraction (`ml/` package) manages device discovery and tensor operations across backends [llm/llama_server.go:1-52]().

For details, see [llama.cpp Backend and Compatibility Layer](#5.1).

**Sources:** [LLAMA_CPP_VERSION:1](), [llm/llama_server.go:1-52](), [llama/compat/README.md:1-35]()

---

## 5.2. LlamaServer and Runner Implementation

Ollama decouples model execution from the main server process by utilizing subprocess runners. The `LlamaServer` interface defines standard controls for lifecycle management, tokenization, embeddings, and chat/completion inference. `llamaServerRunner` orchestrates the `llama-server` binary over HTTP, managing process lifecycles, health checks, and request forwarding [llm/llama_server.go:147-197]().

For details, see [LlamaServer and Runner Implementation](#5.2).

**Sources:** [llm/llama_server.go:147-197](), [llm/llama_server_test.go:33-108]()

---

## 5.3. KV Cache System

The Key-Value (KV) cache system manages historical activations during autoregressive generation to avoid redundant computation. In the MLX runner (`mlxrunner/cache`), it supports multi-sequence management, prefix caching (`mlxrunner/prefix_cache.go`), sliding window attention, and cache trimming to optimize memory residency [mlxrunner/prefix_cache.go:47-118]().

For details, see [KV Cache System](#5.3).

**Sources:** [mlxrunner/prefix_cache.go:47-118]()

---

## 5.4. Memory Management and GPU Allocation

Memory management handles VRAM tracking, layer offloading decisions, tensor splitting across multiple GPUs, and fallback layout optimizations when a model exceeds available hardware limits. The inference engine tracks device memory allocations via logs and dynamic queries during initialization [llm/llama_server.go:147-197]().

For details, see [Memory Management and GPU Allocation](#5.4).

**Sources:** [llm/llama_server.go:147-197]()

---

## 5.5. Thinking Models and Reasoning

Reasoning models emit intermediate "thinking" tokens encapsulated within specialized tags. The inference engine includes dedicated parsers and prompt template detection to capture, extract, and structure reasoning blocks separate from final responses, mapping parameters like `reasoning_effort` [llm/llama_server.go:1-52]().

For details, see [Thinking Models and Reasoning](#5.5).

**Sources:** [llm/llama_server.go:1-52]()

---

## 5.6. Model Architectures

Ollama supports a wide variety of open-weight model architectures. Model configurations, tensor name mappings, and architecture-specific execution features are registered automatically upon startup via the `mlxrunner/model/architectures` package [mlxrunner/runner.go:21-27]().

For details, see [Model Architectures](#5.6).

**Sources:** [mlxrunner/runner.go:21-27]()

---

## 5.7. MLX Runner (Apple Silicon)

On Apple Silicon hardware, Ollama provides an alternative execution pathway via the MLX framework (`mlxrunner`), leveraging unified memory architectures. The MLX runner implements optimized pipelines, native Go bindings (`mlx/`), sampling mechanisms (`mlxrunner/sample`), grammar masking, multi-token prediction (MTP), and speculative decoding [mlxrunner/runner.go:105-140]().

For details, see [MLX Runner (Apple Silicon)](#5.7).

**Sources:** [mlxrunner/runner.go:105-140]()

---

## 5.8. Image Generation

Ollama includes experimental image generation capabilities via specialized MLX pipelines. It exposes endpoints such as `/v1/images/generations`, utilizing per-tensor blob storage and streaming progress events to deliver generated artifacts [mlxrunner/embed.go:37-115]().

For details, see [Image Generation](#5.8).

**Sources:** [mlxrunner/embed.go:37-115]()

---

## 5.9. Tokenizers

Tokenizer implementations translate raw strings into token IDs and vice versa. The `mlxrunner/tokenizer` package handles Byte-Pair Encoding (BPE), SentencePiece models, vocabulary loading, normalization, added tokens, and correctness validation [mlxrunner/runner.go:26]().

For details, see [Tokenizers](#5.9).

**Sources:** [mlxrunner/runner.go:26]()

---

# Page: llama.cpp Backend and Compatibility Layer

# llama.cpp Backend and Compatibility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLAMA_CPP_VERSION](LLAMA_CPP_VERSION)
- [cmake/apply-git-patches.cmake](cmake/apply-git-patches.cmake)
- [cmake/windows-arm64-llvm-mingw.cmake](cmake/windows-arm64-llvm-mingw.cmake)
- [discover/gpu.go](discover/gpu.go)
- [discover/gpu_darwin.go](discover/gpu_darwin.go)
- [discover/runner.go](discover/runner.go)
- [discover/runner_test.go](discover/runner_test.go)
- [discover/types.go](discover/types.go)
- [llama/README.md](llama/README.md)
- [llama/compat/001-llama-cpp-hooks.patch](llama/compat/001-llama-cpp-hooks.patch)
- [llama/compat/README.md](llama/compat/README.md)
- [llama/compat/compat.cmake](llama/compat/compat.cmake)
- [llama/compat/llama-ollama-compat.cpp](llama/compat/llama-ollama-compat.cpp)
- [llama/compat/llama-ollama-compat.h](llama/compat/llama-ollama-compat.h)
- [llama/server/CMakeLists.txt](llama/server/CMakeLists.txt)
- [llm/llama_server.go](llm/llama_server.go)
- [llm/llama_server_test.go](llm/llama_server_test.go)
- [llm/server_wait_test.go](llm/server_wait_test.go)
- [llm/status.go](llm/status.go)
- [llm/status_test.go](llm/status_test.go)
- [ml/device.go](ml/device.go)
- [ml/device_test.go](ml/device_test.go)

</details>



## Purpose and Scope

The llama.cpp backend and compatibility layer provide the core execution and hardware abstraction infrastructure for Ollama. This architecture replaces legacy GGML backends with a vendored, highly optimized `llama.cpp` integration centered around the `llama-server` subprocess runner [llama/server/CMakeLists.txt:1-2](), an in-memory compatibility shim (`llama/compat`) [llama/compat/README.md:1-11](), and a robust device abstraction layer (`ml/` and `discover/`) [ml/device.go:1-26](), [discover/runner.go:1-36]().

For subprocess lifecycle management, see [LlamaServer and Runner Implementation (5.2)](). For memory tracking and GPU allocation, see [Memory Management and GPU Allocation (5.4)](). For hardware discovery implementation, see [GPU Discovery and Backend Loading (6.1)]().

Sources: [llama/server/CMakeLists.txt:1-2](), [llama/compat/README.md:1-11](), [ml/device.go:1-26](), [discover/runner.go:1-36]()

---

## 1. LLAMA_CPP_VERSION Pinning and Submodule Management

Ollama pins its integrated `llama.cpp` dependency to a specific upstream version identifier stored in the root `LLAMA_CPP_VERSION` file [LLAMA_CPP_VERSION:1](). For instance, the pinned reference is tracked as `b12651` [LLAMA_CPP_VERSION:1](). CMake scripts read this file directly during configuration to synchronize the fetched source tree with the expected runner capabilities [llama/server/CMakeLists.txt:112-116]().

Developers can override the pinned fetch source during local iteration by setting the `OLLAMA_LLAMA_CPP_SOURCE` environment variable [llama/server/CMakeLists.txt:116-120](). When set, CMake bypasses the default `FetchContent` download mechanism and uses the specified local path, temporarily skipping automated patch application to allow manual patch testing [llama/compat/README.md:13-17]().

Sources: [LLAMA_CPP_VERSION:1](), [llama/server/CMakeLists.txt:112-120](), [llama/compat/README.md:13-17]()

---

## 2. The `llama/server` CMake Build and Runner Configurations

The build system for the inference engine resides in `llama/server/CMakeLists.txt` [llama/server/CMakeLists.txt:1-2](). It handles cross-compilation targets, SDK paths (such as the LunarG Vulkan SDK and `SPIRV-Headers` configuration) [llama/server/CMakeLists.txt:28-47](), and hardware-specific compilation definitions for CUDA, ROCm, Metal, and Vulkan [llama/server/CMakeLists.txt:73-107]().

### CMake Build Mechanics and RPATHs
`llama/server/CMakeLists.txt` enforces runtime dependency resolution by setting appropriate link and install RPATHs (`@loader_path` on macOS, `$ORIGIN` on Linux) [llama/server/CMakeLists.txt:20-26](). It also manages Windows MinGW compilation definitions (`_WIN32_WINNT=0x0A00`) [llama/server/CMakeLists.txt:49-53]() and applies target architecture overrides during macOS cross-compilation [llama/server/CMakeLists.txt:8-16]().

Title: CMake Build Pipeline and Runner Target Association
```mermaid
graph TB
    subgraph "Natural Language Space"
        VersionPin["Pinned llama.cpp Version"]
        RunnerConfigs["Hardware Runner Targets<br/>CUDA, ROCm, Metal, CPU"]
    end

    subgraph "Code Entity Space"
        TagFile["LLAMA_CPP_VERSION<br/>file: LLAMA_CPP_VERSION"]
        CMakeBuild["CMakeLists.txt<br/>file: llama/server/CMakeLists.txt"]
        Fetch["FetchContent<br/>llama.cpp source fetch"]
    end

    VersionPin --> TagFile
    RunnerConfigs --> CMakeBuild
    TagFile --> CMakeBuild
    CMakeBuild --> Fetch
```
Sources: [LLAMA_CPP_VERSION:1](), [llama/server/CMakeLists.txt:1-123]()

---

## 3. Compatibility Layer (`llama/compat`) Architecture

To prevent breaking existing published GGUF models on user disks during model architecture transitions, Ollama embeds an in-process compatibility shim in `llama/compat/` [llama/compat/README.md:1-11](). This layer intercepts model loading and translates deprecated or non-standard metadata, tensor names, and KV structures in memory [llama/compat/llama-ollama-compat.cpp:1-25]().

### Core Hook Points and Patch Integration
The compatibility layer applies an idempotent patch set (`001-llama-cpp-hooks.patch`) via `cmake/apply-git-patches.cmake` during CMake configure time [llama/compat/compat.cmake:1-42](). It hooks into four distinct points during `llama.cpp` model and multimodal projector loading [llama/compat/README.md:38-65](), [llama/compat/001-llama-cpp-hooks.patch:1-110]():

1. **`translate_metadata`**: Intercepts the main model constructor (`src/llama-model-loader.cpp`) to mutate `gguf_context` and `ggml_context` key-values and tensor names [llama/compat/README.md:40-46](), [llama/compat/001-llama-cpp-hooks.patch:17-19](). It requests mmap disablement (`this->use_mmap = false`) when structural tensor transformations require writable memory [llama/compat/001-llama-cpp-hooks.patch:18]().
2. **`should_skip_tensor`**: Filters out embedded projector, vision, audio, or multi-token prediction (MTP) tensors from the text model loader's view [llama/compat/README.md:46](), [llama/compat/001-llama-cpp-hooks.patch:27-29]().
3. **`maybe_load_text_tensor` and `maybe_load_text_tensor_range`**: Applies text-side transformation operations (such as FFN concatenation or data type promotion) during tensor read operations [llama/compat/README.md:47-59](), [llama/compat/001-llama-cpp-hooks.patch:47-49](). Range-based loading implements a single-slot cache (`maybe_load_text_tensor_range`) to serve slab reads requested by tools like `llama-quantize` efficiently [llama/compat/README.md:52-59]().
4. **`translate_clip_metadata` and `maybe_load_tensor`**: Rewrites monolithic GGUF metadata for multimodal projector (`mmproj`) loading in `tools/mtmd/mtmd-model.cpp` [llama/compat/README.md:60-64](), [llama/compat/001-llama-cpp-hooks.patch:82-91]().

Title: Compatibility Layer Interception Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        PublishedModel["Legacy Published GGUF Model"]
        CompatShim["In-Memory Translation Layer"]
    end

    subgraph "Code Entity Space"
        Patch["001-llama-cpp-hooks.patch<br/>file: llama/compat/001-llama-cpp-hooks.patch"]
        Impl["llama-ollama-compat.cpp<br/>file: llama/compat/llama-ollama-compat.cpp"]
        MetaTranslate["translate_metadata()"]
        TensorLoad["maybe_load_text_tensor()"]
        RangeLoad["maybe_load_text_tensor_range()"]
    end

    PublishedModel --> CompatShim
    CompatShim --> Patch
    Patch --> Impl
    Impl --> MetaTranslate
    Impl --> TensorLoad
    Impl --> RangeLoad
```
Sources: [llama/compat/README.md:1-69](), [llama/compat/llama-ollama-compat.cpp:1-68](), [llama/compat/001-llama-cpp-hooks.patch:1-110](), [llama/compat/compat.cmake:1-42]()

---

## 4. Status Writing, Error Parsing, and Out-of-Memory Detection (`llm/status.go`)

Ollama captures runner subprocess outputs via `StatusWriter` in `llm/status.go` [llm/status.go:10-16](). It normalizes stream logs, filters error prefixes (such as `mlx:`, `CUDA error`, `GGML_ASSERT`, and `llama_init_from_model:`), and retains a rolling window of recent error diagnostics (`maxCapturedErrorBytes = 8 * 1024`) [llm/status.go:18-83]().

Title: Subprocess Log Processing and Error Classification
```mermaid
graph LR
    subgraph "Subprocess Stream"
        Stderr["Runner Stderr/Stdout"]
    end

    subgraph "Code Entity Space"
        Writer["StatusWriter<br/>file: llm/status.go"]
        Detect["statusErrorLine()<br/>file: llm/status.go"]
        OOM["IsOutOfMemory()<br/>file: llm/status.go"]
    end

    Stderr --> Writer
    Writer --> Detect
    Writer --> OOM
```

`StatusWriter` evaluates whether process faults stem from memory exhaustion via `IsOutOfMemoryMessage`, inspecting patterns like `cudaMalloc failed`, `hipMalloc failed`, `failed to allocate`, and `failed to reserve graph` [llm/status.go:85-128](). Recoverable out-of-memory triggers (such as fallback paths disabling pipeline parallelism) are similarly detected to manage automatic retry flows [llm/status.go:102-143]().

Sources: [llm/status.go:1-193](), [llm/status_test.go:1-94]()

---

## 5. Device Abstraction and Hardware Discovery (`ml/` and `discover/`)

Ollama abstracts hardware backends (CUDA, ROCm, Metal, Vulkan, CPU) through the `ml/` and `discover/` packages [ml/device.go:1-26](), [discover/runner.go:1-22](). The core types `ml.DeviceID` and `ml.DeviceInfo` define unique identifiers, memory capacities, compute capabilities, and driver versions for device scheduling [ml/device.go:16-82]().

The discovery pipeline (`discover.GPUDevices`) scans available shared library directories (`ml.LibOllamaPath`), enumerates compatible hardware across backends, performs initialization validation checks, and filters out overlapping or unsupported device combinations [discover/runner.go:36-183]().

Sources: [ml/device.go:1-82](), [discover/runner.go:1-183](), [discover/gpu.go:1-38]()

---

# Page: LlamaServer and Runner Implementation

# LlamaServer and Runner Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [discover/llama_server.go](discover/llama_server.go)
- [discover/llama_server_test.go](discover/llama_server_test.go)
- [discover/native_probe_test.go](discover/native_probe_test.go)
- [discover/vulkan.go](discover/vulkan.go)
- [envconfig/config.go](envconfig/config.go)
- [envconfig/config_test.go](envconfig/config_test.go)
- [llm/llm_linux.go](llm/llm_linux.go)
- [llm/llm_windows.go](llm/llm_windows.go)
- [llm/server.go](llm/server.go)
- [server/routes_generate_test.go](server/routes_generate_test.go)
- [server/sched.go](server/sched.go)
- [server/sched_test.go](server/sched_test.go)

</details>



## Purpose and Scope

This page documents the runner subprocess architecture in Ollama's inference engine, specifically focusing on the `llm/` package and the `LlamaServer` interface [llm/server.go:59-78](). Runners execute in separate processes from the main Ollama server to provide isolation, stability, and hardware backend flexibility. The runner layer acts as the primary bridge between the scheduler (`server/sched.go`) and downstream inference engines [server/sched.go:60-81](), [llm/server.go:105-119]().

**Key Responsibilities:**

- **Subprocess Management**: Spawns and supervises upstream `llama-server` binaries [llm/server.go:105-119]().
- **Interface Abstraction**: Defines the uniform `LlamaServer` contract for model loading, inference completions, chat, embedding, tokenization, and memory inspection [llm/server.go:59-78]().
- **Environment Filtering**: Sanitizes and filters environment variables (`filteredEnv`) passed to subprocesses, redacting sensitive secrets while preserving hardware configuration flags (`CUDA_`, `ROCR_`, `HIP_`, etc.) [llm/server.go:22-58]().
- **Process Supervision and OS Safety**: Utilizes platform-specific attributes (`LlamaServerSysProcAttr`) and Windows Job Objects to guarantee orphan process cleanup [llm/llm_windows.go:13-23]().

Sources:
[server/sched.go:60-81]()
[llm/server.go:22-58]()
[llm/server.go:59-78]()
[llm/server.go:105-119]()
[llm/llm_windows.go:13-23]()

---

## LlamaServer Interface and Implementations

The `LlamaServer` interface defines the core contract that runner implementations must fulfill [llm/server.go:59-78](). It provides a decoupled API surface for the scheduler and HTTP handlers to interact with loaded models.

### Diagram: Natural Language Space to Code Entity Space (`LlamaServer` Interface)

```mermaid
classDiagram
    class "LlamaServer" {
        <<interface>>
        +ModelPath() string
        +Load(ctx, systemInfo, gpus, requireFull) ([]DeviceID, error)
        +Ping(ctx) error
        +WaitUntilRunning(ctx) error
        +Completion(ctx, req, fn) error
        +Chat(ctx, req, fn) error
        +Embedding(ctx, input, media) ([]float32, int, error)
        +Tokenize(ctx, content) ([]int, error)
        +Close() error
        +MemorySize() (total, vram uint64)
        +Pid() int
        +GetPort() int
        +HasExited() bool
    }
    
    class "llamaServerRunner" {
        +port int
        +cmd *exec.Cmd
        +client *http.Client
        +Completion(...)
        +Chat(...)
    }
    
    LlamaServer <|.. llamaServerRunner : "llm/server.go"
```
Sources:
[llm/server.go:59-78]()
[llm/server.go:91-94]()

**Key Interface Methods:**

| Method | Purpose | Code Reference |
|--------|---------|----------------|
| `Load()` | Initializes the server subprocess, allocates VRAM, and loads model weights | [llm/server.go:61]() |
| `Completion()` | Executes text generation requests with streaming callback support | [llm/server.go:64]() |
| `Chat()` | Executes chat completion requests with multi-turn message history | [llm/server.go:65]() |
| `Embedding()` | Generates text or multimodal embedding vectors | [llm/server.go:67]() |
| `Tokenize()` / `Detokenize()` | Translates strings to token IDs and vice versa | [llm/server.go:68-69]() |
| `MemorySize()` | Reports total memory footprint and VRAM allocation | [llm/server.go:71]() |

Sources:
[llm/server.go:59-78]()

---

## Subprocess Lifecycle and Windows Job Objects

Runners are launched via Go's `os/exec` primitives. During instantiation, environment variables are filtered using `filteredEnv` to prevent token leakage while retaining critical accelerator settings like `CUDA_PATH`, `ROCR_VISIBLE_DEVICES`, and library paths [llm/server.go:22-58]().

On Windows systems, subprocesses are configured using `LlamaServerSysProcAttr` which applies `CREATE_DEFAULT_ERROR_MODE`, `ABOVE_NORMAL_PRIORITY_CLASS`, and `CREATE_NO_WINDOW` flags [llm/llm_windows.go:7-23](). This prevents missing DLL popup dialog boxes, ensures background inference tasks are not CPU-starved, and suppresses unwanted console windows.

### Subprocess Execution Flow

```mermaid
graph TB
    subgraph "SchedulerSpace"
        sched["InitScheduler [server/sched.go:122]"] -->|"NewLlamaServer()"| server["NewLlamaServer [llm/server.go:105]"]
    end
    
    subgraph "ServerInitialization"
        server -->|"Verify Context"| ctxCheck["TrainCtx Check [llm/server.go:110]"]
        ctxCheck -->|"NewLlamaServerRunner"| runnerInit["llamaServerRunner Init [llm/server.go:118]"]
    end
    
    subgraph "OSProcessSpace"
        runnerInit -->|"exec.CommandContext"| cmd["Subprocess Exec"]
        cmd -->|"SysProcAttr"| winAttr["LlamaServerSysProcAttr [llm/llm_windows.go:13]"]
    end
```
Sources:
[llm/server.go:22-58]()
[llm/server.go:105-119]()
[server/sched.go:122-137]()
[llm/llm_windows.go:7-23]()

Sources:
[llm/server.go:22-58]()
[llm/server.go:105-119]()
[server/sched.go:122-137]()
[llm/llm_windows.go:7-23]()

---

## Health, Status Parsing, and Device Discovery

The runner package works closely with the `discover` package to probe hardware and parse server status [discover/llama_server.go:42-165](). 

`llamaServerDiscoverDevices` starts a brief instance of `llama-server` without loading any model weights, capturing stdout and stderr streams via a `StatusWriter` [discover/llama_server.go:42-43](). It extracts GPU specifications, compute capabilities (e.g., CUDA compute capability parsing via `cudaCCRegex`), and available memory pools [discover/llama_server.go:174-194]().

### Status and Server States

The server exposes discrete status codes representing runner lifecycle states:

```go
const (
	ServerStatusReady ServerStatus = iota
	ServerStatusNoSlotsAvailable
	ServerStatusLaunched
	ServerStatusLoadingModel
	ServerStatusNotResponding
	ServerStatusError
)
```
*Source: `[llm/server.go:125-132]()`*

Sources:
[llm/server.go:123-155]()
[discover/llama_server.go:42-165]()
[discover/llama_server.go:174-194]()

---

## Request Forwarding and Configuration

When `NewLlamaServer` is invoked, it validates model constraints against training bounds before passing control to the runner implementation [llm/server.go:105-119]().

- **Context Training Validation**: The requested context size (`opts.NumCtx`) is compared against the GGUF model training context length (`trainCtx`). If `opts.NumCtx` exceeds training limits, it is safely clamped to `trainCtx` [llm/server.go:110-115]().
- **KV Cache Typing**: The KV cache quantization type (`OLLAMA_KV_CACHE_TYPE`) is read from environment configurations (`envconfig.KvCacheType()`) and forwarded to the runner initialization routine [llm/server.go:117-118](), [envconfig/config.go:221-222]().
- **Server Configuration (`LlamaServerConfig`)**: Encapsulates auxiliary configuration parameters including Jinja template disabling, context shifting (`ContextShift`), multi-token prediction (`EnableMTP`), manifest digests, and draft model paths for speculative execution [llm/server.go:80-87]().

Sources:
[llm/server.go:80-87]()
[llm/server.go:105-119]()
[envconfig/config.go:221-222]()

---

# Page: KV Cache System

# KV Cache System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envconfig/parallel_test.go](envconfig/parallel_test.go)
- [mlxrunner/cache/kvcache.go](mlxrunner/cache/kvcache.go)
- [mlxrunner/cache/lazy_test.go](mlxrunner/cache/lazy_test.go)
- [mlxrunner/cache/memory.go](mlxrunner/cache/memory.go)
- [mlxrunner/cache/memory_test.go](mlxrunner/cache/memory_test.go)
- [mlxrunner/embed.go](mlxrunner/embed.go)
- [mlxrunner/evaluation.go](mlxrunner/evaluation.go)
- [mlxrunner/evaluation_test.go](mlxrunner/evaluation_test.go)
- [mlxrunner/parallel.go](mlxrunner/parallel.go)
- [mlxrunner/prefix_cache.go](mlxrunner/prefix_cache.go)
- [mlxrunner/prefix_cache_shared_test.go](mlxrunner/prefix_cache_shared_test.go)
- [mlxrunner/request_test.go](mlxrunner/request_test.go)
- [mlxrunner/runner.go](mlxrunner/runner.go)
- [mlxrunner/server.go](mlxrunner/server.go)

</details>



## Purpose and Scope

The KV Cache System stores key ($K$) and value ($V$) tensors from attention operations to prevent redundant computations during inference. This mechanism enables incremental token generation without re-processing prompt histories. The system supports multi-sequence execution, sliding window attention (SWA) via ring buffers, recurrent state caches for state-space models, prefix caching through a compressed prefix trie (`prefixCache`), and lazy snapshotting with copy-out semantics.

This page covers the KV cache architecture implemented in `mlxrunner/cache` and `mlxrunner/prefix_cache.go`, its integration into the inference pipeline, memory estimation models, and prefix-sharing mechanisms across multiple execution contexts.

Sources: [mlxrunner/prefix_cache.go:1-28](), [mlxrunner/cache/kvcache.go:11-36]()

## Architecture Overview and Code Entity Mapping

The KV cache subsystem integrates with the MLX inference engine via `Runner` [mlxrunner/runner.go:105-126]() and is managed per-session using `prefixCache` and `cacheSession` [mlxrunner/prefix_cache.go:47-84]().

### KV System to Code Entity Mapping

The following diagram bridges high-level cache concepts to specific code entities within the Ollama MLX runner runtime.

```mermaid
graph TB
    subgraph "InferencePipelineSpace"
        Req[""request<br/>mlxrunner/runner.go:33-43""]
        Runner[""Runner<br/>mlxrunner/runner.go:105-126""]
        Eval[""evaluationRequest<br/>mlxrunner/runner.go:73-80""]
    end
    
    subgraph "CacheManagementSpace"
        PrefixCache[""prefixCache<br/>mlxrunner/prefix_cache.go:47-58""]
        CacheSession[""cacheSession<br/>mlxrunner/prefix_cache.go:66-84""]
        KVCache[""cache.KVCache<br/>mlxrunner/cache/kvcache.go:24-36""]
        RotatingCache[""cache.RotatingKVCache<br/>mlxrunner/cache/rotating.go""]
        RecurrentCache[""cache.RecurrentCache<br/>mlxrunner/cache/recurrent.go""]
    end
    
    subgraph "LowLevelTensorSpace"
        MlxScope[""mlx.Scope<br/>mlx/scope.go""]
        MlxArray[""mlx.Array<br/>mlx/array.go""]
    end
    
    Req --> Runner
    Eval --> Runner
    Runner --> PrefixCache
    PrefixCache --> CacheSession
    CacheSession --> KVCache
    CacheSession --> RotatingCache
    CacheSession --> RecurrentCache
    KVCache --> MlxArray
    RotatingCache --> MlxArray
    RecurrentCache --> MlxArray
    MlxArray --> MlxScope
```

Sources: [mlxrunner/runner.go:33-126](), [mlxrunner/prefix_cache.go:47-84](), [mlxrunner/cache/kvcache.go:24-36]()

## KV Cache Implementation and Lazy Snapshots

`KVCache` manages attention keys and values inside an append-only contiguous buffer (`keys`, `values`) grown in fixed blocks (`step: 256`) [mlxrunner/cache/kvcache.go:24-40]().

### Lazy Snapshot Mechanics
- `PrepareSnapshots()` schedules target offsets for capture [mlxrunner/cache/kvcache.go:110]().
- `captureLazySnapshots()` records edge-local snapshots referencing live tensor ranges without allocating separate memory buffers [mlxrunner/cache/kvcache.go:121-125]().
- `kvSnapshot` structs remain lazy (holding `keys == nil`) until a subsequent write or cache `Free()` operation triggers `copyOut()`, ensuring zero memory overhead for unmaterialized branch checkpoints [mlxrunner/cache/kvcache.go:135-183](), [mlxrunner/cache/lazy_test.go:48-97]().
- When an in-place write overwrites a captured range, `copyOut()` materializes the snapshot by allocating independent MLX arrays for safe historical access [mlxrunner/cache/kvcache.go:61-65](), [mlxrunner/cache/lazy_test.go:145-186]().

Sources: [mlxrunner/cache/kvcache.go:24-183](), [mlxrunner/cache/lazy_test.go:48-186]()

## Sliding Window Attention and Rotating KV Cache

Sliding Window Attention limits attention span to a fixed window size (`maxSize`), binding memory consumption during long-context generation using `RotatingKVCache`.

### Rotating Cache Implementation
- `NewRotatingKVCache()` initializes a ring-buffer sliding window cache with a configuration limit and allocation step size [mlxrunner/cache/rotating.go:32-34]().
- `Update()` processes batched prefill tokens or single decode steps, managing circular index wrapping or buffer concatenation, and returns an `nn.KVHistory` [mlxrunner/cache/rotating.go:37-58]().
- `concat()` and `update()` handle linearizations and slicing when token counts exceed `maxSize`, freezing outstanding lazy snapshots via `copyOutLazySnapshots()` [mlxrunner/cache/rotating.go:60-154]().
- `View()` exposes current cache contents as a read-only KV history for auxiliary models sharing state [mlxrunner/cache/rotating.go:155-185]().

Sources: [mlxrunner/cache/rotating.go:13-185]()

## Recurrent State Caching

For linear-recurrent layers and state-space models, `RecurrentCache` manages cumulative state vectors (`convState` and `deltaState`) [mlxrunner/cache/recurrent.go:20-34]().

### Recurrent Cache Implementation
- `NewRecurrentCache()` initializes the recurrent cache instance with sequence tail and dimension parameters [mlxrunner/cache/recurrent.go:87-96]().
- `Get()` lazy-initializes zero-filled state tensors sized from batch dimensions and activation dtypes on first access [mlxrunner/cache/recurrent.go:104-123]().
- `Put()` stores boundary convolution and delta states produced during forward writes, aligning boundary states with snapshot splits [mlxrunner/cache/recurrent.go:137-166]().
- `PrepareSnapshots()` and `SnapshotSplits()` handle interior offset splitting for cumulative recurrent states [mlxrunner/cache/recurrent.go:42-65]().

Sources: [mlxrunner/cache/recurrent.go:20-166]()

## Prefix Caching, Trie Management, and Defragmentation

The prefix caching subsystem optimizes multi-turn and shared-prompt generation by caching and restoring attention states via a compressed prefix trie (`prefixCache`) [mlxrunner/prefix_cache.go:1-28]().

### Prefix Trie and Snapshot Flow

The following diagram details the execution flow between `prefixCache`, `cacheSession`, and underlying snapshot mechanics.

```mermaid
graph TD
    subgraph "SessionInitialization"
        Begin[""prefixCache.begin() / beginAt()<br/>mlxrunner/prefix_cache.go:103-112""]
        EffKeys[""effectiveKeyTokens()<br/>mlxrunner/prefix_cache.go:115""]
        FindMatch[""findBestMatch()<br/>mlxrunner/prefix_cache.go:118""]
        SwitchPath[""switchToPath()<br/>mlxrunner/prefix_cache.go:132""]
    end

    subgraph "TrieAndSnapshotSpace"
        Root[""prefixCache.root (trieNode)<br/>mlxrunner/prefix_cache.go:48""]
        Node[""trieNode (Prefix Edge)<br/>mlxrunner/prefix_cache.go:48""]
        Snap[""kvSnapshot / Snapshot<br/>mlxrunner/cache/kvcache.go:135""]
    end

    subgraph "EvictionAndCleanup"
        PagedOut[""pagedOutBytes counter<br/>mlxrunner/prefix_cache.go:52""]
        EvictPolicy[""enforceEvictionPolicy()<br/>mlxrunner/prefix_cache.go:166""]
    end

    Begin --> EffKeys
    EffKeys --> FindMatch
    FindMatch --> SwitchPath
    SwitchPath --> Root
    Root --> Node
    Node --> Snap
    SwitchPath --> PagedOut
    PagedOut --> EvictPolicy
```

Sources: [mlxrunner/prefix_cache.go:47-168](), [mlxrunner/cache/kvcache.go:135-177]()

### Cache Sessions and Peer Sharing
- `begin()` and `beginAt()` initialize a `cacheSession` by locating the longest matching prefix in the trie via `effectiveKeyTokens()` and `key()` transformations [mlxrunner/prefix_cache.go:103-119]().
- Peer borrowing allows a session to graft onto an active peer's saved prefix if its matching end offset exceeds the local cache state [mlxrunner/prefix_cache.go:143-168]().
- LRU eviction policies and byte thresholds (`maxPagedOutBytes`, `pagedOutBytes`) prune unreferenced trie nodes and free paged-out snapshot memory when limits are exceeded [mlxrunner/prefix_cache.go:45-56](), [mlxrunner/prefix_cache.go:166]().

Sources: [mlxrunner/prefix_cache.go:47-194](), [mlxrunner/prefix_cache_shared_test.go:14-50]()

## Memory Estimation and Sizing

Memory allocation for caches and concurrency planning is handled via analytical predictors.

### Memory Budget Estimation
- `EstimateMemory()` budgets individual request live cache footprints, copies, and checkpoints using tensor shapes without evaluating or allocating raw arrays [mlxrunner/cache/memory.go:9-15]().
- Different cache types (`KVCache`, `RotatingKVCache`, `RecurrentCache`) apply distinct multiplier formulas to account for checkpoints and rolling state windows [mlxrunner/cache/memory.go:26-44]().
- Automatic parallelism estimation uses these calculations alongside system memory monitors (`discover.NewMemoryMonitor()`) to scale concurrency configurations [mlxrunner/parallel.go:36-64]().

Sources: [mlxrunner/cache/memory.go:9-49](), [mlxrunner/parallel.go:36-64]()

## Scaled Dot-Product Attention and Cache Views

Attention layers interface with the KV cache via `nn.ScaledDotProductAttention` and `nn.KVHistory` wrappers [mlxrunner/cache/kvcache.go:13-22]().

### SDPA Integration
- `WithKVHistory()` supplies a cache's per-layer view of keys and values, abstracting underlying storage layouts (sliding window, ring buffers, padding) behind a unified interface [mlxrunner/cache/kvcache.go:16-21]().
- Caches provide sliced state tensors representing valid historical ranges for prompt evaluation and token decoding [mlxrunner/cache/kvcache.go:94-108]().

Sources: [mlxrunner/cache/kvcache.go:11-23](), [mlxrunner/cache/kvcache.go:94-108]()

---

# Page: Memory Management and GPU Allocation

# Memory Management and GPU Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [discover/gpu.go](discover/gpu.go)
- [discover/gpu_darwin.go](discover/gpu_darwin.go)
- [discover/runner.go](discover/runner.go)
- [discover/runner_test.go](discover/runner_test.go)
- [discover/types.go](discover/types.go)
- [envconfig/config.go](envconfig/config.go)
- [envconfig/config_test.go](envconfig/config_test.go)
- [llm/server.go](llm/server.go)
- [llm/server_wait_test.go](llm/server_wait_test.go)
- [llm/status.go](llm/status.go)
- [llm/status_test.go](llm/status_test.go)
- [ml/device.go](ml/device.go)
- [ml/device_test.go](ml/device_test.go)
- [server/routes_generate_test.go](server/routes_generate_test.go)
- [server/sched.go](server/sched.go)
- [server/sched_test.go](server/sched_test.go)

</details>



This page details how Ollama manages memory allocation, tracking, GPU layer assignment, layout optimization, mmap backoff, and VRAM recovery across CPU and GPU devices. It covers the core interactions between the scheduler, discovery engine, and execution backends.

For details on the KV cache system, see [KV Cache System](). For model loading and runner lifecycle management, see [LlamaServer and Runner Implementation]().

Sources: [server/sched.go:61-106](), [llm/server.go:58-77]().

## Memory Tracking Structures

Ollama tracks hardware capabilities and memory constraints using structured types defined in `ml/device.go` and exposed via the `llm.LlamaServer` interface.

### Core Tracking Entities

- `ml.DeviceID`: Uniquely identifies a hardware device by its numeric or string `ID` and backend `Library` (e.g., `CUDA`, `ROCm`, `Metal`, `Vulkan`) [ml/device.go:16-26]().
- `ml.DeviceInfo`: Extends `DeviceID` with metadata such as `TotalMemory`, `FreeMemory`, `Integrated` status, `PCIID`, compute capability, and driver versions [ml/device.go:28-82]().
- `ml.SystemInfo`: Captures host system memory metrics including `TotalMemory`, `FreeMemory`, and `FreeSwap` [ml/device.go:84-93]().
- `llm.LlamaServer`: Provides runtime inspection via `MemorySize()` (returning total and VRAM usage) and `VRAMByGPU(id ml.DeviceID)` [llm/server.go:70-71]().

### Natural Language to Code Entity Space: Memory Tracking

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NS1["SystemMemoryAndSwap"]
        NS2["DeviceVRAMAndFreeSpace"]
        NS3["ModelLayerFootprint"]
    end

    subgraph CodeEntitySpace
        CE1["ml.SystemInfo<br/>TotalMemory / FreeMemory / FreeSwap"]
        CE2["ml.DeviceInfo<br/>TotalMemory / FreeMemory / PCIID"]
        CE3["llm.LlamaServer<br/>MemorySize() / VRAMByGPU(id)"]
    end

    NS1 --> CE1
    NS2 --> CE2
    NS3 --> CE3
```
Sources: [ml/device.go:16-93](), [llm/server.go:58-77]().

## GPU Layer Assignment and Placement Decisions

Model offloading and device placement are governed by `server.Scheduler` and hardware discovery routines in `discover/runner.go`.

### Assignment Pipeline and Data Flow

When an inference request arrives, the scheduler coordinates GPU discovery, validates context constraints, and initializes the appropriate runner backend.

```mermaid
sequenceDiagram
    participant S as "server.Scheduler"
    participant D as "discover.GPUDevices"
    participant L as "llm.LlamaServer"

    S->>D: "GPUDevices(ctx, runners)"
    D-->>S: "[]ml.DeviceInfo"
    S->>S: "load(req, systemInfo, gpus, requireFull)"
    S->>L: "NewLlamaServer(...)"
    L->>L: "Load(ctx, systemInfo, gpus, requireFull)"
```
Sources: [server/sched.go:77-80](), [discover/runner.go:36-126](), [llm/server.go:106-118]().

### Scheduler Allocation Logic

The `server.Scheduler` executes the following initialization sequence:
1. **GPU Enumeration**: Queries available devices using `discover.GPUDevices` [server/sched.go:134]().
2. **Context Resolution**: Computes the effective context length via `effectiveModelContext()`, ensuring requested tokens do not exceed model training limits (`f.KV().ContextLength()`) [server/sched.go:192-202]().
3. **Spread Scheduling**: Respects `envconfig.SchedSpread()` to distribute model layers across all available discrete GPUs [envconfig/config.go:228]().
4. **Integrated GPU Management**: Filters integrated GPUs (`iGPU`) unless permitted by configuration [discover/runner.go:126]().

### Natural Language to Code Entity Space: Device Discovery & Placement

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NS4["DeviceEnumeration"]
        NS5["SpreadDistribution"]
        NS6["ContextValidation"]
    end

    subgraph CodeEntitySpace
        CE4["discover.GPUDevices()<br/>discover/runner.go"]
        CE5["envconfig.SchedSpread()<br/>envconfig/config.go"]
        CE6["effectiveModelContext()<br/>server/sched.go"]
    end

    NS4 --> CE4
    NS5 --> CE5
    NS6 --> CE6
```
Sources: [server/sched.go:125-216](), [discover/runner.go:36-126](), [envconfig/config.go:227-229]().

## Memory Estimation and Requirements

Memory footprint calculations depend heavily on context length, batch size, and KV cache quantization.

### Runtime Parameters and Constraints

- **Context Length (`NumCtx`)**: Automatically capped to model training length (`trainCtx`) if requested values exceed supported limits [llm/server.go:110-114]().
- **KV Cache Type**: Configured via `envconfig.KvCacheType()`, allowing memory savings through quantized cache formats (e.g., `q8_0`, `q4_0`) [envconfig/config.go:221-222]().
- **System Memory Discovery**: Host memory stats are retrieved via `discover.GetSystemInfo()`, which calls `GetCPUMem()` to populate `ml.SystemInfo` [discover/gpu.go:21-38]().

Sources: [llm/server.go:110-114](), [envconfig/config.go:221-222](), [discover/gpu.go:21-38]().

## Layout Optimization, Mmap Backoff, and VRAM Recovery

### Mmap Backoff and Layout Optimization

When loading GGUF files, memory-mapping (`mmap`) minimizes RAM duplication by letting the OS page weights directly from disk. However, fragmented virtual memory spaces can cause full `mmap` allocations to fail. 

Ollama evaluates memory availability and falls back to standard file reading or segmented loading if mmap initialization fails.

### VRAM Recovery and OOM Handling

When a model fails to load due to insufficient VRAM:
1. **Status Capture**: The runner subprocess outputs are monitored by `llm.StatusWriter` for OOM signatures [llm/status.go:10-16]().
2. **Retry Mechanism**: The scheduler inspects `oomRetryAttempted` on `LlmRequest` [server/sched.go:38-44](). If false, it evicts idle loaded runners, waits for recovery via `sched.waitForRecovery`, and retries the load [server/sched.go:125-140]().
3. **Reference Counting and Eviction**: Runners maintain a `refCount`. When reference counts reach zero and `sessionDuration` expires, the runner terminates, freeing allocated VRAM [server/sched_test.go:150-153]().

```mermaid
graph TD
    A["RequestModelLoad"] --> B{"LoadFailsOOM"}
    B -- "No" --> C["ModelReady"]
    B -- "Yes" --> D{"oomRetryAttempted == false"}
    D -- "Yes" --> E["SetOomRetryAttempted"]
    E --> F["EvictIdleRunners"]
    F --> G["WaitForVRAMRecovery"]
    G --> H["RetryLoad"]
    D -- "No" --> I["ReturnPermanentOOMError"]
```
Sources: [server/sched.go:38-44](), [server/sched_test.go:150-153](), [llm/status.go:10-16]().

## Configuration and Environment Variables

| Environment Variable | Type | Default | Description |
|----------------------|------|---------|-------------|
| `OLLAMA_SCHED_SPREAD` | bool | `false` | Distributes layers across all available GPUs [envconfig/config.go:228](). |
| `OLLAMA_KV_CACHE_TYPE` | string | `""` | Sets the KV cache quantization type [envconfig/config.go:222](). |
| `OLLAMA_FLASH_ATTENTION` | bool | `false` | Enables experimental flash attention [envconfig/config.go:215-216](). |
| `OLLAMA_CONTEXT_LENGTH` | uint | `0` | Overrides the default context length [envconfig/config.go:230](). |
| `OLLAMA_LOAD_TIMEOUT` | duration | `5m` | Sets stall detection timeout during model loads [envconfig/config.go:146-164](). |

Sources: [envconfig/config.go:146-164](), [envconfig/config.go:215-230]().

---

# Page: Thinking Models and Reasoning

# Thinking Models and Reasoning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/anthropic-compatibility.mdx](docs/api/anthropic-compatibility.mdx)
- [docs/api/openai-compatibility.mdx](docs/api/openai-compatibility.mdx)
- [docs/capabilities/thinking.mdx](docs/capabilities/thinking.mdx)
- [harmony/harmonyparser.go](harmony/harmonyparser.go)
- [harmony/harmonyparser_test.go](harmony/harmonyparser_test.go)
- [model/renderers/thinking.go](model/renderers/thinking.go)
- [model/renderers/thinking_test.go](model/renderers/thinking_test.go)
- [server/model_thinking_test.go](server/model_thinking_test.go)
- [server/routes_debug_test.go](server/routes_debug_test.go)
- [server/routes_generate_renderer_test.go](server/routes_generate_renderer_test.go)
- [server/routes_harmony_streaming_test.go](server/routes_harmony_streaming_test.go)
- [thinking/parser.go](thinking/parser.go)
- [thinking/parser_test.go](thinking/parser_test.go)
- [thinking/template.go](thinking/template.go)
- [thinking/template_test.go](thinking/template_test.go)

</details>



This page details Ollama's technical implementation for supporting thinking and reasoning models (such as DeepSeek-R1, Qwen-QwQ, and Llama-3.1-Distill-R1). These models generate internal reasoning traces, which are handled via token streaming parsers (`thinking.Parser`), template analysis (`thinking/template.go`), channel-based structured message parsing (`harmony.HarmonyParser`), and prompt-parameter mapping (`reasoning_effort`).

---

## The `think` Parameter and Parsing Pipeline

The user controls whether a model engages its reasoning engine using the `think` parameter (`api.ThinkValue`), which supports boolean states or reasoning effort specifiers retrieved from model metadata [docs/capabilities/thinking.mdx:37-49]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserRequest["API Generation / Chat Request"]
        UserThink["think: true / effort string"]
    end

    subgraph "CodeEntitySpace"
        APIStruct["api.ThinkValue"]
        RendererFunc["renderers.ResolveThinking"]
        ThinkParser["thinking.Parser"]
        HarmonyParser["harmony.HarmonyParser"]
    end

    UserRequest --> APIStruct
    UserThink --> APIStruct
    APIStruct -- "RequestedValue" --> RendererFunc
    RendererFunc -- "ResolvedThinking" --> Engine["Inference Engine"]
    Engine -- "Token Stream" --> ThinkParser
    Engine -- "Harmony Tokens" --> HarmonyParser
```
Sources: [docs/capabilities/thinking.mdx:37-49](), [model/renderers/thinking.go:31-49]()

---

## The `thinking/` Package Parser and Template Detection

The `thinking/` package implements a state machine to extract reasoning tokens from standard text generation streams.

### Parser States

The parser tracks distinct streaming states used during tag-based thinking extraction:
1. Searching for the opening tag.
2. Stripping whitespace immediately following the opening tag.
3. Accumulating internal reasoning tokens inside the think block.
4. Stripping whitespace between the closing tag and subsequent user-facing content.
5. Emitting final non-reasoning content directly to the user.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        Start["thinkingState_LookingForOpening"] -->|"Found OpeningTag"| EatOpen["thinkingState_ThinkingStartedEatingWhitespace"]
        Start -->|"No OpeningTag / Skipped"| Done["thinkingState_ThinkingDone"]
        
        EatOpen -->|"Non-whitespace"| Think["thinkingState_Thinking"]
        
        Think -->|"Found ClosingTag"| EatClose["thinkingState_ThinkingDoneEatingWhitespace"]
        Think -->|"Accumulating"| Think
        
        EatClose -->|"Non-whitespace"| Done
        
        Done -->|"Accumulating"| Done
    end
```
Sources: [thinking/parser_test.go:40-45](), [thinking/parser_test.go:1-37]()

---

## Harmony Parsing (`harmony/` Package)

For models adhering to the Harmony structured communication protocol, the `harmony` package parses multi-channel output streams containing roles, recipients, and channels (such as `analysis` or `commentary`) [harmony/harmonyparser.go:36-73]().

### Harmony Parser States and Events

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawStream["Structured LLM Token Stream"]
    end

    subgraph "CodeEntitySpace"
        HStart["harmonyParserState_LookingForMessageStart"] -->|"Found MessageStartTag"| HHeader["harmonyParserState_ParsingHeader"]
        HHeader -->|"Found HeaderEndTag"| HContent["harmonyParserState_ParsingContent"]
        HContent -->|"Found MessageEndTag"| HStart
        HContent -->|"Partial EndTag"| HContent
        HContent -->|"Normal Content"| HContent
    end

    RawStream -- "AddContent" --> HStart
```
Sources: [harmony/harmonyparser.go:14-34](), [harmony/harmonyparser.go:36-43](), [harmony/harmonyparser.go:93-110]()

* **`HarmonyParser`**: Maintains accumulator buffers and state transitions for message boundaries [harmony/harmonyparser.go:36-43]().
* **`HarmonyEvent`**: Emits discrete events (`HarmonyEventMessageStart`, `HarmonyEventHeaderComplete`, `HarmonyEventContentEmitted`, `HarmonyEventMessageEnd`) as tokens are parsed [harmony/harmonyparser.go:45-67]().
* **`parseHeader`**: Processes raw header strings, handling constrain tags (`<|constrain|>`) and channel definitions (`<|channel|>`) [harmony/harmonyparser.go:186-218]().

Sources: [harmony/harmonyparser.go:14-34](), [harmony/harmonyparser.go:36-43](), [harmony/harmonyparser.go:45-67](), [harmony/harmonyparser.go:186-218]()

---

## Renderer-Based Thinking Inclusion and Resolution

The renderer system formats prompts before submission to the execution backend. If thinking is requested, the active renderer injects appropriate instruction tags or formatting rules.

* **`ThinkingForRenderer`**: Returns the controls of the selected renderer variant [model/renderers/thinking.go:10-26]().
* **`ResolveThinking`**: Preserves supported explicit values. Omission or an unsupported name uses the default. Explicit off uses the lowest advertised level when the model cannot disable thinking [model/renderers/thinking.go:31-49]().

Sources: [model/renderers/thinking.go:10-26](), [model/renderers/thinking.go:31-49]()

---

## Summary of Implementation Entities

| Code Entity | File Path | Role |
|:---|:---|:---|
| `ThinkValue` | `api/types.go` | Data structure holding the reasoning request configuration (bool or effort level). |
| `ThinkingForRenderer` | `model/renderers/thinking.go` | Returns model thinking descriptors and supported levels for named renderers [model/renderers/thinking.go:10-26](). |
| `ResolveThinking` | `model/renderers/thinking.go` | Validates and resolves requested thinking options against model capabilities [model/renderers/thinking.go:31-49](). |
| `Parser` | `thinking/parser.go` | Stateful state machine for streaming tag-based thinking extraction. |
| `HarmonyParser` | `harmony/harmonyparser.go` | Multi-channel message parser for Harmony protocol models [harmony/harmonyparser.go:36-43](). |
| `HarmonyHeader` | `harmony/harmonyparser.go` | Represents parsed header metadata including role, channel, and recipient [harmony/harmonyparser.go:69-73](). |

Sources: [model/renderers/thinking.go:10-26](), [model/renderers/thinking.go:31-49](), [harmony/harmonyparser.go:36-43](), [harmony/harmonyparser.go:69-73]()

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [create/autotrust_decision_test.go](create/autotrust_decision_test.go)
- [create/create.go](create/create.go)
- [create/metadata.go](create/metadata.go)
- [create/metadata_test.go](create/metadata_test.go)
- [create/nemotron_h.go](create/nemotron_h.go)
- [create/pipeline.go](create/pipeline.go)
- [create/pipeline_test.go](create/pipeline_test.go)
- [create/qwen35_decision_test.go](create/qwen35_decision_test.go)
- [decision/autotrust_decision_test.go](decision/autotrust_decision_test.go)
- [decision/d3.go](decision/d3.go)
- [mlx/act.go](mlx/act.go)
- [mlx/act_test.go](mlx/act_test.go)
- [mlx/ops_extra.go](mlx/ops_extra.go)
- [mlx/topk.go](mlx/topk.go)
- [mlx/topk_test.go](mlx/topk_test.go)
- [mlxrunner/model/architectures/architectures.go](mlxrunner/model/architectures/architectures.go)
- [mlxrunner/model/autotrustdecision/config.go](mlxrunner/model/autotrustdecision/config.go)
- [mlxrunner/model/autotrustdecision/config_test.go](mlxrunner/model/autotrustdecision/config_test.go)
- [mlxrunner/model/dflash/cache_test.go](mlxrunner/model/dflash/cache_test.go)
- [mlxrunner/model/dflash/dflash.go](mlxrunner/model/dflash/dflash.go)
- [mlxrunner/model/dflash/dflash2.go](mlxrunner/model/dflash/dflash2.go)
- [mlxrunner/model/dflash/dflash2_test.go](mlxrunner/model/dflash/dflash2_test.go)
- [mlxrunner/model/dflash/dflash_test.go](mlxrunner/model/dflash/dflash_test.go)
- [mlxrunner/model/model.go](mlxrunner/model/model.go)
- [mlxrunner/model/nemotron_h/nemotron_h.go](mlxrunner/model/nemotron_h/nemotron_h.go)
- [mlxrunner/model/nemotron_h/nemotron_h_test.go](mlxrunner/model/nemotron_h/nemotron_h_test.go)
- [mlxrunner/model/nemotron_h/vision.go](mlxrunner/model/nemotron_h/vision.go)
- [mlxrunner/model/nemotron_h/vision_prompt.go](mlxrunner/model/nemotron_h/vision_prompt.go)
- [mlxrunner/model/nemotron_h/vision_prompt_test.go](mlxrunner/model/nemotron_h/vision_prompt_test.go)
- [mlxrunner/model/phonon/mimi.go](mlxrunner/model/phonon/mimi.go)
- [mlxrunner/model/qwen3/qwen3.go](mlxrunner/model/qwen3/qwen3.go)
- [mlxrunner/model/qwen3/qwen3_test.go](mlxrunner/model/qwen3/qwen3_test.go)
- [mlxrunner/model/qwen3_5/qwen3_5.go](mlxrunner/model/qwen3_5/qwen3_5.go)
- [mlxrunner/model/qwen3_5/qwen3_5_test.go](mlxrunner/model/qwen3_5/qwen3_5_test.go)
- [mlxrunner/model/qwen3_5/rope_test.go](mlxrunner/model/qwen3_5/rope_test.go)
- [mlxrunner/model/qwen3_5/vision.go](mlxrunner/model/qwen3_5/vision.go)
- [mlxrunner/nn/conv.go](mlxrunner/nn/conv.go)
- [mlxrunner/nn/embedding.go](mlxrunner/nn/embedding.go)
- [mlxrunner/nn/embedding_test.go](mlxrunner/nn/embedding_test.go)
- [mlxrunner/nn/linear.go](mlxrunner/nn/linear.go)
- [mlxrunner/nn/linear_test.go](mlxrunner/nn/linear_test.go)
- [mlxrunner/nn/multilinear.go](mlxrunner/nn/multilinear.go)
- [mlxrunner/nn/norm.go](mlxrunner/nn/norm.go)
- [mlxrunner/nn/norm_test.go](mlxrunner/nn/norm_test.go)
- [mlxrunner/nn/rope.go](mlxrunner/nn/rope.go)
- [mlxrunner/nn/rope_test.go](mlxrunner/nn/rope_test.go)
- [mlxrunner/sample/sample.go](mlxrunner/sample/sample.go)
- [mlxrunner/speculate_stats.go](mlxrunner/speculate_stats.go)
- [mlxrunner/testdata/qwen35_yarn.json](mlxrunner/testdata/qwen35_yarn.json)
- [mlxrunner/testdata/yarn.json](mlxrunner/testdata/yarn.json)
- [model/parsers/qwen38_test.go](model/parsers/qwen38_test.go)

</details>



This page documents the model architectures implemented in Ollama's MLX inference engine (`mlxrunner/model/`), covering model registration, neural network primitives, quantization integration, and architecture-specific implementations including Gemma 4, Qwen 3.5/Qwen 4, GLM4 MoE, Nemotron-H, DFlash block-diffusion draft models, and LLaMA.

---

## 1. Architecture Framework and Registration

Ollama uses a registration pattern in `mlxrunner/model/` to map GGUF architecture strings or HuggingFace model types (`model_type`) to specific implementation constructors. When a runner loads a model, `model.New` initializes a `Root` manifest wrapper by reading `config.json`, inspecting the `architectures[0]` field, and dispatching control to architecture-specific instantiation routines registered via `model.Register` and `model.RegisterDraft` [mlxrunner/model/model.go:103-172]().

Title: "Model Registration and Instantiation Flow"
```mermaid
graph TB
    subgraph "Model Registration [mlxrunner/model/model.go]"
        Registry["registry"]
        Register["model.Register"]
        NewModel["model.New"]
    end

    subgraph "Architecture Code Entities"
        QwenImpl["qwen3_5.NewModel [mlxrunner/model/qwen3_5/qwen3_5.go]"]
        DFlashImpl["dflash.newModel [mlxrunner/model/dflash/dflash.go]"]
        Qwen3Impl["qwen3.newModel [mlxrunner/model/qwen3/qwen3.go]"]
    end

    Register --> Registry
    NewModel --> Registry
    QwenImpl --"model.Register('Qwen3_5ForCausalLM')"--> Register
    Qwen3Impl --"model.Register('Qwen3ForCausalLM')"--> Register
    DFlashImpl --"model.RegisterDraft('DFlashDraftModel')"--> Register
```

**Registration and Loading Pipeline**
- Models register their constructors via `init()` functions [mlxrunner/model/qwen3_5/qwen3_5.go:20-25](), [mlxrunner/model/dflash/dflash.go:18-30](), [mlxrunner/model/qwen3/qwen3.go:17-19]().
- `model.New` reads `config.json` from the manifest, parses `architectures[0]`, looks up the constructor function in `registry`, and instantiates the model struct [mlxrunner/model/model.go:143-172]().
- Architecture packages import themselves anonymously in `mlxrunner/model/architectures/architectures.go` to ensure all `init()` registration hooks execute [mlxrunner/model/architectures/architectures.go:1-29]().

Sources: [mlxrunner/model/model.go:95-172](), [mlxrunner/model/qwen3_5/qwen3_5.go:20-25](), [mlxrunner/model/dflash/dflash.go:18-30](), [mlxrunner/model/architectures/architectures.go:1-29]()

---

## 2. Neural Network Primitives and Quantization

The `mlxrunner/nn` package and `mlx` package provide core tensor layers and quantization operators that abstract MLX operations across architectures [mlxrunner/nn/linear.go:1-104](), [mlx/ops_extra.go:1-176]().

### Linear Layers and Quantization
- **`nn.Linear`**: Standard affine projection ($y = x @ W.T + b$) [mlxrunner/nn/linear.go:11-34]().
- **`nn.QuantizedLinear`**: Quantized weight projection supporting modes like `mxfp4` and `nvfp4` with global scale factors [mlxrunner/nn/linear.go:36-84]().
- **`nn.SwiGLU`**: Fuses gate and up projections with SwiGLU activation, deferring scales when unquantized or bias-free [mlxrunner/nn/linear.go:86-100]().
- **`mlx.QuantizedMatmul`** and **`mlx.GatherQMM`**: Low-level bindings executing fused matrix multiplication and expert gathering for Mixture of Experts (MoE) layers [mlx/ops_extra.go:107-159]().

Sources: [mlxrunner/nn/linear.go:1-104](), [mlx/ops_extra.go:43-159]()

---

## 3. Implemented MLX Model Architectures

### LLaMA
The baseline decoder-only transformer architecture.
- **Activation**: SiLU (Swish-Gated Linear Unit).
- **Normalization**: Root Mean Square Normalization (`RMSNorm`).
- **Position Embedding**: Rotary Positional Embeddings (RoPE) with interleaved query/key transformations.

Sources: [mlxrunner/runner.go:77-154](), [mlxrunner/nn/linear.go:1-104]()

### Gemma 4
Gemma 4 introduces advanced multimodal, sliding window, and architectural enhancements.
- **Configuration & Text Backbone**: Managed in `gemma4.TextConfig`, supporting dual-head dimensions (`HeadDim` vs `GlobalHeadDim`), double-wide MLPs (`UseDoubleWideMLP`), and logit softcapping [mlxrunner/model/gemma4/gemma4.go:40-100]().
- **Multimodal & Vision Tower**: Supports `gemma4_vision` (bidirectional transformer tower over image patches pooled 3x3 into soft tokens) and `gemma4_unified_vision` (encoder-free dense embedding projection) [mlxrunner/model/gemma4/media.go:14-88](), [mlxrunner/model/gemma4/vision.go:14-90]().
- **Image Preprocessing**: Aspect-preserving resize under a soft-token budget via `visionTargetSize` and `dynamicVisionTargetSize` [mlxrunner/model/gemma4/process_image.go:26-80]().

Sources: [mlxrunner/model/gemma4/gemma4.go:1-1591](), [mlxrunner/model/gemma4/media.go:1-322](), [mlxrunner/model/gemma4/vision.go:1-429](), [mlxrunner/model/gemma4/process_image.go:1-181]()

### Qwen 3.5 and Qwen 4
Qwen 3.5 / Qwen 4 implement hybrid architectures combining full attention and recurrent linear attention.
- **Hybrid Layers**: Alternates between full self-attention blocks (every `FullAttentionInterval` layers) and recurrent `GatedDeltaNet` linear-attention branches containing 1D convolutions and state updates [mlxrunner/model/qwen3_5/qwen3_5.go:58-65](), [mlxrunner/model/qwen3_5/qwen3_5.go:145-156]().
- **Sparse MoE with Shared Expert**: `SparseMoE` integrates a router with `SwitchMLP` (stacked expert weights) and a dedicated shared expert [mlxrunner/model/qwen3_5/qwen3_5.go:171-205]().
- **Multi-Token Prediction (MTP)**: Implements `MTPHead` for draft generation, sharing the model's output head [mlxrunner/model/qwen3_5/qwen3_5.go:114-121]().

Sources: [mlxrunner/model/qwen3_5/qwen3_5.go:1-1401]()

### DFlash Block-Diffusion Draft Models
- **`dflash` package**: Implements block-diffusion draft models (`DFlashDraftModel`, `DFlash2DraftModel`, `DFlashLagunaForCausalLM`, `MuseGlimmerAssistantModel`) that draft an entire token block per forward pass, conditioned on tapped target hidden states (`TargetLayerIDs`) [mlxrunner/model/dflash/dflash.go:18-31]().
- **State & Capping**: Manages custom sequence generation where proposal selection and mask token handling (`MaskTokenID`) operate in parallel [mlxrunner/model/dflash/dflash.go:53-76]().

Sources: [mlxrunner/model/dflash/dflash.go:1-737]()

### GLM4 MoE
- **Multi-head Latent Attention (MLA)**: Compresses keys and values into low-rank latent spaces to minimize KV cache memory footprint.
- **MoE Routing**: Top-$K$ routing with routed experts and shared expert blocks, utilizing `mlx.GatherQMM` for efficient batch computation.

Sources: [mlxrunner/runner.go:77-154](), [mlx/ops_extra.go:130-159]()

---

## 4. Summary of Architecture Capabilities

Title: "Architecture Capabilities and Code Mapping Matrix"
```mermaid
graph LR
    subgraph "Natural Language Model Family"
        LlamaNL["LLaMA Base"]
        GemmaNL["Gemma 4 Vision/Text"]
        QwenNL["Qwen 3.5 Hybrid/MoE"]
        DFlashNL["DFlash Block Diffusion"]
        Qwen3NL["Qwen 3 Text"]
    end

    subgraph "Code Entity Space [mlxrunner/model]"
        LlamaPkg["runner.loadModel [mlxrunner/runner.go]"]
        GemmaPkg["gemma4.NewModel [mlxrunner/model/gemma4/gemma4.go]"]
        QwenPkg["qwen3_5.NewModel [mlxrunner/model/qwen3_5/qwen3_5.go]"]
        DFlashPkg["dflash.newModel [mlxrunner/model/dflash/dflash.go]"]
        Qwen3Pkg["qwen3.newModel [mlxrunner/model/qwen3/qwen3.go]"]
    end

    LlamaNL --> LlamaPkg
    GemmaNL --> GemmaPkg
    QwenNL --> QwenPkg
    DFlashNL --> DFlashPkg
    Qwen3NL --> Qwen3Pkg
```

Sources: [mlxrunner/runner.go:77-154](), [mlxrunner/model/qwen3_5/qwen3_5.go:20-25](), [mlxrunner/model/dflash/dflash.go:18-30](), [mlxrunner/model/qwen3/qwen3.go:17-19]()

---

# Page: MLX Runner (Apple Silicon)

# MLX Runner (Apple Silicon)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MLX_C_VERSION](MLX_C_VERSION)
- [MLX_VERSION](MLX_VERSION)
- [create/mlxthread.go](create/mlxthread.go)
- [mlx/block_residual_mix.go](mlx/block_residual_mix.go)
- [mlx/block_residual_mix_test.go](mlx/block_residual_mix_test.go)
- [mlx/compat/mlx-c/0002-cuda-get-arch-list.patch](mlx/compat/mlx-c/0002-cuda-get-arch-list.patch)
- [mlx/cuda.go](mlx/cuda.go)
- [mlx/cuda_test.go](mlx/cuda_test.go)
- [mlx/depthwise_conv.go](mlx/depthwise_conv.go)
- [mlx/gated_delta.go](mlx/gated_delta.go)
- [mlx/gated_delta_test.go](mlx/gated_delta_test.go)
- [mlx/generated.c](mlx/generated.c)
- [mlx/generated.h](mlx/generated.h)
- [mlx/include/mlx/c/cuda.h](mlx/include/mlx/c/cuda.h)
- [mlx/include/mlx/c/distributed_group.h](mlx/include/mlx/c/distributed_group.h)
- [mlx/kernel_device.go](mlx/kernel_device.go)
- [mlx/kernel_device_test.go](mlx/kernel_device_test.go)
- [mlx/kernel_test.go](mlx/kernel_test.go)
- [mlx/mamba2_scan.go](mlx/mamba2_scan.go)
- [mlx/mamba_kernels_test.go](mlx/mamba_kernels_test.go)
- [mlx/mlx.go](mlx/mlx.go)
- [mlx/nvfp4_activation.go](mlx/nvfp4_activation.go)
- [mlx/nvfp4_activation_test.go](mlx/nvfp4_activation_test.go)
- [mlx/relative_attention.go](mlx/relative_attention.go)
- [mlx/relative_attention_prefill_test.go](mlx/relative_attention_prefill_test.go)
- [mlx/relative_attention_test.go](mlx/relative_attention_test.go)
- [mlxrunner/cache/rotating.go](mlxrunner/cache/rotating.go)
- [mlxrunner/client.go](mlxrunner/client.go)
- [mlxrunner/client_test.go](mlxrunner/client_test.go)
- [mlxrunner/dflash.go](mlxrunner/dflash.go)
- [mlxrunner/dflash_test.go](mlxrunner/dflash_test.go)
- [mlxrunner/media.go](mlxrunner/media.go)
- [mlxrunner/model/inkling2/attention.go](mlxrunner/model/inkling2/attention.go)
- [mlxrunner/model/inkling2/attention_gate_test.go](mlxrunner/model/inkling2/attention_gate_test.go)
- [mlxrunner/model/inkling2/conv.go](mlxrunner/model/inkling2/conv.go)
- [mlxrunner/model/inkling2/draft.go](mlxrunner/model/inkling2/draft.go)
- [mlxrunner/model/inkling2/draft_quant_test.go](mlxrunner/model/inkling2/draft_quant_test.go)
- [mlxrunner/model/inkling2/draft_test.go](mlxrunner/model/inkling2/draft_test.go)
- [mlxrunner/mtp_test.go](mlxrunner/mtp_test.go)
- [mlxrunner/parallel_test.go](mlxrunner/parallel_test.go)
- [mlxrunner/pipeline.go](mlxrunner/pipeline.go)
- [mlxrunner/pipeline_panic_test.go](mlxrunner/pipeline_panic_test.go)
- [mlxrunner/pipeline_test.go](mlxrunner/pipeline_test.go)
- [mlxrunner/scheduler.go](mlxrunner/scheduler.go)
- [mlxrunner/scheduler_test.go](mlxrunner/scheduler_test.go)
- [mlxrunner/speculate.go](mlxrunner/speculate.go)
- [mlxrunner/speculate_batch_test.go](mlxrunner/speculate_batch_test.go)
- [mlxrunner/speculate_depth.go](mlxrunner/speculate_depth.go)
- [mlxrunner/speculate_depth_test.go](mlxrunner/speculate_depth_test.go)
- [mlxrunner/speculate_probe_test.go](mlxrunner/speculate_probe_test.go)
- [model/parsers/inkling2.go](model/parsers/inkling2.go)
- [model/parsers/inkling2_test.go](model/parsers/inkling2_test.go)

</details>



## Purpose and Scope

The MLX Runner is a specialized execution backend for Apple Silicon that leverages the MLX framework (`mlx`) to run large language models, state-space models, and image generation models efficiently on Apple's unified memory architecture. This document covers the MLX runner's pipeline architecture, client-server communication, model system, `mlx` Go bindings and generated C API, `mlxthread` confinement, prefix-caching mechanism, sampling, `xgrammar` grammar masking, multi-token prediction (MTP), and speculative decoding.

For general inference engine concepts and the broader backend architecture, see [Inference Engine](#5). For hardware detection and GPU support across platforms, see [6. GPU and Hardware Support]().

Sources: [mlxrunner/client.go:36-82](), [mlxrunner/pipeline.go:29-161]()

---

## Architecture Overview

The MLX runner operates as a separate subprocess that communicates with the main Ollama server via HTTP. The `Client` struct wraps the runner subprocess and implements the `llm.LlamaServer` interface [mlxrunner/client.go:36-52](). 

### Subprocess Model & Code Entity Mapping

The diagram below bridges the natural language conceptual space to the code entities inside `mlxrunner`.

```mermaid
graph TB
    subgraph "Main Process"
        OllamaServer["Main Ollama Server"]
        Client["mlxrunner.Client"]
    end

    subgraph "Subprocess Runner"
        Subprocess["exec.Cmd subprocess"]
        HTTPServer["http.DefaultClient / Server"]
        Runner["mlxrunner.Runner"]
        Model["model.Model"]
        MLXCore["mlx.Scope"]
    end
    
    OllamaServer -->|"NewClient()"| Client
    Client -->|"spawns"| Subprocess
    Subprocess -->|"runs HTTP handler"| HTTPServer
    HTTPServer -->|"dispatches"| Runner
    Runner -->|"loads weights"| Model
    Model -->|"evaluates tensors"| MLXCore
    
    Client -.->|"HTTP POST /completions"| HTTPServer
```
Sources: [mlxrunner/client.go:36-82](), [mlxrunner/client.go:146-159]()

### Process Lifecycle and Initialization

The runner lifecycle manages subprocess initialization, runtime library validation via `CheckRuntime()`, and readiness polling via `WaitUntilRunning()` [mlxrunner/client.go:56-119]().

```mermaid
sequenceDiagram
    participant Main as Main Server
    participant Client as mlxrunner.Client
    participant Sub as Subprocess (ollama runner)
    participant Runner as mlxrunner.Runner
    
    Main->>Client: NewClient(modelName, softContextLength, numCtxAuto)
    Client->>Client: CheckRuntime() (checks mlx.LoadedLibraryPath)
    Client->>Sub: exec.Command("ollama", "runner", ...)
    Sub->>Runner: Initialize HTTP server & load weights
    
    loop WaitUntilRunning
        Client->>Sub: Ping(ctx)
        Sub-->>Client: 200 OK (ready)
    end
    
    Main->>Client: CompletionRequest
    Client->>Sub: POST /v1/completions
    Sub->>Runner: TextGenerationPipeline
```
Sources: [mlxrunner/client.go:56-119]()

Sources: [mlxrunner/client.go:36-119]()

---

## Pipeline Architecture & Request Flow

The `Runner` orchestrates model loading, memory wiring, prefix caching, and text generation pipelines via the `Request` struct [mlxrunner/pipeline.go:102-161]().

### Request and Runner Structs

Short-lived requests travel through a channel from the HTTP handler to the runner execution loop [mlxrunner/pipeline.go:102-161](). Prefilling processes input tokens in configurable chunks (`prefillChunkSize()` defaults to 2048 tokens) while scheduling periodic snapshots for prefix caching and recovery [mlxrunner/pipeline.go:23-52](), [mlxrunner/pipeline.go:175-198]().

### Pipeline Execution Flow & Code Entity Mapping

```mermaid
graph TD
    subgraph "Code Entity Space"
        Prepare["mlxrunner.Runner.Prepare"]
        BatchSched["mlxrunner.batchScheduler"]
        Prefill["mlxrunner.prefillCursor"]
        Pipeline["mlxrunner.Runner.runBatchRequests"]
        Decode["mlxrunner.Runner.decode"]
    end

    Pipeline -->|"schedules slots"| BatchSched
    BatchSched -->|"executes chunks"| Prefill
    Prepare -->|"tokenizes & validates context"| Prepare
    Prefill -->|"advances chunk"| Prefill
    BatchSched -->|"runs batched forward"| Decode
```
Sources: [mlxrunner/pipeline.go:102-161](), [mlxrunner/scheduler.go:66-75](), [mlxrunner/scheduler.go:183-242]()

Sources: [mlxrunner/pipeline.go:23-198](), [mlxrunner/scheduler.go:66-242]()

---

## MLX Go Bindings and Generated C API

The `mlx` package provides Go bindings wrapping the auto-generated C API (`mlx/generated.h`, `mlx/generated.c`) [mlx/generated.h:1-10](), [mlx/generated.c:1-20]().

### Core C Interop and Dynamic Loading

`mlx` functions are dynamically loaded from the underlying shared library (`libmlx.dylib` or equivalent). The generated headers map C function pointers to safe Go-callable symbols [mlx/generated.h:8-30](), [mlx/generated.c:9-35](). 

```c
// Example mapping pattern in generated C layer
size_t (*mlx_dtype_size_)(mlx_dtype dtype) = NULL;
int (*mlx_array_tostring_)(mlx_string* str, const mlx_array arr) = NULL;
mlx_array (*mlx_array_new_)(void) = NULL;
```
Sources: [mlx/generated.c:9-15]()

Memory management, array dimensions, and data pointer accessors are all routed through these generated dynamic C bindings to interact with Apple's Metal backend without requiring direct C++ compilation during ordinary Go builds [mlx/generated.c:52-90]().

Sources: [mlx/generated.h:1-110](), [mlx/generated.c:1-90]()

---

## `mlxthread` Confinement

Because Apple's Metal framework and MLX runtime have strict thread-affinity requirements for command buffer creation and tensor evaluation, the runner encapsulates operations using `mlxthread.Thread` (`r.mlxThread`) [mlxrunner/scheduler.go:183-188](). 

All state modifications, weight evaluations, and forward passes executed inside `onMLX` are funneled through this thread-safe execution harness:

```go
func (r *Runner) onMLX(ctx context.Context, f func() error) error {
	if r.mlxThread != nil {
		return r.mlxThread.Do(ctx, f)
	}
	return f()
}
```
Sources: [mlxrunner/scheduler.go:183-188]()

Sources: [mlxrunner/scheduler.go:183-188]()

---

## Sampling and Token Selection

The sampling subsystem (`mlxrunner/sample`) processes logits and handles token selection across batch slots [mlxrunner/scheduler_test.go:50](). It supports temperature scaling, top-K/top-P filtering, repetition penalties, and probability calculations required for logprobs and speculative decoding validation.

Sources: [mlxrunner/scheduler_test.go:50]()

---

## `xgrammar` Grammar Masking

Structured output generation is managed via the grammar engine [mlxrunner/client.go:164-207]().

### Request Grammar Translation

The `requestGrammar` function translates API format requirements (such as JSON schemas or thinking blocks) into structural tags that the grammar engine enforces during token generation [mlxrunner/client.go:164-207]().

```go
func requestGrammar(req llm.CompletionRequest) json.RawMessage {
	schema := req.Format
	switch string(schema) {
	case ``, `null`, `""`:
		return nil
	case `"json"`:
		schema = json.RawMessage(`{"type":"object"}`)
	}
	format := `{"type":"json_schema","json_schema":` + string(schema) + `}`
    // ... constructs full structural tag grammar ...
	return json.RawMessage(`{"type":"structural_tag","format":` + format + `}`)
}
```
Sources: [mlxrunner/client.go:164-207]()

Sources: [mlxrunner/client.go:164-207]()

---

## Multi-Token Prediction (MTP), Speculative Decoding, and DFlash

The runner implements advanced decoding accelerations including Multi-Token Prediction (MTP), draft-based speculative decoding (`r.spec`), and block-local dynamic convolution drafts via DFlash (`mlxrunner/dflash.go`) [mlxrunner/speculate.go:39-99](), [mlxrunner/dflash.go:19-42]().

### Speculation Architecture & Code Entity Mapping

```mermaid
graph TD
    subgraph "Code Entity Space"
        Runner["mlxrunner.Runner"]
        Spec["mlxrunner.speculation"]
        Drafter["mlxrunner.drafter"]
        DFlash["mlxrunner.dflashDrafter"]
        Session["mlxrunner.dflashDraftSession"]
        TargetCache["cache.Cache"]
        DraftCache["cache.Cache"]
    end

    Runner -->|"spec"| Spec
    Spec -->|"drafter"| Drafter
    Drafter -->|"implemented by"| DFlash
    DFlash -->|"opens"| Session
    Spec -->|"targets"| TargetCache
    Spec -->|"draftKV"| DraftCache
```
Sources: [mlxrunner/speculate.go:39-99](), [mlxrunner/dflash.go:19-42]()

### DFlash Implementation Details

1.  **Drafting Blocks**: `dflashDrafter` uses a block-diffusion draft model where a single forward pass proposes an entire block of tokens in parallel [mlxrunner/dflash.go:19-34]().
2.  **Commit and Flush**: `dflashDraftSession` buffers feature rows up to `dflashPendingFlushTokens` (256 tokens) before executing an asynchronous evaluation flush [mlxrunner/dflash.go:13-14](), [mlxrunner/dflash.go:47-85](), [mlxrunner/dflash.go:123-148]().
3.  **Rollback**: `commitBlock` rewinds speculative block tokens out of the draft caches to keep cache positions synchronized with the target model [mlxrunner/dflash.go:115-121]().

Sources: [mlxrunner/speculate.go:39-149](), [mlxrunner/dflash.go:19-148]()

---

# Page: Image Generation

# Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [create/autotrust_decision_test.go](create/autotrust_decision_test.go)
- [create/create.go](create/create.go)
- [create/metadata.go](create/metadata.go)
- [create/metadata_test.go](create/metadata_test.go)
- [create/pipeline.go](create/pipeline.go)
- [create/pipeline_test.go](create/pipeline_test.go)
- [create/qwen35_decision_test.go](create/qwen35_decision_test.go)
- [decision/autotrust_decision_test.go](decision/autotrust_decision_test.go)
- [decision/d3.go](decision/d3.go)
- [mlxrunner/model/architectures/architectures.go](mlxrunner/model/architectures/architectures.go)
- [mlxrunner/model/autotrustdecision/config.go](mlxrunner/model/autotrustdecision/config.go)
- [mlxrunner/model/autotrustdecision/config_test.go](mlxrunner/model/autotrustdecision/config_test.go)
- [mlxrunner/model/gemma4/media.go](mlxrunner/model/gemma4/media.go)
- [mlxrunner/model/gemma4/media_test.go](mlxrunner/model/gemma4/media_test.go)
- [mlxrunner/model/gemma4/process_image.go](mlxrunner/model/gemma4/process_image.go)
- [mlxrunner/model/gemma4/vision.go](mlxrunner/model/gemma4/vision.go)
- [mlxrunner/model/gemma4/vision_test.go](mlxrunner/model/gemma4/vision_test.go)
- [mlxrunner/model/phonon/mimi.go](mlxrunner/model/phonon/mimi.go)

</details>



Ollama includes experimental support for local image generation, multimodal processing, and vision-language inference using modern diffusion and transformer architectures. This capability is implemented as a specialized execution pipeline that leverages the **MLX** framework for high-performance inference on Apple Silicon and other supported hardware [mlxrunner/runner.go:1-25](), combined with safetensors per-tensor model storage [create/pipeline.go:29-35]() and flexible model architecture registrations [mlxrunner/model/architectures/architectures.go:1-29]().

## Overview and Scope

This section documents Ollama's image generation and multimodal model subsystem, covering the MLX-based model execution pipeline, architecture discovery, the `/v1/images/generations` API endpoint integration, per-tensor content-addressable blob storage, vision preprocessing, and real-time streaming progress events [create/pipeline.go:29-168](), [mlxrunner/model/architectures/architectures.go:1-29]().

### Key Components
*   **MLX Runner Subprocess**: A specialized runner managed via `mlxrunner.Runner` that handles model weights, caching, and execution loops [mlxrunner/runner.go:44-62]().
*   **Model Architectures Registry**: Registration of architectures including `gemma4`, `lfm3`, `qwen3_5`, and custom decision models via `mlxrunner/model/architectures` [mlxrunner/model/architectures/architectures.go:1-29]().
*   **Per-Tensor Blob Storage**: Content-addressable storage where individual tensors are stored and loaded as distinct blobs [create/pipeline.go:139-167]().
*   **Vision Preprocessing & Sizing**: Aspect-preserving dynamic target sizing, patch grid extraction, and soft-token budget allocation via `gemma4` image processors [mlxrunner/model/gemma4/process_image.go:26-156]().
*   **Streaming Progress Events**: Real-time telemetry emitted during execution phases via status callback functions [create/pipeline.go:35-36]().

Sources: [mlxrunner/runner.go:1-62](), [create/pipeline.go:29-167](), [mlxrunner/model/architectures/architectures.go:1-29]()

---

## System Architecture & Execution Pipeline

Image generation and multimodal inference rely on the `mlxrunner` package to manage memory residency, compute graphs, and tensor scopes [mlxrunner/runner.go:64-75](). Source models are inspected and imported through `create.Create` [create/pipeline.go:29-35](), which invokes `inferSafetensorsConfig` to derive configuration parameters, parsers, and renderer options [create/metadata.go:19-113]().

### Natural Language to Code Entity Mapping: Execution Pipeline

The following diagram bridges natural language concepts to their concrete implementations in the codebase during an execution run.

**Image Generation Execution Flow**
```mermaid
sequenceDiagram
    participant API as "APIHandler"
    participant Runner as "mlxrunner.Runner"
    participant Model as "model.Model"
    participant MLX as "mlx"

    API->>Runner: "Load(modelName)"
    Runner->>Model: "model.Open(modelName)"
    Runner->>MLX: "mlx.Scoped()"
    loop Forward Pass & Denoising
        Model->>MLX: "Forward(batch, caches)"
        MLX->>MLX: "mlx.Eval()"
    end
    MLX->>Runner: "Latents decoded to tensor arrays"
    Runner->>API: "CompletionResponse"
```
Sources: [mlxrunner/runner.go:64-160](), [mlxrunner/runner.go:183-200]()

---

## Per-Tensor Blob Storage and Model Import

Unlike traditional GGUF models that bundle all tensors into a single monolithic file, MLX-based models in Ollama utilize a **per-tensor blob format** managed by the content-addressable storage system via `create.Create` [create/pipeline.go:29-35](). 

### Natural Language to Code Entity Mapping: Blob Loading

**Per-Tensor Blob Loading Architecture**
```mermaid
classDiagram
    class Runner {
        +Load(modelName string) error
        +loadModel(modelName string) ([]*mlx.Array, error)
    }
    class Pipeline {
        +Create(ctx context.Context, modelName string, modelDir string, opts PipelineOptions, store BlobStore, writeManifest ManifestWriter, fn func(status string)) error
    }
    class BlobStore {
        +WriteBlob(r io.Reader, mediaType string, name string) (LayerInfo, error)
    }
    
    Runner --> Pipeline : "imports via"
    Pipeline --> BlobStore : "writes tensor blobs"
```

*   **Manifest Resolution**: The import pipeline reads source models into an inventory, parses configuration via `inferSafetensorsConfig`, and plans output blobs [create/pipeline.go:35-128](), [create/metadata.go:19-113]().
*   **Blob Extraction**: `WriteBlobs` fetches and serializes each tensor blob independently into storage [create/pipeline.go:139-142]().
*   **Memory Pinning**: Tensors are transformed and validated via specialized transformation passes before graph evaluation [create/pipeline.go:89-91]().

Sources: [create/metadata.go:19-108](), [create/pipeline.go:29-167]()

---

## Multimodal and Vision Processing Pipeline

For multimodal and image generation tasks, raw image payloads undergo geometry planning, scaling, and patch extraction before being fed into the transformer backbone. For instance, the `gemma4` multimodal integration implements `ProcessImage` and `visionTargetSize` to compute aspect-preserving patch grids under soft-token budgets [mlxrunner/model/gemma4/process_image.go:26-156]().

### Vision Preprocessing and Dynamic Sizing
*   **Target Sizing**: `visionTargetSize` floors dimensions to multiples of `patchSize * poolingKernel` under a specified token budget [mlxrunner/model/gemma4/process_image.go:26-60]().
*   **Dynamic Selection**: `dynamicVisionTargetSize` selects the smallest publisher-supported mode preserving source dimensions, or falls back to the largest mode [mlxrunner/model/gemma4/process_image.go:64-100]().
*   **Patchification**: `patchify` converts resized images into raster patches formatted for the vision tower embedder [mlxrunner/model/gemma4/process_image.go:158-161]().

Sources: [mlxrunner/model/gemma4/process_image.go:26-161]()

---

## API Integration & Streaming Progress

Image generation requests can be processed via native endpoints or translated through compatibility layers like `/v1/images/generations`.

### Request and Response Structure
Requests to endpoints map prompts, sizing, and sampling parameters into internal request structures [mlxrunner/runner.go:31-42](). Streaming outputs utilize server-sent events or complete completion writers.

*   **Progress Streaming**: During prefill and denoising stages, progress ticks are emitted with processed token or step counts via status reporting function callbacks [create/pipeline.go:35-36]().
*   **Memory Management**: Working sets are bounded via `configureWiredMemory()` and scoped executions to prevent OOM errors during high-resolution latents processing [mlxrunner/runner.go:73](), [mlxrunner/runner.go:202-229]().

Sources: [mlxrunner/runner.go:31-42](), [mlxrunner/runner.go:73](), [mlxrunner/runner.go:202-229](), [create/pipeline.go:29-36]()

---

# Page: Tokenizers

# Tokenizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-tokenizer.yaml](.github/workflows/test-tokenizer.yaml)
- [mlxrunner/model/phonon/normalize.go](mlxrunner/model/phonon/normalize.go)
- [mlxrunner/model/phonon/normalize_test.go](mlxrunner/model/phonon/normalize_test.go)
- [mlxrunner/model/phonon/rewrite.go](mlxrunner/model/phonon/rewrite.go)
- [mlxrunner/model/phonon/text.go](mlxrunner/model/phonon/text.go)
- [mlxrunner/model/phonon/text_test.go](mlxrunner/model/phonon/text_test.go)
- [mlxrunner/tokenizer/tokenizer.go](mlxrunner/tokenizer/tokenizer.go)
- [mlxrunner/tokenizer/tokenizer_added.go](mlxrunner/tokenizer/tokenizer_added.go)
- [mlxrunner/tokenizer/tokenizer_bpe.go](mlxrunner/tokenizer/tokenizer_bpe.go)
- [mlxrunner/tokenizer/tokenizer_bpe_spans_test.go](mlxrunner/tokenizer/tokenizer_bpe_spans_test.go)
- [mlxrunner/tokenizer/tokenizer_config_test.go](mlxrunner/tokenizer/tokenizer_config_test.go)
- [mlxrunner/tokenizer/tokenizer_correctness_test.go](mlxrunner/tokenizer/tokenizer_correctness_test.go)
- [mlxrunner/tokenizer/tokenizer_encode.go](mlxrunner/tokenizer/tokenizer_encode.go)
- [mlxrunner/tokenizer/tokenizer_load.go](mlxrunner/tokenizer/tokenizer_load.go)
- [mlxrunner/tokenizer/tokenizer_load_test.go](mlxrunner/tokenizer/tokenizer_load_test.go)
- [mlxrunner/tokenizer/tokenizer_normalization_test.go](mlxrunner/tokenizer/tokenizer_normalization_test.go)

</details>



## Purpose and Scope

This page documents the `mlxrunner/tokenizer` package within Ollama, which provides high-performance HuggingFace-compatible tokenization (supporting both Byte-Pair Encoding and SentencePiece algorithms) for the MLX runner on Apple Silicon. It covers vocabulary loading, companion configuration parsing, text normalization, added token matching via a byte trie, the parallelized encoding pipeline, the heap-accelerated BPE merge engine, and correctness testing suites.

Sources:
- [mlxrunner/tokenizer/tokenizer.go:1-16]()
- [mlxrunner/tokenizer/tokenizer_load.go:1-40]()

---

## Core Architecture and Data Structures

The tokenizer package is organized around a core `Tokenizer` structure that encapsulates algorithm-specific settings, pre-tokenizers, special token matchers, and vocabulary definitions.

Key types defined in `mlxrunner/tokenizer/tokenizer.go`:
- `TokenizerType`: Identifies whether the algorithm is `TokenizerBPE` (GPT-2 byte-level) or `TokenizerSentencePiece` (`▁` space handling) [mlxrunner/tokenizer/tokenizer.go:10-16]().
- `Vocabulary`: Holds token values, reverse maps (`Reverse`), merge rules (`Merges`), special token IDs (`BOS`, `EOS`, `PAD`), flags (`AddBOS`, `AddEOS`), and precomputed byte fallbacks (`byteTokens`) [mlxrunner/tokenizer/tokenizer.go:18-32]().
- `Tokenizer`: Manages the runtime state including `vocab`, `pretokenizer`, `specialTokens`, `specialTokenMatcher`, `normalizedTokenMatcher`, and normalization flags [mlxrunner/tokenizer/tokenizer.go:34-46]().

### Data Flow from Natural Language to Token IDs

Title: "Tokenizer Data Flow from Natural Language Space to Code Entity Space"

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["RawInputString"] --> B["SpecialTokenOrTextSegment"]
    end
    subgraph "CodeEntitySpace"
      B --> C["Tokenizer.Encode() [mlxrunner/tokenizer/tokenizer_encode.go:75-192]"]
      C --> D["addedTokenMatcher.split() [mlxrunner/tokenizer/tokenizer_added.go:29-66]"]
      D --> E["Tokenizer.normalize() [mlxrunner/tokenizer/tokenizer_encode.go:22-30]"]
      E --> F["Tokenizer.encodeChunkInto() [mlxrunner/tokenizer/tokenizer_encode.go:196-225]"]
      F --> G["Tokenizer.encodeBPEMerge() [mlxrunner/tokenizer/tokenizer_bpe.go:61-160]"]
      G --> H["Vocabulary [mlxrunner/tokenizer/tokenizer.go:18-32]"]
      H --> I["TokenIDsInt32"]
    end
```

Sources:
- [mlxrunner/tokenizer/tokenizer.go:10-46]()
- [mlxrunner/tokenizer/tokenizer_encode.go:22-30]()
- [mlxrunner/tokenizer/tokenizer_encode.go:75-192]()
- [mlxrunner/tokenizer/tokenizer_encode.go:196-225]()
- [mlxrunner/tokenizer/tokenizer_added.go:29-66]()
- [mlxrunner/tokenizer/tokenizer_bpe.go:61-160]()

---

## Vocabulary and Configuration Loading

Tokenizers are loaded either directly from `tokenizer.json` bytes using `LoadFromBytes` [mlxrunner/tokenizer/tokenizer_load.go:20-22]() or alongside companion configuration files using `LoadFromBytesWithConfig` [mlxrunner/tokenizer/tokenizer_load.go:24-40]().

The `TokenizerConfig` struct [mlxrunner/tokenizer/tokenizer_load.go:9-14]() aggregates JSON payloads from:
- `tokenizer_config.json`
- `generation_config.json`
- `special_tokens_map.json`
- `config.json`

During parsing (`loadFromTokenizerJSON` [mlxrunner/tokenizer/tokenizer_load.go:43-197]()), model definitions (`BPE` or `SentencePiece`) and merge structures (`[]string` or `[][]string`) are decoded into the `Vocabulary` struct. All entries in `added_tokens` are registered into `specialTokens` to ensure correct bypass behavior matching HuggingFace semantics [mlxrunner/tokenizer/tokenizer_load.go:129-141]().

Sources:
- [mlxrunner/tokenizer/tokenizer_load.go:1-205]()

---

## Normalization and Added Tokens

Text preprocessing involves NFC normalization, space replacement, and greedy longest-match splitting for special and added tokens.

- `addedTokenMatcher`: Implemented as a byte trie (`addedTokenMatcher` [mlxrunner/tokenizer/tokenizer_added.go:6-9]()) built at load time. The `split` method [mlxrunner/tokenizer/tokenizer_added.go:29-66]() scans the input and isolates special token spans, ensuring the longest match at the earliest position takes precedence without rescanning the remaining input.
- Normalization: `Tokenizer.normalize` [mlxrunner/tokenizer/tokenizer_encode.go:22-30]() applies Unicode NFC normalization (`norm.NFC.String`) [mlxrunner/tokenizer/tokenizer_encode.go:23-25]() and metaspace space substitution (`▁`) [mlxrunner/tokenizer/tokenizer_encode.go:26-28]() when configured.

### Text Processing Flow

Title: "Text Processing Pipeline from Natural Language to Chunks"

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      NL1["UserPromptString"] --> NL2["SubstringChunks"]
    end
    subgraph "CodeEntitySpace"
      NL2 --> CE1["addedTokenMatcher.split() [mlxrunner/tokenizer/tokenizer_added.go:29-66]"]
      CE1 --> CE2["Tokenizer.normalize() [mlxrunner/tokenizer/tokenizer_encode.go:22-30]"]
      CE2 --> CE3["norm.NFC.String()"]
      CE2 --> CE4["strings.ReplaceAll()"]
      CE3 --> CE5["bpeMergeNode [mlxrunner/tokenizer/tokenizer_bpe.go:5-10]"]
      CE4 --> CE5
    end
```

Sources:
- [mlxrunner/tokenizer/tokenizer_added.go:1-66]()
- [mlxrunner/tokenizer/tokenizer_encode.go:21-30]()
- [mlxrunner/tokenizer/tokenizer_bpe.go:5-10]()

---

## Encoding Pipeline and BPE Merge Engine

The `Tokenizer.Encode` method [mlxrunner/tokenizer/tokenizer_encode.go:75-192]() converts text segments into token sequences. For large inputs (`>= 4 KB`) with sufficient chunks, encoding distributes work across concurrent goroutines using worker pools [mlxrunner/tokenizer/tokenizer_encode.go:110-192]().

The core BPE merge algorithm resides in `Tokenizer.encodeBPEMerge` [mlxrunner/tokenizer/tokenizer_bpe.go:61-160]():
1. Decomposes text into linked-list nodes (`bpeMergeNode` [mlxrunner/tokenizer/tokenizer_bpe.go:5-10]()).
2. Evaluates adjacent symbol pairs and pushes valid candidates into a min-heap (`bpePairHeap` [mlxrunner/tokenizer/tokenizer_bpe.go:19-57]()) prioritized by rank and left-to-right position [mlxrunner/tokenizer/tokenizer_bpe.go:21-23]().
3. Iteratively pops the lowest-rank valid pair, updates contiguous spans, and re-checks neighboring pairs [mlxrunner/tokenizer/tokenizer_bpe.go:117-144]().
4. Falls back to byte-level tokenization (`appendByteFallback` [mlxrunner/tokenizer/tokenizer_bpe.go:162-181]()) if subwords cannot be resolved.

Sources:
- [mlxrunner/tokenizer/tokenizer_encode.go:75-225]()
- [mlxrunner/tokenizer/tokenizer_bpe.go:5-198]()

---

## Correctness and Testing Suite

The `mlxrunner/tokenizer` package includes comprehensive test suites ensuring zero regression across standard encodings, boundary conditions, and reference model outputs:
- `tokenizer_load_test.go`: Validates empty added tokens, metaspace input boundaries, and unsupported model rejection (e.g., WordPiece) [mlxrunner/tokenizer/tokenizer_load_test.go:1-129]().
- `tokenizer_correctness_test.go`: Tests roundtrip encode-decode parity, greedy longest special token splitting, and determinism across `GOMAXPROCS` variations [mlxrunner/tokenizer/tokenizer_correctness_test.go:1-130]().
- `tokenizer_normalization_test.go`: Isolates NFC normalization, added token casing, and metaspace replacement interactions [mlxrunner/tokenizer/tokenizer_normalization_test.go:1-156]().
- `tokenizer_bpe_spans_test.go`: Exercises heap growth, rank ordering, invalid UTF-8 handling, and byte fallback mapping [mlxrunner/tokenizer/tokenizer_bpe_spans_test.go:1-99]().
- CI Workflow: [.github/workflows/test-tokenizer.yaml]() enforces test execution without skips under race detection (`go test -race`) [/.github/workflows/test-tokenizer.yaml:1-41]().

Sources:
- [mlxrunner/tokenizer/tokenizer_load_test.go:1-129]()
- [mlxrunner/tokenizer/tokenizer_correctness_test.go:1-130]()
- [mlxrunner/tokenizer/tokenizer_normalization_test.go:1-156]()
- [mlxrunner/tokenizer/tokenizer_bpe_spans_test.go:1-99]()
- [.github/workflows/test-tokenizer.yaml:1-41]()

---

# Page: GPU and Hardware Support

# GPU and Hardware Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [discover/cuda_compat.go](discover/cuda_compat.go)
- [discover/cuda_compat_test.go](discover/cuda_compat_test.go)
- [discover/gpu.go](discover/gpu.go)
- [discover/gpu_darwin.go](discover/gpu_darwin.go)
- [discover/runner.go](discover/runner.go)
- [discover/runner_test.go](discover/runner_test.go)
- [discover/types.go](discover/types.go)
- [docs/docker.mdx](docs/docker.mdx)
- [docs/gpu.mdx](docs/gpu.mdx)
- [docs/import.mdx](docs/import.mdx)
- [docs/linux.mdx](docs/linux.mdx)
- [docs/modelfile.mdx](docs/modelfile.mdx)
- [docs/template.mdx](docs/template.mdx)
- [docs/troubleshooting.mdx](docs/troubleshooting.mdx)
- [docs/windows.mdx](docs/windows.mdx)
- [llm/server_wait_test.go](llm/server_wait_test.go)
- [llm/status.go](llm/status.go)
- [llm/status_test.go](llm/status_test.go)
- [ml/device.go](ml/device.go)
- [ml/device_test.go](ml/device_test.go)

</details>



Ollama provides comprehensive GPU acceleration support across NVIDIA, AMD, Apple, and Vulkan platforms. This page documents the hardware detection system, configuration options, memory management, and multi-GPU support. It serves as the primary high-level reference for understanding how Ollama discovers, configures, and utilizes GPU hardware.

**Related Child Pages:**
- [GPU Discovery and Backend Loading](#6.1) — Explores the `discover/` package: GPU enumeration, native probes, CUDA compat checks, Vulkan detection, `ml.DeviceID`, and backend library loading for Metal, CUDA, ROCm, and Vulkan.
- [Installation and Setup](#6.2) — Platform-specific installation instructions including automated installers (`install.sh`), GPU driver requirements, and verification steps.
- [Docker Deployment](#6.3) — Guide to running Ollama in Docker including the multi-stage Dockerfile backends, GPU passthrough, multi-arch images, and environment configuration.
- [Troubleshooting and Performance](#6.4) — Common issues, performance tuning, GPU utilization optimization, context length configuration, `envconfig` environment variables, benchmarking with `cmd/bench`, and debugging techniques.

## Supported Hardware Platforms

Ollama implements GPU acceleration through a dynamic backend system where specific libraries are loaded based on detected hardware. Each backend targets specific SDK versions and architectures.

### Platform Compatibility Matrix

| Platform | Library Key | Operating Systems | Minimum Requirements |
|----------|-------------|-------------------|----------------------|
| **NVIDIA CUDA** | `cuda_v11`, `cuda_v12`, `cuda_v13` | Linux, Windows | Compute Capability 5.0+, Driver 550+ [docs/gpu.mdx:6-7]() |
| **NVIDIA JetPack** | `cuda_jetpack5`, `cuda_jetpack6` | Linux ARM64 | JetPack 5 or 6 [discover/gpu.go:40-68]() |
| **AMD ROCm** | `rocm_v6`, `rocm_v7` | Linux, Windows | ROCm v7 / HIP7 capable driver [docs/windows.mdx:15]() |
| **Apple Metal** | Built-in | macOS | Apple Silicon (M1, M2, M3, M4) |
| **Vulkan** | `vulkan` | Linux, Windows | Vulkan-capable driver (RDNA2 fallback) |
| **CPU** | `cpu`, `cpu_avx`, `cpu_avx2` | All | AVX2 preferred for performance [docs/troubleshooting.mdx:46-59]() |

Ollama also handles specific integrated AMD targets such as `gfx1151` (Ryzen AI Max+) [discover/runner.go:31-34]().

For deep technical details on backend library loading, see [GPU Discovery and Backend Loading](#6.1). For platform installation and requirements, see [Installation and Setup](#6.2).

Sources: [discover/runner.go:31-34](), [discover/gpu.go:40-68](), [docs/gpu.mdx:5-36](), [docs/troubleshooting.mdx:46-59](), [docs/windows.mdx:11-16]()

## Hardware Detection Architecture

Ollama uses a multi-phase discovery process managed by the `discover` package to identify GPUs, validate driver compatibility, and deduplicate devices that might be reported by multiple backends.

Title: GPU Discovery and Initialization Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["\"User starts Ollama\""]
        Detect["\"System detects GPUs\""]
        Valid["\"Validate Drivers\""]
        Dedupe["\"Deduplicate Devices\""]
    end

    subgraph "Code Entity Space"
        Main["\"discover.GPUDevices\""]
        Boot["\"discover.cudaJetpack\""]
        Info["\"ml.DeviceInfo\""]
        DeviceID["\"ml.DeviceID\""]
        Compare["\"ml.DeviceInfo.Compare\""]
    end

    User --> Main
    Main --> Boot
    Boot --> Info
    Info --> DeviceID
    DeviceID --> Detect
    Detect --> Valid
    Valid --> Compare
    Compare --> Dedupe
```
Sources: [discover/runner.go:36-124](), [discover/gpu.go:40-68](), [ml/device.go:16-27](), [ml/device.go:180-204]()

**Discovery Phases:**
1. **Bootstrap Phase**: Ollama scans runner library directories (`ml.LibOllamaPath`) for files matching `*ggml-*` [discover/runner.go:48-54]() and runs discovery passes [discover/runner.go:75-124](). It inspects environment overrides and JetPack constraints [discover/runner.go:67-77]().
2. **Validation Phase**: For devices requiring verification (`NeedsInitValidation`), Ollama performs deeper checks and spawns initialization probes [discover/runner.go:140-179]().
3. **Deduplication**: Devices reported across multiple libraries are compared and filtered using `ml.DeviceInfo.Compare` to resolve overlaps (e.g. Vulkan vs CUDA/ROCm) [ml/device.go:180-226](). Device details are logged via `discover.LogDetails` [discover/types.go:19-46]().

For complete implementation details on enumeration logic and native probes, see [GPU Discovery and Backend Loading](#6.1).

Sources: [discover/runner.go:36-183](), [discover/gpu.go:40-68](), [ml/device.go:16-27](), [ml/device.go:180-226](), [discover/types.go:19-46]()

## Memory Management and Allocation

Ollama dynamically calculates how many model layers can fit into VRAM using structures defined in the `ml` package. This calculation accounts for model weights, KV cache, and compute graph overhead, while handling out-of-memory conditions using runtime error analysis.

### Memory Structures and OOM Handling

| Component | Description | Code Entity |
|-----------|-------------|-------------|
| **Device Info** | Memory capacity and free space tracking | `ml.DeviceInfo` [ml/device.go:28-82]() |
| **System Info** | Host RAM and swap tracking | `ml.SystemInfo` [discover/gpu.go:21-38]() |
| **Memory Sorting** | Free memory ordering for scheduling | `ml.ByFreeMemory` [ml/device.go:119-130]() |
| **Status Writer** | Subprocess error capture and OOM detection | `llm.StatusWriter` / `llm.IsOutOfMemory` [llm/status.go:10-16](), [llm/status.go:106-111]() |

### Allocation Strategy
The system evaluates available memory across discovered devices to determine placement. Devices are ordered via `ml.ByFreeMemory` to prioritize discrete or integrated GPUs [ml/device.go:119-130](). When execution encounters memory exhaustion, `llm.IsOutOfMemory` inspects subprocess stderr streams for substrings like `cudaMalloc failed` or `vk_error_out_of_device_memory` to trigger recovery or fallback paths [llm/status.go:85-111]().

For details on performance tuning, context configuration, and VRAM optimization, see [Troubleshooting and Performance](#6.4).

Sources: [ml/device.go:28-130](), [discover/gpu.go:21-38](), [llm/status.go:10-111]()

## Multi-GPU and Environment Configuration

Ollama supports multi-GPU setups and integrated GPU (iGPU) filtering. Users can control which devices are visible to Ollama using environment variables.

### Visibility Control

| Variable | Purpose |
|----------|---------|
| `CUDA_VISIBLE_DEVICES` | Limits visibility to specific NVIDIA GPU IDs or UUIDs [docs/gpu.mdx:42-46]() |
| `HIP_VISIBLE_DEVICES` | Limits visibility for ROCm/AMD devices |
| `GGML_VK_VISIBLE_DEVICES` | Limits visibility for Vulkan devices |
| `OLLAMA_LLM_LIBRARY` | Forces a specific backend (e.g., `cpu_avx2`) [docs/troubleshooting.mdx:54-59]() |

### Multi-GPU Logic
Ollama identifies devices uniquely using `ml.DeviceID` which pairs a backend library name with an identifier [ml/device.go:16-26](). Library paths are aggregated via `ml.LibraryPaths` and grouped using `ml.ByLibrary` [ml/device.go:132-170]().

Title: Multi-GPU Device Allocation Mapping
```mermaid
graph LR
    subgraph "Hardware Entities"
        GPU0["\"Device_0_ml.DeviceInfo\""]
        GPU1["\"Device_1_ml.DeviceInfo\""]
    end

    subgraph "Code Entity Space"
        ID["\"ml.DeviceID\""]
        LibPaths["\"ml.LibraryPaths\""]
        ByLib["\"ml.ByLibrary\""]
    end

    GPU0 --> ID
    GPU1 --> ID
    ID --> LibPaths
    LibPaths --> ByLib
```
Sources: [ml/device.go:16-151]()

For instructions on deploying in containerized environments with multi-GPU passthrough, see [Docker Deployment](#6.3). For setup instructions and automated installation scripts, see [Installation and Setup](#6.2).

Sources: [ml/device.go:16-151](), [docs/gpu.mdx:40-46](), [docs/troubleshooting.mdx:54-59]()

---

# Page: GPU Discovery and Backend Loading

# GPU Discovery and Backend Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [discover/gpu.go](discover/gpu.go)
- [discover/gpu_darwin.go](discover/gpu_darwin.go)
- [discover/llama_server.go](discover/llama_server.go)
- [discover/llama_server_test.go](discover/llama_server_test.go)
- [discover/native_probe_test.go](discover/native_probe_test.go)
- [discover/runner.go](discover/runner.go)
- [discover/runner_test.go](discover/runner_test.go)
- [discover/types.go](discover/types.go)
- [discover/vulkan.go](discover/vulkan.go)
- [llm/server_wait_test.go](llm/server_wait_test.go)
- [llm/status.go](llm/status.go)
- [llm/status_test.go](llm/status_test.go)
- [ml/device.go](ml/device.go)
- [ml/device_test.go](ml/device_test.go)

</details>



## Purpose and Scope

This page explains how Ollama discovers available GPU devices and initializes backend systems at runtime. It covers the `discover/` package implementation, including device enumeration, native probes, CUDA compatibility checks, Vulkan detection, `ml.DeviceID` representations, and backend library loading for Metal, CUDA, ROCm, and Vulkan.

Sources: [discover/runner.go:36-124](), [ml/device.go:16-26]()

## Overview

Ollama uses a multi-pass discovery mechanism implemented in `discover.GPUDevices` to identify and validate compute hardware [discover/runner.go:36](). The process involves scanning library directories, bootstrapping device enumeration via short-lived runner subprocesses, validating device initialization, and filtering incompatible or overlapping devices.

### Discovery Logic Flow

The following diagram maps the natural language discovery steps to the Code Entity Space responsible for execution.

**Natural Language to Code Entity Map: Discovery Pipeline**
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Start["Start GPU Discovery"]
        Scan["Scan Runner Libraries"]
        Pass1["1st Pass: Bootstrap Discovery"]
        Pass2["2nd Pass: Init Validation"]
        Filter["Filter Incompatible/Duplicates"]
        Final["Final Device List"]
        
        Start --> Scan
        Scan --> Pass1
        Pass1 --> Pass2
        Pass2 --> Filter
        Filter --> Final
    end
    
    subgraph "Code_Entity_Space"
        GPUDevices["discover.GPUDevices()"]
        Bootstrap["discover.bootstrapDevicesWithMetalRetry()"]
        FilterOverlap["discover.filterOverlapByLibrary()"]
        AddInit["ml.DeviceInfo.AddInitValidation()"]
        
        GPUDevices --- Pass1
        GPUDevices --- Pass2
        Bootstrap --- Pass1
        AddInit --- Pass2
        FilterOverlap --- Filter
    end
```

Sources: [discover/runner.go:36-124](), [discover/runner.go:128-180]()

## GPU Discovery Process

### Library Scanning and Bootstrapping

Discovery begins in `discover.GPUDevices` [discover/runner.go:36](). The system locates dynamic runner libraries (matching `*ggml-*`) inside `ml.LibOllamaPath` using `filepath.Glob` [discover/runner.go:48-54](). 

During the bootstrap pass, Ollama evaluates user overrides (such as `envconfig.LLMLibrary()`), checks for Jetpack installations via `cudaJetpack()`, and executes `bootstrapDevicesWithMetalRetry` across the discovered library directories [discover/runner.go:67-124]().

Sources: [discover/runner.go:36-124]()

### Device Validation and Filtering

A second validation pass deeper-initializes discovered devices in parallel to weed out hardware or drivers unsupported by a specific runner variant [discover/runner.go:128-180]().

1. **Init Validation**: Devices requiring validation call `AddInitValidation` with environment variables (e.g., `CUDA_VISIBLE_DEVICES`) obtained via `ml.GetDevicesEnv` [discover/runner.go:157-158]().
2. **Overlap Filtering**: When multiple library versions detect the same physical GPU, `filterOverlapByLibrary` resolves duplicates, preferring libraries with broader feature coverage [discover/runner.go:183]().
3. **Integrated GPU Filtering**: `filterIntegratedGPUs` filters out integrated GPUs by default unless allowlisted (e.g., AMD ROCm `gfx1151` targets) or explicitly enabled via `OLLAMA_IGPU_ENABLE` [discover/runner.go:126](), [discover/runner.go:31-34]().
4. **CUDA Driver Compatibility**: `filterOldCUDADriver` ensures the active NVIDIA driver satisfies the runtime requirements of the loaded CUDA runner version [discover/runner.go:119-121]().
5. **Detailed Logging**: Discovered devices are sorted by free memory and logged using `discover.LogDetails` [discover/types.go:19-46](), falling back to CPU memory metrics if no accelerators are found [discover/types.go:47-63]().

Sources: [discover/runner.go:119-180](), [discover/types.go:19-63]()

### Platform-Specific Logic

| Platform | Discovery Implementation Details |
| :--- | :--- |
| **Windows** | Extends bootstrap timeouts to 90 seconds to accommodate sequential antivirus DLL scanning [discover/runner.go:90-97](). Vulkan fallback handles device restrictions and refines device characteristics via `refineWindowsVulkanDevices` [discover/vulkan.go:58-88](). |
| **NVIDIA (CUDA)** | Inspects `JETSON_JETPACK` environment variables or `/etc/nv_tegra_release` to detect Tegra/Jetson boards [discover/gpu.go:40-68](). Extracts compute capability using `cudaCCRegex` [discover/llama_server.go:185-187](). |
| **Vulkan** | Governed by `envconfig.EnableVulkan(true)` [discover/runner.go:108-110](). Parses Unified Memory Architecture (UMA) metadata from `llama-server` startup logs [discover/vulkan.go:21-40](). |
| **Apple (Metal)** | Enforces a minimum memory requirement of 512 MiB via `metalMinimumMemory` [discover/gpu_darwin.go:14-16](). Queries physical memory via CGO bindings to `getPhysicalMemory()` [discover/gpu_darwin.go:18-24](). |

Sources: [discover/runner.go:90-110](), [discover/gpu.go:40-68](), [discover/gpu_darwin.go:14-24](), [discover/llama_server.go:185-187](), [discover/vulkan.go:21-88]()

## Device Identification and Memory Structures

The `ml` package defines core types for representing hardware identifiers and memory spaces across backends [ml/device.go:16-82]().

### Key Code Entities

- **`ml.DeviceID`**: Contains a unique string `ID` (unique per backend library) and the `Library` backend name [ml/device.go:16-26]().
- **`ml.DeviceInfo`**: Extends `DeviceID` with metadata such as `Name`, `Description`, `TotalMemory`, `FreeMemory`, compute capability (`ComputeMajor`, `ComputeMinor`), driver versions, and `LibraryPath` [ml/device.go:28-82]().
- **`ml.SystemInfo`**: Captures host memory and swap metrics (`TotalMemory`, `FreeMemory`, `FreeSwap`) [ml/device.go:84-93]().

**Natural Language to Code Entity Map: Device Identification and Memory Hierarchy**
```mermaid
classDiagram
    class DeviceID {
        +string ID
        +string Library
    }
    class DeviceInfo {
        +string Name
        +string Description
        +uint64 TotalMemory
        +uint64 FreeMemory
        +string GFXTarget
        +bool Integrated
        +string[] LibraryPath
        +Compute() string
        +Driver() string
    }
    class SystemInfo {
        +uint64 TotalMemory
        +uint64 FreeMemory
        +uint64 FreeSwap
    }
    DeviceInfo --|> DeviceID
    
    class ml_Package {
        <<Code Namespace>>
        +DeviceID ml.DeviceID
        +DeviceInfo ml.DeviceInfo
        +SystemInfo ml.SystemInfo
    }
```

Sources: [ml/device.go:16-93]()

## Runner Initialization and Subprocess Probing

Ollama invokes `llama-server` as a short-lived subprocess during discovery to query hardware capabilities without loading a model [discover/llama_server.go:27-42]().

### Subprocess Execution Flow

1. **Process Launch**: `llamaServerDiscoverDevices` spawns `llama-server` on a random port (`49152 + time.Now().UnixNano()%16383`) with `--offline`, `--no-webui`, and `--verbose` flags [discover/llama_server.go:42-65]().
2. **Stderr Streaming**: A `bufio.Scanner` reads `stderr` to capture device descriptions and the `system_info:` block (including CUDA `ARCHS` flags) [discover/llama_server.go:89-105](), [discover/llama_server.go:190-194]().
3. **Device List Parsing**: The process queries `--list-devices` to extract free memory stats using `deviceLineRegex` [discover/llama_server.go:141-146](), [discover/llama_server.go:178-180]().
4. **Native Integration**: `parseLlamaServerDevicesWithNative` merges subprocess output with native probe findings (PCI IDs, GFX targets) [discover/llama_server.go:157-164]().

Sources: [discover/llama_server.go:27-165]()

## Backend Library Loading and Configuration

Ollama packages multiple compiled variants of backend libraries (e.g., CUDA v12/v13, ROCm, Metal, CPU) inside runner directory layouts. During bootstrap discovery, `discover.GPUDevices` dynamically inspects `ml.LibOllamaPath` to discover available library directories [discover/runner.go:48-54](). 

Based on hardware capability flags (such as compute capability, ROCm `GFXTarget`, or Vulkan UMA attributes), the loader selects the optimal backend library variant for execution.

Sources: [discover/runner.go:36-124](), [ml/device.go:16-82]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/test-llamacpp-update.yaml](.github/workflows/test-llamacpp-update.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [Dockerfile](Dockerfile)
- [app/ollama.iss](app/ollama.iss)
- [cmake/local.cmake](cmake/local.cmake)
- [cmd/start_darwin.go](cmd/start_darwin.go)
- [cmd/start_windows.go](cmd/start_windows.go)
- [discover/cuda_compat.go](discover/cuda_compat.go)
- [discover/cuda_compat_test.go](discover/cuda_compat_test.go)
- [docs/docker.mdx](docs/docker.mdx)
- [docs/gpu.mdx](docs/gpu.mdx)
- [docs/import.mdx](docs/import.mdx)
- [docs/linux.mdx](docs/linux.mdx)
- [docs/modelfile.mdx](docs/modelfile.mdx)
- [docs/template.mdx](docs/template.mdx)
- [docs/troubleshooting.mdx](docs/troubleshooting.mdx)
- [docs/windows.mdx](docs/windows.mdx)
- [scripts/build_darwin.sh](scripts/build_darwin.sh)
- [scripts/build_linux.sh](scripts/build_linux.sh)
- [scripts/build_windows.ps1](scripts/build_windows.ps1)
- [scripts/env.sh](scripts/env.sh)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)

</details>



This page covers installing Ollama on your system from pre-built binaries and configuring it for first use. This includes platform-specific installation procedures, automated installers (`scripts/install.sh`, `scripts/install.ps1`), GPU driver requirements, packaging workflows, and verification steps. For building from source, see [Building from Source](9.1). For Docker deployment, see [Docker Deployment](6.3). For GPU backend selection and loading mechanisms, see [GPU Discovery and Backend Loading](6.1).

## Installation Methods Overview

Ollama provides platform-specific installers that bundle the complete runtime including the server binary, machine learning backends, and hardware acceleration libraries.

Title: "Installation Components and Code Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        macOSInstall["macOS Installer Package"]
        WindowsInstall["Windows Executable Installer"]
        LinuxInstall["Linux Automated Shell Script"]
    end
    
    subgraph "CodeEntitySpace"
        DarwinScript["scripts/install.sh (Darwin)"]
        WinIss["app/ollama.iss"]
        WinPs1["scripts/install.ps1"]
        LinuxScript["scripts/install.sh (Linux)"]
        AppPath["/Applications/Ollama.app"]
        LocalAppData["%LOCALAPPDATA%\\Programs\\Ollama"]
        UsrBin["/usr/local/bin/ollama"]
        SystemdSvc["configure_systemd()"]
    end
    
    macOSInstall --> DarwinScript
    DarwinScript --> AppPath
    AppPath --> UsrBin
    
    WindowsInstall --> WinIss
    WindowsInstall --> WinPs1
    WinPs1 --> LocalAppData
    
    LinuxInstall --> LinuxScript
    LinuxScript --> SystemdSvc
    SystemdSvc --> UsrBin
```
Sources: [scripts/install.sh:48-93](), [scripts/install.ps1:1-129](), [app/ollama.iss:32-37](), [scripts/install.sh:197-248]()

## macOS Installation and Packaging

### Installation Procedure

macOS uses a standard zip archive containing the application bundle (`Ollama.app`), which embeds the Metal acceleration backend for Apple Silicon and Intel Macs.

The automated install shell script `scripts/install.sh` handles macOS deployment through the following sequence:
1. Validates that required shell utilities (`curl`, `unzip`) are present in the environment [scripts/install.sh:56-64]().
2. Downloads the zip archive from `https://ollama.com/download/Ollama-darwin.zip` into a temporary directory [scripts/install.sh:66-81]().
3. Terminates any active background `Ollama` process using `pkill -x Ollama` and purges existing installations from `/Applications/Ollama.app` [scripts/install.sh:68-77]().
4. Extracts the archive and moves `Ollama.app` into `/Applications/` [scripts/install.sh:83-85]().
5. Creates or updates the symbolic link at `/usr/local/bin/ollama` pointing directly to the inner binary `/Applications/Ollama.app/Contents/Resources/ollama` [scripts/install.sh:87-92]().
6. Launches the application bundle via `open -a Ollama --args hidden` unless `OLLAMA_NO_START` is specified [scripts/install.sh:94-97]().

### Packaging from Source (`scripts/build_darwin.sh`)
When building for macOS from source, `scripts/build_darwin.sh` compiles universal binaries (`x86_64` and `arm64`) using `lipo` and stages the MLX Metal runner backends (`metal_v3`, `metal_v4`) into the runtime payload [scripts/build_darwin.sh:30-154]().

Sources: [scripts/install.sh:56-101](), [scripts/build_darwin.sh:30-154]()

## Windows Installation and Inno Setup

### Installation Methods

Windows installations are orchestrated via PowerShell helper scripts (`scripts/install.ps1`) or the Inno Setup declarative installer script (`app/ollama.iss`).

#### PowerShell Automated Install
The `scripts/install.ps1` script handles downloading binaries, checking code signatures, and updating user PATH variables, supporting custom versions via the `OLLAMA_VERSION` environment variable.

#### Executable Installer (`app/ollama.iss`)
The Inno Setup configuration defines packaging behavior for Windows:
1. **Extraction Path**: Unpacks binaries into `{localappdata}\Programs\Ollama` (`%LOCALAPPDATA%\Programs\Ollama`) [app/ollama.iss:34]().
2. **Environment Registration**: Automatically registers the installation directory to the user's `PATH` registry hive (`HKCU\Environment`) [app/ollama.iss:157-160]().
3. **Process Termination**: Pre-install hooks utilize `TaskKill` to shut down running instances of `ollama.exe`, `ollama app.exe`, and `llama-server.exe` prior to file replacement [app/ollama.iss:93-94](), [app/ollama.iss:128-130]().

To customize the install location instead of the default directory, start the installer with the following flag [docs/windows.mdx:33-37]():
```powershell
OllamaSetup.exe /DIR="d:\some\location"
```

Sources: [app/ollama.iss:32-164](), [scripts/install.ps1:1-129](), [docs/windows.mdx:33-37]()

## Linux Automated and Manual Installation

### Automated Installation Script (`scripts/install.sh`)

The Linux branch of `scripts/install.sh` checks for system architecture, inspects WSL2 environments, resolves superuser privileges, downloads precompiled tarballs, and provisions `systemd` services.

Title: "Linux Installation Execution Flow"
```mermaid
graph TD
    subgraph "Execution Pipeline"
        Main["main()"]
        CheckEnv["require() [curl, awk, grep, sed, tee]"]
        DetectOS["uname -s / uname -m"]
        DetectWSL["WSL2 Check"]
        DownloadExt["download_and_extract()"]
        SystemdCfg["configure_systemd()"]
    end
    
    subgraph "Target Artifacts"
        ZstPkg["ollama-linux-${ARCH}.tar.zst"]
        JetpackPkg["ollama-linux-${ARCH}-jetpack[5|6]"]
        ServiceUnit["ollama.service"]
    end

    Main --> CheckEnv
    CheckEnv --> DetectOS
    DetectOS --> DetectWSL
    DetectWSL --> DownloadExt
    DownloadExt --> ZstPkg
    DownloadExt --> JetpackPkg
    DownloadExt --> SystemdCfg
    SystemdCfg --> ServiceUnit
```
Sources: [scripts/install.sh:7-193](), [scripts/install.sh:197-248]()

### Manual Linux Installation
Users can manually unpack compressed runtime archives (`.tar.zst` or `.tgz` fallback) using `tar` and `zstd`. The `download_and_extract()` function checks for `zstd` availability before extracting high-performance archives [scripts/install.sh:138-165](). For automated container builds, `scripts/build_linux.sh` orchestrates multi-architecture builds via Docker buildx [scripts/build_linux.sh:35-42]().

Sources: [scripts/install.sh:138-165](), [scripts/build_linux.sh:35-42](), [docs/linux.mdx:13-38]()

## GPU Driver Requirements and Hardware Support

Ollama relies on native dynamic libraries compiled for specific hardware accelerator toolchains.

Title: "GPU Hardware and Backend Mapping"
```mermaid
graph LR
    subgraph "HardwareTargets"
        NvidiaGPU["NVIDIA GPU"]
        AmdGPU["AMD GPU"]
        AppleSilicon["Apple Silicon"]
        VulkanGPU["Vulkan Device"]
    end

    subgraph "CodeEntitySpace"
        CudaPlugin["libggml-cuda.so (cuda_v12 / cuda_v13)"]
        RocmPlugin["libggml-hip.so (rocm_v7_2)"]
        MlxPlugin["libmlx.dylib (metal_v3 / metal_v4)"]
        VulkanPlugin["libggml-vulkan.so"]
    end

    NvidiaGPU --> CudaPlugin
    AmdGPU --> RocmPlugin
    AppleSilicon --> MlxPlugin
    VulkanGPU --> VulkanPlugin
```
Sources: [/.github/workflows/release.yaml:107-162](), [Dockerfile:49-75]()

### NVIDIA CUDA
* **Requirements**: Compute capability 5.0+, driver version 550+ (driver version 570+ required for compute capability 5.0 through 6.2) [docs/gpu.mdx:5-7]().
* **Build Integration**: The `windows-depends` job in `.github/workflows/release.yaml` and the `Dockerfile` stages (`cuda-12-deps`, `cuda-13-deps`) compile against toolkits containing `cudart`, `nvcc`, `cublas`, and `nvptxcompiler` [/.github/workflows/release.yaml:107-145](), [Dockerfile:48-58]().

### AMD ROCm / HIP
* **Requirements**: ROCm v7 driver stack on both Linux and Windows [docs/gpu.mdx:65](), [docs/gpu.mdx:79]().
* **Build Integration**: Defined via `rocm-7-deps` in the `Dockerfile` and tested through the `ROCm` preset in `.github/workflows/test.yaml` [Dockerfile:59-60](), [/.github/workflows/test.yaml:100-106]().

### NVIDIA JetPack (ARM64)
* **Requirements**: JetPack 5 (`R35`) or JetPack 6 (`R36`) on NVIDIA Jetson platforms, detected via `/etc/nv_tegra_release` [scripts/install.sh:187-193]().
* **Docker Support**: Built using `nvcr.io/nvidia/l4t-jetpack` base images [Dockerfile:162]().

### Vulkan
* **Requirements**: Vulkan SDK 1.4+ compatible driver and loader libraries [docs/gpu.mdx:80-85]().
* **Build Integration**: Configured via `vulkan-deps` stage in the `Dockerfile` [Dockerfile:62-75]().

Sources: [docs/gpu.mdx:5-90](), [scripts/install.sh:179-193](), [Dockerfile:48-75](), [/.github/workflows/release.yaml:107-162](), [/.github/workflows/test.yaml:94-114]()

## Verification, Server Configuration, and Logs

### Verification Steps
1. **CLI Version**: Run `ollama -v` to check binary accessibility in `PATH` [docs/linux.mdx:36]().
2. **API Endpoint**: Confirm the HTTP server binds to `127.0.0.1:11434` [scripts/install.sh:196]().
3. **Model VRAM Allocation**: Run `ollama ps` to verify active model layers loaded on the GPU.

### Configuration via Environment Variables
* `OLLAMA_HOST`: Changes the network interface bind address (default `127.0.0.1:11434`).
* `OLLAMA_MODELS`: Overrides the default model storage directory path [docs/windows.mdx:41]().
* `OLLAMA_DEBUG`: Enables verbose debug log output [docs/linux.mdx:135]().
* `OLLAMA_NO_CLOUD`: Disables Ollama cloud capabilities and web search.

### Log Locations
* **macOS**: `~/.ollama/logs/server.log` [docs/troubleshooting.mdx:9]()
* **Linux**: `journalctl -u ollama` [docs/troubleshooting.mdx:12-15]()
* **Windows**: `%LOCALAPPDATA%\Ollama\server.log` [docs/troubleshooting.mdx:30]()

Sources: [docs/troubleshooting.mdx:6-33](), [scripts/install.sh:196](), [docs/windows.mdx:41]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/latest.yaml](.github/workflows/latest.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/test-llamacpp-update.yaml](.github/workflows/test-llamacpp-update.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [app/ollama.iss](app/ollama.iss)
- [cmake/local.cmake](cmake/local.cmake)
- [docs/development.md](docs/development.md)
- [llama/server/CMakePresets.json](llama/server/CMakePresets.json)
- [scripts/build_darwin.sh](scripts/build_darwin.sh)
- [scripts/build_docker.sh](scripts/build_docker.sh)
- [scripts/build_linux.sh](scripts/build_linux.sh)
- [scripts/build_windows.ps1](scripts/build_windows.ps1)
- [scripts/env.sh](scripts/env.sh)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/push_docker.sh](scripts/push_docker.sh)
- [scripts/tag_latest.sh](scripts/tag_latest.sh)

</details>



This page documents the containerized deployment of Ollama using Docker. It covers the official multi-stage Docker images available on Docker Hub (`ollama/ollama`), their acceleration variants (NVIDIA CUDA, AMD ROCm, Vulkan, and CPU), hardware GPU passthrough configuration, multi-architecture image compilation, environment configuration, and volume data flow. For information about compiling binaries directly from source, see [Building from Source](). For native bare-metal installations, see [Installation and Setup]().

Sources: [README.md:37-40](), [docs/development.md:158-168]()

## Docker Image Variants

Ollama provides multiple Docker image variants to support different GPU acceleration backends. All images are available at `ollama/ollama` on Docker Hub and are built for both `linux/amd64` and `linux/arm64` architectures [Dockerfile:3-169]().

| Image Tag | GPU Support | Description |
|-----------|-------------|-------------|
| `ollama/ollama:latest` | NVIDIA CUDA, CPU | Default image containing CUDA toolkits and CPU backends [Dockerfile:48-57]() |
| `ollama/ollama:rocm` | AMD ROCm, CPU | Image with ROCm backend for AMD GPUs [Dockerfile:58-60](), [Dockerfile:132-147]() |
| `ollama/ollama:vulkan` | Vulkan, CPU | Image with Vulkan backend for cross-platform GPU support [Dockerfile:61-74](), [Dockerfile:148-161]() |

The default image includes CUDA support and CPU fallback via GCC toolsets [Dockerfile:18-21](), [Dockerfile:48-57](). On ARM64 platforms (such as NVIDIA Jetson), the build process incorporates JetPack-specific L4T base images [Dockerfile:162-169]().

Sources: [Dockerfile:3-169]()

## Multi-Stage Build Architecture

The Ollama Docker images are constructed using a multi-stage build process that compiles GPU-specific acceleration libraries separately using CMake presets [Dockerfile:83-161](), then assembles them into final runtime images.

### Architecture to Code Entity Mapping
The following diagram illustrates how Docker build stages map to specific `CMake` presets and backend implementations in the source tree.

Title: Docker Build Stages and CMake Preset Mapping
```mermaid
graph TB
    subgraph "CodeEntitySpace"
        llama_server["llama/server/CMakeLists.txt"]
        cmake_root["CMakeLists.txt"]
        dockerfile_src["Dockerfile"]
    end

    subgraph "DockerBuildStages"
        stage_cpu["Stage:llama-server-cpu"]
        stage_c12["Stage:llama-server-cuda_v12"]
        stage_c13["Stage:llama-server-cuda_v13"]
        stage_rocm["Stage:llama-server-rocm_v7_2"]
        stage_vulkan["Stage:llama-server-vulkan"]
    end

    subgraph "CMakePresets"
        preset_cpu["Preset:cpu"]
        preset_c12["Preset:llama_cuda_v12_linux"]
        preset_c13["Preset:llama_cuda_v13_linux"]
        preset_rocm["Preset:rocm_v7_2_linux"]
        preset_vulkan["Preset:vulkan"]
    end

    dockerfile_src --> stage_cpu
    dockerfile_src --> stage_c12
    dockerfile_src --> stage_c13
    dockerfile_src --> stage_rocm
    dockerfile_src --> stage_vulkan

    stage_cpu --> preset_cpu
    stage_c12 --> preset_c12
    stage_c13 --> preset_c13
    stage_rocm --> preset_rocm
    stage_vulkan --> preset_vulkan

    preset_cpu --> llama_server
    preset_c12 --> llama_server
    preset_c13 --> llama_server
    preset_rocm --> llama_server
    preset_vulkan --> llama_server
```
Sources: [Dockerfile:83-161](), [CMakeLists.txt:1-70]()

### Build Pipeline Flow
The build pipeline utilizes `ccache` mounts for compilation acceleration and handles architecture-specific logic for JetPack (ARM64) and standard x86 backends [Dockerfile:89](), [Dockerfile:165]().

Title: Docker Image Assembly Flow
```mermaid
graph TD
    base_amd["base-amd64(rocm/dev-almalinux-8)"]
    base_arm["base-arm64(almalinux:8)"]
    
    subgraph "ParallelBackendBuilds"
        s_cpu["llama-server-cpu"]
        s_c12["llama-server-cuda_v12"]
        s_c13["llama-server-cuda_v13"]
        s_rocm["llama-server-rocm_v7_2"]
        s_vulkan["llama-server-vulkan"]
        s_jp6["jetpack-6(NVIDIA-L4T)"]
    end

    subgraph "FinalAssembly"
        almalinux["almalinux:8"]
        lib_ollama["/lib/ollama/"]
    end

    base_amd --> s_cpu
    base_amd --> s_c12
    base_amd --> s_c13
    base_amd --> s_rocm
    base_amd --> s_vulkan
    
    base_arm --> s_cpu
    base_arm --> s_jp6
    
    s_cpu & s_c12 & s_c13 & s_rocm & s_vulkan & s_jp6 --> lib_ollama
    almalinux --> lib_ollama
```
Sources: [Dockerfile:17-169]()

## Running Ollama in Docker

### NVIDIA GPU Support
To run with NVIDIA GPUs, the host must have the NVIDIA Container Toolkit installed. Use the `--gpus` flag to passthrough hardware resources.

```bash
docker run -d --gpus=all -v ollama:/root/.ollama -p 11434:11434 --name ollama ollama/ollama
```

Sources: [README.md:37-40](), [Dockerfile:48-57]()

### AMD GPU Support (ROCm)
AMD support requires the `rocm` image variant and specific device mappings for the Kernel Fusion Driver (`/dev/kfd`) and Direct Rendering Infrastructure (`/dev/dri`).

```bash
docker run -d \
  --device=/dev/kfd \
  --device=/dev/dri \
  -v ollama:/root/.ollama \
  -p 11434:11434 \
  --name ollama \
  ollama/ollama:rocm
```

Sources: [Dockerfile:58-60](), [Dockerfile:132-147]()

## Environment Configuration

Ollama's behavior in Docker is primarily controlled via standard runtime environment variables.

| Variable | Description | Default |
|----------|-------------|---------|
| `OLLAMA_HOST` | The host and port the server binds to | `0.0.0.0:11434` |
| `OLLAMA_MODELS` | Path to store model manifests and blobs | `/root/.ollama/models` |
| `OLLAMA_KEEP_ALIVE` | Duration to keep models loaded in memory | `5m` |
| `OLLAMA_DEBUG` | Set to `1` to enable verbose server logging | `0` |
| `HTTPS_PROXY` | Proxy for outbound HTTPS requests (model pulls) | (unset) |
| `OLLAMA_NO_CLOUD` | Disable Ollama cloud features | `0` |

Sources: [docs/development.md:1-187]()

## Volume Management and Data Flow

Ollama utilizes a content-addressable storage layout for models. In Docker deployments, persisting the `/root/.ollama` path via a named volume ensures that downloaded models and blobs are retained across container lifecycles.

Title: Container Volume Storage Layout and Data Flow
```mermaid
graph LR
    subgraph "HostFilesystem"
        host_vol["NamedVolume:/var/lib/docker/volumes/ollama"]
    end

    subgraph "ContainerFilesystem"
        container_root["/root/.ollama/"]
        manifests_pkg["models/manifests/"]
        blobs_pkg["models/blobs/"]
    end

    subgraph "CodeExecution"
        server_engine["ollama/server"]
    end

    host_vol <--> container_root
    container_root --> manifests_pkg
    container_root --> blobs_pkg
    server_engine --> manifests_pkg
    server_engine --> blobs_pkg
```

When a pull request is processed by the server, layers are stored into the `blobs` directory, and versioned manifests are written to `manifests`.

Sources: [Dockerfile:37-40]()

## Building Custom Images

Developers can build specific variants of Ollama using build arguments defined in the `Dockerfile`.

### Build Arguments
- `FLAVOR`: Sets the target flavor or architecture [Dockerfile:3]().
- `ROCMVERSION`: Specifies the ROCm release version (default `7.2.1`) [Dockerfile:5]().
- `CUDA12VERSION`: Specifies the CUDA 12 version (default `12.8`) [Dockerfile:50]().
- `CUDA13VERSION`: Specifies the CUDA 13 version (default `13.0`) [Dockerfile:55]().
- `CMAKEVERSION`: Specifies the CMake version (default `3.31.2`) [Dockerfile:7]().

### Custom Build Example
To build a custom ROCm-enabled image locally:
```bash
docker build --build-arg FLAVOR=rocm -t ollama-rocm .
```

To build a CPU-only server target:
```bash
docker build --target llama-server-cpu -t ollama-cpu .
```

Sources: [Dockerfile:1-169](), [docs/development.md:158-168]()

---

# Page: Troubleshooting and Performance

# Troubleshooting and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bench/README.md](cmd/bench/README.md)
- [cmd/bench/bench.go](cmd/bench/bench.go)
- [cmd/bench/bench_test.go](cmd/bench/bench_test.go)
- [cmd/bench/decision.go](cmd/bench/decision.go)
- [cmd/bench/decision_test.go](cmd/bench/decision_test.go)
- [cmd/bench/prompts/HumanEval.jsonl](cmd/bench/prompts/HumanEval.jsonl)
- [cmd/bench/prompts/LICENSE](cmd/bench/prompts/LICENSE)
- [discover/cuda_compat.go](discover/cuda_compat.go)
- [discover/cuda_compat_test.go](discover/cuda_compat_test.go)
- [docs/docker.mdx](docs/docker.mdx)
- [docs/gpu.mdx](docs/gpu.mdx)
- [docs/import.mdx](docs/import.mdx)
- [docs/linux.mdx](docs/linux.mdx)
- [docs/modelfile.mdx](docs/modelfile.mdx)
- [docs/template.mdx](docs/template.mdx)
- [docs/troubleshooting.mdx](docs/troubleshooting.mdx)
- [docs/windows.mdx](docs/windows.mdx)
- [envconfig/config.go](envconfig/config.go)
- [envconfig/config_test.go](envconfig/config_test.go)
- [integration/reg_create_test.go](integration/reg_create_test.go)
- [integration/reg_groups_test.go](integration/reg_groups_test.go)
- [integration/reg_release_test.go](integration/reg_release_test.go)
- [integration/reg_required_test.go](integration/reg_required_test.go)
- [integration/systemone_test.go](integration/systemone_test.go)
- [internal/decisiontest/corpus.go](internal/decisiontest/corpus.go)
- [internal/decisiontest/corpus_test.go](internal/decisiontest/corpus_test.go)
- [internal/decisiontest/response.go](internal/decisiontest/response.go)
- [internal/decisiontest/response_test.go](internal/decisiontest/response_test.go)
- [llm/server.go](llm/server.go)
- [server/routes_generate_test.go](server/routes_generate_test.go)
- [server/sched.go](server/sched.go)
- [server/sched_test.go](server/sched_test.go)

</details>



This page provides diagnostic procedures for common Ollama issues, performance optimization guidance, GPU utilization strategies, context length tuning, environment configuration variables, benchmarking tools, and debugging techniques.

## Scope

- Runtime error diagnosis and resolution
- GPU detection, initialization, and driver requirements
- Memory allocation issues, VRAM placement, and context length limits
- Request scheduling, queue management, and OOM recovery
- Environment variables (`envconfig` subsystem) for performance tuning
- Benchmarking inference performance using `cmd/bench`
- Debugging techniques, log analysis, and filtered environment logging

---

## GPU Detection and Initialization

### GPU Discovery Process

GPU detection occurs during server initialization. The `Scheduler` invokes `discover.GPUDevices` to discover available hardware [server/sched.go:131-131](). The scheduler configures a default limit of `defaultModelsPerGPU = 3` to prevent thread/process contention and scheduling stalls on high-capacity GPUs [server/sched.go:118-118]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User starts Ollama service"]
        Env["Environment discovery options"]
    end

    subgraph "Code Entity Space"
        InitScheduler["server.InitScheduler"]
        GPUDevices["discover.GPUDevices"]
        GetSystemInfo["discover.GetSystemInfo"]
        NewLlamaServer["llm.NewLlamaServer"]
        NewLlamaServerRunner["llm.NewLlamaServerRunner"]
    end

    User --> InitScheduler
    InitScheduler -->|invokes| GPUDevices
    InitScheduler -->|invokes| GetSystemInfo
    Env --> NewLlamaServer
    NewLlamaServer -->|calls| NewLlamaServerRunner
```
*Figure 1: GPU Discovery and Server Initialization Data Flow.*

Sources: [server/sched.go:122-137](), [llm/server.go:105-119]()

### Common GPU Detection Problems and Solutions

#### Problem: GPU Not Detected / Fallback to CPU
- **Symptoms:** Logs indicate fallback to CPU execution; `ollama ps` reports running 100% on CPU.
- **Resolution:**
  - Verify NVIDIA compute capability (5.0+) and driver versions (550+ required; older compute targets 1.0-6.2 may require driver 570+ when JIT-compiling PTX) [docs/gpu.mdx:6-7]().
  - Check for overriding environment variables such as `CUDA_VISIBLE_DEVICES` or `HIP_VISIBLE_DEVICES` [docs/gpu.mdx:42-46]().
  - On Linux, recover from suspend/resume driver bugs by reloading the NVIDIA UVM driver: `sudo rmmod nvidia_uvm && sudo modprobe nvidia_uvm` [docs/gpu.mdx:50-53]().

Sources: [docs/gpu.mdx:6-53]()

---

## Context Length and Memory Management

### Context Length Configuration

Ollama defaults to a model training or standard context window size [llm/server.go:110-114](). This default can be adjusted globally via `envconfig.ContextLength` using `OLLAMA_CONTEXT_LENGTH` [envconfig/config.go:230-230]().

**Context Length Resolution Hierarchy:**
1. **API / Request Level:** Specified via `options.num_ctx` in generation requests [server/sched_test.go:161-162]().
2. **Model Training Limit:** Capped automatically by the model's GGUF training length `f.KV().ContextLength()` [llm/server.go:110-114]().
3. **Global Environment Variable:** `OLLAMA_CONTEXT_LENGTH` [envconfig/config.go:230-230]().

Multimodal models enforce an automated context floor to ensure image token capacity is fully preserved [server/sched_test.go:196-199](). Furthermore, the KV cache quantization type can be tuned via `envconfig.KvCacheType()` (`OLLAMA_KV_CACHE_TYPE`) to reduce VRAM consumption for large context windows [llm/server.go:117-117](), [envconfig/config.go:221-222]().

Sources: [llm/server.go:110-117](), [server/sched_test.go:161-199](), [envconfig/config.go:221-230]()

---

## Request Scheduling and Queuing

The `Scheduler` (`server.Scheduler`) manages concurrent client requests, model loading states, and active runner lifecycles [server/sched.go:60-81](). Requests are queued in `pendingReqCh` whose depth is controlled by `envconfig.MaxQueue()` [server/sched.go:61](), [server/sched.go:123-125]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        ClientReq["Client API Request"]
        QueueLimit["Queue Capacity Exceeded"]
    end

    subgraph "Code Entity Space"
        SchedulerRun["server.Scheduler.Run"]
        Pending["server.Scheduler.pendingReqCh"]
        ErrQueue["server.ErrMaxQueue"]
        LoadFn["server.Scheduler.load"]
    end

    ClientReq --> SchedulerRun
    SchedulerRun -->|checks queue capacity| Pending
    Pending -->|if full| ErrQueue
    Pending -->|if space available| LoadFn
```
*Figure 2: Request Queueing and Scheduler Flow.*

Sources: [server/sched.go:60-81](), [server/sched.go:122-137]()

### Scheduling Safeguards and Limits
- **Busy Error:** When `pendingReqCh` is saturated, the scheduler rejects requests with `ErrMaxQueue` [server/sched.go:120-120]().
- **Load Timeout:** `envconfig.LoadTimeout()` (default 5 minutes) detects and aborts hanging model load operations [envconfig/config.go:149-164]().
- **Keep-Alive Management:** `envconfig.KeepAlive()` (default 5 minutes) dictates how long idle models remain loaded in VRAM before unloading [envconfig/config.go:129-144]().
- **OOM Protection:** The `LlmRequest` struct tracks `oomRetryAttempted` to prevent infinite load-crash loops when an out-of-memory error triggers an eviction-and-retry cycle [server/sched.go:32-44]().

Sources: [server/sched.go:32-44](), [server/sched.go:120-125](), [envconfig/config.go:129-164]()

---

## Environment Configuration and Performance Tuning

Ollama exposes numerous environment variables (`envconfig` package) to tweak performance, hardware placement, and server behavior.

| Environment Variable | Description | Default Value | Code Reference |
| :--- | :--- | :--- | :--- |
| `OLLAMA_HOST` | Server bind address and port | `http://127.0.0.1:11434` | [envconfig/config.go:22-60]() |
| `OLLAMA_MODELS` | Storage path for model manifests and blobs | `$HOME/.ollama/models` | [envconfig/config.go:113-124]() |
| `OLLAMA_KEEP_ALIVE` | Duration models stay loaded in memory | `5m` | [envconfig/config.go:129-144]() |
| `OLLAMA_LOAD_TIMEOUT` | Timeout limit for model loading stalls | `5m` | [envconfig/config.go:149-164]() |
| `OLLAMA_DEBUG` | Enable verbose debug/trace logging | `false` (Info level) | [envconfig/config.go:199-212]() |
| `OLLAMA_FLASH_ATTENTION` | Toggle experimental Flash Attention | `false` | [envconfig/config.go:216-216]() |
| `OLLAMA_KV_CACHE_TYPE` | Quantization type for K/V cache (e.g., `q8_0`, `q4_0`) | Unset (FP16/FP32) | [envconfig/config.go:221-222]() |
| `OLLAMA_SCHED_SPREAD` | Distribute models across all available GPUs | `false` | [envconfig/config.go:228-228]() |
| `OLLAMA_CONTEXT_LENGTH` | Default context length window | `0` (uses model default) | [envconfig/config.go:230-230]() |

Sources: [envconfig/config.go:22-235]()

---

## Benchmarking with `cmd/bench`

Ollama includes a built-in benchmarking utility located under `cmd/bench` to evaluate prompt throughput, token generation speeds, and memory performance across backends [cmd/bench/README.md:1-17]().

### Key Features of `cmd/bench`
- **Dataset Integration:** Uses standardized benchmark prompt suites (such as HumanEval JSONL fixtures) to measure sustained generation metrics [cmd/bench/bench.go:72-78]().
- **Performance Metrics:** Measures prompt processing throughput (`prefill`) and token generation speeds (`generate`), outputting in `benchstat` compatible formats or CSV files [cmd/bench/README.md:151-160]().

Sources: [cmd/bench/README.md:1-160](), [cmd/bench/bench.go:72-98]()

---

## Debugging Techniques

### Log Inspection and Verbosity
- **Linux (systemd):** `journalctl -e -u ollama` [docs/linux.mdx:168-169]()
- **Verbose Debugging:** Set `OLLAMA_DEBUG=1` to enable detailed logging from the scheduler, runner subprocesses, and hardware discovery routines [envconfig/config.go:199-212]().

### Sensitive Data Redaction and Request Logging
- **Filtered Environment Logs:** When logging active process environment variables, `llm.filteredEnv` automatically redacts sensitive tokens (keys matching `API`, `KEY`, `TOKEN`, `SECRET`, `PASSWORD`, `PASS`, `CREDENTIAL`, `AUTH`) while retaining hardware library paths (`CUDA_`, `ROCR_`, `HIP_`, `GGML_`) [llm/server.go:22-57]().
- **Request Debug Logging:** Setting `OLLAMA_DEBUG_LOG_REQUESTS=1` dumps incoming inference payloads to disk for auditing and replay analysis [envconfig/config.go:219-220]().

Sources: [llm/server.go:22-57](), [envconfig/config.go:199-220](), [docs/linux.mdx:168-169]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/types_typescript_test.go](api/types_typescript_test.go)
- [cmd/launch/codex_app_restore_test.go](cmd/launch/codex_app_restore_test.go)
- [cmd/launch/command_test.go](cmd/launch/command_test.go)
- [cmd/launch/integrations_test.go](cmd/launch/integrations_test.go)
- [cmd/launch/launch.go](cmd/launch/launch.go)
- [cmd/launch/launch_test.go](cmd/launch/launch_test.go)
- [cmd/launch/models.go](cmd/launch/models.go)
- [cmd/launch/registry.go](cmd/launch/registry.go)
- [cmd/launch/selector_hooks.go](cmd/launch/selector_hooks.go)
- [tools/tools.go](tools/tools.go)
- [tools/tools_test.go](tools/tools_test.go)

</details>



This page documents advanced capabilities in Ollama, including prompt templating, tool calling, multimodal processing, integrations and IDE support, custom parsers/renderers, and web search/agent execution. As a PARENT page, it provides a high-level overview of these subsystems and links to detailed child pages.

---

## 7.1 Template System

Ollama uses Go templates to format prompts and system messages before transmission to models (`template/`). Templates convert structured conversation histories, tool definitions, and system prompts into model-specific formats.

The server resolves templates by evaluating capabilities and checking model metadata [server/images.go:70-72](), [server/images_test.go:88-108](). The execution relies on a populated `template.Values` struct containing conversation messages and tools [server/routes.go:47](), [api/types.go:62-130]().

### Template Execution Flow

**Diagram: Template Rendering Pipeline**
```mermaid
flowchart TD
    API["api.GenerateRequest"]
    ModelObj["server.Model struct"]
    Tmpl["text/template.Template"]
    Val["template.Values struct"]
    
    API -- "req.Template" --> Tmpl
    ModelObj -- "m.Template" --> Tmpl
    
    Tmpl -- "Execute()" --> Rendered["Final Prompt String"]
    Val -- "Populated from API and Model" --> Tmpl
    
    subgraph Natural_Language_Space
        Prompt["User: 'Hello'"]
        System["System: 'You are an AI'"]
    end
    
    subgraph Code_Entity_Space
        Prompt -- "api.Message" --> Val
        System -- "m.System" --> Val
    end
```
Sources: [server/routes.go:47](), [server/images.go:63-82](), [api/types.go:62-130](), [server/images_test.go:60-86]()

For details, see [Template System](#7.1).

---

## 7.2 Tool Calling and Function Execution

Tool calling allows models to generate structured function invocation payloads during inference (`tools/`). The `tools.Parser` maintains state (`toolsState_LookingForTag`, `toolsState_ToolCalling`, `toolsState_Done`) to incrementally parse tool calls from streaming model output [tools/tools.go:12-18](), [tools/tools.go:54-104]().

Tool definitions adhere to JSON Schema specifications mapped in `api.Tool` [api/types.go:182-192]().

### Tool Parsing and Execution Loop

**Diagram: Tool Parsing and Execution Loop**
```mermaid
flowchart LR
    Runner["llm.LlamaServer"]
    Parser["tools.Parser"]
    Handler["server.ChatHandler"]
    API_ToolCall["api.ToolCall"]
    AgentSession["agent.Session"]
    API_Message["api.Message (Role: tool)"]

    Runner -- "Streamed Text" --> Parser
    Parser -- "Extracts" --> API_ToolCall
    API_ToolCall -- "Passed to" --> Handler
    Handler -- "Executes via" --> AgentSession
    AgentSession -- "Returns result as" --> API_Message
    API_Message -- "Sent back to" --> Runner

    subgraph Natural_Language_Space
        RawText["Model raw stream output"]
    end

    subgraph Code_Entity_Space
        RawText -- "parser.Add()" --> Parser
    end
```
Sources: [tools/tools.go:12-50](), [tools/tools.go:54-104](), [tools/tools.go:128-160](), [server/routes.go:49](), [api/types.go:194-210]()

For details, see [Tool Calling and Function Execution](#7.2).

---

## 7.3 Multimodal and Vision Support

Ollama supports vision and audio model architectures by processing image payloads passed through `api.ImageData` [api/types.go:57](). The inference pipeline inspects GGUF metadata for vision parameters like `vision.block_count` or project paths [server/images.go:169-171](). Images are encoded, tokenized, and forwarded to execution backends [server/routes.go:125-159]().

Sources: [server/images.go:108-130](), [api/types.go:57](), [server/routes.go:11-12]()

For details, see [Multimodal and Vision Support](#7.3).

---

## 7.4 Integrations and IDE Support

Ollama provides a modular launcher system (`cmd/launch`) for integrating local and cloud models into IDEs, coding agents, and terminal tools. The launcher architecture defines core abstractions such as `Runner`, `Editor`, and `ManagedSingleModel` to control external binary lifecycle and configuration files [cmd/launch/launch.go:21-43](), [cmd/launch/launch.go:144-166]().

Integrations are registered centrally in `integrationSpecs` with metadata and installation specs [cmd/launch/registry.go:19-27](), supporting applications such as Claude Code, Cline, Codex, and OpenCode [cmd/launch/registry.go:38-242]().

For details, see [Integrations and IDE Support](#7.4), including [Launcher Architecture and Policies](#7.4.1) and the [Supported Integrations Catalog](#7.4.2).

Sources: [cmd/launch/launch.go:21-43](), [cmd/launch/launch.go:144-166](), [cmd/launch/registry.go:19-27](), [cmd/launch/registry.go:38-242]()

---

## 7.5 Parsers and Renderers

Ollama uses modular registries for model-specific parsers (`model/parsers`) and renderers (`model/renderers`). Parsers isolate special control tokens or reasoning tags from raw streams, while renderers format client output [server/routes.go:45-46](), [server/routes.go:117-118]().

Sources: [server/routes.go:45-46](), [server/routes.go:117-118]()

For details, see [Parsers and Renderers](#7.5).

---

## 7.6 Web Search and Agent Capabilities

The `agent` package coordinates autonomous model execution loops, integrating built-in tools (`web_search`, `web_fetch`, browser automation), URL access policies, and context compaction [agent/session.go:22-32](). The session manager transitions between `runPhaseModel` and `runPhaseTools` to handle multi-turn function execution and approval flows [agent/session.go:154-203]().

### Agent Session Flow

**Diagram: Agent Session Flow**
```mermaid
graph TD
    Start["Start Agent Session"] --> Validate["Validate Run Options"]
    Validate --> BuildMessages["Build Initial Messages"]
    BuildMessages --> ActivateSkill["Activate Skill (if any)"]
    ActivateSkill --> RunLoop["Agent Run Loop"]

    subgraph RunLoop
        direction LR
        PhaseModel{{"runPhaseModel"}} --> ChatRound["Chat with Model"]
        ChatRound --> DetectToolCalls["Detect api.ToolCall"]
        DetectToolCalls -- "Tool Calls Found" --> PhaseTools{{"runPhaseTools"}}
        DetectToolCalls -- "No Tool Calls" --> PhaseCompact{{"runPhaseCompact"}}

        PhaseTools --> ExecuteTools["Execute Tools"]
        ExecuteTools --> ProcessToolResults["Process Tool Results"]
        ProcessToolResults --> PhaseCompact

        PhaseCompact --> MaybeCompact["Maybe Compact History"]
        MaybeCompact -- "Compacted" --> RunLoop
        MaybeCompact -- "Not Compacted / Done" --> PhaseDone{{"runPhaseDone"}}
    end

    PhaseDone --> FinishRun["Finish Run"]
    FinishRun --> End["End Agent Session"]
```
Sources: [agent/session.go:22-32](), [agent/session.go:154-203](), [server/routes.go:61-62]()

For details, see [Web Search and Agent Capabilities](#7.6).

---

# Page: Template System

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [discover/cuda_compat.go](discover/cuda_compat.go)
- [discover/cuda_compat_test.go](discover/cuda_compat_test.go)
- [docs/docker.mdx](docs/docker.mdx)
- [docs/gpu.mdx](docs/gpu.mdx)
- [docs/import.mdx](docs/import.mdx)
- [docs/linux.mdx](docs/linux.mdx)
- [docs/modelfile.mdx](docs/modelfile.mdx)
- [docs/template.mdx](docs/template.mdx)
- [docs/troubleshooting.mdx](docs/troubleshooting.mdx)
- [docs/windows.mdx](docs/windows.mdx)
- [server/prompt.go](server/prompt.go)
- [server/prompt_test.go](server/prompt_test.go)
- [template/template.go](template/template.go)
- [template/template_test.go](template/template_test.go)

</details>



## Purpose and Scope
The template system in Ollama converts high-level chat messages, system instructions, and tool declarations into the precise text format required by underlying language model runners. Because different model families (such as Llama, Gemma, Qwen, and DeepSeek) rely on specific control tokens and structural conventions, Ollama implements a robust Go-template parsing engine (`template/`), automatic template detection from GGUF metadata, extensive test fixtures, and custom renderer/parser overrides.

Sources: [template/template.go:1-21](), [server/prompt.go:135-156]()

## Template Storage and Chat Template Detection

Templates can be explicitly defined via the `TEMPLATE` command in a Modelfile or automatically inferred from a model's GGUF metadata (`tokenizer.chat_template`). The `template` package embeds `.gotmpl` files, parameter json files, and an `index.json` registry via `embed.FS` [template/template.go:23-28]().

When a model is loaded, Ollama can match its chat template string using Levenshtein distance calculations against known internal templates via `template.Named()` [template/template.go:72-92]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        ModelMetadata["Model GGUF Metadata<br/>tokenizer.chat_template"] --> TemplateMatcher["Template String Matcher"]
        NamedFunc["Named Template Lookup"] --> TemplateStore["Embedded Templates (.gotmpl)"]
    end
    subgraph "Code Entity Space"
        ModelMetadata --> C1["template.Named(s)<br/>template/template.go"]
        C1 --> C2["levenshtein.ComputeDistance()<br/>github.com/agnivade/levenshtein"]
        C2 --> C3["template.Parse()<br/>template/template.go"]
        TemplateStore --> C3
    end

    style C1 stroke-dasharray: 5 5
    style C2 stroke-dasharray: 5 5
    style C3 stroke-dasharray: 5 5
```
**Diagram: Template Detection and Resolution Flow**

Sources: [template/template.go:23-56](), [template/template.go:72-92](), [template/template_test.go:21-64]()

## Template Variables and Values

When a template executes, it receives a `template.Values` structure populated by the server [template/template.go:195-209](). The `Template.Vars()` function analyzes the parsed AST to determine which fields are referenced [template/template.go:171-189]().

| Variable | Type | Purpose |
|----------|------|---------|
| `Messages` | `[]api.Message` | Multi-turn chat history containing roles (`system`, `user`, `assistant`, `tool`) and contents. |
| `Prompt` | `string` | Single-turn prompt string (used for completion tasks). |
| `Suffix` | `string` | Code infilling suffix for FIM tasks. |
| `Tools` | `api.Tools` | Available tool definitions for function calling. |
| `Think` | `bool` | Flag enabling reasoning/thinking token generation. |
| `ThinkLevel` | `string` | Reasoning intensity level. |
| `IsThinkSet` | `bool` | Explicit indicator of whether the think parameter was configured. |

Sources: [template/template.go:171-189](), [template/template.go:195-209](), [server/prompt.go:146-155]()

## Prompt Rendering Pipeline

The runtime prompt assembly is coordinated via `server.chatPrompt` and `server.renderPrompt` [server/prompt.go:23-156](). It handles message truncation against the context window limit (`opts.NumCtx`), interleaves image tokens via `server.imageTaggedMessages` [server/prompt.go:94-133](), and delegates to either a hardcoded renderer or the Go template execution engine.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserRequest["Multi-turn Chat Request"] --> TruncationHeuristic["Context Truncation Heuristic"]
        TruncationHeuristic --> ImageProcessing["Image Tagging & Interleaving"]
    end
    subgraph "Code Entity Space"
        UserRequest --> C4["server.chatPrompt()<br/>server/prompt.go"]
        C4 --> C5["server.imageTaggedMessages()<br/>server/prompt.go"]
        C5 --> C6["server.renderPrompt()<br/>server/prompt.go"]
        C6 --> C7["template.Template.Execute()<br/>template/template.go"]
    end

    style C4 stroke-dasharray: 5 5
    style C5 stroke-dasharray: 5 5
    style C6 stroke-dasharray: 5 5
    style C7 stroke-dasharray: 5 5
```
**Diagram: Prompt Rendering Pipeline and Code Mapping**

Sources: [server/prompt.go:23-92](), [server/prompt.go:94-133](), [server/prompt.go:135-156](), [template/template.go:257-282]()

## Testdata Fixtures and Testing

The `template/` package includes a comprehensive suite of test fixtures and test cases designed to validate exact output formatting across different chat templates (`chatqa.gotmpl`, `llama2-chat.gotmpl`, `mistral-instruct.gotmpl`, etc.) [template/template_test.go:63-152](). 

`TestTemplate` iterates over embedded template files, executes them against standardized multi-turn message arrays, and compares the outputs against expected golden files stored under `template/testdata/` [template/template_test.go:63-152]().

Sources: [template/template_test.go:20-61](), [template/template_test.go:63-152]()

## Custom Template Creation and Functions

Users can customize prompts in a Modelfile using the `TEMPLATE` directive. The template parser registers helper functions [template/template.go:120-143]():
- `json`: Marshals arbitrary structures into JSON strings [template/template.go:121-124]().
- `currentDate`: Returns the current date formatted as `YYYY-MM-DD` [template/template.go:125-129]().
- `yesterdayDate`: Returns yesterday's date [template/template.go:130-132]().
- `toTypeScriptType`: Translates tool parameter schemas into TypeScript type annotations [template/template.go:133-143]().

If a parsed template contains neither a `.Messages` range nor a `.Response` variable, the parser automatically appends a `{{ .Response }}` action node to ensure proper model generation prompting [template/template.go:159-162]().

Sources: [template/template.go:120-143](), [template/template.go:159-165]()

## Specialized Renderers and Parsers

Models requiring complex token structures or streaming grammar restrictions bypass the standard Go template engine entirely via hardcoded registries in `model/renderers` and `model/parsers`.

- **Renderers**: Implemented via `renderers.RenderWithRenderer`, converting messages directly for specialized architectures [server/prompt.go:136-143]().
- **Parsers**: Implemented via `parsers.Parser`, parsing incoming stream deltas to extract thoughts, markdown reasoning blocks, and tool calls.

Sources: [server/prompt.go:136-143]()

---

# Page: Tool Calling and Function Execution

# Tool Calling and Function Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/types_typescript_test.go](api/types_typescript_test.go)
- [middleware/openai.go](middleware/openai.go)
- [middleware/openai_test.go](middleware/openai_test.go)
- [middleware/responses_input_content_test.go](middleware/responses_input_content_test.go)
- [middleware/responses_tool_search_test.go](middleware/responses_tool_search_test.go)
- [model/parsers/nemotron3nano.go](model/parsers/nemotron3nano.go)
- [model/parsers/nemotron3nano_test.go](model/parsers/nemotron3nano_test.go)
- [model/parsers/qwen3coder.go](model/parsers/qwen3coder.go)
- [model/parsers/qwen3coder_test.go](model/parsers/qwen3coder_test.go)
- [openai/openai.go](openai/openai.go)
- [openai/openai_test.go](openai/openai_test.go)
- [openai/responses.go](openai/responses.go)
- [openai/responses_compact.go](openai/responses_compact.go)
- [openai/responses_compact_foreign_test.go](openai/responses_compact_foreign_test.go)
- [openai/responses_compact_names_test.go](openai/responses_compact_names_test.go)
- [openai/responses_compact_test.go](openai/responses_compact_test.go)
- [openai/responses_input_content_test.go](openai/responses_input_content_test.go)
- [openai/responses_test.go](openai/responses_test.go)
- [server/responses_compact.go](server/responses_compact.go)
- [server/responses_compact_test.go](server/responses_compact_test.go)
- [server/responses_compact_truncation_test.go](server/responses_compact_truncation_test.go)
- [tools/tools.go](tools/tools.go)
- [tools/tools_test.go](tools/tools_test.go)

</details>



This page documents how Ollama implements tool calling (function calling) capabilities, allowing models to request execution of predefined functions during generation. This includes the protocol for defining tools, how tool calls are parsed from model output using incremental parsers and renderer registries, function execution flow, and OpenAI/Anthropic compatibility layers alongside advanced transcript compaction.

---

## 1. Overview and Protocol

Tool calling enables language models to invoke external functions during text generation. The high-level workflow involves:

1. **Definition**: The client defines available tools using JSON Schema format (`api.Tool`) [api/types.go:196-202]().
2. **Rendering**: Tools are injected into the prompt context via model-specific renderers (`model/renderers/renderer.go`) [model/renderers/renderer.go:10-14]().
3. **Generation**: The model generates a response containing text and/or tool call tags.
4. **Incremental Parsing**: The stream is processed by parsers (`model/parsers/parsers.go`, `tools/tools.go`) to extract tool invocations [model/parsers/parsers.go:12-29](), [tools/tools.go:52-105]().
5. **Execution**: The client executes the function and sends results back to continue the conversation.

The following diagram bridges the natural language concept of tool execution to the concrete code entities responsible for handling requests:

```mermaid
graph TD
    Client["ClientRequest"] --> Route["server.ChatHandler\n[server/routes.go]"]
    Route --> ModelCap["ModelCapabilitiesCheck\n[server.Model]"]
    ModelCap --> Renderer["model/renderers.Renderer\n[model/renderers/renderer.go]"]
    Renderer --> Backend["llm.LlamaServer\n[llm/llm.go]"]
    Backend --> StreamStream["TokenStream"]
    StreamStream --> Parser["model/parsers.Parser\n[model/parsers/parsers.go]"]
    Parser --> ToolCalls["api.ToolCall[]\n[api/types.go]"]
    ToolCalls --> ClientResp["ClientExecutionFlow"]

    subgraph "Natural Language Space"
        Client
        StreamStream
        ToolCalls
    end

    subgraph "Code Entity Space"
        Route
        ModelCap
        Renderer
        Backend
        Parser
    end
```
Sources: [server/routes.go:203-220](), [model/renderers/renderer.go:10-14](), [model/parsers/parsers.go:12-29](), [tools/tools.go:52-105]()

---

## 2. Tool Definition Schema

Tools are defined using a structured hierarchy supporting complex JSON Schema definitions for parameters, properties, and union types.

```mermaid
classDiagram
    class Tool {
        +string Type
        +ToolFunction Function
    }
    
    class ToolFunction {
        +string Name
        +string Description
        +ToolFunctionParameters Parameters
    }
    
    class ToolFunctionParameters {
        +string Type
        +[]string Required
        +ToolPropertiesMap Properties
    }
    
    class ToolPropertiesMap {
        +orderedmap.Map[string, ToolProperty]
        +Get(key) ToolProperty
        +Set(key, value)
    }
    
    class ToolProperty {
        +[]ToolProperty AnyOf
        +PropertyType Type
        +string Description
        +[]any Enum
        +ToolPropertiesMap Properties
    }
    
    Tool --> ToolFunction
    ToolFunction --> ToolFunctionParameters
    ToolFunctionParameters --> ToolPropertiesMap
    ToolPropertiesMap --> ToolProperty
    ToolProperty --> ToolPropertiesMap
```
Sources: [api/types.go:196-503]()

### Property Types and Ordering

The `PropertyType` supports both single strings and union types to accommodate JSON Schema definitions [api/types.go:246-317](). Tool properties and function arguments maintain insertion order using `orderedmap.Map` to ensure deterministic serialization and template rendering [api/types.go:367-430](). Additionally, property definitions map correctly to TypeScript types during code generation and runtime inspection [api/types_typescript_test.go:7-142]().

| Type | Purpose | Implementation |
|------|---------|----------------|
| `api.ToolPropertiesMap` | Tool parameter definitions | `orderedmap.Map[string, ToolProperty]` [api/types.go:246-250]() |
| `api.ToolCallFunctionArguments` | Function call arguments | `orderedmap.Map[string, any]` [api/types.go:246-250]() |

Sources: [api/types.go:246-317](), [api/types.go:367-430](), [api/types_typescript_test.go:7-142]()

---

## 3. Incremental Parser and State Machine

The core parsing engine in `tools/tools.go` handles incremental string processing as tokens arrive from the inference engine. The parser progresses through explicit internal states (`toolsState_LookingForTag`, `toolsState_ToolCalling`, `toolsState_Done`) [tools/tools.go:12-18](). Advanced parsers like `Qwen3CoderParser` [model/parsers/qwen3coder.go:31-36]() and `Nemotron3NanoParser` [model/parsers/nemotron3nano.go:24-30]() manage structured event emission, interleaved content, and reasoning blocks.

```mermaid
stateDiagram-v2
    [*] --> toolsState_LookingForTag
    toolsState_LookingForTag --> toolsState_ToolCalling: "Tag found (e.g. <tool_call>)"
    toolsState_ToolCalling --> toolsState_ToolCalling: "findTool() & findArguments()"
    toolsState_ToolCalling --> toolsState_Done: "All calls parsed"
    toolsState_Done --> [*]
```
Sources: [tools/tools.go:12-44](), [model/parsers/qwen3coder.go:31-78](), [model/parsers/nemotron3nano.go:10-83]()

The following diagram bridges the streaming raw token stream space to the internal parser entity state machine:

```mermaid
graph TD
    TokenChunk["RawTokenChunk\n[tools/tools.go:54]"] --> ParserAdd["Parser.Add\n[tools/tools.go:54]"]
    ParserAdd --> StateCheck{"ParserState\n[tools/tools.go:61]"}
    StateCheck -->|LookingForTag| FindTag["Parser.findTag\n[tools/tools.go:110]"]
    FindTag -->|Found| ToolCallingState["toolsState_ToolCalling\n[tools/tools.go:86]"]
    ToolCallingState --> ParseCall["Parser.parseToolCall\n[tools/tools.go:128]"]
    ParseCall --> FindTool["tools.findTool\n[tools/tools.go:168]"]
    ParseCall --> FindArgs["tools.findArguments\n[tools/tools.go:234]"]
    FindArgs --> StructCall["api.ToolCall\n[api/types.go]"]

    subgraph "Natural Language Space"
        TokenChunk
        StructCall
    end

    subgraph "Code Entity Space"
        ParserAdd
        StateCheck
        FindTag
        ToolCallingState
        ParseCall
        FindTool
        FindArgs
    end
```
Sources: [tools/tools.go:54-105](), [tools/tools.go:110-124](), [tools/tools.go:128-160](), [tools/tools.go:168-225](), [tools/tools.go:234-282]()

### Parser Implementation Details

| Function / Type | File Path | Description |
|----------------|-----------|-------------|
| `tools.Parser` | [tools/tools.go:20-27]() | Manages state, buffer, and tool definitions for raw string streams. |
| `tools.Parser.Add` | [tools/tools.go:54-105]() | Processes streamed chunks, finding tags, matching names, and extracting arguments. |
| `tools.findTool` | [tools/tools.go:168-225]() | Scans buffer against available tool names, handling prefix overlap disambiguation. |
| `tools.findArguments` | [tools/tools.go:234-282]() | Locates JSON argument blocks using brace counting and string-literal state tracking. |
| `parsers.Qwen3CoderParser` | [model/parsers/qwen3coder.go:31-36]() | Handles Qwen-style XML tool calls and event streaming. |
| `parsers.Nemotron3NanoParser` | [model/parsers/nemotron3nano.go:24-30]() | Manages thinking states, XML tags, and delegates tool parsing. |

Sources: [tools/tools.go:20-27](), [tools/tools.go:54-105](), [tools/tools.go:168-225](), [tools/tools.go:234-282](), [model/parsers/qwen3coder.go:31-36](), [model/parsers/nemotron3nano.go:24-30]()

---

## 4. Renderers and Format Routing

Different model families require distinct prompt structures and response layouts for tool calls. Ollama abstracts this via the `renderers.Renderer` and `parsers.Parser` registry patterns. Models like `Qwen3CoderRenderer` [model/renderers/qwen3coder.go:63-63]() and `Nemotron3NanoRenderer` [model/renderers/nemotron3nano.go:15-19]() manage specific XML tags such as `<tool_call>` and `<think>` blocks, rendering system instructions, tool catalogs, and message histories.

```mermaid
graph TD
    UserReq["UserRequest"] --> Router["model/renderers.RenderWithRenderer\n[model/renderers/renderer.go]"]
    Router --> RegistryLookup["RegistryLookup\n[rendererForName]"]
    RegistryLookup --> QwenCoder["Qwen3CoderRenderer\n[model/renderers/qwen3coder.go]"]
    RegistryLookup --> Nemotron["Nemotron3NanoRenderer\n[model/renderers/nemotron3nano.go]"]
    RegistryLookup --> Cogito["CogitoRenderer\n[model/renderers/cogito.go]"]
    RegistryLookup --> Gemma["Gemma4Renderer"]

    subgraph "Renderer Layer"
        Router
        RegistryLookup
        QwenCoder
        Nemotron
        Cogito
        Gemma
    end
```
Sources: [model/renderers/renderer.go:10-46](), [model/renderers/nemotron3nano.go:15-24](), [model/renderers/qwen3coder.go:63-141]()

### Built-in Parsers and Renderers

| Parser / Renderer Name | File Path | Supported Format / Behavior |
|-----------------------|-----------|----------------------------|
| `qwen3-coder` | [model/parsers/qwen3coder.go:31-36]() | XML-like `<tool_call>` blocks with embedded JSON arguments. |
| `nemotron-3-nano` | [model/parsers/nemotron3nano.go:24-30]() | Detailed XML function descriptions, thinking tokens, and `<tool_call>` boundaries. |
| `cogito` | [model/renderers/cogito.go:11-19]() | Deep thinking support with block markers. |

Sources: [model/parsers/qwen3coder.go:31-36](), [model/parsers/nemotron3nano.go:24-30](), [model/renderers/nemotron3nano.go:15-24](), [model/renderers/qwen3coder.go:63-141]()

---

## 5. OpenAI and Anthropic Compatibility Layers

Ollama exposes API compatibility layers that translate native requests and responses to match external provider schemas.

```mermaid
sequenceDiagram
    participant Client
    participant OpenAIMiddleware as "middleware.OpenAIHandler"
    participant OllamaRouter as "server.ChatHandler"
    participant Parser as "tools.Parser"
    
    Client->>OpenAIMiddleware: POST /v1/chat/completions {tools}
    OpenAIMiddleware->>OllamaRouter: api.ChatRequest (converted)
    OllamaRouter-->>OpenAIMiddleware: api.ChatResponse (stream/final)
    OpenAIMiddleware->>Parser: Extract tool calls
    Parser-->>OpenAIMiddleware: []api.ToolCall
    OpenAIMiddleware-->>Client: openai.ChatCompletionResponse (transformed)
```
Sources: [middleware/openai.go:28-34](), [openai/openai.go:490-509](), [openai/openai.go:700-724]()

### Compatibility Mapping Details

* **OpenAI Conversion**: `openai.FromChatRequest` converts incoming OpenAI tool structures to `api.Tool`, and `openai.ToToolCalls` maps internal tool calls back to OpenAI `ToolCall` response structs [openai/openai.go:490-509](), [openai/openai.go:700-724]().
* **Anthropic Conversion**: `anthropic.MessagesRequest` and `anthropic.ToMessagesResponse` translate tool use and content blocks [anthropic/anthropic.go:67-82](), [anthropic/anthropic.go:207-224]().
* **Web Search Loop**: `middleware.WebSearchAnthropicWriter` intercepts built-in `web_search` tool calls under the Anthropic compatibility layer, executes search queries, and re-invokes the model loop with tool results [middleware/anthropic.go:92-138]().
* **Responses Compaction & Context Management**: `openai.PrepareTriggeredCompaction` and `openai.PrepareStandaloneCompaction` handle overflow recovery by compressing long transcript histories, function calls, and tool outputs into a stateless `OllamaCompactionPayload` when context windows are exceeded [openai/responses_compact.go:123-164]().

Sources: [openai/openai.go:490-509](), [openai/openai.go:700-724](), [anthropic/anthropic.go:67-82](), [anthropic/anthropic.go:207-224](), [middleware/anthropic.go:92-138](), [openai/responses_compact.go:123-164]()

---

# Page: Multimodal and Vision Support

# Multimodal and Vision Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/errors.mdx](docs/api/errors.mdx)
- [docs/api/streaming.mdx](docs/api/streaming.mdx)
- [docs/api/usage.mdx](docs/api/usage.mdx)
- [docs/capabilities/vision.mdx](docs/capabilities/vision.mdx)
- [mlxrunner/model/gemma4/media.go](mlxrunner/model/gemma4/media.go)
- [mlxrunner/model/gemma4/media_test.go](mlxrunner/model/gemma4/media_test.go)
- [mlxrunner/model/gemma4/process_image.go](mlxrunner/model/gemma4/process_image.go)
- [mlxrunner/model/gemma4/vision.go](mlxrunner/model/gemma4/vision.go)
- [mlxrunner/model/gemma4/vision_test.go](mlxrunner/model/gemma4/vision_test.go)
- [model/renderers/glmocr.go](model/renderers/glmocr.go)
- [model/renderers/glmocr_test.go](model/renderers/glmocr_test.go)
- [model/renderers/image_tags.go](model/renderers/image_tags.go)
- [model/renderers/image_tags_test.go](model/renderers/image_tags_test.go)

</details>



## Purpose and Scope

This document details Ollama's multimodal and vision support capabilities, enabling language models to process and understand image and audio inputs alongside text. It covers the end-to-end image processing pipeline, patch extraction, multimodal tokenization, vision model architectures (such as Gemma 4 and Qwen3-VL), image tags in renderers, and runtime capability inspection.

For template rendering and prompt formatting, see [Template System](7.1). For tool calling capabilities, see [Tool Calling and Function Execution](7.2). For model execution details, see [Model Execution Pipeline](2.3).

Sources: [docs/capabilities/vision.mdx:1-84]()

---

## Overview

Ollama supports multimodal models capable of processing text, images, and audio in a single inference session. The system handles input decoding, capability detection via GGUF/JSON metadata, and feature projection into text model embedding spaces.

- **Input Decoders**: Standard Go image and audio decoders process raw byte arrays from client requests [mlxrunner/model/gemma4/process_image.go:115-118]() [mlxrunner/model/gemma4/media.go:143-157]().
- **Capability Inspection**: Vision and audio capabilities are inspected via GGUF metadata keys and configuration flags [server/images.go:169-171]().
- **Runner Pipelines**: Execution runners (such as MLX runners) splice placeholder expansions, spatial patch grids, and feature projections into the execution stream [mlxrunner/model/gemma4/media.go:143-206]().

Sources: [mlxrunner/model/gemma4/process_image.go:115-118](), [mlxrunner/model/gemma4/media.go:143-206](), [server/images.go:169-171]()

---

## Multimodal Data Flow and Request Pipeline

### Request to Inference Pipeline

The following diagram bridges natural language request concepts to specific code entities responsible for multimodal validation, configuration parsing, and runner scheduling.

```mermaid
flowchart TB
    subgraph ClientLayer["Client Layer api/types.go"]
        APIReq["api.GenerateRequest / api.ChatRequest"]
        ImgData["Images []api.ImageData"]
    end
    
    subgraph ServerLayer["Server Layer server/routes.go"]
        SR["scheduleRunner()"]
        MO["modelOptions()"]
    end

    subgraph ModelLayer["Model Logic server/images.go"]
        M["Model Struct"]
        GC["ggufCapabilities()"]
        PC["projectorCapabilities()"]
    end
    
    subgraph Execution["Execution Engine llm/llm.go"]
        LS["LlamaServer"]
        VBC["vision.block_count check"]
    end
    
    APIReq --> SR
    ImgData --> SR
    SR --> M
    M --> GC
    GC --> VBC
    M --> PC
    PC --> LS
```

**Multimodal Request Processing Flow**

The `scheduleRunner` function validates that requested models support capabilities like `CapabilityVision` before proceeding [server/routes.go:202-218](). Capability detection checks GGUF metadata keys such as `vision.block_count` [server/images.go:169-171]() and manifest projector paths [server/images.go:123-125]().

Sources: [server/routes.go:202-218](), [server/images.go:74, 123-125, 169-171](), [api/types.go:96-98, 203-205]()

---

## Multimodal Tokenization and Image Processing

When processing multimodal requests, prompts are expanded with boundary tokens (`boi`, `eoi`) and soft-token placeholder runs corresponding to image patches.

### Image Geometry and Preprocessing Pipeline
For MLX-based models such as Gemma 4, image preprocessing handles aspect-preserving resizing and patch extraction [mlxrunner/model/gemma4/process_image.go:1-181]().

```mermaid
flowchart LR
    subgraph Preprocess["Image Preprocessing Pipeline process_image.go"]
        Dec["image.Decode()"]
        Drop["dropAlpha()"]
        Resize["visionTargetSize() / dynamicVisionTargetSize()"]
        Scale["draw.CatmullRom.Scale()"]
        Patch["patchify()"]
    end
    
    subgraph ModelPrep["Media Preparation media.go"]
        Prep["Model.PrepareMedia()"]
        Tokens["BOITokenID + ImageTokenID*N + EOITokenID"]
        Item["model.PreparedItem (pixels, dims, opaque)"]
    end

    Dec --> Drop
    Drop --> Resize
    Resize --> Scale
    Scale --> Patch
    Patch --> Prep
    Prep --> Tokens
    Prep --> Item
```

**Image Preprocessing & Tokenization Pipeline**

1. **Decoding & Alpha Flattening**: `ProcessImage` decodes raw image bytes and flattens non-opaque images to RGB via `dropAlpha` [mlxrunner/model/gemma4/process_image.go:114-143]().
2. **Aspect-Preserving Resize**: `visionTargetSize` or `dynamicVisionTargetSize` calculates target grid dimensions floored to patch and pooling multiples under soft-token budgets [mlxrunner/model/gemma4/process_image.go:29-99](). Supported soft token budgets include `70`, `140`, `280`, `560`, and `1120` [mlxrunner/model/gemma4/vision.go:39-41]().
3. **Patchification**: `patchify` extracts pixel blocks into flat float arrays alongside 2D position grids (`positions []int32`) [mlxrunner/model/gemma4/process_image.go:140-161]().
4. **Media Insertion**: `Model.PrepareMedia` inserts begin-of-image (`BOITokenID`), soft token runs (`ImageTokenID`), and end-of-image (`EOITokenID`) tokens into `model.PreparedRequest` [mlxrunner/model/gemma4/media.go:143-174]().

Sources: [mlxrunner/model/gemma4/process_image.go:29-161](), [mlxrunner/model/gemma4/vision.go:39-41](), [mlxrunner/model/gemma4/media.go:143-174]()

---

## Supported Vision Architectures and Towers

Ollama implements specialized towers and embedders for advanced vision architectures:

### Gemma 4 Vision Towers and Embedders
Gemma 4 models support two vision paths configured in `VisionConfig` (`mlxrunner/model/gemma4/vision.go`) [mlxrunner/model/gemma4/vision.go:14-37]():
- **`gemma4_vision`**: A bidirectional transformer tower (`VisionTower`) over patch embeddings with 2D position tables, pooled 3x3 into soft tokens [mlxrunner/model/gemma4/vision.go:14-55]().
- **`gemma4_unified_vision`**: An encoder-free embedder (`UnifiedVisionEmbedder`) applying layer normalization and dense projection over merged patches [mlxrunner/model/gemma4/vision.go:82-90]().

Linear layers in the vision tower use `ClippableLinear` to enforce checkpoint-provided input and output bounds [mlxrunner/model/gemma4/media.go:96-107]().

Sources: [mlxrunner/model/gemma4/vision.go:14-90](), [mlxrunner/model/gemma4/media.go:96-107]()

### Qwen3-VL and Thinking-Vision Parsers
Qwen 2.5-VL and Qwen 3.5-VL models combine vision processing with reasoning/thinking blocks. The `Qwen3VLParser` manages streaming state transitions between thinking, content, and tool call collection [model/parsers/qwen3vl.go:27-146]().

Sources: [model/parsers/qwen3vl.go:15-226]()

---

## Image Tags in Renderers and OCR Models

Some specialized models (such as `GlmOcrRenderer` in `model/renderers/glmocr.go`) embed explicit image placeholders or tags (`[img-N]`) in prompt rendering [model/renderers/glmocr.go:12-26]().

- **`renderContentWithImageTags`**: Located in `model/renderers/image_tags.go`, this helper replaces legacy `[img]` placeholders sequentially with `[img-offset+i]` and prepends tags for images lacking explicit placeholders [model/renderers/image_tags_test.go:10-67]().
- **`GlmOcrRenderer.renderContent`**: Manages image offset increments across multi-turn chat interactions containing image attachments [model/renderers/glmocr.go:20-26, 56-63]().

Sources: [model/renderers/glmocr.go:12-26, 56-63](), [model/renderers/image_tags_test.go:10-67]()

---

## Capability Filtering Table

Ollama inspects model structures and metadata to register appropriate runtime capabilities:

| Capability | Detection Key / Mechanism | Code Reference |
| :--- | :--- | :--- |
| **`CapabilityVision`** | `vision.block_count` or projector paths | [server/images.go:169-171]() |
| **`CapabilityAudio`** | `audio.block_count` or audio config | [server/images.go:172-174]() |
| **`CapabilityThinking`** | `<think>` / template tag inspection | [server/images.go:215-218]() |

Sources: [server/images.go:169-174, 215-218]()

---

# Page: Integrations and IDE Support

# Integrations and IDE Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/launch/codex_app_restore_test.go](cmd/launch/codex_app_restore_test.go)
- [cmd/launch/command_test.go](cmd/launch/command_test.go)
- [cmd/launch/integrations_test.go](cmd/launch/integrations_test.go)
- [cmd/launch/launch.go](cmd/launch/launch.go)
- [cmd/launch/launch_test.go](cmd/launch/launch_test.go)
- [cmd/launch/models.go](cmd/launch/models.go)
- [cmd/launch/registry.go](cmd/launch/registry.go)
- [cmd/launch/selector_hooks.go](cmd/launch/selector_hooks.go)
- [docs/api/authentication.mdx](docs/api/authentication.mdx)
- [docs/context-length.mdx](docs/context-length.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/images/launch-icons/chatgpt.svg](docs/images/launch-icons/chatgpt.svg)
- [docs/images/launch-icons/claude.svg](docs/images/launch-icons/claude.svg)
- [docs/index.mdx](docs/index.mdx)
- [docs/integrations/claude-desktop.mdx](docs/integrations/claude-desktop.mdx)
- [docs/integrations/cline.mdx](docs/integrations/cline.mdx)
- [docs/integrations/index.mdx](docs/integrations/index.mdx)
- [docs/quickstart.mdx](docs/quickstart.mdx)

</details>



This document provides a high-level overview of Ollama's launch integration system, which enables external coding tools, developer assistants, and IDEs (such as Claude Code, Codex, Droid, OpenCode, and VS Code) to run Ollama models seamlessly. The system offers a unified interface for launching integrations, managing model configuration, and routing execution requests.

As a parent page, this document outlines the overarching architecture, registry mappings, and model routing strategies. For low-level internals—such as integration specs, runner/editor interfaces, launch policies, and config persistence—see [Launcher Architecture and Policies](#7.4.1). For per-integration documentation and setup guides across all supported tools, see [Supported Integrations Catalog](#7.4.2).

---

## Integration Architecture

The integration system relies on specialized Go interfaces defined in the `launch` package. These interfaces decouple the generic launcher workflow from tool-specific execution binaries and configuration file layouts [cmd/launch/launch.go:143-165]().

```go
// Runner executes an integration with the selected model and its resolved
// launch metadata. models is ordered with the primary model first.
type Runner interface {
	Run(model string, models []LaunchModel, args []string) error
	String() string
}

// Editor can edit config files for integrations that support model configuration.
type Editor interface {
	Paths() []string
	Edit(models []LaunchModel) error
	Models() []string
}

// ManagedSingleModel is the narrow launch-owned config path for integrations
// like Hermes that have one primary model selected by launcher, need launcher
// to persist minimal config, and still keep their own model discovery and
// onboarding UX.
type ManagedSingleModel interface {
	Paths() []string
	Configure(model string) error
	CurrentModel() string
	Onboard() error
}
```
Sources: [cmd/launch/launch.go:143-165]()

*   **`Runner`**: The core execution interface implemented by every integration to handle binary invocation [cmd/launch/launch.go:143-146]().
*   **`Editor`**: Supports multi-model updates by parsing and modifying integration-specific configuration files [cmd/launch/launch.go:149-153]().
*   **`ManagedSingleModel`**: Used by single-model managed integrations like Hermes to persist launcher choices while retaining internal discovery logic [cmd/launch/launch.go:160-165]().
*   **`ManagedAutodiscoveryIntegration`**: For apps that discover models independently without requiring launcher-enforced model selections [cmd/launch/launch.go:175-181]().

### Integration Registry and Entity Mapping

The integration system maps natural language command names to concrete Go structs registered in `registry.go`.

Diagram: Integration Registry Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserCmdClaude[""ollama launch claude""]
        UserCmdCodex[""ollama launch codex""]
        UserCmdOpenClaw[""ollama launch openclaw""]
        UserCmdDroid[""ollama launch droid""]
        UserCmdOpenCode[""ollama launch opencode""]
        UserCmdHermes[""ollama launch hermes""]
        UserCmdCline[""ollama launch cline""]
        UserCmdKimi[""ollama launch kimi""]
        UserCmdOMP[""ollama launch omp""]
        UserCmdPi[""ollama launch pi""]
        UserCmdPool[""ollama launch pool""]
        UserCmdChatGPT[""ollama launch chatgpt""]
        UserCmdCopilot[""ollama launch copilot""]
        UserCmdVSCode[""ollama launch vscode""]
        UserCmdDeepSeekHarness[""ollama launch dsh""]
    end

    subgraph "Code Entity Space (cmd/launch)"
        Registry[""integrationSpecs ([]*IntegrationSpec)""]
        
        ClaudeStruct[""type Claude struct {}""]
        CodexStruct[""type Codex struct {}""]
        OpenClawStruct[""type Openclaw struct {}""]
        DroidStruct[""type Droid struct {}""]
        OpenCodeStruct[""type OpenCode struct {}""]
        HermesStruct[""type Hermes struct {}""]
        ClineStruct[""type Cline struct {}""]
        KimiStruct[""type Kimi struct {}""]
        OMPStruct[""type OMP struct {}""]
        PiStruct[""type Pi struct {}""]
        PoolsideStruct[""type Poolside struct {}""]
        CodexAppStruct[""type CodexApp struct {}""]
        CopilotStruct[""type Copilot struct {}""]
        VSCodeStruct[""type VSCode struct {}""]
        DeepSeekHarnessStruct[""type DeepSeekHarness struct {}""]
        
        RunnerI[""interface Runner""]
        EditorI[""interface Editor""]
        ManagedSingleModelI[""interface ManagedSingleModel""]
        ManagedAutodiscoveryIntegrationI[""interface ManagedAutodiscoveryIntegration""]
    end

    UserCmdClaude -- "routes to" --> ClaudeStruct
    UserCmdCodex -- "routes to" --> CodexStruct
    UserCmdOpenClaw -- "routes to" --> OpenClawStruct
    UserCmdDroid -- "routes to" --> DroidStruct
    UserCmdOpenCode -- "routes to" --> OpenCodeStruct
    UserCmdHermes -- "routes to" --> HermesStruct
    UserCmdCline -- "routes to" --> ClineStruct
    UserCmdKimi -- "routes to" --> KimiStruct
    UserCmdOMP -- "routes to" --> OMPStruct
    UserCmdPi -- "routes to" --> PiStruct
    UserCmdPool -- "routes to" --> PoolsideStruct
    UserCmdChatGPT -- "routes to" --> CodexAppStruct
    UserCmdCopilot -- "routes to" --> CopilotStruct
    UserCmdVSCode -- "routes to" --> VSCodeStruct
    UserCmdDeepSeekHarness -- "routes to" --> DeepSeekHarnessStruct
    
    ClaudeStruct -- "implements" --> RunnerI
    CodexStruct -- "implements" --> RunnerI
    OpenClawStruct -- "implements" --> RunnerI
    OpenClawStruct -- "implements" --> EditorI
    DroidStruct -- "implements" --> RunnerI
    OpenCodeStruct -- "implements" --> RunnerI
    OpenCodeStruct -- "implements" --> EditorI
    HermesStruct -- "implements" --> RunnerI
    HermesStruct -- "implements" --> ManagedSingleModelI
    ClineStruct -- "implements" --> RunnerI
    ClineStruct -- "implements" --> EditorI
    KimiStruct -- "implements" --> RunnerI
    OMPStruct -- "implements" --> RunnerI
    PiStruct -- "implements" --> RunnerI
    PoolsideStruct -- "implements" --> RunnerI
    CodexAppStruct -- "implements" --> RunnerI
    CodexAppStruct -- "implements" --> ManagedAutodiscoveryIntegrationI
    CopilotStruct -- "implements" --> RunnerI
    VSCodeStruct -- "implements" --> RunnerI
    DeepSeekHarnessStruct -- "implements" --> RunnerI
    
    Registry -- "defines specs for" --> ClaudeStruct
    Registry -- "defines specs for" --> CodexStruct
    Registry -- "defines specs for" --> OpenClawStruct
    Registry -- "defines specs for" --> DroidStruct
    Registry -- "defines specs for" --> OpenCodeStruct
    Registry -- "defines specs for" --> HermesStruct
    Registry -- "defines specs for" --> ClineStruct
    Registry -- "defines specs for" --> KimiStruct
    Registry -- "defines specs for" --> OMPStruct
    Registry -- "defines specs for" --> PiStruct
    Registry -- "defines specs for" --> PoolsideStruct
    Registry -- "defines specs for" --> CodexAppStruct
    Registry -- "defines specs for" --> CopilotStruct
    Registry -- "defines specs for" --> VSCodeStruct
    Registry -- "defines specs for" --> DeepSeekHarnessStruct
```
Sources: [cmd/launch/launch.go:143-187](), [cmd/launch/registry.go:38-260](), [cmd/launch/integrations_test.go:48-85]()

---

## Launch Command Flow

The `ollama launch` CLI entry point supports both interactive TUI selection and direct CLI parameter passing.

Diagram: Launch Execution Sequence
```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "LaunchCmd (Cobra)"
    participant TUI as "cmd/tui"
    participant State as "BuildLauncherState"
    participant Runner as "Runner.Run()"
    
    User->>CLI: "ollama launch [name]"
    
    alt "No name provided"
        CLI->>State: "BuildLauncherState(ctx)"
        State-->>CLI: "LauncherState"
        CLI->>TUI: "newModel(state)"
        TUI-->>CLI: "selected integration + model"
    end
    
    CLI->>Runner: "Run(model, models, extraArgs)"
    Note over Runner: "Resolves Binary Path<br/>Configures ENV/Files<br/>exec.Command()"
    Runner-->>User: "Integration UI Starts"
```
Sources: [cmd/launch/launch.go:21-27]()

### Launch Policies

Behavior across interactive and automated environments is governed by `LaunchPolicy` [cmd/launch/launch.go:78-82](). For configuration persistence details, see [Launcher Architecture and Policies](#7.4.1).

| Policy Setting | Mode | Description |
|:---|:---|:---|
| `Confirm` | `LaunchConfirmPrompt` | Default; prompts user for confirmation [cmd/launch/launch.go:58](). |
| `Confirm` | `LaunchConfirmAutoApprove` | Skips prompts when `--yes` is specified [cmd/launch/launch.go:60](). |
| `Confirm` | `LaunchConfirmRequireYes` | Rejects unconfirmed requests in non-interactive environments [cmd/launch/launch.go:61](). |
| `MissingModel` | `LaunchMissingModelPromptToPull` | Prompts to pull missing local models [cmd/launch/launch.go:70](). |
| `MissingModel` | `LaunchMissingModelAutoPull` | Automatically pulls missing local models [cmd/launch/launch.go:71](). |
| `MissingModel` | `LaunchMissingModelFail` | Fails immediately if a local model is absent [cmd/launch/launch.go:74](). |

Sources: [cmd/launch/launch.go:54-99]()

---

## Model Routing and Aliases

The launcher resolves models against local storage or cloud-backed catalogs.

### Cloud Model Routing
Cloud-hosted models (identified by the `:cloud` suffix) are managed via specialized rules:
- **Token Limits**: Stored in `cloudModelLimits` to supply expected context window and output token bounds [cmd/launch/models.go:26-29](), [cmd/launch/models.go:54-74]().
- **Authentication**: Validated via `ensureAuth` prior to execution [cmd/launch/models.go:173-185]().

### Recommended Models
The `launch` package maintains predefined recommendations optimized for coding agents and reasoning tasks [cmd/launch/models.go:25]():

| Model Name | Type | Key Capabilities |
|:---|:---|:---|
| `kimi-k2.6:cloud` | Cloud | State-of-the-art coding, long-horizon execution [cmd/launch/models.go:26](). |
| `qwen3.5:cloud` | Cloud | Reasoning, coding, and agentic tool use with vision [cmd/launch/models.go:27](). |
| `gemma4` | Local | Local reasoning and code generation [cmd/launch/models.go:30](). |
| `qwen3.5` | Local | Local reasoning, coding, and visual understanding [cmd/launch/models.go:31](). |

Sources: [cmd/launch/models.go:25-74]()

---

## Related Child Pages

- **[Launcher Architecture and Policies](#7.4.1)** — Internals of `cmd/launch`, integration registry specs, `Runner`/`Editor`/`ManagedSingleModel` interfaces, launch policy resolution, authentication, and config persistence.
- **[Supported Integrations Catalog](#7.4.2)** — Detailed installation and setup documentation for Claude Code, Claude Desktop, Codex, OpenCode, OpenClaw, Pi, Kimi, Droid, Cline, Hermes, DeepSeek harness, Goose, JetBrains, and VS Code.

Sources: [docs/docs.json:157-230](), [cmd/launch/registry.go:38-260]()

---

# Page: Launcher Architecture and Policies

# Launcher Architecture and Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/cmd_launcher_test.go](cmd/cmd_launcher_test.go)
- [cmd/launch/account.go](cmd/launch/account.go)
- [cmd/launch/codex_app_restore_test.go](cmd/launch/codex_app_restore_test.go)
- [cmd/launch/command_test.go](cmd/launch/command_test.go)
- [cmd/launch/integrations_test.go](cmd/launch/integrations_test.go)
- [cmd/launch/launch.go](cmd/launch/launch.go)
- [cmd/launch/launch_test.go](cmd/launch/launch_test.go)
- [cmd/launch/model_inventory.go](cmd/launch/model_inventory.go)
- [cmd/launch/models.go](cmd/launch/models.go)
- [cmd/launch/pi.go](cmd/launch/pi.go)
- [cmd/launch/pi_catalog_test.go](cmd/launch/pi_catalog_test.go)
- [cmd/launch/pi_launch_selection_test.go](cmd/launch/pi_launch_selection_test.go)
- [cmd/launch/pi_test.go](cmd/launch/pi_test.go)
- [cmd/launch/registry.go](cmd/launch/registry.go)
- [cmd/launch/selector_hooks.go](cmd/launch/selector_hooks.go)

</details>



## Purpose and Scope
This document details the internal architecture and policies of the `cmd/launch` package in Ollama. It covers the integration specifications registry, core execution and configuration interfaces (`Runner`, `Editor`, `ManagedSingleModel`, `ManagedModelListConfigurer`, `ManagedAutodiscoveryIntegration`), execution control via `LaunchPolicy`, model resolution and auto-pull mechanisms, cloud authentication flows (`AccountState` / `Whoami`), deprecated model handling, and local configuration persistence.

---

## 1. Integration Specs Registry and Core Interfaces

Ollama’s launcher manages third-party and native coding tools through a centralized integration registry defined in `cmd/launch/registry.go`. Each integration is described by an `IntegrationSpec` containing metadata, installation checkers (`IntegrationInstallSpec`), and execution interfaces (`Runner`, `Editor`, or managed single-model structures) [cmd/launch/registry.go:12-27]().

### Core Integration Interfaces
The launcher defines narrow Go interfaces in `cmd/launch/launch.go` to support diverse integration architectures:
*   `Runner`: Executes an integration directly with a selected model, model metadata slice, and extra arguments [cmd/launch/launch.go:145-148]().
*   `Editor`: Modifies configuration files for integrations that manage their own model inventory [cmd/launch/launch.go:151-155]().
*   `ManagedSingleModel`: Manages integrations (such as Hermes) that select a single primary model via the launcher while retaining independent onboarding and discovery logic [cmd/launch/launch.go:162-167]().
*   `ManagedModelListConfigurer`: Allows managed integrations to receive the launcher's complete model list while preserving a primary selection [cmd/launch/launch.go:169-173]().
*   `ManagedAutodiscoveryIntegration`: For integrations that discover models autonomously without launcher intervention [cmd/launch/launch.go:177-183]().

Diagram: Integration Lookup and Interface Execution Flow
```mermaid
graph TD
    UserSelection["UserSelection"] --> LookupIntegration["LookupIntegration() in cmd/launch/registry.go"]
    LookupIntegration --> IntegrationSpec["IntegrationSpec in cmd/launch/registry.go"]
    IntegrationSpec --> CheckInstalled["Install.CheckInstalled()"]
    CheckInstalled -->|Installed| InterfaceType{InterfaceType}
    InterfaceType -->|Runner| Run["Runner.Run(model string, models []LaunchModel, args []string) in cmd/launch/launch.go"]
    InterfaceType -->|Editor| Edit["Editor.Edit(models []LaunchModel) in cmd/launch/launch.go"]
    InterfaceType -->|ManagedSingleModel| Configure["ManagedSingleModel.Configure(model string) in cmd/launch/launch.go"]
```
Sources: [cmd/launch/launch.go:145-183](), [cmd/launch/registry.go:12-27]()

---

## 2. Launch Policies, Confirmation, and Missing Model Handling

Launch execution behavior is strictly governed by `LaunchPolicy`, which controls prompt confirmations (`LaunchConfirmMode`) and missing local model handling (`LaunchMissingModelMode`) [cmd/launch/launch.go:80-84]().

### Launch Policy Modes
*   **Confirmation Modes (`LaunchConfirmMode`)**:
    *   `LaunchConfirmPrompt`: Interactively prompts the user via `ConfirmPrompt` [cmd/launch/launch.go:59](), [cmd/launch/selector_hooks.go:94-110]().
    *   `LaunchConfirmAutoApprove`: Automatically approves prompts (equivalent to `--yes`) [cmd/launch/launch.go:61](), [cmd/launch/launch.go:93]().
    *   `LaunchConfirmRequireYes`: Fails non-interactive flows unless `--yes` is specified [cmd/launch/launch.go:64](), [cmd/launch/launch.go:97]().
*   **Missing Model Modes (`LaunchMissingModelMode`)**:
    *   `LaunchMissingModelPromptToPull`: Prompts the user before downloading a missing local model [cmd/launch/launch.go:71]().
    *   `LaunchMissingModelAutoPull`: Automatically pulls missing models [cmd/launch/launch.go:74]().
    *   `LaunchMissingModelFail`: Errors out immediately if a model is missing locally [cmd/launch/launch.go:76]().

Diagram: Launch Policy Resolution and Confirmation Gate
```mermaid
graph TD
    CLICommand["LaunchCmd / TUI Launch"] --> PolicyFunc["defaultLaunchPolicy(interactive bool, yes bool) in cmd/launch/launch.go"]
    PolicyFunc --> CheckPolicy{PolicyType}
    CheckPolicy -->|"--yes flag"| AutoApprove["LaunchConfirmAutoApprove / LaunchMissingModelAutoPull"]
    CheckPolicy -->|"!interactive"| RequireYes["LaunchConfirmRequireYes / LaunchMissingModelFail"]
    CheckPolicy -->|Default| PromptUser["LaunchConfirmPrompt / LaunchMissingModelPromptToPull"]
    PromptUser --> ConfirmPrompt["ConfirmPrompt(prompt string) in cmd/launch/selector_hooks.go"]
```
Sources: [cmd/launch/launch.go:55-101](), [cmd/launch/selector_hooks.go:94-110]()

---

## 3. Model Resolution, Auto-Pull, and Cloud Auth (`AccountState`)

When an integration requests a model, the launcher resolves its metadata, verifies local presence, and validates cloud credentials if a cloud-backed model is selected [cmd/launch/models.go:173-185]().

### Authentication and Account State
Cloud models (suffixed with `:cloud` or managed via Ollama Cloud) require an active session verified through `api.Client.Whoami` [cmd/launch/account.go:106-121](). 
*   `ensureAuth` scans selected models for cloud tags and invokes `ensureCloudAuth` if necessary [cmd/launch/models.go:173-185]().
*   `StartAccountStatePrefetch` and `launchAccountState` manage background account state checks and plan requirements [cmd/launch/account.go:41-60](), [cmd/launch/account.go:101-121]().

Diagram: Cloud Model Authentication and Account Verification Flow
```mermaid
graph TD
    ResolveModel["resolveRunModels() in cmd/launch/launch.go"] --> CheckCloudModel{IsCloudModel}
    CheckCloudModel -->|Yes| EnsureAuth["ensureAuth() in cmd/launch/models.go"]
    EnsureAuth --> WhoamiCall["api.Client.Whoami(ctx) in api/client.go"]
    WhoamiCall -->|Unauthenticated| RunSignIn["DefaultSignIn() in cmd/launch/selector_hooks.go"]
    WhoamiCall -->|Authenticated| ProceedExecution["Proceed to Execution"]
    CheckCloudModel -->|No| LocalInventory["Check Local Inventory / Auto-Pull"]
```
Sources: [cmd/launch/models.go:173-185](), [cmd/launch/account.go:41-121]()

---

## 4. Config Persistence and Integration Migration

The launcher persists user configurations and model selections using the `cmd/config` package [cmd/launch/integrations_test.go:107-129](). 

*   **Config Storage**: Integration settings (such as chosen models and onboarding flags) are stored locally in configuration files managed by `config.SaveIntegration` [cmd/launch/integrations_test.go:109]().
*   **Legacy Aliases**: The launcher handles historical renames seamlessly. For instance, legacy `codex-app` or `codex-desktop` launch configurations are automatically migrated to the canonical `chatgpt` integration namespace upon loading [cmd/launch/integrations_test.go:107-129]().

Diagram: Stored Integration Configuration Migration
```mermaid
graph LR
    Load["loadStoredIntegrationConfig()"] --> CheckLegacy{LegacyName}
    CheckLegacy -->|codex-app/codex-desktop| Migrate["Migrate to chatgpt Config"]
    CheckLegacy -->|Canonical| Read["Read config.json"]
    Migrate --> Save["config.SaveIntegration()"]
    Read --> Return["Return IntegrationConfig"]
    Save --> Return
```
Sources: [cmd/launch/integrations_test.go:107-129]()

---

## 5. Deprecated Models Handling

The deprecated models module maintains mappings and warnings for legacy or deprecated model identifiers encountered during resolution (see unit test coverage in `cmd/launch/integrations_test.go`). When a user references an obsolete model name, the launcher emits deprecation warnings and suggests modern equivalents where applicable.

Sources: [cmd/launch/integrations_test.go:1-2184]()

---

# Page: Supported Integrations Catalog

# Supported Integrations Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/launch/claude.go](cmd/launch/claude.go)
- [cmd/launch/claude_test.go](cmd/launch/claude_test.go)
- [cmd/launch/cline.go](cmd/launch/cline.go)
- [cmd/launch/cline_test.go](cmd/launch/cline_test.go)
- [cmd/launch/codex.go](cmd/launch/codex.go)
- [cmd/launch/codex_test.go](cmd/launch/codex_test.go)
- [cmd/launch/context_window_test.go](cmd/launch/context_window_test.go)
- [cmd/launch/deepseek_harness.go](cmd/launch/deepseek_harness.go)
- [cmd/launch/deepseek_harness_test.go](cmd/launch/deepseek_harness_test.go)
- [cmd/launch/droid.go](cmd/launch/droid.go)
- [cmd/launch/droid_test.go](cmd/launch/droid_test.go)
- [cmd/launch/hermes.go](cmd/launch/hermes.go)
- [cmd/launch/hermes_test.go](cmd/launch/hermes_test.go)
- [cmd/launch/kimi.go](cmd/launch/kimi.go)
- [cmd/launch/kimi_code_test.go](cmd/launch/kimi_code_test.go)
- [cmd/launch/kimi_test.go](cmd/launch/kimi_test.go)
- [cmd/launch/model_inventory_test.go](cmd/launch/model_inventory_test.go)
- [cmd/launch/muse.go](cmd/launch/muse.go)
- [cmd/launch/openclaw.go](cmd/launch/openclaw.go)
- [cmd/launch/openclaw_test.go](cmd/launch/openclaw_test.go)
- [cmd/launch/opencode.go](cmd/launch/opencode.go)
- [cmd/launch/opencode_context_test.go](cmd/launch/opencode_context_test.go)
- [cmd/launch/opencode_test.go](cmd/launch/opencode_test.go)
- [cmd/launch/runner_exec_only_test.go](cmd/launch/runner_exec_only_test.go)
- [cmd/launch/test_config_helpers_test.go](cmd/launch/test_config_helpers_test.go)
- [docs/capabilities/embeddings.mdx](docs/capabilities/embeddings.mdx)
- [docs/capabilities/structured-outputs.mdx](docs/capabilities/structured-outputs.mdx)
- [docs/integrations/claude-code.mdx](docs/integrations/claude-code.mdx)
- [docs/integrations/codex.mdx](docs/integrations/codex.mdx)
- [docs/integrations/copilot-cli.mdx](docs/integrations/copilot-cli.mdx)
- [docs/integrations/deepseek-harness.mdx](docs/integrations/deepseek-harness.mdx)
- [docs/integrations/droid.mdx](docs/integrations/droid.mdx)
- [docs/integrations/hermes-desktop.mdx](docs/integrations/hermes-desktop.mdx)
- [docs/integrations/hermes.mdx](docs/integrations/hermes.mdx)
- [docs/integrations/marimo.mdx](docs/integrations/marimo.mdx)
- [docs/integrations/onyx.mdx](docs/integrations/onyx.mdx)
- [docs/integrations/openclaw.mdx](docs/integrations/openclaw.mdx)
- [docs/integrations/opencode.mdx](docs/integrations/opencode.mdx)
- [docs/integrations/roo-code.mdx](docs/integrations/roo-code.mdx)
- [docs/integrations/vscode.mdx](docs/integrations/vscode.mdx)
- [docs/styling.css](docs/styling.css)

</details>



## Purpose and Scope

This page provides full technical documentation for the third-party integrations supported by Ollama’s launcher subsystem (`cmd/launch/`). It details the implementation, credential injection mechanisms, configuration file handlers, and environment setup for each integrated AI assistant, IDE extension, and desktop environment, including Claude Code, Claude Desktop, Codex and ChatGPT desktop app, OpenCode, OpenClaw, Pi, Kimi, Droid, Cline, Hermes, DeepSeek harness, Goose, JetBrains, and VS Code.

---

## 1. Integration Framework and Core Interfaces

Ollama models are exposed to external applications through standard OpenAI and Anthropic compatibility layers, supplemented by specialized launcher plugins that automate installation, configuration generation, and process execution.

The launcher subsystem defines several core Go interfaces that integrations implement depending on their capabilities [cmd/launch/openclaw_test.go:20-36]():
* `Runner`: Executes the target integration binary with environment variables and command-line flags.
* `Editor`: Modifies local configuration files or generates inline configurations to inject Ollama as a model provider [cmd/launch/opencode.go:21-26]().
* `ManagedSingleModel`: Manages a single active model state for tools that require explicit model selection [cmd/launch/hermes_test.go:90-92]().
* `RestorableIntegration`: Supports restoring original configuration state when Ollama integration is disabled [cmd/launch/codex.go:25-29]().

Title: Integration Architecture and Interface Routing
```mermaid
graph TD
    CLI["cmd/launch CLI"] -->|Dispatches| Runner["launch.Runner"]
    CLI -->|Modifies| Editor["launch.Editor"]
    Runner -->|Configures| Claude["launch.Claude"]
    Runner -->|Configures| OpenCode["launch.OpenCode"]
    Runner -->|Configures| Openclaw["launch.Openclaw"]
    Editor -->|Writes Config| Codex["launch.Codex"]
    Editor -->|Rewrites YAML| Hermes["launch.Hermes"]
    
    subgraph "Code Entity Space"
        Claude
        OpenCode
        Openclaw
        Codex
        Hermes
    end

    Sources: cmd/launch/claude.go:15-18, cmd/launch/opencode.go:21-26, cmd/launch/openclaw.go:26-28, cmd/launch/codex.go:20-23, cmd/launch/hermes.go:69-71
```
*Sources: cmd/launch/claude.go:15-18, cmd/launch/opencode.go:21-26, cmd/launch/openclaw.go:26-28, cmd/launch/codex.go:20-23, cmd/launch/hermes.go:69-71*

---

## 2. Terminal and CLI Coding Assistants

### 2.1 Claude Code
The `Claude` struct implements the `Runner` interface to launch Anthropic’s `claude` CLI [cmd/launch/claude.go:15-18](). 

* **Implementation & Data Flow**: `Run()` resolves the `claude` binary by checking `PATH` and fallback locations (`~/.local/bin/claude` or `~/.claude/local/claude`), verifies installer dependencies (`curl`, `bash`, or `powershell` on Windows), optionally runs the official installer script if missing, and executes the command with injected environment variables [cmd/launch/claude.go:29-65, 90-169]().
* **Environment Injection**: `envVars()` overrides API routing by setting `ANTHROPIC_BASE_URL` to the local Ollama instance (`envconfig.Host().String()`), nullifying `ANTHROPIC_API_KEY`, setting `ANTHROPIC_AUTH_TOKEN=ollama`, and mapping model tiers (`ANTHROPIC_DEFAULT_OPUS_MODEL`, `ANTHROPIC_DEFAULT_SONNET_MODEL`, `ANTHROPIC_DEFAULT_HAIKU_MODEL`, `CLAUDE_CODE_SUBAGENT_MODEL`) to the requested Ollama model [cmd/launch/claude.go:67-88, 179-198]().

*Sources: cmd/launch/claude.go:15-198*

### 2.2 OpenCode
`OpenCode` implements both `Runner` and `Editor` to integrate OpenCode with Ollama [cmd/launch/opencode.go:21-26]().

* **Implementation & Data Flow**: Rather than writing permanent configuration files to disk during run execution, `OpenCode` builds a JSON configuration payload in `Edit()` and passes it at execution time via the `OPENCODE_CONFIG_CONTENT` environment variable [cmd/launch/opencode.go:21-26, 62-64]().
* **Model State Sync**: It formats vision capabilities (`modalities.input`) and thinking parameters (`reasoningEffort`) based on model metadata [cmd/launch/opencode_test.go:165-208]().

*Sources: cmd/launch/opencode.go:21-228, cmd/launch/opencode_test.go:165-208*

### 2.3 OpenClaw
`Openclaw` manages OpenClaw agent instances, handling security prompts, daemon setup, and gateway lifecycle management [cmd/launch/openclaw.go:26-153]().

* **Implementation & Data Flow**: On first launch, it prompts the user regarding risk mitigation, executes `openclaw onboard --auth-choice ollama`, and configures base URLs using `envconfig.Host()` [cmd/launch/openclaw.go:30-92]().
* **Gateway Management**: `ensureGatewayReady()` checks port status (default port `18789`), restarts daemon instances via `openclaw daemon restart` to pick up configuration changes, or spawns a background gateway process (`openclaw gateway run --force`) before launching the terminal UI (`openclaw tui`) [cmd/launch/openclaw.go:139-213]().

*Sources: cmd/launch/openclaw.go:26-213*

### 2.4 Codex CLI
`Codex` implements `Runner` and `RestorableIntegration` to manage OpenAI Codex CLI sessions [cmd/launch/codex.go:20-29]().

* **Implementation & Data Flow**: `Run()` verifies version compatibility, ensures a local profile configuration exists under `~/.codex/ollama-launch.config.toml`, builds a model catalog JSON file containing tool-capable Ollama models, and executes `codex` with the `--profile ollama-launch` argument [cmd/launch/codex.go:38-82]().
* **Restoration**: `Restore()` removes the managed profile configuration and cleans up unused model catalog files, supporting rollback via `ollama launch codex --restore` [cmd/launch/codex.go:84-148]().

*Sources: cmd/launch/codex.go:20-148*

### 2.5 Hermes Agent and Hermes Desktop
`Hermes` and `HermesDesktop` integrate the Nous Research Hermes agent [cmd/launch/hermes.go:69-71, 89-93]().

* **Implementation & Data Flow**: Hermes reads its primary model and provider definitions from configuration files. `Configure()` rewrites YAML configurations, mapping the `ollama-launch` provider to `http://127.0.0.1:11434/v1` with a placeholder API key (`ollama`), and injects toolsets [cmd/launch/hermes_test.go:132-195]().
* **Interactive Setup**: Users can run `ollama launch hermes` to automatically verify dependencies, prompt for installation, and initiate the agent gateway [cmd/launch/hermes.go:73-87]().

*Sources: cmd/launch/hermes.go:69-152, cmd/launch/hermes_test.go:132-195*

### 2.6 Additional CLI Tools (Pi, Kimi, Droid, Cline, DeepSeek Harness, Goose)
Ollama provides launcher modules for several other terminal agents:
* **Pi / Kimi / Droid**: Configure environment overrides and direct API base URL redirection to Ollama's OpenAI compatibility endpoints (`/v1`).
* **Cline / DeepSeek Harness / Goose**: Inject configuration files into agent directories establishing local model parameters and endpoint routing.

*Sources: cmd/launch/pi.go, cmd/launch/kimi.go, cmd/launch/droid.go, cmd/launch/cline.go, cmd/launch/deepseek_harness.go*

---

## 3. Desktop and IDE Integrations

### 3.1 Codex and ChatGPT Desktop App
`Codex` (and related desktop integrations) integrate Ollama models into desktop applications using model catalog injection and profile redirection [cmd/launch/codex.go:20-82]().

* **Implementation & Data Flow**: 
  1. Reads native configuration files [cmd/launch/codex.go:84-88]().
  2. Generates a combined model catalog merging Ollama models with native entries [cmd/launch/codex_test.go:70-103]().
  3. Writes routing profiles processed by the launcher to route model invocations back to local Ollama endpoints [cmd/launch/codex.go:178-189]().

Title: Natural Language Space to Code Entity Space Routing for Codex
```mermaid
graph TD
    User["NaturalLanguagePrompt"] -->|CodexDesktop| App["Codex / ChatGPT Desktop App"]
    App -->|HTTPS Request| Config["launch.Codex Config File"]
    Config -->|Base URL Routing| OllamaServer["api.Client /v1"]
    OllamaServer -->|Inference Execution| Runner["llm.LlamaServer"]

    subgraph "Code Entity Space"
        Config
        OllamaServer
        Runner
    end

    Sources: cmd/launch/codex.go:38-82, api/client.go:1-50
```
*Sources: cmd/launch/codex.go:38-82, api/client.go:1-50*

### 3.2 Claude Desktop
Claude Desktop routing is managed by normalizing incoming desktop traffic through `internal/proxy`, translating Anthropic message formats and tool calls into Ollama native schema or OpenAI compatibility layers.

*Sources: internal/proxy/*

### 3.3 VS Code and JetBrains Extensions
The VS Code and JetBrains extensions discover local models via `http://127.0.0.1:11434` and inject them into IDE language model APIs [docs/integrations/vscode.mdx:1-25]().

* **Context Length Handling**: Because extensions may report maximum model context limits even when Ollama allocates smaller run-time windows, users configure memory bounds via Ollama settings [docs/integrations/vscode.mdx:43-48](). Troubleshooting commands query health endpoints directly [docs/integrations/vscode.mdx:51-58]().

*Sources: docs/integrations/vscode.mdx:1-58*

---

## Summary of Integration Parameters

| Integration | Configuration File / Env Var | Default Endpoint | Key Target Struct |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `ANTHROPIC_BASE_URL` | `http://127.0.0.1:11434` | `launch.Claude` [cmd/launch/claude.go:16]() |
| **OpenCode** | `OPENCODE_CONFIG_CONTENT` | `http://127.0.0.1:11434/v1` | `launch.OpenCode` [cmd/launch/opencode.go:30]() |
| **OpenClaw** | `~/.openclaw/openclaw.json` | `http://127.0.0.1:11434` | `launch.Openclaw` [cmd/launch/openclaw.go:26]() |
| **Codex CLI** | `~/.codex/config.toml` | `http://127.0.0.1:11434/v1` | `launch.Codex` [cmd/launch/codex.go:21]() |
| **Hermes Agent** | `~/.hermes/config.yaml` | `http://127.0.0.1:11434/v1` | `launch.Hermes` [cmd/launch/hermes.go:69]() |
| **VS Code** | Extension Settings | `http://127.0.0.1:11434` | VS Code Language Model API |

*Sources: cmd/launch/claude.go:16, cmd/launch/opencode.go:30, cmd/launch/openclaw.go:26, cmd/launch/codex.go:21, cmd/launch/hermes.go:69, docs/integrations/vscode.mdx:20-25*

---

# Page: Parsers and Renderers

# Parsers and Renderers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/types_test.go](api/types_test.go)
- [integration/reg_fast_test.go](integration/reg_fast_test.go)
- [integration/thinking_test.go](integration/thinking_test.go)
- [integration/tools_routes_test.go](integration/tools_routes_test.go)
- [mlxrunner/model/gemma4/gemma4.go](mlxrunner/model/gemma4/gemma4.go)
- [model/parsers/cogito.go](model/parsers/cogito.go)
- [model/parsers/cogito_test.go](model/parsers/cogito_test.go)
- [model/parsers/deepseek3.go](model/parsers/deepseek3.go)
- [model/parsers/deepseek3_test.go](model/parsers/deepseek3_test.go)
- [model/parsers/functiongemma.go](model/parsers/functiongemma.go)
- [model/parsers/functiongemma_test.go](model/parsers/functiongemma_test.go)
- [model/parsers/gemma4.go](model/parsers/gemma4.go)
- [model/parsers/gemma4_test.go](model/parsers/gemma4_test.go)
- [model/parsers/glm46.go](model/parsers/glm46.go)
- [model/parsers/glm46_test.go](model/parsers/glm46_test.go)
- [model/parsers/glm47.go](model/parsers/glm47.go)
- [model/parsers/glm47_test.go](model/parsers/glm47_test.go)
- [model/parsers/laguna.go](model/parsers/laguna.go)
- [model/parsers/laguna_test.go](model/parsers/laguna_test.go)
- [model/parsers/lfm2.go](model/parsers/lfm2.go)
- [model/parsers/lfm2_test.go](model/parsers/lfm2_test.go)
- [model/parsers/mimo_test.go](model/parsers/mimo_test.go)
- [model/parsers/ministral.go](model/parsers/ministral.go)
- [model/parsers/ministral_test.go](model/parsers/ministral_test.go)
- [model/parsers/olmo3.go](model/parsers/olmo3.go)
- [model/parsers/olmo3_test.go](model/parsers/olmo3_test.go)
- [model/parsers/olmo3_think.go](model/parsers/olmo3_think.go)
- [model/parsers/olmo3_think_test.go](model/parsers/olmo3_think_test.go)
- [model/parsers/parsers.go](model/parsers/parsers.go)
- [model/parsers/parsers_test.go](model/parsers/parsers_test.go)
- [model/parsers/qwen3.go](model/parsers/qwen3.go)
- [model/parsers/qwen35.go](model/parsers/qwen35.go)
- [model/parsers/qwen35_test.go](model/parsers/qwen35_test.go)
- [model/parsers/qwen3_test.go](model/parsers/qwen3_test.go)
- [model/parsers/qwen3vl.go](model/parsers/qwen3vl.go)
- [model/parsers/qwen3vl_nonthinking_test.go](model/parsers/qwen3vl_nonthinking_test.go)
- [model/parsers/qwen3vl_thinking_test.go](model/parsers/qwen3vl_thinking_test.go)
- [model/parsers/testhelpers_test.go](model/parsers/testhelpers_test.go)
- [model/renderers/deepseek3.go](model/renderers/deepseek3.go)
- [model/renderers/deepseek3_test.go](model/renderers/deepseek3_test.go)
- [model/renderers/flint.go](model/renderers/flint.go)
- [model/renderers/flint_json.go](model/renderers/flint_json.go)
- [model/renderers/flint_reference_test.go](model/renderers/flint_reference_test.go)
- [model/renderers/flint_test.go](model/renderers/flint_test.go)
- [model/renderers/functiongemma.go](model/renderers/functiongemma.go)
- [model/renderers/functiongemma_test.go](model/renderers/functiongemma_test.go)
- [model/renderers/gemma4.go](model/renderers/gemma4.go)
- [model/renderers/gemma4_reference_test.go](model/renderers/gemma4_reference_test.go)
- [model/renderers/laguna.go](model/renderers/laguna.go)
- [model/renderers/laguna_test.go](model/renderers/laguna_test.go)
- [model/renderers/lfm2.go](model/renderers/lfm2.go)
- [model/renderers/lfm2_test.go](model/renderers/lfm2_test.go)
- [model/renderers/mimo.go](model/renderers/mimo.go)
- [model/renderers/mimo_reference_test.go](model/renderers/mimo_reference_test.go)
- [model/renderers/nemotron3nano.go](model/renderers/nemotron3nano.go)
- [model/renderers/nemotron3nano_test.go](model/renderers/nemotron3nano_test.go)
- [model/renderers/olmo3.go](model/renderers/olmo3.go)
- [model/renderers/olmo3_test.go](model/renderers/olmo3_test.go)
- [model/renderers/olmo3_think.go](model/renderers/olmo3_think.go)
- [model/renderers/olmo3_think_test.go](model/renderers/olmo3_think_test.go)
- [model/renderers/qwen35.go](model/renderers/qwen35.go)
- [model/renderers/qwen35_test.go](model/renderers/qwen35_test.go)
- [model/renderers/qwen38_test.go](model/renderers/qwen38_test.go)
- [model/renderers/qwen3coder.go](model/renderers/qwen3coder.go)
- [model/renderers/qwen3coder_test.go](model/renderers/qwen3coder_test.go)
- [model/renderers/qwen3vl.go](model/renderers/qwen3vl.go)
- [model/renderers/qwen3vl_nonthinking_test.go](model/renderers/qwen3vl_nonthinking_test.go)
- [model/renderers/qwen3vl_thinking_test.go](model/renderers/qwen3vl_thinking_test.go)
- [model/renderers/renderer.go](model/renderers/renderer.go)
- [model/renderers/renderer_test.go](model/renderers/renderer_test.go)
- [model/renderers/testdata/flint_chat_template.jinja](model/renderers/testdata/flint_chat_template.jinja)
- [model/renderers/testdata/gemma4_31b_chat_template.jinja2](model/renderers/testdata/gemma4_31b_chat_template.jinja2)
- [model/renderers/testdata/gemma4_e2b_chat_template.jinja2](model/renderers/testdata/gemma4_e2b_chat_template.jinja2)
- [model/renderers/testdata/gemma4_nemotron_chat_template.jinja2](model/renderers/testdata/gemma4_nemotron_chat_template.jinja2)
- [model/renderers/testdata/laguna_v2_chat_template.jinja2](model/renderers/testdata/laguna_v2_chat_template.jinja2)
- [model/renderers/testdata/laguna_v8_chat_template.jinja2](model/renderers/testdata/laguna_v8_chat_template.jinja2)
- [model/renderers/testdata/mimo_v26_chat_template.jinja](model/renderers/testdata/mimo_v26_chat_template.jinja)
- [model/renderers/testdata/qwen38_chat_template.jinja](model/renderers/testdata/qwen38_chat_template.jinja)
- [model/renderers/testhelpers_test.go](model/renderers/testhelpers_test.go)
- [server/show_safetensors.go](server/show_safetensors.go)
- [server/show_safetensors_test.go](server/show_safetensors_test.go)

</details>



## Purpose and Scope

This page details the parser (`model/parsers`) and renderer (`model/renderers`) registries in Ollama, which handle model-specific prompt formatting and output processing across various architectures. Parsers extract structured information (such as thinking tags, tool calls, and reasoning blocks) from model output streams via the `Parser` interface [model/parsers/parsers.go:12-29](), while renderers convert structured API messages, tools, and think values into model-specific prompt strings via the `Renderer` interface [model/renderers/renderer.go:10-14]().

Sources: [model/parsers/parsers.go:12-29](), [model/renderers/renderer.go:10-14]()

---

## System Overview & Registry Architecture

The parser and renderer registries map model family names to concrete constructor functions. When a model is loaded or an inference request is dispatched, Ollama resolves the appropriate parser and renderer using registration lookups in `model/parsers/parsers.go` and `model/renderers/renderer.go`.

### Data Flow Architecture: Natural Language Space to Code Entity Space

```mermaid
graph TB
    subgraph Natural_Language_Space["Natural Language Space"]
        APIRequest["api.Message, api.Tool, api.ThinkValue"]
        ModelPrompt["Prompt String"]
        ModelOutput["Raw Model Stream"]
        APIResponse["api.ChatResponse"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        RendererRegistry["renderers.RendererRegistry<br/>model/renderers/renderer.go"]
        RendererImpl["renderers.Renderer Interface<br/>model/renderers/renderer.go"]
        ParserRegistry["parsers.ParserRegistry<br/>model/parsers/parsers.go"]
        ParserImpl["parsers.Parser Interface<br/>model/parsers/parsers.go"]
    end

    APIRequest --> RendererRegistry
    RendererRegistry --> RendererImpl
    RendererImpl --> ModelPrompt
    ModelPrompt --> ModelOutput
    ModelOutput --> ParserRegistry
    ParserRegistry --> ParserImpl
    ParserImpl --> APIResponse
```
Sources: [model/parsers/parsers.go:12-35](), [model/renderers/renderer.go:10-21]()

---

## Parser System

Parsers process model output streams incrementally to separate regular text content from structured components like reasoning blocks and tool calls.

### Parser Interface and Lifecycle

The `Parser` interface is defined in `model/parsers/parsers.go`:

| Method | Signature | Description |
|--------|-----------|-------------|
| `Init` | `Init(tools []api.Tool, lastMessage *api.Message, thinkValue *api.ThinkValue) []api.Tool` | Initializes parser state and configures tool definitions or prefill handling. |
| `Add` | `Add(s string, done bool) (content string, thinking string, calls []api.ToolCall, err error)` | Processes a stream chunk and returns extracted text, thinking content, and tool calls. |
| `PreservedTokens` | `PreservedTokens() []string` | Returns grammar tokens that must remain visible in detokenized output. |
| `ThinkingClose` | `ThinkingClose() []string` | Returns stop markers that terminate thinking phases. |
| `HasToolSupport` | `HasToolSupport() bool` | Indicates whether function calling is supported. |
| `HasThinkingSupport` | `HasThinkingSupport() bool` | Indicates whether reasoning/thinking output is supported. |

Sources: [model/parsers/parsers.go:12-29]()

### Parser Registry Lookup

`ParserForName` resolves parser constructors and built-in fallbacks:

```mermaid
graph TD
    Start["ParserForName(name string)"] --> CheckReg["registry.constructors[name]"]
    CheckReg -- "Found" --> ReturnParser["Return Parser Instance"]
    CheckReg -- "Not Found" --> SwitchBlock["Switch name case"]
    SwitchBlock --> ReturnParser
```
Sources: [model/parsers/parsers.go:49-122]()

### Per-Model Parsers

The registry supports a wide range of architectures:
- **Qwen3 / Qwen3-thinking / Qwen3-Coder**: Managed by `Qwen3Parser` [model/parsers/parsers.go:58-61](), `Qwen3CoderParser` [model/parsers/parsers.go:66-67](), and `Qwen35Parser` [model/parsers/parsers.go:62-63]().
- **Qwen3-VL**: `Qwen3VLParser` with optional thinking support [model/parsers/parsers.go:68-71]().
- **Gemma4**: `Gemma4Parser` with state machine handling for `<|channel>`, `<channel|>`, `<|tool_call>`, and `<tool_call|>` [model/parsers/gemma4.go:35-44]().
- **GLM4.6 / GLM4.7**: `GLM47Parser` [model/parsers/parsers.go:90-91]() and XML tool call elements.
- **GLM-OCR**: `GlmOcrParser` [model/parsers/parsers.go:98-99]().
- **Laguna / LagunaV8**: `LagunaParser` and `LagunaV8Parser` (`poolside-v1`) [model/parsers/parsers.go:110-113]().
- **Olmo3**: `Olmo3Parser` and `Olmo3ThinkParser` [model/parsers/parsers.go:82-85]().
- **LFM2**: `LFM2Parser` with optional thinking support [model/parsers/parsers.go:100-103]().
- **DeepSeek3**: `DeepSeek3Parser` [model/parsers/parsers.go:80-81]().
- **Nemotron**: `Nemotron3NanoParser` managing `<think>` and tool parsing [model/parsers/parsers.go:86-87]().
- **Cogito**: `CogitoParser` [model/parsers/parsers.go:78-79]().
- **Glimmer**: `GlimmerParser` [model/parsers/parsers.go:116-117]().
- **Ministral**: `MinistralParser` [model/parsers/parsers.go:72-73]().
- **FunctionGemma**: `FunctionGemmaParser` [model/parsers/parsers.go:88-89]().
- **Cohere**: `CohereParser` [model/parsers/parsers.go:114-115]().

Sources: [model/parsers/parsers.go:49-122](), [model/parsers/gemma4.go:35-44]()

---

## Renderer System

Renderers transform API messages, tool declarations, and thinking parameters into structured text prompts sent to the runner.

### Renderer Interface and Resolution

The `Renderer` interface is defined in `model/renderers/renderer.go`:

```go
type Renderer interface {
	Thinking() *model.Thinking
	Render(messages []api.Message, tools []api.Tool, think *api.ThinkValue) (string, error)
	LeadingBOS() string
}
```
Sources: [model/renderers/renderer.go:10-14]()

Renderers are registered via `RendererRegistry` and resolved using `rendererForName`:

```mermaid
graph TD
    Req["RenderWithRenderer(name, msgs, tools, think)"] --> Lookup["rendererForName(name)"]
    Lookup --> RegCheck["registry.renderers[name]"]
    RegCheck -- "Found Constructor" --> ExecuteRender["renderer.Render(...)"]
    RegCheck -- "Not Found" --> SwitchFallback["Switch name Fallback Registry"]
    SwitchFallback --> ExecuteRender
```
Sources: [model/renderers/renderer.go:28-46](), [model/renderers/renderer.go:57-145]()

### Per-Model Renderers

- **Gemma4**: `Gemma4Renderer` handles `<bos>`, `<|turn>`, `<|channel>`, and Gemma-specific tool markup [model/renderers/gemma4.go:15-24]().
- **Qwen3 Series**: `Qwen3CoderRenderer`, `Qwen3VLRenderer`, `Qwen35Renderer`, and `Qwen38Renderer` handle role turns and thinking directives [model/renderers/renderer.go:66-83]().
- **GLM4.7 & GLM-OCR**: `GLM47Renderer` and `GlmOcrRenderer` [model/renderers/renderer.go:118-123]().
- **Laguna & Poolside**: `LagunaRenderer` and `LagunaV8Renderer` [model/renderers/renderer.go:134-137]().
- **Olmo3**: `Olmo3Renderer` and `Olmo3ThinkRenderer` with extended system message options [model/renderers/renderer.go:90-103]().
- **LFM2**: `LFM2Renderer` with thinking variant [model/renderers/renderer.go:124-127]().
- **DeepSeek3**: `DeepSeek3Renderer` (e.g., `deepseek3.1`) [model/renderers/renderer.go:87-89]().
- **Nemotron**: `Nemotron3NanoRenderer` (v3 and v3.5 variants) [model/renderers/renderer.go:104-109]().
- **Cogito**: `CogitoRenderer` [model/renderers/renderer.go:84-86]().
- **Glimmer**: `GlimmerRenderer` [model/renderers/renderer.go:140-141]().
- **FunctionGemma**: `FunctionGemmaRenderer` [model/renderers/renderer.go:116-117]().
- **Cohere**: `CohereRenderer` [model/renderers/renderer.go:138-139]().

Sources: [model/renderers/renderer.go:57-145](), [model/renderers/gemma4.go:15-24]()

---

## Renderer/Parser Resolution and Execution Flow

When generating completions or chat responses, Ollama inspects the model manifest metadata or configuration parameters to select the correct renderer and parser name. If no explicit override is provided, the system falls back to family-based matching or `passthrough` behavior [model/parsers/parsers.go:74-75](), [model/renderers/renderer.go:40-46]().

### Request-Response Execution Pipeline

```mermaid
graph LR
    subgraph Natural_Language_Space["Natural Language Space"]
        UserMsgs["api.Message List"]
        PromptStr["Rendered Prompt String"]
        TokenStream["Stream of Tokens"]
        StructuredResp["Structured ChatResponse"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        RendererFunc["renderers.RenderWithRenderer()"]
        RunnerExec["llm.LlamaServer.Completion()"]
        ParserFunc["parsers.ParserForName().Add()"]
    end

    UserMsgs --> RendererFunc
    RendererFunc --> PromptStr
    PromptStr --> RunnerExec
    RunnerExec --> TokenStream
    TokenStream --> ParserFunc
    ParserFunc --> StructuredResp
```
Sources: [model/renderers/renderer.go:40-46](), [model/parsers/parsers.go:49-122](), [model/parsers/parsers.go:18]()

Unit tests in `model/parsers/parsers_test.go` and `model/renderers/renderer_test.go` validate that custom registrations override built-in defaults correctly [model/renderers/renderer_test.go:20-35]().

Sources: [model/parsers/parsers.go:49-122](), [model/renderers/renderer.go:40-145](), [model/renderers/renderer_test.go:20-116]()

---

# Page: Web Search and Agent Capabilities

# Web Search and Agent Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/tools/browser.go](app/tools/browser.go)
- [app/tools/browser_test.go](app/tools/browser_test.go)
- [app/tools/url_policy.go](app/tools/url_policy.go)
- [app/tools/url_policy_test.go](app/tools/url_policy_test.go)
- [app/tools/web_fetch.go](app/tools/web_fetch.go)
- [app/tools/web_search.go](app/tools/web_search.go)
- [app/ui/app/src/components/StreamingMarkdownContent.test.tsx](app/ui/app/src/components/StreamingMarkdownContent.test.tsx)
- [app/ui/app/src/components/StreamingMarkdownContent.tsx](app/ui/app/src/components/StreamingMarkdownContent.tsx)
- [app/ui/app/src/index.css](app/ui/app/src/index.css)
- [app/ui/app/src/lib/highlighter.ts](app/ui/app/src/lib/highlighter.ts)
- [docs/api/balance.mdx](docs/api/balance.mdx)
- [docs/api/cloud-usage.mdx](docs/api/cloud-usage.mdx)
- [middleware/openai.go](middleware/openai.go)
- [middleware/openai_test.go](middleware/openai_test.go)
- [middleware/responses_errors_test.go](middleware/responses_errors_test.go)
- [middleware/responses_input_content_test.go](middleware/responses_input_content_test.go)
- [middleware/responses_tool_search_test.go](middleware/responses_tool_search_test.go)
- [middleware/responses_web_search_test.go](middleware/responses_web_search_test.go)
- [openai/openai.go](openai/openai.go)
- [openai/openai_test.go](openai/openai_test.go)
- [openai/responses.go](openai/responses.go)
- [openai/responses_compact.go](openai/responses_compact.go)
- [openai/responses_compact_foreign_test.go](openai/responses_compact_foreign_test.go)
- [openai/responses_compact_names_test.go](openai/responses_compact_names_test.go)
- [openai/responses_compact_test.go](openai/responses_compact_test.go)
- [openai/responses_errors.go](openai/responses_errors.go)
- [openai/responses_input_content_test.go](openai/responses_input_content_test.go)
- [openai/responses_test.go](openai/responses_test.go)
- [server/cloud_proxy.go](server/cloud_proxy.go)
- [server/cloud_proxy_anthropic_test.go](server/cloud_proxy_anthropic_test.go)
- [server/cloud_proxy_test.go](server/cloud_proxy_test.go)
- [server/responses_compact.go](server/responses_compact.go)
- [server/responses_compact_test.go](server/responses_compact_test.go)
- [server/responses_compact_truncation_test.go](server/responses_compact_truncation_test.go)
- [server/routes_cloud_test.go](server/routes_cloud_test.go)
- [server/routes_reporting_test.go](server/routes_reporting_test.go)
- [server/routes_web_experimental_test.go](server/routes_web_experimental_test.go)

</details>



This page documents Ollama's web search API and middleware integrations, agentic workflows, built-in tools (`web_search`, `web_fetch`, `browser`), URL security policies, session compaction mechanisms, and model recommendations.

---

## 1. Web Search API and Middleware

Ollama's middleware layer intercepts and translates requests for external agentic capabilities such as Anthropic Messages API web search extensions, OpenAI-compatible response compaction, and cloud proxy orchestration.

### Middleware Architecture and Execution Flow
The web search middleware inspects incoming responses for web search tool calls, coordinates search execution against upstream web search endpoints, and formats the returned search data into tool result blocks (`web_search_tool_result`) [middleware/anthropic.go:91-117](). Additionally, `server.cloudPassthroughMiddleware` handles incoming zstd-compressed or standard cloud-targeted model requests and flags web search orchestration keys [server/cloud_proxy.go:74-137]().

```mermaid
graph TD
    Client["HTTP Client Request"] --> Server["gin.Engine Server"]
    Server --> CloudProxy["server.cloudPassthroughMiddleware()"]
    CloudProxy --> Check{"hasWebSearchTool()"}
    Check -- "Yes" --> SetKey["c.Set(cloudWebSearchOrchestrationKey)"]
    SetKey --> Middleware["middleware.WebSearchResponsesWriter"]
    Middleware --> Worker["runWebSearchLoop()"]
    Worker --> API["api.Client Web Search API"]
    API --> Inject["Inject Web Search Tool Result"]
    Inject --> Model["Re-invoke api.ChatRequest"]
    Check -- "No" --> Passthrough["proxyCloudRequest()"]
```
Sources: [middleware/anthropic.go:91-117](), [server/cloud_proxy.go:74-137](), [middleware/responses_web_search_test.go:36-57]()

- **`middleware.WebSearchAnthropicWriter`**: Intercepts responses containing `web_search` tool definitions or calls, managing both synchronous and asynchronous execution loops while formatting Anthropic-format responses [middleware/anthropic.go:91-117](), [middleware/anthropic.go:209-224]().
- **`middleware.WebSearchResponsesWriter`**: Manages OpenAI/Responses-compatible web search tool execution, performing follow-up model chats with populated search results [middleware/responses_web_search_test.go:36-57]().
- **Error Handling**: Handles search errors via tool result error blocks and formats quota or connection exceptions [anthropic/anthropic.go:162-166](), [middleware/anthropic.go:119-136]().

Sources: [middleware/anthropic.go:91-224](), [anthropic/anthropic.go:117-167](), [middleware/responses_web_search_test.go:36-153]()

---

## 2. Built-in Tools and URL Policy

Ollama includes desktop and CLI-native tools for interacting with the web and local filesystem. These tools are governed by strict URL validation policies.

### Tool Catalog

| Tool Name | Purpose | Implementation Package / File |
| :--- | :--- | :--- |
| `web_search` | Executes queries against web search backends to retrieve relevant URLs and snippets. | `app/tools/web_search.go` |
| `web_fetch` | Downloads and parses text content from a specified URL. | `app/tools/web_fetch.go` |
| `browser` | Performs headless browser automation and page scraping. | `app/tools/browser.go` |

Sources: [app/tools/web_search.go](), [app/tools/web_fetch.go](), [app/tools/browser.go]()

### URL Policy Enforcement
To prevent security vulnerabilities like Server-Side Request Forgery (SSRF) and local file exfiltration, all outgoing web requests pass through security checks defined in `url_policy.go` [app/tools/url_policy.go]().

```mermaid
classDiagram
    class urlPolicy {
        <<app/tools/url_policy.go>>
        ValidateURL(url string) error
        CheckScheme(u *url.URL) error
        CheckHost(u *url.URL) error
    }
    class WebFetchTool {
        <<app/tools/web_fetch.go>>
        Execute(ctx, args)
    }
    class BrowserTool {
        <<app/tools/browser.go>>
        Navigate(url)
    }
    
    WebFetchTool --> urlPolicy : "Validates target URL"
    BrowserTool --> urlPolicy : "Enforces navigation bounds"
```
Sources: [app/tools/url_policy.go](), [app/tools/web_fetch.go](), [app/tools/browser.go]()

- **Scheme Validation**: Restricted strictly to `http` and `https` protocols to block file, ftp, or custom scheme injection [app/tools/web_fetch.go:138]().
- **Host Filtering**: Rejects requests targeting loopback addresses, local network interfaces, and private cloud metadata endpoints.

Sources: [app/tools/url_policy.go](), [app/tools/web_fetch.go:138](), [app/tools/browser.go]()

---

## 3. Session Compaction and Responses API

To handle long-running agentic conversations and maintain context window efficiency, Ollama implements session compaction via the `/v1/responses` compatibility layer [openai/responses_compact.go:1-197]().

### Compaction Mechanics and Data Flow
- **`openai.PrepareTriggeredCompaction`**: Recognizes terminal triggers (`compaction_trigger`) from remote clients (e.g., Codex v2 clients) [openai/responses_compact.go:121-146]().
- **`openai.PrepareStandaloneCompaction`**: Validates standalone compaction requests on `POST /v1/responses/compact` [openai/responses_compact.go:149-164]().
- **Preservation of Protected State**: The compactor trims older transcript items while strictly preserving system instructions, developer prompts, active tool-call/output pairs, and the most recent user turn [openai/responses_compact_test.go:14-72]().

```mermaid
graph TD
    Request["POST /v1/responses compaction_trigger"] --> Prepare["openai.PrepareTriggeredCompaction()"]
    Prepare --> Expand["openai.ExpandResponsesCompactionInput()"]
    Expand --> Plan["openai.ResponsesCompactionPlan"]
    Plan --> Trim["TrimForContextLimit()"]
    Trim --> Summary["SummaryRequest()"]
    Summary --> LLM["Summarization Model"]
    LLM --> Result["openai.ResponsesCompactionResult"]
    Result --> Store["Store OllamaCompactionPayload"]
```
Sources: [openai/responses_compact.go:121-186](), [openai/responses_compact_test.go:14-53]()

- **Server Handlers**: `server.ResponsesCompactHandler` coordinates compaction requests and invokes fallback inferencing loops if context overflows occur [server/responses_compact_test.go:56-132]().

Sources: [openai/responses_compact.go:1-197](), [openai/responses_compact_test.go:1-134](), [server/responses_compact_test.go:1-1023]()

---

## 4. Model Recommendations

Ollama includes built-in model recommendation logic to suggest appropriate models for specific agentic capabilities, web tasks, and coding integrations [server/model_recommendations.go]().

- **Capability Matching**: Evaluates whether a loaded or available model supports tool calling, JSON mode, or extended context required for agents.
- **Dynamic Routing**: Recommends optimal models when tools like `web_search` or code interpreters are invoked.
- **Caching and Synchronization**: The recommendations cache (`server.modelRecommendationsCache`) periodically refreshes remote configurations via signed HTTP requests [server/model_recommendations_test.go:66-103](). On signing failure, the cache gracefully falls back to existing local recommendation states [server/model_recommendations_test.go:139-169]().

```mermaid
graph TD
    Cache["server.modelRecommendationsCache"] --> Check{"Refresh Triggered"}
    Check --> Sign["cloudProxySignRequest()"]
    Sign -- "Success" --> Fetch["HTTP GET modelRecommendationsURL"]
    Fetch --> Parse["Parse api.ModelRecommendationsResponse"]
    Parse --> Save["Persist Snapshot File"]
    Sign -- "Failure" --> Fallback["Preserve Stale Recommendations"]
```
Sources: [server/model_recommendations.go](), [server/model_recommendations_test.go:66-169]()

Sources: [server/model_recommendations.go](), [server/model_recommendations_test.go:30-206]()

---

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/README.md](app/README.md)
- [app/cmd/app/app.go](app/cmd/app/app.go)
- [app/cmd/app/app_test.go](app/cmd/app/app_test.go)
- [app/cmd/app/app_windows.go](app/cmd/app/app_windows.go)
- [app/dialog/dlgs_windows.go](app/dialog/dlgs_windows.go)
- [app/ui/app/index.html](app/ui/app/index.html)
- [app/ui/app/public/launch-icons/deepseek-harness.svg](app/ui/app/public/launch-icons/deepseek-harness.svg)
- [app/ui/app/src/components/Logo.tsx](app/ui/app/src/components/Logo.tsx)
- [app/ui/app/src/lib/launchCommands.ts](app/ui/app/src/lib/launchCommands.ts)
- [app/updater/updater_darwin.go](app/updater/updater_darwin.go)
- [app/updater/updater_windows.go](app/updater/updater_windows.go)
- [app/webview/webview.h](app/webview/webview.h)
- [app/wintray/eventloop.go](app/wintray/eventloop.go)
- [discover/native_probe.go](discover/native_probe.go)

</details>



The Ollama Desktop Application provides a native graphical interface for macOS and Windows users to interact with local and cloud-based Large Language Models (LLMs). It integrates a React-based chat interface with the core Ollama Go backend, providing features like message persistence, model management, automated updates, and agent app integrations.

This is a PARENT page. Below is a high-level overview of the desktop application subsystems. For comprehensive technical details, refer to the linked child pages.

---

## 1. Application Architecture

The desktop application is built as a hybrid system utilizing a Go-based backend (`app/cmd/app/app.go`) to supervise the server lifecycle, manage SQLite storage (`store.Store`), and coordinate platform integration through system trays (`wintray`) and native window bindings [app/cmd/app/app.go:35-39](), [app/cmd/app/app_windows.go:168](). 

Startup flows handle single-instance enforcement, command-line flags (such as `--fast-startup`, `-dev`, and `background`), log rotation [app/cmd/app/app.go:109](), and dynamic port binding for the internal UI server [app/cmd/app/app.go:189-206]().

**Component Bridge: Natural Language Space to Code Entity Space**
```mermaid
graph TD
    subgraph "Go Backend app/cmd/app/app.go"
        Main["main()"]
        Store["store.Store app/store"]
        UIServer["ui.Server app/ui"]
        Wv["Webview app/cmd/app"]
        Registry["tools.Registry app/tools"]
    end

    subgraph "React Frontend ui/app"
        API["api.ts"]
        Hooks["useUser.ts / useCloudStatus.ts"]
        Views["Settings.tsx / LaunchCommands.tsx"]
    end

    Main -->|Init| Store
    Main -->|Init| UIServer
    Main -->|Init| Registry
    Main -->|Launch| Wv
    Wv -->|Render| Views
    Views --> Hooks
    Hooks --> API
    API -->|HTTP/JSON| UIServer
    UIServer -->|SQL| Store
```
Sources: [app/cmd/app/app.go:35-39](), [app/cmd/app/app.go:189-206](), [app/cmd/app/app.go:207-211]()

For details on the Go backend, webview integration, system tray supervision, installer packaging, and platform-specific components, see [Desktop App Architecture](#8.1).

---

## 2. Chat UI and Store

The primary user-facing interface is a React application providing multi-turn chat interactions, streaming responses, markdown rendering, and a settings manager. Unlike the CLI, the desktop app persists conversations and settings locally using a SQLite database [app/cmd/app/app.go:207-211]().

The frontend communicates with the Go backend via generated TypeScript API clients and `TanStack Query` to synchronize state for models, chats, and user preferences.

**Data Flow: UI to Database**
```mermaid
sequenceDiagram
    participant UI as "Settings.tsx"
    participant API as "api.ts"
    participant Go as "ui.Server"
    participant Store as "store.Store"

    UI->>API: "updateSettings(newSettings)"
    API->>Go: "POST /api/v1/settings"
    Go->>Store: "SetSettings(settings)"
    Store-->>Go: "error"
    Go-->>API: "HTTP 200 OK"
    API-->>UI: "Invalidate Query"
```
Sources: [app/cmd/app/app.go:207-211]()

For details on the React routes, onboarding flow, message persistence, and streaming markdown renderer, see [Chat UI and Store](#8.2).

---

## 3. Desktop Web Tools and Browser

To support agentic workflows, the desktop app incorporates built-in web tools managed via the `tools.Registry` package [app/cmd/app/app.go:29](). These tools include web search, web fetch, and browser automation capabilities.

The application enforces strict URL validation policies and cloud configuration settings to govern how models access external resources and interact with local environments.

For details on web search, fetch execution, browser automation, and URL policy enforcement, see [Desktop Web Tools and Browser](#8.3).

---

## 4. Desktop Proxy and Agent App Bindings

The desktop application includes integration layers designed to bridge external desktop clients (such as Claude Desktop and Codex Desktop) with local Ollama runtimes [app/ui/app/src/lib/launchCommands.ts:7-38](). 

The internal proxy layer normalizes incoming traffic, handles model mapping, applies autoreview rules, and manages error translations before forwarding requests to the inference backend.

**Agent Binding and Proxy Flow: Natural Language Space to Code Entity Space**
```mermaid
graph TD
    subgraph "External Clients"
        Claude["ClaudeDesktop app/ui/app/src/lib/launchCommands.ts"]
        Codex["CodexDesktop app/ui/app/src/lib/launchCommands.ts"]
    end

    subgraph "Desktop Proxy Layer"
        Proxy["internal/proxy"]
        Normalizer["RequestNormalizer"]
        Mapper["ModelMapper"]
    end

    subgraph "Ollama Runtime"
        Server["ollama serve"]
    end

    Claude -->|HTTP API| Proxy
    Codex -->|HTTP API| Proxy
    Proxy --> Normalizer
    Normalizer --> Mapper
    Mapper -->|Normalized Request| Server
```
Sources: [app/ui/app/src/lib/launchCommands.ts:7-38]()

For details on traffic normalization, model mapping, error translation, and settings UI controls, see [Desktop Proxy and Agent App Bindings](#8.4).

---

## 5. Automated Updates

The application includes an automated update subsystem (`app/updater`) responsible for checking, downloading, and applying application updates [app/cmd/app/app.go:31](). On both macOS and Windows, update notifications are surfaced through the system tray menu (`wintray`), allowing users to trigger graceful shutdowns and execute binary replacements (`updater.DoUpgrade`) [app/cmd/app/app_windows.go:136-145](), [app/cmd/app/app_windows.go:157-163]().

Sources: [app/cmd/app/app.go:31](), [app/cmd/app/app_windows.go:136-145](), [app/cmd/app/app_windows.go:157-163]()

---

# Page: Desktop App Architecture

# Desktop App Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/cmd/app/app.go](app/cmd/app/app.go)
- [app/cmd/app/app_darwin.go](app/cmd/app/app_darwin.go)
- [app/cmd/app/app_darwin.h](app/cmd/app/app_darwin.h)
- [app/cmd/app/app_darwin.m](app/cmd/app/app_darwin.m)
- [app/cmd/app/app_darwin_test.go](app/cmd/app/app_darwin_test.go)
- [app/cmd/app/app_test.go](app/cmd/app/app_test.go)
- [app/cmd/app/app_windows.go](app/cmd/app/app_windows.go)
- [app/cmd/app/claude_desktop_bindings_darwin.go](app/cmd/app/claude_desktop_bindings_darwin.go)
- [app/cmd/app/claude_desktop_status.go](app/cmd/app/claude_desktop_status.go)
- [app/dialog/cocoa/dlg.m](app/dialog/cocoa/dlg.m)
- [app/dialog/cocoa/dlg_darwin.go](app/dialog/cocoa/dlg_darwin.go)
- [app/dialog/dlgs_windows.go](app/dialog/dlgs_windows.go)
- [app/server/server.go](app/server/server.go)
- [app/server/server_test.go](app/server/server_test.go)
- [app/server/server_unix.go](app/server/server_unix.go)
- [app/server/server_windows.go](app/server/server_windows.go)
- [app/ui/app/index.html](app/ui/app/index.html)
- [app/ui/app/public/launch-icons/deepseek-harness.svg](app/ui/app/public/launch-icons/deepseek-harness.svg)
- [app/ui/app/src/components/ClaudeDesktopModelsSettings.interaction.test.tsx](app/ui/app/src/components/ClaudeDesktopModelsSettings.interaction.test.tsx)
- [app/ui/app/src/components/ClaudeDesktopModelsSettings.test.tsx](app/ui/app/src/components/ClaudeDesktopModelsSettings.test.tsx)
- [app/ui/app/src/components/ClaudeDesktopModelsSettings.tsx](app/ui/app/src/components/ClaudeDesktopModelsSettings.tsx)
- [app/ui/app/src/components/Logo.tsx](app/ui/app/src/components/Logo.tsx)
- [app/ui/app/src/components/Settings.tsx](app/ui/app/src/components/Settings.tsx)
- [app/ui/app/src/hooks/useFeaturedModels.ts](app/ui/app/src/hooks/useFeaturedModels.ts)
- [app/ui/app/src/hooks/useModels.ts](app/ui/app/src/hooks/useModels.ts)
- [app/ui/app/src/hooks/useSelectedModel.ts](app/ui/app/src/hooks/useSelectedModel.ts)
- [app/ui/app/src/lib/launchCommands.ts](app/ui/app/src/lib/launchCommands.ts)
- [app/updater/updater.go](app/updater/updater.go)
- [app/updater/updater_darwin.go](app/updater/updater_darwin.go)
- [app/updater/updater_darwin_test.go](app/updater/updater_darwin_test.go)
- [app/updater/updater_live_test.go](app/updater/updater_live_test.go)
- [app/updater/updater_test.go](app/updater/updater_test.go)
- [app/updater/updater_windows.go](app/updater/updater_windows.go)
- [app/updater/updater_windows_test.go](app/updater/updater_windows_test.go)
- [app/webview/webview.h](app/webview/webview.h)
- [app/wintray/eventloop.go](app/wintray/eventloop.go)
- [cmd/launch/claude_desktop.go](cmd/launch/claude_desktop.go)
- [cmd/launch/claude_desktop_test.go](cmd/launch/claude_desktop_test.go)
- [discover/native_probe.go](discover/native_probe.go)
- [envconfig/test_home_test.go](envconfig/test_home_test.go)
- [internal/proxy/claude_desktop_models.go](internal/proxy/claude_desktop_models.go)
- [internal/proxy/claude_desktop_models_test.go](internal/proxy/claude_desktop_models_test.go)
- [server/test_home_test.go](server/test_home_test.go)

</details>



The Ollama desktop application provides a native graphical interface for macOS and Windows, integrating a React frontend (`app/ui/app`) with a Go backend process (`app/cmd/app/app.go`) that manages UI servers, local model storage, system tray integration, platform dialogs, auto-updates, and platform-specific desktop integration proxies (such as Claude Desktop and Codex).

---

## 1. Core Process Supervision and Lifecycle

The Ollama desktop app runs as a multi-process supervisor. The main entry point `main()` in `app/cmd/app/app.go` initializes system-level dependencies, configures structured logging via `slog` [app/cmd/app/app.go:130-142](), parses command-line flags (`background`, `hidden`, `--fast-startup`, `-dev`) [app/cmd/app/app.go:61-102](), enforces single-instance compliance [app/cmd/app/app.go:148-153](), and starts both the HTTP UI server and the core backend runner.

```mermaid
graph TB
    subgraph "Main Process Entry"
        MainEntry["main() app/cmd/app/app.go"]
        LogSetup["logrotate.Rotate() app/cmd/app/app.go"]
        InstanceCheck["handleExistingInstance() app/cmd/app/app.go"]
        StoreInit["store.Store app/cmd/app/app.go"]
    end

    subgraph "UI Subsystem"
        WebView["wv.Run() app/cmd/app/app.go"]
        UIServer["net.Listen tcp:0 app/cmd/app/app.go"]
    end

    subgraph "Backend Supervisor"
        ManagedServer["server.Server app/server/server.go"]
        Subprocess["exec.Command ollama serve app/server/server.go"]
    end

    MainEntry --> LogSetup
    MainEntry --> InstanceCheck
    InstanceCheck --> StoreInit
    MainEntry --> WebView
    MainEntry --> UIServer
    MainEntry --> ManagedServer
    ManagedServer -->|"exec.Command"| Subprocess
    WebView -->|"Loads Loopback URL"| UIServer
```

**Diagram: Desktop Application Process and Communication Flow (Code Entity Space)**

Sources: [app/cmd/app/app.go:60-245](), [app/server/server.go:178-284]()

### Initialization Flow
1. **Logging & Rotation**: `logrotate.Rotate` archives previous logs, and `slog` is configured with file-line source tracking and text handlers [app/cmd/app/app.go:109-142]().
2. **Single-Instance Enforcement**: On Windows, existing instances are focused via Win32 calls or message passing [app/cmd/app/app_windows.go:77-83](); on macOS and Unix, duplicate instances resolve through process signals or bundle singletons via `handleExistingInstance()` [app/cmd/app/app.go:178-180]().
3. **Listener Assignment**: In production, the app listens on an ephemeral loopback port (`127.0.0.1:0`) [app/cmd/app/app.go:191](). In development mode (`-dev`), it binds to a fixed port (`127.0.0.1:3001`) and enables CORS headers to connect with Vite dev servers [app/cmd/app/app.go:187-215]().

Sources: [app/cmd/app/app.go:60-232](), [app/cmd/app/app_windows.go:77-83]()

---

## 2. Platform Components: Windows vs. macOS

The desktop application abstracts platform-specific windowing, system tray management, and native application integration behind unified Go interfaces and native binding layers.

### Windows Platform Components
- **WinTray Integration**: Implemented in `app/cmd/app/app_windows.go` via `wintray.NewTray`, managing the Win32 message loop, context menus, and update availability notifications [app/cmd/app/app_windows.go:167-179]().
- **Instance Focus**: Uses `User32.dll` lazy system calls (`BringWindowToTop`, `SetForegroundWindow`, `SetActiveWindow`) to surface running instances when duplicate launch triggers occur [app/cmd/app/app_windows.go:26-36]() [app/cmd/app/app_windows.go:77-83]().
- **Startup Launch**: Automatically registers a startup shortcut in the user's Start Menu Programs directory [app/cmd/app/app_windows.go:40]() [app/cmd/app/app_windows.go:232-235]().

Sources: [app/cmd/app/app_windows.go:26-179]()

### macOS Platform Components
- **Objective-C App Delegate & UI Elements**: `app/cmd/app/app_darwin.m` defines window delegates, custom switch controls (`MenuSwitch`), and integration app icon resolution (`integrationAppIcon`) for applications like Claude Desktop and ChatGPT [app/cmd/app/app_darwin.m:1-151]().
- **Webview & Bindings**: `app/cmd/app/app_darwin.go` controls window lifecycle (`StartUI`, `ShowUI`, `StopUI`) and binds Go functions to the webview runtime [app/cmd/app/app_darwin.go:127-164]().

Sources: [app/cmd/app/app_darwin.m:1-150](), [app/cmd/app/app_darwin.go:127-164]()

---

## 3. Webview Integration and Frontend Bridge

The React frontend communicates with the Go backend via asynchronous window bindings (`window.webview` and custom bound functions). 

```mermaid
graph LR
    subgraph "Frontend Space"
        ReactApp["Settings.tsx app/ui/app/src/components/Settings.tsx"]
        TypeScriptDefs["webview.d.ts app/ui/app/src/types/webview.d.ts"]
    end

    subgraph "Bridge Layer"
        GoBind["wv.Bind() app/cmd/app/app_darwin.go"]
        Summary["getClaudeDesktopConnectionSummary() app/cmd/app/claude_desktop_bindings_darwin.go"]
        Mappings["applyClaudeDesktopMappings() app/cmd/app/claude_desktop_bindings_darwin.go"]
    end

    subgraph "Backend Proxy"
        ClaudeProxy["proxy.ClaudeDesktop internal/proxy/claude_desktop_models.go"]
    end

    ReactApp -->|"Calls Window Function"| TypeScriptDefs
    TypeScriptDefs -->|"Invokes Bound API"| GoBind
    GoBind --> Summary
    GoBind --> Mappings
    Mappings --> ClaudeProxy
```

**Diagram: Webview Bridge and Frontend Integration Pipeline (Code Entity Space)**

Sources: [app/ui/app/src/types/webview.d.ts:120-173](), [app/cmd/app/claude_desktop_bindings_darwin.go:12-95]()

### Type Definitions and Bindings
Type declarations establish explicit contracts for statuses, models, and actions (`ClaudeDesktopStatus`, `CodexDesktopStatus`, `ClaudeDesktopActionResult`) [app/ui/app/src/types/webview.d.ts:15-80](). Settings components (`app/ui/app/src/components/Settings.tsx` and related UI hooks) consume these bindings to present interactive toggles, dropdown pickers, and restart confirmation prompts [app/ui/app/src/components/Settings.tsx:1-44]().

Sources: [app/ui/app/src/types/webview.d.ts:1-173](), [app/ui/app/src/components/Settings.tsx:1-44]()

---

## 4. Server Supervision and Data Flows

The managed server wrapper (`app/server/server.go`) supervises the underlying `ollama serve` process via the `Server` struct, handling health monitoring, automatic restarts, and environment configuration injection [app/server/server.go:28-52]().

```mermaid
sequenceDiagram
    participant App as "Main App app/cmd/app/app.go"
    participant Server as "Managed Server app/server/server.go"
    participant Bin as "Ollama Process ollama serve"

    App->>Server: server.New()
    Server->>Bin: exec.Command("ollama", "serve")
    Bin-->>Server: Process Running (PID)
    loop Health & Supervision
        Server->>Bin: Monitor Process Exit Status
        alt Unexpected Termination
            Bin-->>Server: Non-Zero Exit Code
            Server->>Bin: Restart with Guarded Delay
        end
    end
```

**Diagram: Server Supervision and Subprocess Lifecycle Flow**

### Subprocess Safeguards & Configuration
- **Orphan Cleanup**: Stale `pidFile` markers are removed and active background instances are terminated gracefully via `cleanup()` and `stop()` before starting a fresh server loop [app/server/server.go:109-176]().
- **Environment Parameter Mapping**: User settings (such as model directories via `OLLAMA_MODELS`, context constraints via `OLLAMA_CONTEXT_LENGTH`, cloud status via `OLLAMA_NO_CLOUD`, and CORS toggles) are injected directly into the subprocess environment inside `Server.cmd()` [app/server/server.go:230-284]().

Sources: [app/server/server.go:28-284]()

---

## 5. Auto-Updater System

The updater package (`app/updater/updater.go`) manages background release checks, cryptographic update staging, and safe binary placement [app/updater/updater.go:33-230]().

```mermaid
graph LR
    subgraph "Updater Core"
        Check["checkForUpdate() app/updater/updater.go"]
        Download["DownloadNewRelease() app/updater/updater.go"]
        Stage["updateStagePath() app/updater/updater.go"]
    end

    subgraph "Validation Layer"
        ETagHash["TestUpdateStagePathHashesETag() app/updater/updater_test.go"]
        PathSanity["TestUpdateStagePathRejectsUnsafeFilename() app/updater/updater_test.go"]
    end

    subgraph "Execution Layer"
        Upgrade["updater.DoUpgrade() app/updater/updater.go"]
        Cleanup["updater.DoPostUpgradeCleanup() app/updater/updater.go"]
    end

    Check --> Download
    Download --> ETagHash
    ETagHash --> PathSanity
    PathSanity --> Stage
    Stage --> Upgrade
    Upgrade --> Cleanup
```

**Diagram: Update Staging and Security Verification Pipeline (Code Entity Space)**

Sources: [app/updater/updater.go:33-230](), [app/updater/updater_test.go:24-68]()

### Security and Validation
- **Path Sanitization**: `updateStagePath` rejects traversal attempts, absolute paths, parent directory references (`..`), and unsafe filenames returned by HTTP headers before writing files to disk [app/updater/updater_test.go:24-48]().
- **ETag Hashing**: Raw ETag headers are hashed into safe subdirectory path components via `TestUpdateStagePathHashesETag` logic to prevent directory traversal vulnerabilities during multi-release staging [app/updater/updater_test.go:50-68]().

Sources: [app/updater/updater.go:184-212](), [app/updater/updater_test.go:24-68]()

---

## 6. Desktop Integration and Proxy Management

The desktop app manages integrations with third-party tools (like Claude Desktop) through `cmd/launch` and `internal/proxy`. 

- **Claude Desktop Integration**: `cmd/launch/claude_desktop.go` configures target profile paths, gateway ports (`proxy.DefaultClaudeDesktopListenAddr`), and model mappings so that Claude Desktop routes inference requests through Ollama's local gateway [cmd/launch/claude_desktop.go:21-97]().
- **Catalog Adaptation**: `internal/proxy/claude_desktop_models.go` handles recommendation fetching (`FetchClaudeDesktopModels`), catalog conversion, and model slot mappings [internal/proxy/claude_desktop_models.go:30-154]().

Sources: [cmd/launch/claude_desktop.go:52-194](), [internal/proxy/claude_desktop_models.go:93-154]()

---

# Page: Chat UI and Store

# Chat UI and Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/cmd/app/webview.go](app/cmd/app/webview.go)
- [app/store/database.go](app/store/database.go)
- [app/store/database_test.go](app/store/database_test.go)
- [app/store/store.go](app/store/store.go)
- [app/store/store_test.go](app/store/store_test.go)
- [app/store/testdata/schema.sql](app/store/testdata/schema.sql)
- [app/ui/app/codegen/gotypes.gen.ts](app/ui/app/codegen/gotypes.gen.ts)
- [app/ui/app/public/claude-connected.png](app/ui/app/public/claude-connected.png)
- [app/ui/app/src/api.test.ts](app/ui/app/src/api.test.ts)
- [app/ui/app/src/api.ts](app/ui/app/src/api.ts)
- [app/ui/app/src/components/Chat.tsx](app/ui/app/src/components/Chat.tsx)
- [app/ui/app/src/components/ChatForm.tsx](app/ui/app/src/components/ChatForm.tsx)
- [app/ui/app/src/components/Message.tsx](app/ui/app/src/components/Message.tsx)
- [app/ui/app/src/components/MessageList.tsx](app/ui/app/src/components/MessageList.tsx)
- [app/ui/app/src/components/ModelPicker.tsx](app/ui/app/src/components/ModelPicker.tsx)
- [app/ui/app/src/components/Onboarding.test.tsx](app/ui/app/src/components/Onboarding.test.tsx)
- [app/ui/app/src/components/Onboarding.tsx](app/ui/app/src/components/Onboarding.tsx)
- [app/ui/app/src/components/OnboardingRoute.test.tsx](app/ui/app/src/components/OnboardingRoute.test.tsx)
- [app/ui/app/src/components/Thinking.tsx](app/ui/app/src/components/Thinking.tsx)
- [app/ui/app/src/components/ui/badge.tsx](app/ui/app/src/components/ui/badge.tsx)
- [app/ui/app/src/components/ui/button.tsx](app/ui/app/src/components/ui/button.tsx)
- [app/ui/app/src/components/ui/slider.tsx](app/ui/app/src/components/ui/slider.tsx)
- [app/ui/app/src/hooks/useModelCapabilities.ts](app/ui/app/src/hooks/useModelCapabilities.ts)
- [app/ui/app/src/hooks/useSettings.ts](app/ui/app/src/hooks/useSettings.ts)
- [app/ui/app/src/lib/onboarding.ts](app/ui/app/src/lib/onboarding.ts)
- [app/ui/app/src/routes/index.tsx](app/ui/app/src/routes/index.tsx)
- [app/ui/app/src/routes/onboarding.tsx](app/ui/app/src/routes/onboarding.tsx)
- [app/ui/app/src/utils/fileValidation.test.ts](app/ui/app/src/utils/fileValidation.test.ts)
- [app/ui/app/src/utils/fileValidation.ts](app/ui/app/src/utils/fileValidation.ts)
- [app/ui/responses/types.go](app/ui/responses/types.go)
- [app/ui/ui.go](app/ui/ui.go)
- [app/ui/ui_test.go](app/ui/ui_test.go)

</details>



## Purpose and Scope
This page documents the React-based chat interface, webview integration, onboarding flow, message persistence via SQLite, settings management, model picker, streaming markdown rendering, file validation, and the TypeScript API client used in the Ollama desktop application (`windows` and `darwin`).

Sources: [app/ui/ui.go:1-120](), [app/store/store.go:1-186]()

---

## 1. Persistence Architecture

The desktop application persists state using a local SQLite database managed by the Go backend (`[app/store/store.go:191-199]`). The database operates in **Write-Ahead Logging (WAL)** mode with immediate transactions and a busy timeout to support concurrent reads while serializing writes [app/store/database.go:29-34]().

### SQLite Schema and Migrations
The database schema version (`currentSchemaVersion = 19`) is initialized and upgraded via incremental migration steps [app/store/database.go:15-168](). Key tables include:
*   `settings`: Stores application global configuration (`selected_model`, `think_enabled`, `websearch_enabled`, `onboarding_version`, `claude_desktop_used`, `codex_desktop_used`) [app/store/database.go:65-95]().
*   `chats`: Tracks individual chat sessions (`id`, `title`, `created_at`, `browser_state`) [app/store/database.go:100-105]().
*   `messages`: Stores conversation history (`role`, `content`, `thinking`, `stream`, timestamps) [app/store/database.go:107-123]().
*   `tool_calls`: Links tool invocations and function arguments to messages [app/store/database.go:127-135]().
*   `attachments`: Stores binary file data (`BLOB`) associated with messages [app/store/database.go:139-145]().
*   `users`: Caches authenticated user profile information [app/store/database.go:149-153]().

### Data Flow: Code to Database
The following diagram bridges React and Go models to their corresponding SQLite database tables.

**Entity Relationship and Mapping**
```mermaid
erDiagram
    "gotypes.gen.ts::Chat" ||--o{ "store.go::Chat" : "marshals_to"
    "store.go::Chat" ||--o{ "store.go::Message" : "contains"
    "store.go::Message" ||--o{ "store.go::File" : "attaches"
    "store.go::Message" ||--o{ "store.go::ToolCall" : "references"
    "store.go::Settings" ||--|| "settings" : "persists_to"
    "store.go::User" ||--|| "users" : "persists_to"
    
    "store.go::Chat" ||--|| "chats" : "persists_to"
    "store.go::Message" ||--|| "messages" : "persists_to"
    "store.go::File" ||--|| "attachments" : "persists_to"
    "store.go::ToolCall" ||--|| "tool_calls" : "persists_to"

    "settings" {
        int id PK
        text selected_model
        boolean think_enabled
        boolean websearch_enabled
        int context_length
        int schema_version
    }
    "chats" {
        string id PK
        string title
        timestamp created_at
        text browser_state
    }
    "messages" {
        int id PK
        string chat_id FK
        string role
        string content
        string thinking
        boolean stream
        string model_name
        timestamp created_at
    }
    "tool_calls" {
        int id PK
        int message_id FK
        text type
        text function_name
        text function_arguments
    }
    "attachments" {
        int id PK
        int message_id FK
        string filename
        blob data
    }
    "users" {
        text name
        text email
        text plan
        timestamp cached_at
    }
```
Sources: [app/store/database.go:64-153](), [app/store/store.go:22-185](), [app/ui/app/codegen/gotypes.gen.ts:1-189]()

---

## 2. Chat Interface & TypeScript API Client

The frontend communicates with the Go backend via a TypeScript API client implemented in `[app/ui/app/src/api.ts]()`.

### API Client and Model Listing
*   `getModels()` retrieves local models using `ollama.list()`, filtering out pure `bert` embedding models from the chat picker UI [app/ui/app/src/api.ts:180-197]().
*   Cloud models are identified using the `.isCloud()` prototype helper method on the `Model` class, checking for the `:cloud` suffix [app/ui/app/src/api.ts:24-32]().
*   Chat retrieval methods (`getChats`, `getChat`) fetch stored conversations from the backend [app/ui/app/src/api.ts:168-178]().

### Streaming Markdown and Thinking Blocks
*   Streaming responses are rendered using `StreamingMarkdownContent`, incorporating syntax highlighting and math rendering.
*   The `Thinking` component (`[app/ui/app/src/components/Thinking.tsx:4-173]()`) manages model reasoning blocks. It tracks `startTime` and `endTime`, auto-collapses when reasoning completes unless interacted with by the user [app/ui/app/src/components/Thinking.tsx:23-28](), and renders streaming markdown inside an expandable container [app/ui/app/src/components/Thinking.tsx:145-164]().

Sources: [app/ui/app/src/api.ts:1-245](), [app/ui/app/src/components/Thinking.tsx:4-173]()

---

## 3. Onboarding Flow & Webview Integration

The desktop application embeds a native operating system webview (`[app/cmd/app/webview.go:37-45]()`) that loads the React SPA from a local port or dev server (`[app/cmd/app/webview.go:50-57]()`).

### Webview Initialization & Security
*   `Run()` sets up initialization scripts (`wv.Init()`) that inject authentication cookies (`document.cookie`), block unwanted browser navigation/shortcuts, and bind window controls like zoom (`zoomIn`, `zoomOut`, `zoomReset`) (`[app/cmd/app/webview.go:74-216]()`).
*   The onboarding flow (`[app/ui/app/src/components/Onboarding.tsx:1-150]()`) guides users through feature introductions (`IntroScreen`), authentication (`WelcomeScreen`), and app integrations (such as Claude Desktop and Codex setup) (`[app/ui/app/src/components/Onboarding.tsx:167-209]()`).

Sources: [app/cmd/app/webview.go:37-224](), [app/ui/app/src/components/Onboarding.tsx:1-150]()

---

## 4. Settings Management

Application settings are centrally managed using `[app/ui/app/src/hooks/useSettings.ts]()`, which leverages `@tanstack/react-query` to query and mutate backend state via HTTP endpoints tested in `[app/ui/ui_test.go:25-122]()`.

*   `useSettings` fetches global preferences and provides mutation callbacks that dispatch partial updates (`store.Settings`) to the database [app/store/store.go:124-186]().
*   Persisted settings fields include `TurboEnabled`, `WebSearchEnabled`, `ThinkEnabled`, `ThinkLevel`, `SelectedModel`, `SidebarOpen`, and `OnboardingVersion` [app/store/store.go:124-186]().

Sources: [app/store/store.go:124-186](), [app/ui/ui_test.go:25-122]()

---

## 5. File Validation and Processing

The frontend provides shared file validation utilities (`[app/ui/app/src/utils/fileValidation.ts:59-91]()`) for attachments and native dialog selection.

*   `validateFile()` enforces maximum file size limits (defaulting to 10MB) and extension checks against supported text and image extensions (`[app/ui/app/src/utils/fileValidation.ts:4-44]()`).
*   `processFiles()` reads valid files asynchronously into `Uint8Array` byte arrays using `readFileAsBytes()` before passing them into message payloads [app/ui/app/src/utils/fileValidation.ts:93-149]().

Sources: [app/ui/app/src/utils/fileValidation.ts:1-149]()

---

## 6. Tool Integration and Policy

The chat UI supports advanced tool use (such as web search and web fetch), regulated by strict security policies on the Go backend.

*   **URL Policy**: The `tools` package enforces `directURLPattern` checks to prevent arbitrary external data exfiltration or prompt injection via malicious URLs [app/tools/url_policy.go:13-21]().
*   **Web Fetch**: Crawled web pages are validated against allowed URL lists before proxying requests through `ollama.com/api/web_fetch` [app/tools/web_fetch.go:61-103]().

**Request Flow: User Input to Tool Execution**
```mermaid
sequenceDiagram
    participant UI as "api.ts::sendMessage"
    participant ChatForm as "ChatForm.tsx"
    participant GoBackend as "ui.go::Server"
    participant WebFetchTool as "web_fetch.go::Execute"
    participant URLPolicy as "url_policy.go"
    participant OllamaCloudAPI as "ollama.com/api/web_fetch"

    ChatForm->>UI: "User sends message with web search"
    UI->>GoBackend: "POST /api/chat/:id"
    GoBackend->>WebFetchTool: "WebFetch.Execute(ctx, args)"
    WebFetchTool->>URLPolicy: "allowedDirectURL(ctx, url)"
    alt URL is allowed
        WebFetchTool->>OllamaCloudAPI: "HTTP POST request"
        OllamaCloudAPI-->>WebFetchTool: "FetchResponse (content, links)"
        WebFetchTool->>URLPolicy: "addAllowedDirectURL(ctx, link)"
        WebFetchTool-->>GoBackend: "Return FetchResponse"
        GoBackend-->>UI: "Stream tool_result event"
        UI->>ChatForm: "Display tool result"
    else URL is not allowed
        WebFetchTool-->>GoBackend: "Return error"
        GoBackend-->>UI: "Stream error event"
        UI->>ChatForm: "Display error message"
    end
```
Sources: [app/ui/app/src/api.ts:199-245](), [app/ui/app/src/components/ChatForm.tsx:110-111](), [app/tools/url_policy.go:15-50](), [app/tools/web_fetch.go:61-83](), [app/tools/web_fetch.go:96-103]()

---

## 7. Key Functions and Classes

| Symbol | Location | Role |
| :--- | :--- | :--- |
| `database` | [app/store/database.go:25]() | Internal wrapper for the SQLite `*sql.DB` connection. |
| `newDatabase` | [app/store/database.go:29]() | Initializes SQLite with WAL mode, foreign keys, and schema. |
| `Webview` | [app/cmd/app/webview.go:37]() | Manages native OS window creation, script injection, and bindings. |
| `Thinking` | [app/ui/app/src/components/Thinking.tsx:4]() | React component managing reasoning block rendering and timing. |
| `validateFile` | [app/ui/app/src/utils/fileValidation.ts:59]() | Validates file size and extension constraints. |
| `processFiles` | [app/ui/app/src/utils/fileValidation.ts:107]() | Processes and reads dropped/selected files into binary byte arrays. |
| `getModels` | [app/ui/app/src/api.ts:180]() | TypeScript client function to fetch and filter local models. |
| `WebFetch.Execute` | [app/tools/web_fetch.go:61]() | Crawler execution logic with URL policy enforcement. |

Sources: [app/store/database.go](), [app/cmd/app/webview.go](), [app/ui/app/src/components/Thinking.tsx](), [app/ui/app/src/utils/fileValidation.ts](), [app/ui/app/src/api.ts](), [app/tools/web_fetch.go]()

---

# Page: Desktop Web Tools and Browser

# Desktop Web Tools and Browser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/dialog/cocoa/dlg.m](app/dialog/cocoa/dlg.m)
- [app/dialog/cocoa/dlg_darwin.go](app/dialog/cocoa/dlg_darwin.go)
- [app/server/server.go](app/server/server.go)
- [app/server/server_test.go](app/server/server_test.go)
- [app/server/server_unix.go](app/server/server_unix.go)
- [app/server/server_windows.go](app/server/server_windows.go)
- [app/tools/browser.go](app/tools/browser.go)
- [app/tools/browser_test.go](app/tools/browser_test.go)
- [app/tools/url_policy.go](app/tools/url_policy.go)
- [app/tools/url_policy_test.go](app/tools/url_policy_test.go)
- [app/tools/web_fetch.go](app/tools/web_fetch.go)
- [app/tools/web_search.go](app/tools/web_search.go)
- [app/ui/app/src/components/StreamingMarkdownContent.test.tsx](app/ui/app/src/components/StreamingMarkdownContent.test.tsx)
- [app/ui/app/src/components/StreamingMarkdownContent.tsx](app/ui/app/src/components/StreamingMarkdownContent.tsx)
- [app/ui/app/src/hooks/useFeaturedModels.ts](app/ui/app/src/hooks/useFeaturedModels.ts)
- [app/ui/app/src/hooks/useModels.ts](app/ui/app/src/hooks/useModels.ts)
- [app/ui/app/src/hooks/useSelectedModel.ts](app/ui/app/src/hooks/useSelectedModel.ts)
- [app/ui/app/src/index.css](app/ui/app/src/index.css)
- [app/ui/app/src/lib/highlighter.ts](app/ui/app/src/lib/highlighter.ts)

</details>



The Ollama desktop application provides an integrated suite of web-enabled tools that allow Large Language Models (LLMs) to interact with real-time information. These tools include high-level search, page crawling (`web_fetch`), and a structured browser simulation for navigating complex web content with URL policy enforcement and cloud policy controls.

## System Overview

The web tools subsystem is implemented primarily in the `app/tools` package and is available on Windows and macOS platforms [app/tools/web_fetch.go:1](). It bridges the local LLM runtime with external web services provided by `ollama.com`.

### Core Components

| Component | Role | File |
| :--- | :--- | :--- |
| `WebSearch` | Executes queries via the `ollama.com` search API. | [app/tools/web_search.go:1](), [app/tools/web_fetch.go:1]() |
| `WebFetch` | Extracts text and links from a specific URL. | [app/tools/web_fetch.go:19-37]() |
| `Browser` | Manages a session-based stateful "browser" with a page stack. | [app/tools/browser.go:1]() |
| `URL Policy` | Enforces security by restricting tool access to user-provided URLs. | [app/tools/url_policy.go:15-21]() |

Sources: [app/tools/web_fetch.go:1](), [app/tools/url_policy.go:15-21]()

## Web Search and Fetch

The `WebSearch` and `WebFetch` tools act as stateless interfaces to Ollama's cloud-side web processing infrastructure. Both tools require cloud features to be enabled, checked via `ensureCloudEnabledForTool` [app/tools/web_fetch.go:86-88]().

### Data Flow: Web Search
1. The LLM invokes `web_search` with a `query`.
2. The tool verifies cloud availability via `ensureCloudEnabledForTool` [app/tools/web_fetch.go:86-88]().
3. A POST request is constructed for `https://ollama.com/api/web_fetch` with a timestamp parameter `ts` [app/tools/web_fetch.go:96-103]().
4. The request is signed using the local machine's key via `auth.Sign` [app/tools/web_fetch.go:106-109]().
5. Results are returned to the LLM and URLs are added to the session's "allowed" list via `addAllowedDirectURL` [app/tools/web_fetch.go:78-80]().

Title: "Web Fetch Request and Signing Pipeline"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq[""Fetch contents of https://example.com/article""]
    end

    subgraph "Code Entity Space (Go)"
        WF["WebFetch.Execute (app/tools/web_fetch.go)"]
        CheckCloud["ensureCloudEnabledForTool (app/tools/web_fetch.go)"]
        SignReq["auth.Sign (app/tools/web_fetch.go)"]
        PerformFetch["performWebFetch (app/tools/web_fetch.go)"]
        AddURL["addAllowedDirectURL (app/tools/url_policy.go)"]
    end

    UserReq -->|Invokes Tool| WF
    WF -->|Validates Cloud| CheckCloud
    CheckCloud -->|Builds Request| PerformFetch
    PerformFetch -->|Signs Payload| SignReq
    PerformFetch -->|Parses Links| AddURL
```

### Data Flow: Web Fetch
`WebFetch` follows a similar flow targeting `https://ollama.com/api/web_fetch` [app/tools/web_fetch.go:96](). It returns a `FetchResponse` containing the page `Title`, `Content`, and a list of discovered `Links` [app/tools/web_fetch.go:25-29](). Discovered links are subsequently added to the allowed direct URL context [app/tools/web_fetch.go:78-80]().

Sources: [app/tools/web_fetch.go:19-138](), [app/tools/url_policy.go:23-26]()

## Browser Automation Tool

The `Browser` tool provides a stateful abstraction over web navigation. It maintains a session-based state using browser page buffers and stacks [app/tools/browser.go:1]().

Title: "Browser Tool Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt[""Search for Ollama news and open the first link""]
    end

    subgraph "Code Entity Space (Go)"
        BS["BrowserSearch (app/tools/browser.go)"]
        NewB["NewBrowser (app/tools/browser.go)"]
        BSD["responses.BrowserStateData (app/tools/browser.go)"]
        SaveP["savePage (app/tools/browser.go)"]
        DispP["displayPage (app/tools/browser.go)"]
    end

    UserPrompt -->|Triggers| BS
    BS -->|Initializes| NewB
    NewB -->|Manages| BSD
    BS -->|Updates History| SaveP
    SaveP -->|Appends to| BSD
    BS -->|Formats for LLM| DispP
    DispP -->|Reads| BSD
```
Sources: [app/tools/browser.go:1]()

## URL Policy and Security

To prevent Server-Side Request Forgery (SSRF) and unauthorized data exfiltration, Ollama implements a strict URL policy that restricts tools to only accessing URLs explicitly mentioned in user prompts or discovered during a search/fetch lifecycle.

### Policy Enforcement
The system uses a `context.Context` to carry a map of allowed URLs [app/tools/url_policy.go:11-21]().

1. **Extraction**: When a user sends a message, `WithAllowedDirectURLs` scans the text for URL patterns using the `directURLPattern` regular expression (`https?://[^\s<>"'`]+`) [app/tools/url_policy.go:13-21]().
2. **Validation**: Tools like `WebFetch` call `allowedDirectURL` before execution to ensure the target is permitted [app/tools/web_fetch.go:70-72]().
3. **Propagation**: If a search result or a fetched page contains links, those links are programmatically added to the allowed list for the duration of that session via `addAllowedDirectURL` [app/tools/web_fetch.go:78-80]().

Sources: [app/tools/url_policy.go:1-61](), [app/tools/web_fetch.go:70-80](), [app/tools/url_policy_test.go:7-21]()

## UI Rendering and Highlighting

The desktop application manages tool outputs and renders responses through its React-based frontend.

### Rendering Pipeline: Streaming Markdown
The `StreamingMarkdownContent` component handles the display of LLM responses, including tool results. It uses `Streamdown` for incremental updates alongside plugins for math (KaTeX), GFM, and citation parsing [app/ui/app/src/components/StreamingMarkdownContent.tsx:2-142]().

Title: "Markdown Rendering Data Flow"
```mermaid
graph LR
    subgraph "Backend (Go)"
        ToolRes["Tool Result (JSON)"]
    end

    subgraph "Frontend (React/TS)"
        SMC["StreamingMarkdownContent (app/ui/app/src/components/StreamingMarkdownContent.tsx)"]
        Highlighter["highlighter (app/ui/app/src/lib/highlighter.ts)"]
        CodeBlock["CodeBlock (app/ui/app/src/components/StreamingMarkdownContent.tsx)"]
        CParser["remarkCitationParser (app/ui/app/src/utils/remarkCitationParser.ts)"]
    end

    ToolRes -->|Prop browserToolResult| SMC
    SMC -->|Uses| CParser
    SMC -->|Renders| CodeBlock
    CodeBlock -->|Calls| Highlighter
    Highlighter -->|Returns Tokens| CodeBlock
```
Sources: [app/ui/app/src/components/StreamingMarkdownContent.tsx:2-142](), [app/ui/app/src/lib/highlighter.ts:128-157]()

### Syntax Highlighting
The `highlighter` utility pre-loads languages such as `javascript`, `python`, `go`, `typescript`, and `rust` using Shiki [app/ui/app/src/lib/highlighter.ts:131-153](). The `CodeBlock` component performs synchronous tokenization for both `one-light` and `one-dark` themes to maintain consistent styling across light and dark system modes [app/ui/app/src/components/StreamingMarkdownContent.tsx:49-68](), [app/ui/app/src/lib/highlighter.ts:4-126]().

Sources: [app/ui/app/src/components/StreamingMarkdownContent.tsx:38-68](), [app/ui/app/src/lib/highlighter.ts:128-157]()

---

# Page: Desktop Proxy and Agent App Bindings

# Desktop Proxy and Agent App Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/cmd/app/codex_app_bindings_darwin.go](app/cmd/app/codex_app_bindings_darwin.go)
- [app/cmd/app/codex_app_darwin.go](app/cmd/app/codex_app_darwin.go)
- [app/cmd/app/codex_app_darwin_test.go](app/cmd/app/codex_app_darwin_test.go)
- [app/ui/app/src/components/CodexDesktopRow.test.tsx](app/ui/app/src/components/CodexDesktopRow.test.tsx)
- [app/ui/app/src/components/CodexDesktopRow.tsx](app/ui/app/src/components/CodexDesktopRow.tsx)
- [app/ui/app/src/components/IntegrationConnectButton.tsx](app/ui/app/src/components/IntegrationConnectButton.tsx)
- [app/ui/app/src/types/webview.d.ts](app/ui/app/src/types/webview.d.ts)
- [cmd/launch/codex_app.go](cmd/launch/codex_app.go)
- [cmd/launch/codex_app_test.go](cmd/launch/codex_app_test.go)
- [internal/proxy/claude_desktop.go](internal/proxy/claude_desktop.go)
- [internal/proxy/claude_desktop_test.go](internal/proxy/claude_desktop_test.go)
- [internal/proxy/codex_desktop.go](internal/proxy/codex_desktop.go)
- [internal/proxy/codex_desktop_agents_test.go](internal/proxy/codex_desktop_agents_test.go)
- [internal/proxy/codex_desktop_autoreview.go](internal/proxy/codex_desktop_autoreview.go)
- [internal/proxy/codex_desktop_errors_test.go](internal/proxy/codex_desktop_errors_test.go)
- [internal/proxy/codex_desktop_normalize.go](internal/proxy/codex_desktop_normalize.go)
- [internal/proxy/codex_desktop_test.go](internal/proxy/codex_desktop_test.go)
- [server/codex_proxy_test.go](server/codex_proxy_test.go)

</details>



This page documents the `internal/proxy` package and related app bindings, which normalize traffic from desktop agent applications like Claude Desktop and Codex Desktop (ChatGPT app integration). It covers request and response translation, model mapping, autoreview capabilities, error handling, and the corresponding desktop settings UI components and webview bindings.

## Overview of Desktop Agent Integration

Ollama integrates with desktop agent applications by running a local loopback proxy (`internal/proxy`). Applications like Claude Desktop and Codex Desktop communicate via native protocols (`/v1/messages`, `/v1/responses`). The proxy intercepts these requests, translates them into Ollama-compatible formats, handles model routing, applies safety or formatting checks, and maps responses back into the client's expected schema.

The system relies on several core components:
*   **Traffic Normalization**: Intercepts native desktop app endpoints and converts payloads between Anthropic/OpenAI/Codex shapes and Ollama's `api.ChatRequest` [internal/proxy/claude_desktop.go:76-170](), [internal/proxy/codex_desktop_normalize.go:41-47]().
*   **Model Mapping**: Resolves hardcoded or user-configured desktop identifiers (e.g., `claude-fable-5`, `glm-5.2:cloud`) to specific Ollama model names [internal/proxy/claude_desktop.go:131-148](), [cmd/launch/codex_app.go:96-146]().
*   **Autoreview**: Inspects and adjusts model outputs or tool parameters for agent tasks [internal/proxy/codex_desktop_normalize.go:55-81]().
*   **Error Translation**: Translates Ollama HTTP and backend error states into structured client-compatible errors [internal/proxy/claude_desktop.go:151-155]().

Sources:
* [internal/proxy/claude_desktop.go:76-170]()
* [internal/proxy/codex_desktop_normalize.go:41-81]()
* [cmd/launch/codex_app.go:96-146]()

## Claude Desktop Proxy

The Claude Desktop proxy (`internal/proxy/claude_desktop.go`) exposes a reverse proxy loopback server that handles Anthropic Messages API traffic. It enables Claude Desktop to use Ollama models seamlessly without modifying system trust roots or TLS certificates.

### Data Flow and Code Entities

The diagram below bridges natural language request handling to the exact code entities responsible for intercepting and transforming Claude Desktop traffic:

```mermaid
sequenceDiagram
    participant App as "ClaudeDesktop App"
    participant Proxy as "proxy.ClaudeDesktop"
    participant Router as "http.HandlerFunc"
    participant Upstream as "Ollama Server"

    App->>Proxy: "POST /v1/messages"
    activate Proxy
    Proxy->>Router: "proxy.NewClaudeDesktop()"
    activate Router
    Router->>Router: "retryWithoutUnsupportedImages()"
    Router->>Upstream: "api.ChatRequest"
    activate Upstream
    Upstream-->>Router: "api.ChatResponse"
    deactivate Upstream
    Router->>Proxy: "anthropic.ToMessagesResponse"
    deactivate Router
    Proxy-->>App: "Anthropic SSE / JSON Response"
    deactivate Proxy
```
Sources:
* [internal/proxy/claude_desktop.go:76-170]()
* [internal/proxy/claude_desktop_test.go:20-127]()

### Key Functions and Structures

*   `proxy.ClaudeDesktop`: Manages the proxy server instance, model mapping tables, and active metrics. Defined in [internal/proxy/claude_desktop.go:76-103]().
*   `proxy.ClaudeDesktopConfig`: Configuration struct containing `ListenAddr`, `OllamaURL`, `Model`, and `Models`. Defined in [internal/proxy/claude_desktop.go:49-60]().
*   `proxy.NewClaudeDesktop`: Instantiates the reverse proxy with custom transport error handlers and fallback image handlers. Defined in [internal/proxy/claude_desktop.go:106-170]().
*   `proxy.ProbeClaudeDesktop`: Verifies health and liveness of the proxy listener via `/_ollama/health`. Defined in [internal/proxy/claude_desktop.go:174-192]().

Sources:
* [internal/proxy/claude_desktop.go:49-192]()

## Codex Desktop Proxy and App Bindings

The Codex Desktop proxy normalizes Codex and ChatGPT desktop client requests (`internal/proxy/codex_desktop.go`). It handles specialized payload handling (including zstd compressed request bodies and turn metadata), strips upstream authorization headers to maintain local privacy, and routes requests to Ollama while supporting native fallback models.

### Data Flow and Code Entities

The following diagram maps the Codex Desktop request lifecycle to its underlying code implementations:

```mermaid
sequenceDiagram
    participant CodexApp as "launch.CodexApp"
    participant CodexProxy as "proxy.NewCodexDesktop"
    participant Normalizer as "proxy.normalizeOllamaRequestBody"
    participant OllamaSrv as "Ollama Engine"

    CodexApp->>CodexProxy: "POST /v1/responses"
    activate CodexProxy
    CodexProxy->>Normalizer: "Decompress and Strip Auth"
    activate Normalizer
    Normalizer->>OllamaSrv: "api.ChatRequest"
    deactivate Normalizer
    activate OllamaSrv
    OllamaSrv-->>CodexProxy: "api.ChatResponse"
    deactivate OllamaSrv
    CodexProxy-->>CodexApp: "Normalized Stream / JSON"
    deactivate CodexProxy
```
Sources:
* [internal/proxy/codex_desktop_test.go:26-90]()
* [internal/proxy/codex_desktop_normalize.go:41-47]()
* [cmd/launch/codex_app.go:78-147]()

### Key Functions and Structures

*   `launch.CodexApp`: Implements `Runner`, `SupportedIntegration`, and `ManagedSingleModel` interfaces for managing ChatGPT/Codex integration configuration and catalog synchronization. Defined in [cmd/launch/codex_app.go:79-147]().
*   `CodexDesktopRow`: React component managing ChatGPT/Codex integration status, installation progress, and user toggles in the desktop UI. Defined in [app/ui/app/src/components/CodexDesktopRow.tsx:89-207]().
*   `window.markCodexDesktopIntegrationUsed`: Webview API binding function handling acknowledgment states. Defined in [app/ui/app/src/types/webview.d.ts:141-141]().
*   `proxy.normalizeOllamaRequestBody`: Adjusts provider parameters and thinking tokens based on model metadata. Defined in [internal/proxy/codex_desktop_normalize.go:41-47]().

Sources:
* [cmd/launch/codex_app.go:78-147]()
* [app/ui/app/src/components/CodexDesktopRow.tsx:89-207]()
* [app/ui/app/src/types/webview.d.ts:141-154]()
* [internal/proxy/codex_desktop_normalize.go:41-47]()

## Error Translation and Autoreview

Proxies translate raw Ollama failure conditions and HTTP status codes into client-native error formats. For Claude Desktop, errors are mapped via Anthropic-compatible structures, ensuring client error rows report correct error categories (`invalid_request_error`, `authentication_error`, `rate_limit_error`). The Codex proxy handles equivalent OpenAI/ChatGPT error translations and executes response auto-reviews to validate generated fields via `internal/proxy/codex_desktop_normalize.go`.

Sources:
* [internal/proxy/claude_desktop.go:151-155]()
* [internal/proxy/codex_desktop_normalize.go:55-81]()
* [app/cmd/app/codex_app_darwin.go:78-83]()

## Settings UI Rows and App Bindings

The desktop application binds Go proxy management functions to the webview UI via `app/cmd/app/codex_app_bindings_darwin.go`, allowing users to configure model mappings, view request counts, and manage toggle states interactively.

### Bindings and Webview APIs

*   `codexDesktopController`: Abstracts launch profile management so app flows can be tested without probing live gateways. Defined in [app/cmd/app/codex_app_darwin.go:35-46]().
*   `getCodexDesktopStatus`: Returns connection status, active model sources, and routing stats. Defined in [app/cmd/app/codex_app_darwin.go:140-166]().
*   `ClaudeDesktopModelsSettings`: React component handling model dropdown overrides and fallback route bindings [app/ui/app/src/types/webview.d.ts:34-38]().
*   `CodexDesktopModelsSettings`: React component managing Codex/ChatGPT model configurations and settings rows. Defined in [app/ui/app/src/types/webview.d.ts:83-93]().
*   `bindCodexDesktop`: Registers bindings like `markCodexDesktopIntegrationUsed`, `getCodexDesktopStatus`, and `setCodexDesktopConnected` to the webview. Defined in [app/cmd/app/codex_app_bindings_darwin.go:19-62]().

Sources:
* [app/cmd/app/codex_app_darwin.go:35-166]()
* [app/cmd/app/codex_app_bindings_darwin.go:19-62]()
* [app/ui/app/src/types/webview.d.ts:34-116]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/latest.yaml](.github/workflows/latest.yaml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [docs/development.md](docs/development.md)
- [llama/server/CMakePresets.json](llama/server/CMakePresets.json)
- [scripts/build_docker.sh](scripts/build_docker.sh)
- [scripts/push_docker.sh](scripts/push_docker.sh)
- [scripts/tag_latest.sh](scripts/tag_latest.sh)

</details>



This page serves as the parent guide for developers contributing to Ollama, providing a high-level overview of the build setup, development workflow, platform compilation configurations, testing strategies, shared utilities, and release processes. Ollama combines a Go application layer with native C/C++ inference backends compiled via CMake [docs/development.md:1-27]().

For detailed, step-by-step instructions on any of these topics, please refer to the dedicated child pages linked below:
- Toolchain requirements and build commands: see [Building from Source](#9.1)
- Platform-specific build parameters and script options: see [Platform-Specific Build Details](#9.2)
- Testing strategy and CI workflows: see [Testing and Quality Assurance](#9.3)
- Helper packages and dependency configuration: see [Shared Utility Packages](#9.4)
- Release automation and distribution workflows: see [Release Process](#9.5)
- Documentation structure and Mintlify setup: see [Documentation Site](#9.6)

---

## 1. Building from Source

Ollama requires Go, CMake 3.24 or newer, a C/C++ compiler, and Ninja to build from source [docs/development.md:3-8](). Developers can iterate purely on the Go codebase against an existing native payload or perform full native compilation from the repository root [docs/development.md:10-27]().

Title: Natural Language to Build Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        devIdea["Developer modifies code"]
    end
    
    subgraph "Code Entity Space"
        rootCMake["CMakeLists.txt"]
        devDoc["docs/development.md"]
        buildDir["build/lib/ollama"]
    end
    
    devIdea --> devDoc
    devDoc --> rootCMake
    rootCMake --> buildDir
```
Sources: [docs/development.md:3-27]()

For complete instructions on toolchain installation, preset selection, dependency installation, and compilation commands, see [Building from Source](#9.1).

Sources: [docs/development.md:1-33]()

---

## 2. Platform-Specific Build Details

Different operating systems and hardware accelerators require specific build configurations and script hooks. Ollama supports Apple Silicon via Metal and MLX engines, Windows with Visual Studio, CUDA, ROCm, and Vulkan, and Linux with multi-stage GPU Docker builds [docs/development.md:60-157]().

Title: Platform Script Architecture Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        platformTarget["Target OS and GPU Backend Selection"]
    end
    
    subgraph "Code Entity Space"
        buildDocker["scripts/build_docker.sh"]
        pushDocker["scripts/push_docker.sh"]
        dockerfile["Dockerfile"]
    end
    
    platformTarget --> dockerfile
    dockerfile --> buildDocker
    buildDocker --> pushDocker
```
Sources: [scripts/build_docker.sh:1-35](), [scripts/push_docker.sh:1-14]()

For details on platform-specific build scripts, CMake configurations, llama.cpp/MLX superbuild pinning and patches, GPU library builds, and cross-compilation setups, see [Platform-Specific Build Details](#9.2).

Sources: [docs/development.md:60-157]()

---

## 3. Testing and Quality Assurance

Quality assurance relies on standard Go unit tests, patch verification workflows, and comprehensive integration test suites [docs/development.md:170-176](). CI/CD definitions ensure that code changes apply and pass validation across Linux, Windows, and macOS environments.

For details on the integration test suite, test tags, unit test organization, benchmark tooling, and CI workflows, see [Testing and Quality Assurance](#9.3).

Sources: [docs/development.md:170-176]()

---

## 4. Shared Utility Packages

The Ollama codebase utilizes several cross-cutting helper packages to maintain clean separation of concerns across components. These include formatting helpers (`format/`), progress tracking (`progress/`), terminal input handling (`readline/`), logging utilities (`logutil/`), concurrent map synchronization (`types/syncmap`), ordered maps (`internal/orderedmap`), and model reference parsing (`internal/modelref`). 

For a complete overview of cross-cutting helper packages, Go dependency management, and lint configuration, see [Shared Utility Packages](#9.4).

Sources: [CONTRIBUTING.md:54-58]()

---

## 5. Release Process

Releasing new versions of Ollama involves versioning synchronization, multi-architecture artifact building, code signing and notarization, Docker image publishing, and distribution through official channels.

Title: Release Automation Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        releaseEvent["GitHub Release Publication Event"]
    end
    
    subgraph "Code Entity Space"
        latestYaml[".github/workflows/latest.yaml"]
        tagScript["scripts/tag_latest.sh"]
        dockerBuild["scripts/build_docker.sh"]
    end
    
    releaseEvent --> latestYaml
    latestYaml --> tagScript
    tagScript --> dockerBuild
```
Sources: [.github/workflows/latest.yaml:1-24](), [scripts/tag_latest.sh:1-13](), [scripts/build_docker.sh:1-35]()

For details on the release workflow, artifact compilation, signing procedures, and publishing mechanisms, see [Release Process](#9.5).

Sources: [scripts/build_docker.sh:1-35](), [scripts/tag_latest.sh:1-13](), [.github/workflows/latest.yaml:1-24]()

---

## 6. Documentation Site

Ollama's official documentation is built on Mintlify. It relies on a structured configuration (`docs.json`), OpenAPI specifications (`openapi.yaml`), MDX page layouts, custom styling, and automated tooling to keep API references in sync with the codebase.

For details on the documentation site navigation, MDX organization, and extract-examples tooling, see [Documentation Site](#9.6).

Sources: [README.md:145-152]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/latest.yaml](.github/workflows/latest.yaml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/development.md](docs/development.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [llama/server/CMakePresets.json](llama/server/CMakePresets.json)
- [scripts/build_docker.sh](scripts/build_docker.sh)
- [scripts/push_docker.sh](scripts/push_docker.sh)
- [scripts/tag_latest.sh](scripts/tag_latest.sh)

</details>



This page provides full technical documentation for building Ollama from source code. Building Ollama requires coordinating native C++ machine learning runners (`llama-server`, MLX) compiled via CMake superbuilds with the Go application runtime compiled with CGO enabled [docs/development.md:1-40]().

---

## 1. Toolchain and System Requirements

Compiling Ollama from source requires specific development toolchains and optional hardware SDKs depending on your target operating system and accelerator architecture.

### Core Build Tools

| Tool | Version Requirement | Purpose in Codebase | Reference |
|------|---------------------|---------------------|-----------|
| **Go** | Matching `go.mod` (e.g., `1.26.10`) | Compiles the core server binary and API routing layers | [docs/development.md:5](), [go.mod:3-10]() |
| **CMake** | `3.24` or newer | Orchestrates native runners, FetchContent dependencies, and build presets | [cmake/local.cmake:1](), [docs/development.md:6]() |
| **C/C++ Compiler** | Clang, MSVC 2022, or GCC | Compiles `llama.cpp`, MLX bindings, and CGO extensions | [docs/development.md:7]() |
| **Ninja** | Recommended (`PATH`) | High-speed build runner, essential for Windows and large multi-backend builds | [docs/development.md:8]() |

### Optional GPU SDKs and Acceleration Backends

| Backend | Platform Support | Required SDK / Package | CMake / Build Flags | Reference |
|---------|------------------|------------------------|---------------------|-----------|
| **CUDA 12/13** | Windows, Linux | NVIDIA CUDA Toolkit (`nvcc`, `cudart`) | `-DOLLAMA_LLAMA_BACKENDS="cuda_v13"` | [docs/development.md:38]() |
| **ROCm 7** | Windows, Linux | AMD ROCm / HIP SDK | `-DOLLAMA_LLAMA_BACKENDS="rocm_v7_2"` | [docs/development.md:42]() |
| **Vulkan** | Windows, Linux | LunarG Vulkan SDK | `-DOLLAMA_LLAMA_BACKENDS="vulkan"` | [docs/development.md:80]() |
| **Metal/MLX** | macOS (Apple Silicon) | Xcode & Metal Toolchain (`xcodebuild`) | Enabled by default on macOS arm64 | [docs/development.md:64-68](), [docs/development.md:122]() |
| **cuDNN 9+** | Windows, Linux | NVIDIA cuDNN SDK | Required when compiling MLX CUDA backends | [docs/development.md:83]() |

Sources: [docs/development.md:1-119](), [go.mod:1-10](), [cmake/local.cmake:1-155]()

---

## 2. CMake Build System & Configuration Presets

The root `CMakeLists.txt` serves as the orchestration entrypoint for native build logic [cmake/local.cmake:3-6](). Backend-specific compilation rules and external project fetching (such as `llama.cpp` and `mlx-c`) are handled through CMake presets and subprojects like `llama/server/CMakePresets.json` [llama/server/CMakePresets.json:1-304]().

### Build Orchestration Architecture

This diagram bridges natural language configuration concepts to the underlying code entities and CMake targets.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Config["CMake Configuration"]
        LLAMA_BACKEND["CUDA / Vulkan / ROCm Backends"]
        MLX_ENGINE["MLX Engine (Apple Silicon / CUDA)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CMakeRoot["CMakeLists.txt"]
        Presets["llama/server/CMakePresets.json"]
        LLamaServer["llama/server/CMakeLists.txt"]
        LocalCMake["cmake/local.cmake"]
        
        Config -->|"Parsed_by"| CMakeRoot
        Config -->|"Selected_via"| Presets
        CMakeRoot -->|"Includes"| LocalCMake
        LLAMA_BACKEND -->|"Orchestrated_by"| LLamaServer
    end
```
Sources: [cmake/local.cmake:1-155](), [docs/development.md:19-42](), [llama/server/CMakePresets.json:1-212]()

### Configuration Presets

Ollama defines build orchestration presets for standardized local and CI builds in `llama/server/CMakePresets.json` [llama/server/CMakePresets.json:1-212](). You can configure a build directly via CMake:

```shell
cmake -S . -B build -DOLLAMA_LLAMA_BACKENDS="cpu"
```
Sources: [docs/development.md:24-25](), [llama/server/CMakePresets.json:1-25]()

---

## 3. Platform-Specific Build Workflows

### macOS Build Pipeline

On macOS, native compilation uses Clang and the Metal framework. The build script orchestrates shared sources and builds universal binaries.

```mermaid
graph TD
    subgraph CodeSpace ["Code Entity Space"]
        CMakeConfig["cmake -B build ."]
        SourceBuild["cmake --build build"]
        PrepareRuntime["build/lib/ollama"]
        
        CMakeConfig -->|"Configures_CMake"| CMake["CMakeLists.txt"]
        CMake -->|"Builds_Targets"| Targets["ollama-local & ollama-mlx-backends"]
        Targets -->|"Produced"| PrepareRuntime
    end
```
Sources: [docs/development.md:21-27]()

To execute a local macOS build:
```shell
cmake -B build .
cmake --build build --parallel 8
./ollama serve
```
Sources: [docs/development.md:24-27]()

### Windows Build Pipeline

Windows builds rely on Visual Studio 2022 and PowerShell scripts [docs/development.md:70-97](). The build system checks for the required MSVC toolchain for Ninja backends.

```shell
cmake -B build . -DOLLAMA_LLAMA_BACKENDS="cuda_v13;vulkan"
cmake --build build --parallel 8
```
Sources: [docs/development.md:35-40](), [docs/development.md:70-97]()

### Linux Build Pipeline

Linux builds are typically encapsulated inside Docker containers using multi-stage `Dockerfile` definitions and build scripts [scripts/build_docker.sh:18-24](), [Dockerfile:1-40]().

```shell
docker build .
```
For specific ROCm support:
```shell
docker build --build-arg FLAVOR=rocm .
```
Sources: [docs/development.md:158-168](), [scripts/build_docker.sh:18-35]()

Sources: [docs/development.md:70-119](), [scripts/build_docker.sh:1-35]()

---

## 4. MLX Engine and Local Source Overrides

The MLX engine enables running safetensors-based models [docs/development.md:120-123](). For active development on MLX or `mlx-c`, you can point CMake to local source checkouts using environment variables [docs/development.md:133-140]().

```shell
export OLLAMA_MLX_SOURCE=/path/to/mlx
export OLLAMA_MLX_C_SOURCE=/path/to/mlx-c
cmake -B build .
cmake --build build --parallel 8
```
Sources: [docs/development.md:133-140]()

Sources: [docs/development.md:120-156]()

---

## 5. Runtime Library Discovery and Artifact Placement

Ollama expects compiled native runners and shared acceleration libraries (`libggml-*`, `libmlx.*`) to reside in specific relative directories at runtime [docs/development.md:178-187]().

The application resolves helper binaries in the following order:
1. `../lib/ollama` (Standard installations where `ollama` executable is located in `bin/`) [docs/development.md:182]()
2. `./lib/ollama` (Windows release payloads and local distribution outputs) [docs/development.md:183]()
3. `.` (macOS release artifacts where helpers are colocated alongside the main binary) [docs/development.md:184]()
4. `build/lib/ollama` and `dist/<platform>/lib/ollama` (Local development build directories) [docs/development.md:185]()

If these native libraries are missing or out of sync with CGO bindings, the runtime will fail to load hardware acceleration backends [docs/development.md:17-18](), [docs/development.md:187]().

Sources: [docs/development.md:178-187]()

---

## 6. Testing and Quality Assurance

After successfully building Ollama from source, you can execute the test suite using standard Go testing commands [docs/development.md:170-176]():

```shell
go test ./...
```
Sources: [docs/development.md:174-176]()

Sources: [docs/development.md:170-176]()

---

# Page: Platform-Specific Build Details

# Platform-Specific Build Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/prepare_mlx_darwin.sh](.github/scripts/prepare_mlx_darwin.sh)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/test-llamacpp-update.yaml](.github/workflows/test-llamacpp-update.yaml)
- [.github/workflows/test-xgrammar.yaml](.github/workflows/test-xgrammar.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [Dockerfile](Dockerfile)
- [LLAMA_CPP_VERSION](LLAMA_CPP_VERSION)
- [app/ollama.iss](app/ollama.iss)
- [cmake/apply-git-patches.cmake](cmake/apply-git-patches.cmake)
- [cmake/local.cmake](cmake/local.cmake)
- [cmake/mlx/CMakeLists.txt](cmake/mlx/CMakeLists.txt)
- [cmake/windows-arm64-llvm-mingw.cmake](cmake/windows-arm64-llvm-mingw.cmake)
- [llama/compat/001-llama-cpp-hooks.patch](llama/compat/001-llama-cpp-hooks.patch)
- [llama/compat/README.md](llama/compat/README.md)
- [llama/compat/compat.cmake](llama/compat/compat.cmake)
- [llama/compat/llama-ollama-compat.cpp](llama/compat/llama-ollama-compat.cpp)
- [llama/compat/llama-ollama-compat.h](llama/compat/llama-ollama-compat.h)
- [llama/server/CMakeLists.txt](llama/server/CMakeLists.txt)
- [llm/llama_server.go](llm/llama_server.go)
- [llm/llama_server_test.go](llm/llama_server_test.go)
- [mlx/dynamic.go](mlx/dynamic.go)
- [mlx/path.go](mlx/path.go)
- [mlx/path_linux_test.go](mlx/path_linux_test.go)
- [mlx/path_test.go](mlx/path_test.go)
- [mlxrunner/xgrammar/native/CMakeLists.txt](mlxrunner/xgrammar/native/CMakeLists.txt)
- [scripts/build_darwin.sh](scripts/build_darwin.sh)
- [scripts/build_linux.sh](scripts/build_linux.sh)
- [scripts/build_windows.ps1](scripts/build_windows.ps1)
- [scripts/env.sh](scripts/env.sh)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)

</details>



## Purpose and Scope

This page details the platform-specific build configurations, scripts, and containerized compilation workflows used to build Ollama across macOS, Windows, and Linux. It covers root CMake orchestration, platform build scripts (`scripts/build_darwin.sh`, `scripts/build_windows.ps1`, `scripts/build_linux.sh`), toolchain detection, superbuild pinning for `llama.cpp` and `MLX`, compatibility patching, GPU library compilation (CUDA, ROCm, Vulkan, Metal), and cross-compilation setup.

For general build prerequisites, see [Building from Source](9.1). For details on artifact distribution and release packaging, see [Release Process](9.5).

---

## Build System Overview and Orchestration

Ollama uses a multi-layered build orchestration anchored by the root `CMakeLists.txt`, which configures global build options, search paths, and delegates platform-specific behaviors through `cmake/local.cmake` [CMakeLists.txt:1-70](). Cross-compilation settings in the root configuration automatically adjust `CMAKE_SYSTEM_PROCESSOR` when `CMAKE_OSX_ARCHITECTURES` targets a single non-host architecture [CMakeLists.txt:5-19]().

### Architecture to Code Entity Mapping

The following diagram associates high-level build system components with their corresponding script functions, configuration files, and build targets in the codebase.

Title: "Build System Component Mapping"
```mermaid
graph TB
    subgraph "Platform_Entry_Points"
        DarwinScript["scripts/build_darwin.sh<br/>_build_darwin()<br/>_sign_darwin()<br/>_package_darwin_runtime()"]
        WindowsScript["scripts/build_windows.ps1<br/>findVisualStudioInstall()<br/>ensureMsvcForNinja()<br/>findWindowsCPUCompiler()"]
        LinuxScript["scripts/build_linux.sh<br/>docker buildx build"]
    end
    
    subgraph "CMake_Configuration"
        CMakePresets["CMakePresets.json<br/>'Default', 'MLX Metal'"]
        LocalCMake["cmake/local.cmake<br/>ollama_check_metal_toolchain()<br/>ollama_default_mlx_backends()"]
        RootCMake["CMakeLists.txt<br/>project(Ollama)<br/>CMAKE_OSX_ARCHITECTURES"]
    end
    
    subgraph "Build_Targets_And_Artifacts"
        LlamaServer["llama-server<br/>lib/ollama/llama-server"]
        CUDALib["libggml-cuda.so<br/>lib/ollama/cuda_v12<br/>lib/ollama/cuda_v13"]
        ROCmLib["libggml-hip.so<br/>lib/ollama/rocm_v7_2"]
        VulkanLib["libggml-vulkan.so<br/>lib/ollama/vulkan"]
        MLXLib["libmlx.dylib<br/>lib/ollama/mlx_metal_v*"]
    end
    
    subgraph "Go_Compilation"
        GoBuild["go build<br/>CGO_ENABLED=1<br/>-ldflags version.Version"]
        OllamaBinary["dist/ollama<br/>dist/windows-amd64/ollama.exe<br/>dist/darwin/ollama"]
    end
    
    DarwinScript --> LocalCMake
    WindowsScript --> LocalCMake
    LinuxScript --> LocalCMake
    
    LocalCMake --> CMakePresets
    CMakePresets --> RootCMake
    RootCMake --> LlamaServer
    RootCMake --> CUDALib
    RootCMake --> ROCmLib
    RootCMake --> VulkanLib
    RootCMake --> MLXLib
    
    LlamaServer --> GoBuild
    CUDALib --> GoBuild
    MLXLib --> GoBuild
    
    GoBuild --> OllamaBinary
```

Sources: [CMakeLists.txt:1-70](), [CMakePresets.json:1-33](), [scripts/build_darwin.sh:40-91](), [scripts/build_windows.ps1:14-187]()

---

## macOS Build Process

The macOS build is managed by `scripts/build_darwin.sh`, producing universal binaries that support both Intel (`amd64`) and Apple Silicon (`arm64`) architectures [scripts/build_darwin.sh:14-154](). 

### Architecture-Specific Build Flow

The `_build_darwin` function prepares shared native sources via `FetchContent` and loops over target architectures [scripts/build_darwin.sh:40-90](). For `arm64`, it compiles CPU and MLX Metal backends (`metal_v3` and `metal_v4`). For `amd64`, it compiles CPU and MLX with x64 Mac acceleration options [scripts/build_darwin.sh:54-71]().

Title: "macOS Universal Build Flow"
```mermaid
graph TD
    subgraph "build_darwin_Functions"
        Start["_build_darwin()"]
        PrepSource["cmake --target ollama-llama-cpp-source<br/>ollama-mlx-sources"]
        ArchLoop["for ARCH in arm64 amd64"]
    end
    
    subgraph "arm64_Build_Path"
        ARM64CMake["cmake -S . -B build/darwin-arm64<br/>-DOLLAMA_MLX_BACKENDS='metal_v3;metal_v4'"]
        ARM64Build["cmake --build build/darwin-arm64<br/>target: ollama-local<br/>target: ollama-mlx-backends"]
    end
    
    subgraph "amd64_Build_Path"
        AMD64CMake["cmake -S . -B build/darwin-amd64<br/>-DCMAKE_OSX_ARCHITECTURES=x86_64<br/>-DMLX_ENABLE_X64_MAC=ON"]
        AMD64Build["cmake --build build/darwin-amd64<br/>target: ollama-local<br/>target: ollama-mlx-backends"]
    end
    
    subgraph "Universal_Binary_Packaging"
        MergePayload["_merge_darwin_payload()"]
        Lipo["lipo -create -output dist/darwin/ollama<br/>dist/darwin-*/ollama"]
        Sign["_sign_darwin()<br/>codesign -s $APPLE_IDENTITY"]
    end
    
    Start --> PrepSource
    PrepSource --> ArchLoop
    ArchLoop -- "ARCH=arm64" --> ARM64CMake
    ARM64CMake --> ARM64Build
    
    ArchLoop -- "ARCH=amd64" --> AMD64CMake
    AMD64CMake --> AMD64Build
    
    ARM64Build --> MergePayload
    AMD64Build --> MergePayload
    MergePayload --> Lipo
    Lipo --> Sign
```

Sources: [scripts/build_darwin.sh:40-90](), [scripts/build_darwin.sh:93-154](), [scripts/build_darwin.sh:169-180]()

### macOS Compiler Flags and Deployment Target

Mac builds enforce a deployment target of `14.0` with optimized CGo flags [scripts/build_darwin.sh:15-18]():

| Variable | arm64 Value | amd64 Value |
|----------|-------------|-------------|
| `CMAKE_OSX_DEPLOYMENT_TARGET` | `14.0` | `14.0` |
| `CGO_CFLAGS` | `-O3 -mmacosx-version-min=14.0` | `-O3 -mmacosx-version-min=14.0` |
| `CGO_LDFLAGS` | `-lc++ -framework Metal -framework Foundation -framework Accelerate` | `-ldl -lc++ -framework Accelerate` |

Sources: [scripts/build_darwin.sh:15-18](), [scripts/build_darwin.sh:58-71]()

---

## Windows Build Process

Windows builds are orchestrated via `scripts/build_windows.ps1` and GitHub Actions workflows, compiling binaries and packaging installers [.github/workflows/release.yaml:95-182](), [scripts/build_windows.ps1:1-15]().

*   **Compiler Discovery**: `findWindowsCPUCompiler` searches for `llvm-mingw`, `MSYS2 clang64`, or `MSYS2 UCRT64 GCC` toolchains [scripts/build_windows.ps1:88-110]().
*   **MSVC and Ninja Integration**: `ensureMsvcForNinja` verifies the presence of `cl.exe` for the target architecture, invoking `Enter-VsDevShell` via `Microsoft.VisualStudio.DevShell.dll` when necessary [scripts/build_windows.ps1:133-187]().
*   **Installer Packaging**: The Inno Setup script `app/ollama.iss` packages `ollama.exe`, `llama-server.exe`, and GPU backend libraries into `OllamaSetup.exe`, registering environment PATH entries and the `ollama://` protocol handler [app/ollama.iss:32-164]().

Sources: [scripts/build_windows.ps1:88-187](), [app/ollama.iss:32-164]()

---

## Linux Build Process and Docker Integration

Linux builds rely on multi-stage Docker builds defined in the top-level `Dockerfile`, providing isolated compilation environments for CPU, CUDA 12, CUDA 13, ROCm, and Vulkan backends [Dockerfile:1-166]().

### Docker Build Stages

| Stage Name | Base Image / Platform | Purpose |
|------------|-----------------------|---------|
| `base-amd64` | `rocm/dev-almalinux-8` | Base environment for x86_64, including CUDA and ROCm repos [Dockerfile:17-21](). |
| `base-arm64` | `almalinux:8` | Base environment for ARM64 builds [Dockerfile:22-28](). |
| `llama-server-cpu` | `cpu-deps` | Compiles CPU-native `llama-server` and OpenMP runtimes [Dockerfile:83-101](). |
| `llama-server-cuda_v12` | `cuda-12-deps` | Compiles CUDA 12 accelerated server backends [Dockerfile:105-117](). |
| `llama-server-cuda_v13` | `cuda-13-deps` | Compiles CUDA 13 accelerated server backends [Dockerfile:118-130](). |
| `llama-server-rocm_v7_2` | `rocm-7-deps` | Compiles ROCm/HIP accelerated server backends [Dockerfile:131-145](). |
| `llama-server-vulkan` | `vulkan-deps` | Compiles Vulkan accelerated server backends [Dockerfile:146-158](). |

Local archive creation and compression are managed by `scripts/build_linux.sh` using Docker buildx [scripts/build_linux.sh:35-58]().

Sources: [Dockerfile:17-160](), [scripts/build_linux.sh:35-58]()

---

## Superbuild Pinning, Versioning, and Patching

Ollama pins exact upstream dependency versions (`LLAMA_CPP_VERSION`, `MLX_VERSION`, `MLX_C_VERSION`) [LLAMA_CPP_VERSION:1](), [.github/workflows/release.yaml:27](). Compatibility patches and hook definitions are applied during CMake configuration via `cmake/apply-git-patches.cmake` and files under `llama/compat/`.

### Version Pinning and Patching Entity Mapping

Title: "Superbuild Pinning and Patching Entity Mapping"
```mermaid
graph TB
    subgraph "Version_Pinning_Files"
        LlamaVersion["LLAMA_CPP_VERSION<br/>b12651"]
        MLXVersion["MLX_VERSION"]
        MLXCVersion["MLX_C_VERSION"]
    end
    
    subgraph "CI_Workflows_And_Setup"
        ReleaseWorkflow[".github/workflows/release.yaml<br/>setup-environment<br/>vendorsha"]
        TestWorkflow[".github/workflows/test.yaml<br/>changes<br/>patches"]
    end
    
    subgraph "Patching_And_Compatibility"
        ApplyPatches["cmake/apply-git-patches.cmake"]
        PatchFile["llama/compat/001-llama-cpp-hooks.patch"]
        CompatCpp["llama/compat/llama-ollama-compat.cpp<br/>translate_metadata()<br/>should_skip_tensor()"]
    end
    
    LlamaVersion --> ReleaseWorkflow
    MLXVersion --> ReleaseWorkflow
    MLXCVersion --> ReleaseWorkflow
    
    LlamaVersion --> TestWorkflow
    MLXVersion --> TestWorkflow
    
    ReleaseWorkflow --> ApplyPatches
    TestWorkflow --> ApplyPatches
    ApplyPatches --> PatchFile
    PatchFile --> CompatCpp
```

Sources: [LLAMA_CPP_VERSION:1](), [.github/workflows/release.yaml:13-28](), [.github/workflows/test.yaml:21-80]()

---

## Cross-Compilation and GPU Library Integration

Cross-compilation and multi-backend GPU integration are validated through matrix jobs in CI (`.github/workflows/release.yaml` and `test.yaml`) [.github/workflows/release.yaml:95-182](), [.github/workflows/test.yaml:81-124]().

*   **CMake Presets**: `CMakePresets.json` defines standard configuration presets (`Default`, `MLX Metal`, etc.) to streamline local and CI compilation [CMakePresets.json:1-33]().
*   **CUDA Matrix**: Windows and Linux build pipelines configure presets for CUDA 12 (`cuda_v12`) and CUDA 13 (`cuda_v13`) with architecture flags (`CMAKE_CUDA_ARCHITECTURES`) [.github/workflows/release.yaml:107-145](), [.github/workflows/test.yaml:93-98]().
*   **ROCm / Vulkan**: ROCm 7 builds target target AMD architectures (`AMDGPU_TARGETS`), while Vulkan builds integrate LunarG SDK headers and validation layers [.github/workflows/release.yaml:148-156](), [.github/workflows/test.yaml:99-115]().
*   **Runtime Payload Structure**: Compiled backend libraries are placed into variant subdirectories under `lib/ollama/` (e.g., `lib/ollama/cuda_v13/`, `lib/ollama/rocm_v7_2/`, `lib/ollama/vulkan/`), allowing the runtime loader to dynamically load the appropriate accelerator library based on hardware discovery [app/ollama.iss:95](), [Dockerfile:80-82]().

Sources: [CMakePresets.json:1-33](), [.github/workflows/release.yaml:95-182](), [.github/workflows/test.yaml:81-124]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bench/README.md](cmd/bench/README.md)
- [cmd/bench/bench.go](cmd/bench/bench.go)
- [cmd/bench/bench_test.go](cmd/bench/bench_test.go)
- [cmd/bench/decision.go](cmd/bench/decision.go)
- [cmd/bench/decision_test.go](cmd/bench/decision_test.go)
- [cmd/bench/prompts/HumanEval.jsonl](cmd/bench/prompts/HumanEval.jsonl)
- [cmd/bench/prompts/LICENSE](cmd/bench/prompts/LICENSE)
- [integration/README.md](integration/README.md)
- [integration/api_test.go](integration/api_test.go)
- [integration/basic_test.go](integration/basic_test.go)
- [integration/concurrency_test.go](integration/concurrency_test.go)
- [integration/context_test.go](integration/context_test.go)
- [integration/embed_test.go](integration/embed_test.go)
- [integration/llm_image_test.go](integration/llm_image_test.go)
- [integration/max_queue_test.go](integration/max_queue_test.go)
- [integration/quantization_test.go](integration/quantization_test.go)
- [integration/reg_create_test.go](integration/reg_create_test.go)
- [integration/reg_groups_test.go](integration/reg_groups_test.go)
- [integration/reg_release_test.go](integration/reg_release_test.go)
- [integration/reg_required_test.go](integration/reg_required_test.go)
- [integration/systemone_test.go](integration/systemone_test.go)
- [integration/testdata/embed.json](integration/testdata/embed.json)
- [integration/tools_test.go](integration/tools_test.go)
- [integration/utils_test.go](integration/utils_test.go)
- [integration/vision_test.go](integration/vision_test.go)
- [internal/decisiontest/corpus.go](internal/decisiontest/corpus.go)
- [internal/decisiontest/corpus_test.go](internal/decisiontest/corpus_test.go)
- [internal/decisiontest/response.go](internal/decisiontest/response.go)
- [internal/decisiontest/response_test.go](internal/decisiontest/response_test.go)
- [server/logprob.go](server/logprob.go)

</details>



This document covers Ollama's testing infrastructure, continuous integration workflows, integration test suites, and benchmarking tools. It details the test categories, the integration test framework (`integration/`), unit test organization, CI/CD pipelines, and the `cmd/bench` benchmarking utility.

For information about building from source, see [Building from Source](9.1). For platform-specific build details, see [Platform-Specific Build Details](9.2).

---

## Test Infrastructure and Suite Organization

Ollama employs a testing strategy combining standard Go unit tests (`go test ./...`) with a specialized integration test suite gated by build tags (`//go:build integration`). The integration tests are organized into distinct test group functions within `[integration/reg_groups_test.go:34-141]`, which invoke specific test cases based on build tags like `fast`, `release`, `library`, or `create`.

### Diagram: Test Architecture and Data Flow

```mermaid
graph TB
    subgraph "TestCategories"
        UnitTests["UnitTests<br/>`go test ./...`"]
        IntegrationTests["IntegrationTests<br/>`-tags=integration`"]
    end
    
    subgraph "TestExecutionModes"
        LocalServer["LocalServerMode<br/>`startServer()`"]
        ExistingServer["ExistingServerMode<br/>`OLLAMA_TEST_EXISTING`"]
    end
    
    subgraph "TestUtilities"
        InitServer["InitServerConnection()"]
        PullModel["pullOrSkip()"]
        DoChat["DoChat()"]
        FindPort["FindPort()"]
    end
    
    subgraph "CI_CD_Workflows"
        TestWorkflow["TestWorkflow<br/>`.github/workflows/test.yaml`"]
        ReleaseWorkflow["ReleaseWorkflow<br/>`.github/workflows/release.yaml`"]
    end
    
    IntegrationTests --> LocalServer
    IntegrationTests --> ExistingServer
    
    LocalServer --> InitServer
    ExistingServer --> InitServer
    
    InitServer --> PullModel
    InitServer --> DoChat
    
    TestWorkflow --> UnitTests
    TestWorkflow --> IntegrationTests
```

Sources: `[integration/utils_test.go:1-5]`, `[integration/utils_test.go:116-121]`, `[integration/utils_test.go:123-136]`, `[integration/utils_test.go:183-231]`, `[.github/workflows/test.yaml:1-20]`

---

## Integration Test Framework

### Test Server Lifecycle

Integration tests in the `integration/` package require an active Ollama server instance. The framework supports two primary execution modes:

- **Local Server Mode**: If `OLLAMA_TEST_EXISTING` is unset, tests spawn a local Ollama server subprocess via `startServer()`. `[integration/utils_test.go:160-162]`
- **Existing Server Mode**: If `OLLAMA_TEST_EXISTING` is defined, tests connect directly to the specified endpoint without managing a server subprocess. `[integration/utils_test.go:138-172]`

The `startServer()` function locates the compiled CLI binary and launches `ollama serve`. `[integration/utils_test.go:183-231]`

### Core Test Utilities

| Function | Code Entity / Role | File Range |
| :--- | :--- | :--- |
| `GetTestEndpoint` | Resolves the host and port for test connections. | `[integration/utils_test.go:138-172]()` |
| `pullOrSkip` | Ensures a model is present locally, pulling it or skipping the test. | `[integration/utils_test.go:116-121]()` |
| `requireCapability` | Verifies model capabilities (e.g., tools, vision, embedding) or skips. | `[integration/utils_test.go:91-110]()` |
| `FindPort` | Allocates an available ephemeral TCP port for local server instances. | `[integration/utils_test.go:123-136]()` |

Sources: `[integration/utils_test.go:91-231]`

---

## Test Categories and Groupings

Integration tests are partitioned into logical functional groups via `[integration/reg_groups_test.go:34-141]`:

### Concurrency and Stress Tests
- **`runConcurrentChat`**: Sends parallel requests to a single model to validate thread safety and correctness under load. `[integration/concurrency_test.go:23-59]`
- **`runMultiModelStress`**: Loads multiple models to induce VRAM oversubscription and test scheduler eviction/thrashing. `[integration/concurrency_test.go:63-222]`
- **`runMaxQueue`**: Stresses the server request queue limits. `[integration/max_queue_test.go:19-124]`

### Context and Generation Tests
- **`runLongInputContext`**: Verifies runner handling of prompts exceeding `num_ctx`. `[integration/context_test.go:22-80]`
- **`runContextExhaustion`**: Tests behavior under full context utilization. `[integration/context_test.go:91-125]`
- **`runAPIGenerate` / `runAPIChat`**: Validates streaming and non-streaming responses, logprobs, and metrics. `[integration/api_test.go:41-241]`

### Embedding and Tool Calling Tests
- **`runEmbedCosineDistanceCorrelation`**: Tests cosine similarity and Euclidean/Manhattan distance consistency across embeddings. `[integration/embed_test.go:103-176]`
- **`runAPIToolCallingModel`**: Validates function-calling protocols against tool-capable models. `[integration/tools_test.go:53-77]`
- **`runVisionTextModel`**: Tests multimodal vision and text integration. `[integration/llm_image_test.go:18-58]`

Sources: `[integration/reg_groups_test.go:34-141]`, `[integration/concurrency_test.go:23-222]`, `[integration/context_test.go:22-166]`, `[integration/api_test.go:41-241]`, `[integration/embed_test.go:103-176]`, `[integration/tools_test.go:53-77]`, `[integration/llm_image_test.go:18-58]`

---

## GitHub Actions CI/CD Workflows

The repository uses GitHub Actions workflows for continuous integration and release automation:

- **`test.yaml`**: Runs on pull requests, executing path-filtered jobs, patch verification (`llama-server` patches), unit tests, and multi-platform integration tests across CPU, CUDA, ROCm, Vulkan, and MLX runners. `[.github/workflows/test.yaml:1-160]`
- **`release.yaml`**: Triggers on version tags (`v*`) to build universal macOS binaries (`scripts/build_darwin.sh`), Windows GPU DLL packages, and multi-architecture Linux images using `docker buildx`. `[.github/workflows/release.yaml:1-164]`, `[scripts/build_darwin.sh:169-185]`

Sources: `[.github/workflows/test.yaml:1-160]`, `[.github/workflows/release.yaml:1-164]`, `[scripts/build_darwin.sh:169-185]`

---

## Benchmark Tooling (`cmd/bench`)

Ollama includes a benchmarking utility in `cmd/bench` for measuring model throughput, Time-to-First-Token (TTFT), VRAM consumption, and output generation quality [cmd/bench/README.md:1-16].

### Key Features and Implementation
- **Warmup Phase**: Stabilizes measurements before timed epochs [cmd/bench/README.md:11].
- **Controlled Prompt Sizing**: Uses subsetted problems from HumanEval (`[cmd/bench/bench.go:77-110]`) combined with letter padding (`[cmd/bench/bench.go:153-162]`) to ensure exact token length matching across runs [cmd/bench/README.md:52-61].
- **Output Formats**: Supports `benchstat` and CSV formatting [cmd/bench/README.md:16].

### Diagram: Concurrency Test Flow and Code Entities

```mermaid
graph TD
    StressTest["MultiModelStressTest<br/>`runMultiModelStress()`"] --> Init["ServerConnectionInit<br/>`InitServerConnection()`"]
    Init --> Pull["PullOrSkipModels<br/>`pullOrSkip()`"]
    Pull --> VRAMCheck["ListRunningModels<br/>`client.ListRunning()`"]
    VRAMCheck --> ConcurrentLoop["WaitGroupLoop<br/>`sync.WaitGroup`"]
    ConcurrentLoop --> DoChat["ExecuteChatRequest<br/>`DoChat()`"]
    DoChat --> ClientAPI["APIClientChat<br/>`api.Client.Chat()`"]
    ClientAPI --> ServerProcess["OllamaServerSubprocess<br/>`ollama serve`"]
```

Sources: `[integration/concurrency_test.go:63-222]`, `[integration/utils_test.go:183-231]`, `[integration/utils_test.go:116-121]`, `[cmd/bench/bench.go:1-200]`

### Diagram: CI/CD Build Preset Mapping

```mermaid
graph LR
    Workflow["CIWorkflow<br/>`test.yaml` / `release.yaml`"] --> PresetSelection["CMakePresetSelection"]
    PresetSelection -- "Default" --> DefaultPreset["DefaultPreset<br/>Release Build"]
    PresetSelection -- "MLX" --> MLXPreset["MLXMetalPreset<br/>metal_v3;metal_v4"]
    PresetSelection -- "CUDA" --> CUDAPreset["CUDAPreset<br/>cuda_v12;cuda_v13"]
    PresetSelection -- "ROCm" --> ROCmPreset["ROCmPreset<br/>rocm_v7"]
    PresetSelection -- "Vulkan" --> VulkanPreset["VulkanPreset<br/>vulkan"]
    
    DefaultPreset --> CMakeConfig["CMakeConfiguration<br/>`CMakeLists.txt`"]
    MLXPreset --> CMakeConfig
    CUDAPreset --> CMakeConfig
    ROCmPreset --> CMakeConfig
    VulkanPreset --> CMakeConfig
```

Sources: `[.github/workflows/test.yaml:84-120]`, `[CMakePresets.json:1-33]`, `[CMakeLists.txt:1-66]`

---

# Sources
- `[.github/workflows/release.yaml:1-164]`
- `[.github/workflows/test.yaml:1-160]`
- `[Dockerfile:1-160]`
- `[CMakeLists.txt:1-67]`
- `[CMakePresets.json:1-33]`
- `[integration/utils_test.go:1-235]`
- `[integration/concurrency_test.go:1-222]`
- `[integration/context_test.go:1-166]`
- `[integration/max_queue_test.go:19-124]`
- `[integration/api_test.go:41-241]`
- `[integration/embed_test.go:103-202]`
- `[integration/llm_image_test.go:18-93]`
- `[integration/tools_test.go:1-77]`
- `[integration/basic_test.go:16-189]`
- `[integration/reg_groups_test.go:1-146]`
- `[scripts/build_darwin.sh:1-187]`
- `[scripts/build_windows.ps1:1-220]`
- `[scripts/build_linux.sh:1-76]`
- `[integration/README.md:1-17]`
- `[cmd/bench/README.md:1-143]`
- `[cmd/bench/bench.go:1-200]`

---

# Page: Shared Utility Packages

# Shared Utility Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yaml](.golangci.yaml)
- [cmd/editor_unix.go](cmd/editor_unix.go)
- [cmd/editor_windows.go](cmd/editor_windows.go)
- [format/bytes.go](format/bytes.go)
- [format/time.go](format/time.go)
- [format/time_test.go](format/time_test.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [progress/bar.go](progress/bar.go)
- [progress/progress.go](progress/progress.go)
- [progress/progress_test.go](progress/progress_test.go)
- [progress/spinner.go](progress/spinner.go)
- [readline/buffer.go](readline/buffer.go)
- [readline/errors.go](readline/errors.go)
- [readline/history.go](readline/history.go)
- [readline/readline.go](readline/readline.go)
- [readline/readline_unix.go](readline/readline_unix.go)
- [readline/readline_windows.go](readline/readline_windows.go)
- [readline/term.go](readline/term.go)
- [readline/term_bsd.go](readline/term_bsd.go)
- [readline/term_linux.go](readline/term_linux.go)
- [readline/term_windows.go](readline/term_windows.go)
- [readline/types.go](readline/types.go)
- [types/model/name.go](types/model/name.go)
- [types/model/name_test.go](types/model/name_test.go)
- [types/syncmap/syncmap.go](types/syncmap/syncmap.go)

</details>



## Purpose and Scope

This page documents the cross-cutting helper and utility packages in the Ollama codebase. These packages provide foundational support across CLI interactions, terminal user interfaces, data formatting, model naming conventions, concurrent data structures, and static analysis/dependency configurations.

---

## 1. Formatting (`format/`)

The `format/` package supplies helpers for human-readable representations of data sizes (bytes) and durations.

### Byte and Unit Formatting
`format/bytes.go` defines standard binary and decimal byte multipliers (`KiloByte`, `MegaByte`, `GigaByte`, `TeraByte`, `KibiByte`, `MebiByte`, `GibiByte`) [format/bytes.go:8-19]() and implements conversion routines:
* `HumanBytes(b int64)`: Converts raw byte counts into decimal-scaled strings (e.g., KB, MB, GB, TB) using 1000-based divisors, formatting values with single-decimal precision when non-integer [format/bytes.go:21-50]().
* `HumanBytes2(b uint64)`: Converts binary-scaled byte counts using 1024-based divisors (`KiB`, `MiB`, `GiB`) [format/bytes.go:52-63]().

Title: Formatting Natural Language to Code Entities
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        RawBytes["DownloadSizeInBytes"]
        BinaryBytes["MemorySizeInBytes"]
    end

    subgraph "Code_Entity_Space"
        HB["format.HumanBytes"]
        HB2["format.HumanBytes2"]
    end

    RawBytes --> HB
    BinaryBytes --> HB2
```
Sources: [format/bytes.go:1-63]()

---

## 2. Terminal Progress and Spinners (`progress/`)

The `progress/` package manages multi-line CLI feedback, including dynamic progress bars and asynchronous spinners.

### Progress Coordinator
`Progress` (`progress/progress.go`) coordinates concurrent status updates using a thread-safe `sync.Mutex` and a background render goroutine ticking every 100ms [progress/progress.go:23-44, 150-163](). It suppresses terminal flicker by invoking ANSI synchronized output sequences (`\033[?2026h`) and hides the cursor during redraw operations [progress/progress.go:125-131]().

### Progress Bars and Spinners
* **`Bar` (`progress/bar.go`)**: Tracks `currentValue`, `maxValue`, and `initialValue` [progress/bar.go:15-31](). It calculates moving-average transfer rates using sliding time-buckets (`bucket`) and projects remaining time [progress/bar.go:33-37, 195-220]().
* **`Spinner` (`progress/spinner.go`)**: Manages animated terminal spinner frames (`⠋`, `⠙`, etc.) driven by an atomic message store (`atomic.Value`) and a ticker loop [progress/spinner.go:11-40, 75-89]().

Title: Terminal Progress Rendering Architecture
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        UserFeedback["CLIProgressDisplay"]
        TransferRate["TransferRateCalculation"]
    end

    subgraph "Code_Entity_Space"
        Prog["progress.Progress"]
        Bar["progress.Bar"]
        Spin["progress.Spinner"]
    end

    UserFeedback --> Prog
    Prog --> Bar
    Prog --> Spin
    Bar --> TransferRate
```
Sources: [progress/progress.go:1-163](), [progress/bar.go:1-228](), [progress/spinner.go:1-99]()

---

## 3. Interactive Line Reader (`readline/`)

The `readline/` package implements a custom terminal line editor supporting raw mode input, multiline prompt alternation, cursor movement, bracketed paste detection, and persistent history.

### Core Components
* **`Terminal` & `Instance` (`readline/readline.go`)**: Manages raw terminal mode state via `x/term` [readline/readline.go:33-75](), handles control key sequences, and coordinates multiline pasting buffers [readline/readline.go:78-112]().
* **`Buffer` (`readline/buffer.go`)**: Implements rune-level editing buffers using `arraylist.List[rune]` [readline/buffer.go:12-22](), managing multi-line display coordinates, word movements (`MoveLeftWord`, `MoveRightWord`) [readline/buffer.go:80-138](), and UTF-8 column widths via `go-runewidth` [readline/buffer.go:56]().
* **`History` (`readline/history.go`)**: Persists command history in `~/.ollama/history`, handling line truncation limits, file initialization, and atomic saves via temporary files [readline/history.go:15-38, 92-151]().

Title: Readline Terminal Input Flow
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserKeystroke["InteractiveKeystroke"]
        HistoryNav["CommandHistoryNavigation"]
    end

    subgraph "Code_Entity_Space"
        Inst["readline.Instance"]
        Buf["readline.Buffer"]
        Hist["readline.History"]
    end

    UserKeystroke --> Inst
    Inst --> Buf
    Inst --> Hist
    Hist --> HistoryNav
```
Sources: [readline/readline.go:1-285](), [readline/buffer.go:1-285](), [readline/history.go:1-151]()

---

## 4. Model Naming and Specialized Types (`types/model/`, `types/syncmap/`)

Ollama utilizes structured types for parsing model identifiers and handling concurrent maps safely across runtime packages.

### Model Name Parsing (`types/model/name.go`)
`Name` encapsulates structured components of a model reference: `Host`, `Namespace`, `Model`, `Tag`, and `ProtocolScheme` [types/model/name.go:93-99](). 
* `ParseName(s string)`: Parses raw strings and merges them with defaults (`registry.ollama.ai`, `library`, `latest`, `https`) [types/model/name.go:38-59, 140-142]().
* `ParseNameBare(s string)`: Extracts structured parts without applying default values [types/model/name.go:146-176]().

### Concurrent Syncmaps (`types/syncmap/`)
Provides concurrent map abstractions wrapping standard library primitives to ensure thread-safe data access across model schedulers and runner pools.

Sources: [types/model/name.go:1-396](), [types/syncmap/syncmap.go:1-1]()

---

## 5. Go Dependency and Lint Configuration

Ollama manages dependencies via `go.mod` (targeting Go `1.26.10`) [go.mod:1-3]() and enforces quality checks through `.golangci.yaml`.

### Linter & Depguard Rules
`.golangci.yaml` enables linters such as `asasalint`, `bodyclose`, `depguard`, `intrange`, and `makezero` [.golangci.yaml:1-19](). It configures `depguard` rules to prevent test-only packages (e.g., `internal/testutil`, `mlx/mlxtest`) from leaking into non-test production files [.golangci.yaml:24-37]().

Sources: [.golangci.yaml:1-66](), [go.mod:1-95]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/latest.yaml](.github/workflows/latest.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/test-llamacpp-update.yaml](.github/workflows/test-llamacpp-update.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [app/ollama.iss](app/ollama.iss)
- [cmake/local.cmake](cmake/local.cmake)
- [docs/development.md](docs/development.md)
- [llama/server/CMakePresets.json](llama/server/CMakePresets.json)
- [scripts/build_darwin.sh](scripts/build_darwin.sh)
- [scripts/build_docker.sh](scripts/build_docker.sh)
- [scripts/build_linux.sh](scripts/build_linux.sh)
- [scripts/build_windows.ps1](scripts/build_windows.ps1)
- [scripts/env.sh](scripts/env.sh)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/push_docker.sh](scripts/push_docker.sh)
- [scripts/tag_latest.sh](scripts/tag_latest.sh)

</details>



This document details Ollama's automated release infrastructure, covering versioning logic, cross-platform compilation workflows, code signing and notarization, Docker image publishing, and artifact distribution. The release pipeline transforms source code into standalone archives, native installers, and multi-architecture container images across macOS, Windows, and Linux.

For building during development, see [Building from Source](9.1); for platform-specific build parameters, see [Platform-Specific Build Details](9.2).

## Release Workflow Overview

The automated release lifecycle is initiated by pushing a Git tag matching `v*` [.github/workflows/release.yaml:3-6](). The GitHub Actions workflow orchestrates environment setup, parallel builds for macOS, Windows, and Linux, and final asset aggregation.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TagPush["Git Tag Push v*"] --> SetupJob
    end

    subgraph "CodeEntitySpace"
        SetupJob["setup-environment job .github/workflows/release.yaml:13"] --> DarwinBuild["darwin-build job .github/workflows/release.yaml:29"]
        SetupJob --> WinDepends["windows-depends matrix .github/workflows/release.yaml:95"]
        SetupJob --> LinuxBuild["linux build workflow .github/workflows/release.yaml"]
        DarwinBuild --> ReleaseJob["release publication"]
        WinDepends --> ReleaseJob
        LinuxBuild --> ReleaseJob
    end

    ReleaseJob --> GitHubRelease["GitHub Release Upload"]

    classDef default stroke:#333,fill:#fff,color:#000;
```
**Diagram: Release Pipeline Mapping (Natural Language to Code Entities)**

Sources: [.github/workflows/release.yaml:3-6](), [.github/workflows/release.yaml:13-183]()

## Version and Build Flag Generation

The `setup-environment` job extracts semantic versions from Git references and sets `GOFLAGS` ldflags to inject package metadata into the compiled binaries [.github/workflows/release.yaml:13-28]().

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        Ref["GITHUB_REF_NAME"] --> StepId["setup-environment step goflags .github/workflows/release.yaml:23"]
        StepId --> VerOut["VERSION output .github/workflows/release.yaml:18"]
        StepId --> GoFlagsOut["GOFLAGS output .github/workflows/release.yaml:17"]
        StepId --> VendorSha["vendorsha cache key .github/workflows/release.yaml:19"]
    end

    classDef default stroke:#333,fill:#fff,color:#000;
```
**Diagram: Version Extraction Logic (`setup-environment`)**

- `GOFLAGS`: Configures `version.Version` and `server.mode=release` via `-ldflags` [.github/workflows/release.yaml:25]().
- `vendorsha`: Computed from hashes in `LLAMA_CPP_VERSION`, `MLX_VERSION`, and `MLX_C_VERSION` [.github/workflows/release.yaml:27]().

Sources: [.github/workflows/release.yaml:13-28]()

## macOS Build and Code Signing Pipeline

The `darwin-build` job runs on `macos-26-xlarge` hardware and executes `scripts/build_darwin.sh` to compile universal binaries, tarballs, DMG packages, and the macOS application bundle [.github/workflows/release.yaml:29-46](), [scripts/build_darwin.sh:1-185]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        Script["scripts/build_darwin.sh"] --> Shared["_build_darwin function scripts/build_darwin.sh:40"]
        Shared --> CmakeArm["cmake -DCMAKE_OSX_ARCHITECTURES=arm64"]
        Shared --> CmakeX64["cmake -DCMAKE_OSX_ARCHITECTURES=x86_64"]
        CmakeArm --> GoBuild["cmake --build ollama-local"]
        CmakeX64 --> GoBuild
        GoBuild --> Prepare["_prepare_darwin_runtime function scripts/build_darwin.sh:138"]
        Prepare --> Lipo["lipo -create universal binary"]
        Lipo --> Sign["_sign_darwin function codesign scripts/build_darwin.sh:169"]
    end

    classDef default stroke:#333,fill:#fff,color:#000;
```
**Diagram: macOS Compilation and Signing Workflow**

### Build Script Implementation

The build process generates distinct architectures (`arm64` and `amd64`), links MLX metal backends, and merges them using `lipo` [scripts/build_darwin.sh:54-90](), [scripts/build_darwin.sh:138-154](). Code signing enforces the runtime option with `APPLE_IDENTITY` and notarizes the bundle [scripts/build_darwin.sh:169-181]().

Sources: [.github/workflows/release.yaml:29-46](), [scripts/build_darwin.sh:1-185]()

## Windows Build, GPU Matrix, and Signing Process

Windows builds use a matrix of GPU presets defined in `.github/workflows/release.yaml` and compiled via PowerShell scripts [scripts/build_windows.ps1:1-205](), [.github/workflows/release.yaml:95-183]().

### GPU Backend Matrix

| Preset | Target SDK / Toolchain | Build Step / Function |
| :--- | :--- | :--- |
| `CPU` | llvm-mingw / MSVC | `cpu cpuArm64` [.github/workflows/release.yaml:100-103]() |
| `CUDA 12` | CUDA 12.8.0 Toolkit | `cuda12` [.github/workflows/release.yaml:107-115]() |
| `CUDA 13` | CUDA 13.0.0 Toolkit | `cuda13` [.github/workflows/release.yaml:118-129]() |
| `ROCm 7` | ROCm 7.1 HIP SDK | `rocm7` [.github/workflows/release.yaml:148-151]() |
| `Vulkan` | Vulkan SDK 1.4.321.1 | `vulkan` [.github/workflows/release.yaml:154-156]() |
| `MLX CUDA 13` | CUDA 13.0 + cuDNN 9.18 | `mlxCuda13` [.github/workflows/release.yaml:159-182]() |

### Installer Assembly (`app/ollama.iss`)

Inno Setup compiles `app/ollama.iss` to package binaries, the `ollama app.exe` frontend, and runtime dependencies into `OllamaSetup.exe` [app/ollama.iss:8-48](). Binaries are signed using `signtool.exe` with cloud key containers [app/ollama.iss:78-81]().

Sources: [.github/workflows/release.yaml:95-183](), [scripts/build_windows.ps1:1-205](), [app/ollama.iss:1-48]()

## Linux Multi-Stage Docker Build and Packaging

Linux packages and archives are built using a multi-stage `Dockerfile` invoked by `scripts/build_linux.sh` [scripts/build_linux.sh:35-41](), [Dockerfile:1-166]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        BuildSh["scripts/build_linux.sh"] --> BuildX["docker buildx build Dockerfile target=archive"]
        BuildX --> CpuDeps["cpu-deps stage Dockerfile:46"]
        BuildX --> CudaDeps["cuda-12-deps stage Dockerfile:50"]
        BuildX --> RocmDeps["rocm-7-deps stage Dockerfile:60"]
        BuildX --> VulkanDeps["vulkan-deps stage Dockerfile:63"]
        CpuDeps --> LlamaServer["llama-server-cpu stage Dockerfile:85"]
        CudaDeps --> LlamaCuda["llama-server-cuda_v12 stage Dockerfile:105"]
        RocmDeps --> LlamaRocm["llama-server-rocm_v7_2 stage Dockerfile:131"]
        VulkanDeps --> LlamaVulkan["llama-server-vulkan stage Dockerfile:146"]
        LlamaServer --> Archive["archive output stage"]
        LlamaCuda --> Archive
        LlamaRocm --> Archive
        LlamaVulkan --> Archive
    end

    classDef default stroke:#333,fill:#fff,color:#000;
```
**Diagram: Linux Docker Multi-Stage Pipeline**

### Deduplication and Compression

After extraction from buildx, packaging scripts process shared object links, and `zstd -9` compresses archives for distribution [scripts/build_linux.sh:44-67]().

Sources: [Dockerfile:1-166](), [scripts/build_linux.sh:35-67]()

## Distribution and Installation Scripts

Client installation relies on shell scripts (`scripts/install.sh`) that dynamically target stable or preview release channels based on the `OLLAMA_CHANNEL` environment variable [scripts/install.sh:45-50]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserScript["curl install.sh | sh"] --> ChannelCheck["Channel Selection stable / preview"]
    end

    subgraph "CodeEntitySpace"
        ChannelCheck --> DownloadExtract["download_and_extract function scripts/install.sh:138"]
        DownloadExtract --> ZstCheck["Check .tar.zst availability scripts/install.sh:144"]
        ZstCheck -->|Available| ZstdExtract["zstd -d and tar extraction scripts/install.sh:156"]
        ZstCheck -->|Fallback| TgzExtract["tar -xzf fallback scripts/install.sh:163"]
    end

    classDef default stroke:#333,fill:#fff,color:#000;
```
**Diagram: Installation Script Fallback and Extraction Logic**

- **Channels**: Supports `stable` (default) and `preview` deployment channels [scripts/install.sh:45-50]().
- **Archive Fallback**: Attempts to download high-compression `.tar.zst` payloads with automatic fallback to standard `.tgz` archives if zstd is unavailable or the endpoint requires legacy compatibility [scripts/install.sh:138-165]().

Sources: [scripts/install.sh:1-199]()

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/api/authentication.mdx](docs/api/authentication.mdx)
- [docs/api/introduction.mdx](docs/api/introduction.mdx)
- [docs/capabilities/decision.mdx](docs/capabilities/decision.mdx)
- [docs/cloud.mdx](docs/cloud.mdx)
- [docs/cloud/api.mdx](docs/cloud/api.mdx)
- [docs/cloud/faq.mdx](docs/cloud/faq.mdx)
- [docs/cloud/model-lifecycle.mdx](docs/cloud/model-lifecycle.mdx)
- [docs/cloud/models.mdx](docs/cloud/models.mdx)
- [docs/context-length.mdx](docs/context-length.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/faq.mdx](docs/faq.mdx)
- [docs/images/launch-icons/chatgpt.svg](docs/images/launch-icons/chatgpt.svg)
- [docs/images/launch-icons/claude.svg](docs/images/launch-icons/claude.svg)
- [docs/index.mdx](docs/index.mdx)
- [docs/integrations/claude-desktop.mdx](docs/integrations/claude-desktop.mdx)
- [docs/integrations/cline.mdx](docs/integrations/cline.mdx)
- [docs/integrations/index.mdx](docs/integrations/index.mdx)
- [docs/openapi.yaml](docs/openapi.yaml)
- [docs/quickstart.mdx](docs/quickstart.mdx)

</details>



## Purpose and Scope

This page describes the documentation site’s Mintlify configuration, API reference contract, MDX organization, and presentation patterns. It also identifies the limits of the available source material: the supplied files do not show the implementation or configuration of the `extract-examples` tooling, so its behavior cannot be documented here. [docs/docs.json:1-15](), [docs/openapi.yaml:1-13](), [docs/README.md:1-23]()

Sources: [docs/docs.json:1-15](), [docs/openapi.yaml:1-13](), [docs/README.md:1-23]()

---

## 1. Site Navigation and Configuration (`docs.json`)

`docs/docs.json` configures the site name, brand assets, Mintlify theme, colors, fonts, code-block styling, contextual copy option, navbar links, API playground display, and example language preference. Its `navigation.tabs` divides the site into Guide, Integrations, and API Reference tabs. The API Reference tab points Mintlify at `/openapi.yaml`; the visible navigation entries include API introduction, authentication, streaming, usage, errors, compatibility pages, and several endpoint pages. [docs/docs.json:1-60](), [docs/docs.json:112-135](), [docs/docs.json:167-255]()

Redirects are declared centrally in `docs/docs.json`. The visible rules map legacy file-extension URLs and older paths to canonical routes, including `/integrations/clawdbot` to `/integrations/openclaw` and `/api` to `/api/introduction`. [docs/docs.json:62-110]()

| Configuration area | Role |
|---|---|
| Branding and styling | Defines colors, favicon, logos, theme, backgrounds, fonts, and code-block styling. [docs/docs.json:1-33]() |
| Navbar and API display | Provides Sign in and Download links, a simple API playground display, and `curl` as the configured API example language. [docs/docs.json:34-60]() |
| Redirects | Maps legacy paths and extensions to destination routes. [docs/docs.json:62-110]() |
| Navigation | Groups pages into Guide, Integrations, and API Reference tabs; the API tab references `/openapi.yaml`. [docs/docs.json:112-135](), [docs/docs.json:167-255]() |

### Navigation and specification flow

The navigation configuration associates the API Reference tab with the OpenAPI document. Mintlify’s use of that document is configured by the `openapi` field; the supplied files do not show Mintlify’s internal parsing or rendering implementation. [docs/docs.json:243-255]()

**Diagram: Navigation configuration to API reference**

```mermaid
graph TD
    DocsJson["docs/docs.json"] -->|"Defines site appearance"| Mintlify["Mintlify site"]
    DocsJson -->|"Defines tabs and groups"| Guide["Guide navigation"]
    DocsJson -->|"Defines tabs and groups"| Integrations["Integrations navigation"]
    DocsJson -->|"Sets openapi to /openapi.yaml"| APIReference["API Reference tab"]
    APIReference -->|"References"| OpenAPI["docs/openapi.yaml"]
    DocsJson -->|"Defines source and destination paths"| Redirects["Redirect rules"]
```

Sources: [docs/docs.json:1-60](), [docs/docs.json:62-110](), [docs/docs.json:112-135](), [docs/docs.json:167-255]()

---

## 2. OpenAPI Specification (`openapi.yaml`)

`docs/openapi.yaml` declares an OpenAPI 3.1.0 document titled “Ollama API,” with version `0.1.0`, an Ollama server at `http://localhost:11434`, and top-level `security: []`. It defines a bearer HTTP security scheme named `bearerAuth`, a reusable path parameter named `DigestParam`, and shared request and response schemas. [docs/openapi.yaml:1-28]()

The visible schema definitions include `ModelOptions`, `GenerateRequest`, `GenerateResponse`, and `GenerateStreamEvent`. `GenerateRequest` requires `model` and describes fields such as `prompt`, `images`, `format`, `system`, `stream`, `think`, `raw`, `keep_alive`, `options`, and log-probability controls. The response schemas describe generated text and thinking, completion state, timing and token counts, and—on `GenerateResponse`—log-probability data. [docs/openapi.yaml:29-197]()

| Schema or component | Documented responsibility |
|---|---|
| `bearerAuth` | Describes HTTP bearer authentication with `API Key` as the bearer format. [docs/openapi.yaml:14-19]() |
| `DigestParam` | Defines a required path parameter for a SHA-256 digest identifier. [docs/openapi.yaml:20-27]() |
| `ModelOptions` | Describes generation options, including sampling and runtime settings. [docs/openapi.yaml:29-67]() |
| `GenerateRequest` | Describes the request body for generation and requires a model name. [docs/openapi.yaml:68-115]() |
| `GenerateResponse` | Describes a generation response, including output, completion metadata, timings, counts, and optional log probabilities. [docs/openapi.yaml:116-162]() |
| `GenerateStreamEvent` | Describes fields for a streamed generation event. [docs/openapi.yaml:163-197]() |

The OpenAPI document and navigation are linked by the `openapi: "/openapi.yaml"` configuration in the API Reference tab. The supplied excerpt shows the top-level components and early generation schemas, but not the remainder of the specification or the complete set of paths and schemas. [docs/docs.json:243-255](), [docs/openapi.yaml:1-197]()

**Diagram: OpenAPI document and documented entities**

```mermaid
graph TD
    DocsJson["docs/docs.json"] -->|"openapi: /openapi.yaml"| APIReference["API Reference tab"]
    APIReference -->|"References"| Spec["docs/openapi.yaml"]
    Spec -->|"Declares"| Server["http://localhost:11434"]
    Spec -->|"Defines"| BearerAuth["bearerAuth"]
    Spec -->|"Defines"| DigestParam["DigestParam"]
    Spec -->|"Defines"| GenerateRequest["GenerateRequest"]
    Spec -->|"Defines"| GenerateResponse["GenerateResponse"]
    Spec -->|"Defines"| GenerateStreamEvent["GenerateStreamEvent"]
```

Sources: [docs/docs.json:243-255](), [docs/openapi.yaml:1-28](), [docs/openapi.yaml:68-197]()

---

## 3. MDX Page Organization and Content Architecture

Documentation content is organized as Markdown and MDX under `docs/`. The root README groups documentation into Getting Started, Reference, and Resources and points to content such as `quickstart`, `import`, `api`, `modelfile`, `troubleshooting`, and the development guide. The Mintlify navigation separately groups visible pages into Guide, Integrations, and API Reference tabs. [docs/README.md:1-23](), [docs/docs.json:112-135](), [docs/docs.json:167-255]()

Representative MDX pages show how frontmatter and Mintlify components are used:

- `docs/quickstart.mdx` uses page frontmatter and components including `<Tabs>`, `<Tab>`, `<CodeGroup>`, and `<Note>` to organize platform or API alternatives. [docs/quickstart.mdx:1-5](), [docs/quickstart.mdx:30-60](), [docs/quickstart.mdx:82-92](), [docs/quickstart.mdx:191-197]()
- `docs/integrations/index.mdx` uses `<CardGroup>` and `<Card>` to present integration entry points. [docs/integrations/index.mdx:1-23](), [docs/integrations/index.mdx:25-59]()
- `docs/capabilities/decision.mdx` documents System One examples and request formats in a capability page. [docs/capabilities/decision.mdx:1-6](), [docs/capabilities/decision.mdx:71-110]()
- `docs/api/introduction.mdx` explains base URLs, authentication differences between cloud and local requests, and API library entry points. [docs/api/introduction.mdx:1-25](), [docs/api/introduction.mdx:44-57]()

The root README contains external links for several documentation pages, while the navigation configuration supplies Mintlify’s page grouping and route organization. [docs/README.md:3-23](), [docs/docs.json:112-135](), [docs/docs.json:167-255]()

| Content area | Representative files and role |
|---|---|
| Quickstart and guides | `docs/quickstart.mdx` presents setup, integrations, and cloud or local API requests. [docs/quickstart.mdx:1-5](), [docs/quickstart.mdx:70-100]() |
| Cloud | `docs/cloud.mdx` introduces cloud models and routes readers to API keys, models, usage, and FAQ content. [docs/cloud.mdx:1-30]() |
| Capabilities | `docs/capabilities/decision.mdx` describes decision-model usage and API examples. [docs/capabilities/decision.mdx:1-6](), [docs/capabilities/decision.mdx:71-110]() |
| Integrations | `docs/integrations/index.mdx` groups integration pages with cards. [docs/integrations/index.mdx:5-23](), [docs/integrations/index.mdx:25-59]() |
| API guidance | `docs/api/introduction.mdx` distinguishes Ollama, OpenAI-compatible, and Anthropic base URLs. [docs/api/introduction.mdx:13-25]() |

### Styling and component conventions

Global styling is configured in `docs/docs.json`: the site uses the `maple` theme, system UI fonts for headings and body text, and system code-block styling. The same file defines light and dark background colors and the primary, light, and dark brand colors. [docs/docs.json:4-8](), [docs/docs.json:15-33]()

In MDX, components provide layout and presentation structure. The integration index uses cards to link readers to integration pages; the quickstart uses tabs and code groups to distinguish request variants; and the context-length page uses a note to call out defaults. [docs/integrations/index.mdx:11-23](), [docs/quickstart.mdx:30-60](), [docs/quickstart.mdx:82-92](), [docs/context-length.mdx:7-14]()

Sources: [docs/docs.json:4-33](), [docs/integrations/index.mdx:11-23](), [docs/quickstart.mdx:30-60](), [docs/quickstart.mdx:82-92](), [docs/context-length.mdx:7-14]()

---

## 4. Documentation to Code Entity Mapping

The supplied documentation sources connect reader-facing names to API and CLI concepts. For example, the quickstart documents `ollama launch` commands, and the API documentation identifies `/api/chat`, `/v1/chat/completions`, and `/v1/responses` request routes. The available file contents do not include the corresponding command implementation or server route definitions, so those implementation entities cannot be identified reliably from this source set. [docs/quickstart.mdx:26-68](), [docs/quickstart.mdx:96-188](), [docs/api/introduction.mdx:13-25]()

**Diagram: Natural-language documentation concepts to named API entities**

```mermaid
graph LR
    Quickstart["docs/quickstart.mdx"] -->|"Explains local chat request"| APIChat["/api/chat"]
    Quickstart -->|"Explains compatible chat request"| ChatCompletions["/v1/chat/completions"]
    Quickstart -->|"Explains stateless response request"| Responses["/v1/responses"]
    APIIntroduction["docs/api/introduction.mdx"] -->|"Names Ollama API base path"| APIBase["/api"]
    APIIntroduction -->|"Names OpenAI compatibility base path"| V1Base["/v1"]
    APIChat -->|"Request contract documented in"| OpenAPI["docs/openapi.yaml"]
    OpenAPI -->|"Defines generation schema"| GenerateRequest["GenerateRequest"]
```

Sources: [docs/quickstart.mdx:96-188](), [docs/api/introduction.mdx:13-25](), [docs/openapi.yaml:68-115]()

**Diagram: Natural-language integration guidance to named CLI entity**

```mermaid
graph LR
    Quickstart["docs/quickstart.mdx"] -->|"Tells users to launch an agent"| OllamaLaunch["ollama launch"]
    OllamaLaunch -->|"Selects documented integration"| Claude["claude"]
    OllamaLaunch -->|"Selects documented integration"| Codex["codex"]
    OllamaLaunch -->|"Selects documented integration"| OpenCode["opencode"]
    IntegrationIndex["docs/integrations/index.mdx"] -->|"Also instructs users to run"| OllamaLaunch
    IntegrationIndex -->|"Names assistant options"| OpenClaw["OpenClaw"]
    IntegrationIndex -->|"Names assistant options"| Hermes["Hermes Agent"]
```

Sources: [docs/quickstart.mdx:26-68](), [docs/integrations/index.mdx:7-10](), [docs/integrations/index.mdx:39-51]()

---

## 5. Example Extraction Tooling

The stated scope for this page includes `extract-examples` tooling, but the supplied files do not include its source, configuration, invocation, or output. Consequently, its implementation, data flow, and relationship to MDX examples cannot be established from the available evidence. The site configuration does set `curl` as the API example language, but that is a Mintlify configuration value and does not establish how any extraction tool works. [docs/docs.json:52-60]()

Sources: [docs/docs.json:52-60]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MLX_C_VERSION](MLX_C_VERSION)
- [MLX_VERSION](MLX_VERSION)
- [api/client.go](api/client.go)
- [api/client_test.go](api/client_test.go)
- [api/types.go](api/types.go)
- [cmd/cmd.go](cmd/cmd.go)
- [cmd/cmd_test.go](cmd/cmd_test.go)
- [cmd/interactive.go](cmd/interactive.go)
- [cmd/interactive_test.go](cmd/interactive_test.go)
- [create/mlxthread.go](create/mlxthread.go)
- [create/qwen35_decision.go](create/qwen35_decision.go)
- [docs/api.md](docs/api.md)
- [envconfig/config.go](envconfig/config.go)
- [envconfig/config_test.go](envconfig/config_test.go)
- [llm/server.go](llm/server.go)
- [manifest/manifest.go](manifest/manifest.go)
- [manifest/manifest_test.go](manifest/manifest_test.go)
- [manifest/paths.go](manifest/paths.go)
- [mlx/compat/mlx-c/0002-cuda-get-arch-list.patch](mlx/compat/mlx-c/0002-cuda-get-arch-list.patch)
- [mlx/cuda.go](mlx/cuda.go)
- [mlx/cuda_test.go](mlx/cuda_test.go)
- [mlx/generated.c](mlx/generated.c)
- [mlx/generated.h](mlx/generated.h)
- [mlx/include/mlx/c/cuda.h](mlx/include/mlx/c/cuda.h)
- [mlx/include/mlx/c/distributed_group.h](mlx/include/mlx/c/distributed_group.h)
- [mlx/mlx.go](mlx/mlx.go)
- [mlx/stream.go](mlx/stream.go)
- [mlxrunner/cache/cache.go](mlxrunner/cache/cache.go)
- [mlxrunner/score.go](mlxrunner/score.go)
- [mlxrunner/score_hidden_test.go](mlxrunner/score_hidden_test.go)
- [mlxrunner/score_test.go](mlxrunner/score_test.go)
- [server/capabilities_test.go](server/capabilities_test.go)
- [server/gguf_metadata.go](server/gguf_metadata.go)
- [server/images.go](server/images.go)
- [server/images_test.go](server/images_test.go)
- [server/model_list.go](server/model_list.go)
- [server/routes.go](server/routes.go)
- [server/routes_generate_test.go](server/routes_generate_test.go)
- [server/routes_test.go](server/routes_test.go)
- [server/sched.go](server/sched.go)
- [server/sched_test.go](server/sched_test.go)
- [types/model/config.go](types/model/config.go)

</details>



## Purpose and Scope

This page provides definitions for codebase-specific terms, technical jargon, abbreviations, and domain concepts used throughout the Ollama project at [https://github.com/ollama/ollama](https://github.com/ollama/ollama). It serves as a reference for onboarding engineers navigating the codebase, linking natural language concepts directly to their corresponding code entities, classes, functions, and file paths.

---

## Core System Concepts

### Runner
The execution engine responsible for loading a model and performing inference. Ollama supports multiple runner implementations, including `llamaServerRunner` for GGML/llama.cpp models and native MLX runners on Apple Silicon.
*   **Code Pointer:** `llm/server.go` [llm/server.go:59-78](), `server/images.go` [server/images.go:84-84]()

### Scheduler
The central controller (`Scheduler`) managing the runner lifecycle, model loading, memory placement, OOM retries, request queuing, and session tracking via reference counts.
*   **Code Pointer:** `server/sched.go` [server/sched.go:60-81]()

### LlmRequest
The internal request structure (`LlmRequest`) representing a pending or active inference task handled by the scheduler queue.
*   **Code Pointer:** `server/sched.go` [server/sched.go:32-58]()

### Manifest
A JSON descriptor defining a model's configuration layers, format, and references to its constituent content-addressable storage blobs.
*   **Code Pointer:** `server/images.go` [server/images.go:66-100]()

### Blob
A content-addressable file identified by its SHA256 digest (`sha256-...`) storing model weights, configuration JSON, or template data within the local storage layer (`envconfig.Models()`).
*   **Code Pointer:** `envconfig/config.go` [envconfig/config.go:111-124]()

### Modelfile
A declarative configuration file processed by the parser to build model layers, configure system prompts, templates, and generation defaults.
*   **Code Pointer:** `cmd/cmd.go` [cmd/cmd.go:212-220]()

Sources: `llm/server.go:59-78]`, `server/sched.go:32-81]`, `server/images.go:66-100]`, `envconfig/config.go:111-124]`, `cmd/cmd.go:212-220]`

---

## Model Formats and Storage

### GGUF (GPT-Generated Unified Format)
The primary binary file format used by llama.cpp and Ollama backends for storing model weights and extensible key-value metadata.
*   **Code Pointer:** `server/images.go` [server/images.go:105-107]()

### GGML
The underlying tensor format and historical execution framework superseded by llama.cpp integration, still referenced in configuration flags and legacy types.
*   **Code Pointer:** `llm/server.go` [llm/server.go:89-94]()

### Quantization
The process of reducing tensor weight precision (e.g., Q4_0, Q8_K, FP8) to minimize memory footprint and accelerate inference bandwidth, managed via generation options (`api.Options`).
*   **Code Pointer:** `server/routes.go` [server/routes.go:135-143]()

### Per-Tensor Blob
A storage layout where individual tensors are stored as separate content-addressable blobs rather than a monolithic file, frequently utilized by MLX model imports.
*   **Code Pointer:** `server/images.go` [server/images.go:70-74]()

### Sparse File
A file type that allocates disk space only for written blocks, used by the download manager to stage large model weight blobs before final verification.
*   **Code Pointer:** `server/images.go` [server/images.go:40-43]()

### Compat Migration
A background conversion subsystem (`compatmigrate`) that transforms legacy Ollama-format manifests into modern llama.cpp-compatible manifest lists on disk.
*   **Code Pointer:** `server/sched_test.go` [server/sched_test.go:30-32]()

Sources: `server/images.go:40-43]`, `server/images.go:70-74]`, `server/images.go:105-107]`, `llm/server.go:89-94]`, `server/routes.go:135-143]`, `server/sched_test.go:30-32]`

---

## Inference and Execution Engine

### MLX
Apple's machine learning array framework for Apple Silicon. Ollama's `mlx` package and runner execute MLX models natively using Go bindings and generated C APIs.
*   **Code Pointer:** `server/images.go` [server/images.go:28-35](), `server/images.go` [server/images.go:101-103]()

### Sampler
The execution component responsible for processing logits and selecting the next token based on sampling options (temperature, top_k, top_p) defined in generation requests.
*   **Code Pointer:** `api/types.go` [api/types.go:105-108]()

### Tokenizer
The subsystem handling text-to-token encoding (`Tokenize`) and token-to-text decoding (`Detokenize`) using underlying vocabulary configurations.
*   **Code Pointer:** `llm/server.go` [llm/server.go:67-69]()

### BPE (Byte Pair Encoding)
A subword tokenization algorithm used by modern language models to build vocabularies.
*   **Code Pointer:** `cmd/cmd.go` [cmd/cmd.go:52-52]()

### Context Length
The maximum sequence length (in tokens) supported by a model's attention window, configured via metadata or `NumCtx` parameters.
*   **Code Pointer:** `api/types.go` [api/types.go:109-109]`, `llm/server.go` [llm/server.go:77-77]()

### KV Cache (Key-Value Cache)
A memory structure holding precomputed attention keys and values across generation steps to avoid redundant calculations, adjustable via `envconfig.KvCacheType()`.
*   **Code Pointer:** `llm/server.go` [llm/server.go:117-118](), `envconfig/config.go` [envconfig/config.go:221-222]()

### SWA (Sliding Window Attention)
An attention mechanism that restricts attention span to a fixed local window size, improving performance on long sequences.
*   **Code Pointer:** `server/sched.go` [server/sched.go:28-30]()

### Prefix Cache
A caching optimization that stores common prompt prefix states to accelerate subsequent requests sharing the same context.
*   **Code Pointer:** `server/sched.go` [server/sched.go:170-178]()

### Speculative Decoding
An inference acceleration technique where a smaller draft model predicts multiple tokens that are verified in parallel by the target model via `DraftPath`.
*   **Code Pointer:** `server/routes.go` [server/routes.go:168-170](), `server/images.go` [server/images.go:72-73]()

### MTP (Multi-Token Prediction)
An architecture feature where the model predicts multiple future tokens concurrently during a single forward pass via `EnableMTP`.
*   **Code Pointer:** `llm/server.go` [llm/server.go:83-83]()

### xgrammar / Grammar Engine
A structured-output subsystem that applies grammar masks directly to logits to enforce syntactically valid JSON or custom formats via request parameters.
*   **Code Pointer:** `api/types.go` [api/types.go:95-96]()

Sources: `server/images.go:28-35]`, `server/images.go:72-73]`, `server/images.go:101-103]`, `api/types.go:95-96]`, `api/types.go:105-109]`, `llm/server.go:67-69]`, `llm/server.go:77-77]`, `llm/server.go:83-83]`, `llm/server.go:117-118]`, `envconfig/config.go:221-222]`, `cmd/cmd.go:52-52]`, `server/routes.go:168-170]`, `server/sched.go:28-30]`, `server/sched.go:170-178]`

---

## Advanced Features and Domain Concepts

### Thinking (Reasoning)
Support for models that produce internal chain-of-thought reasoning tokens before generating final responses, parsed into distinct fields via `thinkingparser`.
*   **Code Pointer:** `api/types.go` [api/types.go:110-116](), `server/routes.go` [server/routes.go:50-51]()

### Cloud Model
Models carrying the `:cloud` suffix that route inference and requests through `ollama.com` via the cloud proxy.
*   **Code Pointer:** `server/routes.go` [server/routes.go:41-41](), `envconfig/config.go` [envconfig/config.go:166-175]()

### LoRA Adapter
Low-Rank Adaptation parameter files that modify base model behavior without altering core weight layers (`AdapterPaths`).
*   **Code Pointer:** `server/images.go` [server/images.go:78-78]()

### Registry Challenge
The HTTP authentication handshake using `WWW-Authenticate` headers and signed tokens when interacting with remote model registries.
*   **Code Pointer:** `api/client.go` [api/client.go:88-94]()

### Harmony Parser
A specialized parser handling template formats with specific boundary tags (e.g., `<|start|>` and `<|end|>`) used for specialized model families.
*   **Code Pointer:** `server/routes.go` [server/routes.go:80-90]()

### System One / Decision API
Decision-making subsystems and scoring packages used for routing, classification, and scoring plumbing via `/v1/systemone`.
*   **Code Pointer:** `server/routes.go` [server/routes.go:36-36](), `server/routes_test.go` [server/routes_test.go:88-88]()

### Renderer / Parser / Template
Subsystems responsible for formatting prompt inputs, rendering chat templates, multimodal elements, and parsing generation outputs.
*   **Code Pointer:** `server/routes.go` [server/routes.go:47-49](), `server/images.go` [server/images.go:89-89]()

Sources: `server/routes.go:36-90]`, `server/images.go:78-89]`, `api/client.go:88-94]`, `envconfig/config.go:166-175]`, `server/routes_test.go:88-88]`

---

## Architecture Data Flow

### Inference Request Pipeline
This diagram bridges natural language inference concepts to internal scheduler and backend code entities.

Title: "Inference Request Pipeline"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PROMPT["UserPromptAndMessages"]
        OPTIONS["GenerationOptionsAndKeepAlive"]
    end

    subgraph "CodeEntitySpace"
        SCHED["server.Scheduler"]
        RUNREF["server.runnerRef"]
        LLMREQ["llm.LlamaServer"]
        MLXRUN["mlxrunner.Runner"]
    end

    PROMPT --> SCHED
    OPTIONS --> SCHED
    SCHED -->|"GetRunner()"| RUNREF
    RUNREF -->|"Load / Reuse"| LLMREQ
    RUNREF -->|"Load / Reuse"| MLXRUN
```
Sources: `server/sched.go:60-81]`, `llm/server.go:59-78]`

### Model Storage and Retrieval Architecture
This diagram maps model pull operations and layer storage from abstract definitions to filesystem and manifest code entities.

Title: "Model Storage and Retrieval Architecture"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        MODELNAME["ModelReferenceString"]
        REMOTE["RemoteRegistryAPI"]
    end

    subgraph "CodeEntitySpace"
        MANIFEST["model.ConfigV2"]
        BLOBMGR["api.Client"]
        GGUFLOAD["llm.LoadModel"]
    end

    subgraph "FilesystemSpace"
        SPARSEFILE["envconfig.Models"]
        LOCALSTORE["server.Model"]
    end

    MODELNAME --> MANIFEST
    REMOTE --> BLOBMGR
    BLOBMGR --> SPARSEFILE
    SPARSEFILE --> LOCALSTORE
    LOCALSTORE --> GGUFLOAD
```
Sources: `server/images.go:66-100]`, `api/client.go:36-41]`, `llm/server.go:100-103]`, `envconfig/config.go:111-124]`