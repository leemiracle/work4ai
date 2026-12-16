<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.cpp · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [examples/test-cmake/CMakeLists.txt](examples/test-cmake/CMakeLists.txt)
- [src/llama.cpp](src/llama.cpp)

</details>



This document introduces `llama.cpp` as a C/C++ inference project for large language models (LLMs) and vision-language models (VLMs), and summarizes its goals, supported model families, runtime components, and hardware support. It is an orientation page; detailed topics are covered in [[3. Core Library Architecture]], [[5. GPU and Accelerator Backends]], [[6. User Tools and Interfaces]], and [[9. Development and Contributing]]. [README.md:60-74]()

**Scope:** This page describes the project at a high level. The supplied source excerpts establish the project’s stated capabilities and build configuration, but do not provide enough implementation detail to document every model architecture or inference function. [README.md:60-119]()

Sources: [README.md:60-119]()

---

## What is llama.cpp?

`llama.cpp` aims to enable LLM and VLM inference with minimal setup and high performance across a wide range of hardware, locally and in the cloud. The project is built on the `ggml` library and provides a C/C++ implementation. [README.md:60-74]()

### Purpose and Goals

The README identifies these capabilities and design goals:

| Area | Project capability |
|---|---|
| Implementation | Plain C/C++ implementation without dependencies. [README.md:65]() |
| CPU acceleration | Apple silicon support via ARM NEON, Accelerate, and Metal; x86 support for AVX, AVX2, AVX512, and AMX; and RISC-V support for RVV, ZVFH, ZFH, ZICBOP, and ZIHINTPAUSE. [README.md:66-68]() |
| Quantization | Integer quantization formats from 1.5-bit through 8-bit, intended to reduce memory use and improve inference speed. [README.md:69]() |
| GPU and accelerator support | Custom CUDA kernels, support for AMD GPUs through HIP, Moore Threads GPUs through MUSA, and Vulkan and SYCL backends. [README.md:70-71]() |
| Hybrid execution | CPU+GPU inference can partially accelerate models whose size exceeds available VRAM. [README.md:72]() |

The build configuration exposes options for building the library, tools, examples, server, unified application, and tests. It also configures platform-dependent defaults, including shared-library behavior and whether tools are installed by default. [CMakeLists.txt:43-49](), [CMakeLists.txt:71-79](), [CMakeLists.txt:98-110](), [CMakeLists.txt:128-146]()

### Supported Model Architectures

The supplied README excerpt describes support for LLM and VLM inference but does not enumerate model architectures. For that reason, this overview does not list specific architecture names or claim a model count. The project’s model and conversion documentation is linked from the README. [README.md:60-63](), [README.md:117-118]()

Sources: [README.md:60-74](), [README.md:117-118]()

---

## Design Philosophy

The project combines a C/C++ inference implementation with the `ggml` tensor library and configurable build options for its library and applications. At runtime, `llama_backend_init` initializes GGML timing and floating-point support, then loads backend registrations if none are already registered. [README.md:65](), [README.md:74](), [src/llama.cpp:122-135]()

| Principle | Evidence in the supplied code |
|---|---|
| Portable implementation | The README describes a plain C/C++ implementation without dependencies. [README.md:65]() |
| Backend-aware execution | `llama_backend_init` calls `ggml_backend_load_all` when the backend registry is empty. [src/llama.cpp:122-135]() |
| Configurable loading | The implementation maps load-mode names such as `auto`, `mmap`, `mlock`, and `dio` to `llama_load_mode` values. [src/llama.cpp:50-75]() |
| Configurable build | CMake options control whether common utilities, tests, tools, examples, the server, and the unified app are built. [CMakeLists.txt:128-146]() |

Sources: [README.md:65-74](), [src/llama.cpp:50-75](), [src/llama.cpp:122-135](), [CMakeLists.txt:128-146]()

---

## System Architecture Overview

The diagrams below connect user-facing concepts to code entities visible in the supplied files. They show only relationships supported by those excerpts; they do not assert unshown call paths between applications and library functions. [README.md:37-45](), [README.md:98-118](), [src/llama.cpp:1-17](), [src/llama.cpp:122-135]()

### System Component to Code Entity Mapping

```mermaid
graph TB
    subgraph UserFacing["User-facing entry points"]
        CLI["llama cli"]
        Serve["llama serve"]
        Docs["README.md documentation links"]
    end

    subgraph Build["CMake build options"]
        Tools["LLAMA_BUILD_TOOLS"]
        Server["LLAMA_BUILD_SERVER"]
        App["LLAMA_BUILD_APP"]
        Tests["LLAMA_BUILD_TESTS"]
    end

    subgraph Library["Library implementation"]
        LlamaCpp["src/llama.cpp"]
        BackendInit["llama_backend_init"]
        ModelDevices["llama_prepare_model_devices"]
    end

    subgraph GGML["GGML backend interfaces"]
        RegCount["ggml_backend_reg_count"]
        LoadAll["ggml_backend_load_all"]
        DeviceLookup["ggml_backend_dev_by_type"]
    end

    CLI --> Tools
    Serve --> Server
    Tools --> LlamaCpp
    Server --> LlamaCpp
    App --> LlamaCpp
    Tests --> Build
    LlamaCpp --> BackendInit
    LlamaCpp --> ModelDevices
    BackendInit --> RegCount
    BackendInit --> LoadAll
    ModelDevices --> DeviceLookup
    Docs --> CLI
    Docs --> Serve
```

Sources: [README.md:37-45](), [README.md:98-118](), [CMakeLists.txt:128-146](), [src/llama.cpp:1-17](), [src/llama.cpp:102-135](), [src/llama.cpp:157-185]()

---

## Major Components

### Inference Orchestration (`libllama`)

`src/llama.cpp` includes the public `llama.h` interface and implementation headers for chat, context, memory mapping, vocabulary, model loading, model saving, and model representation. The supplied excerpt also defines backend initialization and device-preparation helpers. [src/llama.cpp:1-17]()

`llama_backend_init` initializes GGML timing, creates and frees a temporary GGML context to initialize F16 tables, and loads backend registrations if the registry is empty. `llama_backend_free` releases GGML quantization resources. [src/llama.cpp:122-135](), [src/llama.cpp:149-151]()

The excerpt shows `llama_prepare_model_devices` constructing a device list from explicit parameters or discovering devices for default selection. In tensor split mode, it creates a GGML meta device from the selected devices; the shown logic rejects an empty device list. [src/llama.cpp:157-185](), [src/llama.cpp:193-207]()

### GGML Backend System

The implementation queries the GGML backend registry and devices through functions such as `ggml_backend_reg_count`, `ggml_backend_load_all`, and `ggml_backend_dev_by_type`. `llama_supports_gpu_offload` checks for GPU or integrated-GPU devices, or RPC support; `llama_supports_rpc` checks for an RPC backend registration. [src/llama.cpp:102-116]()

The README lists BLAS, BLIS, CANN, CUDA, HIP, Hexagon, IBM zDNN, MUSA, Metal, OpenCL, OpenVINO, RPC, SYCL, VirtGPU, Vulkan, WebGPU, and ZenDNN among supported backends. [README.md:76-96]()

Sources: [src/llama.cpp:1-17](), [src/llama.cpp:102-116](), [src/llama.cpp:122-151](), [src/llama.cpp:157-207](), [README.md:76-96]()

---

## Inference Data Flow

The supplied excerpts show backend initialization and device discovery, but do not include the model-loading, context-creation, decode, or sampling call sites needed to document a complete token-generation sequence. The diagram therefore limits itself to the directly evidenced backend initialization and device-selection flow. [src/llama.cpp:102-135](), [src/llama.cpp:157-207]()

### Backend Initialization and Device Selection

```mermaid
sequenceDiagram
    participant Caller as "Application or library caller"
    participant Init as "llama_backend_init"
    participant Registry as "ggml_backend_reg_count"
    participant Loader as "ggml_backend_load_all"
    participant Devices as "llama_prepare_model_devices"
    participant Lookup as "ggml_backend_dev_by_type"

    Caller->>Init: "initialize backend"
    Init->>Registry: "check registered backends"
    alt "registry is empty"
        Init->>Loader: "load all backends"
    end
    Caller->>Devices: "prepare model devices"
    Devices->>Lookup: "discover devices when defaults are used"
    Lookup-->>Devices: "available backend device"
```

Sources: [src/llama.cpp:102-116](), [src/llama.cpp:122-135](), [src/llama.cpp:157-207]()

---

## Build System & Tooling

The root `CMakeLists.txt` declares a C and C++ project, configures version information, and appends the repository’s `cmake/` directory to the module search path. It defines options for building common utilities, tests, tools, examples, the server, and the unified application. [CMakeLists.txt:1-9](), [CMakeLists.txt:37-49](), [CMakeLists.txt:128-146]()

The README shows the unified `llama` command with `cli` and `serve` subcommands: one example runs a model from Hugging Face, and another starts an API server. It also links to documentation for the CLI, completion tool, server, grammars, build process, Docker, models, and release process. [README.md:37-45](), [README.md:98-118]()

### Configuration & Parameters

CMake configuration includes options for standalone builds, tool and test builds, subprocess support, OpenSSL, and LLGuidance. The defaults for some options depend on platform or whether the project is built standalone. [CMakeLists.txt:43-49](), [CMakeLists.txt:98-110](), [CMakeLists.txt:128-147]()

Sources: [CMakeLists.txt:1-9](), [CMakeLists.txt:37-49](), [CMakeLists.txt:98-110](), [CMakeLists.txt:128-147](), [README.md:37-45](), [README.md:98-118]()

---

