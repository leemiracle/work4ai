# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [examples/test-cmake/CMakeLists.txt](examples/test-cmake/CMakeLists.txt)

</details>



This page serves as the entry point for new users of `llama.cpp`, providing a high-level introduction to installing and building the library, running your first inference, and configuring execution parameters. It orients users to the ecosystem without exposing deep internal implementation details, linking directly to comprehensive child pages for each sub-topic.

For detailed build instructions across platforms and hardware backends, see [Installation and Building](#2.1). For command-line usage, HTTP servers, and examples, see [Basic Usage and Examples](#2.2). For tuning parameters, environment variables, and presets, see [Configuration and Parameters](#2.3).

Sources: [README.md:20-37](), [README.md:98-119]()

---

## What llama.cpp Provides

`llama.cpp` is a high-performance C/C++ library designed for efficient inference of large language models (LLMs) and vision-language models (VLMs) with minimal dependencies across diverse local and cloud hardware [README.md:60-65](). 

Key system capabilities include:
- **CPU Optimizations**: SIMD acceleration supporting AVX, AVX2, AVX512, and AMX on x86 architectures, ARM NEON on Apple Silicon, and vector extensions (RVV) on RISC-V [README.md:66-68]().
- **Hardware Acceleration Backends**: Native support for CUDA (NVIDIA), Metal (Apple Silicon), Vulkan (cross-platform), HIP (AMD), SYCL (Intel), and other specialized accelerators [README.md:70-71]().
- **Quantization Formats**: Integer quantization ranging from 1.5-bit to 8-bit to drastically reduce memory usage and accelerate token throughput [README.md:69]().
- **Hybrid Execution**: CPU+GPU split execution allowing models exceeding total VRAM capacity to run locally [README.md:72]().
- **HTTP API Server**: An OpenAI-compatible REST server featuring streaming, batching, and an embedded Web UI [README.md:43-44](), [CMakeLists.txt:135-138]().

Sources: [README.md:60-74](), [CMakeLists.txt:135-138]()

---

## System Overview: Connecting Natural Language Concepts to Code Entities

The following diagram illustrates how user-facing interfaces and binaries map directly to core codebase components and execution targets within `llama.cpp`:

```mermaid
---
title: "System Overview: Connecting Natural Language Concepts to Code Entities"
---
flowchart TD
    user[""User/Client""]
    cli[""llama-cli (tools/cli/cli.cpp)""]
    server[""llama-server (tools/server/server.cpp)""]
    libllama[""libllama (src/llama.cpp)""]
    backendreg[""Backend Registry (ggml/src/ggml-backend-reg.cpp)""]
    ggml[""GGML Tensor Core (ggml/src/)""]
    gguf[""GGUF Model Loader (gguf files)""]

    user -->|""Command Line""| cli
    user -->|""HTTP API / Web UI""| server
    cli -->|""Calls API""| libllama
    server -->|""Calls API""| libllama
    libllama -->|""Parses Model""| gguf
    libllama -->|""Dispatches Ops""| backendreg
    backendreg -->|""Initializes Devices""| ggml
    ggml -->|""Executes Graph""| backendreg
```

Sources: [README.md:20-45](), [CMakeLists.txt:135-138]()

---

## Installation and Building

Building `llama.cpp` from source is managed via **CMake**, targeting standard release configurations and generating binaries in `build/bin` [CMakeLists.txt:30-41](), [CMakeLists.txt:1-50](). A standard CPU build can be executed with:

```bash
cmake -B build
cmake --build build --config Release
```

For advanced configurations—such as enabling GPU backends (CUDA, Metal, Vulkan), cross-compiling using toolchain files in `cmake/`, or utilizing pre-built packages and the Nix flake—see [Installation and Building](#2.1).

Sources: [CMakeLists.txt:1-50]()

---

## Basic Usage and Examples

Once built or installed, users can interact with models using various command-line tools and servers [README.md:40-45](). For example, downloading and running a model directly from Hugging Face can be accomplished via:

```bash
# Run interactive CLI session
llama-cli -hf ggml-org/Qwen3.5-0.8B-GGUF

# Launch OpenAI-compatible HTTP server
llama-server -hf ggml-org/Qwen3.5-0.8B-GGUF
```

The codebase contains numerous examples ranging from simple CMake targets to diffusion command-line utilities [examples/test-cmake/CMakeLists.txt:1-22](). For detailed instructions on running these tools, see [Basic Usage and Examples](#2.2).

Sources: [README.md:40-45](), [examples/test-cmake/CMakeLists.txt:1-22]()

---

## Request Lifecycle and Inference Flow

```mermaid
---
title: "Request Lifecycle and Inference Flow"
---
sequenceDiagram
    participant Client as ""User / HTTP Client""
    participant Tool as ""llama-cli / llama-server""
    participant Context as ""llama_context""
    participant Batch as ""llama_batch""
    participant Backend as ""ggml_backend_t""

    Client->>Tool: ""Send prompt or HTTP request""
    Tool->>Context: ""Tokenize input text (llama_tokenize)""
    Tool->>Batch: ""Assemble token batches (llama_batch)""
    Tool->>Context: ""Execute inference (llama_decode)""
    Context->>Backend: ""Compute tensor graph (ggml_graph_compute)""
    Backend-->>Context: ""Return logits and states""
    Context-->>Tool: ""Sample next token (llama_sampler_sample)""
    Tool-->>Client: ""Stream or return generated text""
```

Sources: [CMakeLists.txt:135-138]()

---

## Configuration and Parameters

Runtime execution is configurable via command-line flags (e.g., `--ctx-size`, `--n-gpu-layers`, `--threads`), environment variables, and initialization settings [CMakeLists.txt:1-50](). These parameters control thread allocation, GPU offloading layers, batch processing limits, and sampling behaviors.

For a comprehensive breakdown of parameters, environment variables, and configuration files, see [Configuration and Parameters](#2.3).

Sources: [CMakeLists.txt:1-50]()

---

## Next Steps and Resources

| Topic | Child Page Link |
|---|---|
| Build options, platform guides, cross-compilation | [Installation and Building](#2.1) |
| Running `llama-cli`, `llama-server`, and example tools | [Basic Usage and Examples](#2.2) |
| Tuning parameters, environment variables, and INI presets | [Configuration and Parameters](#2.3) |
| Core C API definitions and function signatures | [libllama Public API](#3.1) |

Sources: [README.md:98-119]()

---

# Page: Installation and Building

# Installation and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [examples/test-cmake/CMakeLists.txt](examples/test-cmake/CMakeLists.txt)
- [ggml/CMakeLists.txt](ggml/CMakeLists.txt)
- [ggml/cmake/common.cmake](ggml/cmake/common.cmake)
- [ggml/src/ggml-cuda/CMakeLists.txt](ggml/src/ggml-cuda/CMakeLists.txt)
- [ggml/src/ggml-cuda/convert.cu](ggml/src/ggml-cuda/convert.cu)
- [ggml/src/ggml-cuda/convert.cuh](ggml/src/ggml-cuda/convert.cuh)
- [ggml/src/ggml-cuda/cpy.cu](ggml/src/ggml-cuda/cpy.cu)
- [ggml/src/ggml-cuda/fattn-common.cuh](ggml/src/ggml-cuda/fattn-common.cuh)
- [ggml/src/ggml-cuda/fattn-vec.cuh](ggml/src/ggml-cuda/fattn-vec.cuh)
- [ggml/src/ggml-cuda/fp8.cu](ggml/src/ggml-cuda/fp8.cu)

</details>



## Purpose and Scope

This wiki page provides full technical documentation for building `llama.cpp` from source across various target platforms and hardware backends `[docs/build.md:1-140]`. It details the CMake configuration system, hardware acceleration options (`ggml-cuda`, `ggml-metal`, `ggml-vulkan`, `ggml-sycl`, `ggml-hip`, BLAS), cross-compilation toolchains in `cmake/`, pre-built package integrations, and the Nix flake packaging pipeline `[.devops/nix/package.nix:1-232]`, `[ggml/CMakeLists.txt:1-182]`.

---

## 1. Core Build Architecture and CMake Integration

The primary build system for `llama.cpp` is **CMake**, which coordinates configuration and compilation across supported host platforms and compute backends `[ggml/CMakeLists.txt:1-3]`, `[CMakeLists.txt:1-3]`. The project is structured around the modular tensor substrate `ggml` (which handles core operations, memory allocators, and backend registries) and `libllama` (which provides model loading, context lifecycle management, and inference routines) `[docs/build.md:1-6]`, `[ggml/CMakeLists.txt:51-52]`.

### Build Architecture

```mermaid
graph TD
    Root["CMakeLists.txt"] --> GGmlSub["ggml/ subdirectory"]
    GGmlSub --> LibGGml["libggml"]
    GGmlSub --> Backends["Backend Registry"]
    Root --> LibLlama["libllama"]
    LibLlama --> LibGGml
    Backends --> RegDev["ggml_backend_registry"]
```
*Figure 1: CMake build flow and library hierarchy connecting root configuration to `libggml`, `libllama`, and the backend registry.*

Sources: `[ggml/CMakeLists.txt:1-52]`, `[CMakeLists.txt:1-49]`, `[ggml/src/ggml-backend-reg.cpp:115-174]`, `[docs/build.md:1-6]`

---

## 2. Prerequisites and Host Platform Requirements

| Component | Minimum Version | Role |
| --- | --- | --- |
| **CMake** | 3.14 | Build system configuration and generation `[ggml/CMakeLists.txt:1-3]` |
| **C++ Compiler** | C++17 support | Compiling `libllama` and `ggml` backends `[examples/test-cmake/CMakeLists.txt:4]` |
| **Python** | 3.x | Model conversion scripts and test harness |

### Platform-Specific Setup

```mermaid
graph TB
    subgraph "Development_Environments"
        Linux["Linux (Debian/Fedora/Arch)"]
        macOS["macOS (Apple Silicon/Intel)"]
        Windows["Windows (x64/ARM64)"]
        
        Linux --> GCC["GCC / Clang Compilers"]
        Linux --> SSL["libssl-dev (Optional TLS) [docs/build.md:92-94]"]
        
        macOS --> Xcode["Xcode & Command Line Tools"]
        macOS --> Metal["Metal Framework [ggml/CMakeLists.txt:95-98]"]
        
        Windows --> VS2022["Visual Studio 2022 [docs/build.md:70-73]"]
        VS2022 --> VS_CPP["Desktop Development with C++ [docs/build.md:71]"]
        VS2022 --> VS_Clang["C++ Clang Compiler [docs/build.md:72]"]
    end
```
*Figure 2: Platform prerequisites and toolchain requirements across host operating systems.*

Sources: `[docs/build.md:69-95]`, `[ggml/CMakeLists.txt:95-98]`, `[examples/test-cmake/CMakeLists.txt:4]`

---

## 3. Standard Build Instructions & CMake Options

### CPU Build

Configure and build the project using CMake:

```bash
cmake -B build
cmake --build build --config Release -j 8
```

- Pass `-DBUILD_SHARED_LIBS=OFF` for static linking `[docs/build.md:63-67]`.
- Pass `-DCMAKE_BUILD_TYPE=Debug` for debug builds with sanitizer flags `[ggml/CMakeLists.txt:46-49]`, `[CMakeLists.txt:30-33]`.

### Optimization and Feature Mapping

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_NATIVE["Native Host Optimization"]
        NL_KLEIDIAI["Arm KleidiAI Kernels"]
        NL_LLAMAFILE["Llamafile SGEMM Kernels"]
    end

    subgraph "Code_Entity_Space"
        CE_NATIVE["GGML_NATIVE option [ggml/CMakeLists.txt:123]"]
        CE_KLEIDIAI["GGML_CPU_KLEIDIAI option [ggml/CMakeLists.txt:153]"]
        CE_LLAMAFILE["GGML_LLAMAFILE option [CMakeLists.txt:167-169]"]
    end

    NL_NATIVE --> CE_NATIVE
    NL_KLEIDIAI --> CE_KLEIDIAI
    NL_LLAMAFILE --> CE_LLAMAFILE
```
*Figure 3: Mapping of optimization concepts in natural language to CMake build options in code.*

- `GGML_NATIVE`: Enables native host CPU instruction set optimizations `[ggml/CMakeLists.txt:123]`.
- `GGML_CPU_KLEIDIAI`: Enables Arm® KleidiAI™ optimized micro-kernels `[ggml/CMakeLists.txt:153]`.
- `GGML_LLAMAFILE`: Integrates `llamafile` SGEMM matrix multiplication kernels `[CMakeLists.txt:167-169]`, `[ggml/CMakeLists.txt:113-115]`.

Sources: `[docs/build.md:33-68]`, `[ggml/CMakeLists.txt:113-181]`, `[CMakeLists.txt:120-174]`

---

## 4. Hardware Acceleration Backends & Code Mapping

Hardware backends are registered dynamically via `ggml_backend_registry` in `ggml/src/ggml-backend-reg.cpp` `[ggml/src/ggml-backend-reg.cpp:115-174]`.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_CUDA["NVIDIA CUDA Backend"]
        NL_METAL["Apple Metal Backend"]
        NL_VULKAN["Vulkan Backend"]
        NL_HIP["AMD ROCm HIP Backend"]
    end

    subgraph "Code_Entity_Space"
        CE_CUDA["ggml_backend_cuda_reg() [ggml/src/ggml-backend-reg.cpp:120-122]"]
        CE_METAL["ggml_backend_metal_reg() [ggml/src/ggml-backend-reg.cpp:123-125]"]
        CE_VULKAN["ggml_backend_vk_reg() [ggml/src/ggml-backend-reg.cpp:130-136]"]
        CE_HIP["ggml-hip CMake Target [ggml/src/ggml-hip/CMakeLists.txt:1-50]"]
    end

    NL_CUDA --> CE_CUDA
    NL_METAL --> CE_METAL
    NL_VULKAN --> CE_VULKAN
    NL_HIP --> CE_HIP
```
*Figure 4: Mapping of high-level backend names to registration functions and CMake build targets in code.*

### Backend Configuration Details

- **CUDA Backend**: Enabled via `-DGGML_CUDA=ON`. Configures `CMAKE_CUDA_ARCHITECTURES` (defaults to target compute capabilities such as 75, 80, 86, 89, 90, 120a) `[ggml/src/ggml-cuda/CMakeLists.txt:21-70]`. Supports CUDA Graphs via `-DGGML_CUDA_GRAPHS=ON` `[ggml/src/ggml-cuda/CMakeLists.txt:135-137]`.
- **Metal Backend**: Enabled by default on Apple platforms (`GGML_METAL_DEFAULT`) `[ggml/CMakeLists.txt:95-98]`. Controls shader embedding via `GGML_METAL_EMBED_LIBRARY` `[.devops/nix/package.nix:1-232]`.
- **HIP / ROCm Backend**: Enabled via `-DGGML_HIP=ON`. Requires ROCm and links against `hip`, `hipblas`, and `rocblas` `[README.md:84]`.
- **Vulkan Backend**: Enabled via `-DGGML_VULKAN=ON`. Can be bypassed at runtime using the environment variable `GGML_DISABLE_VULKAN` `[ggml/src/ggml-backend-reg.cpp:130-136]`.
- **BLAS Backend**: Enabled via `-DGGML_BLAS=ON` with vendor selection (`-DGGML_BLAS_VENDOR=OpenBLAS` or `Intel10_64lp`) `[docs/build.md:104-138]`.

Sources: `[ggml/src/ggml-backend-reg.cpp:115-174]`, `[ggml/src/ggml-cuda/CMakeLists.txt:21-140]`, `[README.md:76-97]`, `[docs/build.md:96-140]`

---

## 5. Cross-Compilation and Toolchains

`llama.cpp` provides pre-configured cross-compilation toolchains and presets located in the `cmake/` directory and root presets files `[CMakeLists.txt:151-153]`.

### Windows on ARM (WoA)
Cross-compile or build directly on ARM64 Windows using LLVM presets `[docs/build.md:74-80]`:
```bash
cmake --preset arm64-windows-llvm-release -D GGML_OPENMP_FETCH=ON
cmake --build build-arm64-windows-llvm-release
```

### WebAssembly (WASM)
Configured via `EMSCRIPTEN` toolchain flags in CMake, supporting single-file embedding with `-DGGML_WASM_SINGLE_FILE=ON` and 64-bit memory management `[CMakeLists.txt:55-70]`, `[ggml/CMakeLists.txt:66-70]`.

Sources: `[docs/build.md:73-80]`, `[CMakeLists.txt:55-70]`, `[ggml/CMakeLists.txt:66-70]`

---

## 6. Pre-Built Packages and the Nix Flake

### Pre-built Packages
- **Homebrew**: `brew install llama.cpp`
- **Winget**: `winget install llama.cpp`
- **Docker**: Container build pipelines defined in `.devops/` `[README.md:13]`

### Nix Flake Ecosystem
The Nix flake (`flake.nix`) and packaging script (`.devops/nix/package.nix`) support reproducible builds across CPU, CUDA, ROCm, Vulkan, and Web UI components `[.devops/nix/package.nix:1-232]`.

```mermaid
graph TD
    NixFlake["flake.nix"] --> Scope["scope.nix"]
    Scope --> PkgExpr["package.nix [.devops/nix/package.nix:113-232]"]
    PkgExpr --> CMakeFlags["cmakeFlags CUDA/Metal/Vulkan/ROCm [.devops/nix/package.nix:195-225]"]
    PkgExpr --> WebUI["NodeJS WebUI Builder [.devops/nix/package.nix:137-156]"]
```
*Figure 5: Dependency and packaging structure of the Nix flake build pipeline.*

Sources: `[.devops/nix/package.nix:1-232]`, `[README.md:1-13]`

---

# Page: Basic Usage and Examples

# Basic Usage and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/arg.cpp](common/arg.cpp)
- [common/common.h](common/common.h)
- [common/speculative.cpp](common/speculative.cpp)
- [docs/build.md](docs/build.md)
- [examples/eval-callback/README.md](examples/eval-callback/README.md)
- [examples/llama.android/lib/src/main/cpp/ai_chat.cpp](examples/llama.android/lib/src/main/cpp/ai_chat.cpp)
- [include/llama.h](include/llama.h)
- [src/llama-ext.h](src/llama-ext.h)
- [tools/cli/README.md](tools/cli/README.md)
- [tools/completion/README.md](tools/completion/README.md)
- [tools/server/README.md](tools/server/README.md)
- [tools/server/server.cpp](tools/server/server.cpp)

</details>



This page describes how to run the primary user-facing programs in llama.cpp: the unified `llama` command router in `app/llama.cpp`, the `llama-cli` interactive tool, the `llama-server` HTTP daemon, diffusion command-line tools, and the comprehensive suite of example programs under `examples/`. It explains how each entry point parses parameters, initializes `libllama`, and drives the execution, batching, and sampling loops. Build instructions are covered in page 2.1 and parameter references in 2.3.

Sources: [app/llama.cpp:1-148](), [tools/cli/cli.cpp:33-68]()

---

## Unified Entry Point and Command Dispatch

The `llama` binary built from `app/llama.cpp` acts as a command router. The `main()` function reads `argv[1]`, compares it against the `cmds[]` table using matching logic, exports the selected name via the `LLAMA_APP_CMD` environment variable, and dispatches execution to the corresponding function pointer with adjusted argument counts (`argc - 1`, `argv + 1`) [app/llama.cpp:64-78](), [app/llama.cpp:114-127](), [app/llama.cpp:129-148]().

Each entry in the command table holds a `name`, description, alias list, a visibility flag, and a function pointer. Visible commands include `serve` (aliased to `server`), `cli` (aliased to `client`), `download` (aliased to `get`), and informational handlers like `version`, `licenses`, and `help`. Hidden commands cover utilities like `completion`, `bench`, `batched-bench`, `fit-params`, `quantize`, and `perplexity` [app/llama.cpp:49-56](), [app/llama.cpp:64-78]().

### Tool and Command Dispatch Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        U1["User runs: llama serve"]
        U2["User runs: llama cli"]
        U3["User runs: llama download"]
        U4["User runs: llama help"]
    end

    subgraph "Code_Entity_Space"
        ROUTER["app/llama.cpp::main"]
        MATCH["app/llama.cpp::matches"]
        TABLE["app/llama.cpp::cmds[]"]
        SRV["llama_server()"]
        CLI["llama_cli()"]
        DL["llama_download()"]
        HELP["app/llama.cpp::help"]
        ENV["LLAMA_APP_CMD env var"]
    end

    U1 --> ROUTER
    U2 --> ROUTER
    U3 --> ROUTER
    U4 --> ROUTER
    ROUTER --> MATCH
    MATCH --> TABLE
    ROUTER --> ENV
    TABLE -->|"serve / server"| SRV
    TABLE -->|"cli / client"| CLI
    TABLE -->|"download / get"| DL
    TABLE -->|"help"| HELP
```

Sources: [app/llama.cpp:18-148]()

---

## `llama-cli` (`tools/cli/cli.cpp`)

The interactive command-line interface entry point `llama_cli(int argc, char ** argv)` initializes and executes text generation sessions:

1. Sets `params.verbosity = LOG_LEVEL_ERROR` to filter out verbose internal logs [tools/cli/cli.cpp:36]().
2. Invokes `common_init()` and parses arguments via `common_params_parse(argc, argv, params, LLAMA_EXAMPLE_CLI)` [tools/cli/cli.cpp:38-42]().
3. Initializes the backend and NUMA configuration with `llama_backend_init()` and `llama_numa_init(params.numa)` [tools/cli/cli.cpp:44-45]().
4. Registers signal handlers (`SIGINT`, `SIGTERM`) on Unix or platform-specific control handlers on Windows. The first interrupt sets `cli_context::interrupted()`, while a subsequent signal forces termination via `std::exit(130)` [tools/cli/cli.cpp:18-28](), [tools/cli/cli.cpp:47-59]().
5. Instantiates `cli_context ctx_cli(params)`, initializes context resources, and enters the execution loop via `run()` [tools/cli/cli.cpp:61-67]().

Sources: [tools/cli/cli.cpp:1-68]()

---

## `llama-server` (`tools/server/`)

The HTTP server daemon exposes an OpenAI/Anthropic-compatible API. Key architectural components include `server_context` (managing model state, KV cache pools, and request slots), `server_queue` (handling continuous batching and priority scheduling), and `server_task` (encapsulating distinct per-request instructions) [tools/server/server-context.cpp:1-204](), [tools/server/server-task.cpp:1-181](). The server parses parameters in `server_prepare_params()` [tools/server/server.cpp:115-167](), registers routing handlers in `server_register_routes()` [tools/server/server.cpp:170-171](), and monitors worker execution via `server_monitor` [tools/server/server-models.cpp:52-110]().

Sources: [tools/server/server-context.cpp:1-204](), [tools/server/server-models.cpp:52-110](), [tools/server/server.cpp:115-171]()

---

## Diffusion and Specialized CLI Tools

Llama.cpp includes specialized example applications defined in `common/common.h` under `enum llama_example`, such as `LLAMA_EXAMPLE_DIFFUSION` [common/common.h:109](), `LLAMA_EXAMPLE_TTS` [common/common.h:108](), and `LLAMA_EXAMPLE_MTMD` [common/common.h:105](). These binaries utilize specialized command parsers (`common_params_parser_init()`) to configure non-autoregressive or multimodal pipelines, integrating tensor generation loops with backend-specific memory management.

Sources: [common/arg.cpp:53-60](), [common/common.h:89-118]()

---

## Examples Directory Tour

### `examples/embedding/embedding.cpp`
- Sets `params.embedding = true`. If `n_parallel == 1`, it forces `kv_unified = true` and assigns `n_parallel = llama_max_parallel_sequences()` [examples/embedding/embedding.cpp:108-120]().
- Enforces batch constraints: `n_batch >= n_ctx` and, for non-causal pooling, sets `n_ubatch = n_batch` [examples/embedding/embedding.cpp:123-131]().
- Splits input prompts using `split_lines()` on `params.embd_sep` [examples/embedding/embedding.cpp:14-28](), [examples/embedding/embedding.cpp:171]().
- `batch_decode()` clears context sequence memory via `llama_memory_clear()`, processes inputs using `llama_process()`, and extracts vectors using `llama_get_embeddings_ith()` or `llama_get_embeddings_seq()`, normalizing results with `common_embd_normalize()` [examples/embedding/embedding.cpp:37-72]().

Sources: [examples/embedding/embedding.cpp:14-190]()

### `examples/retrieval/retrieval.cpp`
- `chunk_file()` reads document streams in blocks, splitting on `chunk_separator` until size limits are reached [examples/retrieval/retrieval.cpp:17-76]().
- Configures mandatory parameters: `n_ubatch = n_batch` and `embedding = true` [examples/retrieval/retrieval.cpp:127-128]().
- `batch_process()` executes sequence encoding and normalizes vector outputs with `common_embd_normalize(..., 2)` [examples/retrieval/retrieval.cpp:85-113]().

Sources: [examples/retrieval/retrieval.cpp:17-202]()

### `examples/lookup/lookup.cpp` and `lookup-stats.cpp`
Implements speculative execution using n-gram maps and caches without a secondary draft model:
- `common_ngram_cache_update()` records context n-grams from the prompt stream [common/ngram-cache.cpp:12-52]().
- `common_ngram_cache_draft()` suggests draft tokens using static and dynamic caches [common/ngram-cache.cpp:146-165]().
- `lookup.cpp` validates drafted tokens against target probabilities using `common_sampler_sample()` and cleans up unaccepted KV cache entries via `llama_memory_seq_rm()` [examples/lookup/lookup.cpp:119-198]().

Sources: [examples/lookup/lookup.cpp:18-203](), [examples/lookup/lookup-stats.cpp:16-160](), [common/ngram-cache.cpp:12-165]()

### `examples/speculative/speculative.cpp`
Performs two-model speculative decoding. Requires `--model-draft`, enables `kv_unified` when `--parallel > 1`, and verifies vocabulary compatibility (matching vocab types, BOS/EOS tokens, and token representations from `SPEC_VOCAB_CHECK_START_TOKEN_ID`) [examples/speculative/speculative.cpp:44-170]().

Sources: [examples/speculative/speculative.cpp:34-181]()

### `examples/simple-chat/simple-chat.cpp`
- Loads model weights and context, instantiating a sampling chain configured with min-p, temperature, and top-k penalties [examples/simple-chat/simple-chat.cpp:81-109]().
- Applies system chat templates via `llama_model_chat_template()` and tokenizes conversations into batched inputs [examples/simple-chat/simple-chat.cpp:113-191]().

Sources: [examples/simple-chat/simple-chat.cpp:26-191]()

### `examples/parallel/parallel.cpp`
Demonstrates multi-client sharing of a single context pool. Allocates sequence slots and initializes per-client samplers using `common_sampler_init()` [examples/parallel/parallel.cpp:107-184]().

Sources: [examples/parallel/parallel.cpp:107-184]()

---

## Execution Data Flow

```mermaid
sequenceDiagram
    participant Main as "main() / cli_context::run()"
    participant Parse as "common_params_parse()"
    participant Init as "common_init_from_params()"
    participant Tok as "common_tokenize()"
    participant Batch as "common_batch"
    participant Dec as "llama_process()"
    participant Smp as "common_sampler_sample()"

    Main->>Parse: "Populate common_params"
    Main->>Init: "Initialize llama_model and llama_context"
    Init-->>Main: "Return context handles"
    Main->>Tok: "Convert prompt string to llama_token vector"
    Main->>Batch: "Allocate and populate common_batch"
    loop Generation Loop
        Main->>Dec: "Evaluate batch via llama_process()"
        Main->>Smp: "Sample next token via common_sampler_sample()"
        Smp-->>Main: "Return generated llama_token"
        Main->>Batch: "Append token for next iteration"
    end
```

Sources: [tools/cli/cli.cpp:33-68](), [examples/embedding/embedding.cpp:37-72](), [examples/lookup/lookup.cpp:101-135](), [examples/simple-chat/simple-chat.cpp:113-173]()

---

## Summary

All execution entry points in `llama.cpp` share a unified pattern: parsing `common_params`, initializing backend devices and models through `common_init_from_params()`, tokenizing inputs, and running iterative inference loops combining `llama_process()` and sampling chains. The router binary (`app/llama.cpp`) dispatches execution by name to specific tools or examples tailored for chat, embeddings, retrieval, or speculative decoding.

Sources: [app/llama.cpp:129-148](), [tools/cli/cli.cpp:33-68](), [examples/embedding/embedding.cpp:97-120]()

---

# Page: Configuration and Parameters

# Configuration and Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/arg.cpp](common/arg.cpp)
- [common/common.h](common/common.h)
- [tools/cli/README.md](tools/cli/README.md)
- [tools/completion/README.md](tools/completion/README.md)
- [tools/server/README.md](tools/server/README.md)
- [tools/server/server.cpp](tools/server/server.cpp)

</details>



This page documents `llama.cpp`'s configuration and parameter system in technical detail. It covers common parameters that control model loading, inference context, CPU and GPU usage, sampling behavior, as well as environment variables and the INI preset system enabling reusable and model-specific configurations.

---

## Parameter Sources and Precedence

`llama.cpp` merges configuration parameters from multiple sources with a fixed order of precedence. Each source can override the values from earlier sources. The main sources are:

- **Default values**: Hard-coded defaults in the program's parameter structs.
- **Environment variables**: Read at startup, typically prefixed with `LLAMA_ARG_`.
- **Preset INI files**: Reusable configuration files defining groups of related parameters.
- **Command-line arguments**: Highest precedence, override everything else.

The data flow bridging natural language configuration intent to code entities is depicted below:

```mermaid
title "Parameter Precedence Flow to Code Entities"
graph TB
    DEFAULTS["DefaultValues"]
    ENV["EnvironmentVariables_LLAMA_ARG"]
    PRESETS["PresetINIFiles_common_preset"]
    CLI["CommandLineArguments_common_params_parse"]
    
    PARAMS["common_params"]
    
    DEFAULTS -->|"lowest_precedence"| PARAMS
    ENV -->|"common_arg::get_value_from_env"| PARAMS
    PRESETS -->|"common_preset::to_args"| PARAMS
    CLI -->|"common_params_parse"| PARAMS
```
Sources: [common/arg.cpp:77-143](), [common/common.h:73-80]()

- The `common_params` struct holds the aggregated configuration received from these sources. It is the primary container representing all configuration parameters in the common API layer [common/common.h:5-9]().
- Environment variables corresponding to CLI flags use a naming convention `LLAMA_ARG_<FLAG_NAME>` (e.g., `LLAMA_ARG_THREADS`). The `common_arg` parser queries these using `common_arg::get_value_from_env()` [common/arg.cpp:102-120]().
- Preset files (INI format) may be automatically loaded, for example when using `--hf-repo`, or explicitly specified; these apply key-value options that override environment variables [common/arg.cpp:13-15]().
- Command-line parsing is centralized in parameter initialization routines, which read all defined `common_arg` options and override previous values with explicit CLI flags [common/arg.cpp:77-84]().

Sources: [common/arg.cpp:77-143](), [common/common.h:5-9]()

---

## Command-Line Arguments and Environment Variables

Configuration through CLI arguments is implemented using a table-driven parser consisting of `common_arg` structures. Each argument is defined with attributes such as names, aliases, help strings, and environment variable bindings [common/arg.cpp:54-77]().

The parser extracts argument or flag values as follows:

1. It first queries the linked environment variable, with support for negated flags by checking `LLAMA_ARG_NO_` prefixed variables [common/arg.cpp:102-120]().
2. Next, it parses explicit command-line argument values which override environment variable values.
3. Negatable options are handled with auxiliary `args_neg` entries [common/arg.cpp:104-113]().
4. The final aggregated parameter values are stored in the `common_params` struct [common/common.h:5-9]().

Example mappings of common CLI flags include:

| CLI Flag           | Environment Variable    | Affected Parameter                                  | Description                           |
|--------------------|------------------------|----------------------------------------------------|-------------------------------------|
| `-t`, `--threads`  | `LLAMA_ARG_THREADS`     | `common_cpu_params.n_threads`                      | Number of CPU threads to use         |
| `-c`, `--ctx-size` | `LLAMA_ARG_CTX_SIZE`    | `common_params.n_ctx`                               | Prompt context size                  |
| `-b`, `--batch-size` | `LLAMA_ARG_BATCH`     | `common_params.n_batch`                             | Logical maximum batch size           |

Environment variables always use uppercase prefixed with `LLAMA_ARG_`, and for "no" variants the prefix `LLAMA_ARG_NO_` is checked to negate boolean flags [common/arg.cpp:104-113]().

Sources: [common/arg.cpp:77-153](), [common/common.h:5-9]()

---

## Preset System (`common_preset`)

The preset system centrally manages INI-style configuration files enabling reusable collections of parameters. This is crucial in the server environment's router mode where multiple models have customized settings maintained in presets.

- The class `common_preset` encapsulates a set of key-value options parsed from INI files or strings, and can apply these to `common_params` or dump them as CLI arguments [common/arg.cpp:13-15]().
- Parsing an INI file uses a parser implemented across preset utility modules which recognize sections, key-value pairs, multiline values, whitespace, and comments [common/arg.cpp:13-15]().
- Once loaded, preset serialization converts preset entries back to CLI argument strings, automatically filtering out reserved or sensitive options to avoid conflicts when spawning processes [common/arg.cpp:13-15]().
- When a model is loaded in server router mode, the corresponding preset applies the configuration to the child process by converting the preset into arguments [common/arg.cpp:13-15](), [tools/server/server.cpp:106-116]().

```mermaid
title "Preset Integration with Server Model Handling"
graph LR
    PresetInstance["common_preset"]
    ModelMeta["server_model_meta"]
    ChildProcess["llama_server"]
    ArgsStream["CommandLineArgs"]

    PresetInstance -->|"set_option"| ModelMeta
    ModelMeta -->|"update_args_calls_preset_to_args"| ArgsStream
    ArgsStream -->|"Passed_as_args"| ChildProcess
```
Sources: [common/arg.cpp:13-15](), [tools/server/server.cpp:106-116]()

Sources: [common/arg.cpp:13-15](), [tools/server/server.cpp:106-116]()

---

## Parameter Structure Overview and Conversion

`llama.cpp`'s configuration uses layered C++ structures capturing parameters at different abstraction levels, bridging high-level user container structures down to low-level execution engines via explicit conversion routines.

```mermaid
title "Parameter Entity Mapping and Code Conversion Flow"
graph TB
    subgraph ParameterSources
        CLI["common_params_parse"]
        ENV["common_arg_get_value_from_env"]
        PRESETS["common_preset_apply_to_params"]
    end
    
    subgraph HighLevelStructures
        CP["common_params"]
        CPS["common_params_sampling"]
        CPUP["common_cpu_params"]
    end
    
    subgraph LowLevelAPIStructures
        LMP["llama_model_params"]
        LCP["llama_context_params"]
    end
    
    subgraph RuntimeObjects
        MODEL["llama_model"]
        CTX["llama_context"]
    end
    
    CLI --> CP
    ENV --> CP
    PRESETS --> CP
    
    CP --> CPS
    CP --> CPUP
    
    CP -->|"common_model_params_to_llama"| LMP
    CP -->|"common_context_params_to_llama"| LCP
    
    LMP -->|"llama_model_load_from_file"| MODEL
    LCP -->|"llama_init_from_model"| CTX
```
Sources: [common/common.cpp:1-16](), [common/common.h:5-9](), [include/llama.h:1-9]()

### Key Structures and Their Roles

| Structure                  | Description                                 | File Reference                   |
|----------------------------|---------------------------------------------|---------------------------------|
| `common_params`            | Main user-facing config container           | [common/common.h:5-9]()          |
| `common_cpu_params`        | CPU threading and affinity parameters       | [common/common.h:73-80]()        |
| `llama_model_params`       | Low-level model loading parameters for libllama | [include/llama.h:4-9]()          |
| `llama_context_params`     | Low-level context/inference parameters       | [include/llama.h:4-9]()          |

Two explicit bridge functions convert from the common user-facing model/context parameters into the internal llama API parameters:

- `common_model_params_to_llama()` sets fields such as device selection, number of GPU layers, kv cache flags, load modes, repacking, and more [common/common.cpp:1-16]().
- `common_context_params_to_llama()` sets values such as context size, batch sizes, threading, prompt handling, sampling flags, and flash attention preference [common/common.cpp:1-16]().

Sources: [common/common.cpp:1-16](), [common/common.h:73-80](), [include/llama.h:4-9]()

---

## CPU and Threading Parameters

The `common_cpu_params` struct governs how computation is distributed across CPU cores and threads:

- Main fields include:
  - `n_threads`: Number of threads to use (default -1 means auto) [common/common.h:74]().
  - `cpumask`: CPU affinity mask array allowing binding threads to specific cores [common/common.h:75]().
  - `mask_valid`: Indicates whether affinity mask is active [common/common.h:76]().
  - `priority`: Scheduling priority (`GGML_SCHED_PRIO_NORMAL`, etc.) [common/common.h:77]().
  - `strict_cpu`: Enforce strict CPU thread placement [common/common.h:78]().
  - `poll`: Polling (busy-wait) level [common/common.h:79]().

- Functions in `common/common.cpp` detect the number of physical cores available on the system, filtering out inefficient CPU cores such as efficiency cores on hybrid processors and skipping hyperthreads for math workloads [common/common.cpp:82-228]().

Sources: [common/common.cpp:82-228](), [common/common.h:73-80]()

---

## Sampling Parameters

Sampling controls token generation behavior via sampling configuration structures and associated enums:

- Supported sampler types (enum `common_sampler_type`) include:
  - `COMMON_SAMPLER_TYPE_TEMPERATURE` (control randomness) [common/common.h:128]().
  - `COMMON_SAMPLER_TYPE_TOP_K` and `COMMON_SAMPLER_TYPE_TOP_P` (probability mass filtering) [common/common.h:123-124]().
  - `COMMON_SAMPLER_TYPE_DRY` for penalty handling [common/common.h:122]().
  - `COMMON_SAMPLER_TYPE_XTC` (exclusive Top Choices sampler) [common/common.h:129]().

- Bitflags in `common_params_sampling_config` control which samplers and parameters are enabled, allowing composeable sampler chains [common/common.h:161-174]().

Sources: [common/common.h:120-134](), [common/common.h:161-174]()

---

# Page: Core Library Architecture

# Core Library Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-cparams.h](src/llama-cparams.h)
- [src/llama.cpp](src/llama.cpp)
- [src/models/clef.cpp](src/models/clef.cpp)
- [src/models/clover-moe.cpp](src/models/clover-moe.cpp)
- [src/models/delta-net-base.cpp](src/models/delta-net-base.cpp)
- [src/models/kimi-linear.cpp](src/models/kimi-linear.cpp)
- [src/models/models.h](src/models/models.h)
- [src/models/qwen35moe.cpp](src/models/qwen35moe.cpp)

</details>



This document describes the internal architecture of the `libllama` core library, focusing on how major components are organized and interact during model inference. It covers the foundational GGML tensor library, the inference context lifecycle, memory management, batch processing, and computation graph construction.

For information about specific subsystems, see: [libllama Public API](#3.1), [Model Loading and Representation](#3.2), [Tokenization and Vocabulary](#3.3), [Inference Context and Orchestration](#3.4), [Batch Processing Pipeline](#3.5), [Memory Management and KV Cache](#3.6), [Computation Graph Building](#3.7), [Token Sampling and Generation](#3.8), [Chat Templates and Message Parsing](#3.9), [Adapters and Fine-tuning](#3.10), and [Supported Model Architectures](#3.11).

---

## Architectural Overview

The `libllama` library is structured into a layered architecture designed for high-performance LLM inference. At the base, the GGML tensor library offers hardware-agnostic tensor representations (`ggml_tensor`) and efficient compute backends (`ggml_backend_t`). Above this layer, model loading parses GGUF files and maps weights using `llama_model` [src/llama-model.h:20-20]() and architecture registries [src/llama-arch.h:13-186](). The inference layer orchestrates input batching, memory management (`llama_memory_i`), and computation graph execution (`ggml_cgraph`) to produce outputs.

### Core Component Relationships

Title: Component Relationships and Code Entities

```mermaid
graph TB
    subgraph PublicAPI ["Public API Layer"]
        API["include/llama.h"]
    end

    subgraph ContextLayer ["Inference Context Layer"]
        LCTX["struct llama_context src/llama-context.cpp"]
        BALLOC["struct llama_batch_allocr src/llama-batch.h"]
        GRAPH_BUILDER["struct llm_graph_context src/models/models.h"]
    end

    subgraph MemoryLayer ["Memory Management Layer"]
        MEMORY_I["struct llama_memory_i src/llama-memory.h"]
        KV_CACHE["struct llama_kv_cache src/llama-kv-cache.h"]
    end

    subgraph ModelLayer ["Model Representation Layer"]
        LMODEL["struct llama_model src/llama-model.h"]
        VOCAB["struct llama_vocab src/llama-vocab.h"]
    end

    subgraph GGMLayer ["GGML Foundation Layer"]
        CGRAPH["struct ggml_cgraph ggml.h"]
        BACKEND["ggml_backend_t ggml-backend.h"]
        TENSOR["struct ggml_tensor ggml.h"]
    end

    API --> LCTX
    LCTX --> BALLOC
    LCTX --> GRAPH_BUILDER
    LCTX --> MEMORY_I
    LCTX --> LMODEL
    MEMORY_I --> KV_CACHE
    LMODEL --> VOCAB
    GRAPH_BUILDER --> CGRAPH
    CGRAPH --> BACKEND
    BACKEND --> TENSOR
    BALLOC --> MEMORY_I
    KV_CACHE --> TENSOR
```

Sources: [src/llama-context.cpp:169-186](), [src/llama-model.h:20-20](), [src/models/models.h:20-35]()

---

### Data Flow During Inference

Title: Inference Data Flow and Pipeline

```mermaid
flowchart LR
    subgraph Input ["Input Processing"]
        BATCH["struct llama_batch include/llama.h"]
        BALLOC["struct llama_batch_allocr src/llama-batch.h"]
        UBATCH["struct llama_ubatch src/llama-batch.h"]
    end

    subgraph Management ["Memory & Slot Allocation"]
        MCTX["struct llama_memory_context_i src/llama-memory.h"]
        KV["struct llama_kv_cache src/llama-kv-cache.h"]
    end

    subgraph Execution ["Graph Building & Compute"]
        BUILD["llm_build_graph src/llama-graph.cpp"]
        SET["struct llm_graph_input_embd src/llama-graph.h"]
        GRAPH["struct ggml_cgraph ggml.h"]
        COMP["ggml_backend_graph_compute ggml-backend.h"]
    end

    BATCH --> BALLOC
    BALLOC --> UBATCH
    UBATCH --> MCTX
    MCTX --> KV
    KV --> BUILD
    BUILD --> SET
    SET --> GRAPH
    GRAPH --> COMP
```

Sources: [src/llama-context.cpp:169-186](), [src/llama-graph.cpp:30-47](), [src/llama-graph.h:106-128]()

---

## 3.1. libllama Public API

The public C interface for `libllama` is defined in `include/llama.h` and `include/llama-cpp.h`. It provides stable entry points for model loading, inference context configuration, tokenization, batch decoding, and state management. Functions like `llama_backend_init` initialize runtime environments and deserialize GGUF models into `llama_model` handles [src/llama.cpp:122-135]().

For details, see [libllama Public API](#3.1).

Sources: [include/llama.h:1-163](), [src/llama.cpp:122-135]()

---

## 3.2. Model Loading and Representation

Model loading is handled via GGUF parsing utilities, mapping weight tensors into memory using memory-mapping (`mmap`) and memory-locking (`mlock`) facilities [src/llama-cpp.h:20-60](). The `llama_model` structure encapsulates hyperparameters (`llama_hparams`), vocabulary (`llama_vocab`), and model tensors across over 100 supported architectures [src/llama-arch.h:13-186]().

For details, see [Model Loading and Representation](#3.2).

Sources: [src/llama-cpp.h:20-60](), [src/llama-arch.h:13-186]()

---

## 3.3. Tokenization and Vocabulary

The vocabulary and tokenization system supports multiple tokenizer types such as SentencePiece (SPM), byte-level BPE, WordPiece (WPM), and Unigram (UGM), implemented in `src/llama-vocab.cpp` [src/llama-vocab.cpp:1-50](). It handles Unicode normalization, special token attributes, and pre-tokenizer hashes to convert raw text strings into `llama_token` sequences.

For details, see [Tokenization and Vocabulary](#3.3).

Sources: [src/llama-vocab.cpp:1-50]()

---

## 3.4. Inference Context and Orchestration

The `llama_context` structure manages active inference state, thread parameters, and context memory allocations [src/llama-context.cpp:169-186](). It orchestrates the decode and encode pipelines via methods like `llama_context::decode` and `llama_context::encode`, mapping input tokens and positions to computation graphs [src/llama-context.h:163-168]().

For details, see [Inference Context and Orchestration](#3.4).

Sources: [src/llama-context.cpp:169-186](), [src/llama-context.h:163-168]()

---

## 3.5. Batch Processing Pipeline

Batch processing utilizes `llama_batch` for logical grouping of tokens and `llama_ubatch` for physical micro-batches executed by hardware backends [src/llama-batch.h:1-50](). The batch allocator (`llama_batch_allocr`) manages sequence IDs and token positions to support continuous batching and parallel decoding [src/llama-context.cpp:176-177]().

For details, see [Batch Processing Pipeline](#3.5).

Sources: [src/llama-batch.h:1-50](), [src/llama-context.cpp:176-177]()

---

## 3.6. Memory Management and KV Cache

Memory management centers around memory context implementations in `src/llama-memory.h` and related headers, powering standard Transformer KV caches (`llama_kv_cache`) as well as recurrent and hybrid state configurations [src/models/delta-net-base.cpp:53-77](). It supports compressed KV caches, SWA (Sliding Window Attention), and state save/restore operations.

For details, see [Memory Management and KV Cache](#3.6).

Sources: [src/llama-memory.h:1-50](), [src/models/delta-net-base.cpp:53-77]()

---

## 3.7. Computation Graph Building

Computational graphs (`ggml_cgraph`) are constructed dynamically in model graph classes (such as `llm_build_delta_net_base`) based on model architecture and batch parameters [src/models/delta-net-base.cpp:8-14](). Input binding classes map tokens and positions, while graph reuse and fused operations optimize throughput [src/llama-context.cpp:121-167]().

For details, see [Computation Graph Building](#3.7).

Sources: [src/models/delta-net-base.cpp:8-14](), [src/llama-context.cpp:121-167]()

---

## 3.8. Token Sampling and Generation

Token sampling transforms raw output logits into predicted tokens through configurable sampler chains (`llama_sampler`). Sampling strategies, penalty application, and structured output constraints are orchestrated in the generation loop [src/llama-context.h:99-110]().

For details, see [Token Sampling and Generation](#3.8).

Sources: [src/llama-context.h:99-110]()

---

## 3.9. Chat Templates and Message Parsing

The chat template system parses conversation histories using built-in engines, PEG parsers, and Jinja-based templates. It handles system prompts, user/assistant turns, and automated function calling / tool use bindings.

For details, see [Chat Templates and Message Parsing](#3.9).

Sources: [src/llama-chat.h:1-30]()

---

## 3.10. Adapters and Fine-tuning

Runtime modifications to model behavior are supported via LoRA adapters (`llama_adapter_loras`) and control vectors (`llama_adapter_cvec`) [src/llama-context.cpp:173-174](). Utilities such as conversion scripts enable exporting and applying fine-tuned parameters.

For details, see [Adapters and Fine-tuning](#3.10).

Sources: [src/llama-context.cpp:173-174]()

---

## 3.11. Supported Model Architectures

The library supports over 100 model architectures (including standard transformers, Mamba/RWKV, MoE, and diffusion LLMs) defined in `src/models/` and registered via architecture identifiers [src/models/models.h:24-70](). Each architecture defines specific parameter mappings and graph construction logic.

For details, see [Supported Model Architectures](#3.11).

Sources: [src/models/models.h:24-70]()

---

# Page: libllama Public API

# libllama Public API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/speculative.cpp](common/speculative.cpp)
- [docs/build.md](docs/build.md)
- [examples/eval-callback/README.md](examples/eval-callback/README.md)
- [examples/llama.android/lib/src/main/cpp/ai_chat.cpp](examples/llama.android/lib/src/main/cpp/ai_chat.cpp)
- [include/llama.h](include/llama.h)
- [src/llama-ext.h](src/llama-ext.h)
- [src/llama.cpp](src/llama.cpp)

</details>



This wiki page describes the public C API provided by **libllama** for loading models, creating inference contexts, performing inference, managing state, and utilizing adapters. The API is declared in the headers [include/llama.h]() and [include/llama-cpp.h](). It provides a stable, opaque-handle based interface encapsulating model internals, tokenization, batching, and device management.

The **libllama** API is the foundational interface for integrating `llama.cpp` large language models (LLMs) into applications requiring efficient inference with backend acceleration and advanced features like adapters and KV cache management.

Sources: [include/llama.h](), [include/llama-cpp.h]()

---

## API Design Principles

- **Opaque Handles:** Core types such as `llama_model`, `llama_context`, `llama_sampler`, and `llama_vocab` are opaque pointers hiding internal data structures, maintaining ABI stability [include/llama.h:61-64]().
- **Explicit Lifecycle Control:** Model loading, context initialization, sampler creation, and destruction are explicit via dedicated functions [include/llama.h:592-609](), [include/llama.h:640-653](), [include/llama.h:539-574]().
- **Detailed Parameterization:** Loading and inference contexts are configured via dedicated parameter structs (`llama_model_params`, `llama_context_params`) [include/llama.h:283-377]().
- **Standardized Integer Types:** Tokens (`llama_token`), positions (`llama_pos`), and sequence IDs (`llama_seq_id`) use signed 32-bit integers (`int32_t`) [include/llama.h:68-70]().
- **Thread Safety Model:** Multiple `llama_context` instances may share one `llama_model` safely, but individual context operations require external synchronization [include/llama.h:643]().

Sources: [include/llama.h:61-377](), [include/llama.h:592-653]()

---

## Core Data Structures

### Public API Entities and Their Relationships

Title: "libllama Public API Entity Relationships"
```mermaid
graph TB
    ModelParams["llama_model_params"] -->|Configures| Model["llama_model"]
    Model -->|Backs| Context["llama_context"]
    ContextParams["llama_context_params"] -->|Configures| Context
    Model -->|Provides| Vocab["llama_vocab"]
    Context -->|Accepts| Batch["llama_batch"]
    Context -->|Outputs logits to| Sampler["llama_sampler"]
    Batch --> Token["llama_token"]
    Batch --> Pos["llama_pos"]
    Batch --> SeqId["llama_seq_id"]
```
Sources: [include/llama.h:61-70](), [include/llama.h:216-241](), [include/llama.h:283-377]()

### Primary Objects Overview

| Object | Definition | Purpose | Key Creation/Destruction Functions |
|---|---|---|---|
| `llama_model` | Opaque struct pointer | Holds loaded model weights and hyperparameters | `llama_model_load_from_file()`, `llama_model_free()` [include/llama.h:592-609]() |
| `llama_context` | Opaque struct pointer | Holds inference state including KV cache | `llama_init_from_model()`, `llama_free()` [include/llama.h:640-653]() |
| `llama_sampler` | Opaque struct pointer | Implements token sampling strategies | `llama_sampler_chain_init()`, `llama_sampler_free()` [include/llama.h:539-574]() |
| `llama_vocab` | Opaque struct pointer | Contains vocabulary/tokenizer info | `llama_model_get_vocab()` [include/llama.h:611]() |
| `llama_batch` | Struct | Batch of tokens or embeddings for inference | `llama_batch_init()`, `llama_batch_free()` [include/llama.h:216-241]() |

Sources: [include/llama.h:61-64](), [include/llama.h:216-241](), [include/llama.h:539-653]()

---

## Initialization and Lifecycle

### Inference Pipeline Sequence

Title: "libllama Inference Sequence"
```mermaid
sequenceDiagram
    participant App as "Application"
    participant Backend as "llama_backend"
    participant Model as "llama_model"
    participant Context as "llama_context"

    App->>Backend: "llama_backend_init()"
    Note right of Backend: "Initialize GGML backends and f16 tables"

    App->>Backend: "llama_numa_init(strategy)"
    Note right of Backend: "NUMA-aware thread placement configuration"

    App->>Model: "llama_model_load_from_file(path, params)"
    Note right of Model: "Load GGUF model file and setup devices"

    App->>Context: "llama_init_from_model(model, context_params)"
    Note right of Context: "Allocate KV cache, initialize context"

    loop Inference Loop
        App->>Context: "llama_decode(ctx, batch)"
        Note right of Context: "Perform forward pass for batch"
        Context->>App: "llama_get_logits(ctx)"
    end

    App->>Context: "llama_free(ctx)"
    App->>Model: "llama_model_free(model)"
    App->>Backend: "llama_backend_free()"
```
Sources: [include/llama.h:592-653](), [src/llama.cpp:121-150]()

### Backend Management Functions

- `llama_backend_init()`: Initializes all necessary GGML backends and internal data structures [src/llama.cpp:121-134]().
- `llama_numa_init(enum ggml_numa_strategy numa)`: Applies NUMA optimizations and thread affinity [src/llama.cpp:136-146]().
- `llama_backend_free()`: Cleans up global backend resources [src/llama.cpp:148-150]().

Sources: [src/llama.cpp:121-150]()

---

## Parameter Structures

### Model Loading Parameters: `llama_model_params`

Configures how model weights and layers are distributed across devices and memory.
- `n_gpu_layers`: Number of layers to offload onto GPUs [include/llama.h:284]().
- `split_mode`: Defines split mode for multi-GPU setups (e.g., `LLAMA_SPLIT_MODE_TENSOR`) [include/llama.h:285](), [src/llama.cpp:159-183]().
- `devices`: Array of pointers to backend devices to use [include/llama.h:288](), [src/llama.cpp:159-183]().
- `use_mmap`: Boolean to enable memory mapping for model file loading [include/llama.h:290]().

Sources: [include/llama.h:283-319](), [src/llama.cpp:159-183]()

### Context Parameters: `llama_context_params`

Controls runtime inference characteristics such as batching and cache size.
- `n_ctx`: Maximum number of tokens to keep in KV cache [include/llama.h:329]().
- `n_batch`: Logical maximum batch size [include/llama.h:330]().
- `n_ubatch`: Physical micro-batch size [include/llama.h:331]().
- `flash_attn`: Enum deciding Flash Attention usage (`auto`, `enabled`, `disabled`) [include/llama.h:341](), [src/llama.cpp:38-47]().

Sources: [include/llama.h:328-377](), [src/llama.cpp:38-47]()

---

## Inference and Sampling

### Mapping Natural Language Inference to Code Entities

Title: "Natural Language to libllama API Inference Pipeline"
```mermaid
graph LR
    Text["UserTextSpace"] -->|llama_tokenize| Tokens["llama_token[]"]
    Tokens -->|batchPreparation| Batch["llama_batch"]
    Batch -->|llama_decode| Context["llama_context"]
    Context -->|llama_get_logits| Logits["float* logits"]
    Logits -->|llama_sampler_sample| SampledToken["llama_token"]
    SampledToken -->|llama_token_to_piece| TextOutput["TextOutputSpace"]
```
Sources: [include/llama.h:572](), [include/llama.h:707-716](), [include/llama.h:767-802]()

### Key Inference API Functions

- `llama_decode(llama_context * ctx, llama_batch batch)`: Runs the forward pass for the provided batch of tokens or embeddings [include/llama.h:707-710]().
- `llama_get_logits(llama_context * ctx)`: Returns a pointer to the logits tensor computed in the last forward pass [include/llama.h:716]().
- `llama_sampler_sample(struct llama_sampler * smpl, llama_context * ctx, int32_t idx)`: Samples a token from the logits at index `idx` using configured sampling methods [include/llama.h:572]().

Sources: [include/llama.h:572](), [include/llama.h:707-716]()

---

## KV Cache Management

The API provides fine-grained control over the key-value (KV) cache that stores past tokens' embeddings.

| Function | Purpose |
|---|---|
| `llama_kv_cache_clear(ctx)` | Clears the entire KV cache and resets the context state [include/llama.h:938](). |
| `llama_kv_cache_seq_rm(ctx, seq_id, p0, p1)` | Removes tokens in range `[p0, p1)` belonging to the sequence with `seq_id` [include/llama.h:948](). |
| `llama_kv_cache_seq_cp(ctx, src, dst, p0, p1)` | Copies token ranges `[p0, p1)` from source sequence `src` to destination sequence `dst` [include/llama.h:958](). |
| `llama_kv_cache_seq_add(ctx, seq_id, p0, p1, delta)` | Adds an integer offset `delta` to token positions within the specified range for sequence `seq_id` [include/llama.h:977](). |

Sources: [include/llama.h:938-980]()

---

## Adapter Support

### LoRA Adapters

LoRA adapters allow fine-tuning or domain adaptation by modifying certain model weights without full retraining.
- `llama_adapter_lora_init(const char * path)`: Loads a LoRA adapter from a GGUF format file [include/llama.h:681]().
- `llama_set_adapter_lora(ctx, adapter, scale)`: Applies a loaded LoRA adapter to a particular inference context [include/llama.h:685]().

Sources: [include/llama.h:681-685]()

### Control Vectors and Residual Stream Modification

Control vectors steer generation by applying residual stream modifications. Metadata about adapters and their control vectors are managed through `common_adapter_lora_info` structures [common/common.h:49-57]().

Sources: [common/common.h:49-57]()

---

## Automatic Parameter Fitting

`llama_model_params_fit()` attempts to determine optimal model load and inference parameters according to available GPU memory and hardware constraints [include/llama.h:1120-1129]().

Sources: [include/llama.h:1120-1129]()

---

# Summary

The **libllama** public API exposes a comprehensive and extensible interface for large language model inference:
- Opaque fundamental objects (`llama_model`, `llama_context`, `llama_sampler`, `llama_vocab`).
- Parameterized model loading and runtime context management.
- Explicit lifecycle control for resource safety.
- Batch-oriented inference with token, position, and sequence management.
- Advanced KV cache manipulation for complex generation behaviors.
- Adapter framework with LoRA support.
- Backend initialization and NUMA-aware threading optimizations.

Sources: [include/llama.h](), [include/llama-cpp.h](), [src/llama.cpp:1-208](), [common/common.h:49-57]()

---

# Page: Model Loading and Representation

# Model Loading and Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conversion/qwen.py](conversion/qwen.py)
- [conversion/qwen4exp.py](conversion/qwen4exp.py)
- [gguf-py/gguf/constants.py](gguf-py/gguf/constants.py)
- [src/llama-model.cpp](src/llama-model.cpp)
- [src/models/qwen35.cpp](src/models/qwen35.cpp)

</details>



## Purpose and scope

This page follows model representation from GGUF metadata and tensor names to architecture-specific model construction in `llama.cpp`. It focuses on the architecture identifiers, model classes, metadata conventions, and loading-related components visible in the source codebase. [src/llama-model.cpp:1-23](), [src/llama-arch.h:9-21](), [gguf-py/gguf/constants.py:10-14]()

Sources: [src/llama-model.cpp:1-23](), [src/llama-arch.h:9-21](), [gguf-py/gguf/constants.py:10-14]()

---

## The `llama_model` Structure

### Overview

`llama_model` is the model-level entity used by architecture-specific implementations. The available model header establishes surrounding model types and dependencies, including vocabulary, hyperparameters, memory systems, and graph construction. Architecture classes implement methods such as `load_arch_hparams` and `load_arch_tensors` using `llama_model_loader`. [src/llama-model.h:1-20](), [src/models/models.h:167-170]()

The implementation incorporates the model loader, memory-mapping abstraction (`llama-mmap.h`), architecture definitions, and model-specific classes (e.g., `llama_model_qwen35`). [src/llama-model.cpp:1-23](), [src/models/qwen35.cpp:4-31]()

Sources: [src/llama-model.h:1-20](), [src/llama-model.cpp:1-23](), [src/models/models.h:167-170](), [src/models/qwen35.cpp:4-31]()

### Model-related types

| Type or component | Role established by the source |
|---|---|
| `llama_model` | Forward-declared model type; architecture-specific instances are created by `llama_model_mapping`. [src/llama-model.h:17-20](), [src/llama-model.cpp:43-49]() |
| `llama_model_loader` | Loader type passed to architecture model methods such as `load_arch_hparams` and `load_arch_tensors`. [src/llama-model.h:17-20](), [src/models/qwen35.cpp:4-33]() |
| `llama_vocab` | Included by the model header as a model-related type for tokenization representation. [src/llama-model.h:3-8]() |
| `llama_hparams` | Hyperparameters structure holding configuration parameters like dimensions, layers, and SSM settings. [src/llama-model.h:3-8](), [src/models/qwen35.cpp:4-31]() |
| `llm_arch` | Architecture enum used by the architecture-dispatch function `llama_model_mapping`. [src/llama-arch.h:13-21](), [src/llama-model.cpp:43-49]() |
| `llm_type` | Enum for model size and variant labels, including dense and expert-model labels. [src/llama-model.h:22-32](), [src/models/qwen35.cpp:25-30]() |

Sources: [src/llama-model.h:3-20](), [src/llama-model.h:22-32](), [src/llama-model.cpp:43-49](), [src/models/qwen35.cpp:4-31]()

### Architecture model classes

`llama_model_mapping` takes an `llm_arch` and `llama_model_params`, then instantiates the corresponding concrete class within a `switch` statement. Supported mappings include `LLM_ARCH_LLAMA` to `llama_model_llama`, `LLM_ARCH_QWEN2` to `llama_model_qwen2`, and `LLM_ARCH_QWEN35` to `llama_model_qwen35`. [src/llama-model.cpp:43-50](), [src/llama-model.cpp:97-116]()

Concrete architecture classes inherit from base model structures and implement loading routines using `llama_model_loader`. [src/models/models.h:167-170](), [src/models/qwen35.cpp:4-33]()

Sources: [src/llama-model.cpp:43-50](), [src/llama-model.cpp:97-116](), [src/models/models.h:167-170](), [src/models/qwen35.cpp:4-33]()

### Model and architecture relationship

Title: "Architecture Selection and Model Class"

```mermaid
graph LR
    arch["llm_arch"] --> mapping["llama_model_mapping"]
    params["llama_model_params"] --> mapping
    mapping --> llama["llama_model_llama"]
    mapping --> qwen2["llama_model_qwen2"]
    mapping --> qwen35["llama_model_qwen35"]
```

Sources: [src/llama-model.cpp:43-50](), [src/llama-model.cpp:97-116]()

---

## Model Loading Pipeline

### Data flow overview

Model loading starts by parsing GGUF file headers, metadata key-value pairs, and tensor descriptors via `llama_model_loader`. The architecture type (`general.architecture`) determines the target `llm_arch` enum value, which `llama_model_mapping` uses to construct the appropriate architecture model class (e.g., `llama_model_qwen35`). [src/llama-model.cpp:43-49](), [src/models/qwen35.cpp:4-33](), [gguf-py/gguf/constants.py:21-28]()

GGUF defines metadata keys and format specifications in `gguf-py/gguf/constants.py`, mapping architectural parameters like `{arch}.block_count`, `{arch}.vocab_size`, and architecture-specific extensions. [gguf-py/gguf/constants.py:10-14](), [gguf-py/gguf/constants.py:21-28](), [gguf-py/gguf/constants.py:108-116]()

Sources: [src/llama-model.cpp:43-49](), [src/models/qwen35.cpp:4-33](), [gguf-py/gguf/constants.py:10-14](), [gguf-py/gguf/constants.py:21-28](), [gguf-py/gguf/constants.py:108-116]()

### Loading components and evidence

| Component | Role in Loading Pipeline |
|---|---|
| `llama_model_loader` | Parses GGUF file structures, metadata, and tensor layouts, providing helper methods to architecture loaders. [src/llama-model.cpp:9](), [src/models/qwen35.cpp:4-33]() |
| `llama_mmap` | Manages memory-mapped file regions for zero-copy tensor weight access. [src/llama-model.cpp:7]() |
| `llama_model_mapping` | Dispatches model construction from `llm_arch` to concrete subclasses. [src/llama-model.cpp:43-50]() |
| `load_arch_hparams` | Architecture-specific method parsing hyperparameter keys (e.g., `LLM_KV_SSM_CONV_KERNEL`). [src/models/qwen35.cpp:4-31]() |
| `load_arch_tensors` | Architecture-specific method creating graph tensors (e.g., `create_tensor`, `create_tensor_qkv`). [src/models/qwen35.cpp:33-117]() |

Sources: [src/llama-model.cpp:7-9](), [src/llama-model.cpp:43-50](), [src/models/qwen35.cpp:4-117]()

### Loader and architecture handoff

Title: "Loading Components and Architecture Handoff"

```mermaid
sequenceDiagram
    participant GGUF as "GGUF file & tensors"
    participant Loader as "llama_model_loader"
    participant Dispatch as "llama_model_mapping"
    participant ModelImpl as "llama_model_qwen35"
    participant Mmap as "llama-mmap.h"

    GGUF->>Loader: "Parse metadata and tensor offsets"
    Loader->>Dispatch: "Extract general.architecture"
    Dispatch->>ModelImpl: "Instantiate architecture class"
    ModelImpl->>Loader: "load_arch_hparams(ml)"
    ModelImpl->>Loader: "load_arch_tensors(ml)"
    ModelImpl->>Mmap: "Map tensor weight buffers"
```

Sources: [src/llama-model.cpp:7-10](), [src/llama-model.cpp:43-50](), [src/models/qwen35.cpp:4-117]()

---

## Architecture Detection and Registry

### Architecture identifiers

The C++ architecture enum is `llm_arch`. The GGUF metadata convention stores the string identifier under `"general.architecture"`, mapped in code via architecture registration and string conversion functions. [src/llama-arch.h:13-21](), [gguf-py/gguf/constants.py:21-28](), [conversion/qwen.py:17-20]()

Python conversion modules use decorators like `@ModelBase.register("Qwen2Model")` to map HuggingFace architecture names to GGUF model types (e.g., `gguf.MODEL_ARCH.QWEN2`). [conversion/qwen.py:49-59]()

Sources: [src/llama-arch.h:13-21](), [gguf-py/gguf/constants.py:21-28](), [conversion/qwen.py:17-59]()

### Architecture dispatch examples

| GGUF architecture name | C++ enum | Model class selected in dispatch |
|---|---|---|
| `"llama"` | `LLM_ARCH_LLAMA` | `llama_model_llama` [src/llama-model.cpp:47-48]() |
| `"qwen2"` | `LLM_ARCH_QWEN2` | `llama_model_qwen2` [src/llama-model.cpp:99-100]() |
| `"qwen35"` | `LLM_ARCH_QWEN35` | `llama_model_qwen35` [src/llama-model.cpp:115-116]() |
| `"mamba"` | `LLM_ARCH_MAMBA` | `llama_model_mamba` [src/llama-model.cpp:169-170]() |

Sources: [src/llama-model.cpp:47-170]()

### Architecture registry diagram: metadata name to code entities

Title: "GGUF Architecture Name to C++ Dispatch"

```mermaid
graph LR
    key["general.architecture"] --> name["GGUF string e.g. qwen2 or qwen35"]
    name --> registry["LLM_ARCH_NAMES mapping"]
    registry --> enum["llm_arch enum"]
    enum --> dispatch["llama_model_mapping"]
    dispatch --> qwen2Class["llama_model_qwen2"]
    dispatch --> qwen35Class["llama_model_qwen35"]
```

Sources: [gguf-py/gguf/constants.py:21-28](), [src/llama-arch.h:13-21](), [src/llama-model.cpp:43-116]()

---

## Memory Mapping and Tensor Storage

### `llama_mmap`

Memory mapping is handled via `llama-mmap.h` integration in `llama-model.cpp`, enabling direct file descriptor mapping of weight data into virtual memory for efficient zero-copy tensor evaluation. [src/llama-model.cpp:7-10]()

Sources: [src/llama-model.cpp:7-10]()

### Tensor names and roles

During model conversion and loading, tensor names are mapped between source frameworks (such as PyTorch/HuggingFace) and GGUF tensor roles (`MODEL_TENSOR`). For instance, Mixture of Experts (MoE) architectures aggregate expert tensors or map gate/up/down projections during conversion. [conversion/qwen.py:81-157](), [conversion/qwen4exp.py:130-156]()

Sources: [conversion/qwen.py:81-157](), [conversion/qwen4exp.py:130-156]()

### Tensor naming diagram: conversion-side name mapping

Title: "Source Tensor Names to GGUF Tensor Roles"

```mermaid
graph LR
    source["PyTorch Tensor Names e.g. mlp.experts.gate_up_proj"]
    source --> mod["ModelBase.modify_tensors in conversion/qwen.py"]
    mod --> role["MODEL_TENSOR roles e.g. FFN_GATE_EXP"]
    role --> gguf["GGUF Binary Tensor Storage"]
```

Sources: [conversion/qwen.py:81-132]()

---

## Architecture Registry and Hyperparameter Mapping

### GGUF metadata keys and `llm_kv`

The C++ backend defines keys through `llm_kv` enumeration matching GGUF metadata specifications. Python constants in `gguf-py/gguf/constants.py` define corresponding templates like `{arch}.block_context`, `{arch}.vocab_size`, and specialized parameters such as SSM and MoE configurations. [gguf-py/gguf/constants.py:108-135](), [src/models/qwen35.cpp:4-14]()

Sources: [gguf-py/gguf/constants.py:108-135](), [src/models/qwen35.cpp:4-14]()

### Representative metadata keys

| GGUF key template | C++ identifier | Meaning indicated by key |
|---|---|---|
| `"general.architecture"` | `LLM_KV_GENERAL_ARCHITECTURE` | Base model architecture identifier [gguf-py/gguf/constants.py:21-28]() |
| `"{arch}.vocab_size"` | `LLM_KV_VOCAB_SIZE` | Vocabulary size [gguf-py/gguf/constants.py:108-111]() |
| `"{arch}.ssm.conv_kernel"` | `LLM_KV_SSM_CONV_KERNEL` | Convolution kernel size for SSM layers [gguf-py/gguf/constants.py:135](), [src/models/qwen35.cpp:9]() |
| `"{arch}.ssm.inner_size"` | `LLM_KV_SSM_INNER_SIZE` | Inner projection size for state-space models [src/models/qwen35.cpp:10]() |
| `"{arch}.expert_count"` | `LLM_KV_EXPERT_COUNT` | Number of Mixture-of-Experts [gguf-py/gguf/constants.py:122-129]() |

Sources: [gguf-py/gguf/constants.py:21-135](), [src/models/qwen35.cpp:4-14]()

### Metadata mapping diagram: GGUF keys to C++ identifiers

Title: "GGUF Metadata Key Templates and Internal Identifiers"

```mermaid
graph LR
    ggufKey["{arch}.ssm.conv_kernel"] --> constants["Keys.LLM.SSM_CONV_KERNEL"]
    constants --> ml["llama_model_loader::get_key"]
    ml --> hp["hparams.ssm_d_conv in src/models/qwen35.cpp"]
```

Sources: [gguf-py/gguf/constants.py:135](), [src/models/qwen35.cpp:9]()

---

## Model Representation in Computation Graphs

### Architecture-specific tensor loading

Architecture implementations define block loading routines that instantiate GGML tensors for attention, normalization, FFN, and recurrent states. For example, `llama_model_qwen35::load_arch_tensors` sets up standard attention layers or gated delta net linear attention layers depending on whether a layer is recurrent. [src/models/qwen35.cpp:33-117]()

Sources: [src/models/qwen35.cpp:33-117]()

### Layer tensor diagram

Title: "Qwen3.5 Trunk and Recurrent Block Tensors"

```mermaid
graph LR
    qwen35["llama_model_qwen35::load_arch_tensors"] --> trunk["load_block_trunk"]
    trunk --> norm["attn_norm & attn_post_norm"]
    trunk --> check{"hparams.is_recr(il)"}
    check -->|False| full["Attention: qkv, wo, q_norm, k_norm"]
    check -->|True| recr["Linear Attention: wqkv, ssm_conv1d, ssm_dt, ssm_a"]
    trunk --> ffn["ffn_gate, ffn_down, ffn_up"]
```

Sources: [src/models/qwen35.cpp:33-117]()

---

## Model Loading and Representation: Overall Architecture Diagram

Title: "GGUF, Architecture Dispatch, and Model Components"

```mermaid
graph TD
    gguf["GGUF file format"] --> loader["llama_model_loader"]
    loader --> metadata["Read architecture & hyperparameters"]
    metadata --> dispatch["llama_model_mapping"]
    dispatch --> modelImpl["Concrete Model Class e.g. llama_model_qwen35"]
    modelImpl --> hparams["load_arch_hparams"]
    modelImpl --> tensors["load_arch_tensors"]
    tensors --> ggml["GGML Tensors & Computation Graph"]
    loader --> mmap["llama_mmap file mapping"]
```

Sources: [src/llama-model.cpp:7-50](), [src/models/qwen35.cpp:4-117](), [gguf-py/gguf/constants.py:10-28]()

---

# Page: Tokenization and Vocabulary

# Tokenization and Vocabulary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llama-vocab.cpp](src/llama-vocab.cpp)
- [tests/test-tokenizer-random.py](tests/test-tokenizer-random.py)

</details>



This page covers the `llama_vocab` subsystem: how vocabulary and tokenizer configuration are stored in GGUF files, the supported tokenizer algorithms (SPM/BPE/WPM/UGM), token attribute types, and the implementation of text encoding and decoding. It also discusses Unicode handling and pre-tokenizer hashes used during model conversion.

For how the vocabulary's embedding tensor is used during inference, see [Model Loading and Representation](3.2). For the Jinja chat template system that operates above tokenization, see [Chat Templates and Message Parsing](3.9).

Sources: [src/llama-vocab.cpp:1-112](), [tests/test-tokenizer-random.py:1-120]()

---

## Overview

The tokenization subsystem converts raw text strings into integer token IDs (encoding) and vice versa (detokenization). The cornerstone is the `llama_vocab` structure, which encapsulates vocabulary data and owns the tokenizer implementation. This vocabulary is loaded from the GGUF file's metadata section as part of the model loading process.

The following diagram bridges natural language text inputs to code entities within the vocabulary subsystem:

Title: Natural Language to Code Entity Mapping
```mermaid
flowchart TD
    subgraph "Natural_Language_Space"
        NL["RawTextString"]
    end

    subgraph "Metadata_Space"
        GK["GGUFFileMetadata"]
    end

    subgraph "Code_Entity_Space"
        LV["llama_vocab"]
        LT["llm_tokenizer"]
        SPM["llm_tokenizer_spm_session"]
        API["llama_tokenize"]
    end

    NL --> API
    GK --> LV
    LV --> LT
    LT --> SPM
    API --> LV
```
Sources: [src/llama-vocab.cpp:70-112](), [src/llama-vocab.cpp:1-73]()

---

## Vocabulary Data in GGUF

The vocabulary and tokenizer configuration metadata are embedded in the GGUF file's key-value section, typically under the prefix `tokenizer.ggml.*`. This metadata is authored by the conversion process (`convert_hf_to_gguf.py`) through the `GGUFWriter` utility class.

Key vocabulary-related fields in GGUF include:

| GGUF Key                      | Type         | Tokenizer(s)        | Description                                                     |
|------------------------------|--------------|---------------------|-----------------------------------------------------------------|
| `tokenizer.ggml.model`        | string       | all                 | Tokenizer algorithm name (`llama`, `gpt2`, `bert`, `t5`, `rwkv`) |
| `tokenizer.ggml.pre`          | string       | BPE                 | Pre-tokenizer variant name (e.g., `llama3`, `qwen2`)            |
| `tokenizer.ggml.tokens`       | string array | all                 | Token text, indexed by token ID                                  |
| `tokenizer.ggml.token_type`   | int32 array  | all                 | Token type per token (NORMAL, CONTROL, BYTE, etc.)              |
| `tokenizer.ggml.scores`       | float32 array| SPM, UGM            | Per-token log-probabilities or scores                            |
| `tokenizer.ggml.merges`       | string array | BPE                 | BPE merge rules expressed as `"token_a token_b"`                 |
| `tokenizer.ggml.bos_token_id` | uint32       | all                 | Beginning-of-sequence token ID                                   |
| `tokenizer.ggml.eos_token_id` | uint32       | all                 | End-of-sequence token ID                                         |
| `tokenizer.ggml.unknown_token_id` | uint32   | all                 | Unknown token ID (`<unk>`)                                       |

This metadata is critical to restore the tokenization behavior exactly as used during model training.

Sources: [src/llama-vocab.cpp:1-50](), [tests/test-tokenizer-random.py:128-154]()

---

## Tokenizer Types

The tokenizer algorithm in use is indicated by the `tokenizer.ggml.model` metadata field and determines the tokenization methodology.

| GGUF Model String | Tokenizer Algorithm               | Representative Models                   |
|-------------------|----------------------------------|-----------------------------------------|
| `llama`           | SentencePiece Model (SPM) (score-based BPE) | LLaMA 1/2, Mistral v0.1, Phi-3         |
| `gpt2`            | Byte Pair Encoding (BPE)          | LLaMA 3, Qwen, DeepSeek, GPT-2          |
| `bert`            | WordPiece Model (WPM)             | BERT, Jina-v2-en                     |
| `t5`              | Unigram Language Model (UGM)      | T5                                  |
| `rwkv`            | Greedy longest-match trie         | RWKV                                |
| `tekken`          | Mistral-specific BPE              | Mistral v3, Tekken                    |

Sources: [src/llama-vocab.cpp:70-280]()

---

### SentencePiece (SPM)

SentencePiece tokenizer is implemented primarily by the `llm_tokenizer_spm_session` class, which uses a priority queue to iteratively merge byte pairs into tokens based on frequency scores [src/llama-vocab.cpp:109-136]().

Steps in SPM tokenization:

1. The input text is split into UTF-8 characters, each represented as an `llm_symbol` node linked by prev/next indices [src/llama-vocab.cpp:113-126]().
2. Adjacent symbol pairs are scored if they represent tokens in the vocabulary, and these bigrams are inserted into a max-priority queue [src/llama-vocab.cpp:128-132]().
3. The top-scoring bigrams are merged into larger symbols iteratively until no further merges produce known tokens [src/llama-vocab.cpp:134-162]().
4. Remaining symbols with no corresponding token are split recursively into byte-level tokens [src/llama-vocab.cpp:172-202]().

Key functions of interest are `tokenize()`, `try_add_bigram()`, and `resegment()` within `llm_tokenizer_spm_session` in [src/llama-vocab.cpp:112-202]().

Sources: [src/llama-vocab.cpp:109-223]()

---

### Byte Pair Encoding (BPE)

Byte Pair Encoding uses merge tables (`tokenizer.ggml.merges`) for deterministic token merges precomputed during tokenization creation.

The BPE tokenizer works by initially segmenting input text using regular expression patterns before repeatedly merging token pairs as defined in the merges table.

Sources: [src/llama-vocab.cpp:70-110]()

---

### WordPiece Model (WPM)

WordPiece operates by greedily matching the longest prefix substring in the vocabulary for each step of encoding. It provides a deterministic segmentation approach used mostly in BERT-type models.

WPM tokenization uses trie or hash-based lookup (`naive_trie`) and longest-prefix search (`get_longest_prefix`) to find tokens [src/llama-vocab.cpp:29-52]().

Sources: [src/llama-vocab.cpp:29-64]()

---

### Unigram Language Model (UGM)

UGM tokenization, typically employed by T5 models, uses a probabilistic model selecting a token sequence that maximizes the probability (computed via Viterbi dynamic programming) based on token scores.

Sources: [src/llama-vocab.cpp:1-24]()

---

## Pre-tokenizer Types

Pre-tokenizers split raw input text before the main tokenization algorithm is applied. Different tokenizers use different pre-tokenizers to optimize their tokenization.

Pre-tokenizer variants are stored as metadata strings under `tokenizer.ggml.pre` and determine regex-based splitting rules applied prior to encoding.

Sources: [src/llama-vocab.cpp:70-110]()

---

## Token Attributes and Types

Tokens carry attribute metadata to describe their role or treatment during tokenization or inference. The `TokenType` enum lists core token attribute types such as NORMAL, UNKNOWN, CONTROL, USER_DEFINED, and BYTE [src/llama-vocab.cpp:1-73]().

The `llama_vocab` structure reads and stores token types from GGUF for quick access and filtering.

Sources: [src/llama-vocab.cpp:1-73]()

---

## The `llama_vocab` System

`llama_vocab` encapsulates the vocabulary and the tokenizer implementation:

- Stores tokens, their string representations, types, and scores.
- Holds special tokens such as BOS (beginning of sequence), EOS (end of sequence), and UNK (unknown).
- Owns one of multiple tokenizer instances (derived from `llm_tokenizer` abstract base) depending on the tokenizer algorithm [src/llama-vocab.cpp:70-74]().
- Provides APIs for encoding (`llama_tokenize`) and decoding (`llama_detokenize`) text [tests/test-tokenizer-random.py:100-117]().

Primary C++ classes forming this subsystem include:

Title: Vocabulary Subsystem Architecture
```mermaid
classDiagram
    class llama_vocab {
        +vector~token_data~ id_to_token
        +unordered_map~string_id~ token_to_id
        +llama_token special_bos_id
        +llama_token special_eos_id
        +llama_token special_unk_id
        +unique_ptr~llm_tokenizer~ tokenizer
    }

    class llm_tokenizer {
        <<abstract>>
    }

    class llm_tokenizer_spm_session {
        +tokenize(text: string, output: vector~llama_token~)
        -resegment(symbol: llm_symbol, output: vector~llama_token~)
        -try_add_bigram(left: int, right: int)
    }

    class naive_trie {
        +insert(key: char[], len: int, value: int)
        +get_longest_prefix(key: char[], len: int)
        +traverse(c: char)
    }

    llama_vocab --> llm_tokenizer : owns
    llm_tokenizer <|-- llm_tokenizer_spm_session
    llm_tokenizer_spm_session ..> llm_symbol : uses
    llm_tokenizer_spm_session ..> llm_bigram_spm : queue
```
Sources: [src/llama-vocab.cpp:29-108]()

---

## Unicode Handling

Unicode support is critical for tokenization of multilingual text. `llama.cpp` includes utilities for robust UTF-8 and Unicode handling:

- Byte-length and code point decoding routines located in `src/unicode.cpp` [src/llama-vocab.cpp:8-8]().
- Mapping raw byte values to UTF-8 encoded string representations.

This infrastructure enables tokenizers like SPM to correctly segment texts containing characters across various languages, emoji, and symbols.

Sources: [src/llama-vocab.cpp:8-8]()

---

## Vocabulary Conversion and Pre-tokenizer Hashes

When converting models to GGUF format, tokenizer configurations are extracted and converted with care:

- Special tokens such as BOS, EOS, UNK, and PAD are identified and stored in GGUF metadata.
- The tokenizer algorithm and pre-tokenizer variant name (`tokenizer.ggml.model` and `tokenizer.ggml.pre`) are recorded.
- The tokens list, merge rules, and token scores are serialized using `GGUFWriter`.
- Pre-tokenizer fingerprint hashes are used to verify and version pre-tokenizer variants across model updates.

Sources: [src/llama-vocab.cpp:1-50]()

---

## Summary

The tokenization and vocabulary subsystem in `llama.cpp` is centered around the `llama_vocab` structure which loads tokenizer configuration from GGUF metadata and delegates to one of several tokenizer implementations:

- SentencePiece (SPM) — merges byte sequences via score-based priority queue [src/llama-vocab.cpp:91-168]().
- Byte Pair Encoding (BPE) — lookup with rank-ordered merges.
- WordPiece Model (WPM) — longest prefix greedy match searches [src/llama-vocab.cpp:29-52]().
- Unigram Language Model (UGM) — probabilistic Viterbi-based token sequence selection.

Unicode is properly handled enabling multilingual input tokenization. Token types and attributes provide flexible control for token filtering and processing.

Sources: [src/llama-vocab.cpp:1-223]()

---

## Appendix: Vocabulary and Tokenization Data Flow

The following diagram bridges natural language input space to internal code execution entities during the tokenization pipeline:

Title: Tokenization Data Pipeline
```mermaid
flowchart LR
    subgraph "Natural_Language_Space"
        A["RawTextUTF8Input"]
    end

    subgraph "Code_Entity_Space"
        B["PreTokenizer"]
        C["llm_tokenizer"]
        D["llama_token"]
        E["llama_vocab"]
        F["TokenEmbeddingLookup"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```
Sources: [src/llama-vocab.cpp:70-112]()

---

## References and Sources

- [src/llama-vocab.cpp:1-223]()
- [src/llama-vocab.h:1-77]()
- [tests/test-tokenizer-random.py:1-154]()
- [src/unicode.h:1-111]()

---

# Page: Inference Context and Orchestration

# Inference Context and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-cparams.h](src/llama-cparams.h)
- [src/models/clef.cpp](src/models/clef.cpp)
- [src/models/clover-moe.cpp](src/models/clover-moe.cpp)
- [src/models/delta-net-base.cpp](src/models/delta-net-base.cpp)
- [src/models/kimi-linear.cpp](src/models/kimi-linear.cpp)
- [src/models/models.h](src/models/models.h)
- [src/models/qwen35moe.cpp](src/models/qwen35moe.cpp)

</details>



This page documents the `llama_context` class (`[src/llama-context.h:45]()`), its lifecycle, parameter management, and how it orchestrates model inference including the decode/encode pipeline. The inference context is the core runtime environment managing memory, computation scheduling, batch processing, and interaction with the loaded model.

For related information, see:

- **Model Loading and Representation [3.2]()** for `llama_model` lifecycle and data structures.
- **Batch Processing Pipeline [3.5]()** for batching subsystems (`llama_batch`, `llama_ubatch`) (`[src/llama-batch.h:17]()`).
- **Memory Management and KV Cache [3.6]()** for caching and memory allocation (`[src/llama-memory.h:104]()`).
- **Computation Graph Building [3.7]()** for graph construction and reuse (`[src/llama-graph.h]()`).
- **Token Sampling and Generation [3.8]()** for sampling strategies (`[src/llama-sampler.h]()`).

Sources: `[src/llama-context.h:45-51]`, `[src/llama-context.cpp:169-188]()`

---

## Overview and Architecture

The `llama_context` class (`[src/llama-context.h:45]()`) encapsulates all state and resources required to perform inference on one or multiple sequences with a given loaded model. It manages the lifecycle from input batch preparation, memory and KV cache allocation, graph compilation, execution scheduling, to output extraction and sampling (`[src/llama-context.cpp:169-188]()`).

### Key Responsibilities

- **Parameter Management**: Merges user-supplied context parameters (`llama_context_params`) with static model hyperparameters (`llama_hparams`) to create an internal inference parameters structure (`llama_cparams`) (`[src/llama-context.cpp:169-188]()`, `[src/llama-cparams.h:10-76]()`).
- **Resource Orchestration**: Owns the batch allocator (`llama_batch_allocr`) for splitting and sanitizing input into micro-batches (`[src/llama-context.cpp:176-177]()`, `[src/llama-batch.h:17]()`), a polymorphic memory interface (`llama_memory_i`) used by various memory systems including the KV cache (`[src/llama-memory.h:20-120]()`), and the backend scheduler (`ggml_backend_sched_t`) for asynchronous computation (`[src/llama-context.h:66]()`).
- **Graph Execution**: Builds or reuses `llm_graph_result` objects representing computation graphs for sub-batches (ubatches), manages inputs, executes graphs asynchronously, and processes outputs (`[src/llama-context.h:157-162]()`).
- **Adapter Coordination**: Manages LoRA adapter sets and control vectors (`cvec`), enabling dynamic modification of model weights during inference (`[src/llama-context.cpp:173-174]()`, `[src/llama-context.h:142-152]()`).
- **Output Management**: Provides buffers to retrieve logits, embeddings, sampled tokens, and other outputs after computation (`[src/llama-context.h:84-107]()`).

### Structural Diagram

Title: "llama_context Structural Components"

```mermaid
graph TB
    subgraph "Public_API_Layer"
        API["llama_context_opaque"]
    end

    subgraph "Context_Core"
        CTX["llama_context"]
        CPARAMS["llama_cparams"]
        MODEL_REF["llama_model"]
    end

    subgraph "Resource_Management"
        SCHED["ggml_backend_sched_t"]
        MEMORY["llama_memory_i"]
        BALLOC["llama_batch_allocr"]
    end

    subgraph "Computation_State"
        GRAPHS["llm_graph_result"]
        OUTPUTS["logits_embeddings_buffers"]
    end

    subgraph "Adapters"
        LORA["llama_adapter_loras"]
        CVEC["llama_adapter_cvec"]
    end

    API --> CTX
    CTX --> CPARAMS
    CTX --> MODEL_REF
    CTX --> SCHED
    CTX --> MEMORY
    CTX --> BALLOC
    CTX --> GRAPHS
    CTX --> OUTPUTS
    CTX --> LORA
    CTX --> CVEC
```

Sources: `[src/llama-context.h:45-141]`, `[src/llama-context.cpp:169-188]()`

---

## Context Parameters

The `llama_context` constructor deeply initializes the inference context by merging user input parameters with the model’s hyperparameters. It enforces constraints like maximum number of sequences (`n_seq_max`), and applies scaling rules for rotary positional embeddings (RoPE) and YaRN factors (`[src/llama-context.cpp:169-188]()`, `[src/llama-cparams.h:10-76]()`).

Key processed parameters include:

| Parameter | Type | Description | Code Reference |
| :---------------------- | :--------- | :-------------------------------------------------------------------------- | :--------------------------- |
| `n_ctx` | `uint32_t` | Context window size; defaults to the model's training context if 0 | `[src/llama-cparams.h:10-11]()` |
| `n_batch` | `uint32_t` | Logical tokens processed per batch | `[src/llama-cparams.h:13]()` |
| `n_ubatch` | `uint32_t` | Micro-batch chunk size for graph execution | `[src/llama-cparams.h:14]()` |
| `n_seq_max` | `uint32_t` | Maximum sequences supported concurrently | `[src/llama-cparams.h:15]()` |
| `n_threads`, `n_threads_batch` | `int32_t` | Threads count for inference and batching | `[src/llama-cparams.h:19-20]()` |
| `rope_freq_base`, `rope_freq_scale` | `float` | RoPE frequency base and scale factors for dynamic positional embeddings | `[src/llama-cparams.h:24-25]()` |
| `ctx_type` | `enum` | Context type (default or MTP) affecting graph structure | `[src/llama-cparams.h:65]()` |
| `offload_kqv` | `bool` | Whether key/query/value offloading is enabled | `[src/llama-cparams.h:39]()` |
| `embeddings` | `bool` | Whether to output embeddings | `[src/llama-cparams.h:35]()` |

### Parameter Initialization Pipeline

Title: "Parameter Merging and Validation Pipeline"

```mermaid
graph TB
    USER_PARAMS["llama_context_params"]
    MODEL_HPARAMS["llama_hparams"]

    USER_PARAMS --> MERGE["merge_user_and_model_params"]
    MODEL_HPARAMS --> MERGE

    MERGE --> VALIDATE["validate_sequence_thread_limits"]
    VALIDATE --> ROPE["configure_rope_frequency_base_and_scale"]
    VALIDATE --> YARN["compute_yarn_extension_and_attention_factors"]

    ROPE --> CPARAMS["llama_cparams"]
    YARN --> CPARAMS
```

Sources: `[src/llama-context.cpp:169-188]`, `[src/llama-cparams.h:10-76]()`

---

## Inference Orchestration

The `llama_context` orchestrates execution by transforming a logical batch of tokens and sequences into model outputs. It manages batching, memory updates, graph building/reuse, backend scheduling, and output stitching (`[src/llama-context.h:157-168]()`).

### Decode and Encode Pipeline

- The core client-facing entry points for inference are the `decode()` and `encode()` methods which process a `llama_batch_ext` or `llama_batch` representing tokens or embeddings (`[src/llama-context.h:163-168]()`).
- The batch allocator (`llama_batch_allocr`) sanitizes and prepares input into micro-batches (`llama_ubatch`) (`[src/llama-context.cpp:176-177]()`, `[src/llama-batch.h:17]()`).
- The memory interface (`llama_memory_i`) splits the batch into micro-batches, prepares KV cache slots, and maintains memory state through a `llama_memory_context_i` instance (`[src/llama-memory.h:27-28]()`).
- For each micro-batch, the `process_ubatch()` method is invoked to either reuse or build a new computation graph and execute asynchronously (`[src/llama-context.h:157-162]()`).

### Execution Sequence Diagram

Title: "Inference Execution Sequence"

```mermaid
sequenceDiagram
    participant User
    participant CTX as llama_context
    participant BALLOC as llama_batch_allocr
    participant MEMORY as llama_memory_i
    participant MCtx as llama_memory_context_i
    participant GRAPH_PROC as process_ubatch

    User->>CTX: decode(llama_batch_ext)
    CTX->>BALLOC: init(llama_batch_ext)
    CTX->>MEMORY: init_batch(balloc, n_ubatch, embd_all)
    MEMORY-->>CTX: llama_memory_context_ptr (MCtx)

    loop While MCtx->next()
        CTX->>MCtx: apply() memory updates for current ubatch
        CTX->>GRAPH_PROC: process_ubatch(ubatch, gtype, mctx)
        GRAPH_PROC->>GRAPH_PROC: Build or reuse computation graph
        GRAPH_PROC->>GRAPH_PROC: Set input tensors (tokens, pos, embeddings)
        GRAPH_PROC->>GRAPH_PROC: Schedule backend compute (async)
        GRAPH_PROC-->>CTX: llm_graph_result
    end

    CTX-->>User: return inference status
```

Sources: `[src/llama-context.h:157-168]`, `[src/llama-memory.h:20-30]()`

---

### The `process_ubatch()` Core Kernel

The `process_ubatch()` method executes the core processing step for each micro-batch (`llama_ubatch`). Its workflow includes:

- Applying the memory context to update KV cache and memory structures before computation (`mctx->apply()`) (`[src/llama-context.h:157-162]()`).
- Checking if an existing compatible computation graph can be reused for this ubatch to improve efficiency (`[src/llama-context.h:157-162]()`).
- Setting input tensors like tokens, positional embeddings, attention masks, and optionally hidden states using polymorphic input wrappers (`[src/llama-context.h:157-162]()`, `[src/llama-graph.h]()`).
- Scheduling asynchronous graph execution through `ggml_backend_sched_t` with possible parallelism and batching.
- Post-processing results by copying logits, embeddings, and other intermediate outputs into reusable output buffers (`[src/llama-context.h:84-95]()`).

### Logical Flow Diagram for `process_ubatch()`

Title: "process_ubatch Logical Flow"

```mermaid
graph TB
    S["process_ubatch"] --> APPLY["mctx_apply_memory_updates"]
    APPLY --> REUSE{"can_reuse_existing_graph"}
    REUSE -->|Yes| SET_IN["set_input_tensors_tokens_pos_masks"]
    REUSE -->|No| BUILD["build_architecture_graph"]
    BUILD --> SET_IN
    SET_IN --> COMPUTE["schedule_compute_ggml_backend_sched"]
    COMPUTE --> COPY["copy_results_to_output_buffers"]
    COPY --> DONE["return_llm_graph_result_pointer"]
```

Sources: `[src/llama-context.h:157-162]`, `[src/llama-context.cpp:1-50]()`

---

## State and Adapter Management

### LoRA Adapters and Control Vectors

- The context manages sets of LoRA adapters dynamically modulating model weights at different layers. These are stored in `llama_adapter_loras` objects owned per context (`[src/llama-context.cpp:174]()`).
- Control vectors (`cvec`), held in `llama_adapter_cvec`, can be set or updated dynamically via `set_adapter_cvec()` to inject activation-level modification signals used in adapter or inference-time control (`[src/llama-context.h:146-152]()`, `[src/llama-context.cpp:173]()`).

### State Serialization

- The runtime state including RNG, KV cache, logits, and LoRA adapters is serializable for checkpointing or resumption:
  - `state_get_size()`, `state_get_data()`, `state_set_data()` handle full context serialization (`[src/llama-context.h:174-177]()`).
  - Sequence-specific save/load methods enable fine-grained state management by sequence ID (`[src/llama-context.h:178-182]()`).

Sources: `[src/llama-context.h:142-205]`, `[src/llama-context.cpp:173-174]()`

---

## Code Entity Space Mapping

### Conceptual Systems to Implementation

This diagram bridges Natural Language concepts to concrete code entities in `llama.cpp`:

Title: "Natural Language Space to Code Entity Space"

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Tokens["Input Tokens"]
        KVCache["KV Cache Management"]
        Inference["Inference Pipeline"]
        Scheduler["Compute Scheduler"]
    end

    subgraph "Code_Entity_Space"
        llama_batch["llama_batch_ext"]
        llama_kv_cache["llama_kv_cache"]
        ctx_decode["llama_context::decode"]
        ggml_sched["ggml_backend_sched_t"]
        graph_input["llm_graph_input_i"]
    end

    Tokens -.-> llama_batch
    KVCache -.-> llama_kv_cache
    Inference -.-> ctx_decode
    Scheduler -.-> ggml_sched

    ctx_decode --> llama_kv_cache
    ctx_decode --> graph_input
    graph_input --> ggml_sched
```

Sources: `[src/llama-context.h:163-168]`, `[src/llama-graph.h]()`

---

### `process_ubatch()` Input Orchestration

Illustrates how `process_ubatch()` coerces the `llama_ubatch` input data into backend GGML tensors via various graph input structures:

Title: "process_ubatch Input Orchestration"

```mermaid
graph LR
    subgraph "llama_context_Orchestration"
        PU["process_ubatch"]
    end

    subgraph "llm_graph_input_Classes"
        EmbdIn["llm_graph_input_embd"]
        PosIn["llm_graph_input_pos"]
        AttnTempIn["llm_graph_input_attn_temp"]
        PosBucketIn["llm_graph_input_pos_bucket"]
        EmbdHIn["llm_graph_input_embd_h"]
    end

    subgraph "GGML_Tensors"
        TokensT["tokens_ggml_tensor"]
        PosT["pos_ggml_tensor"]
        AttnScaleT["attn_scale_ggml_tensor"]
        PosBucketT["pos_bucket_ggml_tensor"]
        HT["h_ggml_tensor"]
    end

    PU --> EmbdIn
    PU --> PosIn
    PU --> AttnTempIn
    PU --> PosBucketIn
    PU --> EmbdHIn

    EmbdIn --> TokensT
    PosIn --> PosT
    AttnTempIn --> AttnScaleT
    PosBucketIn --> PosBucketT
    EmbdHIn --> HT
```

Sources: `[src/llama-context.h:157-162]`, `[src/llama-graph.h]()`

---

# Summary

The `llama_context` encapsulates the entire inference state and flow within `llama.cpp`. It integrates batch input handling, KV cache and memory management, graph construction and reuse, backend scheduler orchestration, and output extraction. Its lifecycle spans from parameter initialization through stepwise decode/encode calls, enabling scalable, efficient processing of multiple sequences and diverse model architectures. The polymorphic design around memory and graph inputs allows seamless support for adapter layers, fused operations, and evolving model features.

Sources: `[src/llama-context.cpp:169-188]`, `[src/llama-context.h:45-213]()`

---

# Page: Batch Processing Pipeline

# Batch Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-cparams.h](src/llama-cparams.h)
- [src/models/clef.cpp](src/models/clef.cpp)
- [src/models/clover-moe.cpp](src/models/clover-moe.cpp)
- [src/models/delta-net-base.cpp](src/models/delta-net-base.cpp)
- [src/models/kimi-linear.cpp](src/models/kimi-linear.cpp)
- [src/models/models.h](src/models/models.h)
- [src/models/qwen35moe.cpp](src/models/qwen35moe.cpp)
- [tools/server/server-context.cpp](tools/server/server-context.cpp)
- [tools/server/server-queue.cpp](tools/server/server-queue.cpp)
- [tools/server/server-queue.h](tools/server/server-queue.h)

</details>



## Purpose and Scope

This page covers the batch processing pipeline in `llama.cpp`: how external input batches are represented (`llama_batch_ext`), validated and flattened by the batch allocator (`llama_batch_allocr`), split into micro-batches (`llama_ubatch`), and consumed by `llama_context` during `decode`/`encode`. It also covers how mixed token/embedding rows, multi-section positions (M-RoPE), and sequence-set tracking enable continuous batching and parallel decoding.

Core symbols:

- `llama_batch_ext` — the extended input batch (tokens and/or embeddings, positions, seq IDs, output flags) [src/llama-batch.h:99-125]()
- `llama_batch_allocr` — validator, flattener, and splitter [src/llama-batch.h:13-15]()
- `llama_ubatch` — the micro-batch passed to graph building [src/llama-batch.h:17-86]()
- `llama_context::decode` / `encode` / `process_ubatch` — the consumer loop [src/llama-context.h:148-160]()

For graph construction see [3.7 Computation Graph Building](); for KV/memory internals see [3.6 Memory Management and KV Cache](); for the overall lifecycle see [3.4 Inference Context and Orchestration]().

Sources: [src/llama-batch.h:1-17](), [src/llama-batch.cpp:1-26](), [src/llama-context.h:142-149](), [src/llama-context.cpp:1-24]()

---

## `llama_batch_ext`: The Input Batch

`llama_batch_ext` is the public-facing batch container. It holds a vector of `token` entries plus flat `embd` and `state` buffers [src/llama-batch.h:99-128](). Each entry carries an id, an optional embedding offset, optional state offset, an output flag, a decision order, a set of sequence IDs, and `GGML_MROPE_SECTIONS` positions [src/llama-batch.h:113-124]().

Diagram: "Batch Container Code Entity Mapping"
```mermaid
graph TB
    subgraph CodeEntitySpace
        BE["struct llama_batch_ext"]
        NTM["size_t n_tokens_max"]
        NEI["size_t n_embd_inp"]
        NEIE["size_t n_embd_inp_enc"]
        NES["size_t n_embd_state"]
        NSM["llama_seq_id n_seq_max"]
        MEM["llama_memory_i * mem"]
        NV["llama_token n_vocab"]
        TOKS["std::vector<token> tokens"]
        EMBD["std::vector<float> embd"]
        STATE["std::vector<float> state"]
        TOK["struct token (id, has_embd, embd_off)"]
    end
    BE --> NTM
    BE --> NEI
    BE --> NEIE
    BE --> NES
    BE --> NSM
    BE --> MEM
    BE --> NV
    BE --> TOKS
    BE --> EMBD
    BE --> STATE
    TOKS --> TOK
    TOK -->|embd_off| EMBD
    TOK -->|state_off| STATE
```

*Diagram: `llama_batch_ext` layout bridging code structures in `src/llama-batch.h`*

| Field | Role |
|---|---|
| `n_tokens_max` | Capacity bound for `tokens` [src/llama-batch.h:100]() |
| `n_embd_inp` / `n_embd_inp_enc` | Decoder vs encoder embedding row width (encoder used e.g. for eagle3/dflash features) [src/llama-batch.h:101-102]() |
| `n_embd_state` | Width of optional carried hidden state (MTP), 0 if unused [src/llama-batch.h:103]() |
| `n_seq_max` | Maximum concurrent sequence IDs [src/llama-batch.h:104]() |
| `mem` | Memory used for position inference [src/llama-batch.h:105]() |
| `tokens[i].pos` | `GGML_MROPE_SECTIONS` positions per entry, default `{0,0,0,0}` [src/llama-batch.h:123]() |
| `tokens[i].decision_order` | Ordering hint used by sampling/output selection [src/llama-batch.h:121]() |

Construction and mutation go through `add_token`, `add_seq`, `set_token_id`, `set_token_embd`, `set_token_state`, `set_token_pos`, `set_output`, and `set_decision_order` [src/llama-batch.h:143-154](). An embedding-based entry is recorded via `has_embd`/`embd_off`, and the row width is latched in `n_embd` by the first `set_token_embd` [src/llama-batch.h:111-116]().

Sources: [src/llama-batch.h:99-154]()

---

## `llama_batch_allocr`: Validation and Flattening

`llama_batch_allocr::init` consumes a `llama_batch_ext` and produces flat internal arrays [src/llama-batch.h:13-15](), [src/llama-batch.cpp:28-31](). Its steps:

1. **Classify entries.** Each entry is token-only, embd-only, or both. Entries with neither are rejected; all entries must agree on state-embedding presence; "both" entries cannot mix with others [src/llama-batch.cpp:58-98]().
2. **Mixed-batch gate.** A batch with both token-only and embd-only rows is rejected unless the allocator was constructed with `allow_mixed` [src/llama-batch.cpp:100-105]().
3. **Token array.** Token IDs are bounds-checked against `n_vocab`; embd-only slots get a placeholder `0` [src/llama-batch.cpp:121-135]().
4. **Embedding array.** For mixed batches, rows are copied per-slot into a zeroed `n_tok*n_embd` buffer; otherwise the whole `embd` vector is copied [src/llama-batch.cpp:137-147]().
5. **Positions.** Stored section-major: `pos[j*n_tok + i]`. Token entries expand `[p]` to `[p,p,p,0]` for M-RoPE; embd entries use their `pos` as-is [src/llama-batch.cpp:166-178]().
6. **Sequence IDs.** Flattened into `seq_id_data`, with `n_seq_id[i]` and `seq_id[i]` pointers; each ID is checked against `n_seq_max` [src/llama-batch.cpp:184-206]().
7. **Output flags.** Copied from `tokens[i].output`. With `output_all`, a warning is emitted when some rows are not outputs.

Diagram: "Validation Flow in Allocator"
```mermaid
sequenceDiagram
    participant Ctx as "llama_context"
    participant Alloc as "llama_batch_allocr::init"
    participant Vocab as "llama_vocab"

    Ctx->>Alloc: init(batch_ext, vocab, output_all)
    Alloc->>Alloc: classify token/embd/both entries, check state presence
    Alloc->>Alloc: reject mixed when allow_mixed is false
    Alloc->>Vocab: bounds check token ids (n_vocab)
    Alloc->>Alloc: build token_vec, embd_vec (per-slot copy if mixed)
    Alloc->>Alloc: build pos (section-major, M-RoPE expansion)
    Alloc->>Alloc: build n_seq_id / seq_id from seq_id_data, check n_seq_max
    Alloc->>Alloc: build output flags, warn on output_all mismatch
    Alloc-->>Ctx: true or false
```

*Diagram: Validation flow in `llama_batch_allocr::init`*

Sources: [src/llama-batch.cpp:28-211](), [src/llama-batch.h:13-15]()

---

## Splitting into `llama_ubatch`

After flattening, the allocator yields `llama_ubatch` micro-batches. The header declares three splitting strategies, with their parameters:

Diagram: "Splitting Strategy Hierarchy"
```mermaid
graph TD
    BA["llama_batch_allocr"]
    SS["split_simple(n_ubatch)"]
    SE["split_equal(n_ubatch, sequential, n_keep_tail)"]
    SQ["split_seq(n_ubatch)"]
    BA --> SS
    BA --> SE
    BA --> SQ
    SS --> D1["contiguous_chunks_original_order"]
    SE --> D2["near_equal_chunks_optional_sequential"]
    SQ --> D3["one_sequence_set_per_ubatch"]
```

*Diagram: Splitting strategies declared on `llama_batch_allocr`*

- `split_simple` — contiguous chunks of at most `n_ubatch` tokens.
- `split_equal` — balanced chunks; `sequential` preserves token order, `n_keep_tail` reserves trailing tokens.
- `split_seq` — groups by sequence set so each `llama_ubatch` holds one set, used for stream-per-sequence KV layouts.

Splitting is driven from the memory side (`llama_memory_i::init_batch`), which receives the allocator and `n_ubatch` and returns a memory context that yields ubatches [src/llama-memory.h:120-123]().

Sources: [src/llama-batch.h:13-15](), [src/llama-memory.h:120-123]()

---

## `llama_ubatch`: The Micro-batch

`llama_ubatch` is intentionally lightweight: it holds raw pointers into either owned storage (`data`, a `std::shared_ptr<data_t>`) or external non-owning buffers [src/llama-batch.h:17-85]().

Diagram: "Micro Batch Structure Code Entity Mapping"
```mermaid
graph TB
    subgraph CodeEntitySpace
        UB["struct llama_ubatch"]
        NT["uint32_t n_tokens"]
        NST["uint32_t n_seq_tokens"]
        NS["uint32_t n_seqs"]
        NSU["uint32_t n_seqs_unq"]
        NP["uint32_t n_pos"]
        TK["llama_token * token"]
        EM["float * embd"]
        ES["float * embd_state"]
        PS["llama_pos * pos"]
        NSI["int32_t * n_seq_id"]
        SI["llama_seq_id ** seq_id"]
        SIU["llama_seq_id * seq_id_unq"]
        SX["int32_t * seq_idx"]
        OU["int8_t * output"]
        TY["int8_t * type"]
        DO["int32_t * decision_order"]
        DP["std::shared_ptr<data_t> data"]
    end
    UB --> NT
    UB --> NST
    UB --> NS
    UB --> NSU
    UB --> NP
    UB --> TK
    UB --> EM
    UB --> ES
    UB --> PS
    UB --> NSI
    UB --> SI
    UB --> SIU
    UB --> SX
    UB --> OU
    UB --> TY
    UB --> DO
    UB --> DP
```

*Diagram: `llama_ubatch` fields in `src/llama-batch.h`*

Notable behaviors:

- `is_mixed()` is true when `type` is non-null; `type[i]` is 0 for token rows and 1 for embd rows [src/llama-batch.h:33-35](). Consumers such as `ASSERT_EMBD_OR_TOKEN` reject mixed ubatches where only one kind is supported [src/llama-batch.h:88]().
- `is_pos_2d()` is true when `n_pos >= 3`, used for M-RoPE vision positions [src/llama-batch.h:27-30]().
- `equal_seqs()` reads `b_equal_seqs`, which marks uniform sequence layout [src/llama-batch.h:18-20]().
- `batch_idxs` in `data_t` maps each ubatch row back to its original batch index, used when returning outputs [src/llama-batch.h:77]().

Sources: [src/llama-batch.h:17-86]()

---

## Consumption in `llama_context`

`llama_context` owns a `llama_batch_allocr` (constructed with `n_pos_per_embd` and `allow_mixed` set when the architecture supports mixed batches and the context type is default) [src/llama-context.cpp:188](). The decode path:

Diagram: "Decode Loop Execution Flow"
```mermaid
sequenceDiagram
    participant User as "caller"
    participant Ctx as "llama_context::decode"
    participant Alloc as "balloc: llama_batch_allocr"
    participant Mem as "llama_memory_i::init_batch"
    participant MCtx as "llama_memory_context_i"
    participant PU as "llama_context::process_ubatch"

    User->>Ctx: decode(llama_batch_ext)
    Ctx->>Alloc: init(batch, vocab, output_all)
    Ctx->>Mem: init_batch(balloc, n_ubatch, embd_all)
    Mem-->>Ctx: mctx
    loop each ubatch
        Ctx->>MCtx: get_ubatch()
        Ctx->>PU: process_ubatch(ubatch, gtype, mctx, ret)
        Ctx->>MCtx: next()
    end
    Ctx-->>User: status
```

*Diagram: Decode loop across `llama_context`, `llama_batch_allocr`, and memory*

`process_ubatch` applies the memory context, builds/reuses a graph, and computes the ubatch; it returns `nullptr` only on failure, with status in `ret` [src/llama-context.h:148-152]().

Sources: [src/llama-context.cpp:174-188](), [src/llama-context.h:148-152](), [src/llama-memory.h:120-123]()

---

## Mixed Rows in Graph Inputs

When a ubatch is mixed, `llm_graph_input_embd::set_input` gathers token ids and their slots into `mixed_tokens`/`mixed_slots`, copies embedding rows into `mixed_embd`, and fills `scale_rows` with `scale_tok` for token rows and `1.0` for embd rows [src/llama-graph.cpp:132-182](). `llm_graph_n_tok_rows` returns the number of token rows, used to size `mixed_tokens` for graph reuse [src/llama-graph.cpp:185-194]().

Sources: [src/llama-graph.cpp:132-194](), [src/llama-graph.h:136-156]()

---

## Continuous Batching and Parallel Decoding

- **Sequence tracking.** `seq_id_unq` and `seq_idx` identify unique sequence sets in a ubatch, enabling per-sequence pooled outputs and mapping sequences to KV streams [src/llama-batch.h:47-49]().
- **Dynamic sequence edits.** Memory-level operations (`seq_add`, `seq_rm`, `seq_cp`) let sequences grow, shrink, or fork between batches without re-initializing the context [src/llama-memory.h:141-146]().
- **Heterogeneous positions.** `n_pos` supports M-RoPE and 2D image positions in the same batch [src/llama-batch.h:22-30]().
- **Heterogeneous inputs.** Mixed ubatches allow tokens and embeddings (e.g., MTP hidden state through `state`/`embd_state`) to co-exist [src/llama-batch.h:52-54]().

Sources: [src/llama-batch.h:22-54](), [src/llama-batch.h:99-124](), [src/llama-memory.h:141-146]()

---

## Summary

The pipeline turns external `llama_batch_ext` inputs into validated, flattened arrays through `llama_batch_allocr::init`, splits them into `llama_ubatch` micro-batches via memory-driven strategies (`split_simple`, `split_equal`, `split_seq`), and feeds them to `llama_context::process_ubatch` one at a time. Mixed token/embedding rows, multi-section positions, and per-sequence tracking let the same mechanism serve continuous batching, parallel decoding, and multimodal/MTP workloads.

Sources: [src/llama-batch.h:1-85](), [src/llama-batch.cpp:28-211](), [src/llama-context.h:148-152](), [src/llama-context.cpp:174-188](), [src/llama-graph.cpp:132-194](), [src/llama-memory.h:120-146]()

---

# Page: Memory Management and KV Cache

# Memory Management and KV Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-openvino.yml](.github/workflows/build-openvino.yml)
- [ci/run.sh](ci/run.sh)
- [conversion/base.py](conversion/base.py)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-model.h](src/llama-model.h)
- [tests/test-kv-cache.cpp](tests/test-kv-cache.cpp)
- [tests/test_kv_cache_scales.py](tests/test_kv_cache_scales.py)

</details>



## Purpose and Scope

This page explains the memory management system in `llama.cpp`, focusing on key-value (KV) cache mechanisms, recurrent and hybrid memory models, Independent Sliding Window Attention (ISWA), DeepSeek V4 (DSV4) compressed caches, and state save/restore processes. This subsystem maintains all necessary model state across inference steps, such as attention keys/values, recurrent states, compressed caches, and supports complex batching workflows.

The scope includes:
- Abstract memory interface and main implementations (`llama_kv_cache` `[src/llama-kv-cache.h:20-20]()`, `llama_memory_recurrent`, `llama_memory_hybrid`, and their variants).
- KV cache internal structure, cell metadata, sequence tracking.
- Management of recurrent state memory for non-transformer models.
- Hybrid memory combining both KV and recurrent approaches.
- Support for unified and compressed caches (ISWA, DSV4).
- Lifecycle of memory contexts during batch processing.
- State serialization APIs for checkpointing and session management.

Sources: `[src/llama-memory.h:1-129]`, `[src/llama-kv-cache.h:1-215]`, `[src/llama-kv-cache.cpp:1-120]`, `[tests/test-kv-cache.cpp:1-105]()`

---

## Memory System Architecture

The memory system uses the abstract interface `llama_memory_i` `[src/llama-memory.h:104-160]()` to encapsulate differing memory implementations suited to model type and architecture.

### Memory Type Selection

During initialization, the memory type is selected based on the model's hyperparameters and configuration parameters:
- Models supporting recurrent layers get a hybrid memory (`llama_memory_hybrid` / `llama_memory_hybrid_iswa`) combining attention KV cache and recurrent memory.
- Pure transformer models use the standard KV cache (`llama_kv_cache`) or ISWA variants.
- Vocabulary-only models return no memory (`nullptr`).

```mermaid
graph TB
    MODEL["llama_model::create_memory"]
    PARAMS["llama_memory_params"]
    CPARAMS["llama_cparams"]
    CHECK_VOCAB["hparams.vocab_only"]
    CHECK_RECURRENT["hparams.is_recurrent"]
    CHECK_SWA["hparams.is_swa_any"]
    RETURN_NULL["return nullptr"]
    CREATE_HYBRID["llama_memory_hybrid"]
    CREATE_KV["llama_kv_cache"]

    MODEL --> CHECK_VOCAB
    PARAMS --> MODEL
    CPARAMS --> MODEL
    CHECK_VOCAB -->|Yes| RETURN_NULL
    CHECK_VOCAB -->|No| CHECK_RECURRENT
    CHECK_RECURRENT -->|Yes| CREATE_HYBRID
    CHECK_RECURRENT -->|No| CHECK_SWA
    CHECK_SWA -->|No| CREATE_KV
```
Sources: `[src/llama-memory.h:73-127]`, `[src/llama-kv-cache.h:20-109]`, `[src/llama-memory-hybrid.h:19-62]`

### Memory Type Summary

| Memory Type               | Source Files                      | Supported Architectures                     | Key Stored Tensors                         |
|---------------------------|---------------------------------|--------------------------------------------|-------------------------------------------|
| `llama_kv_cache`           | `[src/llama-kv-cache.cpp]()`       | Transformer-style models                    | `cache_k_l%d` (attention keys), `cache_v_l%d` (values) |
| `llama_memory_recurrent`   | `[src/llama-memory-recurrent.cpp]()`| Recurrent models (Mamba, RWKV, DeltaNet)   | `cache_r_l%d`, `cache_s_l%d` (recurrent states)        |
| `llama_memory_hybrid`      | `[src/llama-memory-hybrid.cpp]()`  | Hybrid models (Jamba, Griffin, Qwen3.5)    | Combines KV cache and recurrent memory    |

Sources: `[src/llama-memory.h:73-127]`, `[src/llama-kv-cache.h:20-109]`, `[src/llama-memory-hybrid.h:19-62]`, `[src/llama-memory-recurrent.cpp:20-139]`

---

## KV Cache Implementation

The `llama_kv_cache` class `[src/llama-kv-cache.h:20-200]()` implements the key-value cache used in transformer attention, managing multi-layer and multi-stream KV tensors with flexible features including offloading, unified caching, and variable-size embeddings.

### Structure and Components

- **Layers:** A vector of cache layer entries, each storing key (`k`) and value (`v`) `ggml_tensor *` pointers for a particular transformer layer.
- **Metadata Cells:** Shared pointer `v_cells_impl` referencing a vector of `llama_kv_cells` `[src/llama-kv-cells.h:36-80]()`, holding positional and sequence associations per KV cache cell.
- **Head Pointers:** Vector `v_heads` for tracking the next write position per stream in the V cache `[src/llama-kv-cache.cpp:136-144]()`.
- **Sequence-to-Stream Mapping:** `seq_to_stream` vector maps sequence IDs to their respective stream indices `[src/llama-kv-cache.cpp:147-154]()`.

```mermaid
graph TB
    subgraph "llama_kv_cache"
        LAYERS["layers: vector<kv_layer>"]
        V_CELLS_IMPL["v_cells_impl: shared_ptr<llama_kv_cells_vec>"]
        V_HEADS["v_heads: vector<uint32_t>"]
        SEQ_TO_STREAM["seq_to_stream: vector<uint32_t>"]
    end

    subgraph "kv_layer"
        IL["il: layer index"]
        K_TENSOR["k: ggml_tensor*"]
        V_TENSOR["v: ggml_tensor*"]
    end

    subgraph "llama_kv_cells"
        POS["pos: vector<llama_pos>"]
        SEQ_ID["seq: vector<bitset>"]
        EXT["ext: llama_kv_cell_ext"]
    end

    LAYERS --> IL
    LAYERS --> K_TENSOR
    LAYERS --> V_TENSOR
    V_CELLS_IMPL --> POS
    V_CELLS_IMPL --> SEQ_ID
    V_CELLS_IMPL --> EXT
```
Sources: `[src/llama-kv-cache.h:20-215]`, `[src/llama-kv-cache.cpp:65-207]`, `[src/llama-kv-cells.h:13-80]`, `[tests/test-kv-cache.cpp:70-101]()`

### V Cache Transposition and Variable Embeddings
- The `v_trans` boolean flag controls whether the values cache is stored transposed for backend optimization `[src/llama-kv-cache.cpp:83-87]()`.
- For models with variable per-layer V embedding sizes (e.g., GQA heads), the V cache is padded to the maximum layer size `[src/llama-kv-cache.cpp:157-161]()`.
- The KV cache adapts to Multi-Head Latent Attention (MLA) models via `hparams.is_mla()` `[src/llama-kv-cache.cpp:162-207]()`.
- FP8 cache quantization supports types such as `GGML_TYPE_F8_E4M3` with scaling factors retrieved via `get_k_scale()` and `get_v_scale()` `[tests/test-kv-cache.cpp:81-100]()`.

Sources: `[src/llama-kv-cache.cpp:83-207]`, `[src/llama-kv-cache.h:100-118]`, `[tests/test-kv-cache.cpp:1-105]()`

---

## Recurrent Memory Implementation

`llama_memory_recurrent` `[src/llama-memory-recurrent.h:17-143]()` manages recurrent states for models using non-transformer architectures, such as Mamba, RWKV, and DeltaNet families.

### Key Features
- Stores recurrent states per layer `[src/llama-memory-recurrent.cpp:74-116]()`:
  - `r_l[]`: Convolution states or primary recurrent state tensor (`ggml_tensor *`).
  - `s_l[]`: Secondary state tensors (e.g., SSM hidden states).
  - `p_l[]`: PLE convolution state rows where applicable `[src/llama-memory-recurrent.cpp:110-115]()`.
- Tracks memory cells metadata (`cells`) `[src/llama-memory-recurrent.cpp:39-41]()` including position info and sequence membership.
- Supports rollback snapshots (`n_rs_seq`) for efficient partial state rollback `[src/llama-memory-recurrent.cpp:35-37]()`.

Sources: `[src/llama-memory-recurrent.h:17-143]`, `[src/llama-memory-recurrent.cpp:20-143]`

---

## Hybrid Memory System

The `llama_memory_hybrid` class `[src/llama-memory-hybrid.h:19-91]()` and `llama_memory_hybrid_iswa` combine attention KV cache and recurrent memory modules to support hybrid architectures.

### Components and Batch Preparation
- Contains `mem_attn` (`llama_kv_cache` or `llama_kv_cache_iswa`) and `mem_recr` (`llama_memory_recurrent`) `[src/llama-memory-hybrid.cpp:33-66]()`.
- Implements `init_batch()` by partitioning input token batches into `llama_ubatch` units, maintaining rollback constraints `[src/llama-memory-hybrid.cpp:68-124]()`.
- Sequence operations (`seq_rm`, `seq_cp`, `seq_keep`, `seq_add`, `seq_div`) are forwarded to both underlying memory instances `[src/llama-memory-hybrid.cpp:144-171]()`.

Sources: `[src/llama-memory-hybrid.h:19-91]`, `[src/llama-memory-hybrid.cpp:11-192]`

---

## ISWA and DSV4 Compressed Caches

### Independent Sliding Window Attention (ISWA)
- `llama_kv_cache_iswa` maintains two caches:
  - `kv_base`: a persistent base cache `[src/llama-kv-cache-iswa.cpp:95-99]()`.
  - `kv_swa`: a sliding window cache with window size `n_swa` tokens `[src/llama-kv-cache-iswa.cpp:102-106]()`.
- Enables local attention over long contexts without unbounded cache growth.

### DeepSeek V4 (DSV4) Compressed Caches
- `llama_kv_cache_dsv4` `[src/llama-kv-cache-dsv4.h:90-182]()` applies compression to KV states using compressed state containers (`llama_dsv4_comp_state` `[src/llama-kv-cache-dsv4.h:11-78]()`).
- Combines a raw/SWA token cache with compressed K-only block caches (`kv_raw`, `kv_csa`, `kv_hca`, `kv_lid`) `[src/llama-kv-cache-dsv4.h:177-182]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_TOKENS["InputTokensAndContext"]
        NL_SLIDING["SlidingWindowAttention"]
        NL_COMPRESSED["CompressedKVBlocks"]
    end

    subgraph "CodeEntitySpace"
        ISWA_CLASS["llama_kv_cache_iswa [src/llama-kv-cache-iswa.h]"]
        DSV4_CLASS["llama_kv_cache_dsv4 [src/llama-kv-cache-dsv4.h]"]
        COMP_STATE["llama_dsv4_comp_state [src/llama-kv-cache-dsv4.h]"]
    end

    NL_TOKENS -.-> ISWA_CLASS
    NL_SLIDING -.-> ISWA_CLASS
    NL_COMPRESSED -.-> DSV4_CLASS
    DSV4_CLASS --> COMP_STATE
```
Sources: `[src/llama-kv-cache-iswa.cpp:1-106]`, `[src/llama-kv-cache-dsv4.h:11-182]`, `[src/llama-kv-cache-dsv4.cpp:1-50]`

---

## State Save and Restore

Persistent state serialization enables session checkpointing and resuming inference across executions.

### Serialization APIs
- `state_write()` and `state_read()` are implemented across memory modules (`llama_kv_cache`, `llama_memory_recurrent`, `llama_memory_hybrid`) to serialize streams using `llama_io_write_i` and `llama_io_read_i` `[src/llama-kv-cache.h:151-152]()`, `[src/llama-memory.h:157-158]()`.
- Supports partial and full saves with sequence filtering (`seq_id`, `flags`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CHECKPOINT["SessionCheckpointSaveState"]
        RESTORE["ResumeRestoreSession"]
    end

    subgraph "CodeEntitySpace"
        STATE_WRITE["llama_kv_cache::state_write [src/llama-kv-cache.h:151]"]
        STATE_READ["llama_kv_cache::state_read [src/llama-kv-cache.h:152]"]
        IO_WRITE["llama_io_write_i"]
        IO_READ["llama_io_read_i"]
    end

    CHECKPOINT -.-> STATE_WRITE
    RESTORE -.-> STATE_READ
    STATE_WRITE --> IO_WRITE
    STATE_READ --> IO_READ
```
Sources: `[src/llama-kv-cache.h:149-153]`, `[src/llama-memory.h:153-159]`, `[src/llama-memory-recurrent.h:65-69]`

---

## Memory Operations and Sequence Management

| Operation     | Description                                      | Implementation Code Pointer         |
|---------------|------------------------------------------------|------------------------------------|
| `seq_rm`      | Remove tokens from sequence in position range  | `[src/llama-kv-cache.cpp]()`       |
| `seq_cp`      | Copy partial state from one sequence to another| `[src/llama-kv-cache.cpp]()`       |
| `seq_keep`    | Retain only a sequence’s tokens                 | `[src/llama-kv-cache.cpp]()`       |
| `seq_add`     | Shift token positions by offset                  | `[src/llama-kv-cache.cpp]()`       |
| `seq_div`     | Divide token positions by integer                | `[src/llama-kv-cache.cpp]()`       |

Sources: `[src/llama-memory.h:104-160]`, `[src/llama-kv-cache.h:138-143]`

---

## Memory Breakdown and Monitoring

`memory_breakdown()` aggregates memory utilization by backend buffer type (`std::map<ggml_backend_buffer_type_t, size_t>`), enabling profiling of KV cache weights, recurrent buffers, and compute memory `[src/llama-memory.h:43-44]()`, `[src/llama-kv-cache.h:147]()`.

Sources: `[src/llama-memory.h:43-44]`, `[src/llama-kv-cache.h:147]`, `[src/llama-memory-recurrent.cpp:119-123]`

---

# Page: Computation Graph Building

# Computation Graph Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-backend.cpp](ggml/src/ggml-backend.cpp)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-moe-cache.cpp](src/llama-moe-cache.cpp)
- [src/llama-moe-cache.h](src/llama-moe-cache.h)

</details>



## Purpose and Scope

This page explains how `llama.cpp` represents inference inputs as graph inputs, prepares attention-mask tensors (including KQ masks and row-based attention masks), manages Mixture-of-Experts (MoE) caching during graph construction, and checks whether input tensors and graphs can be reused. It focuses on the graph and batch interfaces in `src/llama-graph.h` and `src/llama-graph.cpp`, the MoE cache subsystem in `src/llama-moe-cache.h` and `src/llama-moe-cache.cpp`, plus the context entry points and fused-operation identifiers visible in `src/llama-context.h` and `src/llama-context.cpp`. [src/llama-graph.h:40-57](), [src/llama-graph.h:102-187](), [src/llama-graph.cpp:28-169](), [src/llama-moe-cache.h:33-68](), [src/llama-moe-cache.cpp:21-65]()

Sources: [src/llama-graph.h:40-187](), [src/llama-graph.cpp:28-169](), [src/llama-moe-cache.h:33-68](), [src/llama-moe-cache.cpp:21-65]()

---

## Computational Graphs in GGML

Graph construction is exposed through graph-related types such as `ggml_cgraph`, `ggml_context`, and `ggml_tensor`. The graph input interface marks input tensors with `ggml_set_input()` where shown, and the graph-building code uses named tensor inputs such as `attn_inp_kq_mask` and `attn_inp_kv_rows`. The codebase establishes these input and tensor relationships; it does not show the complete graph-construction or backend execution implementation. [src/llama-graph.h:16-18](), [src/llama-graph.cpp:30-46](), [src/llama-graph.cpp:115-125]()

The graph interface distinguishes graph types for default, encoder, decoder, and decoder-MTP uses. A separate context-to-graph mapping in `ctx_type_to_graph_type()` maps the default context to the default graph and the MTP context to the decoder-MTP graph. [src/llama-graph.h:40-46](), [src/llama-context.cpp:112-118]()

Sources: [src/llama-graph.h:16-18](), [src/llama-graph.h:40-46](), [src/llama-graph.cpp:30-46](), [src/llama-graph.cpp:115-125](), [src/llama-context.cpp:112-118]()

---

## Graph Lifecycle and Reuse Logic

`llama_context` exposes `process_ubatch()` to process a `llama_ubatch` with a selected `llm_graph_type` and an optional memory context. The declaration documents that the memory context, when provided, is applied first, and that the status is returned through a `ggml_status` reference. [src/llama-context.h:138-146]()

Graph-input reuse is handled at the input-object level. `llm_graph_input_i` declares `can_reuse()` and defaults to `false`; its comment explains that an input type should opt into reuse only after implementing the compatibility check. The embedding-input implementations shown compare relevant tensor dimensions against the incoming micro-batch. A separate KQ-mask check compares all four mask dimensions to the dimensions required by the new batch and KV-cache context. [src/llama-graph.h:108-130](), [src/llama-graph.cpp:49-66](), [src/llama-graph.cpp:196-200](), [src/llama-context.h:138-146]()

### Graph and Input Reuse Flow

**Diagram: From micro-batch to reusable graph inputs**

```mermaid
flowchart TB
    Ubatch["llama_ubatch"]
    Params["llm_graph_params"]
    Inputs["llm_graph_input_i_implementations"]
    Reuse{"can_reuse_params"}
    Rebind["set_input_ubatch"]
    Context["llama_context_process_ubatch"]
    Status["ggml_status"]

    Ubatch --> Inputs
    Params --> Reuse
    Inputs --> Reuse
    Reuse --> Rebind
    Ubatch --> Rebind
    Rebind --> Context
    Context --> Status
```

Sources: [src/llama-graph.h:108-125](), [src/llama-graph.cpp:49-66](), [src/llama-graph.cpp:196-200](), [src/llama-context.h:138-146]()

---

## Graph Inputs Implementation

### Input Abstractions

`llm_graph_input_i` is the polymorphic base for graph inputs. Implementations must provide `set_input()`; they may override `can_reuse()` to report whether their currently stored tensors are compatible with new `llm_graph_params`. The default reuse result is `false`, which prevents reuse unless an input type supplies its own check. `LLAMA_GRAPH_INPUT_DEBUG` initializes the base class’s debug setting. [src/llama-graph.h:102-132]()

Sources: [src/llama-graph.h:102-132]()

### Key Graph Input Classes

| Class | Input data and role |
|---|---|
| `llm_graph_input_embd` | Token IDs, embeddings, and mixed token/embedding inputs; includes optional per-row scale data and device embedding rows. [src/llama-graph.h:134-153]() |
| `llm_graph_input_embd_h` | Token IDs or embeddings plus a required hidden-state input `h`. [src/llama-graph.h:155-171]() |
| `llm_graph_input_batch_idxs` | Original batch index of each ubatch token, used as `set_rows` destination rows. [src/llama-graph.h:177-187]() |
| `llm_graph_input_pos` | Position tensor and position-layout metadata, including the number of positions per embedding and RoPE section order. [src/llama-graph.h:189-204]() |

Sources: [src/llama-graph.h:134-204]()

### Embedding, Token, and Mixed Inputs

`llm_graph_input_embd::set_input()` copies token IDs into the `tokens` tensor when the micro-batch has tokens. For embedding row paths and non-mixed batches, it copies data into `embd_rows` or `embd`. For mixed batches, it requires the mixed-path tensors, collects token IDs and their batch slots, and copies token rows, slot indices, and embedding rows into their corresponding tensors. If `scale_rows` exists, the method writes one scale per input row, using `1.0` for embedding rows and `scale_tok` for token rows. [src/llama-graph.cpp:132-182]()

The class stores distinct tensor handles for `tokens`, `embd`, `mixed_tokens`, `mixed_slots`, `mixed_embd`, `scale_rows`, and `embd_rows`. The batch structure identifies mixed inputs with a per-row `type` array, where `0` means token and `1` means embedding. [src/llama-graph.h:136-156]()

Sources: [src/llama-graph.cpp:132-182](), [src/llama-graph.h:136-156]()

### Input Data Flow: Natural Language to Code Entities

**Diagram: Batch concepts mapped to graph-input entities**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        TokenConcept["Token_IDs"]
        EmbeddingConcept["Input_embeddings"]
        MixedConcept["Mixed_token_and_embedding_rows"]
        PositionConcept["Token_positions"]
        StateConcept["Hidden-state_rows"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Ubatch["llama_ubatch"]
        EmbdInput["llm_graph_input_embd"]
        EmbdHInput["llm_graph_input_embd_h"]
        PosInput["llm_graph_input_pos"]
        SetInput["set_input"]
    end

    subgraph TensorSpace["Graph Tensor Space"]
        TokensTensor["tokens"]
        EmbdTensor["embd"]
        MixedTensors["mixed_tokens_slots_embd"]
        PosTensor["pos"]
        Htensor["h"]
    end

    TokenConcept --> Ubatch
    EmbeddingConcept --> Ubatch
    MixedConcept --> Ubatch
    PositionConcept --> Ubatch
    StateConcept --> Ubatch
    Ubatch --> EmbdInput
    Ubatch --> EmbdHInput
    Ubatch --> PosInput
    EmbdInput --> SetInput
    EmbdHInput --> SetInput
    PosInput --> SetInput
    SetInput --> TokensTensor
    SetInput --> EmbdTensor
    SetInput --> MixedTensors
    SetInput --> PosTensor
    SetInput --> Htensor
```

Sources: [src/llama-graph.h:134-187](), [src/llama-graph.cpp:132-182]()

---

## Attention Masking and KQ Masking

### Purpose

`build_attn_inp_kq_mask()` creates an input tensor named `attn_inp_kq_mask`. When fused KV rows are enabled, `build_attn_inp_attn_mask()` constructs both an `attn_inp_kv_rows` tensor (I32 `[n_kv_rows, n_slices]`) and an `attn_inp_kq_mask` tensor (F16 `[n_kv_rows, ubatch.n_tokens/n_slices, 1, n_slices]`). Otherwise, it builds a standard KQ mask over the entire cache. [src/llama-graph.cpp:30-46](), [src/llama-graph.cpp:101-128]()

Sources: [src/llama-graph.cpp:30-46](), [src/llama-graph.cpp:101-128]()

### Attention Mask Reuse Check

`can_reuse_attn_mask()` validates whether a previously built `llm_attn_mask` matches the layout required by the current ubatch and cparams. If fused KV rows are active, it checks `n_kv`, `n_kv_rows`, and slice dimensions; otherwise, it delegates to `can_reuse_kq_mask()`. [src/llama-graph.cpp:68-98]()

Sources: [src/llama-graph.cpp:68-98]()

### Attention Mask: Natural Language to Code Entities

**Diagram: Mask shape inputs and implementation**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural_Language_Space"]
        KVConcept["KV_cache_length"]
        BatchConcept["Micro-batch_token_count"]
        SequenceConcept["Unique_sequence_count"]
        UnifiedConcept["Unified_KV_setting"]
        FlashConcept["Flash_Attention_setting"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        BuildMask["build_attn_inp_kq_mask"]
        BuildAttnMask["build_attn_inp_attn_mask"]
        ReuseMask["can_reuse_attn_mask"]
        Mctx["llama_kv_cache_context_get_n_kv"]
        Ubatch["llama_ubatch"]
        Cparams["llama_cparams"]
    end

    subgraph TensorSpace["Tensor Space"]
        Mask["attn_inp_kq_mask"]
        Rows["attn_inp_kv_rows"]
        Shape["ne_n_kv_n_tokens_stream"]
        MaskType["GGML_TYPE_F16_or_F32"]
    end

    KVConcept --> Mctx
    BatchConcept --> Ubatch
    SequenceConcept --> Ubatch
    UnifiedConcept --> Cparams
    FlashConcept --> Cparams
    Mctx --> BuildAttnMask
    Ubatch --> BuildAttnMask
    Cparams --> BuildAttnMask
    BuildAttnMask --> Mask
    BuildAttnMask --> Rows
    BuildAttnMask --> Shape
    BuildAttnMask --> MaskType
    Mask --> ReuseMask
    Rows --> ReuseMask
```

Sources: [src/llama-graph.cpp:30-128]()

---

## MoE Cache and Graph Reuse

`llama_moe_cache` maintains recently and repeatedly used expert weights for host-resident Mixture-of-Experts (MoE) layers within device memory buffers [src/llama-moe-cache.h:33-35](). During graph construction, `llama_moe_cache::build_lookup()` constructs slot lookup maps for active expert indices per layer, while `llama_moe_cache::build_experts()` combines cached device slots with host-computed fallback expert evaluations [src/llama-moe-cache.h:45-55]().

The underlying LRU implementation (`moe_cache_lru`) employs combined recency and frequency (CRF) tracking with frequency classes to handle eviction victims when batch sizes or expert configurations change across execution passes [src/llama-moe-cache.cpp:21-35]().

Sources: [src/llama-moe-cache.h:33-68](), [src/llama-moe-cache.cpp:21-55]()

---

## Fused Operations and Graph Probes

### Overview

`llm_fused_op` enumerates fused-operation categories used by the graph/context code. In `llama-context.cpp`, `llm_fused_op_probe` associates a fused-operation identifier with a human-readable name and a `n_tokens_per_seq` value. These declarations identify probe metadata for Flash Attention, Gated Delta Net, Lightning Indexer, DeepSeek V4 hybrid cache, and top-k masks. [src/llama-graph.h:48-59](), [src/llama-context.cpp:121-179]()

Sources: [src/llama-graph.h:48-59](), [src/llama-context.cpp:121-179]()

---

## Summary

- `llama_ubatch` carries token, embedding, position, sequence, output, and optional hidden-state data into graph-input objects. [src/llama-batch.h:16-62]()
- `llm_graph_input_i` defines the input-setting and reuse-check interface; input types opt into reuse through their own compatibility checks. [src/llama-graph.h:110-132]()
- `llm_graph_input_embd`, `llm_graph_input_embd_h`, and `llm_graph_input_pos` transfer batch data into their graph tensors, including mixed inputs and position layouts. [src/llama-graph.h:134-204](), [src/llama-graph.cpp:132-182]()
- `build_attn_inp_attn_mask()` creates named, typed attention mask inputs (`attn_inp_kq_mask` and `attn_inp_kv_rows`), and `can_reuse_attn_mask()` verifies their dimensions. [src/llama-graph.cpp:68-128]()
- `llama_moe_cache` manages device-resident expert weights via LRU policy and layer lookups during graph building. [src/llama-moe-cache.h:33-68]()
- `llama_context::process_ubatch()` is the context-level entry point declared for processing one micro-batch and graph type. [src/llama-context.h:148-153]()

Sources: [src/llama-batch.h:16-62](), [src/llama-graph.h:48-204](), [src/llama-graph.cpp:30-128](), [src/llama-moe-cache.h:33-68](), [src/llama-context.h:148-153]()

---

# Page: Token Sampling and Generation

# Token Sampling and Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llama-sampler.cpp](src/llama-sampler.cpp)

</details>



## Purpose and Scope
This page details the token sampling and generation mechanisms in `llama.cpp`. It covers configuration parameters (`common_params_sampling`), the sampler chain architecture (`common_sampler`), individual sampler implementations, grammar-constrained sampling, speculative decoding integration, probability sorting routines (`src/llama-sampler.cpp`), and the autoregressive generation loop.
Sources: [common/sampling.cpp:111-211](), [common/sampling.h:35-90](), [src/llama-sampler.cpp:135-216]()

---

## Overview

The sampling system in `llama.cpp` transforms raw logits from the model into a selected token through a configurable chain of samplers. Each sampler modifies the probability distribution according to specific strategies (e.g., temperature scaling, top-k filtering, repetition penalties). The system supports both frontend sampling (CPU-based, implemented in `common/sampling.cpp`) and backend sampling primitives (`src/llama-sampler.cpp`).

**Key Components:**

- **Sampling Parameters** (`common_params_sampling`): Configuration for all sampling behaviors [common/sampling.cpp:111-185]().
- **Sampler Chain** (`common_sampler`): A wrapper structure managing a `llama_sampler` chain, grammar constraints, and token history [common/sampling.cpp:111-173]().
- **Token Data Structures** (`llama_token_data_array`): Representation of token probabilities used during the sampling process [common/sampling.cpp:121-123]().
- **Generation Loop**: Autoregressive process that repeatedly samples tokens, managed in example code or server logic [tests/test-backend-sampler.cpp:129-216]().

Sources: [common/sampling.cpp:1-185](), [common/sampling.h:35-90](), [tests/test-backend-sampler.cpp:129-216]()

---

## Natural Language Space to Code Entity Mapping

To bridge high-level sampling concepts (natural language space) with their concrete implementation artifacts in the codebase (code entity space), the following diagrams map user-facing features to specific structures and functions.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Temp["Temperature_Scaling"]
        NL_TopK["Top-K_Filtering"]
        NL_TopP["Nucleus_Top-P_Sampling"]
        NL_MinP["Min-P_Thresholding"]
        NL_Pen["Repetition_Penalties"]
        NL_Grammar["Structured_Grammar_Constraints"]
    end

    subgraph "CodeEntitySpace"
        CE_Temp["llama_sampler_init_temp"]
        CE_TopK["llama_sampler_init_top_k"]
        CE_TopP["llama_sampler_init_top_p"]
        CE_MinP["llama_sampler_init_min_p"]
        CE_Pen["llama_sampler_init_penalties"]
        CE_Grammar["llama_sampler_init_llg"]
    end

    NL_Temp --> CE_Temp
    NL_TopK --> CE_TopK
    NL_TopP --> CE_TopP
    NL_MinP --> CE_MinP
    NL_Pen --> CE_Pen
    NL_Grammar --> CE_Grammar
```
**Title: Concept to Sampler Function Mapping**

Sources: [common/sampling.cpp:171-185](), [common/sampling.h:118-119](), [tests/test-sampling.cpp:94-157]()

```mermaid
graph TD
    subgraph "ParameterConcepts"
        PC_Repeat["Repeat_Penalty_Configuration"]
        PC_Dry["DRY_Penalty_Rules"]
        PC_Mirostat["Mirostat_Entropy_Regulation"]
        PC_Budget["Reasoning_Budget_Limits"]
    end

    subgraph "CodeStructures"
        CS_Params["common_params_sampling_struct"]
        CS_DryInit["llama_sampler_init_dry_testing"]
        CS_SamplerCtx["common_sampler_struct"]
    end

    PC_Repeat --> CS_Params
    PC_Dry --> CS_DryInit
    PC_Mirostat --> CS_Params
    PC_Budget --> CS_SamplerCtx
```
**Title: Advanced Parameter Space to Code Entity Mapping**

Sources: [common/sampling.cpp:111-185](), [tests/test-sampling.cpp:14-14](), [src/llama-sampler.h:41-46]()

Sources: [common/sampling.cpp:111-185](), [common/sampling.h:35-90](), [tests/test-sampling.cpp:14-200]()

---

## Sampling Parameters

The `common_params_sampling` structure defines configuration options for token sampling behavior [common/sampling.cpp:111-185](). It offers control over randomness, filtering, repetition penalties, and advanced methods such as DRY and Mirostat.

### Core Parameters

| Parameter             | Type       | Default            | Description                                                              |
|-----------------------|------------|--------------------|--------------------------------------------------------------------------|
| `seed`                | `uint32_t` | `LLAMA_DEFAULT_SEED` | Random seed for deterministic sampling.                                 |
| `temp`                | `float`    | 0.8                | Temperature for scaling logits (lower = more deterministic).           |
| `top_k`               | `int32_t`  | 40                 | Keep only top K tokens by probability.                                  |
| `top_p`               | `float`    | 0.95               | Nucleus sampling cumulative probability threshold.                      |
| `min_p`               | `float`    | 0.05               | Minimum probability (relative to max) to retain a token.                 |
| `typ_p`               | `float`    | 1.0                | Typical sampling entropy-based cutoff.                                  |
| `penalty_repeat`      | `float`    | 1.0                | Repetition penalty multiplier (1.0 disables).                           |
| `penalty_last_n`      | `int32_t`  | 64                 | Number of last tokens considered for repetition penalties.               |

### Advanced Parameters

Additional parameters support advanced sampling strategies:

| Parameter                 | Type      | Description                                                    |
|---------------------------|-----------|----------------------------------------------------------------|
| `dry_multiplier`          | `float`   | DRY (Don't Repeat Yourself) multiplier penalty.                |
| `dry_base`                | `float`   | DRY base penalty applied to repeated sequences.                 |
| `dry_allowed_length`      | `int32_t` | Length threshold for applying DRY penalties.                    |
| `dry_penalty_last_n`      | `int32_t` | Number of last tokens affected by DRY penalty.                  |
| `mirostat`                | `int32_t` | Mirostat mode (0 = disabled, 1 or 2 = enabled).                 |
| `mirostat_lr`             | `float`   | Mirostat learning rate.                                         |
| `mirostat_ent`            | `float`   | Mirostat target entropy.                                        |
| `adaptive_target`         | `float`   | Target perplexity for adaptive sampling.                       |
| `adaptive_decay`          | `float`   | Decay rate for adaptive sampling.                              |

Sources: [common/sampling.cpp:111-185](), [common/sampling.h:112-117]()

---

## Sampler Chain Architecture

`common_sampler` is a high-level wrapper managing a chain of `llama_sampler` instances that progressively modify token probabilities according to configured strategies. It maintains the state necessary for repetition penalties, grammar constraints, and sampling logic [common/sampling.cpp:111-173]().

### Data Flow Diagram

```mermaid
graph TB
    Logits["Model_Logits_via_llama_get_logits_ith"]
    
    SetLogits["common_sampler::set_logits_Prepare_llama_token_data_array"]
    
    subgraph Chain["llama_sampler_chain"]
        S1["PENALTIES_llama_sampler_init_penalties"]
        S2["DRY_llama_sampler_init_dry_testing"]
        S3["TOP_K_llama_sampler_init_top_k"]
        S4["TOP_P_llama_sampler_init_top_p"]
        S5["MIN_P_llama_sampler_init_min_p"]
        S6["TEMPERATURE_llama_sampler_init_temp"]
        S7["DIST_llama_sampler_init_dist"]
    end
    
    Token["Selected_llama_token"]
    
    Logits --> SetLogits
    SetLogits --> Chain
    Chain --> Token
```
**Title: Sampler Chain Data Flow**

Sources: [common/sampling.cpp:134-166](), [common/sampling.cpp:190-211](), [tests/test-sampling.cpp:64-91]()

### Core Data Structures

```mermaid
classDiagram
    class common_sampler {
        +common_params_sampling params
        +llama_sampler* grmr
        +llama_sampler* rbudget
        +llama_sampler* chain
        +ring_buffer~llama_token~ prev
        +vector~llama_token_data~ cur
        +llama_token_data_array cur_p
        +reset()
        +set_logits(llama_context* ctx, int idx)
        +accept_token(llama_token token, bool is_generated)
    }
    
    class llama_sampler {
        +llama_sampler_i* iface
        +void* ctx
    }
    
    class llama_token_data_array {
        +llama_token_data* data
        +size_t size
        +int64_t selected
        +bool sorted
    }
    
    class ring_buffer {
        +size_t capacity
        +size_t sz
        +size_t first
        +size_t pos
        +vector~T~ data
        +push_back(const T& value)
        +pop_front()
        +rat(size_t i)
        +clear()
    }
    
    common_sampler --> llama_sampler : "manages"
    common_sampler --> llama_token_data_array : "holds current candidate tokens"
    common_sampler --> ring_buffer : "stores last accepted tokens"
```
**Title: Core Sampling Data Structures**

Sources: [common/sampling.cpp:21-110](), [common/sampling.cpp:111-173](), [src/llama-sampler.cpp:25-133]()

Sources: [common/sampling.cpp:21-173](), [common/sampling.h:35-69]()

---

## Individual Sampler Types

### PENALTIES Sampler

The repetition penalty sampler modifies token probabilities by applying penalties for repeated tokens, frequency, and presence in the recent context stored in `common_sampler::prev`. This helps reduce repetitive output. It is initialized via `llama_sampler_init_penalties()` [tests/test-sampling.cpp:172-188]().

### DRY (Don't Repeat Yourself) Sampler

Detects and penalizes long repeated n-gram sequences to encourage diversity. This sampler scans recent tokens for repeated prefixes and applies an adjustable penalty. It uses parameters like `dry_multiplier` and `dry_base` to calculate penalties. Initialized by `llama_sampler_init_dry_testing()` [tests/test-sampling.cpp:191-200]().

### TOP_K and TOP_P Samplers

- **TOP_K**: Keeps only the highest probability K tokens, zeroing the rest, to focus sampling on the most likely candidates [tests/test-sampling.cpp:116-125]().
- **TOP_P (Nucleus Sampling)**: Dynamically selects smallest token subset whose cumulative probability exceeds P, allowing variable token counts for diversity [tests/test-sampling.cpp:127-136]().  

### MIN_P Sampler

Filters out tokens with probabilities below a fraction of the maximum probability. This thresholding ensures tokens with negligible likelihoods do not participate in sampling [tests/test-sampling.cpp:138-146]().

### TEMPERATURE Sampler

Applies temperature scaling to logits, controlling randomness. Lower temperatures bias towards high-probability tokens (greedy sampling), while higher temps increase diversity [tests/test-sampling.cpp:94-103](). Extended temperature functions allow more complex scaling [tests/test-sampling.cpp:104-114]().

### REASONING BUDGET Sampler

Implements logic to enforce a budget on reasoning tokens identified by markers. When the budget expires, it forces generation to emit end-of-thinking tokens by suppressing alternatives using `-INFINITY` logits. The budget sampler instance (`rbudget`) is embedded in the sampler chain. Manual force mode can be triggered externally to finalize reasoning [common/sampling.cpp:6-6](), [common/sampling.h:96-97]().

Sources: [common/sampling.cpp:6-6](), [common/sampling.h:96-97](), [tests/test-sampling.cpp:64-200]()

---

## Sampling Process Flow

The main token sampling function is `common_sampler_sample`. Its operation is as follows [common/sampling.h:68-68](), [common/sampling.cpp:130-162]():

```mermaid
sequenceDiagram
    participant App as "Application_Loop"
    participant CS as "common_sampler"
    participant LC as "llama_context"
    participant LS as "llama_sampler_chain"

    App->>CS: "common_sampler_sample(ctx, idx)"
    CS->>CS: "set_logits(ctx, idx)"
    Note over CS: "Retrieve logits via llama_get_logits_ith"
    CS->>LS: "llama_sampler_apply(chain, cur_p)"
    loop Sampler Chain
        LS->>LS: "Modify probabilities/logits"
    end
    LS-->>CS: "Updated cur_p with selected token"
    
    alt Grammar Enabled
        CS->>CS: "Check grammar constraint"
        Note over CS: "If sampled token fails grammar, apply grammar to all tokens and resample (slower path)"
    end
    
    CS-->>App: "Return selected llama_token"
    App->>CS: "common_sampler_accept(token, is_generated)"
    Note over CS: "Update history ring_buffer with accepted token"
```
**Title: Sampling Execution Sequence**

Sources: [common/sampling.h:68-68](), [common/sampling.cpp:130-162]()

---

## Autoregressive Generation Loop

The typical workflow for autoregressive generation using sampling proceeds as follows and is illustrated in examples and test harnesses [tests/test-backend-sampler.cpp:129-216]().

1. **Tokenization**  
   The input prompt is tokenized into a sequence of tokens using `llama_tokenize()` [tests/test-backend-sampler.cpp:140-143]().

2. **Prefill KV Cache**  
   The prompt tokens are evaluated by the model using `llama_process()` (or `llama_decode()`) to populate the KV cache prior to generation [tests/test-backend-sampler.cpp:172-175]().

3. **Sampling Next Token**  
   For each generation step, logits for the current decoding position are retrieved and sampled via the sampler chain [common/sampling.h:68-68]().

4. **Acceptance and Feedback**  
   The sampled token is accepted back into the sampler history and fed into the next model decode step to update the KV cache [tests/test-backend-sampler.cpp:201-216]().

5. **Repeat Until End**  
   Steps 3 and 4 repeat until an end-of-generation (EOG) token is sampled or a target token count is reached.

Sources: [common/sampling.h:68-68](), [tests/test-backend-sampler.cpp:129-216]()

---

## Advanced Features

### Grammar-Constrained Sampling

The system supports grammar-constrained generation using structures validated by grammars. The sampler chain includes a grammar sampler initialized via `llama_sampler_init_llg()` [common/sampling.h:121-122]().

The grammar sampler validates whether sampled tokens are allowed by the grammar. If a sampled token does not fit, the system applies grammar constraints to the full vocabulary and resamples [common/sampling.h:21-24]().

### Speculative Decoding

Speculative decoding accelerates generation using a smaller draft model to prefetch tokens, which are validated by the target model at runtime. The sampler function `common_sampler_sample_and_accept_n` cross-references sampled tokens with drafted tokens to accept matched tokens and fallback if mismatches occur [common/sampling.h:86-86]().

### Probability Distribution Sorting

Efficient sorting of token candidate probabilities is critical for top-k/top-p sampling. The implementation in `src/llama-sampler.cpp` includes:

- **Partial Sort (`llama_token_data_array_partial_sort`)**  
  Uses a bucket-based histogram approach across 128 buckets spanning a logit range (`-10.0f` to `10.0f`) to identify the top N candidates without fully sorting the entire vocabulary [src/llama-sampler.cpp:136-191]().

- **In-Place Partial Sort (`llama_token_data_array_partial_sort_inplace`)**  
  Reduces candidate list sizes dynamically using either standard `std::partial_sort` for small thresholds (`npartial <= 128`) or the bucket-based partial sort helper for larger sets [src/llama-sampler.cpp:193-216]().

- **Ring Buffer Utility (`ring_buffer`)**  
  Maintains fixed-capacity history of recent tokens with bounded memory allocations for penalty calculations and context tracking [src/llama-sampler.cpp:25-133]().

Sources: [src/llama-sampler.cpp:25-216](), [common/sampling.h:86-86]()

---

## Summary Diagram: Sampling System Overview

```mermaid
graph TD
    subgraph "Application"
        A1["Tokenize_Prompt"]
        A2["Manage_Generation_Loop"]
        A3["Collect_Sampled_Tokens"]
    end

    subgraph "common_sampling"
        B1["common_sampler"]
        B2["Sampler_Chain_llama_sampler"]
        B3["Repetition_Penalties"]
        B4["DRY_Penalty"]
        B5["Top-K_Top-P_Min-P_Temperature_Dist"]
        B6["Grammar_Constraints"]
        B7["Previous_Tokens_History"]
    end

    subgraph "llama_sampler"
        C1["Sampler_Implementations"]
        C2["Probabilities_Sorting"]
        C3["Sampling_Algorithms"]
    end

    subgraph "llama_context"
        D1["llama_context_provides_Logits"]
        D2["llama_model_and_llama_vocab"]
    end

    A1 --> D2
    A2 --> B1
    B1 --> B2
    B2 --> C1
    C1 --> C2
    B1 --> B7
    B1 --> B6
    D1 --> B1
    B1 --> A3
```
**Title: Sampling System Overview: From User Prompt to Sampled Tokens**

Sources: [common/sampling.cpp:1-185](), [common/sampling.h:35-90](), [src/llama-sampler.cpp:1-234](), [tests/test-backend-sampler.cpp:129-216]()

---

# Page: Chat Templates and Message Parsing

# Chat Templates and Message Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/chat-peg-parser.cpp](common/chat-peg-parser.cpp)
- [common/chat-peg-parser.h](common/chat-peg-parser.h)
- [common/chat.cpp](common/chat.cpp)
- [common/jinja/lexer.h](common/jinja/lexer.h)
- [common/jinja/parser.cpp](common/jinja/parser.cpp)
- [common/jinja/runtime.cpp](common/jinja/runtime.cpp)
- [common/jinja/runtime.h](common/jinja/runtime.h)
- [common/json-schema.h](common/json-schema.h)
- [common/parsers/gemma4.cpp](common/parsers/gemma4.cpp)
- [common/parsers/k2-horizon.cpp](common/parsers/k2-horizon.cpp)
- [common/parsers/muse-spark.cpp](common/parsers/muse-spark.cpp)
- [common/parsers/parsers.h](common/parsers/parsers.h)
- [tests/test-chat.cpp](tests/test-chat.cpp)
- [tests/test-jinja.cpp](tests/test-jinja.cpp)

</details>



## Purpose and Scope

This document details the chat template system in `llama.cpp`, which transforms structured conversational data—comprising a sequence of messages with roles such as `system`, `user`, and `assistant`—into model-specific prompt formats. This system integrates a customized, high-performance Jinja2-compatible engine (dubbed `minja`), automated differential analysis with generated Parsing Expression Grammar (PEG) parsers, and advanced support for tool/function calls and reasoning extraction from message content.

For related details, refer to the [Tokenization and Vocabulary (3.3)](3.3) page for tokenization of prompt text, and [Token Sampling and Generation (3.8)](3.8) for response generation techniques.

Sources: `[common/chat.h:1-12]()`, `[src/llama-chat.h:1-75]()`

---

## Overview

The chat template system in `llama.cpp` orchestrates the following:

- **Natural Language Conversation**: A structured sequence of messages represented by the `common_chat_msg` structure, including roles and optional tool calls `[common/chat.h:89-139]()`.
- **Template-Based Prompt Formatting**: Rendering messages into prompt strings using high-performance Jinja2-style templates stored in `models/templates/`.
- **Automatic Parser Generation**: Using template differential analysis to produce PEG parsers that reliably extract structured message components from model output `[common/chat-auto-parser-generator.cpp:23-29]()`.
- **Tool Calling Enablement**: Parsing and validating embedded tool/function-call invocations tightly integrated with JSON schema-based grammars `[common/chat-auto-parser-generator.cpp:66-93]()`.
- **Reasoning and Thought Extraction**: Support for messages containing specialized reasoning or "inner thought" segments `[common/chat-auto-parser-generator.cpp:104-106]()`.

### Key Components

- **Jinja2-like Template Engine (`minja`)**: Custom lightweight implementation for chat template rendering with runtime variables and advanced features `[common/chat.h:59-87]()`.
- **Template Detection and Selection**: Heuristics identify common chat prompt template types (e.g., ChatML, Llama2, Mistral) for proper usage `[src/llama-chat.cpp:89-142]()`.
- **Autoparser**: Conducts differential template inspection, generating PEG parsers for content, tool calls, and reasoning segments `[common/chat-auto-parser-generator.cpp:23-96]()`.
- **PEG Parser and Grammar Builder**: Builds Parsing Expression Grammar-based parsers and assists with GBNF grammar formation based on JSON schemas to handle tool calls `[common/chat-peg-parser.cpp:196-197]()`.
- **Message Structures**: `common_chat_msg` holds decoded messages with hierarchy for content parts, reasoning, and tool calls `[common/chat.h:89-139]()`.

Sources: `[common/chat.h:1-12]()`, `[src/llama-chat.cpp:28-83]()`, `[common/chat-auto-parser-generator.cpp:23-97]()`

---

## System Architecture

The system acts as a bridge from **Natural Language Space** (structured chat messages and tools) to **Code EntitySpace** (templates, parsers, grammars):

Diagram: Chat Template and Parsing Entity Mapping
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Messages["common_chat_msg"]
        Tools["common_chat_tool_call"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        JinjaEng["common_chat_template"]
        AutoParser["autoparser"]
        GrammarBuilder["common_grammar_builder"]
        ChatParser["common_chat_peg_builder"]
        PEG["common_peg_arena"]
    end
    
    Messages -->|format_with| JinjaEng
    Tools -->|defines_tool_schema| GrammarBuilder
    
    JinjaEng -->|analyze_template| AutoParser
    AutoParser -->|build_parser| ChatParser
    ChatParser -->|build_chat_peg_parser| PEG
    
    GrammarBuilder -->|build_grammar| PEG
    PEG -->|parse_and_extract| Messages
```
Sources: `[common/chat.h:27-128]()`, `[common/chat-auto-parser-generator.cpp:23-65]()`, `[common/chat.cpp:37-114]()`

---

## The Jinja2 Engine (`minja`)

The custom Jinja2-compatible template engine, implemented under `common/jinja/`, is a critical foundation for chat prompt formatting.

### Core Concepts and Entities

| Entity                  | Role and Description                                                                                  | Source Location          |
|-------------------------|-----------------------------------------------------------------------------------------------------|--------------------------|
| `jinja::lexer`          | Tokenizes Jinja template source strings into tokens                                                 | `[common/jinja/lexer.cpp:1-160]()` |
| `jinja::program`        | Compiled parsed template ready for rendering                                                        | `[common/chat.h:59-87]()`   |
| `jinja::caps`           | Capability flags describing template feature support                                                | `[common/chat.h:64-64]()`   |
| `jinja::value`          | Variant data type holding runtime template variables (string, array, object, boolean, etc.)         | `[common/jinja/value.cpp:1-219]()` |

### Template Detection

`llm_chat_detect_template` uses heuristics to classify raw template strings into known chat template types by searching for well-known tokens or patterns:

| Template                      | Marker Example                       | Reference Location             |
|-------------------------------|-----------------------------------|-------------------------------|
| `LLM_CHAT_TEMPLATE_CHATML`    | `<|im_start|>`                   | `[src/llama-chat.cpp:99-104]()` |
| `LLM_CHAT_TEMPLATE_LLAMA_2`   | `<<SYS>>`                        | `[src/llama-chat.cpp:127-139]()`|
| `LLM_CHAT_TEMPLATE_MISTRAL_V3`| `[AVAILABLE_TOOLS]`              | `[src/llama-chat.cpp:111-121]()`|
| `LLM_CHAT_TEMPLATE_PHI_3`     | `<|assistant|>` + `<|end|>`      | `[src/llama-chat.cpp:140-141]()`|
| Multiple other specialized templates including Granite, DeepSeek, Bailing2 | Various markers | `[src/llama-chat.cpp:28-150]()` |

Sources: `[common/chat.h:52-79]()`, `[src/llama-chat.cpp:28-150]()`, `[common/jinja/value.cpp:1-219]()`

---

## Message Structure and Parsing

### `common_chat_msg`

The core structure representing a single chat message has the following schema:

| Field             | Description                                                    | Source                         |
|-------------------|----------------------------------------------------------------|--------------------------------|
| `role`            | Actor role in chat: `"system"`, `"user"`, `"assistant"`, `"tool"`, etc. | `[common/chat.h:89-91]()`        |
| `content`         | Plain text content string                                      | `[common/chat.h:91]()`           |
| `content_parts`   | Segmented content parts supporting text/media (e.g., markers)  | `[common/chat.h:92]()`           |
| `tool_calls`       | Vector of embedded tool call invocations in the message        | `[common/chat.h:93-94]()`        |
| `reasoning_content`| Optional reasoning or intermediate thought content field       | `[common/chat.h:94]()`           |
| `tool_name`, `tool_call_id` | Metadata fields for tool invocation tracking            | `[common/chat.h:95-96]()`        |

`common_chat_msg` provides utilities like `render_content()` for serializing parts into string, and JSON export compatible with OpenAI message format `[common/chat.cpp:77-95]()`.

Sources: `[common/chat.h:89-139]()`, `[common/chat.cpp:77-95]()`

### Autoparser Overview

The `autoparser` namespace hosts functionality to analyze chat templates via differential analysis and generate appropriate PEG parsers that decompose model output strings back into structured `common_chat_msg` instances.

#### Workflow Steps

- **Analyze Template**  
  Runs differential analysis on various sample prompt renderings to identify delimiters, content wrappers, tool call sections, and reasoning slots `[common/chat-auto-parser-generator.cpp:23-29]()`.
  
- **Generate PEG Parser**  
  Builds parsers covering message roles, content, reasoning, and tool call markup using `common_chat_peg_builder` `[common/chat-auto-parser-generator.cpp:31-65]()`.
  
- **Optional Grammar Compilation**  
  Generates grammar for tool call parsing if JSON schemas for tools exist, supporting constraints on emitted output `[common/chat-auto-parser-generator.cpp:66-93]()`.
  
- **Parsing Output**  
  Uses compiled PEG parsers (constructed by `build_chat_peg_parser`) to extract structured messages including nested tool calls `[common/chat-peg-parser.cpp:196-197]()`.

Diagram: Autoparser Generation Flow
```mermaid
sequenceDiagram
    participant T as "common_chat_template"
    participant A as "autoparser"
    participant G as "peg_generator"
    participant P as "common_chat_peg_builder"

    T->>A: "analyze_template(tmpl)"
    Note over A: "Differential analysis of template outputs"
    A->>G: "generate_parser(tmpl, inputs, autoparser)"
    G->>P: "build_chat_peg_parser()"
    Note over P: "Constructs rules for content, reasoning, tool calls"
    P-->>G: "Compiled PEG parser"
```
Sources: `[common/chat-auto-parser-generator.cpp:23-97]()`, `[common/chat-peg-parser.cpp:190-197]()`, `[common/chat.h:80-130]()`

---

## Tool Calling and Function Parsing

`llama.cpp` supports advanced tool calling functionality embedded in chat messages, facilitating LLM interactions with tools or functions.

### Tool Format Detection and Parsing Modes

The autoparser detects tool call formatting styles by inspecting template strings for call delimiters or markers. Detected modes include:

- **JSON Native** (tool calls embedded as raw JSON objects)
- **Tag with JSON** (tool call sections wrapped in tags with JSON content)
- **Sectioned with special markup**

### Grammar Generation for Tool Calls

If the user passes a JSON Schema describing tools, the autoparser generates a corresponding grammar to efficiently constrain the model output ensuring:

- Valid JSON structure in tool call sections
- Enforced schema adherence for tool function calls
- Nested structured tool call arguments

This grammar is integrated with the PEG parser during output parsing to validate tool calls seamlessly `[common/chat-auto-parser-generator.cpp:66-94]()`.

Sources: `[common/chat-auto-parser-generator.cpp:16-112]()`, `[common/chat-peg-parser.cpp:157-182]()`, `[common/chat.h:27-35]()`

---

## Special Handling for Reasoning Content

Certain chat models emit specialized "reasoning content" representing internal deliberation or chain-of-thought segments distinct from the main content.

### Reasoning Modes

- **Tag-Based Reasoning**: Reasoning surrounded by specific tags (e.g., `<think>`)
- **Delimited Reasoning**: Using start/end delimiters without explicit tags
- **No Reasoning**: Plain content only

The autoparser detects and builds PEG parsers that extract reasoning content appropriately, storing it in the `reasoning_content` field of the parsed message `[common/chat-auto-parser-generator.cpp:104-111]()`.

### Template-Specific Patches and Workarounds

Several templates require special patching in the autoparser to accommodate legacy or non-standard formatting:

- Old Qwen and DeepSeek templates use specific `<think>` tags but lack explicit reasoning content support.
- Granite 3.3 template utilizes separate `<think>` and `<response>` sections.
- Cohere Command R+ wraps content in special tokens.
- Functionary 3.1 uses function tags like `<function=...>` without section delimiters.

Sources: `[common/chat-auto-parser-generator.cpp:138-150]()`, `[common/chat.h:85]()`

---

## Usage and Testing

Testing and validation of chat templates and parsers is conducted through several dedicated test utilities:

| Test Utility          | Purpose                                          | Source                       |
|-----------------------|-------------------------------------------------|------------------------------|
| `test-chat`           | Tests chat parsing, grammar generation, tool calling across templates | `[tests/test-chat.cpp:1-150]()`       |
| `test-jinja`          | Validates the `minja` Jinja engine              | `[tests/test-jinja.cpp:16-89]()`      |
| `test-chat-template`  | CLI tool rendering chat templates with JSON input, checking output behavior | `[tests/test-chat.cpp:150-170]()` |

These tests cover core functional correctness, tool invocation parsing, and template rendering robustness.

Sources: `[tests/test-chat.cpp:1-150]()`, `[tests/test-jinja.cpp:16-89]()`

---

## Summary Flow Diagram: Chat Templates to Parsed Messages and Tools

Diagram: End-to-End Chat Pipeline
```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        CM["common_chat_msg"]
        TC["common_chat_tool_call"]
    end
    subgraph TemplateRendering["Template Rendering"]
        JProg["jinja::program"]
        Caps["chat_template_caps"]
    end
    subgraph ParserGeneration["Parser Generation"]
        AutoParse["autoparser"]
        PEG_Builder["common_chat_peg_builder"]
        PEG_Parser["common_peg_arena"]
        Grammar["common_grammar_builder"]
    end

    CM -->|Used_to_render| JProg
    JProg -->|Defines| Caps
    JProg -->|Analyzed_by| AutoParse
    AutoParse -->|Builds| PEG_Builder
    PEG_Builder -->|Compiles| PEG_Parser
    PEG_Parser -->|Parses_to| CM
    AutoParse -->|Generates_tool_grammar| Grammar
    Grammar --> PEG_Parser
    TC --- Grammar
```
Sources: `[common/chat.h:51-130]()`, `[common/chat-auto-parser-generator.cpp:16-135]()`, `[common/chat-peg-parser.h:1-80]()`

---

References:
- `[common/chat.h:1-200]()`
- `[common/chat.cpp:1-207]()`
- `[common/chat-auto-parser-generator.cpp:1-150]()`
- `[common/chat-auto-parser.h:1-37]()`
- `[common/chat-peg-parser.cpp:1-185]()`
- `[src/llama-chat.cpp:1-150]()`
- `[common/jinja/runtime.cpp:1-180]()`
- `[common/jinja/value.cpp:1-219]()`
- `[tests/test-chat.cpp:1-150]()`
- `[tests/test-jinja.cpp:16-89]()`

---

# Page: Adapters and Fine-tuning

# Adapters and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-openvino.yml](.github/workflows/build-openvino.yml)
- [ci/run.sh](ci/run.sh)
- [conversion/base.py](conversion/base.py)
- [conversion/qwen.py](conversion/qwen.py)
- [conversion/qwen4exp.py](conversion/qwen4exp.py)
- [gguf-py/gguf/constants.py](gguf-py/gguf/constants.py)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-model.cpp](src/llama-model.cpp)
- [src/llama-model.h](src/llama-model.h)
- [src/models/qwen35.cpp](src/models/qwen35.cpp)

</details>



## Purpose and scope

This page describes the adapter and fine-tuning facilities represented in the existing page: LoRA adapters, control vectors, LoRA conversion, adapter metadata, and the `export-lora` utility. Sources: [src/llama-adapter.h:17-88](), [src/llama-adapter.cpp:16-206](), [convert_lora_to_gguf.py:1-194]()

---

## LoRA (Low-Rank Adaptation)

LoRA adapters represent weight updates using low-rank matrices commonly labeled \(A\) and \(B\). In `llama.cpp`, adapter weights are loaded from GGUF and associated with base-model tensor names for use during inference. [src/llama-adapter.h:48-88]()

### Implementation Details: `llama_adapter_lora`

`llama_adapter_lora` holds adapter state, including its tensor mapping and scaling information. Each `llama_adapter_lora_weight` contains the two tensors used for a low-rank update; `ab_map` associates base tensor names with those weights. [src/llama-adapter.h:48-88]()

| Structure or field | Role |
|---|---|
| `llama_adapter_lora` | Holds adapter state, `ab_map`, metadata, and scaling. [src/llama-adapter.h:63-88]() |
| `llama_adapter_lora_weight` | Holds the `a` and `b` tensors representing the low-rank update. [src/llama-adapter.h:48-61]() |
| `ab_map` | Maps base tensor names to LoRA weights. [src/llama-adapter.h:63-67]() |

The LoRA update scale is based on the adapter scale, \(\alpha\), and the rank \(r\): \(\text{scale}=\text{adapter\_scale}\times\alpha/r\). [src/llama-adapter.h:48-57]()

Sources: [src/llama-adapter.h:48-88]()

### Data Flow: Loading and Applying LoRA Adapters

`llama_adapter_lora_init_impl` reads the adapter GGUF file and validates its metadata and adapter type. It loads LoRA tensors, associates them with base-model tensor names in `ab_map`, and retains GGUF metadata. During inference, `get_weight()` looks up the adapter weights for a base tensor; the low-rank update is then applied to the model computation. [src/llama-adapter.cpp:140-206]()

**Diagram: LoRA GGUF loading and inference lookup**

```mermaid
flowchart TD
    GGUF_File["GGUF adapter file"] --> GGUF_Init["gguf_init_from_file_ptr"]
    GGUF_Init --> Init["llama_adapter_lora_init_impl"]
    Init --> Validate["Validate adapter metadata and type"]
    Validate --> Load["Load LoRA tensors"]
    Load --> Map["Build ab_map"]
    Init --> Meta["Retain GGUF metadata"]
    Map --> Ready["llama_adapter_lora"]
    Meta --> Ready
    Ready --> Lookup["llama_adapter_lora::get_weight"]
    Lookup --> Update["Apply scaled low-rank update"]
```

Sources: [src/llama-adapter.cpp:140-206](), [src/llama-adapter.h:48-88]()

---

### Conversion: `convert_lora_to_gguf.py`

The conversion utility prepares LoRA adapter tensors for GGUF. The existing page describes its conversion path as loading adapter weights and configuration, mapping and transforming tensors, then writing a GGUF adapter file. It also identifies `LoraTorchTensor` and `SafetensorRemote` as conversion-related components. [convert_lora_to_gguf.py:1-194](), [gguf-py/gguf/utility.py:93-147]()

| Conversion stage | Description |
|---|---|
| Load | Read adapter tensor data from supported local or remote sources. [convert_lora_to_gguf.py:1-194](), [gguf-py/gguf/utility.py:93-147]() |
| Configure | Read adapter configuration for conversion parameters. [convert_lora_to_gguf.py:1-194]() |
| Map and transform | Map source names to GGUF tensor names and apply required tensor transformations. [convert_lora_to_gguf.py:40-194]() |
| Write | Serialize converted tensors and metadata to GGUF. [convert_lora_to_gguf.py:1-194]() |

**Diagram: Python LoRA conversion components**

```mermaid
flowchart LR
    Source["Adapter weights"] --> Load["Load adapter tensors"]
    Remote["SafetensorRemote"] -.-> Load
    Config["Adapter configuration"] --> Convert["convert_lora_to_gguf.py"]
    Load --> Convert
    Convert --> Transform["LoraTorchTensor mapping and transforms"]
    Transform --> Writer["GGUF writer"]
    Writer --> Output["GGUF adapter"]
```

Sources: [convert_lora_to_gguf.py:1-194](), [gguf-py/gguf/utility.py:93-147]()

---

## Control Vectors (Activation Engineering)

Control vectors are applied to hidden-state activations rather than to model weights. The existing implementation uses `llama_adapter_cvec` to manage per-layer vector tensors and apply them during graph construction. [src/llama-adapter.h:17-40](), [src/llama-adapter.cpp:16-136]()

### Implementation: `llama_adapter_cvec`

`llama_adapter_cvec::init()` allocates the control-vector tensors, and `apply()` copies vector data into the selected layer range. `apply_to()` adds a layer’s control vector to the hidden-state tensor using `ggml_add`. The implementation skips layer 0 when creating per-layer control-vector tensors. [src/llama-adapter.cpp:16-136]()

| Function | Role |
|---|---|
| `init()` | Allocates the GGML context and per-layer float tensors. [src/llama-adapter.cpp:33-94]() |
| `apply()` | Copies control-vector data into the specified layer range. [src/llama-adapter.cpp:96-136]() |
| `apply_to()` | Adds the selected control vector to the hidden state with `ggml_add`. [src/llama-adapter.cpp:16-31]() |

**Diagram: Control-vector injection into a layer**

```mermaid
flowchart LR
    Hidden["Hidden-state tensor"] --> Add["ggml_add"]
    Vector["llama_adapter_cvec layer tensor"] --> Add
    Add --> Result["Updated hidden state"]
    Result --> Next["Next layer computation"]
```

Sources: [src/llama-adapter.cpp:16-136](), [src/llama-adapter.h:17-40]()

---

## Memory and Lifecycle Management

The adapter implementation tracks GGML contexts and backend buffers to manage tensor storage and lifetime. The LoRA and control-vector structures each retain their associated context and buffer resources. [src/llama-adapter.h:36-40](), [src/llama-adapter.h:69-70]()

### C++ Smart Pointer Wrappers

The C++ API provides `llama_adapter_lora_ptr`, a unique-pointer alias with a custom deleter. The deleter calls the corresponding adapter-freeing function, allowing RAII-based lifetime management. [include/llama-cpp.h:23-34]()

Sources: [include/llama-cpp.h:23-34](), [src/llama-adapter.h:36-40](), [src/llama-adapter.h:69-70]()

---

## Metadata and Utilities

Adapter GGUF files carry metadata used to identify and validate the adapter. The existing adapter loader checks the file type, adapter type, and architecture metadata. [src/llama-adapter.cpp:150-206]()

### Common Metadata Keys in Adapters

| Key | Purpose |
|---|---|
| `general.type` | Identifies the GGUF file as an adapter. [src/llama-adapter.cpp:150-206]() |
| `adapter.type` | Identifies the adapter type, such as `lora` or `cvec`. [src/llama-adapter.cpp:150-206]() |
| `general.architecture` | Identifies the base-model architecture to match during loading. [src/llama-adapter.cpp:150-206]() |

### Naming and Metadata Loading Utilities

The Python `naming_convention` utility formats model filenames, including LoRA naming. The `Metadata` class loads and applies metadata overrides for GGUF files. [gguf-py/gguf/utility.py:55-75](), [gguf-py/gguf/metadata.py:19-106]()

### Remote Tensor Loading Support

`SafetensorRemote` supports remote safetensor access for conversion workflows. [gguf-py/gguf/utility.py:93-153]()

### Python Quantization for Adapters

The Python quantization utilities include implementations for GGML quantization formats, including `Q8_0`. [gguf-py/gguf/quants.py:57-77]()

### Exporting and Merging LoRA

The existing page describes `export-lora` as an export path that merges LoRA updates into base-model weights to produce a fused model. The supplied file contents do not include the `export-lora` implementation, so its command-line options and exact merge behavior are not detailed here. Sources: [src/llama-adapter.cpp:150-206]()

Sources: [src/llama-adapter.cpp:150-206](), [gguf-py/gguf/utility.py:55-153](), [gguf-py/gguf/metadata.py:19-106](), [gguf-py/gguf/quants.py:57-77]()

---

## Adapter System Architecture Diagram

This diagram connects adapter-file and conversion concepts to the named C++ and Python entities in the adapter workflow. [convert_lora_to_gguf.py:1-194](), [src/llama-adapter.cpp:16-206](), [src/llama-adapter.h:17-88]()

```mermaid
flowchart LR
    subgraph Artifacts["Adapter artifacts"]
        Converter["convert_lora_to_gguf.py"]
        File["GGUF adapter file"]
    end

    subgraph Runtime["llama.cpp runtime"]
        Init["llama_adapter_lora_init_impl"]
        Lora["llama_adapter_lora"]
        Map["ab_map"]
        Lookup["llama_adapter_lora::get_weight"]
        Cvec["llama_adapter_cvec"]
        Apply["llama_adapter_cvec::apply_to"]
    end

    subgraph Operations["GGML operations"]
        Matmul["LoRA update computation"]
        Add["ggml_add"]
    end

    Converter --> File
    File --> Init
    Init --> Lora
    Lora --> Map
    Map --> Lookup
    Lookup --> Matmul
    Cvec --> Apply
    Apply --> Add
```

Sources: [src/llama-adapter.cpp:16-206](), [src/llama-adapter.h:17-88](), [convert_lora_to_gguf.py:1-194]()

---

## References

- LoRA adapter implementation: [src/llama-adapter.h:48-88](), [src/llama-adapter.cpp:140-206]()
- Control-vector implementation: [src/llama-adapter.h:17-40](), [src/llama-adapter.cpp:16-136]()
- LoRA conversion utility: [convert_lora_to_gguf.py:1-194]()
- GGUF metadata and utility support: [gguf-py/gguf/metadata.py:19-120](), [gguf-py/gguf/utility.py:55-153]()
- Adapter pointer management: [include/llama-cpp.h:23-34]()

Sources: [src/llama-adapter.h:17-88](), [src/llama-adapter.cpp:16-206](), [convert_lora_to_gguf.py:1-194](), [include/llama-cpp.h:23-34]()

---

# Page: Supported Model Architectures

# Supported Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-cparams.h](src/llama-cparams.h)
- [src/models/clef.cpp](src/models/clef.cpp)
- [src/models/clover-moe.cpp](src/models/clover-moe.cpp)
- [src/models/deepseek41.cpp](src/models/deepseek41.cpp)
- [src/models/delta-net-base.cpp](src/models/delta-net-base.cpp)
- [src/models/kimi-linear.cpp](src/models/kimi-linear.cpp)
- [src/models/minimax-m3.cpp](src/models/minimax-m3.cpp)
- [src/models/models.h](src/models/models.h)
- [src/models/qwen35moe.cpp](src/models/qwen35moe.cpp)
- [src/models/qwen4exp.cpp](src/models/qwen4exp.cpp)

</details>



`llama.cpp` supports a rich and diverse collection of over 100 distinct model architectures implemented primarily under the `src/models/` directory [tests/test-llama-archs.cpp:1-12](). These include standard dense Transformer architectures, recurrent state-space models like Mamba and RWKV, hybrid linear attention models (e.g., Kimi Linear, Clover MoE, Qwen3.5 MoE), Mixture-of-Experts (MoE) models with complex expert-routing schemes, hyper-connection networks, sparse attention indexers, decision heads (`src/models/clef.cpp`), and diffusion-based LLMs or speculative draft models.

Each architecture is paired with per-architecture Python modules in the `conversion/` directory responsible for checkpoint parsing, tensor mapping, and export to the GGUF binary format [conversion/__init__.py:1-181](), [conversion/gemma.py:1-35]().

This page details the architecture types, their internal implementation, computation graph construction, key C++ classes and functions, and how they bridge natural language model families to code entities.

---

## Architecture Registry and Discovery

Supported architectures are enumerated in the `llm_arch` enum (defined in `src/llama-arch.h`, not shown here). The string identifiers for these architectures are embedded in GGUF metadata as `general.architecture`. During model instantiation, `llama_model_loader` reads this metadata string, resolves the matching enum, and invokes the corresponding architecture subclass in C++ (e.g., `llama_model_deepseek4`, `llama_model_clef`, or `llama_model_minimax_m3`) [src/models/deepseek4.cpp:11-72](), [src/models/clef.cpp:8-25](), [src/models/minimax-m3.cpp:13-39]().

### Mapping Model Names to C++ Classes

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_DS4["DeepSeek-V4 Model"]
        NL_CLEF["Clef Decision Model"]
        NL_MM3["MiniMax-M3 Model"]
    end

    subgraph "CodeEntitySpace"
        ARCH_ENUM["llm_arch Enum\n(src/llama-arch.h)"]
        CLS_DS4["llama_model_deepseek4\n(src/models/deepseek4.cpp:11)"]
        CLS_CLEF["llama_model_clef\n(src/models/clef.cpp:8)"]
        CLS_MM3["llama_model_minimax_m3\n(src/models/minimax-m3.cpp:13)"]
    end

    NL_DS4 --> ARCH_ENUM
    NL_CLEF --> ARCH_ENUM
    NL_MM3 --> ARCH_ENUM

    ARCH_ENUM --> CLS_DS4
    ARCH_ENUM --> CLS_CLEF
    ARCH_ENUM --> CLS_MM3
```

Sources: [src/models/deepseek4.cpp:11-72](), [src/models/clef.cpp:8-25](), [src/models/minimax-m3.cpp:13-39]()

---

## Advanced Transformer, MLA, and Hyper-Connection Variants

Modern foundation models introduce complex architectural topologies that extend beyond standard Transformer decoders. These include Multi-head Latent Attention (MLA), Hyper-Connections (mHC), sparse indexers, decision routing blocks, and Multi-Token Prediction (MTP) heads.

- **DeepSeek-V4 & DeepSeek-V4.1:** Implemented in `src/models/deepseek4.cpp` and `src/models/deepseek41.cpp`, these architectures utilize hyper-connection streams (`dsv4_hc_mult`), Sinkhorn iterations for routing normalization (`dsv4_hc_sinkhorn_iters`), Query-Sparse Attention (QSA) indexers, and Engram n-gram hash embeddings [src/models/deepseek4.cpp:33-44](), [src/models/deepseek41.cpp:23-66]().
- **Clef:** Implemented via `llama_model_clef` in `src/models/clef.cpp`, providing cross-attention decision routing blocks and scoring mechanisms for specialized tasks [src/models/clef.cpp:8-25]().
- **MiniMax-M3:** Implements Grouped-Query Attention with per-head QK-norm, leading-dense followed by routed/shared experts, and MiniMax Sparse Attention (MSA) indexers [src/models/minimax-m3.cpp:13-39]().

```mermaid
graph LR
    Input["Input Tokens"]
    +--> MLA["Multi-Head Latent Attention\n(layer.wq_a / layer.wkv)"]
    +--> HC["Hyper-Connection Mixing\n(layer.hc_attn_fn)"]
    +--> MoE["Routed/Shared MoE Experts\n(layer.ffn_gate_inp)"]
    +--> Indexer["Sparse Attention Indexer\n(indexer_top_k)"]
    +--> Output["Layer Output"]
```

Sources: [src/models/deepseek4.cpp:20-72](), [src/models/clef.cpp:8-25](), [src/models/minimax-m3.cpp:13-39]()

---

## Recurrent, Linear, and Hybrid Architectures (Mamba/RWKV, Gated Delta Net)

Recurrent architectures utilize state-space models (SSMs) or linear attention to reduce inference complexity from quadratic to linear in sequence length by maintaining recurrent state tensors (`conv_states_all`, `ssm_states_all`) [src/models/mamba-base.cpp:37-38]().

### Mamba Base and SSM Integration

The base Mamba builder (`llm_build_mamba_base`) manages 1D convolutions (`ggml_ssm_conv`) and parallel associative scans (`ggml_ssm_scan`) to update state vectors [src/models/mamba-base.cpp:77-128]().

```mermaid
graph TD
    InputTokens["Input Token Embeddings"]
    Conv1D["1D Convolution\n(layer.ssm_conv1d / ggml_ssm_conv)"]
    Silu["SiLU Activation"]
    AssocScan["Parallel Associative Scan\n(ggml_ssm_scan)"]
    StateMem["Recurrent State Memory\n(ssm_states_all)"]
    LayerOutput["Layer Output"]

    InputTokens --> Conv1D --> Silu --> AssocScan --> StateMem --> LayerOutput
```

Sources: [src/models/mamba-base.cpp:37-142]()

### Gated Delta Networks and Chunking

Models like Qwen3.5, Kimi Linear (`src/models/kimi-linear.cpp`), and Clover MoE (`src/models/clover-moe.cpp`) incorporate linear attention layers (Gated Delta Net). The class `llm_build_delta_net_base` implements chunked matrix solvers and state transition helpers (`build_delta_net`, `build_conv_state`, `build_recurrent_attn`) to compute sequence transformations efficiently across hardware backends [src/models/delta-net-base.cpp:8-51](), [src/models/kimi-linear.cpp:4-32](), [src/models/clover-moe.cpp:4-53](). CUDA kernels such as `gated_delta_net_cuda` execute these warp-level reductions and state updates [ggml/src/ggml-cuda/gated_delta_net.cu:10-35]().

Sources: [src/models/delta-net-base.cpp:8-152](), [src/models/kimi-linear.cpp:4-32](), [src/models/clover-moe.cpp:4-53](), [ggml/src/ggml-cuda/gated_delta_net.cu:10-35]()

---

## Mixture-of-Experts (MoE) Models and Routing

MoE architectures scale model parameter capacity by routing tokens through a subset of expert FFN blocks per layer.

### MoE Components and Routing Logic

- **Routed Experts:** Selected via gating tensors like `layer.ffn_gate_inp` and expert weight stacks `layer.ffn_down_exps` [src/models/qwen35moe.cpp:95-96](), [src/models/clover-moe.cpp:102-104]().
- **Shared Experts:** Always-active FFN blocks (`ffn_gate_shexp`, `ffn_up_shexp`, `ffn_down_shexp`) that provide stable dense representations [src/models/qwen35moe.cpp:99-103](), [src/models/clover-moe.cpp:106-111]().
- **CUDA Top-K MoE Execution:** Backend acceleration in CUDA uses `ggml_cuda_op_topk_moe` and `topk_moe_cuda` to fuse softmax, top-$k$ expert selection, group masking, and weight normalization [ggml/src/ggml-cuda/topk-moe.cu:131-150](), [ggml/src/ggml-cuda/topk-moe.cuh:21-28]().

### MoE Transformer Dataflow

```mermaid
graph LR
    TokenInput["Input Token Embeddings"]
    GateInput["Gate Projection\n(layer.ffn_gate_inp)"]
    Router["Top-K Expert Router\n(topk_moe_cuda)"]
    Experts["Routed & Shared Expert FFNs\n(ffn_down_exps / ffn_down_shexp)"]
    Combine["Weighted Expert Combination"]
    Residual["Residual Connection"]
    LayerOutput["Layer Output"]

    TokenInput --> GateInput --> Router --> Experts --> Combine --> Residual --> LayerOutput
```

Sources: [src/models/qwen35moe.cpp:95-104](), [src/models/clover-moe.cpp:102-111](), [ggml/src/ggml-cuda/topk-moe.cu:131-150](), [ggml/src/ggml-cuda/topk-moe.cuh:21-28]()

---

## Model Conversion: Python Conversion Modules

Per-architecture Python modules in `conversion/` parse checkpoints from HuggingFace, perform tensor renaming or dimension adjustments, and emit GGUF files [conversion/gemma.py:1-35]().

### Mapping Natural Language Checkpoints to Conversion Modules

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        HF_GEMMA["GemmaForCausalLM"]
        HF_GEMMA2["Gemma2ForCausalLM"]
        HF_GEMMA3["Gemma3ForConditionalGeneration"]
    end

    subgraph "CodeEntitySpace"
        MOD_GEMMA["conversion/gemma.py\n(GemmaModel / Gemma2Model / Gemma3Model)"]
        BASE_MODEL["conversion/base.py\n(ModelBase)"]
        GGUF_WRITER["gguf.GGUFWriter"]
    end

    HF_GEMMA --> MOD_GEMMA
    HF_GEMMA2 --> MOD_GEMMA
    HF_GEMMA3 --> MOD_GEMMA

    MOD_GEMMA --> BASE_MODEL
    BASE_MODEL --> GGUF_WRITER
```

Sources: [conversion/gemma.py:17-128](), [conversion/base.py:1-25]()

---

# Summary Table: Architecture Categories and Examples

| Category | Characteristics | Key Implementation Files |
|---|---|---|
| **Transformer Dense** | Standard decoder blocks, LayerNorm / RMSNorm variants | `src/models/gemma4.cpp`, `conversion/gemma.py` |
| **Hybrid (MLA, SWA, GDelta)** | Latent attention, sliding window, and gated delta recurrent layers | `src/models/qwen35.cpp`, `src/models/delta-net-base.cpp`, `src/models/kimi-linear.cpp` |
| **Mixture-of-Experts (MoE)** | Routed and shared expert FFNs, group gating | `src/models/qwen35moe.cpp`, `src/models/clover-moe.cpp`, `src/models/deepseek4.cpp`, `ggml/src/ggml-cuda/topk-moe.cu` |
| **Recurrent SSM** | 1D convolution and parallel associative scan | `src/models/mamba-base.cpp`, `ggml/src/ggml-cuda/gated_delta_net.cu` |
| **Advanced Hyper-Connections** | mHC routing, QSA/MSA indexers, multi-token prediction | `src/models/deepseek4.cpp`, `src/models/deepseek41.cpp`, `src/models/clef.cpp`, `src/models/minimax-m3.cpp` |

Sources: [src/models/qwen35.cpp:4-30](), [src/models/delta-net-base.cpp:8-51](), [src/models/kimi-linear.cpp:4-32](), [src/models/clover-moe.cpp:4-53](), [src/models/deepseek4.cpp:11-72](), [src/models/deepseek41.cpp:23-66](), [src/models/clef.cpp:8-25](), [src/models/minimax-m3.cpp:13-39]()

---

# References

- C++ Model Implementations: `src/models/deepseek4.cpp`, `src/models/deepseek41.cpp`, `src/models/clef.cpp`, `src/models/kimi-linear.cpp`, `src/models/clover-moe.cpp`, `src/models/minimax-m3.cpp`, `src/models/qwen4exp.cpp`, `src/models/qwen35moe.cpp`, `src/models/qwen35.cpp`
- Recurrent & DeltaNet Builders: `src/models/mamba-base.cpp`, `src/models/delta-net-base.cpp`
- CUDA Acceleration Kernels: `ggml/src/ggml-cuda/topk-moe.cu`, `ggml/src/ggml-cuda/gated_delta_net.cu`
- Python Conversion Modules: `conversion/gemma.py`, `conversion/base.py`

Sources: [src/models/deepseek4.cpp:1-72](), [src/models/deepseek41.cpp:1-128](), [src/models/clef.cpp:1-100](), [src/models/kimi-linear.cpp:1-32](), [src/models/clover-moe.cpp:1-53](), [src/models/minimax-m3.cpp:1-39](), [src/models/mamba-base.cpp:1-20](), [conversion/gemma.py:1-35]()

---

# Page: GGML Tensor Library

# GGML Tensor Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml.h](ggml/include/ggml.h)
- [ggml/src/ggml.c](ggml/src/ggml.c)

</details>



## Purpose and Scope

This page provides a high-level overview of the GGML library (`ggml/`), which serves as foundation tensor computation engine and runtime substrate for `llama.cpp`. GGML enables efficient multi-dimensional tensor operations, computation graph orchestration, and backend hardware abstraction critical for high-performance large language model (LLM) inference.

As a parent page, this documentation covers the architecture, core components, and integration approach of GGML. Deep dives into its internal mechanics and backend implementations are delegated to child pages:

- **[GGML Core Architecture](#4.1)** — Explores tensors (`ggml_tensor`), operations, computation graphs (`ggml_cgraph`), memory allocators (`ggml-alloc`), the GGUF binary format, and the optimizer (`ggml-opt`).
- **[Backend System and Registration](#4.2)** — Describes the unified backend plugin framework, dynamic backend loading, device management, and registration mechanics (`ggml-backend-reg`).
- **[CPU Backend Implementation](#4.3)** — Details the CPU backend across diverse architectures (x64, ARM, RISC-V, s390x, LoongArch), SIMD optimizations, KleidiAI support, weight repacking strategies, and specialized SGEMM in llamafile.
- **[Quantization in GGML](#4.4)** — Covers the type system for quantized tensors, various quant formats, dequantization techniques, and tooling (`gguf-py` quants.py).

Sources: `ggml/include/ggml.h:1-30`(), `ggml/src/ggml.c:1-15`()

---

## What GGML Is

GGML is a lightweight C library, augmented with C++ backend implementations, designed to provide a minimal yet powerful tensor computation substrate primarily for machine learning inference. Its core capabilities include:

- **Multi-dimensional tensors** (`ggml_tensor`): Supports up to 4-dimensional tensors with native floating-point types like FP32, FP16, BF16, as well as an extensive set of block quantized formats optimized for memory and compute efficiency `[ggml/include/ggml.h:91-93]()`, `[ggml/src/ggml-cpu/ggml-cpu.c:215-240]()`.

- **Tensor operations**: Implements a broad range of tensor operators (`enum ggml_op`) including element-wise arithmetic, matrix multiplication (`GGML_OP_MUL_MAT`), transpositions, convolutions, and advanced fused ops for neural network primitives `[ggml/include/ggml.h:15-17]()`, `[ggml/src/ggml-cpu/ops.cpp:1-10]()`.

- **Computation graphs** (`ggml_cgraph`): Graph-based representation where tensors and operations form nodes in a directed acyclic graph. This allows controlled, reusable forward and backward computations with pre-planned memory allocations `[ggml/include/ggml.h:26-30]()`, `[ggml/include/ggml.h:87-90]`.

- **Hardware abstraction**: Defines a modular backend interface (`ggml_backend_t`) to support execution on CPUs, GPUs, and accelerators. It manages devices, memory buffers, and scheduling uniformly across diverse hardware `[ggml/src/ggml.c:5-9]()`.

### GGML Role in llama.cpp

GGML acts as the core numeric foundation underneath `llama.cpp`, powering model loading, inference execution, efficient memory management, and quantized tensor operations. Its design covaries with `llama.cpp`'s goals of low latency, cross-platform portability, and small memory footprint.

Sources: `ggml/include/ggml.h:11-130`(), `ggml/src/ggml-cpu/ggml-cpu.c:215-240`()

---

## Core Architecture and Compute Model

The GGML core runtime operates around context-based computation graph evaluation:

1. **Context** (`ggml_context`): A pre-allocated memory arena managing all tensor and graph metadata allocations to avoid runtime heap overhead `[ggml/include/ggml.h:35-42]()`.

2. **Tensors** (`ggml_tensor`): Multi-dimensional arrays storing data pointers, shape dimensions (`ne`), strides (`nb`), data type, and links to input tensors forming computational dependencies `[ggml/include/ggml.h:112-129]()`.

3. **Operations and Graphs**: Users build computation graphs by connecting operations producing tensors. Each tensor node holds references to its source tensors to maintain the graph structure (`ggml_cgraph`) `[ggml/include/ggml.h:26-30]()`.

4. **Execution**: Graphs are planned for memory usage and parallel execution across available threads and devices using `ggml_graph_plan()`. Execution happens with `ggml_graph_compute()` or `ggml_graph_compute_with_ctx()` for context-managed memory `[ggml/include/ggml-cpu.h:66-70]()`.

### GGML Compute Flow

```mermaid
sequenceDiagram
    participant User as "UserCode"
    participant CTX as "ggml_context"
    participant T as "ggml_tensor"
    participant G as "ggml_cgraph"
    participant B as "ggml_backend_t"

    User->>CTX: "ggml_init(params)"
    Note over CTX: "Allocates memory buffer."

    User->>T: "ggml_new_tensor_1d(ctx, type, size)"
    Note over T: "Creates tensor header and data."

    User->>T: "ggml_mul(ctx, a, b)"
    Note over T: "Returns new tensor node for multiplication."

    User->>G: "ggml_new_graph(ctx)"
    User->>G: "ggml_build_forward_expand(gf, output_tensor)"
    Note over G: "Expands computation graph from output."

    User->>B: "ggml_graph_compute_with_ctx(ctx, &gf, n_threads)"
    Note over B: "Plans and executes graph."

    B-->>User: "Computed output tensor."
```

Sources: `ggml/include/ggml.h:35-110`(), `ggml/src/ggml-cpu/ggml-cpu.cpp:130-191`()

For detailed discussion on tensor layout, graph planning, autodiff support, and memory management, see the [GGML Core Architecture](#4.1) child page.

---

## Backend System and Registration

GGML provides a unified, extensible backend framework abstracting hardware specifics to support multiple devices and buffer types:

- **Backend Devices** (`ggml_backend_dev_t`): Represent physical or virtual compute units such as CPUs or GPUs. Provide methods to query device type and capabilities `[tests/test-alloc.cpp:115-120]()`.

- **Backend Buffer Types** (`ggml_backend_buffer_type_t`): Describe buffer allocation semantics, alignment, maximum sizes, and memory management for tensor data on devices `[tests/test-alloc.cpp:37-59]()`.

- **Backend Buffers** (`ggml_backend_buffer_t`): Concrete memory allocations on devices used to store tensor data `[tests/test-alloc.cpp:43-47]()`.

- **Backends** (`ggml_backend_t`): Encapsulate execution logic including graph planning and computation tailored to the underlying device and buffer types `[ggml/src/ggml-cpu/ggml-cpu.cpp:112-210]()`.

### GGML Backend Abstraction

```mermaid
classDiagram
    class ggml_backend_dev_t {
        +"iface.get_type()"
        +"iface.supports_op()"
    }

    class ggml_backend_buffer_type_t {
        +"iface.alloc_buffer()"
        +"iface.get_alignment()"
        +"iface.get_max_size()"
    }

    class ggml_backend_buffer_t {
        +size_t size
        +void* base
    }

    class ggml_backend_t {
        +"iface.graph_compute()"
    }

    ggml_backend_dev_t "1" -- "*" ggml_backend_buffer_type_t : "supports"
    ggml_backend_buffer_type_t "1" -- "*" ggml_backend_buffer_t : "creates"
    ggml_backend_t "1" -- "1" ggml_backend_dev_t : "executes on"
```

Sources: `tests/test-alloc.cpp:35-173`(), `ggml/src/ggml-cpu/ggml-cpu.cpp:112-210`()

Dynamic backend registration allows built-in and external backends to be discovered and integrated at runtime, enabling support for emerging accelerators or specialized hardware without modifying the core codebase. For implementation details, see the [Backend System and Registration](#4.2) child page.

---

## CPU Backend Implementation

The CPU backend is the primary reference execution engine in GGML, providing multi-threaded and SIMD-optimized computation:

- **Multi-Architecture Support**: Supports diverse architectures including x86_64 (with SSE, AVX, AVX2, AVX512), ARM (with NEON, SVE), RISC-V, s390x, and LoongArch processors `[ggml/src/ggml-cpu/ggml-cpu.c:46-48]()`, `[ggml/src/ggml-cpu/ggml-cpu.cpp:42-74]()`.

- **Thread Pool and Scheduling**: Implements a thread pool abstraction and a compute plan (`ggml_cplan`) to schedule parallel execution across CPU cores efficiently `[ggml/src/ggml-cpu/ggml-cpu.cpp:130-191]()`, `[ggml/include/ggml-cpu.h:12-25]()`.

- **SIMD-Optimized Kernels**: Provides highly optimized routines for vector operations, quantized dot-products, and matrix multiplications leveraging architecture-specific instruction sets `[ggml/include/ggml-cpu.h:80-111]()`.

- **Third-Party Integrations**: Supports integration with KleidiAI optimizations, llamafile SGEMM algorithms, and weight repacking strategies to maximize performance `[ggml/src/ggml-cpu/ggml-cpu.cpp:17-19]()`, `[ggml/src/ggml-cpu/ggml-cpu.c:50-52]()`.

### CPU Backend Key Components

```mermaid
classDiagram
    class ggml_backend_cpu_context {
        +int n_threads
        +ggml_threadpool_t threadpool
        +ggml_abort_callback abort_callback
        +bool use_ref
    }

    class ggml_backend_cpu {
        +graph_plan_create()
        +graph_plan_free()
        +graph_plan_compute()
        +graph_compute()
    }

    ggml_backend_cpu_context "1" -- "1" ggml_backend_cpu : "provides execution context"
```

Sources: `ggml/src/ggml-cpu/ggml-cpu.c:46-52`(), `ggml/src/ggml-cpu/ggml-cpu.cpp:99-191`()

Comprehensive details on CPU backend ISA variants, SIMD utilization, threading control, and backend-internal optimizations appear in the [CPU Backend Implementation](#4.3) child page.

---

## Quantization in GGML

GGML employs an advanced block quantization framework to compress tensor data for memory reduction and faster inference:

- **Quantization Formats**: Supports a variety of quantized types such as `Q4_0`, `Q8_0`, `Q4_K`, and `Q6_K`, and the IQ format family. These formats pack multiple values into efficient blocks using scale factors and bit packing `[ggml/src/ggml-cpu/ggml-cpu.c:215-240]()`.

- **Dequantization and Accelerated Dot Products**: Registered CPU type traits (`ggml_type_traits_cpu`) provide conversion functions and fused dot-product kernels that operate directly on quantized representations to avoid expensive runtime conversions `[ggml/include/ggml-cpu.h:117-124]()`.

- **Quantization Tooling**: Python tools under `gguf-py`, including `quants.py`, enable analysis and conversion of quantized data formats facilitating usage and experimentation.

### Quantization Conceptual Flow

```mermaid
flowchart LR
    RawFP32Weights["Raw FP32 Weights"]
    Quantization["Block Quantization"]
    QuantizedWeights["Quantized Weights"]
    Dequantization["Dequantization or Fused Dot Product"]
    Execution["Efficient Tensor Operations"]

    RawFP32Weights --> Quantization --> QuantizedWeights --> Dequantization --> Execution
```

Sources: `ggml/src/ggml-cpu/ggml-cpu.c:215-240`(), `ggml/include/ggml-cpu.h:117-124`()

A complete explanation of the quantization type system, numeric properties, and implementation techniques is available in the [Quantization in GGML](#4.4) child page.

---

# Summary Diagram: From Natural Language Space to Code Entity Space in GGML

This diagram maps key conceptual components of GGML to major code entities and files, bridging the user's understanding from natural language descriptions to concrete code elements.

```mermaid
graph TB
    NL_TensorOps["Tensor Operations"]
    NL_Tensors["Multi-dimensional Tensors"]
    NL_Graphs["Computation Graphs"]
    NL_Backends["Hardware Backends"]
    NL_Quantization["Quantization System"]

    Code_ggml_h["ggml/include/ggml.h"]
    Code_ggml_c["ggml/src/ggml.c"]
    Code_ggml_cpu_c["ggml/src/ggml-cpu/ggml-cpu.c"]
    Code_ggml_cpu_cpp["ggml/src/ggml-cpu/ggml-cpu.cpp"]
    Code_ggml_alloc_c["ggml/src/ggml-alloc.c"]
    Code_test_alloc_cpp["tests/test-alloc.cpp"]

    NL_TensorOps --> Code_ggml_h : "Defines struct ggml_tensor, enum ggml_op"
    NL_Tensors --> Code_ggml_h : "Tensors and memory layout"
    NL_Graphs --> Code_ggml_c : "Graph execution, planning"
    NL_Backends --> Code_ggml_cpu_cpp : "CPU backend implementations"
    NL_Backends --> Code_test_alloc_cpp : "Backend buffer and device abstractions"
    NL_Quantization --> Code_ggml_cpu_c : "Quant types and kernels"

    Code_ggml_h --> Code_ggml_c : "Implements core tensor & graph"
    Code_ggml_cpu_c --> Code_ggml_cpu_cpp : "SIMD & threading optimizations"
    Code_ggml_alloc_c --> Code_ggml_c : "Memory allocator"
```

Sources: `ggml/include/ggml.h:1-180`(), `ggml/src/ggml.c:1-229`(), `ggml/src/ggml-cpu/ggml-cpu.c:1-240`(), `ggml/src/ggml-cpu/ggml-cpu.cpp:1-212`(), `ggml/src/ggml-alloc.c:1-192`(), `tests/test-alloc.cpp:1-183`()

---

For deep technical insights into GGML’s internals, please follow the links to the child pages:

- [GGML Core Architecture](#4.1)
- [Backend System and Registration](#4.2)
- [CPU Backend Implementation](#4.3)
- [Quantization in GGML](#4.4)

---

# Page: GGML Core Architecture

# GGML Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml.h](ggml/include/ggml.h)
- [ggml/src/ggml-alloc.c](ggml/src/ggml-alloc.c)
- [ggml/src/ggml.c](ggml/src/ggml.c)

</details>



## Purpose and Scope

This page provides a technical overview of the core architecture of GGML, the tensor computation library underlying the `llama.cpp` codebase. GGML implements tensors, tensor operations (ops), computation graphs, memory management (`ggml-alloc`), the GGUF binary format for model storage, and an optimization framework (`ggml-opt`). It serves as a high-performance foundation for machine learning workloads including inference and fine-tuning.

Key focus areas include the internal representation of tensors and ops, graph building and execution, memory allocation strategies, the GGUF format design, and the optimizer subsystem. Detailed references to core structs, functions, and data flow between components are included, along with mermaid diagrams linking conceptual components to code entities.

Sources: [ggml/include/ggml.h:1-75](), [ggml/src/ggml-alloc.c:1-92](), [ggml/src/ggml.c:57-70]()

---

## Tensor Representation

### Structure: `ggml_tensor`

The centerpiece of GGML's data representation is the `ggml_tensor` struct. It encapsulates metadata and raw data for multi-dimensional tensors (up to 4D) with a flexible layout. Key attributes include:

- **`type`**: The data type of the tensor elements [ggml/include/ggml.h:38-48]().
- **`ne[GGML_MAX_DIMS]`**: Number of elements in each dimension [ggml/include/ggml.h:49-50]().
- **`nb[GGML_MAX_DIMS]`**: Byte stride for each dimension to support non-contiguous layouts like views or transpose [ggml/include/ggml.h:49-50]().
- **`op`**: The operation that produced the tensor [ggml/include/ggml.h:38-48]().
- **`op_params`**: Operation-specific parameters [ggml/include/ggml.h:53-53]().
- **`src[]`**: Source tensors (operands) for the tensor's defining op [ggml/include/ggml.h:51-51]().
- **`view_src`** and **`view_offs`**: Support for view tensors sharing backing data with an offset [ggml/include/ggml.h:38-48]().
- **`data`**: Pointer to the raw data buffer [ggml/include/ggml.h:38-48]().
- **`name`**: Human-readable tensor identifier [ggml/include/ggml.h:55-57]().

```c
struct ggml_tensor {
    enum ggml_type            type;
    struct ggml_backend_buffer * buffer;

    int64_t                  ne[GGML_MAX_DIMS];
    size_t                   nb[GGML_MAX_DIMS];

    enum ggml_op             op;
    int32_t                  op_params[GGML_MAX_OP_PARAMS / 4];

    struct ggml_tensor *     src[GGML_MAX_SRC];
    struct ggml_tensor *     view_src;
    size_t                   view_offs;

    void *                   data;
    char                     name[GGML_MAX_NAME];
};
```

### Tensor Data Layout

Data is stored in row-major order with explicit byte strides (`nb[]`) for each dimension, permitting support for tensor views, slices, and transpositions without memory reallocation or copying [ggml/include/ggml.h:49-50]().

Sources: [ggml/include/ggml.h:38-61]()

---

## Type System and Quantization

### Supported Data Types

GGML supports a type system for tensors, spanning floating-point (`F32`, `F16`, `BF16`), signed integers (`I8`, `I32`), and custom compressed quantization formats (`Q4_0`, `Q5_0`, `Q8_0`) [ggml/include/ggml.h:38-48]().

Diagram: CPU Type Traits Architecture
```mermaid
---
title: "CPU Type Traits Architecture"
---
graph TD
    GGMLTypeTraits["ggml_type_traits_cpu"] --> FromFloat["from_float"]
    GGMLTypeTraits --> VecDot["vec_dot"]
    GGMLTypeTraits --> VecDotType["vec_dot_type"]
    GGMLTypeTraits --> NRows["nrows"]
```

Sources: [ggml/include/ggml.h:38-48]()

---

## Computational Graph Abstraction

GGML constructs computations as directed acyclic graphs (DAGs) where each tensor node references its source tensors (`src[]`) and the operation (`op`) that produces it [ggml/include/ggml.h:51-54]().

### Graph Construction Workflow

- Allocate a context and initialize graph structures [ggml/include/ggml.h:38-60]().
- Create tensors via `ggml_new_tensor_*()` calls [ggml/include/ggml.h:38-60]().
- Define operations using API functions like tensor math ops [ggml/include/ggml.h:38-60]().
- Build and expand the forward computation graph using graph building functions [ggml/include/ggml.h:38-60]().
- Dispatch graph computation to a backend via graph compute functions [ggml/include/ggml.h:38-75]().

Diagram: Computational Graph Data Flow
```mermaid
---
title: "Computational Graph Data Flow"
---
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        DefineF["Define f(x) = a*x^2 + b"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CtxInit["ggml_init"]
        TensorX["ggml_new_tensor_1d"]
        GraphNew["ggml_new_graph"]
        GraphExpand["ggml_build_forward_expand"]
    end

    DefineF --> CtxInit
    CtxInit --> TensorX
    TensorX --> GraphNew
    GraphNew --> GraphExpand
```

Sources: [ggml/include/ggml.h:38-75](), [ggml/src/ggml.c:57-70]()

---

## Memory Management (`ggml-alloc`)

### Allocators

- **`ggml_tallocr`**: A linear allocator over a backend buffer for immutable tensors like weights, maintaining an offset pointer and allocating contiguous aligned blocks [ggml/src/ggml-alloc.c:58-71]().
- **`ggml_dyn_tallocr`**: A dynamic allocator managing multiple chunks and free blocks (`struct tallocr_chunk`), supporting reuse of freed blocks to reduce fragmentation [ggml/src/ggml-alloc.c:112-130]().

### Details and Properties

- All tensor data is allocated with alignment matching the buffer alignment requirements [ggml/src/ggml-alloc.c:50-54]().
- Allocation failures trigger logged errors and abort [ggml/src/ggml-alloc.c:73-89]().
- In-place operations are detected via `ggml_op_can_inplace()` to allow buffer reuse [ggml/src/ggml-alloc.c:22-48]().

Diagram: Memory Allocation Workflow
```mermaid
---
title: "Memory Allocation Workflow"
---
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        AllocateBuffer["Allocate Static and Dynamic Buffer Space"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        TallocrNew["ggml_tallocr_new"]
        TallocrAlloc["ggml_tallocr_alloc"]
        DynTallocrNewChunk["ggml_dyn_tallocr_new_chunk"]
        InsertBlock["ggml_dyn_tallocr_insert_block"]
    end

    AllocateBuffer --> TallocrNew
    TallocrNew --> TallocrAlloc
    TallocrAlloc --> DynTallocrNewChunk
    DynTallocrNewChunk --> InsertBlock
```

Sources: [ggml/src/ggml-alloc.c:1-192]()

---

## GGUF Binary Format

### Format Structure

- **Header**: Contains magic number (`GGML_FILE_MAGIC`) and version [ggml/include/ggml.h:43-44]().
- **Metadata (Key-Value Pairs)**: Stores general model and tokenizer info using typed key-value pairs [ggml/include/ggml.h:38-48]().
- **Tensor Info**: Per-tensor metadata including name, type, shape, and data offset [ggml/include/ggml.h:38-48]().
- **Tensor Data**: Serialized and aligned tensor buffers [ggml/include/ggml.h:62-71]().

Diagram: GGUF File Layout
```mermaid
---
title: "GGUF File Layout"
---
graph TD
    GGUF["GGUFFile"] --> Header["Header"]
    Header --> Metadata["Metadata"]
    Metadata --> TensorInfo["TensorInfo"]
    TensorInfo --> TensorData["TensorData"]
```

Sources: [ggml/include/ggml.h:43-71]()

---

## Optimization Subsystem (`ggml-opt`)

### Core Components

- **`ggml_opt_context`**: Manages optimization state, compute contexts, datasets, and parameters [ggml/include/ggml.h:38-75]().
- **Datasets**: Supports input-output pair loading, sharding, and batching [ggml/include/ggml.h:38-75]().
- **Configuration**: Specifies compute contexts, tensors, and optimization algorithm settings [ggml/include/ggml.h:38-75]().

Diagram: Optimization Data Flow
```mermaid
---
title: "Optimization Data Flow"
---
graph LR
    DatasetInit["ggml_opt_dataset_init"]
    OptCtxInit["ggml_opt_init"]
    ForwardPass["ForwardPass"]
    LossCalc["LossCalculation"]
    BackwardPass["BackwardPass"]
    Optimizer["ParameterUpdate"]

    DatasetInit --> OptCtxInit
    OptCtxInit --> ForwardPass
    ForwardPass --> LossCalc
    LossCalc --> BackwardPass
    BackwardPass --> Optimizer
```

Sources: [ggml/include/ggml.h:38-75]()

---

## Backend Abstraction Layer

GGML abstracts execution over hardware via backend interfaces [ggml/include/ggml.h:38-75](). Execution plans and device descriptors coordinate tensor allocation and kernel dispatch across CPU and hardware accelerators [ggml/src/ggml-alloc.c:58-89]().

Sources: [ggml/include/ggml.h:38-75](), [ggml/src/ggml-alloc.c:58-89]()

---

## Summary

GGML provides the computational substrate for `llama.cpp` featuring:
- Multi-dimensional tensor representations supporting non-contiguous layouts [ggml/include/ggml.h:38-57]().
- Floating-point and quantized types integrated with vectorization traits [ggml/include/ggml.h:38-48]().
- Computation graphs as lazily evaluated DAGs [ggml/include/ggml.h:51-54]().
- Memory allocators tuned for different tensor lifetimes (`ggml_tallocr`, `ggml_dyn_tallocr`) [ggml/src/ggml-alloc.c:58-130]().
- GGUF binary format for serialization and `mmap` loading [ggml/include/ggml.h:43-44]().
- Optimization framework for fine-tuning workloads [ggml/include/ggml.h:38-75]().
- Backend abstraction layer for hardware portability [ggml/src/ggml-alloc.c:58-92]().

Sources: [ggml/include/ggml.h:1-75](), [ggml/src/ggml-alloc.c:1-192](), [ggml/src/ggml.c:57-70]()

---

# Page: Backend System and Registration

# Backend System and Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-backend-meta.cpp](ggml/src/ggml-backend-meta.cpp)
- [ggml/src/ggml-backend.cpp](ggml/src/ggml-backend.cpp)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-moe-cache.cpp](src/llama-moe-cache.cpp)
- [src/llama-moe-cache.h](src/llama-moe-cache.h)

</details>



## Purpose and Scope

This page explains GGML’s backend abstraction and registration system: how backend implementations expose devices, how applications enumerate those devices, and how builds can enable runtime loading of backend plugins. It also covers the buffer-allocation interface, device selection, and the ggml-backend scheduler layer. [ggml/include/ggml-backend.h:1-100](), [ggml/src/ggml-backend-reg.cpp:1-598](), [ggml/src/ggml-backend.cpp:32-92](), [ggml/CMakeLists.txt:85-88]()

The focus is the shared GGML backend layer, rather than the kernels or implementation details of any single accelerator. The repository describes support for CPU, CUDA, HIP, Metal, Vulkan, SYCL, and other backends. [README.md:60-96]()

Sources: [ggml/include/ggml-backend.h:1-100](), [ggml/src/ggml-backend-reg.cpp:1-598](), [ggml/src/ggml-backend.cpp:32-92](), [ggml/CMakeLists.txt:85-88](), [README.md:60-96]()

---

## Type Hierarchy and Relationships

GGML exposes backend objects through opaque handle types and interface structures. The registration layer represents a backend and enumerates its devices; device interfaces provide properties and factories for backend instances and buffer types. [ggml/include/ggml-backend.h:1-100](), [ggml/src/ggml-backend-reg.cpp:186-205]()

| Handle | Entity represented | Role |
|---|---|---|
| `ggml_backend_reg_t` | Backend registration | Provides backend metadata and device enumeration. [ggml/src/ggml-backend-reg.cpp:186-205]() |
| `ggml_backend_dev_t` | Device | Represents a device exposed by a backend. [ggml/include/ggml-backend.h:1-100]() |
| `ggml_backend_buffer_type_t` | Buffer type | Describes a device-associated allocation strategy. [ggml/src/ggml-backend.cpp:34-46]() |
| `ggml_backend_buffer_t` | Buffer | Represents allocated backend memory. [ggml/src/ggml-backend.cpp:39-46]() |
| `ggml_backend_t` | Backend instance | Represents an initialized backend execution context. [ggml/include/ggml-backend.h:1-100]() |

### Backend Entities Interactions

**Diagram: Backend registration, device, allocation, and execution entities**

```mermaid
graph TD
    R["ggml_backend_reg_t"]
    D["ggml_backend_dev_t"]
    BT["ggml_backend_buffer_type_t"]
    B["ggml_backend_buffer_t"]
    BE["ggml_backend_t"]

    R -->|"device enumeration"| D
    D -->|"init_backend"| BE
    D -->|"buffer type"| BT
    BT -->|"alloc_buffer"| B
    BE -.->|"associated device"| D
    BT -.->|"associated device"| D
    B -.->|"allocated from"| BT
```

Sources: [ggml/include/ggml-backend.h:1-100](), [ggml/src/ggml-backend-reg.cpp:186-205](), [ggml/src/ggml-backend.cpp:34-46]()

---

## Backend Interfaces

### Backend Registration Interface (`ggml_backend_reg_i`)

A backend registration exposes a name and device enumeration operations. `get_name` identifies the backend, `dev_count` reports its device count, and `dev_get` returns a device handle for a given index. [ggml/src/ggml-backend-reg.cpp:186-205]()

Sources: [ggml/src/ggml-backend-reg.cpp:186-205]()

### Device Interface (`ggml_backend_dev_i`)

A device represents a usable backend target. Its interface includes operations for initializing a backend instance, obtaining buffer types, and querying whether the device supports operations. Device properties and capabilities are accessed through the backend API. [ggml/include/ggml-backend.h:1-100](), [ggml/src/ggml-backend-meta.cpp:118-160]()

The meta-backend implementation illustrates that device properties are not merely labels: it obtains memory information from constituent devices and combines capability flags. Its `supports_op` implementation requires all constituent devices to support the operation. [ggml/src/ggml-backend-meta.cpp:99-159]()

Sources: [ggml/include/ggml-backend.h:1-100](), [ggml/src/ggml-backend-meta.cpp:99-159]()

### Backend Compute Context Interface (`ggml_backend_i`)

A `ggml_backend_t` is the initialized execution context associated with a device. The backend API abstracts graph execution and synchronization so callers can use a common interface across implementations. [ggml/include/ggml-backend.h:1-100]()

Sources: [ggml/include/ggml-backend.h:1-100]()

---

## Backend Registration and Discovery

### Static Backend Registration

Backends compiled into GGML register through backend-specific registration functions, which are selected according to build configuration. The registry collects backend registrations and their devices for later enumeration. [ggml/src/ggml-backend-reg.cpp:115-205]()

The project supports a range of backends, including BLAS, CANN, CUDA, HIP, Hexagon, IBM zDNN, MUSA, Metal, OpenCL, OpenVINO, RPC, SYCL, VirtGPU, Vulkan, WebGPU, and ZenDNN. [README.md:76-96]()

| Backend family | Example registration function |
|---|---|
| CUDA | `ggml_backend_cuda_reg()` [ggml/src/ggml-backend-reg.cpp:115-174]() |
| Metal | `ggml_backend_metal_reg()` [ggml/src/ggml-backend-reg.cpp:115-174]() |
| SYCL | `ggml_backend_sycl_reg()` [ggml/src/ggml-backend-reg.cpp:115-174]() |
| Vulkan | `ggml_backend_vk_reg()` [ggml/src/ggml-backend-reg.cpp:115-174]() |
| CPU | `ggml_backend_cpu_reg()` [ggml/src/ggml-backend-reg.cpp:115-174]() |
| RPC | `ggml_backend_rpc_reg()` [ggml/src/ggml-backend-reg.cpp:115-174]() |

Sources: [ggml/src/ggml-backend-reg.cpp:115-205](), [README.md:76-96]()

### Dynamic Backend Loading

Dynamic backend loading is controlled by `GGML_BACKEND_DL`. The GGML CMake configuration declares this option and the `GGML_BACKEND_DIR` cache path; dynamic backend loading requires shared libraries. [ggml/CMakeLists.txt:85-88](), [ggml/src/CMakeLists.txt:188-190]()

At runtime, the registry searches for candidate backend libraries, loads them, checks their score, and—when accepted—calls the backend initialization entry point to obtain its registration. The registry then incorporates the registration and its devices. [ggml/src/ggml-backend-reg.cpp:111-251]()

**Diagram: Dynamic backend discovery and registration**

```mermaid
sequenceDiagram
    participant Runtime as "Runtime"
    participant Registry as "ggml_backend_registry"
    participant Loader as "Dynamic library loader"
    participant Plugin as "Backend shared library"

    Runtime->>Registry: "Enumerate devices"
    Registry->>Loader: "Find candidate libraries"
    Loader->>Plugin: "Load library"
    Registry->>Plugin: "Resolve and call ggml_backend_score"
    Plugin-->>Registry: "Return score"
    alt "Backend accepted"
        Registry->>Plugin: "Resolve and call ggml_backend_init"
        Plugin-->>Registry: "Return ggml_backend_reg_t"
        Registry->>Registry: "Register backend and devices"
        Registry-->>Runtime: "Expose registered devices"
    else "Backend not accepted"
        Registry->>Loader: "Discard candidate"
    end
```

Sources: [ggml/src/ggml-backend-reg.cpp:111-251](), [ggml/CMakeLists.txt:85-88](), [ggml/src/CMakeLists.txt:188-190]()

---

## Device Selection and Memory Allocation

### Device Enumeration and Selection

The registry provides a global device enumeration API: `ggml_backend_dev_count()` reports the number of registered devices, and `ggml_backend_dev_get()` returns a device by index. Device properties can then be queried to inspect device type and other exposed characteristics. [ggml/include/ggml-backend.h:1-100](), [ggml/src/ggml-backend-reg.cpp:1-115]()

**Diagram: From device enumeration to backend initialization**

```mermaid
flowchart TD
    App["Application"]
    Count["ggml_backend_dev_count"]
    Get["ggml_backend_dev_get"]
    Props["ggml_backend_dev_get_props"]
    Select["Select a device"]
    Init["ggml_backend_dev_init_backend"]
    Compute["Backend graph execution"]

    App --> Count
    Count --> Get
    Get --> Props
    Props --> Select
    Select --> Init
    Init --> Compute
```

Sources: [ggml/include/ggml-backend.h:1-100](), [ggml/src/ggml-backend-reg.cpp:1-115]()

### Buffer Allocation Abstraction

A buffer type is an allocation interface associated with a backend device. `ggml_backend_buft_name()` retrieves its name, while `ggml_backend_buft_alloc_buffer()` allocates a buffer through that type. A zero-sized allocation is handled by creating a dummy buffer. [ggml/src/ggml-backend.cpp:32-46]()

For allocating buffers for multiple tensors, `ggml_backend_buft_alloc_buffer_n()` first uses a backend-provided `alloc_buffer_n` callback when available; otherwise, it uses the default allocation plan. That plan accounts for alignment and maximum buffer size, can split the tensors across multiple buffers, and combines multiple resulting buffers into a multi-buffer allocation. [ggml/src/ggml-backend.cpp:48-89](), [ggml/src/ggml-backend.cpp:91-178]()

| Operation | Function | Behavior |
|---|---|---|
| Name lookup | `ggml_backend_buft_name()` | Calls the buffer type’s `get_name` interface callback. [ggml/src/ggml-backend.cpp:34-37]() |
| Single allocation | `ggml_backend_buft_alloc_buffer()` | Calls the allocator callback, or initializes a dummy buffer when size is zero. [ggml/src/ggml-backend.cpp:39-46]() |
| Multi-tensor allocation | `ggml_backend_buft_alloc_buffer_n()` | Uses the custom callback if provided, otherwise the default planning and allocation path. [ggml/src/ggml-backend.cpp:91-178]() |
| Alignment query | `ggml_backend_buft_get_alignment()` | Calls the buffer type’s alignment callback. [ggml/src/ggml-backend.cpp:180-183]() |
| Maximum-size query | `ggml_backend_buft_get_max_size()` | Calls the optional maximum-size callback, defaulting to `SIZE_MAX`. [ggml/src/ggml-backend.cpp:185-192]() |

Sources: [ggml/src/ggml-backend.cpp:32-46](), [ggml/src/ggml-backend.cpp:48-89](), [ggml/src/ggml-backend.cpp:91-192]()

---

## CPU Backend Variants and Runtime Feature Detection

GGML exposes CPU-related build options including instruction-set flags, CPU high-bandwidth memory support, runtime weight repacking, and optional KleidiAI kernels. The options include SSE4.2, AVX, AVX2, AVX-512 variants, AMX, LoongArch extensions, RISC-V extensions, `GGML_CPU_HBM`, `GGML_CPU_REPACK`, and `GGML_CPU_KLEIDIAI`. [ggml/CMakeLists.txt:151-181]()

The build configuration sets defaults for several CPU instruction options according to `GGML_NATIVE` and the build context. For example, the defaults for AVX and AVX2 follow `INS_ENB`, while several RISC-V options default to enabled and some AVX-512 and AMX options default to disabled. [ggml/CMakeLists.txt:105-110](), [ggml/CMakeLists.txt:140-181]()

Sources: [ggml/CMakeLists.txt:105-110](), [ggml/CMakeLists.txt:140-181]()

---

## Summary Diagrams: Bridging Concepts to Code Entities

### Backend Plugin Architecture Overview

This diagram maps the general concepts of the backend registry, dynamic loading, and device registration to their corresponding code entities in `ggml-backend-reg.cpp` and CMake files. [ggml/src/ggml-backend-reg.cpp:111-251]()

```mermaid
graph TD
    Concept["BackendPluginSystem"]
    Registry["ggml_backend_registry"]
    StaticRegistration["ggml_backend_XXX_reg"]
    DynamicLoading["GGML_BACKEND_DL"]
    Score["ggml_backend_score"]
    Init["ggml_backend_init"]
    Registration["ggml_backend_reg_t"]
    Devices["ggml_backend_dev_t"]

    Concept --> Registry
    Registry --> StaticRegistration
    Registry --> DynamicLoading
    DynamicLoading --> Score
    Score --> Init
    Init --> Registration
    Registration --> Devices
```

Sources: [ggml/src/ggml-backend-reg.cpp:111-251](), [ggml/CMakeLists.txt:85-88]()

### Device Selection and Buffer Allocation Pipeline

This diagram bridges natural language concepts of device selection and memory allocation to the underlying function and structure symbols defined in `ggml-backend.h` and `ggml-backend.cpp`. [ggml/include/ggml-backend.h:1-100](), [ggml/src/ggml-backend.cpp:32-46]()

```mermaid
flowchart LR
    App["Application"]
    Count["ggml_backend_dev_count"]
    Get["ggml_backend_dev_get"]
    Props["ggml_backend_dev_get_props"]
    Device["Selected ggml_backend_dev_t"]
    BufferType["ggml_backend_buffer_type_t"]
    Allocate["ggml_backend_buft_alloc_buffer"]
    Buffer["ggml_backend_buffer_t"]
    Backend["ggml_backend_t"]

    App --> Count --> Get --> Props --> Device
    Device --> BufferType --> Allocate --> Buffer
    Device --> Backend
```

Sources: [ggml/include/ggml-backend.h:1-100](), [ggml/src/ggml-backend.cpp:32-46]()

---

## Conclusion

GGML’s backend system separates backend registration, device discovery, buffer allocation, and execution behind common interfaces. Static registrations and optional dynamic loading make implementations discoverable through the registry; device and buffer APIs then provide shared entry points for selection, allocation, and execution. [ggml/src/ggml-backend-reg.cpp:111-251](), [ggml/include/ggml-backend.h:1-100](), [ggml/src/ggml-backend.cpp:32-46](), [ggml/CMakeLists.txt:85-88]()

Sources: [ggml/src/ggml-backend-reg.cpp:111-251](), [ggml/include/ggml-backend.h:1-100](), [ggml/src/ggml-backend.cpp:32-46](), [ggml/CMakeLists.txt:85-88]()

---

# Page: CPU Backend Implementation

# CPU Backend Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cpu/ggml-cpu.c](ggml/src/ggml-cpu/ggml-cpu.c)
- [ggml/src/ggml-cpu/ggml-cpu.cpp](ggml/src/ggml-cpu/ggml-cpu.cpp)
- [ggml/src/ggml-cpu/llamafile/sgemm.cpp](ggml/src/ggml-cpu/llamafile/sgemm.cpp)
- [ggml/src/ggml-cpu/ops.h](ggml/src/ggml-cpu/ops.h)
- [ggml/src/ggml-cpu/simd-gemm.h](ggml/src/ggml-cpu/simd-gemm.h)
- [ggml/src/ggml-cpu/spacemit/ime2_kernels.cpp](ggml/src/ggml-cpu/spacemit/ime2_kernels.cpp)
- [ggml/src/ggml-cpu/spacemit/rvv_kernels.cpp](ggml/src/ggml-cpu/spacemit/rvv_kernels.cpp)
- [ggml/src/ggml-cpu/spacemit/rvv_kernels.h](ggml/src/ggml-cpu/spacemit/rvv_kernels.h)
- [ggml/src/ggml-cpu/vec.cpp](ggml/src/ggml-cpu/vec.cpp)
- [ggml/src/ggml-cpu/vec.h](ggml/src/ggml-cpu/vec.h)

</details>



## Purpose and Scope

This page details the CPU backend implementation within GGML, which underpins high-performance LLM inference in `llama.cpp` on CPU platforms. The CPU backend serves as a foundational compute substrate supporting multiple architectures (x64, ARM, RISC-V, s390x, LoongArch) with extensive SIMD optimizations, runtime feature detection, custom buffer types, KleidiAI integration, SpacemIT RISC-V Vector (`RVV`) kernels, and tiled matrix multiplication.

Sources: [ggml/src/ggml-cpu/ggml-cpu.cpp:42-74]()

---

## Architecture Overview

The CPU backend is implemented as a modular component within the GGML backend registry system. It provides standard tensor buffer management, multi-threaded task distribution via threadpools, and graph execution routines.

### CPU Backend Architecture Stack

```mermaid
graph TB
    subgraph "ApplicationLayer"
        App["llama_context"]
    end
    
    subgraph "GGMLCore"
        Graph["ggml_cgraph"]
        Sched["ggml_backend_sched_compute_splits"]
    end
    
    subgraph "BackendRegistry"
        Reg["ggml_backend_registry"]
        RegInit["ggml_backend_cpu_reg"]
    end
    
    subgraph "CPUBackendInterface"
        CPUReg["ggml_backend_reg_t"]
        InitFn["ggml_backend_cpu_init"]
        CPUBackend["ggml_backend_t"]
        CPUContext["ggml_backend_cpu_context"]
    end
    
    subgraph "ExtraBufferTypes"
        AMX["ggml_backend_amx_buffer_type"]
        SpacemIT["ggml_backend_cpu_riscv64_spacemit_buffer_type"]
        KleidiAI["ggml_backend_cpu_kleidiai_buffer_type"]
        Repack["ggml_backend_cpu_repack_buffer_type"]
    end
    
    subgraph "OperationExecution"
        GraphCompute["ggml_backend_cpu_graph_compute"]
        ComputeForward["ggml_graph_compute"]
        TypeTraits["type_traits_cpu"]
    end
    
    App --> Graph
    Graph --> Sched
    Sched --> Reg
    Reg --> RegInit
    RegInit --> CPUReg
    CPUReg --> InitFn
    InitFn --> CPUBackend
    CPUBackend --> CPUContext
    CPUContext --> ExtraBufferTypes
    CPUContext --> GraphCompute
    GraphCompute --> ComputeForward
    ComputeForward --> TypeTraits
```
Sources: [ggml/src/ggml-cpu/ggml-cpu.cpp:42-191]()

### Key Backend Interface Components

| Component | Type | Purpose | Location |
| :--- | :--- | :--- | :--- |
| `ggml_backend_cpu_context` | Struct | Manages thread counts, threadpools, work buffers, and abort callbacks. | [ggml/src/ggml-cpu/ggml-cpu.cpp:99-110]() |
| `ggml_backend_cpu_graph_compute` | Function | Executes a `ggml_cgraph` structure using the CPU backend threadpool and work memory. | [ggml/src/ggml-cpu/ggml-cpu.cpp:170-191]() |
| `ggml_backend_cpu_get_extra_buffer_types` | Function | Registers accelerated hardware buffer types (AMX, SpacemIT RVV, KleidiAI, Repack). | [ggml/src/ggml-cpu/ggml-cpu.cpp:42-74]() |
| `type_traits_cpu` | Array | Maps each `ggml_type` to its corresponding CPU dot product, conversion, and quantization routines. | [ggml/src/ggml-cpu/ggml-cpu.c:218-239]() |

Sources: [ggml/src/ggml-cpu/ggml-cpu.cpp:42-191](), [ggml/src/ggml-cpu/ggml-cpu.c:218-239]()

---

## Instruction Set Variants and Feature Detection

The CPU backend integrates support for diverse hardware architectures, utilizing runtime feature flags and compile-time target selections.

*   **x86/x64**: Leverages AVX, AVX2, AVX-512, and AVX512BF16 instructions [ggml/src/ggml-cpu/vec.cpp:148-172](), alongside AMX extensions for Intel Sapphire Rapids via specialized buffer allocation [ggml/src/ggml-cpu/ggml-cpu.cpp:46-50]().
*   **ARM**: Employs ARM NEON, SVE, SVE2 widened operations (`svmlalb_f32`), and DotProd instructions [ggml/src/ggml-cpu/vec.h:17-39]().
*   **RISC-V**: Supports standard RISC-V Vector (RVV) extensions (`__riscv_v`) with dynamic VLEN discovery (`ggml_riscv_arch_features`) [ggml/src/ggml-cpu/ggml-cpu.c:98-102](), including specialized SpacemIT IME/RVV kernels [ggml/src/ggml-cpu/spacemit/rvv_kernels.h:43-95]().
*   **s390x & LoongArch**: Supports IBM Z vector facilities (`VXE`, `VXE2`) [ggml/src/ggml-cpu/ops.h:12-18]() and LoongArch Vector Extension (LSX/LASX).

Sources: [ggml/src/ggml-cpu/ggml-cpu.c:98-102](), [ggml/src/ggml-cpu/ggml-cpu.cpp:46-50](), [ggml/src/ggml-cpu/ops.h:12-18](), [ggml/src/ggml-cpu/vec.h:17-39](), [ggml/src/ggml-cpu/vec.cpp:148-172](), [ggml/src/ggml-cpu/spacemit/rvv_kernels.h:43-95]()

---

## SIMD Mappings, Vectorized Kernels, and Tiled Matmul

Fundamental mathematical primitives (dot products, activations, reductions) are implemented in `vec.cpp` and `vec.h` using architecture-specific SIMD primitives.

### Vectorized Dot Product & Tiled GEMM Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Op["Compute matrix multiplication C = A * B using tiled SIMD microkernels"]
    end

    subgraph "CodeEntitySpace"
        SimdGemm["simd_gemm"]
        Ukernel["simd_gemm_ukernel"]
        VecFMA["GGML_F32_VEC_FMA"]
        VecLoad["GGML_F32_VEC_LOAD"]
    end

    NL_Op --> SimdGemm
    SimdGemm --> Ukernel
    Ukernel --> VecLoad
    Ukernel --> VecFMA
```
Sources: [ggml/src/ggml-cpu/simd-gemm.h:110-151]()

- `simd_gemm` partitions $M \times N$ matrix multiplication into tiles determined by compile-time block sizes (`GEMM_RM`, `GEMM_RN`) and vector register types (`GGML_F32_EPR`) [ggml/src/ggml-cpu/simd-gemm.h:15-21]() and [ggml/src/ggml-cpu/simd-gemm.h:110-151]().
- `simd_gemm_ukernel` handles inner accumulation loops over $K$, loading vector strips from $B$ and broadcasting elements from $A$ to perform fused multiply-adds [ggml/src/ggml-cpu/simd-gemm.h:24-57]().
- `ggml_vec_dot_f32` provides highly unrolled vector dot products across SVE, RVV, and generic SIMD backends [ggml/src/ggml-cpu/vec.cpp:11-137]().

Sources: [ggml/src/ggml-cpu/simd-gemm.h:15-151](), [ggml/src/ggml-cpu/vec.cpp:11-137]()

---

## Repack Operations

Repacking transforms quantized tensor weights into interleaved layouts optimized for SIMD execution units, improving cache locality during GEMV and GEMM workloads.

- Specialized block structures (e.g., `block_q8_0x4`) interleave quantization blocks to match vector register lane layouts [ggml/src/ggml-cpu/repack.h:1-48]().
- Repacking routines normalize and convert floating-point weight matrices into hardware-friendly packed formats with associated scale factors [ggml/src/ggml-cpu/ggml-cpu.cpp:64-68]().

Sources: [ggml/src/ggml-cpu/repack.h:1-48](), [ggml/src/ggml-cpu/ggml-cpu.cpp:64-68]()

---

## KleidiAI and llamafile SGEMM

### KleidiAI Integration
KleidiAI provides ARM-optimized micro-kernels targeting SME, dotproduct, and i8mm instruction sets [ggml/src/ggml-cpu/ggml-cpu.cpp:58-62](). Packed buffers are registered with the CPU backend buffer types under the `"KLAI"` identifier [ggml/src/ggml-cpu/ggml-cpu.cpp:58-62]().

### llamafile SGEMM Kernel
The `llamafile/sgemm.cpp` library implements multi-threaded CPU matrix multiplication optimized for contiguous $C = A^T \times B$ matrix operations [ggml/src/ggml-cpu/llamafile/sgemm.cpp:33-37]().
- Uses architectural vector registers (`VECTOR_REGISTERS`) to determine optimal unrolling depth [ggml/src/ggml-cpu/llamafile/sgemm.cpp:66-70]().
- Implements platform-specific `madd` templates for SSE, AVX, AVX-512, ARM NEON, and RISC-V Vector [ggml/src/ggml-cpu/llamafile/sgemm.cpp:133-195]().

Sources: [ggml/src/ggml-cpu/ggml-cpu.cpp:58-62](), [ggml/src/ggml-cpu/llamafile/sgemm.cpp:33-195]()

---

## SpacemIT RISC-V Vector Kernels

For platforms featuring SpacemIT RISC-V processors (such as the K1 chip with RVV and Zfh extensions), `ggml-cpu` incorporates dedicated SIMD kernels in `spacemit/` [ggml/src/ggml-cpu/spacemit/rvv_kernels.h:1-97]() and `spacemit/ime2_kernels.cpp` [ggml/src/ggml-cpu/spacemit/ime2_kernels.cpp:35-124]().

### SpacemIT RISC-V Vector Execution Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_RVV["Execute optimized SpacemIT RVV FlashAttention and Quantized GEMM kernels"]
    end

    subgraph "CodeEntitySpace"
        FlashAttn["forward_flash_attn_ext_f16_tiled_vlen1024_vf16"]
        RmsNorm["forward_rms_norm_f32"]
        ExpApprox["rvv_expf_approx_f32m2"]
        GemmRef["gemm_kernel_i8i2k_mrow_ref"]
    end

    NL_RVV --> FlashAttn
    FlashAttn --> RmsNorm
    RmsNorm --> ExpApprox
    FlashAttn --> GemmRef
```
Sources: [ggml/src/ggml-cpu/spacemit/rvv_kernels.h:43-95](), [ggml/src/ggml-cpu/spacemit/ime2_kernels.cpp:35-124]()

- **FlashAttention Extensions**: `forward_flash_attn_ext_f16_tiled_vlen1024_vf16` implements tiled FlashAttention for 1024-bit VLEN vector registers with FP16 precision [ggml/src/ggml-cpu/spacemit/rvv_kernels.h:54-59]().
- **Activation & Normalization**: `forward_rms_norm_f32` and `rvv_expf_approx_f32m2` provide vectorized Root Mean Square Normalization and approximated exponential functions using RVV intrinsic vector types (`vfloat32m2_t`) [ggml/src/ggml-cpu/spacemit/rvv_kernels.h:61-63]() and [ggml/src/ggml-cpu/spacemit/rvv_kernels.cpp:58-88]().
- **Quantized GEMM Kernels**: `gemm_kernel_i8i2k_mrow_ref` implements row-quantized integer matrix multiplication kernels supporting Q2_K/Q3_K weight variants (`i8i2k`, `i8i3k`) [ggml/src/ggml-cpu/spacemit/ime2_kernels.cpp:35-167]().

Sources: [ggml/src/ggml-cpu/spacemit/rvv_kernels.h:43-95](), [ggml/src/ggml-cpu/spacemit/rvv_kernels.cpp:58-131](), [ggml/src/ggml-cpu/spacemit/ime2_kernels.cpp:35-167]()

---

## Summary Table: CPU Backend Components and Responsibilities

| Area | Key Code Entities | Description |
| :--- | :--- | :--- |
| Backend Lifecycle | `ggml_backend_cpu_context`, `ggml_backend_cpu_graph_compute` | Manages threadpool execution, work buffers, and graph plan dispatch. |
| SIMD Mappings | `simd-gemm.h`, `simd_gemm`, `ggml_vec_dot_f32` | Tiled matrix multiplication and architecture-agnostic vectorized dot products. |
| Repack Operations | `ggml_backend_cpu_repack_buffer_type`, `repack.h` | Interleaves quantized weights to optimize SIMD vector lane utilization. |
| KleidiAI & llamafile | `ggml_backend_cpu_kleidiai_buffer_type`, `llamafile/sgemm.cpp` | ARM SME/i8mm micro-kernels and cache-aware multi-threaded SGEMM. |
| SpacemIT RVV Kernels | `spacemit_kernels::rvv`, `gemm_kernel_i8i2k_mrow_ref` | Specialized RISC-V Vector (RVV) FlashAttention, RMSNorm, and Q-K matrix kernels. |

Sources: [ggml/src/ggml-cpu/ggml-cpu.cpp:42-191](), [ggml/src/ggml-cpu/simd-gemm.h:110-151](), [ggml/src/ggml-cpu/llamafile/sgemm.cpp:33-195](), [ggml/src/ggml-cpu/spacemit/rvv_kernels.h:43-95](), [ggml/src/ggml-cpu/spacemit/ime2_kernels.cpp:35-124]()

---

# Page: Quantization in GGML

# Quantization in GGML

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cuda/common.cuh](ggml/src/ggml-cuda/common.cuh)
- [ggml/src/ggml-cuda/cp-async.cuh](ggml/src/ggml-cuda/cp-async.cuh)
- [ggml/src/ggml-cuda/graph.cuh](ggml/src/ggml-cuda/graph.cuh)
- [ggml/src/ggml-cuda/mmq-few.cu](ggml/src/ggml-cuda/mmq-few.cu)
- [ggml/src/ggml-cuda/mmq-few.cuh](ggml/src/ggml-cuda/mmq-few.cuh)
- [ggml/src/ggml-cuda/mmq-load-tiles.cuh](ggml/src/ggml-cuda/mmq-load-tiles.cuh)
- [ggml/src/ggml-cuda/mmvq.cu](ggml/src/ggml-cuda/mmvq.cu)
- [ggml/src/ggml-cuda/quantize.cu](ggml/src/ggml-cuda/quantize.cu)
- [ggml/src/ggml-cuda/quantize.cuh](ggml/src/ggml-cuda/quantize.cuh)
- [tests/test-fp8.cpp](tests/test-fp8.cpp)

</details>



## Purpose and Scope

This page describes GGML’s quantized block types, reference CPU quantization and dequantization functions, GPU-accelerated CUDA dequantization and quantization kernels (`quantize.cu`, `mmvq.cu`, `mmq-few.cu`), FP8/FP4 support, importance matrix (`imatrix`) quantization, and unit testing frameworks. It focuses on the internal implementation of tensor quantization in the GGML library.

Sources: [ggml/src/ggml-common.h:86-255](), [ggml/src/ggml-cuda/quantize.cuh:1-76](), [ggml/src/ggml-cuda/quantize.cu:1-187]()

---

## Overview

GGML represents low-bit values using fixed-size blocks where each block encapsulates packed quantized payloads alongside necessary scaling factors and metadata (such as minimum values or high-bit arrays). The structure layouts and block sizes are defined in `ggml-common.h` [ggml/src/ggml-common.h:180-255](), while reference quantizers and row dequantizers are declared in `ggml-quants.h` and implemented in `ggml-quants.c`. Hardware-accelerated backends such as CUDA implement matching device-side dequantization routines, matrix multiplication quantization kernels (`mmq`), and asynchronous memory pipelines (`cp-async.cuh`) [ggml/src/ggml-cuda/cp-async.cuh:1-77]().

Sources: [ggml/src/ggml-common.h:180-255](), [ggml/src/ggml-cuda/cp-async.cuh:1-77](), [ggml/src/ggml-cuda/quantize.cuh:1-76]()

---

## GGML Type System and Quantization Formats

`QK_*` macros specify the number of dequantized elements per block, and `QK_K` (256) defines the super-block size [ggml/src/ggml-common.h:86-89](). Compile-time `static_assert` statements verify that block struct sizes match expectations [ggml/src/ggml-common.h:185-255]().

| Format | Elements per block (`QK_*`) | Block Struct Name | Layout Details |
|---|---:|---|---|
| `q1_0` | 128 | `block_q1_0` | FP16 delta `d` and 1 bit per element in `qs` [ggml/src/ggml-common.h:180-185]() |
| `q2_0` | 64 | `block_q2_0` | FP16 delta `d` and 2 bits per element in `qs` [ggml/src/ggml-common.h:187-192]() |
| `q4_0` | 32 | `block_q4_0` | FP16 delta `d` and 4-bit nibbles in `qs` [ggml/src/ggml-common.h:194-199]() |
| `q4_1` | 32 | `block_q4_1` | FP16 delta `d`, FP16 minimum `m`, and 4-bit nibbles in `qs` [ggml/src/ggml-common.h:201-212]() |
| `mxfp4` | 32 | `block_mxfp4` | Byte `e` and 4-bit values in `qs` [ggml/src/ggml-common.h:214-219]() |
| `nvfp4` | 64 | `block_nvfp4` | Four 1-byte scales per 16-element sub-block, 4-bit values in `qs` [ggml/src/ggml-common.h:221-227]() |
| `q5_0` | 32 | `block_q5_0` | FP16 delta `d`, high bits in `qh`, lower nibbles in `qs` [ggml/src/ggml-common.h:229-235]() |
| `q5_1` | 32 | `block_q5_1` | FP16 `d` and `m`, high bits in `qh`, lower nibbles in `qs` [ggml/src/ggml-common.h:237-249]() |
| `q8_0` | 32 | `block_q8_0` | FP16 delta `d` and signed 8-bit integers in `qs` [ggml/src/ggml-common.h:251-255]() |

Sources: [ggml/src/ggml-common.h:86-255]()

---

## Implementation: Quantization and Dequantization Functions

### Reference CPU Implementations

Reference routines used for deterministic model creation and fallback execution handle scalar conversion between standard floating-point arrays and quantized block layouts.

Sources: [ggml/src/ggml-quants.c:39-229]()

### CUDA Quantization and Kernel Execution Space

CUDA acceleration implements optimized device-side kernels for quantization and mixed-precision matrix multiplication (`mmq`, `mmvq`, and `mmq-few`). For instance, `quantize_q8_1` computes block-wise absolute maximums using warp-level reductions [ggml/src/ggml-cuda/quantize.cu:53-101](), while `quantize_mmq_nvfp4` handles Blackwell FP4 and NVFP4 scale factor determination and scatter operations [ggml/src/ggml-cuda/quantize.cu:127-187]().

```mermaid
graph TD
    HostFloat["float* x_ptr"] -->|Launch Kernel| QuantizeQ81["quantize_q8_1() ggml/src/ggml-cuda/quantize.cu"]
    QuantizeQ81 -->|Warp Reduction| WarpMax["warp_reduce_max<QK8_1>()"]
    WarpMax -->|Store Block Scale| BlockQ81["block_q8_1* y"]
    
    HostFloat -->|NVFP4 Quantize| QuantNvfp4["quantize_mmq_nvfp4() ggml/src/ggml-cuda/quantize.cu"]
    QuantNvfp4 -->|Compute Amax| WarpReduceAmax["warp_reduce_max<WARP_SIZE>()"]
    WarpReduceAmax -->|Scale Output| ScaleOut["float* scale"]

    subgraph Code Entity Space
        QuantizeQ81
        QuantNvfp4
    end
```
Sources: [ggml/src/ggml-cuda/quantize.cu:53-187](), [ggml/src/ggml-cuda/quantize.cuh:14-49]()

### Data Flow: CPU and GPU Quantization & Dequantization Pipeline

```mermaid
graph TD
    FloatInput["float* x"] -->|"quantize_row_q4_0_ref"| CPUBlock["block_q4_0"]
    CPUBlock -->|"dequantize_row_q4_0"| CPUOutput["float* y"]
    CPUBlock -->|"cudaMemcpy"| GPUBuffer["const void* vx (Device Memory)"]
    GPUBuffer -->|"dequantize_block"| CUDAKernel["dequantize_q4_0() device function"]
    CUDAKernel -->|"ggml_cuda_cast"| GPUOutput["dst_t* yy"]

    subgraph Natural Language to Code
        FloatInput --> CPUBlock
        GPUBuffer --> CUDAKernel
    end
```
Sources: [ggml/src/ggml-quants.c:110-145](), [ggml/src/ggml-cuda/quantize.cuh:14-49]()

---

## FP8 and FP4 Types in GGML

GGML supports modern low-precision floating-point formats such as `GGML_TYPE_F8_E4M3`, `GGML_TYPE_MXFP4`, and `GGML_TYPE_NVFP4`.
- **FP8 (`F8_E4M3`)**: Used for high-throughput weights and activations, converting via type traits (`to_float`, `from_float_ref`) as tested in `tests/test-fp8.cpp` [tests/test-fp8.cpp:117-129]().
- **FP4 Formats (`MXFP4`, `NVFP4`)**: Utilized in Blackwell and micro-scaling hardware paths. Quantization kernels such as `quantize_mmq_fp4_cuda` and `quantize_scatter_mmq_fp4_cuda` partition matrices into sub-blocks (`QK_NVFP4_SUB`) with dedicated scales [ggml/src/ggml-cuda/quantize.cuh:35-64]().

Sources: [ggml/src/ggml-cuda/quantize.cuh:35-64](), [tests/test-fp8.cpp:110-137]()

---

## Vector Dot Products and MMVQ Dispatch

Vector-matrix dot products for quantized types are dispatched via device-side function tables in `ggml-cuda/mmvq.cu`. The function `get_vec_dot_q_cuda` maps GGML tensor types to optimized CUDA dot product routines like `vec_dot_q4_0_q8_1` and `vec_dot_nvfp4_q8_1` [ggml/src/ggml-cuda/mmvq.cu:36-63](). Parameter table lookup helpers (`get_device_table_id`) configure tile sizing and block limits across Turing, GCN, RDNA, and Blackwell architectures [ggml/src/ggml-cuda/mmvq.cu:102-140]().

Sources: [ggml/src/ggml-cuda/mmvq.cu:36-140]()

---

## Advanced Quantization: Importance Quantization (IQ) and `imatrix`

Importance Quantization (IQ) leverages an importance matrix (`imatrix`, representing activation frequency/sensitivity during calibration) to optimize low-bit quantization. Functions like `quantize_iq2_xxs`, `quantize_iq4_nl`, and `quantize_iq3_s` take an `imatrix` parameter alongside `nrows` and `n_per_row` to minimize quantization error on salient weights.

```mermaid
graph LR
    MatrixInput["const float* imatrix"] -->|"quantize_iq4_nl"| IQFunc["quantize_iq4_nl_ref"]
    FloatSrc["const float* src"] --> IQFunc
    IQFunc -->|"block_iq4_nl output"| DstBuffer["void* dst"]
    DstBuffer -->|"dequantize_row_iq4_nl"| DequantOutput["float* y"]
```
Sources: [ggml/src/ggml-quants.h:40-44](), [ggml/src/ggml-quants.h:76-88]()

---

## Validation and Benchmarking

### Quantization Accuracy and FP8 Tests

Unit tests validate quantization fidelity. `tests/test-fp8.cpp` exercises FP8 fixture preparation, weight folding, normalized mean squared error (`nmse`) calculations, and tensor type conversions [tests/test-fp8.cpp:25-39](). `prepare_models` reads source fixtures, applies scaling factors, and verifies numerical alignment against reference FP16 models [tests/test-fp8.cpp:82-166]().

Sources: [tests/test-fp8.cpp:25-166]()

---

## Summary

GGML implements an extensive tensor quantization system based on fixed-size blocks (`block_q4_0`, `block_q4_K`, `block_iq4_nl`, `block_nvfp4`, etc.), supported by CPU reference converters, optimized GPU CUDA quantization/dequantization kernels (`quantize.cu`, `mmvq.cu`), asynchronous loading (`cp-async.cuh`), and importance-matrix calibration tools (`imatrix`).

Sources: [ggml/src/ggml-common.h:180-255](), [ggml/src/ggml-cuda/quantize.cuh:1-76](), [ggml/src/ggml-cuda/quantize.cu:1-187](), [ggml/src/ggml-cuda/mmvq.cu:36-140]()

---

# Page: GPU and Accelerator Backends

# GPU and Accelerator Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cann/ggml-cann.cpp](ggml/src/ggml-cann/ggml-cann.cpp)
- [ggml/src/ggml-cpu/ops.cpp](ggml/src/ggml-cpu/ops.cpp)
- [ggml/src/ggml-cpu/spacemit/ime.cpp](ggml/src/ggml-cpu/spacemit/ime.cpp)
- [ggml/src/ggml-cuda/ggml-cuda.cu](ggml/src/ggml-cuda/ggml-cuda.cu)
- [ggml/src/ggml-cuda/norm.cu](ggml/src/ggml-cuda/norm.cu)
- [ggml/src/ggml-metal/ggml-metal-device.m](ggml/src/ggml-metal/ggml-metal-device.m)
- [ggml/src/ggml-opencl/ggml-opencl.cpp](ggml/src/ggml-opencl/ggml-opencl.cpp)
- [ggml/src/ggml-openvino/ggml-openvino.cpp](ggml/src/ggml-openvino/ggml-openvino.cpp)
- [ggml/src/ggml-sycl/ggml-sycl.cpp](ggml/src/ggml-sycl/ggml-sycl.cpp)
- [tests/test-backend-ops.cpp](tests/test-backend-ops.cpp)

</details>





## Overview

GPU and accelerator backends in `llama.cpp` (powered by the underlying `ggml` tensor library) provide hardware-accelerated computation essential for efficient large language model (LLM) inference. These backends offload computationally intensive operations such as matrix multiplications, attention computations, and quantization processing from the CPU to specialized devices. This offloading substantially improves performance, reducing inference latency and enabling support for larger models or increased throughput.

The `ggml` subsystem implements a unified backend interface facilitating device discovery, memory management, data transfers, and execution scheduling of compute graphs (`[ggml/include/ggml-backend.h:23-43]()`). This abstraction supports a wide range of hardware including NVIDIA CUDA GPUs, Apple Silicon GPUs via Metal, Vulkan-compatible GPUs on multiple platforms, Intel GPUs via SYCL/oneAPI, AMD ROCm GPUs, Huawei CANN and other specialized accelerators, as well as networked remote execution through RPC (`[tools/rpc/rpc-server.cpp:159-176]()`).

This page provides a high-level overview of the various GPU and accelerator backends integrated within `llama.cpp`, explaining their roles and how they relate within the backend plugin architecture. Technical and implementation details, kernel designs, and tuning parameters reside in the dedicated child pages linked below.

Sources: [ggml/src/ggml-backend.cpp:1-46](), [ggml/include/ggml-backend.h:1-32](), [tools/rpc/rpc-server.cpp:159-176]()

---

## Available GPU and Accelerator Backends

`llama.cpp` uses the `ggml` backend plugin system, where each backend implements consistent interfaces managing buffer types, memory allocation, tensor data operations, and execution plans. This design enables interchangeable backend usage without modifications to the inference logic (`[ggml/src/ggml-backend-impl.h:17-35]()`).

### Major Supported Backends:

- **CUDA Backend (NVIDIA)** — CUDA architecture, mmq/mmf/mmvq/mmvf kernels, Flash Attention, copy/rope/ssm kernels, CUDA graphs, arch configs.
  For details, see [CUDA Backend (NVIDIA)](#5.1).

- **Metal Backend (Apple)** — Metal backend for Apple Silicon: MSL shaders, buffers, residency sets, tuning, kernel pipeline.
  For details, see [Metal Backend (Apple)](#5.2).

- **Vulkan Backend (Cross-Platform)** — Vulkan runtime, GLSL→SPIR-V shader generation, coopmat, Flash Attention and op shaders.
  For details, see [Vulkan Backend (Cross-Platform)](#5.3).

- **SYCL Backend (Intel)** — SYCL/oneAPI backend, DNNL acceleration, kernels for norm/rope/mmvq/softmax/fattn.
  For details, see [SYCL Backend (Intel)](#5.4).

- **HIP, CANN, and Other Backends** — HIP/ROConn, CANN, MUSA, OpenCL, WebGPU, RPC, Hexagon, zDNN/ZenDNN, OpenVINO, VirtGPU, BLAS, ExecuTorch.
  For details, see [HIP, CANN, and Other Backends](#5.5).

- **RPC Backend (Remote Execution)** — Network-based remote execution of tensor operations using `ggml_backend_rpc_init` and `ggml_backend_rpc_buffer_type` (`[ggml/include/ggml-rpc.h:20-23]()`), supporting TCP and RDMA transports for distributed inference.

---

### Backend Registration and Device Initialization Diagram

```mermaid
graph TD
  subgraph "Backend Registration Space"
    REG["ggml_backend_reg_t (ggml-backend-reg.cpp)"]
    RPC_REG["ggml_backend_rpc_reg() (ggml-rpc.h)"]
    RPC_ADD_SERVER["ggml_backend_rpc_add_server() (ggml-rpc.h)"]
  end

  subgraph "Device Initialization Space"
    CUDA_INIT["ggml_backend_cuda_init (ggml-cuda.cu)"]
    RPC_INIT["ggml_backend_rpc_init (ggml-rpc.h)"]
    METAL_INIT["ggml_backend_metal_init (ggml-metal.cpp)"]
    VULKAN_INIT["ggml_backend_vulkan_init (ggml-vulkan.cpp)"]
    SYCL_INIT["ggml_backend_sycl_init (ggml-sycl.cpp)"]
  end

  subgraph "Buffer Types Space"
    BUFT["ggml_backend_buffer_type_t (ggml-backend.h)"]
    BUF["ggml_backend_buffer_t (ggml-backend.h)"]
  end

  REG -->|DiscoversAndRegisters| CUDA_INIT
  REG -->|DiscoversAndRegisters| METAL_INIT
  REG -->|DiscoversAndRegisters| VULKAN_INIT
  REG -->|DiscoversAndRegisters| SYCL_INIT
  RPC_REG -->|Registers| RPC_INIT
  RPC_ADD_SERVER -->|Registers Remote Server| RPC_INIT

  CUDA_INIT -->|Creates Buffer Types| BUFT
  RPC_INIT -->|Wraps and Creates Buffer Types| BUFT
  METAL_INIT -->|Creates Buffer Types| BUFT
  VULKAN_INIT -->|Creates Buffer Types| BUFT
  SYCL_INIT -->|Creates Buffer Types| BUFT

  BUFT -->|Allocates Buffers| BUF
```

Sources:  
[ggml/include/ggml-backend.h:23-43](), [ggml/src/ggml-backend-impl.h:17-35](), [ggml/src/ggml-backend.cpp:32-46](), [ggml/src/ggml-rpc/ggml-rpc.cpp:57-82](), [ggml/include/ggml-rpc.h:17-32](), [tools/rpc/README.md:99-108]()

---

## Backend Architecture and Execution Model

The backend subsystem in `ggml` defines two core interface layers to abstract hardware details while enabling flexible backend implementations (`[ggml/src/ggml-backend-impl.h:17-129]()`):

- **Buffer Type Interface (`ggml_backend_buffer_type_i`)**  
  Specifies methods for buffer allocation, alignment, maximum size, and tensor data size calculations. Buffer types represent backend-specific memory pools or regions suited for tensors (`[ggml/src/ggml-backend-impl.h:17-33]()`). The default implementation for `alloc_buffer_n` and `get_alloc_size_n` handles allocating a list of tensors into one or more buffers, respecting alignment and maximum size constraints (`[ggml/src/ggml-backend.cpp:93-170]()`).

- **Backend Interface (`ggml_backend_i`)**  
  Main abstraction for backend device execution, exposing methods for device information, asynchronous tensor data transfers, graph plan creation and execution, buffer management, and synchronization (`[ggml/src/ggml-backend-impl.h:121-129]()`).

Backends implement their own buffer types and buffers to manage memory layouts optimized for the target hardware. Tensor data operations include asynchronous set/get and 2D copies to overlap data transfer with computation (`[ggml/include/ggml-backend.h:86-97]()`). Execution happens through backend-specific graph plans that optimize memory usage and scheduling of kernels (`[ggml/include/ggml-backend.h:98-106]()`).

A special **meta backend** aggregates multiple simple devices (`ggml_backend_meta_device_context`), transparently combining their memory and compute resources to enable multi-device or hybrid execution strategies (`[ggml/src/ggml-backend-meta.cpp:54-110]()`).

---

### Backend Core Interface Diagram

```mermaid
graph TD
  subgraph "Graph and Compute Layer Space"
    CGRAPH["struct ggml_cgraph (ggml.h)"]
    EXEC["enum ggml_status ggml_backend_graph_compute (ggml-backend.h)"]
  end

  subgraph "Backend Abstract Interfaces Space"
    BACKEND_I["struct ggml_backend_i (ggml-backend-impl.h)"]
    BUFT_I["struct ggml_backend_buffer_type_i (ggml-backend-impl.h)"]
    BUF_I["struct ggml_backend_buffer_i (ggml-backend-impl.h)"]
  end

  subgraph "Concrete Backend Implementations Space"
    META_DEV_CTX["struct ggml_backend_meta_device_context (ggml-backend-meta.cpp)"]
    CUDA_BUFT["ggml_backend_cuda_buffer_type (ggml-cuda.cu)"]
    METAL_BUFT["ggml_backend_metal_buffer_type (ggml-metal.cpp)"]
    VULKAN_BUFT["ggml_backend_vk_buffer_type (ggml-vulkan.cpp)"]
    SYCL_BUFT["ggml_backend_sycl_buffer_type (ggml-sycl.cpp)"]
  end

  CGRAPH -->|Graph to Execute| EXEC
  EXEC -->|Triggers Execution on| BACKEND_I
  BACKEND_I -->|Implements Buffer Type Interface| BUFT_I
  BACKEND_I -->|Implements Buffer Interface| BUF_I

  BACKEND_I -->|Aggregates Multiple Devices| META_DEV_CTX
  BACKEND_I -->|Executes CUDA-specific Buffers| CUDA_BUFT
  BACKEND_I -->|Executes Metal-specific Buffers| METAL_BUFT
  BACKEND_I -->|Executes Vulkan-specific Buffers| VULKAN_BUFT
  BACKEND_I -->|Executes SYCL-specific Buffers| SYCL_BUFT
```

Sources:  
[ggml/include/ggml-backend.h:98-106](), [ggml/src/ggml-backend-impl.h:17-129](), [ggml/src/ggml-backend-meta.cpp:54-110]()

---

## Backend Testing and Validation

Cross-backend correctness and performance validation are critical to ensure consistent inference results and competitive efficiency across diverse hardware targets. The testing framework exercises tensor operations and verifies numerical accuracy against reference implementations (`[ggml/include/ggml-backend.h:70-97]()`).

For details, see [Backend Testing and Validation](#5.6).

Sources: [ggml/include/ggml-backend.h:70-97]()

---

## Links to Child Pages

- **[CUDA Backend (NVIDIA)](#5.1)** — CUDA architecture, mmq/mmf/mmvq/mmvf kernels, Flash Attention, copy/rope/ssm kernels, CUDA graphs, arch configs.
- **[Metal Backend (Apple)](#5.2)** — Metal backend for Apple Silicon: MSL shaders, buffers, residency sets, tuning, kernel pipeline.
- **[Vulkan Backend (Cross-Platform)](#5.3)** — Vulkan runtime, GLSL→SPIR-V shader generation, coopmat, Flash Attention and op shaders, debug tooling.
- **[SYCL Backend (Intel)](#5.4)** — SYCL/oneAPI backend, DNNL acceleration, kernels for norm/rope/mmvq/softmax/fattn, build scripts.
- **[HIP, CANN, and Other Backends](#5.5)** — HIP/ROCm, CANN, MUSA, OpenCL, WebGPU, RPC, Hexagon/Snapdragon, zDNN/ZenDNN, OpenVINO, VirtGPU, BLAS, ExecuTorch.
- **[Backend Testing and Validation](#5.6)** — test-backend-ops framework, cross-backend correctness, benchmarking, docs/ops CSVs, benches/ results.

---

## Appendix: Key Code Files for Backend Development

| Area | File Path & Lines |
| :-------------------- | :--------------------------------------- |
| Backend Public API | [ggml/include/ggml-backend.h:1-113]() |
| Backend Internal Interface | [ggml/src/ggml-backend-impl.h:1-129]() |
| Backend Implementation Base | [ggml/src/ggml-backend.cpp:1-194]() |
| RPC Backend & Protocol | [ggml/src/ggml-rpc/ggml-rpc.cpp:1-253]() |
| RPC Header | [ggml/include/ggml-rpc.h:1-35]() |
| Meta Backend Device | [ggml/src/ggml-backend-meta.cpp:1-167]() |

Sources:  
[ggml/include/ggml-backend.h:1-113](), [ggml/src/ggml-backend-impl.h:1-129](), [ggml/src/ggml-backend.cpp:1-194](), [ggml/src/ggml-rpc/ggml-rpc.cpp:1-253](), [ggml/include/ggml-rpc.h:1-35](), [ggml/src/ggml-backend-meta.cpp:1-167]()

---

# Page: CUDA Backend (NVIDIA)

# CUDA Backend (NVIDIA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cuda/common.cuh](ggml/src/ggml-cuda/common.cuh)
- [ggml/src/ggml-cuda/cp-async.cuh](ggml/src/ggml-cuda/cp-async.cuh)
- [ggml/src/ggml-cuda/fattn-mma-f16.cuh](ggml/src/ggml-cuda/fattn-mma-f16.cuh)
- [ggml/src/ggml-cuda/fattn.cu](ggml/src/ggml-cuda/fattn.cu)
- [ggml/src/ggml-cuda/graph.cuh](ggml/src/ggml-cuda/graph.cuh)
- [ggml/src/ggml-cuda/mmq-few.cu](ggml/src/ggml-cuda/mmq-few.cu)
- [ggml/src/ggml-cuda/mmq-few.cuh](ggml/src/ggml-cuda/mmq-few.cuh)
- [ggml/src/ggml-cuda/mmq-load-tiles.cuh](ggml/src/ggml-cuda/mmq-load-tiles.cuh)
- [ggml/src/ggml-cuda/mmq.cu](ggml/src/ggml-cuda/mmq.cu)
- [ggml/src/ggml-cuda/mmq.cuh](ggml/src/ggml-cuda/mmq.cuh)
- [ggml/src/ggml-cuda/mmvf.cu](ggml/src/ggml-cuda/mmvf.cu)
- [ggml/src/ggml-cuda/mmvq.cu](ggml/src/ggml-cuda/mmvq.cu)
- [ggml/src/ggml-cuda/quantize.cu](ggml/src/ggml-cuda/quantize.cu)
- [ggml/src/ggml-cuda/quantize.cuh](ggml/src/ggml-cuda/quantize.cuh)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_1-ncols2_8.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_1-ncols2_8.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_16-ncols2_1.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_16-ncols2_1.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_16-ncols2_2.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_16-ncols2_2.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_16-ncols2_4.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_16-ncols2_4.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_4.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_4.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_8.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_8.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_32-ncols2_1.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_32-ncols2_1.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_32-ncols2_2.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_32-ncols2_2.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_4-ncols2_2.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_4-ncols2_2.cu)
- [ggml/src/ggml-cuda/template-instances/generate_cu_files.py](ggml/src/ggml-cuda/template-instances/generate_cu_files.py)

</details>



## Purpose and Scope

The CUDA backend provides high-performance, CUDA-optimized implementations of GGML tensor operations, including matrix multiplication, Flash Attention, copy/transpose, RoPE, state-space-model operations, and Mixture of Experts (MoE) primitives. Its implementation resides under `ggml/src/ggml-cuda/`, where the primary translation units and headers aggregate operation-specific kernel logic, device selection, runtime checks, and memory management helpers [ggml/src/ggml-cuda/common.cuh:1-42]().

This page documents the internal architecture of the CUDA backend, detailing execution infrastructure, the `MMQ`/`MMF`/`MMVQ`/`MMVF` kernel families, Flash Attention optimizations, copy/conversion/RoPE/SSM kernels, CUDA graphs, and target GPU architecture configurations.

Sources: [ggml/src/ggml-cuda/common.cuh:1-42]()

---

## Architecture Overview and Device Management

The CUDA backend is organized as a collection of specialized CUDA kernel headers and implementation units. The shared header `common.cuh` establishes vendor definitions, warp sizes (`WARP_SIZE = 32`), and compute capability macros spanning Pascal through Blackwell, DGX Spark, and Rubin [ggml/src/ggml-cuda/common.cuh:45-63]().

### Backend Lifecycle and Components

**Diagram: From GGML operations to CUDA implementation entities**

```mermaid
graph TB
    ggml_op["GGML Tensor Operation"]
    ggml_cuda["ggml-cuda.cu"]
    device_map["ggml_cuda_get_physical_device"]
    device_select["ggml_cuda_set_device"]
    kernel_headers["Operation Kernel Headers"]
    mmq["ggml/src/ggml-cuda/mmq.cu"]
    fattn["ggml/src/ggml-cuda/fattn.cu"]
    graph_cuh["ggml/src/ggml-cuda/graph.cuh"]
    rope["ggml/src/ggml-cuda/rope.cuh"]
    ssm["ggml/src/ggml-cuda/ssm-conv.cuh"]

    ggml_op --> ggml_cuda
    ggml_cuda --> device_map
    device_map --> device_select
    ggml_cuda --> kernel_headers
    kernel_headers --> mmq
    kernel_headers --> fattn
    kernel_headers --> graph_cuh
    kernel_headers --> rope
    kernel_headers --> ssm
```

Sources: [ggml/src/ggml-cuda/common.cuh:45-63](), [ggml/src/ggml-cuda/graph.cuh:1-70]()

Architecture macros define capability thresholds such as `GGML_CUDA_CC_VOLTA` (`700`), `GGML_CUDA_CC_AMPERE` (`800`), `GGML_CUDA_CC_ADA_LOVELACE` (`890`), `GGML_CUDA_CC_HOPPER` (`900`), and `GGML_CUDA_CC_BLACKWELL` (`1200`) [ggml/src/ggml-cuda/common.cuh:51-60](). Additionally, Persistent Device Launch (`GGML_CUDA_USE_PDL`) is enabled when the CUDA runtime version (`CUDART_VERSION`) satisfies requirements on supported platforms [ggml/src/ggml-cuda/common.cuh:120-128]().

Sources: [ggml/src/ggml-cuda/common.cuh:45-138]()

---

## Matrix Multiplication Kernels

The backend categorizes matrix multiplications into four principal families: `MMQ` (Quantized Matrix-Matrix), `MMF` (Floating-Point Matrix-Matrix), `MMVQ` (Quantized Matrix-Vector), and `MMVF` (Floating-Point Matrix-Vector).

### MMQ: Quantized Matrix-Matrix Multiplication

`ggml_cuda_mul_mat_q()` acts as the entry point for quantized matrix multiplication, dispatching via `ggml_cuda_mul_mat_q_switch_type()` to templated `mul_mat_q_case` implementations across quantization formats including Q4_0, Q4_1, Q8_0, K-quants, IQ variants, MXFP4, and NVFP4 [ggml/src/ggml-cuda/mmq.cu:8-90](), [ggml/src/ggml-cuda/mmq.cu:164-175]().

Shared-memory tiles utilize `block_q8_1_mmq` or `block_fp4_mmq` structures [ggml/src/ggml-cuda/mmq.cuh:31-62](). Quantized activations are stored in `qs`, while scales and partial sums are packed using layouts selected by `mmq_get_q8_1_ds_layout()` [ggml/src/ggml-cuda/mmq.cuh:31-104](). Sram strides are explicitly padded via `ggml_cuda_mmq_get_sram_stride()` to avoid shared memory bank conflicts [ggml/src/ggml-cuda/mmq.cuh:135-158]().

Activation precision defaults to Q8 but can be overridden via `GGML_CUDA_MMQ_PREC` or selected as Q4 for MXFP4/NVFP4 types when Blackwell tensor instructions (`blackwell_mma_available()`) are available [ggml/src/ggml-cuda/mmq.cu:93-132](). Furthermore, `ggml_cuda_mul_mat_q_few` and helper headers like `mmq-few.cuh` and `mmq-load-tiles.cuh` manage specialized few-row GEMM paths [ggml/src/ggml-cuda/mmq-few.cuh:1-7](), [ggml/src/ggml-cuda/mmq-load-tiles.cuh:1-20]().

**Diagram: MMQ dispatch and activation representation**

```mermaid
flowchart TD
    input["ggml_cuda_mul_mat_q"]
    type_switch["ggml_cuda_mul_mat_q_switch_type"]
    type_case["mul_mat_q_case"]
    precision["ggml_cuda_mmq_get_prec_src1"]
    env["GGML_CUDA_MMQ_PREC"]
    q8["Q8 Activation Path"]
    q4["Q4 Activation Path (Blackwell FP4)"]
    layout["block_q8_1_mmq / block_fp4_mmq"]

    input --> type_switch
    type_switch --> type_case
    input --> precision
    env --> precision
    precision --> q8
    precision --> q4
    type_case --> layout
    q8 --> layout
    q4 --> layout
```

Sources: [ggml/src/ggml-cuda/mmq.cu:8-132](), [ggml/src/ggml-cuda/mmq.cuh:21-62]()

| MMQ Component | Role in Codebase |
|---|---|
| `ggml_cuda_mul_mat_q_switch_type()` | Dispatches templated matrix multiplication kernels by weight type [ggml/src/ggml-cuda/mmq.cu:8-90]() |
| `ggml_cuda_mmq_get_prec_src1()` | Resolves activation quantization precision (Q4 vs Q8) [ggml/src/ggml-cuda/mmq.cu:115-132]() |
| `block_q8_1_mmq` | Shared memory block layout combining scales and quantized values [ggml/src/ggml-cuda/mmq.cuh:31-50]() |
| `ggml_cuda_mmq_get_sram_stride()` | Calculates padded shared-memory stride to eliminate bank conflicts [ggml/src/ggml-cuda/mmq.cuh:135-158]() |

Sources: [ggml/src/ggml-cuda/mmq.cu:8-161](), [ggml/src/ggml-cuda/mmq.cuh:31-158]()

### MMF: Floating-Point Matrix-Matrix Multiplication

Floating-point matrix-matrix multiplication routines leverage tensor-core MMA primitives defined in `mma.cuh` to multiply matrix tiles A, B, and C with architecture-specific layout configurations [ggml/src/ggml-cuda/mmq.cu:1-5]() (referencing shared MMA headers).

Sources: [ggml/src/ggml-cuda/mmq.cu:1-5]()

### MMVQ: Quantized Matrix-Vector Multiplication

`mmvq.cu` implements quantized matrix-vector multiplication by mapping quantization types to vector-dot routines via `get_vec_dot_q_cuda()` and vector-dot ratios via `get_vdr_mmvq()` [ggml/src/ggml-cuda/mmvq.cu:36-90](). Architecture-specific parameter table IDs (`mmvq_parameter_table_id`) optimize thread block dimensions and unrolling factors for Turing, Ampere, RDNA, and DGX Spark (`GGML_CUDA_CC_DGX_SPARK`) [ggml/src/ggml-cuda/mmvq.cu:92-140](). On DGX Spark, conditional L2 cache prefetching is governed by `mmvq_should_prefetch()` [ggml/src/ggml-cuda/mmvq.cu:9-32]().

Sources: [ggml/src/ggml-cuda/mmvq.cu:9-140]()

### MMVF: Floating-Point Matrix-Vector Multiplication

`mmvf.cu` implements floating-point matrix-vector multiplication (`mul_mat_vec_f`) supporting fused activation/GLU operations (`has_fusion`), multi-token ID handling (`is_multi_token_id`), and FP8 inputs via `mmvf_load_fp8x2()` [ggml/src/ggml-cuda/mmvf.cu:8-22]().

Sources: [ggml/src/ggml-cuda/mmvf.cu:8-22]()

---

## Flash Attention Implementation

Flash Attention optimizations are structured across `fattn.cu` and architecture-specific template headers like `fattn-mma-f16.cuh`.

### Kernel Configurations and Sparse Masking

`fattn_mma_config` specifies thread counts, target occupancy, sequence batching granularity (`nbatch_fa`), K/V half2 load widths (`nbatch_K2`, `nbatch_V2`), and pipeline stage targets (`nstages_target`) [ggml/src/ggml-cuda/fattn-mma-f16.cuh:10-24](). `ggml_cuda_fattn_mma_get_config_ampere()` returns tuned configurations based on head dimensions (`DKQ`, `DV`) and query counts (`ncols`) [ggml/src/ggml-cuda/fattn-mma-f16.cuh:38-95]().

Sources: [ggml/src/ggml-cuda/fattn-mma-f16.cuh:10-95]()

---

## Copy, Dequantize, RoPE, and SSM Kernels

The CUDA backend implements specialized kernels for non-matmul tensor manipulations:
- **Quantization & Scatter:** `quantize_q8_1`, `quantize_mmq_nvfp4`, and scatter variants in `quantize.cu` handle on-the-fly quantization and scatter-reduction for MoE/batched architectures [ggml/src/ggml-cuda/quantize.cu:53-187]().
- **Copy and Transpose:** Tensor copy and transposition primitives handle memory re-ordering and data type conversions.
- **RoPE and SSM:** Rotary Position Embeddings and State Space Model convolution/scan kernels execute recurrent sequence transformations.

**Diagram: Auxiliary CUDA kernel components**

```mermaid
flowchart LR
    quant["quantize.cu"]
    q8_1["quantize_q8_1"]
    nvfp4["quantize_mmq_nvfp4"]
    mmvf["mmvf.cu"]
    vec_f["mul_mat_vec_f"]

    quant --> q8_1
    quant --> nvfp4
    mmvf --> vec_f
```

Sources: [ggml/src/ggml-cuda/quantize.cu:53-187](), [ggml/src/ggml-cuda/mmvf.cu:17-22]()

---

## CUDA Graphs and Concurrent Stream State

`graph.cuh` manages CUDA graph capture and concurrent stream execution structures to minimize CPU dispatch overhead [ggml/src/ggml-cuda/graph.cuh:3-12]().

### Graph Execution and Cluster Checking

`ggml_cuda_graph` encapsulates captured graph instances (`instances`), node lists, and timeout/usage trackers [ggml/src/ggml-cuda/graph.cuh:42-70](). On architectures supporting cluster launch configurations, `ggml_cuda_graph_cluster` tracks node cluster dimensions (`x`, `y`, `z`) to re-instantiate graph execution when cluster layouts change (`USE_CUDA_GRAPH_CLUSTER_CHECK`) [ggml/src/ggml-cuda/graph.cuh:20-39]().

```mermaid
classDiagram
    class ggml_cuda_graph {
        +std::vector<ggml_cuda_graph_instance> instances
        +size_t num_nodes
        +std::vector<cudaGraphNode_t> nodes
        +bool disable_due_to_gpu_arch
        +bool warmup_complete
        +bool is_enabled() const
    }
    class ggml_cuda_graph_instance {
        +cudaGraphExec_t handle
        +std::vector<ggml_cuda_graph_cluster> clusters
    }
    class ggml_cuda_graph_cluster {
        +size_t node
        +uint32_t x, y, z
    }
    ggml_cuda_graph --> ggml_cuda_graph_instance : contains
    ggml_cuda_graph_instance --> ggml_cuda_graph_cluster : has clusters
```

Sources: [ggml/src/ggml-cuda/graph.cuh:20-70]()

Additionally, `ggml_cuda_concurrent_event` coordinates multi-stream execution branches, managing fork/join events and validating non-overlapping memory write ranges across concurrent streams [ggml/src/ggml-cuda/graph.cuh:72-167]().

Sources: [ggml/src/ggml-cuda/graph.cuh:72-167]()

---

## Architecture Configurations and Optimizations

### Compute Capabilities and Synchronization

`common.cuh` defines target architectures ranging from Pascal (`600`) to Blackwell (`1200`), DGX Spark (`1210`), and Rubin (`1300`) [ggml/src/ggml-cuda/common.cuh:46-63](). Warp synchronization relies on `ggml_cuda_syncwarp()` [ggml/src/ggml-cuda/common.cuh:129-133](), while L2 cache prefetching is supported via `ggml_cuda_prefetch_l2()` [ggml/src/ggml-cuda/common.cuh:135-139]().

Sources: [ggml/src/ggml-cuda/common.cuh:46-139]()

---

# Page: Metal Backend (Apple)

# Metal Backend (Apple)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cann/ggml-cann.cpp](ggml/src/ggml-cann/ggml-cann.cpp)
- [ggml/src/ggml-cpu/ops.cpp](ggml/src/ggml-cpu/ops.cpp)
- [ggml/src/ggml-cpu/spacemit/ime.cpp](ggml/src/ggml-cpu/spacemit/ime.cpp)
- [ggml/src/ggml-cuda/ggml-cuda.cu](ggml/src/ggml-cuda/ggml-cuda.cu)
- [ggml/src/ggml-cuda/norm.cu](ggml/src/ggml-cuda/norm.cu)
- [ggml/src/ggml-metal/ggml-metal-device.m](ggml/src/ggml-metal/ggml-metal-device.m)
- [ggml/src/ggml-metal/kernels/solve_tri.metal](ggml/src/ggml-metal/kernels/solve_tri.metal)
- [ggml/src/ggml-opencl/ggml-opencl.cpp](ggml/src/ggml-opencl/ggml-opencl.cpp)
- [ggml/src/ggml-openvino/ggml-openvino.cpp](ggml/src/ggml-openvino/ggml-openvino.cpp)
- [ggml/src/ggml-sycl/ggml-sycl.cpp](ggml/src/ggml-sycl/ggml-sycl.cpp)
- [tests/test-backend-ops.cpp](tests/test-backend-ops.cpp)

</details>



## Purpose and Scope

This page describes the Metal backend in `ggml/src/ggml-metal/`: its device and shader-library abstractions, tensor buffers, residency sets, graph-operation encoding, pipeline selection, and tuning. The backend connects GGML graph execution to Apple’s Metal API and MSL kernels. 

Sources: [ggml/src/ggml-metal/ggml-metal.cpp:1-16](), [ggml/src/ggml-metal/ggml-metal-context.m:1-13](), [ggml/src/ggml-metal/CMakeLists.txt:1-22]()

## Architecture Overview

The implementation is split across backend registration and buffer interfaces, a graph-execution context, device and library management, and operation encoders. `ggml_metal_graph_compute` is part of the context implementation, while `ggml_metal_op_encode_impl` filters and dispatches graph nodes through an encoder. 

**Diagram: Metal backend entities and graph-execution flow**

```mermaid
graph TB
    Backend["ggml_backend_metal"]
    Buffers["ggml_backend_metal_buffer_shared_i and ggml_backend_metal_buffer_private_i"]
    Context["struct ggml_metal"]
    Device["ggml_metal_device_t"]
    Library["ggml_metal_library_t"]
    PipelineCache["ggml_metal_pipelines"]
    OpContext["ggml_metal_op"]
    Encoder["ggml_metal_encoder"]
    Graph["ggml_cgraph"]
    MSL["kernels/*.metal"]
    GPU["Metal device"]

    Backend --> Buffers
    Backend --> Context
    Context --> Device
    Context --> Graph
    Device --> Library
    Library --> PipelineCache
    Graph --> OpContext
    OpContext --> Encoder
    Encoder --> PipelineCache
    PipelineCache --> MSL
    Encoder --> GPU
```

Sources: [ggml/src/ggml-metal/ggml-metal.cpp:25-29](), [ggml/src/ggml-metal/ggml-metal.cpp:91-103](), [ggml/src/ggml-metal/ggml-metal.cpp:167-179](), [ggml/src/ggml-metal/ggml-metal-context.m:20-85](), [ggml/src/ggml-metal/ggml-metal-ops.cpp:34-67](), [ggml/src/ggml-metal/ggml-metal-device.h:98-108]()

## Metal Devices and Library Management

### Device Abstraction

`ggml_metal_device_t` is an opaque pointer to `struct ggml_metal_device`. The device layer supplies the native Metal device, command queue, compiled library, device properties, and related resources to the backend context. 

`ggml_metal_device_get(int device, int n_devices)` obtains a device and stores it in a static vector of owning `unique_ptr` instances. The backend also defines `GGML_METAL_MAX_DEVICES` and a device count that can be overridden through `GGML_METAL_DEVICES`. 

**Diagram: device abstraction mapped to implementation entities**

```mermaid
graph LR
    Request["Metal GPU selection"]
    GetDevice["ggml_metal_device_get"]
    DeviceHandle["ggml_metal_device_t"]
    NativeDevice["id<MTLDevice>"]
    Queue["id<MTLCommandQueue>"]
    DeviceLibrary["ggml_metal_library_t"]
    MetalContext["ggml_metal_init"]
    Request --> GetDevice
    GetDevice --> DeviceHandle
    DeviceHandle --> NativeDevice
    DeviceHandle --> Queue
    DeviceHandle --> DeviceLibrary
    DeviceHandle --> MetalContext
```

Sources: [ggml/src/ggml-metal/ggml-metal.cpp:15-20](), [ggml/src/ggml-metal/ggml-metal-device.cpp:14-27](), [ggml/src/ggml-metal/ggml-metal-device.h:14-14](), [ggml/src/ggml-metal/ggml-metal-context.m:27-46](), [ggml/src/ggml-metal/ggml-metal-context.m:87-138]()

### Metal Libraries and MSL Kernel Sources

`ggml_metal_library` holds compiled `MTLLibrary` objects, a function-name-to-library index, optional override function names, a device reference, a pipeline cache, and a lock. The `GGML_METAL_LIBS` list is the source of the per-kind library names; it includes groups such as `fa_f16`, `mul_mv`, `mul_mm`, `softmax`, `norm`, `rope`, and `misc`. 

`ggml_metal_library_build_index` queries each library’s `functionNames` and records the library kind for each function. In single-library mode, the library structure documents that all functions resolve through the combined library instead. 

The CMake configuration lists the MSL kernel sources and links the backend against Foundation, Metal, and MetalKit. With `GGML_METAL_EMBED_LIBRARY`, the build assembles each kernel source with its required headers and emits assembly containing embedded metallib data. Without that option, CMake copies kernel headers and sources into the runtime output directory. 

When `ggml_metal_init` finds no precompiled library on the device, it attempts to initialize a library at runtime and fails initialization if that attempt fails. 

Sources: [ggml/src/ggml-metal/ggml-metal-device.m:103-112](), [ggml/src/ggml-metal/ggml-metal-device.m:112-148](), [ggml/src/ggml-metal/ggml-metal-device.m:163-197](), [ggml/src/ggml-metal/CMakeLists.txt:1-22](), [ggml/src/ggml-metal/CMakeLists.txt:28-76](), [ggml/src/ggml-metal/CMakeLists.txt:78-153](), [ggml/src/ggml-metal/ggml-metal-context.m:117-131]()

## Buffer and Residency Management

### Tensor Buffers

`ggml_metal_buffer_id` pairs a Metal buffer handle with a byte offset. Operation encoding obtains a tensor’s buffer identity through `ggml_metal_get_buffer_id`; for a view tensor, it selects the source view’s buffer before asking `ggml_metal_buffer_get_id` for the tensor-relative identity. 

The backend defines separate shared and private buffer interfaces. Both provide operations for freeing a buffer, obtaining its base address, setting/getting or clearing tensor data, and copying tensors. The copy callback checks that the source buffer is Metal-backed before requesting a Metal tensor copy. 

The shared/private distinction is enforced by assertions in their respective callbacks. The available code establishes these as separate buffer implementations; it does not establish all platform-specific storage or transfer semantics. 

### Residency-set Availability

`ggml-metal-device.m` defines `GGML_METAL_HAS_RESIDENCY_SETS` behind platform and SDK-version conditions. The shown condition includes macOS SDK version 15.0 or later on non-x86_64 targets, iOS and tvOS SDK version 18.0 or later, and visionOS SDK version 2.0 or later. This guard establishes compile-time availability for Metal residency sets on supported Apple Silicon hardware targets. 

Sources: [ggml/src/ggml-metal/ggml-metal-device.h:9-12](), [ggml/src/ggml-metal/ggml-metal-ops.cpp:22-32](), [ggml/src/ggml-metal/ggml-metal.cpp:29-103](), [ggml/src/ggml-metal/ggml-metal.cpp:105-179](), [ggml/src/ggml-metal/ggml-metal-device.m:15-25]()

## Kernel Pipeline Compilation and Caching

### Pipeline Cache and Lookup

A `ggml_metal_pipeline` wraps an `MTLComputePipelineState`. The pipeline collection stores entries in an `unordered_map` keyed by string name; `ggml_metal_pipelines_get` returns a cached pipeline when present, and `ggml_metal_pipelines_add` inserts one. 

Pipeline lookup helpers construct names from operation characteristics. For example, `ggml_metal_library_get_pipeline_cpy` builds a name using the source and destination GGML type names, checks the cache, and compiles the pipeline if the name is not present. The pool, row-gather, and row-scatter helpers follow the same lookup-then-compile pattern with operation- or type-specific names. 

The pipeline-with-parameters structure carries launch metadata including `nsg`, `nr0`, `nr1`, shared-memory size, and boolean flags. The encoder API accepts this structure when setting the active pipeline. 

### Function Constants and Specialization

`ggml_metal_cv_t` wraps Metal’s `MTLFunctionConstantValues`. Its setters cover 16-bit integers, 32-bit integers, and booleans. The shared Metal implementation header assigns function-constant index ranges to operation families such as Flash Attention, matrix multiplication, RoPE, normalization, and unary operations. 

For example, the MSL `kernel_mul_mm` declares function constants for broadcast behavior, batch dimensions, and a matrix dimension. These constants are indexed relative to `FC_MUL_MM`. 

Sources: [ggml/src/ggml-metal/ggml-metal-device.m:42-73](), [ggml/src/ggml-metal/ggml-metal-device.m:75-97](), [ggml/src/ggml-metal/ggml-metal-device.cpp:30-62](), [ggml/src/ggml-metal/ggml-metal-device.cpp:85-98](), [ggml/src/ggml-metal/ggml-metal-device.cpp:100-181](), [ggml/src/ggml-metal/ggml-metal-device.h:47-61](), [ggml/src/ggml-metal/ggml-metal-device.h:81-88](), [ggml/src/ggml-metal/ggml-metal-impl.h:103-128](), [ggml/src/ggml-metal/kernels/mul_mm.metal:4-10]()

## Operation Encoding Pipeline and Concurrency

### Graph Nodes to Metal Commands

`ggml_metal_op_init` creates an operation context for a graph segment. The constructor obtains the device library, initializes a Metal encoder and memory-range tracker, and collects indices for non-empty graph nodes. 

`ggml_metal_op_encode_impl` skips empty nodes and treats `NONE`, `RESHAPE`, `VIEW`, `TRANSPOSE`, and `PERMUTE` as no-op graph operations. For other operations it checks device support, skips nodes not marked for compute, and proceeds to operation handling. 

The public operation interface declares per-op encoders for operations including matrix multiplication, Flash Attention, softmax, normalization, RoPE, SSM, convolution, and reductions. The `ggml_metal_op` object also consults fusion information to find matching graph patterns when fusion is enabled. 

**Diagram: graph operation path from GGML node to Metal dispatch**

```mermaid
flowchart LR
    Graph["ggml_cgraph"]
    Init["ggml_metal_op_init"]
    Filter["non-empty node indices"]
    Encode["ggml_metal_op_encode_impl"]
    Support["ggml_metal_device_supports_op"]
    Fusion["ggml_metal_fusion_next"]
    OpHandler["ggml_metal_op_mul_mat or another op encoder"]
    Encoder["ggml_metal_encoder"]
    Dispatch["ggml_metal_encoder_dispatch_threadgroups"]
    Graph --> Init
    Init --> Filter
    Filter --> Encode
    Encode --> Support
    Encode --> Fusion
    Support --> OpHandler
    Fusion --> OpHandler
    OpHandler --> Encoder
    Encoder --> Dispatch
```

Sources: [ggml/src/ggml-metal/ggml-metal-ops.cpp:34-67](), [ggml/src/ggml-metal/ggml-metal-ops.cpp:84-101](), [ggml/src/ggml-metal/ggml-metal-ops.cpp:187-220](), [ggml/src/ggml-metal/ggml-metal-device.h:81-92](), [ggml/src/ggml-metal/ggml-metal-ops.h:51-108]()

### Concurrency and Memory-Range Tracking

The operation context tracks memory ranges associated with graph nodes. Before a concurrency decision, it can check or add a node’s ranges; a reset inserts an encoder memory barrier and clears the range tracker. These mechanisms allow encoding to account for overlaps between tensor accesses. 

The range tracker represents each range using a buffer identifier, start and end positions, and a range type. Its initialization reserves storage for ranges and accepts a debug setting. 

Fusion is controlled through the device’s shared fusion information. The context reads `GGML_METAL_FUSION_DISABLE`-related state through that facility, and the operation object checks whether fusion is enabled before requesting the next matching pattern. 

Sources: [ggml/src/ggml-metal/ggml-metal-ops.cpp:159-185](), [ggml/src/ggml-metal/ggml-metal-common.cpp:160-184](), [ggml/src/ggml-metal/ggml-metal-ops.cpp:84-101]()

## MSL Kernels and Matrix-Multiplication Dispatch

The CMake kernel list includes MSL sources for matrix-vector multiplication, matrix-matrix multiplication, quantization, softmax, normalization, RoPE, state-space operations, convolutions, pooling, and other operation groups. 

For `GGML_OP_MUL_MAT`, `ggml_metal_op_mul_mat_use_mm` selects the matrix-matrix path only when both operands are not transposed, the device supports SIMD-group matrix operations, the inner dimension is at least 64, and the relevant output dimension exceeds 8. 

The shown `kernel_mul_mm` MSL implementation computes tiled matrix multiplication. It interprets the operands as `A(M,K) × B(K,N) -> C(M,N)`, uses threadgroup memory to stage and dequantize A tiles, runs a cooperative tensor matmul against B, and stores the result tile. It includes bounds handling for partial K tiles and edge tiles. 

A separate MMA eligibility path checks supported quantization types, layout and divisibility requirements, batch dimensions, and the number of source rows. Its helper functions choose MMA kind and K-step based on the input type and row count. 

Sources: [ggml/src/ggml-metal/CMakeLists.txt:39-76](), [ggml/src/ggml-metal/ggml-metal-common.cpp:35-42](), [ggml/src/ggml-metal/ggml-metal-common.cpp:61-118](), [ggml/src/ggml-metal/ggml-metal-common.cpp:120-158](), [ggml/src/ggml-metal/kernels/mul_mm.metal:19-49](), [ggml/src/ggml-metal/kernels/mul_mm.metal:51-79](), [ggml/src/ggml-metal/kernels/mul_mm.metal:80-146]()

## Performance Tuning and Kernel Parameter Selection

The tuning module provides buckets for Flash Attention vector-kernel dimensions and a baseline configuration keyed by `dk` and `dv`. `fa_vec_baseline_ne` contains explicit cases for selected dimension pairs and returns a default value for other pairs; `fa_vec_baseline_cfg` packages the baseline result. 

`fa_vec_tuned_table` is documented as generated tuning data keyed by Apple GPU family, data type, dimensions, and dimension buckets. The shown entries include Apple GPU family 7 and configurations for types such as F16, Q4_0, and Q4_1. 

Kernel launch parameters are also represented in shared implementation definitions. For example, `ggml-metal-impl.h` sets matrix-matrix and matrix-vector threadgroup parameters and defines operation-specific constants for Flash Attention and other kernels. 

Sources: [ggml/src/ggml-metal/ggml-metal-tuning.cpp:9-25](), [ggml/src/ggml-metal/ggml-metal-tuning.cpp:27-69](), [ggml/src/ggml-metal/ggml-metal-tuning.cpp:71-79](), [ggml/src/ggml-metal/ggml-metal-tuning.cpp:80-159](), [ggml/src/ggml-metal/ggml-metal-impl.h:4-25](), [ggml/src/ggml-metal/ggml-metal-impl.h:103-145]()

## Runtime Context and Graph Submission

`struct ggml_metal` holds the device and library, copy and sync events, a dispatch queue, extra pipelines, graph options, fusion state, command-buffer bookkeeping, graph pointer, and error state. It also stores command buffers, extra command buffers, and buffer references retained for asynchronous Metal operations. 

`ggml_metal_init` gets the native device and command queue, resolves or initializes the Metal library, creates events and a dispatch queue, initializes extra pipelines, and reads environment settings for concurrency, graph debugging, graph optimization, and capture. 

The context defines a maximum of eight command buffers for graph submission, plus the main-thread buffer. The available code also records node counts and an asynchronous encoding callback for work submitted by additional threads. 

**Diagram: runtime context setup and graph resources**

```mermaid
graph TD
    Init["ggml_metal_init"]
    Device["ggml_metal_device_get_obj"]
    Queue["ggml_metal_device_get_queue"]
    Library["ggml_metal_device_get_library"]
    Fallback["ggml_metal_library_init"]
    Events["ev_cpy and ev_sync"]
    DispatchQueue["dispatch_queue_create"]
    Pipelines["ggml_metal_pipelines_init"]
    CommandBuffers["cmd_bufs and cmd_bufs_ext"]
    Context["struct ggml_metal"]
    Init --> Device
    Init --> Queue
    Init --> Library
    Library --> Fallback
    Init --> Events
    Init --> DispatchQueue
    Init --> Pipelines
    Init --> CommandBuffers
    Device --> Context
    Queue --> Context
    Library --> Context
    Events --> Context
    DispatchQueue --> Context
    Pipelines --> Context
    CommandBuffers --> Context
```

Sources: [ggml/src/ggml-metal/ggml-metal-context.m:20-85](), [ggml/src/ggml-metal/ggml-metal-context.m:87-191]()

## Key Data Structures

### Pipeline Parameters and Kernel Arguments

`ggml_metal_pipeline_with_params` combines a pipeline handle with launch metadata, including threadgroup count, row parameters, shared-memory size, and flags. Encoder methods expose pipeline binding, byte and buffer arguments, threadgroup memory sizing, threadgroup dispatch, memory barriers, and encoding completion. 

`ggml-metal-impl.h` defines kernel argument structures containing tensor element counts and byte strides. The shown `ggml_metal_kargs_concat` uses 32-bit dimensions and 64-bit strides, with scalar fields for operation-specific parameters. 

### Context Settings

The context reads `GGML_METAL_CONCURRENCY_DISABLE`, `GGML_METAL_GRAPH_DEBUG`, `GGML_METAL_GRAPH_OPTIMIZE_DISABLE`, and `GGML_METAL_CAPTURE_COMPUTE` during initialization. Graph optimization defaults to enabled in the shown initialization and is disabled when its disable variable is set. 

Sources: [ggml/src/ggml-metal/ggml-metal-device.h:47-61](), [ggml/src/ggml-metal/ggml-metal-device.h:73-92](), [ggml/src/ggml-metal/ggml-metal-impl.h:188-222](), [ggml/src/ggml-metal/ggml-metal-context.m:140-153](), [ggml/src/ggml-metal/ggml-metal-context.m:169-174]()

## Summary

The Metal backend maps GGML graph execution to Apple GPU work through `ggml_metal_device_t`, `ggml_metal_library_t`, and `ggml_metal_op`. It maintains separate shared and private backend buffer interfaces, caches compiled pipelines, uses MSL function constants and operation-specific kernel arguments, and encodes graph nodes through Metal command encoders. 

Its execution and tuning paths include graph-node filtering, fusion checks, memory-range tracking, operation-specific matrix-kernel selection, and Flash Attention vector-kernel tuning data. 

Sources: [ggml/src/ggml-metal/ggml-metal-device.h:9-12](), [ggml/src/ggml-metal/ggml-metal-device.h:98-108](), [ggml/src/ggml-metal/ggml-metal-ops.cpp:34-67](), [ggml/src/ggml-metal/ggml-metal-device.cpp:30-62](), [ggml/src/ggml-metal/ggml-metal-device.h:81-92](), [ggml/src/ggml-metal/ggml-metal-ops.cpp:84-101](), [ggml/src/ggml-metal/ggml-metal-ops.cpp:187-220](), [ggml/src/ggml-metal/ggml-metal-common.cpp:35-42](), [ggml/src/ggml-metal/ggml-metal-tuning.cpp:9-25](), [ggml/src/ggml-metal/ggml-metal-tuning.cpp:71-79]()

---

# Page: Vulkan Backend (Cross-Platform)

# Vulkan Backend (Cross-Platform)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ops.md](docs/ops.md)
- [docs/ops/Vulkan.csv](docs/ops/Vulkan.csv)
- [ggml/src/ggml-vulkan/ggml-vulkan-buffers.cpp](ggml/src/ggml-vulkan/ggml-vulkan-buffers.cpp)
- [ggml/src/ggml-vulkan/ggml-vulkan-common.h](ggml/src/ggml-vulkan/ggml-vulkan-common.h)
- [ggml/src/ggml-vulkan/ggml-vulkan-debug.cpp](ggml/src/ggml-vulkan/ggml-vulkan-debug.cpp)
- [ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h](ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h)
- [ggml/src/ggml-vulkan/ggml-vulkan-types.h](ggml/src/ggml-vulkan/ggml-vulkan-types.h)
- [ggml/src/ggml-vulkan/ggml-vulkan.cpp](ggml/src/ggml-vulkan/ggml-vulkan.cpp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_1.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_1.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_2.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_2.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_prefill.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_prefill.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/top_k_mask.comp](ggml/src/ggml-vulkan/vulkan-shaders/top_k_mask.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp](ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp)

</details>



## Purpose and Scope

The Vulkan backend provides GGML with a Vulkan compute path using storage buffers and GLSL compute shaders. This page covers the runtime interfaces visible in the supplied headers, vendor-specific architecture detection, shader generation, Flash Attention shader structure, operation-shader examples, and available validation and debugging pointers. [ggml/src/ggml-vulkan/ggml-vulkan-common.h:20-42](), [ggml/src/ggml-vulkan/ggml-vulkan-buffers.cpp:28-37](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:34-48]()

Sources: [ggml/src/ggml-vulkan/ggml-vulkan-common.h:20-42](), [ggml/src/ggml-vulkan/ggml-vulkan-buffers.cpp:28-37](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:34-48]()

---

## Architecture Overview

The Vulkan backend’s shared declarations expose three major interfaces: device and instance management, shader and pipeline helpers, and buffer operations. The backend’s buffer-type interface is defined in `ggml-vulkan-buffers.cpp`; the shared declarations include buffer allocation and transfer helpers, pipeline and queue utilities, shader loading, and Flash Attention tuning functions. [ggml/src/ggml-vulkan/ggml-vulkan-common.h:20-90](), [ggml/src/ggml-vulkan/ggml-vulkan-buffers.cpp:28-37]()

The Vulkan types header configures Vulkan-Hpp dynamic dispatch through `ggml_vk_default_dispatcher()`, includes Vulkan and SPIR-V headers, and brings in GGML backend implementation declarations and the generated shader header. [ggml/src/ggml-vulkan/ggml-vulkan-types.h:12-26](), [ggml/src/ggml-vulkan/ggml-vulkan-types.h:39-48](), [ggml/src/ggml-vulkan/ggml-vulkan-types.h:93-95]()

### Vulkan Backend Component Architecture

```mermaid
graph TB
    subgraph "RuntimeInterfaces"
        COMMON["ggml-vulkan-common.h"]
        INSTANCE["ggml_vk_instance_init"]
        INIT["ggml_vk_init"]
        DEVICE["ggml_vk_get_device"]
        SHADER["ggml_vk_load_shaders"]
        PIPELINE["ggml_vk_submit"]
        BUFFER["ggml_vk_create_buffer_check"]
        TRANSFER["ggml_vk_buffer_write_async"]
    end

    subgraph "RuntimeAndGeneratedTypes"
        IMPL["ggml-vulkan.cpp"]
        ARCH["get_device_architecture"]
        TYPES["ggml-vulkan-types.h"]
        DISPATCH["ggml_vk_default_dispatcher"]
        GENHEADER["ggml-vulkan-shaders.hpp"]
    end

    subgraph "ShaderGeneration"
        GEN["vulkan-shaders-gen.cpp"]
        GLSL["vulkan-shaders/*.comp"]
        SPIRV["SPIR-V"]
    end

    COMMON --> INSTANCE
    COMMON --> INIT
    COMMON --> DEVICE
    COMMON --> SHADER
    COMMON --> PIPELINE
    COMMON --> BUFFER
    COMMON --> TRANSFER
    IMPL --> ARCH
    TYPES --> DISPATCH
    TYPES --> GENHEADER
    GEN --> GLSL
    GLSL --> SPIRV
    SPIRV --> GENHEADER
```

Sources: [ggml/src/ggml-vulkan/ggml-vulkan-common.h:20-90](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:3-14](), [ggml/src/ggml-vulkan/ggml-vulkan-types.h:12-26](), [ggml/src/ggml-vulkan/ggml-vulkan-types.h:93-95](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:34-48]()

---

## Device Management & Architecture Detection

### Vulkan Device Abstraction

The visible declarations provide device access and initialization through `ggml_vk_get_device()`, `ggml_vk_init()`, `ggml_vk_get_device_count()`, and `ggml_vk_get_device_description()`. The available excerpts do not show the definitions of the device context structures or the complete initialization sequence, so this section documents the declared interface rather than inferring internal ownership or lifecycle details. [ggml/src/ggml-vulkan/ggml-vulkan-common.h:20-33]()

Vulkan-Hpp calls use a dynamically configured dispatcher: `ggml_vk_default_dispatcher()` is declared in the types header and installed as `VULKAN_HPP_DEFAULT_DISPATCHER`. [ggml/src/ggml-vulkan/ggml-vulkan-types.h:12-26]()

Sources: [ggml/src/ggml-vulkan/ggml-vulkan-common.h:20-33](), [ggml/src/ggml-vulkan/ggml-vulkan-types.h:12-26]()

### GPU Architecture and Vendor Identification (`get_device_architecture`)

`get_device_architecture()` reads `vk::PhysicalDeviceProperties`, branches on `vendorID`, and inspects device extensions and chained `PhysicalDeviceProperties2` structures to classify certain device families. If required capabilities are absent or no recognized condition matches, it returns `vk_device_architecture::OTHER`. [ggml/src/ggml-vulkan/ggml-vulkan.cpp:3-14](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:26-40](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:143-144]()

| Vendor path | Detection inputs | Resulting architecture labels |
|---|---|---|
| AMD | Required extension checks for `VK_AMD_shader_core_properties`, `VK_KHR_shader_integer_dot_product`, and `VK_EXT_subgroup_size_control`; subgroup properties and optional float8 support refine the match. [ggml/src/ggml-vulkan/ggml-vulkan.cpp:6-23](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:26-55]() | `AMD_GCN`, `AMD_RDNA1`, `AMD_RDNA2`, `AMD_RDNA3`, `AMD_RDNA4` |
| Intel | `VK_EXT_subgroup_size_control` and `VK_KHR_shader_integer_dot_product`; minimum subgroup size and integer-dot-product properties refine the match. [ggml/src/ggml-vulkan/ggml-vulkan.cpp:57-91]() | `INTEL_XE1`, `INTEL_XE2` |
| NVIDIA | `VK_KHR_cooperative_matrix`; when `VK_NV_shader_sm_builtins` is present, `shaderWarpsPerSM` is used to identify Turing. [ggml/src/ggml-vulkan/ggml-vulkan.cpp:93-123]() | `NVIDIA_PRE_TURING`, `NVIDIA_TURING` |
| Qualcomm | Both `VK_KHR_cooperative_matrix` and `VK_QCOM_cooperative_matrix_conversion`. [ggml/src/ggml-vulkan/ggml-vulkan.cpp:125-141]() | `QUALCOMM_ADRENO` |
| Other or insufficient capabilities | Unmatched vendor or missing checks. [ggml/src/ggml-vulkan/ggml-vulkan.cpp:26-28](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:71-73](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:143-144]() | `OTHER` |

For AMD, the code distinguishes GCN from RDNA using subgroup sizes; RDNA subtypes are further distinguished using `wavefrontsPerSimd`, float8 extension availability, and an accelerated integer-dot-product property. Intel Xe2 is identified by a minimum subgroup size of 16; the Xe1 path requires a minimum size of 8 and an accelerated integer-dot-product property. [ggml/src/ggml-vulkan/ggml-vulkan.cpp:41-55](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:83-91]()

Sources: [ggml/src/ggml-vulkan/ggml-vulkan.cpp:3-14](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:26-55](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:57-91](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:93-144]()

### Device Architecture to Code Entity Mapping

```mermaid
graph LR
    AMD["AMD GPU"]
    INTEL["Intel Xe GPU"]
    NVIDIA["NVIDIA GPU"]
    QCOM["Qualcomm Adreno GPU"]

    ARCH["get_device_architecture"]
    AMD_EXT["VK_AMD_shader_core_properties"]
    AMD_SUBGROUP["PhysicalDeviceSubgroupSizeControlPropertiesEXT"]
    INTEL_DOT["PhysicalDeviceShaderIntegerDotProductPropertiesKHR"]
    NV_COOP["VK_KHR_cooperative_matrix"]
    NV_SM["PhysicalDeviceShaderSMBuiltinsPropertiesNV"]
    QCOM_CONVERT["VK_QCOM_cooperative_matrix_conversion"]
    OTHER["vk_device_architecture::OTHER"]

    AMD --> ARCH
    INTEL --> ARCH
    NVIDIA --> ARCH
    QCOM --> ARCH

    ARCH --> AMD_EXT
    ARCH --> AMD_SUBGROUP
    ARCH --> INTEL_DOT
    ARCH --> NV_COOP
    ARCH --> NV_SM
    ARCH --> QCOM_CONVERT
    ARCH --> OTHER
```

Sources: [ggml/src/ggml-vulkan/ggml-vulkan.cpp:3-14](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:26-55](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:57-91](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:93-144]()

### Feature and Extension Support

`ggml-vulkan-types.h` provides fallback declarations for Vulkan feature structures and extension constants when the corresponding headers do not define them. The visible fallbacks include cooperative-matrix decode-vector, shader bfloat16, mixed-float dot product, OCP microscaling types, float8, and internally synchronized queues. These declarations make names and structure layouts available at compile time; they do not establish that a runtime device supports those features. [ggml/src/ggml-vulkan/ggml-vulkan-types.h:28-37](), [ggml/src/ggml-vulkan/ggml-vulkan-types.h:97-172]()

Runtime capability checks are separate: `ggml_vk_device_is_supported()` and `ggml_vk_khr_cooperative_matrix_support()` are declared in the common header, while `get_device_architecture()` checks particular device extensions and properties. The supplied excerpts do not include the implementations of those common-header functions. [ggml/src/ggml-vulkan/ggml-vulkan-common.h:20-33](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:3-14]()

Sources: [ggml/src/ggml-vulkan/ggml-vulkan-types.h:28-37](), [ggml/src/ggml-vulkan/ggml-vulkan-types.h:97-172](), [ggml/src/ggml-vulkan/ggml-vulkan-common.h:20-33](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:3-14]()

---

## Pipeline System

### Overview

The common header declares shader loading and pipeline support through `ggml_vk_load_shaders()`, `ggml_vk_destroy_pipeline()`, descriptor-set request/allocation helpers, queue and command-pool helpers, and `ggml_vk_submit()`. It also exposes Flash Attention tuning and pipeline-state selection functions. [ggml/src/ggml-vulkan/ggml-vulkan-common.h:35-42](), [ggml/src/ggml-vulkan/ggml-vulkan-common.h:72-90]()

Shader interfaces use Vulkan push constants to pass dimensions, strides, flags, and operation parameters. For example, `vk_flash_attn_push_constants` includes dimensions, byte strides, scale and bias values, GQA ratio, and split-KV fields; the structure is statically constrained to at most 128 bytes. [ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h:84-125]()

Sources: [ggml/src/ggml-vulkan/ggml-vulkan-common.h:35-42](), [ggml/src/ggml-vulkan/ggml-vulkan-common.h:72-90](), [ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h:84-125]()

### Buffers and Transfers

`ggml-vulkan-buffers.cpp` defines `ggml_backend_vk_buffer_type_interface`, connecting GGML buffer-type callbacks to Vulkan buffer-type functions. Its buffer creation path sets storage-buffer and transfer-source/destination usage; when device-address support is enabled, it adds shader-device-address usage and allocation flags. It checks the requested size against `device->max_buffer_size` before creating the Vulkan buffer. [ggml/src/ggml-vulkan/ggml-vulkan-buffers.cpp:28-37](), [ggml/src/ggml-vulkan/ggml-vulkan-buffers.cpp:53-81]()

Memory selection examines the physical device’s memory types and chooses types satisfying requested property flags and the buffer’s memory requirements. The common header declares synchronous and asynchronous read, write, copy, and memset helpers, as well as host-pointer buffer support and staging-buffer utilities. [ggml/src/ggml-vulkan/ggml-vulkan-buffers.cpp:39-50](), [ggml/src/ggml-vulkan/ggml-vulkan-common.h:44-70]()

Sources: [ggml/src/ggml-vulkan/ggml-vulkan-buffers.cpp:28-81](), [ggml/src/ggml-vulkan/ggml-vulkan-buffers.cpp:39-50](), [ggml/src/ggml-vulkan/ggml-vulkan-common.h:44-70]()

### Matrix and Operation Push Constants

The push-constant header defines separate layouts for matrix-matrix, matrix-vector, expert-indexed matrix operations, Flash Attention, and general operation shaders. For instance, `vk_mat_mat_push_constants` carries M/N/K, strides, batch strides, workgroup/batch offsets, split-K information, broadcasting fields, and padded-N metadata. `vk_op_push_constants` provides KX/KY plus four floating-point operation parameters. [ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h:8-16](), [ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h:18-32](), [ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h:153-160]()

Sources: [ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h:8-32](), [ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h:153-160]()

### Vulkan Runtime to Code Entity Mapping

```mermaid
flowchart LR
    REQUEST["GGML backend request"]
    DEVICE_COUNT["ggml_vk_get_device_count"]
    DEVICE["ggml_vk_get_device"]
    INIT["ggml_vk_init"]
    BUFFER_TYPE["ggml_backend_vk_buffer_type_interface"]
    ALLOC["ggml_vk_create_buffer_check"]
    SHADER_LOAD["ggml_vk_load_shaders"]
    DESCRIPTOR["ggml_pipeline_allocate_descriptor_sets"]
    SUBMIT["ggml_vk_submit"]
    WAIT["ggml_vk_wait_for_fence"]
    READBACK["ggml_vk_buffer_read"]

    REQUEST --> DEVICE_COUNT
    DEVICE_COUNT --> DEVICE
    DEVICE --> INIT
    INIT --> BUFFER_TYPE
    BUFFER_TYPE --> ALLOC
    INIT --> SHADER_LOAD
    SHADER_LOAD --> DESCRIPTOR
    ALLOC --> SUBMIT
    DESCRIPTOR --> SUBMIT
    SUBMIT --> WAIT
    WAIT --> READBACK
```

Sources: [ggml/src/ggml-vulkan/ggml-vulkan-common.h:20-26](), [ggml/src/ggml-vulkan/ggml-vulkan-common.h:35-42](), [ggml/src/ggml-vulkan/ggml-vulkan-common.h:44-70](), [ggml/src/ggml-vulkan/ggml-vulkan-common.h:72-90](), [ggml/src/ggml-vulkan/ggml-vulkan-buffers.cpp:28-37]()

---

## Shader Compilation System (`vulkan-shaders-gen.cpp`)

The generator defines `GLSLC`, shader input and output paths, generated C++ targets, and a list of supported type names including floating-point, quantized, and block-quantized formats. It also sets `ASYNCIO_CONCURRENCY` to 64 and tracks whether compilation has failed through `compile_failed`. [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:34-48](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:49-78]()

`execute_command()` launches shader-tool subprocesses and captures their standard output and standard error. The Windows implementation uses process and pipe APIs; the POSIX implementation uses `fork()`, redirects output through pipes, invokes `execvp()`, and waits for process completion. The generator’s stated failure flag prevents shader subprocess failures from silently producing a broken backend library. [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:36-40](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:88-193]()

Sources: [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:34-48](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:49-78](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:88-193]()

### Shader Generation to Code Entity Mapping

```mermaid
graph LR
    GLSL["GLSL shader source"]
    GEN["vulkan-shaders-gen.cpp"]
    TYPE_NAMES["type_names"]
    EXEC["execute_command"]
    GLSLC["GLSLC"]
    OUTPUT["target_hpp and target_cpp"]
    FAILURE["compile_failed"]

    GLSL --> GEN
    GEN --> TYPE_NAMES
    GEN --> EXEC
    EXEC --> GLSLC
    GLSLC --> OUTPUT
    EXEC --> FAILURE
```

Sources: [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:34-48](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:49-78](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:88-193]()

---

## Flash Attention Shaders

The supplied Flash Attention shaders demonstrate distinct prefill and decode implementations. `flash_attn_prefill.comp` declares Q/K/V and mask buffers, output storage, push constants for tensor dimensions and strides, and specialization constants for workgroup size, tile sizes, head sizes, subgroup size, and feature flags. Its shared-memory layout is sized according to those parameters and conditional staging choices. [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_prefill.comp:13-69](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_prefill.comp:71-149]()

The decode path is split into `flash_attn_decode_phase_1.comp` and `flash_attn_decode_phase_2.comp`. Phase 1 reads Q, K/V, and mask data and writes intermediate P and MAX buffers; it enables cooperative matrices and declares tunable workgroup, GQA, head-size, and subgroup parameters. [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_1.comp:7-56]()

Phase 2 reads the intermediate PV and MAX data along with V and optional sink values, then writes the output buffer. It also enables cooperative matrices and declares specialization parameters for reduction, tile sizes, GQA, and sequence-boundary behavior. [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_2.comp:7-58](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_2.comp:112-131]()

The common runtime declarations expose `get_fa_tuning_params()` and `get_fa_pipeline_state()` for choosing Flash Attention tuning and pipeline state. They also declare scalar/shared-memory and cooperative-matrix/shared-memory support checks. The supplied excerpts do not show the runtime call sites that select these shaders. [ggml/src/ggml-vulkan/ggml-vulkan-common.h:35-42]()

Sources: [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_prefill.comp:13-69](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_prefill.comp:71-149](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_1.comp:7-56](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_2.comp:7-58](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_2.comp:112-131](), [ggml/src/ggml-vulkan/ggml-vulkan-common.h:35-42]()

### Flash Attention Data Flow

```mermaid
flowchart LR
    subgraph "Prefill"
        QP["Q buffer"]
        KP["K buffer"]
        VP["V buffer"]
        MP["M mask buffer"]
        PREFILL["flash_attn_prefill.comp"]
        OP["OV4 output"]
        QP --> PREFILL
        KP --> PREFILL
        VP --> PREFILL
        MP --> PREFILL
        PREFILL --> OP
    end

    subgraph "Decode"
        QD["Q buffer"]
        KD["KV4 buffer"]
        MD["M mask buffer"]
        PHASE1["flash_attn_decode_phase_1.comp"]
        P["P intermediate"]
        MAX["MAX intermediate"]
        VD["V buffer"]
        S["S sink buffer"]
        PHASE2["flash_attn_decode_phase_2.comp"]
        OD["OV4 output"]
        QD --> PHASE1
        KD --> PHASE1
        MD --> PHASE1
        PHASE1 --> P
        PHASE1 --> MAX
        P --> PHASE2
        MAX --> PHASE2
        VD --> PHASE2
        S --> PHASE2
        PHASE2 --> OD
    end
```

Sources: [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_prefill.comp:13-26](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_1.comp:14-19](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_2.comp:14-19]()

---

## Operation Shaders

The supplied operation-shader example, `top_k_mask.comp`, uses one workgroup per row. It fills the output row with the bit pattern representing negative infinity, synchronizes the workgroup, then copies mask values for selected picks and extra cells. It can ignore picks with invalid indices or, when scores are enabled, non-live scores; block picks copy the cells associated with each selected pick. [ggml/src/ggml-vulkan/vulkan-shaders/top_k_mask.comp:6-8](), [ggml/src/ggml-vulkan/vulkan-shaders/top_k_mask.comp:45-95]()

The backend operation-support table records Vulkan support by operation and test case. The CSV includes tested cases for elementwise operations such as `ABS`, `NEG`, `GELU`, and `EXP`; the generated operations documentation labels Vulkan’s support status per operation, including partial support where applicable. These tables describe test-reported support, not guarantees for every tensor shape or type. [docs/ops/Vulkan.csv:1-20](), [docs/ops.md:1-18]()

| Area | Evidence in supplied files |
|---|---|
| Top-k mask operation | Shader parameters, input/output bindings, row initialization, barrier, and selected-cell copying are visible in `top_k_mask.comp`. [ggml/src/ggml-vulkan/vulkan-shaders/top_k_mask.comp:13-43](), [ggml/src/ggml-vulkan/vulkan-shaders/top_k_mask.comp:56-95]() |
| Operation support reporting | `docs/ops.md` defines full, partial, and unsupported markers and includes a Vulkan column; `docs/ops/Vulkan.csv` records individual support test cases. [docs/ops.md:5-18](), [docs/ops/Vulkan.csv:1-20]() |
| Backend push-constant layouts | `ggml-vulkan-push-constants.h` declares layouts for common operation, matrix, and Flash Attention parameters. [ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h:8-16](), [ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h:84-125](), [ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h:153-160]() |

Sources: [ggml/src/ggml-vulkan/vulkan-shaders/top_k_mask.comp:6-8](), [ggml/src/ggml-vulkan/vulkan-shaders/top_k_mask.comp:13-43](), [ggml/src/ggml-vulkan/vulkan-shaders/top_k_mask.comp:45-95](), [docs/ops.md:5-18](), [docs/ops/Vulkan.csv:1-20]()

---

## Debugging and Validation

The shared Vulkan header declares logging controls for memory, performance, synchronization, and pipeline-statistics filtering. The runtime excerpt also exposes `ggml_vk_print_device_fault_info()`, which returns early when device-fault support or its function pointer is unavailable. The provided implementation excerpt ends before the rest of that function, so further fault-reporting behavior is not described here. [ggml/src/ggml-vulkan/ggml-vulkan-common.h:8-18](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:149-154]()

The Vulkan types header includes CPU support when `GGML_VULKAN_RUN_TESTS` or `GGML_VULKAN_CHECK_RESULTS` is defined. The operation support CSV and generated operations documentation provide additional evidence for backend operation coverage. The supplied file listing names `ggml-vulkan-debug.cpp`, but does not include its contents, so this page does not infer its specific debug commands or mechanisms. [ggml/src/ggml-vulkan/ggml-vulkan-types.h:7-10](), [docs/ops/Vulkan.csv:1-20](), [docs/ops.md:1-18]()

Sources: [ggml/src/ggml-vulkan/ggml-vulkan-common.h:8-18](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:149-154](), [ggml/src/ggml-vulkan/ggml-vulkan-types.h:7-10](), [docs/ops/Vulkan.csv:1-20](), [docs/ops.md:1-18]()

---

## Summary

The visible Vulkan backend interfaces cover device discovery, Vulkan-Hpp dispatch, GPU buffer creation and transfers, shader loading, pipeline and queue helpers, and Flash Attention tuning. Vendor classification uses extension and physical-device property checks; shader generation invokes compiler subprocesses and tracks failures; the provided Flash Attention shaders include prefill and two-phase decode paths. The operation-support CSV and documentation provide test-derived coverage information, while `top_k_mask.comp` illustrates a concrete operation shader. [ggml/src/ggml-vulkan/ggml-vulkan-common.h:20-90](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:3-14](), [ggml/src/ggml-vulkan/ggml-vulkan-buffers.cpp:28-81](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:34-48](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_prefill.comp:13-26](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_1.comp:14-19](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_2.comp:14-19](), [ggml/src/ggml-vulkan/vulkan-shaders/top_k_mask.comp:45-95]()

Sources: [ggml/src/ggml-vulkan/ggml-vulkan-common.h:20-90](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:3-14](), [ggml/src/ggml-vulkan/ggml-vulkan-buffers.cpp:28-81](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:34-48](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_prefill.comp:13-26](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_1.comp:14-19](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_2.comp:14-19](), [ggml/src/ggml-vulkan/vulkan-shaders/top_k_mask.comp:45-95]()

---

# Page: SYCL Backend (Intel)

# SYCL Backend (Intel)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/sycl/build.sh](examples/sycl/build.sh)
- [examples/sycl/win-build-sycl.bat](examples/sycl/win-build-sycl.bat)
- [ggml/src/ggml-sycl/CMakeLists.txt](ggml/src/ggml-sycl/CMakeLists.txt)
- [ggml/src/ggml-sycl/common.hpp](ggml/src/ggml-sycl/common.hpp)
- [ggml/src/ggml-sycl/element_wise.cpp](ggml/src/ggml-sycl/element_wise.cpp)
- [ggml/src/ggml-sycl/esimd.hpp](ggml/src/ggml-sycl/esimd.hpp)
- [ggml/src/ggml-sycl/fattn-onednn.cpp](ggml/src/ggml-sycl/fattn-onednn.cpp)
- [ggml/src/ggml-sycl/fattn-onednn.hpp](ggml/src/ggml-sycl/fattn-onednn.hpp)
- [ggml/src/ggml-sycl/fattn.cpp](ggml/src/ggml-sycl/fattn.cpp)
- [ggml/src/ggml-sycl/presets.hpp](ggml/src/ggml-sycl/presets.hpp)

</details>



## Purpose and scope

The SYCL backend is GGML’s heterogeneous-computing execution engine designed primarily for Intel GPUs (including Data Center Max, Flex, Arc, and integrated graphics). It leverages SYCL, the oneAPI ecosystem, and optionally oneDNN to accelerate tensor operations. This page covers the backend’s build configuration, kernel organization, hardware acceleration paths (such as XMX, ESIMD, and Flash Attention), and precision controls.

Sources: [docs/backend/SYCL.md:18-30](), [ggml/src/ggml-sycl/CMakeLists.txt:1-33](), [ggml/src/ggml-sycl/ggml-sycl.cpp:50-56]()

## Architecture overview

The SYCL backend is structured as the `ggml-sycl` dynamic backend library. Its CMake configuration validates target constraints, detects the oneAPI compiler environment (`icpx` or `clang++`), and links optional components like Level Zero and oneDNN [ggml/src/ggml-sycl/CMakeLists.txt:3-17](), [ggml/src/ggml-sycl/CMakeLists.txt:108-156]().

Core headers like `ggml/src/ggml-sycl/common.hpp` declare shared types, precision configuration enums, error-checking macros, and runtime control flags [ggml/src/ggml-sycl/common.hpp:16-152](). Kernel definitions are split into specialized modules covering element-wise operations (`element_wise.cpp`), normalization (`norm.cpp`), dequantization (`dequantize.hpp`), quantized matrix-vector multiplication (`mmvq.cpp`, `dmmv.cpp`), and Flash Attention (`fattn.cpp`, `fattn-onednn.cpp`) [ggml/src/ggml-sycl/common.hpp:47-51](), [ggml/src/ggml-sycl/element_wise.cpp:1-5](), [ggml/src/ggml-sycl/fattn.cpp:14-24]().

Sources: [ggml/src/ggml-sycl/CMakeLists.txt:7-33](), [ggml/src/ggml-sycl/common.hpp:16-152](), [ggml/src/ggml-sycl/ggml-sycl.cpp:64-94]()

### Concept-to-code map: backend structure

**Diagram: SYCL backend responsibilities and source entities**

```mermaid
flowchart LR
    Build["Buildggml-sycl"]
    CMake["ggml/src/ggml-sycl/CMakeLists.txt"]
    Entry["ggml-sycl.cpp"]
    Shared["common.hpp"]
    Presets["presets.hpp"]
    Norm["norm.hpp"]
    Element["element_wise.cpp"]
    MMVQ["mmvq.cpp"]
    FA["fattn.cpp"]

    Build --> CMake
    CMake --> Entry
    Entry --> Shared
    Entry --> Presets
    Entry --> Norm
    Entry --> Element
    Entry --> MMVQ
    Entry --> FA
```

Sources: [ggml/src/ggml-sycl/CMakeLists.txt:21-33](), [ggml/src/ggml-sycl/ggml-sycl.cpp:64-94](), [ggml/src/ggml-sycl/common.hpp:47-56](), [ggml/src/ggml-sycl/presets.hpp:13-21]()

## Build System and Scripts

The backend provides automated build scripts for Linux (`examples/sycl/build.sh`) and Windows (`examples/sycl/win-build-sycl.bat`). These scripts handle environment initialization (such as sourcing `/opt/intel/oneapi/setvars.sh`), precision selection (`fp32` vs `fp16`), OpenSSL support, XMX acceleration toggles, and AOT compilation flags (`--aot`) [examples/sycl/build.sh:19-61](), [examples/sycl/win-build-sycl.bat:6-55]().

CMake options include:
- `GGML_SYCL`: Enables the SYCL backend [examples/sycl/build.sh:79-87]()
- `GGML_SYCL_F16`: Builds with FP16 precision support [examples/sycl/win-build-sycl.bat:96]()
- `GGML_SYCL_SUPPORT_XMX`: Enables XMX / DPAS hardware acceleration paths [examples/sycl/win-build-sycl.bat:42]()
- `GGML_SYCL_SUPPORT_LEVEL_ZERO_API`: Links against the Level Zero loader (`ze_loader`) for direct device-memory allocation, bypassing DMA-buf/TTM system RAM staging [ggml/src/ggml-sycl/CMakeLists.txt:109-128]()
- `GGML_SYCL_DNN`: Integrates oneDNN for accelerated SDPA and GEMM primitives [ggml/src/ggml-sycl/CMakeLists.txt:143-155]()

Sources: [examples/sycl/build.sh:6-99](), [examples/sycl/win-build-sycl.bat:6-105](), [ggml/src/ggml-sycl/CMakeLists.txt:108-156]()

### Concept-to-code map: build and initialization

**Diagram: build script and configuration flow**

```mermaid
flowchart TD
    Script["build.sh / win-build-sycl.bat"]
    Env["oneAPI setvars.sh / setvars.bat"]
    CMake["CMakeLists.txt"]
    Target["GGML_SYCL_TARGET=INTEL"]
    L0["Level Zero ze_loader"]
    DNNL["oneDNN dnnl-config.cmake"]
    Library["ggml-sycl backend library"]

    Script --> Env --> CMake --> Target
    CMake --> L0
    CMake --> DNNL
    Target --> Library
    L0 --> Library
    DNNL --> Library
```

Sources: [examples/sycl/build.sh:68-88](), [examples/sycl/win-build-sycl.bat:90-104](), [ggml/src/ggml-sycl/CMakeLists.txt:3-18](), [ggml/src/ggml-sycl/CMakeLists.txt:108-156]()

## Kernel and Data-Flow Patterns

### Quantized Matrix-Vector Multiplication (MMVQ) and ESIMD
`mmvq.cpp` and `esimd.hpp` implement high-performance quantized matrix-vector routines. Using Intel Explicit SIMD (ESIMD) extensions, kernels such as `esimd_reorder_q_traits` load activation slices and weight blocks, dequantize them into chunks, and execute fused MAC chains [ggml/src/ggml-sycl/esimd.hpp:13-33](). The multi-column reordered kernels support fused epilogues like `glu(gate, up)` and adaptive row-work partitioning [ggml/src/ggml-sycl/mmvq.cpp:64-113](). Block sizes and warp constants are defined centrally in `presets.hpp` [ggml/src/ggml-sycl/presets.hpp:16-76]().

Sources: [ggml/src/ggml-sycl/mmvq.cpp:13-122](), [ggml/src/ggml-sycl/esimd.hpp:13-147](), [ggml/src/ggml-sycl/presets.hpp:16-76]()

### Element-Wise Operations
`element_wise.cpp` defines unary and binary element-wise transformation kernels (such as `op_gelu_erf`, `op_gelu_quick`, `op_silu`, `op_sigmoid`, and `op_hardsigmoid`). These templates handle native types as well as `sycl::ext::oneapi::bfloat16` by casting through standard floating-point types or calling experimental math intrinsics [ggml/src/ggml-sycl/element_wise.cpp:52-167]().

Sources: [ggml/src/ggml-sycl/element_wise.cpp:1-202]()

### Flash Attention and oneDNN SDPA
`fattn.cpp` manages Flash Attention kernel dispatch, selecting between vector (`BEST_FATTN_KERNEL_VEC`), DPAS (`BEST_FATTN_KERNEL_DPAS`), oneDNN (`BEST_FATTN_KERNEL_ONEDNN`), tile (`BEST_FATTN_KERNEL_TILE`), and MKL paths [ggml/src/ggml-sycl/fattn.cpp:97-140](). 

`fattn-onednn.cpp` implements the oneDNN fused graph SDPA path (`ggml_sycl_flash_attn_ext_onednn`). It verifies supported tensor structures (such as F16 or standard quantized K/V caches like Q4_0–Q8_0), binds F16 KV caches in place when memory strides allow, and compiles contiguous-input GQA SDPA graphs (`MatMul->Divide->Add->SoftMax->MatMul`) [ggml/src/ggml-sycl/fattn-onednn.hpp:8-20](), [ggml/src/ggml-sycl/fattn-onednn.cpp:18-120]().

Sources: [ggml/src/ggml-sycl/fattn.cpp:97-151](), [ggml/src/ggml-sycl/fattn-onednn.hpp:1-22](), [ggml/src/ggml-sycl/fattn-onednn.cpp:18-167]()

**Diagram: Flash Attention kernel dispatch pipeline**

```mermaid
flowchart TD
    Invoke["ggml_sycl_get_best_fattn_kernel"]
    CheckEnabled{"g_ggml_sycl_enable_flash_attention"}
    CheckOnednn{"Q >= 32 & oneDNN supported"}
    CheckMKL{"n_kv >= 1024 & standard shape"}
    OnednnKernel["BEST_FATTN_KERNEL_ONEDNN"]
    MKLKernel["BEST_FATTN_KERNEL_MKL"]
    TileKernel["BEST_FATTN_KERNEL_TILE / VEC"]

    Invoke --> CheckEnabled
    CheckEnabled -->|"yes"| CheckOnednn
    CheckEnabled -->|"no"| None["BEST_FATTN_KERNEL_NONE"]
    CheckOnednn -->|"yes"| OnednnKernel
    CheckOnednn -->|"no"| CheckMKL
    CheckMKL -->|"yes"| MKLKernel
    CheckMKL -->|"no"| TileKernel
```

Sources: [ggml/src/ggml-sycl/fattn.cpp:108-151](), [ggml/src/ggml-sycl/fattn-onednn.cpp:43-120]()

## Precision and Optimization Controls

Runtime behavior and compilation settings are controlled via global variables declared in `common.hpp` and defined across backend source files:
- `g_ggml_sycl_enable_optimize`, `g_ggml_sycl_enable_fusion`, `g_ggml_sycl_enable_esimd`: Control ESIMD and kernel fusion optimizations [ggml/src/ggml-sycl/common.hpp:71-75]().
- `g_ggml_sycl_xmx_gather_types`: Bitmask representing which quantized weight formats (`IQ4_NL`, `Q4_K`, `Q8_0`, etc.) use XMX dequant-GEMM paths [ggml/src/ggml-sycl/common.hpp:82-100]().
- `g_ggml_sycl_dynamic_precision`: Selects operating precision (`F16`, `BF16`, `TF32`, or `F32`) for matrix multiplication operands [ggml/src/ggml-sycl/common.hpp:114-125]().
- `g_ggml_sycl_fa_onednn`: Enables or disables oneDNN graph SDPA execution [ggml/src/ggml-sycl/common.hpp:144]().

Sources: [ggml/src/ggml-sycl/common.hpp:70-151]()

## Summary: Concept-to-Code Map

This map associates backend tasks with their concrete code implementations.

**Diagram: Natural-language tasks mapped to SYCL code entities**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        BuildScript["Build SYCL via script"]
        QuantizedMMV["ESIMD Quantized MatVec"]
        ElementOps["Element-wise GELU/Silu"]
        FlashAttn["Flash Attention Dispatch"]
        OneDNNFA["oneDNN Graph SDPA"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Script["examples/sycl/build.sh"]
        MMVQ["ggml-sycl/mmvq.cpp"]
        ESIMD["ggml-sycl/esimd.hpp"]
        Element["ggml-sycl/element_wise.cpp"]
        Fattn["ggml-sycl/fattn.cpp"]
        Onednn["ggml-sycl/fattn-onednn.cpp"]
    end

    BuildScript --> Script
    QuantizedMMV --> MMVQ
    QuantizedMMV --> ESIMD
    ElementOps --> Element
    FlashAttn --> Fattn
    OneDNNFA --> Onednn
```

Sources: [examples/sycl/build.sh:1-61](), [ggml/src/ggml-sycl/mmvq.cpp:64-113](), [ggml/src/ggml-sycl/esimd.hpp:13-33](), [ggml/src/ggml-sycl/element_wise.cpp:52-167](), [ggml/src/ggml-sycl/fattn.cpp:97-140](), [ggml/src/ggml-sycl/fattn-onednn.cpp:18-120]()

---

# Page: HIP, CANN, and Other Backends

# HIP, CANN, and Other Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/backend/snapdragon/developer.md](docs/backend/snapdragon/developer.md)
- [docs/ops/WebGPU.csv](docs/ops/WebGPU.csv)
- [ggml/include/ggml-rpc.h](ggml/include/ggml-rpc.h)
- [ggml/src/ggml-cann/aclnn_ops.cpp](ggml/src/ggml-cann/aclnn_ops.cpp)
- [ggml/src/ggml-cuda/vendors/hip.h](ggml/src/ggml-cuda/vendors/hip.h)
- [ggml/src/ggml-et/ggml-et-ops.cpp](ggml/src/ggml-et/ggml-et-ops.cpp)
- [ggml/src/ggml-et/ggml-et.cpp](ggml/src/ggml-et/ggml-et.cpp)
- [ggml/src/ggml-hexagon/ggml-hexagon.cpp](ggml/src/ggml-hexagon/ggml-hexagon.cpp)
- [ggml/src/ggml-hexagon/htp-kparams.cpp](ggml/src/ggml-hexagon/htp-kparams.cpp)
- [ggml/src/ggml-hexagon/htp-repack.cpp](ggml/src/ggml-hexagon/htp-repack.cpp)
- [ggml/src/ggml-hexagon/htp-repack.h](ggml/src/ggml-hexagon/htp-repack.h)
- [ggml/src/ggml-hexagon/htp/hmx-mm-kernels-tiled.h](ggml/src/ggml-hexagon/htp/hmx-mm-kernels-tiled.h)
- [ggml/src/ggml-hexagon/htp/htp-ops.h](ggml/src/ggml-hexagon/htp/htp-ops.h)
- [ggml/src/ggml-hexagon/htp/htp-tensor.h](ggml/src/ggml-hexagon/htp/htp-tensor.h)
- [ggml/src/ggml-hexagon/htp/hvx-mm-kernels-tiled.h](ggml/src/ggml-hexagon/htp/hvx-mm-kernels-tiled.h)
- [ggml/src/ggml-hexagon/htp/matmul-ops.c](ggml/src/ggml-hexagon/htp/matmul-ops.c)
- [ggml/src/ggml-hexagon/htp/matmul-ops.h](ggml/src/ggml-hexagon/htp/matmul-ops.h)
- [ggml/src/ggml-opencl/CMakeLists.txt](ggml/src/ggml-opencl/CMakeLists.txt)
- [ggml/src/ggml-opencl/kernels/flash_attn_pre_f16.cl](ggml/src/ggml-opencl/kernels/flash_attn_pre_f16.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_pv_direct.cl](ggml/src/ggml-opencl/kernels/flash_attn_pv_direct.cl)
- [ggml/src/ggml-opencl/kernels/mul_mm_f16_f32_kq_p8.cl](ggml/src/ggml-opencl/kernels/mul_mm_f16_f32_kq_p8.cl)
- [ggml/src/ggml-opencl/kernels/mul_mm_q8_f32_kqv.cl](ggml/src/ggml-opencl/kernels/mul_mm_q8_f32_kqv.cl)
- [ggml/src/ggml-opencl/kernels/softmax_4_f16.cl](ggml/src/ggml-opencl/kernels/softmax_4_f16.cl)
- [ggml/src/ggml-openvino/openvino/op_table.cpp](ggml/src/ggml-openvino/openvino/op_table.cpp)
- [ggml/src/ggml-vulkan/ggml-vulkan-comm.cpp](ggml/src/ggml-vulkan/ggml-vulkan-comm.cpp)
- [ggml/src/ggml-webgpu/ggml-webgpu-shader-lib.hpp](ggml/src/ggml-webgpu/ggml-webgpu-shader-lib.hpp)
- [ggml/src/ggml-webgpu/ggml-webgpu.cpp](ggml/src/ggml-webgpu/ggml-webgpu.cpp)
- [ggml/src/ggml-webgpu/wgsl-shaders/count_equal.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/count_equal.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/pad.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/pad.wgsl)
- [ggml/src/ggml-zdnn/ggml-zdnn.cpp](ggml/src/ggml-zdnn/ggml-zdnn.cpp)
- [ggml/src/ggml-zendnn/ggml-zendnn.cpp](ggml/src/ggml-zendnn/ggml-zendnn.cpp)

</details>



## Purpose and Scope

This page covers GGML backends beyond the primary CUDA, Metal, Vulkan, and SYCL backends. The supplied source excerpts provide implementation detail for Hexagon and WebGPU; the file inventory also identifies HIP, CANN, MUSA, OpenCL, RPC, zDNN, ZenDNN, OpenVINO, and ExecuTorch sources. For those inventory-only backends, this page identifies the available code paths but does not infer behavior from filenames alone. VirtGPU and BLAS are in scope, but no corresponding implementation file was included in the supplied inventory.

Sources: [ggml/src/ggml-hexagon/ggml-hexagon.cpp:46-64](), [ggml/src/ggml-webgpu/ggml-webgpu.cpp:6-17](), [ggml/src/ggml-cuda/vendors/hip.h:1-1](), [ggml/src/ggml-cann/aclnn_ops.cpp:1-1]()

---

## Backend Architecture and Registration

The supplied code shows backend-specific ways to represent and prepare work. Hexagon maps GGML operations to HTP opcodes with `htp_op_remap()` and has separate host-side and HTP-side libraries [ggml/src/ggml-hexagon/htp-kparams.cpp:15-107](), [docs/backend/snapdragon/developer.md:5-12](). WebGPU builds dispatch descriptions from a pipeline, parameters, bind-group entries, and a workgroup grid [ggml/src/ggml-webgpu/ggml-webgpu.cpp:158-170](). The provided file inventory identifies other backend sources, but does not show their registration or dispatch paths.

### Backend Topology

```mermaid
graph LR
    GGML["GGML tensor operations"]
    HEXMAP["htp_op_remap"]
    HTP["HTP_OP_* opcode"]
    HOST["libggml-hexagon"]
    NPU["libggml-htp-vNN"]
    WGPU["webgpu_dispatch_desc"]
    PIPE["webgpu_pipeline"]
    WGSL["WebGPU compute shader"]
    OTHER["Inventory-only backend sources"]
    GGML --> HEXMAP
    HEXMAP --> HTP
    HOST --> HTP
    HTP --> NPU
    GGML --> WGPU
    WGPU --> PIPE
    PIPE --> WGSL
    GGML -. "implementation details not shown" .-> OTHER
```

Sources: [ggml/src/ggml-hexagon/htp-kparams.cpp:15-107](), [docs/backend/snapdragon/developer.md:5-12](), [ggml/src/ggml-webgpu/ggml-webgpu.cpp:158-170](), [ggml/src/ggml-webgpu/ggml-webgpu.cpp:6-17]()

---

## Hexagon Backend (Qualcomm DSP)

The Hexagon backend is split between `libggml-hexagon`, the CPU-side GGML backend, and a hardware-version-specific `libggml-htp-vNN` shared library containing the HTP dispatcher and kernels. The correct HTP library is selected at runtime according to hardware version [docs/backend/snapdragon/developer.md:5-12]().

The host-side implementation includes backend interfaces, op-node support, repacking, fusion, and kernel-parameter code [ggml/src/ggml-hexagon/ggml-hexagon.cpp:46-64](). Its configuration includes device count, HVX/HMX selection, VTCM sizing, power mode, operation batching, fusion, and runtime repacking controls [ggml/src/ggml-hexagon/ggml-hexagon.cpp:70-95](), [ggml/src/ggml-hexagon/ggml-hexagon.cpp:131-154]().

Sources: [docs/backend/snapdragon/developer.md:5-12](), [ggml/src/ggml-hexagon/ggml-hexagon.cpp:46-64](), [ggml/src/ggml-hexagon/ggml-hexagon.cpp:70-95](), [ggml/src/ggml-hexagon/ggml-hexagon.cpp:131-154]()

### Operation Mapping and Matmul Kernel Parameters

`htp_op_remap()` translates GGML ops to HTP opcodes. It handles operations such as matrix multiplication, attention, normalization, copying, convolutions, and recurrent/state-space operations. For `GGML_OP_UNARY` and `GGML_OP_GLU`, it further selects HTP opcodes based on the operation subtype; unmatched operations return `HTP_OP_INVALID` [ggml/src/ggml-hexagon/htp-kparams.cpp:15-107]().

Matmul kernel choices include HMX 2D and batched paths, HVX floating-point paths, and HVX quantized row/block paths. `htp_mm_kernel_params` carries execution choices and precomputed dimensions and scratch requirements, including thread counts, tiling, VTCM size, and fast-division values [ggml/src/ggml-hexagon/htp/matmul-ops.h:43-94](). The HMX chunk solver searches for M/N chunks that fit within a VTCM budget and scores candidate chunkings, with tile dimensions of 32 rows and 32 columns [ggml/src/ggml-hexagon/htp/matmul-ops.h:16-21](), [ggml/src/ggml-hexagon/htp/matmul-ops.h:101-175]().

Sources: [ggml/src/ggml-hexagon/htp-kparams.cpp:15-107](), [ggml/src/ggml-hexagon/htp/matmul-ops.h:16-21](), [ggml/src/ggml-hexagon/htp/matmul-ops.h:43-94](), [ggml/src/ggml-hexagon/htp/matmul-ops.h:101-175]()

### Weight Repacking, Memory, and Data Flow

The Hexagon backend repacks eligible contiguous weight tensors into tiled layouts. Eligibility is checked by `htp_is_tiled_weight_tensor()`, which filters on type, contiguity, view status, dimensions, and shape [ggml/src/ggml-hexagon/htp-repack.h:10-36](). `htp_repack_tensor_tiled()` and `htp_unpack_tensor_tiled()` are the declared conversion entry points [ggml/src/ggml-hexagon/htp-repack.h:62-63](). The developer guide describes host-side repacking during model load or runtime repacking, and explains that tile layouts support transfer into VTCM and match HVX/HMX dimensions [docs/backend/snapdragon/developer.md:51-71]().

Snapdragon unified DDR is accessible by CPU, GPU, and NPU; VTCM is used for intermediate data and streaming buffers [docs/backend/snapdragon/developer.md:27-31](). For models larger than a session’s address window, inactive weight buffers can be dynamically mapped during batch preparation and unmapped when no longer needed [docs/backend/snapdragon/developer.md:33-45]().

The tiled matmul path includes HVX routines for quantizing activations and dequantizing tiled weights. For example, the shown `Q4_0` task extracts nibbles, offsets and unpacks values, then converts and scales them into FP16 [ggml/src/ggml-hexagon/htp/hmx-mm-kernels-tiled.h:72-133](). Activation quantization computes scale-related values, packs quantized data, and writes tiled blocks [ggml/src/ggml-hexagon/htp/hvx-mm-kernels-tiled.h:1-7](), [ggml/src/ggml-hexagon/htp/hvx-mm-kernels-tiled.h:54-71](), [ggml/src/ggml-hexagon/htp/hvx-mm-kernels-tiled.h:119-130]().

**Diagram: Hexagon host-to-kernel data path**

```mermaid
flowchart LR
    MODEL["GGML weight tensor"]
    ELIGIBLE["htp_is_tiled_weight_tensor"]
    REPACK["htp_repack_tensor_tiled"]
    TILE["HTP tiled weight layout"]
    DDR["Shared DDR or RPCMEM"]
    VTCM["VTCM streaming and scratch buffers"]
    QUANT["quantize_block_f32_q8_1_tiled"]
    MATMUL["HTP matmul kernels"]
    REMAP["htp_op_remap"]
    OPCODE["HTP_OP_MUL_MAT"]
    MODEL --> ELIGIBLE
    ELIGIBLE --> REPACK
    REPACK --> TILE
    TILE --> DDR
    DDR --> VTCM
    QUANT --> VTCM
    REMAP --> OPCODE
    OPCODE --> MATMUL
    VTCM --> MATMUL
```

Sources: [ggml/src/ggml-hexagon/htp-repack.h:10-36](), [ggml/src/ggml-hexagon/htp-repack.h:62-63](), [docs/backend/snapdragon/developer.md:27-45](), [ggml/src/ggml-hexagon/htp-kparams.cpp:15-19](), [ggml/src/ggml-hexagon/htp/hvx-mm-kernels-tiled.h:1-7](), [ggml/src/ggml-hexagon/htp/matmul-ops.c:148-163]()

### Natural-Language Concepts Mapped to Hexagon Code Entities

```mermaid
graph LR
    subgraph "Natural language"
        MAP["Map GGML operation to HTP opcode"]
        WEIGHT["Repack eligible weight tensor"]
        PARAM["Choose matmul kernel and VTCM chunks"]
        QUANT["Prepare tiled activation"]
        DEVICE["Configure Hexagon device and execution"]
    end
    subgraph "Code entities"
        REMAP["htp_op_remap"]
        ELIGIBLE["htp_is_tiled_weight_tensor"]
        REPACK["htp_repack_tensor_tiled"]
        PARAMS["htp_mm_kernel_params"]
        CHUNKS["htp_mm_hmx_compute_chunks"]
        ACT["quantize_block_f32_q8_1_tiled_impl"]
        CONFIG["opt_nhmx opt_vtcm_size opt_opfusion opt_rt_repack"]
    end
    MAP --> REMAP
    WEIGHT --> ELIGIBLE
    ELIGIBLE --> REPACK
    PARAM --> PARAMS
    PARAM --> CHUNKS
    QUANT --> ACT
    DEVICE --> CONFIG
```

Sources: [ggml/src/ggml-hexagon/htp-kparams.cpp:15-107](), [ggml/src/ggml-hexagon/htp-repack.h:10-36](), [ggml/src/ggml-hexagon/htp-repack.h:62-63](), [ggml/src/ggml-hexagon/htp/matmul-ops.h:60-94](), [ggml/src/ggml-hexagon/htp/matmul-ops.h:101-175](), [ggml/src/ggml-hexagon/htp/hvx-mm-kernels-tiled.h:6-8](), [ggml/src/ggml-hexagon/ggml-hexagon.cpp:84-95](), [ggml/src/ggml-hexagon/ggml-hexagon.cpp:148-154]()

---

## WebGPU Backend (Browser and Native WebGPU Platforms)

The WebGPU implementation uses `wgpu::Device`, `wgpu::Buffer`, and WebGPU C++ bindings [ggml/src/ggml-webgpu/ggml-webgpu.cpp:17-33](). It tracks backend capabilities, including limits and optional subgroup, subgroup-matrix, and dot-product support [ggml/src/ggml-webgpu/ggml-webgpu.cpp:172-182](). The supplied operation-test CSV records tested support cases for operations including unary functions and their in-place variants; it is a test-results artifact rather than a complete backend support specification [docs/ops/WebGPU.csv:1-85]().

### Parameters, Pipelines, and Tensor Addressing

`webgpu_param_arena` allocates an aligned uniform-buffer region divided into slots. `alloc_slot()` checks that the requested size fits and aborts if the slot arena is exhausted; `reset()` rewinds the slot cursor, and cleanup destroys the buffer [ggml/src/ggml-webgpu/ggml-webgpu.cpp:117-155]().

A `webgpu_dispatch_desc` contains a `webgpu_pipeline`, parameter words, bind-group entries, and a two-dimensional workgroup grid [ggml/src/ggml-webgpu/ggml-webgpu.cpp:158-170](). Because WebGPU buffers do not expose ordinary pointers to their locations, the backend uses a fake base pointer and computes tensor offsets from the base tensor and view offset [ggml/src/ggml-webgpu/ggml-webgpu.cpp:99-106](). `compute_2d_workgroups()` forms a rectangular workgroup grid from a total workgroup count and per-dimension limit [ggml/src/ggml-webgpu/ggml-webgpu.cpp:35-43]().

Sources: [ggml/src/ggml-webgpu/ggml-webgpu.cpp:17-33](), [ggml/src/ggml-webgpu/ggml-webgpu.cpp:35-43](), [ggml/src/ggml-webgpu/ggml-webgpu.cpp:99-106](), [ggml/src/ggml-webgpu/ggml-webgpu.cpp:117-182](), [docs/ops/WebGPU.csv:1-85]()

### Natural-Language Concepts Mapped to WebGPU Code Entities

```mermaid
graph LR
    subgraph "Natural language"
        OFFSET["Resolve tensor view offset"]
        PARAM["Allocate dispatch parameters"]
        DESCRIBE["Describe compute dispatch"]
        GRID["Arrange workgroups in two dimensions"]
        CAPS["Record device capabilities"]
    end
    subgraph "Code entities"
        FUNC["ggml_webgpu_tensor_offset"]
        ARENA["webgpu_param_arena"]
        DESC["webgpu_dispatch_desc"]
        GRIDFUNC["compute_2d_workgroups"]
        CAP["webgpu_capabilities"]
    end
    OFFSET --> FUNC
    PARAM --> ARENA
    DESCRIBE --> DESC
    DESC --> ARENA
    GRID --> GRIDFUNC
    DESCRIBE --> GRIDFUNC
    CAPS --> CAP
```

Sources: [ggml/src/ggml-webgpu/ggml-webgpu.cpp:35-43](), [ggml/src/ggml-webgpu/ggml-webgpu.cpp:99-106](), [ggml/src/ggml-webgpu/ggml-webgpu.cpp:117-182]()

---

## Other Backends Overview

The following paths are present in the supplied file inventory. Except where noted, only the filenames—not implementation contents—were supplied, so the table makes no claims about runtime behavior, supported operations, or hardware compatibility.

| Backend | Supplied code path | What the supplied contents establish |
|---|---|---|
| HIP / ROCm | `ggml/src/ggml-cuda/vendors/hip.h` | The inventory includes a HIP-related header; implementation details were not supplied. |
| CANN | `ggml/src/ggml-cann/aclnn_ops.cpp` | An ACLNN operations source path is listed; its contents were not supplied. |
| MUSA | No path included | No implementation path or contents were supplied. |
| OpenCL | `ggml/src/ggml-opencl/CMakeLists.txt`; kernel paths including `softmax_4_f16.cl`, `flash_attn_pv_direct.cl`, `mul_mm_f16_f32_kq_p8.cl`, `mul_mm_q8_f32_kqv.cl`, and `flash_attn_pre_f16.cl` | Build and kernel filenames are listed, but their contents were not supplied. |
| RPC | `ggml/include/ggml-rpc.h`; `ggml/src/ggml-vulkan/ggml-vulkan-comm.cpp` | These paths are listed; RPC protocol and execution behavior were not supplied. |
| zDNN | `ggml/src/ggml-zdnn/ggml-zdnn.cpp` | Source path listed; contents were not supplied. |
| ZenDNN | `ggml/src/ggml-zendnn/ggml-zendnn.cpp` | Source path listed; contents were not supplied. |
| OpenVINO | `ggml/src/ggml-openvino/openvino/op_table.cpp` | Source path listed; contents were not supplied. |
| ExecuTorch | `ggml/src/ggml-et/ggml-et.cpp`; `ggml/src/ggml-et/ggml-et-ops.cpp` | Source paths listed; contents were not supplied. |
| VirtGPU | No path included | No implementation path or contents were supplied. |
| BLAS | No path included | No implementation path or contents were supplied. |

The file inventory also lists WebGPU shader files such as `ggml/src/ggml-webgpu/wgsl-shaders/pad.wgsl` and `ggml/src/ggml-webgpu/wgsl-shaders/count_equal.wgsl`; their shader contents were not supplied. [ggml/src/ggml-webgpu/wgsl-shaders/pad.wgsl:1-1](), [ggml/src/ggml-webgpu/wgsl-shaders/count_equal.wgsl:1-1]()

Sources: [ggml/src/ggml-cuda/vendors/hip.h:1-1](), [ggml/src/ggml-cann/aclnn_ops.cpp:1-1](), [ggml/src/ggml-opencl/CMakeLists.txt:1-1](), [ggml/src/ggml-opencl/kernels/softmax_4_f16.cl:1-1](), [ggml/src/ggml-opencl/kernels/flash_attn_pv_direct.cl:1-1](), [ggml/src/ggml-opencl/kernels/mul_mm_f16_f32_kq_p8.cl:1-1](), [ggml/src/ggml-opencl/kernels/mul_mm_q8_f32_kqv.cl:1-1](), [ggml/src/ggml-opencl/kernels/flash_attn_pre_f16.cl:1-1](), [ggml/include/ggml-rpc.h:1-1](), [ggml/src/ggml-vulkan/ggml-vulkan-comm.cpp:1-1](), [ggml/src/ggml-zdnn/ggml-zdnn.cpp:1-1](), [ggml/src/ggml-zendnn/ggml-zendnn.cpp:1-1](), [ggml/src/ggml-openvino/openvino/op_table.cpp:1-1](), [ggml/src/ggml-et/ggml-et.cpp:1-1](), [ggml/src/ggml-et/ggml-et-ops.cpp:1-1](), [ggml/src/ggml-webgpu/wgsl-shaders/pad.wgsl:1-1](), [ggml/src/ggml-webgpu/wgsl-shaders/count_equal.wgsl:1-1]()

---

# Page: Backend Testing and Validation

# Backend Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ops/BLAS.csv](docs/ops/BLAS.csv)
- [docs/ops/CANN.csv](docs/ops/CANN.csv)
- [docs/ops/CPU.csv](docs/ops/CPU.csv)
- [docs/ops/CUDA.csv](docs/ops/CUDA.csv)
- [docs/ops/ET.csv](docs/ops/ET.csv)
- [docs/ops/Hexagon.csv](docs/ops/Hexagon.csv)
- [docs/ops/Metal.csv](docs/ops/Metal.csv)
- [docs/ops/OpenCL.csv](docs/ops/OpenCL.csv)
- [docs/ops/SYCL.csv](docs/ops/SYCL.csv)
- [docs/ops/ZenDNN.csv](docs/ops/ZenDNN.csv)
- [docs/ops/zDNN.csv](docs/ops/zDNN.csv)
- [ggml/src/ggml-cann/ggml-cann.cpp](ggml/src/ggml-cann/ggml-cann.cpp)
- [ggml/src/ggml-cpu/ops.cpp](ggml/src/ggml-cpu/ops.cpp)
- [ggml/src/ggml-cpu/spacemit/ime.cpp](ggml/src/ggml-cpu/spacemit/ime.cpp)
- [ggml/src/ggml-cuda/ggml-cuda.cu](ggml/src/ggml-cuda/ggml-cuda.cu)
- [ggml/src/ggml-cuda/norm.cu](ggml/src/ggml-cuda/norm.cu)
- [ggml/src/ggml-metal/ggml-metal-device.m](ggml/src/ggml-metal/ggml-metal-device.m)
- [ggml/src/ggml-opencl/ggml-opencl.cpp](ggml/src/ggml-opencl/ggml-opencl.cpp)
- [ggml/src/ggml-openvino/ggml-openvino.cpp](ggml/src/ggml-openvino/ggml-openvino.cpp)
- [ggml/src/ggml-sycl/ggml-sycl.cpp](ggml/src/ggml-sycl/ggml-sycl.cpp)
- [tests/test-backend-ops.cpp](tests/test-backend-ops.cpp)

</details>



## Purpose and Scope

This page describes the GGML backend-operation test framework (`test-backend-ops`), how operation support is recorded in documentation (`docs/ops.md` and `docs/ops/`), performance benchmarking (`llama-bench` and comparison utilities), and cross-backend validation workflows. The page details the implementation of `tests/test-backend-ops.cpp`, helper functions for tensor initialization, and scripts like `scripts/compare-llama-bench.py`. [tests/test-backend-ops.cpp:1-10]()

Sources: `tests/test-backend-ops.cpp:1-10`; `scripts/compare-llama-bench.py:1-126`

---

## Test Framework Architecture

The test framework is implemented in `tests/test-backend-ops.cpp`. Its file-level description divides the test program into general setup, operation test definitions, and test selection. It identifies three modes of use: forward-pass consistency checks, optional backward-pass gradient checks against finite differences, and performance measurement. [tests/test-backend-ops.cpp:1-10]()

Sources: `tests/test-backend-ops.cpp:1-10`

### Section 1: General Setup

The setup includes tensor-initialization helpers. `init_tensor_uniform` returns immediately for empty tensors, creates random floating-point data, and writes values to backend tensor storage. For quantized, F16, and BF16 tensors, it quantizes data in blocks before uploading it; where importance matrices are optional, the helper can test with or without one. Other branches handle F32, I32, I8, I16, and I64 tensor storage. [tests/test-backend-ops.cpp:54-148]()

`init_tensor_kq_mask` is described as generating an F16 mask with randomly masked blocks. The visible implementation asserts the tensor type, creates random values, and establishes the block dimensions and number of blocks to modify. [tests/test-backend-ops.cpp:150-178]()

| Helper | Role visible in the supplied implementation |
|---|---|
| `init_tensor_uniform` | Initializes non-empty tensors with random values, quantizing where required and uploading data with `ggml_backend_tensor_set`. [tests/test-backend-ops.cpp:54-148]() |
| `init_tensor_kq_mask` | Constructs an F16 attention mask with randomly selected blocks. [tests/test-backend-ops.cpp:150-178]() |

Sources: `tests/test-backend-ops.cpp:54-148`; `tests/test-backend-ops.cpp:150-178`

### Section 2: Test Case Definitions

Contributors add operation tests by defining a structure derived from `test_case` and registering an instance in the test-selection section. [tests/test-backend-ops.cpp:7-10]()

Sources: `tests/test-backend-ops.cpp:7-10`

### Section 3: Test Selection and Modes

The file description identifies forward consistency testing, optional gradient validation, and performance testing. [tests/test-backend-ops.cpp:1-10]()

| Purpose | Meaning described by the test file |
|---|---|
| Forward correctness | Check that multiple backends computing the same GGML operation produce consistent results. [tests/test-backend-ops.cpp:1-2]() |
| Gradient validation | Optionally compare backpropagation gradients with finite-difference gradients in `grad` mode. [tests/test-backend-ops.cpp:3-4]() |
| Performance | Measure performance in `perf` mode. [tests/test-backend-ops.cpp:5]() |

Sources: `tests/test-backend-ops.cpp:1-10`

---

## Test Execution Flow

The source describes a high-level flow in which test cases supply GGML operations and the framework checks results across backends; gradient checks and performance measurements are optional modes. Tensor input preparation is performed by helpers such as `init_tensor_uniform`. 

Diagram: "TestFrameworkResponsibilities"

```mermaid
flowchart TD
    "tests/test-backend-ops.cpp" --> "General setup"
    "General setup" --> "init_tensor_uniform"
    "General setup" --> "init_tensor_kq_mask"
    "tests/test-backend-ops.cpp" --> "test_case subclasses"
    "test_case subclasses" --> "Forward consistency"
    "test_case subclasses" --> "Optional grad mode"
    "test_case subclasses" --> "Optional perf mode"
    "Forward consistency" --> "Results across backends"
```

Sources: `tests/test-backend-ops.cpp:1-10`; `tests/test-backend-ops.cpp:54-178`

---

## Backend-Specific Validation and Continuous Integration

Backend operation support is represented in `docs/ops.md` as a backend-by-operation table. The documentation directs contributors to run `test-backend-ops support --output csv` for a backend, save the resulting CSV under `docs/ops/`, and regenerate the Markdown table with `scripts/create_ops_docs.py`. [docs/ops.md:1-15]()

Diagram: "SupportTestingPipeline"

```mermaid
flowchart LR
    "test-backend-ops support --output csv" --> "docs/ops/backend.csv"
    "docs/ops/backend.csv" --> "scripts/create_ops_docs.py"
    "scripts/create_ops_docs.py" --> "docs/ops.md"
    "docs/ops.md" --> "Backend by operation support table"
```

Sources: `docs/ops.md:1-15`

### Operation Support CSVs

The CSV format records a backend name, operation name, operation parameters, test mode, support result, error message, and backend registration name. The Markdown table aggregates these results across backends using a standardized support legend. [docs/ops.md:10-19]() [scripts/compare-llama-bench.py:46-57]()

Sources: `docs/ops.md:1-19`; `scripts/compare-llama-bench.py:46-57`

### Vulkan Shader Compilation

Vulkan compute shaders are generated through `vulkan-shaders-gen.cpp`, which includes an `execute_command` helper for launching subprocesses and capturing standard output and standard error. An atomic `compile_failed` flag ensures that shader compilation errors abort the build. [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:34-40] [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:88-193]()

Diagram: "VulkanShaderCompilationFlow"

```mermaid
flowchart TD
    "vulkan-shaders-gen.cpp" --> "execute_command"
    "execute_command" --> "glslc subprocess"
    "glslc subprocess" --> "stdout and stderr capture"
    "glslc subprocess" --> "exit status"
    "exit status or stderr failure" --> "compile_failed"
    "compile_failed" --> "stop build rather than emit broken library"
```

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:34-40`; `ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:88-193`

---

## Benchmarking and Results Analysis

Performance benchmarking in llama.cpp relies heavily on `llama-bench` (`tools/llama-bench/llama-bench.cpp`) and the comparison script `scripts/compare-llama-bench.py`. 

`llama-bench` supports outputting metrics in various formats (`csv`, `json`, `jsonl`, `md`, `sql`) [tools/llama-bench/README.md:23-32](). When using `--output sql`, results can be ingested into SQLite databases and analyzed via `scripts/compare-llama-bench.py` across different commits or backends [scripts/compare-llama-bench.py:105-126]().

The schema for `llama-bench` results tracks parameters such as `build_commit`, `cpu_info`, `gpu_info`, `backends`, `model_filename`, `n_batch`, `n_ubatch`, `flash_attn`, `avg_ts` (tokens per second), and `stddev_ts` [scripts/compare-llama-bench.py:26-34](). Similarly, `test-backend-ops` tracks performance fields like `flops`, `bandwidth_gb_s`, and `memory_kb` in its SQL schema [scripts/compare-llama-bench.py:46-51]().

Diagram: "BenchmarkingDataFlow"

```mermaid
flowchart LR
    "llama-bench" --> "-o sql output"
    "-o sql output" --> "sqlite3 database"
    "test-backend-ops perf" --> "--output sql"
    "--output sql" --> "sqlite3 database"
    "sqlite3 database" --> "scripts/compare-llama-bench.py"
    "scripts/compare-llama-bench.py" --> "Comparison Tables & Reports"
```

Sources: `tools/llama-bench/llama-bench.cpp:1-50`; `tools/llama-bench/README.md:23-32`; `scripts/compare-llama-bench.py:26-57`; `scripts/compare-llama-bench.py:105-126`

---

## Natural-Language Concepts and Code Entities

Diagram: "ValidationEntitiesMapping"

```mermaid
flowchart LR
    subgraph ValidationTask ["Validation Task"]
        direction TB
        A1["Cross-backend correctness"]
        A2["Gradient check"]
        A3["Performance measurement"]
        A4["Operation support inventory"]
        A5["Shader build validation"]
    end
    subgraph CodeEntities ["Code Entities and Scripts"]
        direction TB
        B1["tests/test-backend-ops.cpp"]
        B2["init_tensor_uniform"]
        B3["tools/llama-bench/llama-bench.cpp"]
        B4["scripts/compare-llama-bench.py"]
        B5["docs/ops.md"]
        B6["vulkan-shaders-gen.cpp"]
    end
    A1 --> B1
    A2 --> B1
    A3 --> B3
    A4 --> B5
    A5 --> B6
    B1 --> B2
    B3 --> B4
```

Sources: `tests/test-backend-ops.cpp:1-178`; `tools/llama-bench/llama-bench.cpp:1-50`; `scripts/compare-llama-bench.py:1-126`; `docs/ops.md:1-15`; `ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:34-193`

---

## References

- `tests/test-backend-ops.cpp` — Framework purpose, modes, and tensor initialization helpers. [tests/test-backend-ops.cpp:1-178]()
- `tools/llama-bench/llama-bench.cpp` — Performance benchmarking implementation and device selection. [tools/llama-bench/llama-bench.cpp:1-50]()
- `tools/llama-bench/README.md` — Command-line syntax and usage examples for `llama-bench`. [tools/llama-bench/README.md:1-98]()
- `scripts/compare-llama-bench.py` — Database schema definitions and comparison tool for benchmarks and backend ops. [scripts/compare-llama-bench.py:1-126]()
- `docs/ops.md` — Operation support tables and documentation generation guide. [docs/ops.md:1-19]()
- `ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp` — Vulkan shader compilation and build error handling. [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:34-193]()

Sources: `tests/test-backend-ops.cpp:1-178`; `tools/llama-bench/llama-bench.cpp:1-50`; `tools/llama-bench/README.md:1-98`; `scripts/compare-llama-bench.py:1-126`; `docs/ops.md:1-19`; `ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:34-193`

---

# Page: User Tools and Interfaces

# User Tools and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/arg.cpp](common/arg.cpp)
- [common/common.h](common/common.h)
- [tools/cli/README.md](tools/cli/README.md)
- [tools/completion/README.md](tools/completion/README.md)
- [tools/server/README.md](tools/server/README.md)
- [tools/server/server.cpp](tools/server/server.cpp)

</details>



## Purpose and scope

This page introduces the user-facing interfaces around `llama.cpp`: local command-line programs, the HTTP server and its router role, the Web UI, multimodal and speech-related tools, and built-in tools with Model Context Protocol (MCP) integration. It maps these user-level concepts to selected code entities; the child pages cover each area in detail. The shared `llama_example` enumeration includes CLI, server, multimodal, TTS, and other tool categories, while the server README describes the HTTP APIs, web UI, and tool support at a feature level. [common/common.h:89-118]() [tools/server/README.md:1-20]()

Sources: [common/common.h:89-118](), [tools/server/README.md:1-20]()

## User-facing tool families

| User need | Representative names | Where to go next |
|---|---|---|
| Run inference or utility tasks locally | `llama-cli`, `bench`, `perplexity`, `completion`, `tokenize`, `results`, `fit-params`, `diffusion-cli` | [Command-Line Tools](#6.1) |
| Expose inference over HTTP | `llama-server`, REST APIs, streaming and monitoring | [llama-server HTTP API](#6.2) |
| Serve and manage multiple models | Router role, model instances | [Router Mode and Model Management](#6.3) |
| Interact through a browser | Web UI | [Web UI](#6.4) |
| Process image and audio inputs | `libmtmd`, `mtmd-cli`, `.mmproj` | [Multimodal Support (libmtmd)](#6.5) |
| Generate speech | `llama-tts`, OuteTTS, WavTokenizer | [Text-to-Speech (TTS)](#6.6) |
| Execute tools and MCP integrations | `/tools` API, filesystem/shell tools, MCP server | [Built-in Tools and MCP Integration](#6.7) |

The common example categories identify CLI, server, multimodal, TTS, diffusion, benchmarking, tokenization, and other utilities. The server README describes a REST API and an accompanying Web UI, with compatible chat and embeddings interfaces, function calling, tool use, and multimodal support. [common/common.h:89-118]() [tools/server/README.md:1-20]()

Sources: [common/common.h:89-118](), [tools/server/README.md:1-20]()

## How the interfaces fit together

The tools present different entry points to inference and related workflows. Command-line programs use shared argument definitions; the server exposes HTTP routes and distinguishes a model-serving instance from a router role. Server request handling, model management, and tool integration are implemented in separate components [tools/server/server.cpp:1-8](), while the shared example enumeration identifies multimodal, TTS, and tool execution categories [common/common.h:89-118]().

Diagram: User-facing entry points mapped to code entities
```mermaid
flowchart LR
    CLI["Local command-line tools"]
    EX["LLAMA_EXAMPLE_CLI"]
    ARGS["common_arg_defs"]
    CLI --> EX
    CLI --> ARGS

    HTTP["HTTP inference service"]
    SERVER["llama_server"]
    ROUTES["server_register_routes"]
    HTTP --> SERVER
    SERVER --> ROUTES

    ROUTER["Multi-model router"]
    ROLE["SERVER_ROLE_ROUTER"]
    MODELS["server_models"]
    ROUTER --> ROLE
    ROUTER --> MODELS

    MEDIA["Multimodal and speech tools"]
    MTMD["LLAMA_EXAMPLE_MTMD"]
    TTS["LLAMA_EXAMPLE_TTS"]
    MEDIA --> MTMD
    MEDIA --> TTS

    TOOLS["Built-in tools and MCP"]
    STOOLS["server_tools"]
    TOOLS --> STOOLS
```

Sources: [common/common.h:89-118](), [common/arg.cpp:77-84](), [tools/server/server.cpp:1-8](), [tools/server/server.cpp:40-50,103-112,169-171](), [tools/server/server-models.cpp:1-13]()

## 6.1. Command-Line Tools

The command-line tool family includes interactive inference and utility tasks such as benchmarking, perplexity evaluation, completion, tokenization, results handling, parameter fitting, and diffusion. The common example categories include CLI, benchmark, perplexity, tokenization, results, fit-params, and diffusion. [common/common.h:89-118]()

For details, see [Command-Line Tools](#6.1).

Sources: [common/common.h:89-118]()

## 6.2. llama-server HTTP API

`llama-server` provides an HTTP interface to inference. Its README describes OpenAI-compatible chat, responses, and embeddings routes, Anthropic Messages compatibility, reranking, multimodal API support, monitoring, function calling, and a Web UI. The server source registers routes through `server_register_routes`; request exceptions are wrapped into HTTP error responses. [tools/server/README.md:1-20]() [tools/server/server.cpp:59-97,169-171]()

For details, see [llama-server HTTP API](#6.2).

Sources: [tools/server/README.md:1-20](), [tools/server/server.cpp:59-97,169-171]()

## 6.3. Router Mode and Model Management

The server identifies its role from whether a model is configured: a server without a model is treated as a router, while a configured model yields an instance role. Model-management code includes a `server_monitor` that watches child processes and processes watch, stop, and quit commands. [tools/server/server.cpp:103-112]() [tools/server/server-models.cpp:40-84,112-143]()

For details, see [Router Mode and Model Management](#6.3).

Sources: [tools/server/server.cpp:103-112](), [tools/server/server-models.cpp:40-84,112-143]()

## 6.4. Web UI

The server README identifies an easy-to-use Web UI as part of the server offering. This page treats the browser interface as a user-facing layer alongside the HTTP API; implementation and build details belong in the child page. [tools/server/README.md:3-5,7-20]()

For details, see [Web UI](#6.4).

Sources: [tools/server/README.md:3-5,7-20]()

## 6.5. Multimodal Support (libmtmd)

Multimodal inference is represented in the shared tool categories by `LLAMA_EXAMPLE_MTMD`; the server README also lists multimodal support, including OpenAI-compatible API support. The associated child page covers `libmtmd`, image and audio inference, CLIP, projection files, and the command-line tool. [common/common.h:89-118]() [tools/server/README.md:7-20]()

For details, see [Multimodal Support (libmtmd)](#6.5).

Sources: [common/common.h:89-118](), [tools/server/README.md:7-20]()

## 6.6. Text-to-Speech (TTS)

TTS has its own shared example category, `LLAMA_EXAMPLE_TTS`. The child page covers the speech tools and audio decoding pipeline. [common/common.h:89-118]()

For details, see [Text-to-Speech (TTS)](#6.6).

Sources: [common/common.h:89-118]()

## 6.7. Built-in Tools and MCP Integration

The server provides built-in tool capabilities and Model Context Protocol (MCP) server integration, managed via components like `server-tools.h` included in the server module [tools/server/server.cpp:1-8](). This layer handles execution isolation (local, container, or SSH) and standard filesystem or shell operations exposed through the `/tools` API.

For details, see [Built-in Tools and MCP Integration](#6.7).

Sources: [tools/server/server.cpp:1-8]()

## Natural-language concepts mapped to code entities

This view connects user-facing names with identifiers that are useful when navigating the code. The common example enum names tool categories; the server uses `llama_server`, `SERVER_ROLE_ROUTER`, `server_models`, and `server-tools.h` for server, model-management, and tool-integration concerns. [common/common.h:89-118]() [tools/server/server.cpp:1-8]() [tools/server/server.cpp:40-50,103-112]() [tools/server/server-models.cpp:40-52]()

Diagram: User terminology to implementation identifiers
```mermaid
flowchart LR
    USERCLI["Run a local tool"]
    EXCLI["LLAMA_EXAMPLE_CLI"]
    ARGS["common_arg_defs"]
    USERCLI --> EXCLI
    USERCLI --> ARGS

    USERHTTP["Serve requests over HTTP"]
    ENTRY["llama_server"]
    REGISTER["server_register_routes"]
    USERHTTP --> ENTRY
    ENTRY --> REGISTER

    USERMODELS["Manage multiple model processes"]
    ROUTER["SERVER_ROLE_ROUTER"]
    MONITOR["server_monitor"]
    USERMODELS --> ROUTER
    USERMODELS --> MONITOR

    USERMEDIA["Use multimodal and speech tools"]
    MTMD["LLAMA_EXAMPLE_MTMD"]
    TTS["LLAMA_EXAMPLE_TTS"]
    USERMEDIA --> MTMD
    USERMEDIA --> TTS

    USERTOOLS["Execute tools and MCP integration"]
    STOOLS["server_tools"]
    USERTOOLS --> STOOLS
```

Sources: [common/common.h:89-118](), [common/arg.cpp:77-84](), [tools/server/server.cpp:1-8](), [tools/server/server.cpp:40-50,103-112,169-171](), [tools/server/server-models.cpp:40-52]()

## Summary

The user-facing tools provide several complementary entry points: local command-line programs, an HTTP API, router-based model serving, a browser UI, multimodal and speech tools, and built-in tools with MCP server integration. Shared example categories and server components provide code navigation points; the child pages describe each interface in detail. [common/common.h:89-118]() [tools/server/README.md:1-20]() [tools/server/server.cpp:1-8]() [tools/server/server.cpp:103-112]()

Sources: [common/common.h:89-118](), [tools/server/README.md:1-20](), [tools/server/server.cpp:1-8](), [tools/server/server.cpp:103-112]()

---

# Page: Command-Line Tools

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/arg.cpp](common/arg.cpp)
- [common/common.h](common/common.h)
- [tools/cli/README.md](tools/cli/README.md)
- [tools/completion/README.md](tools/completion/README.md)
- [tools/fit-params/fit-params.cpp](tools/fit-params/fit-params.cpp)
- [tools/llama-bench/llama-bench.cpp](tools/llama-bench/llama-bench.cpp)
- [tools/server/README.md](tools/server/README.md)
- [tools/server/server.cpp](tools/server/server.cpp)

</details>



## Purpose and Scope

This document provides a comprehensive technical reference for the command-line interface (CLI) tools included in the `llama.cpp` ecosystem. These binaries serve diverse roles ranging from interactive text generation and conversation (`llama-cli`, `llama-completion`, `llama-run`), high-throughput performance benchmarking (`llama-bench`), result comparison (`llama-results`), model evaluation (`llama-perplexity`), context/parameter fitting (`llama-fit-params`), tokenization (`llama-tokenize`), diffusion model inference (`llama-diffusion-cli`), to model tuning (`llama-tuning`). All tools share a common core infrastructure for argument parsing (`common/arg.cpp`), thread management, hardware device discovery, and structured logging (`common/log.cpp`).

Sources: [common/common.h:89-118](), [common/arg.cpp:1-60](), [tools/llama-bench/llama-bench.cpp:1-211]()

---

## Overview of User-Facing Tools

The `llama.cpp` project provides a suite of command-line tools that link directly against `libllama` and leverage shared initialization procedures.

| Executable Name | Primary Purpose | Key Source References |
|---|---|---|
| `llama-cli` | Legacy interactive CLI for prompt-based inference & chat | [tools/cli/cli.cpp:1-50]() |
| `llama-completion` | Advanced text/chat completion utility with Jinja support | [tools/completion/README.md:1-50]() |
| `llama-run` | Simplified single-command execution wrapper | [common/common.h:89-118]() |
| `llama-bench` | Throughput and latency benchmarking across backends | [tools/llama-bench/llama-bench.cpp:1-211]() |
| `llama-perplexity` | Evaluation of model perplexity and KL divergence | [common/common.h:89-118]() |
| `llama-fit-params` | Automated fitting of `-c`, `-ngl`, and `-ts` to device RAM | [tools/fit-params/fit-params.cpp:18-77]() |
| `llama-tokenize` | Vocabulary tokenization and text analysis utility | [common/common.h:89-118]() |
| `llama-results` | Result parsing and post-processing utility | [common/common.h:89-118]() |
| `llama-diffusion-cli` | Diffusion model inference and conditioning wrapper | [common/common.h:89-118]() |
| `llama-tuning` | Model fine-tuning and tuning utility | [common/common.h:89-118]() |
| `compare-llama-bench.py`| SQL/JSON database comparison script for `llama-bench` | [scripts/compare-llama-bench.py:1-147]() |

Sources: [common/common.h:89-118](), [tools/fit-params/fit-params.cpp:18-77](), [scripts/compare-llama-bench.py:1-147]()

---

## CLI Infrastructure and Parameter Parsing

Command-line utilities rely on a unified parameter-parsing architecture defined across common headers. Arguments are mapped into `common_params` structs and parsed via helper routines located in `common/arg.cpp`. They share common initialization steps which include backend device setup (`llama_backend_init()`), NUMA configuration (`llama_numa_init()`), and logging (`common_log_main()`).

Title: "CLI Infrastructure Data Flow"
```mermaid
graph TD
    UserShellInput["User Shell Input (argc/argv)"] --> ArgParse["common_params_parse() (common/arg.cpp)"]
    ArgParse --> Params["struct common_params (common/common.h)"]
    Params --> InitFromParams["common_init_from_params() (common/common.cpp)"]
    InitFromParams --> BackendInit["llama_backend_init() (src/llama.cpp)"]
    BackendInit --> RegDevs["ggml_backend_load_all() (src/llama.cpp)"]
    Params --> LogSys["common_log_main() (common/log.cpp)"]
```
Sources: [common/arg.cpp:1-220](), [common/common.cpp:78-147](), [common/log.cpp:170-241]()

### Argument Processing and Environment Fallbacks

- Flags can be specified multiple times or with comma-separated values to produce testing permutations [tools/llama-bench/README.md:81-84]().
- Environment variables (`HF_TOKEN`, `LLAMA_ARG_*`) provide fallback support for sensitive or default parameters [tools/llama-bench/README.md:49-50]().
- The logging system uses a background worker thread and a lock-free queue to minimize overhead during models' inference or benchmarking (`common_log_add()`, `common_log_flush()`) [tools/fit-params/fit-params.cpp:43-44]().

Sources: [common/arg.cpp:86-220](), [common/log.cpp:170-241](), [tools/fit-params/fit-params.cpp:43-44]()

---

## Interactive Generation: `llama-cli`, `llama-completion`, and `llama-run`

### `llama-cli` and `llama-run`

- Legacy and streamlined interactive CLI tools for prompt-based inference and chat [tools/cli/README.md:1-66]().
- Implements argument parsing via `common_params_parse()` and sets up global states (`llama_backend_init()`, `llama_numa_init()`) [tools/fit-params/fit-params.cpp:21-28]().
- Manages POSIX or Windows signal handlers to gracefully handle interrupts and user session cleanup [tools/server/server.cpp:32-41]().
- `llama-run` provides an abbreviated wrapper for quick single-command execution.

Sources: [tools/cli/README.md:1-66](), [tools/server/server.cpp:32-41](), [tools/fit-params/fit-params.cpp:21-28]()

### `llama-completion`

- Advanced text/chat completion utility supporting Jinja chat templates, system prompts, and single-turn or multi-turn conversational modes [tools/completion/README.md:1-50]().
- Automatically configures conversation flags when chat templates are detected [tools/completion/README.md:33-44]().
- Manages thread-safe console formatting and interrupt signal handling to flush output metrics on exit [tools/completion/README.md:51-84]().

Sources: [tools/completion/README.md:1-128]()

---

## Benchmarking Infrastructure: `llama-bench`, `compare-llama-bench.py`, and `llama-results`

### `llama-bench`

- High-precision benchmarking tool measuring latency and throughput for prompt processing (PP) and token generation (TG) modes across varied batch sizes, device configurations, and threading models [tools/llama-bench/llama-bench.cpp:40-196]().
- Utilizes high-resolution timer functions (`get_time_ns()`) for nanosecond-level precision [tools/llama-bench/llama-bench.cpp:40-43]().
- Supports multi-device offloading and explicit remote RPC server registration via `parse_devices_arg()` and `register_rpc_server_list()` [tools/llama-bench/llama-bench.cpp:144-196]().

### `compare-llama-bench.py` and `llama-results`

- Python and native utilities for processing, analyzing, and visualizing benchmark outputs from `llama-bench` [scripts/compare-llama-bench.py:1-147]().
- `compare-llama-bench.py` queries git commit metadata via GitPython and builds regression/improvement tables from JSONL/SQL logs [scripts/compare-llama-bench.py:15-126]().
- `llama-results` provides native post-processing of test run results.

Title: "Benchmarking and Comparison Data Flow"
```mermaid
graph TD
    BenchBin["llama-bench (tools/llama-bench/llama-bench.cpp)"] --> Timings["High Resolution Timing (get_time_ns)"]
    Timings --> SQLiteDB["SQLite DB (llama-bench.sqlite)"]
    SQLiteDB --> CompareScript["compare-llama-bench.py (scripts/compare-llama-bench.py)"]
    CompareScript --> OutputTable["Performance Comparison Table Output"]
```
Sources: [tools/llama-bench/llama-bench.cpp:40-196](), [scripts/compare-llama-bench.py:1-147]()

---

## Evaluation, Fitting, and Specialized Tools

### `llama-perplexity`

- Evaluates model perplexity and KL divergence over given token corpora [common/common.h:89-118]().
- Computes log-softmax and cross-entropy metrics utilizing batched evaluations from `llama_context` [tools/perplexity/perplexity.cpp:1-172]().

### `llama-fit-params`

- Automates calculation and fitting of command-line inference parameters (`-c`, `-ngl`, `-ts`) to hardware constraints [tools/fit-params/fit-params.cpp:18-77]().
- Loads models with `no_alloc=true` to profile memory usage per device tier via `common_fit_params()` in `common/fit.cpp` [tools/fit-params/fit-params.cpp:34-37]().

Title: "Parameter Fitting Pipeline"
```mermaid
graph TD
    FitCLI["llama-fit-params (tools/fit-params/fit-params.cpp)"] --> FitCore["common_fit_params() (common/fit.cpp)"]
    FitCore --> DryRun["llama_model_load_from_file(no_alloc) (common/fit.cpp)"]
    DryRun --> MemData["llama_get_memory_breakdown() (common/fit.cpp)"]
    MemData --> FittedParams["Calculated n_ctx, n_gpu_layers, tensor_split"]
    FittedParams --> Stdout["Print CLI Parameters"]
```
Sources: [tools/fit-params/fit-params.cpp:18-77](), [common/fit.cpp:30-154]()

### `llama-tokenize`, `llama-diffusion-cli`, and `llama-tuning`

- `llama-tokenize`: Translates raw text inputs into vocabulary token ID arrays and vice versa [common/common.h:89-118]().
- `llama-diffusion-cli`: Interface utility for running diffusion-based LLM architectures [common/common.h:89-118]().
- `llama-tuning`: Command-line interface for adjusting model weights and fine-tuning parameters [common/common.h:89-118]().

Sources: [common/common.h:89-118]()

---

## Summary Diagram: Natural Language Tool Names Mapped to Code Entity Space

Title: "Natural Language Space to Code Entity Space Mapping"
```mermaid
graph TD
    subgraph Natural_Language_Tools
        CLI["llama-cli"]
        Completion["llama-completion"]
        Run["llama-run"]
        Bench["llama-bench"]
        Perplexity["llama-perplexity"]
        FitParams["llama-fit-params"]
        Tokenize["llama-tokenize"]
        Results["llama-results"]
        Diffusion["llama-diffusion-cli"]
        Tuning["llama-tuning"]
        Compare["compare-llama-bench.py"]
    end

    subgraph Code_Entities
        ArgCPP["common/arg.cpp"]
        LogCPP["common/log.cpp"]
        CLI_CPP["tools/cli/cli.cpp"]
        Bench_CPP["tools/llama-bench/llama-bench.cpp"]
        Fit_CPP["tools/fit-params/fit-params.cpp"]
        CommonFitCPP["common/fit.cpp"]
        ComparePY["scripts/compare-llama-bench.py"]
        LibLlamaH["include/llama.h"]
    end

    CLI -->|Entry point calls| CLI_CPP
    CLI -->|Parameter parsing| ArgCPP
    CLI -->|Logging| LogCPP

    Completion --> ArgCPP
    Run --> ArgCPP

    Bench --> Bench_CPP
    Bench --> ArgCPP

    Perplexity --> ArgCPP
    FitParams --> Fit_CPP
    Fit_CPP --> CommonFitCPP
    Tokenize --> ArgCPP
    Results --> ArgCPP
    Diffusion --> ArgCPP
    Tuning --> ArgCPP

    Compare --> ComparePY

    CLI_CPP --> LibLlamaH
    Bench_CPP --> LibLlamaH
    Fit_CPP --> LibLlamaH
```
Sources: [tools/cli/cli.cpp:1-50](), [tools/llama-bench/llama-bench.cpp:1-211](), [tools/fit-params/fit-params.cpp:18-77](), [common/fit.cpp:30-154](), [scripts/compare-llama-bench.py:1-147](), [common/arg.cpp:1-60]()

---

## References

- `tools/cli/cli.cpp:1-50` — Legacy CLI entrypoint and interaction management
- `tools/completion/README.md:1-128` — Advanced completion lifecycle and chat template integration
- `tools/llama-bench/llama-bench.cpp:40-196` — Benchmark timing, device parsing, and output formatting
- `scripts/compare-llama-bench.py:1-147` — Benchmark results comparison and tabulation script
- `common/fit.cpp:30-154` — Memory breakdown and fitting heuristics for device memory
- `tools/fit-params/fit-params.cpp:18-78` — CLI wrapper invoking memory fitting and printing results
- `common/arg.cpp:1-220` — Argument parsing utility functions and parameter population
- `common/log.cpp:170-241` — Async logging subsystem and worker thread management

Sources: as above.

---

# Page: llama-server HTTP API

# llama-server HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/arg.cpp](common/arg.cpp)
- [common/common.h](common/common.h)
- [tools/cli/README.md](tools/cli/README.md)
- [tools/completion/README.md](tools/completion/README.md)
- [tools/server/README.md](tools/server/README.md)
- [tools/server/server-context.cpp](tools/server/server-context.cpp)
- [tools/server/server-http.cpp](tools/server/server-http.cpp)
- [tools/server/server-queue.cpp](tools/server/server-queue.cpp)
- [tools/server/server-queue.h](tools/server/server-queue.h)
- [tools/server/server.cpp](tools/server/server.cpp)
- [tools/server/tests/unit/test_router.py](tools/server/tests/unit/test_router.py)
- [tools/server/tests/unit/test_security.py](tools/server/tests/unit/test_security.py)
- [tools/server/tests/unit/test_stream.py](tools/server/tests/unit/test_stream.py)
- [tools/server/tests/unit/test_vision_api.py](tools/server/tests/unit/test_vision_api.py)
- [tools/server/tests/utils.py](tools/server/tests/utils.py)

</details>



## Purpose and Scope

`llama-server` exposes high-performance REST APIs for model inference and a built-in web UI for interacting with `llama.cpp`. Its documented capabilities include OpenAI-compatible chat completions, text completions, and embeddings; Anthropic-compatible messages; reranking; multimodal requests; streaming via Server-Sent Events (SSE); parallel decoding with continuous batching; task queueing; security/CORS controls; and monitoring endpoints [tools/server/README.md:1-20](). This page details the HTTP layer implementation, route management, request-to-inference execution flow, slot scheduling, and the testing framework.

Sources: [tools/server/README.md:1-20]()

---

## API Architecture and Request Flow

The server architecture connects HTTP listeners powered by `cpp-httplib` with core task queues (`server_queue`) and inference worker loops (`server_context`) [tools/server/server-http.cpp:23-40] [tools/server/server-queue.h:15-50] [tools/server/server-context.cpp:138-180](). The entry point initializes routes via `server_register_routes` and wraps handler functions with `ex_wrapper` to ensure robust exception handling and uniform JSON error formatting [tools/server/server.cpp:64-100] [tools/server/server.cpp:172-173]().

### HTTP Layer (`server_http_context`)

The underlying HTTP server is implemented using `httplib::Server` wrapped inside `server_http_context::Impl`, utilizing a shared `httplib::ThreadPool` via `server_http_task_queue` [tools/server/server-http.cpp:23-40](). 

Incoming requests are logged via `log_server_request`, which filters routine health checks, model lists, and property queries to prevent log spam [tools/server/server-http.cpp:57-75]().

Sources: [tools/server/server-http.cpp:23-75]()

### Middleware, CORS, and Security Guard

Security controls include API key validation, DNS rebinding guards, and Cross-Origin Resource Sharing (CORS) enforcement:
- **`request_host_is_allowed`**: Validates the `Host` header against loopback (`localhost`, `0.0.0.0`, `::1`) or explicitly allowed CORS origins to mitigate DNS rebinding attacks [tools/server/server-http.cpp:109-130]().
- **`request_origin_is_allowed`**: Enforces strict origin checking when CORS is configured (supporting wildcard `*`, strict `localhost`, or explicit origin lists), and blocks unauthorized cross-site simple requests (`text/plain` POST or browser navigation without proper headers) [tools/server/server-http.cpp:134-168]().

Sources: [tools/server/server-http.cpp:109-168]()

### Exception Wrapper (`ex_wrapper`)

All route handlers are wrapped with `ex_wrapper`. This function catches `std::invalid_argument` and `common_json_error` (returning HTTP 400 Bad Request) and general exceptions (returning HTTP 500 Internal Server Error), formatting errors through `format_error_response` [tools/server/server.cpp:64-100]().

**Diagram: HTTP route registration and exception-wrapper flow**

```mermaid
flowchart "RouteFlow"
    Client["HTTP client"] --> ServerHttp["server_http_context"]
    ServerHttp --> RegRoutes["server_register_routes"]
    RegRoutes --> Handler["Endpoint Handler"]
    Handler --> ExWrapper["ex_wrapper"]
    ExWrapper -->|"Success"| HttpResponse["server_http_res"]
    ExWrapper -->|"std::exception / JSON Error"| ErrFormat["format_error_response"]
    ErrFormat --> HttpErrorResponse["HTTP Error (400/500)"]
```

Sources: [tools/server/server.cpp:64-100] [tools/server/server.cpp:172-173] [tools/server/server-http.cpp:23-40]()

### Internal Code Entity Flow

When an inference request is dispatched, it transitions through slot states and is compiled into a `server_batch` structure containing a `common_batch` view [tools/server/server-context.cpp:138-180]().

**Diagram: Mapping API concepts to code entities**

```mermaid
flowchart "CodeEntityMap"
    APIReq["API Request (/chat/completions)"] --> SrvContext["server_context"]
    SrvContext --> Sched["server_queue"]
    Sched --> Slot["server_slot"]
    Slot --> SlotState["slot_state"]
    Slot --> SrvBatch["server_batch"]
    SrvBatch --> CommonBatch["common_batch"]
    Slot --> SlotStats["server_slot_stats"]
    SlotStats --> StatsJSON["server_slot_stats::to_json"]
```

Sources: [tools/server/server-context.cpp:138-180] [tools/server/server-common.cpp:138-162] [tools/server/server-queue.h:15-50]()

---

## API Endpoints Reference

| API Endpoint / Family | Compatibility / Purpose | C++ Implementation / Source |
|---|---|---|
| `POST /chat/completions` | OpenAI-compatible chat completions, streaming, tool use, and vision | [tools/server/README.md:7-10](), [tools/server/tests/unit/test_vision_api.py:81-103]() |
| `POST /completions` | OpenAI-compatible text completions | [tools/server/README.md:7-10](), [tools/server/tests/unit/test_vision_api.py:134-151]() |
| `POST /embeddings` | OpenAI-compatible text and multimodal embeddings | [tools/server/README.md:7-10](), [tools/server/tests/unit/test_vision_api.py:163-171]() |
| `POST /messages` | Anthropic-compatible messages API | [tools/server/README.md:9-10]() |
| `POST /rerank` | Reranking endpoint | [tools/server/README.md:11]() |
| `GET /health`, `/v1/health` | Health check endpoint | [tools/server/server-http.cpp:59-60](), [tools/server/tests/unit/test_security.py:18-25]() |
| `GET /props` | Server properties and configuration info | [tools/server/tests/unit/test_router.py:14-25]() |
| `GET /models`, `/v1/models` | Model discovery and instance status | [tools/server/tests/unit/test_router.py:67-82]() |
| `POST /models/load`, `/unload` | Dynamic model loading/unloading (router mode) | [tools/server/tests/unit/test_router.py:97-120]() |
| `POST /tokenize` | Tokenization utility | [tools/server/tests/unit/test_security.py:167-168]() |

Sources: [tools/server/README.md:7-16] [tools/server/tests/unit/test_router.py:14-120] [tools/server/tests/unit/test_security.py:18-25] [tools/server/tests/unit/test_vision_api.py:81-171]()

---

## Streaming and Server-Sent Events (SSE)

The server supports real-time streaming via Server-Sent Events (SSE) for chat and text completions. During streaming, tokens are emitted incrementally as `data: {...}\n\n` chunks, concluding with a `[DONE]` marker or finish reason (`stop`, `length`) [tools/server/README.md:7-10] [tools/server/tests/unit/test_router.py:34-65]().

Sources: [tools/server/README.md:7-10] [tools/server/tests/unit/test_router.py:34-65]()

---

## Task Lifecycle, Queueing, and Scheduling (`server_queue`)

### Task Submission and Queueing (`server_queue`)

The `server_queue` structure manages asynchronous tasks (completions, embeddings, cancellations, metrics) across worker threads [tools/server/server-queue.h:15-50](). Tasks can be posted to the front or back of the queue via `server_queue::post`, or deferred until a slot becomes available via `server_queue::defer` [tools/server/server-queue.cpp:28-82]().

Sources: [tools/server/server-queue.h:15-50] [tools/server/server-queue.cpp:28-82]()

### Server Slots and State Machine (`slot_state`)

Each inference execution slot tracks its lifecycle via `slot_state` [tools/server/server-context.cpp:138-147]().

| State | Description |
|---|---|
| `SLOT_STATE_IDLE` | Slot is available for new tasks. |
| `SLOT_STATE_WAIT_OTHER` | Task assigned, waiting for a parent slot to complete prompt processing. |
| `SLOT_STATE_STARTED` | Task assigned and preparing to process the prompt. |
| `SLOT_STATE_PROCESSING_PROMPT` | Prompt token batching and evaluation in progress. |
| `SLOT_STATE_DONE_PROMPT` | Prompt processing finished; transitioning to generation. |
| `SLOT_STATE_GENERATING` | Auto-regressive token generation and sampling loop active. |

Sources: [tools/server/server-context.cpp:138-147]()

**Diagram: Slot state transitions**

```mermaid
stateDiagram-v2
    [*] --> SLOT_STATE_IDLE
    SLOT_STATE_IDLE --> SLOT_STATE_STARTED : "assign task"
    SLOT_STATE_STARTED --> SLOT_STATE_WAIT_OTHER : "wait parent"
    SLOT_STATE_STARTED --> SLOT_STATE_PROCESSING_PROMPT : "start prompt"
    SLOT_STATE_WAIT_OTHER --> SLOT_STATE_PROCESSING_PROMPT : "parent done"
    SLOT_STATE_PROCESSING_PROMPT --> SLOT_STATE_DONE_PROMPT : "prompt tokens evaluated"
    SLOT_STATE_DONE_PROMPT --> SLOT_STATE_GENERATING : "begin generation"
    SLOT_STATE_GENERATING --> SLOT_STATE_IDLE : "generation finished / EOS"
```

Sources: [tools/server/server-context.cpp:138-147]()

### Worker Loop and Yielding

`server_queue::start_loop` runs the main task dispatch loop [tools/server/server-queue.h:100](). When background tasks (such as metrics collection or auxiliary requests) require execution while heavy prompt/decode work is running, `server_queue::yield_to_queue` permits processing unhandled tasks on a worker thread without stalling the primary inference pipeline [tools/server/server-queue.h:109-110]().

Sources: [tools/server/server-queue.h:100-110] [tools/server/server-queue.cpp:143-193]()

---

## Embeddings, Reranking, and Multimodal Support

- **Embeddings:** Supported via OpenAI-compatible endpoints. When embedding or pooling mode is active, `server_output_limits` clamps output sizes to `n_batch` to ensure single-ubatch processing requirements are met [tools/server/README.md:7-10] [tools/server/server-context.cpp:57-60]().
- **Reranking:** Endpoint available for scoring document relevance against queries [tools/server/README.md:11]().
- **Multimodal Support:** Integrated via `libmtmd` and multimodal projectors (`mmproj`). Image and audio inputs (supplied via URL or base64 data URIs) are processed into multimodal embeddings before entering the batch pipeline [tools/server/README.md:14] [tools/server/tests/unit/test_vision_api.py:8-32] [tools/server/server-context.cpp:48-55]().

Sources: [tools/server/README.md:7-14] [tools/server/server-context.cpp:47-68] [tools/server/tests/unit/test_vision_api.py:8-32]()

---

## Monitoring and Metrics

The server provides monitoring endpoints alongside internal statistics tracking (`server_slot_stats::to_json`), which reports prompt token counts, generation durations, token throughput, cache hit/miss rates, and draft-token performance statistics [tools/server/README.md:14-16] [tools/server/server-common.cpp:138-162]().

Sources: [tools/server/README.md:14-16] [tools/server/server-common.cpp:138-162]()

---

## Tests and Test Harness (`tools/server/tests/`)

Server integration and unit tests are implemented in Python under `tools/server/tests/` using `pytest` [tools/server/tests/unit/test_router.py:3-12] [tools/server/tests/unit/test_security.py:1-15]().
- **`ServerProcess` & `ServerPreset`**: The test harness (`tools/server/tests/utils.py`) controls server lifecycle, command-line arguments, environment setup (`LLAMA_SERVER_DEBUG_FAKE_TIMING`), and HTTP client requests [tools/server/tests/utils.py:53-199]().
- **Test Modules**:
  - `test_router.py`: Validates router mode, model autoloading, `/models/load` and `/unload`, dynamic LRU model eviction (`models_max`), and request queueing [tools/server/tests/unit/test_router.py:14-205]().
  - `test_security.py`: Tests API key authentication (`Bearer` tokens and `X-Api-Key`), public vs. protected endpoints, static asset accessibility, and CORS policy enforcement [tools/server/tests/unit/test_security.py:9-169]().
  - `test_vision_api.py`: Validates multimodal chat completions, token counting, base64/URL image processing, and vision embeddings [tools/server/tests/unit/test_vision_api.py:8-171]().

Sources: [tools/server/tests/utils.py:53-199] [tools/server/tests/unit/test_router.py:14-205] [tools/server/tests/unit/test_security.py:9-169] [tools/server/tests/unit/test_vision_api.py:8-171]()

---

# Page: Router Mode and Model Management

# Router Mode and Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/download.cpp](common/download.cpp)
- [common/download.h](common/download.h)
- [common/http.h](common/http.h)
- [tools/server/server-common.cpp](tools/server/server-common.cpp)
- [tools/server/server-common.h](tools/server/server-common.h)
- [tools/server/server-cors-proxy.h](tools/server/server-cors-proxy.h)
- [tools/server/server-http.cpp](tools/server/server-http.cpp)
- [tools/server/server-models.cpp](tools/server/server-models.cpp)
- [tools/server/server-models.h](tools/server/server-models.h)
- [tools/server/tests/unit/test_proxy.py](tools/server/tests/unit/test_proxy.py)
- [tools/server/tests/unit/test_router.py](tools/server/tests/unit/test_router.py)
- [tools/server/tests/unit/test_security.py](tools/server/tests/unit/test_security.py)
- [tools/server/tests/unit/test_vision_api.py](tools/server/tests/unit/test_vision_api.py)
- [tools/server/tests/utils.py](tools/server/tests/utils.py)

</details>



## Purpose and Scope

This page documents the router mode and multi-model management architecture of `llama-server`. It covers operational detection (`server_role_detect`), child-process lifecycle supervision (`server_monitor`, `server_subproc`), model lifecycle states (`server_model_status`), least-recently-used (LRU) model eviction and scheduling, model downloads, and the CORS proxy layer.

Sources: `tools/server/server-models.h`, `tools/server/server-models.cpp`, `tools/server/server-http.cpp`, `common/download.h`, `tools/server/tests/utils.py`

---

## 1. Router Mode Initialization and Operational Detection

`llama-server` operates either as a single model instance or as a multi-model router depending on configuration parameters. Operational detection is performed by `server_role_detect`, which assigns `SERVER_ROLE_ROUTER` when no direct model paths or repository arguments (`params.model.path`, `params.model.hf_repo`, `params.model.docker_repo`) are provided [tools/server/server.cpp:103-112]().

When operating as a router, the server manages multiple child instances, dynamically loading or unloading models based on incoming client requests and resource constraints.

### Role Detection and Initialization

```mermaid
flowchart TD
    Start["Start: server_role_detect(params, role)"] --> CheckRole["role.is_managed_by_router()"]
    CheckRole -->|"Yes"| ReturnManaged["Return role.get_role()"]
    CheckRole -->|"No"| CheckPath["Check params.model.path"]
    CheckPath --> CheckHf["Check params.model.hf_repo"]
    CheckHf --> CheckDocker["Check params.model.docker_repo"]
    CheckDocker --> AnyModel{"Any model input nonempty?"}
    AnyModel -->|"Yes"| InstanceRole["SERVER_ROLE_INSTANCE"]
    AnyModel -->|"No"| RouterRole["SERVER_ROLE_ROUTER"]
```

Sources: `tools/server/server.cpp:103-112`

---

## 2. Model Lifecycle States and Status Tracking

The router tracks each model's operational state using the `server_model_status` enumeration defined in `tools/server/server-models.h`. The state transitions follow a strict lifecycle from download to execution, sleep, and unloading [tools/server/server-models.h:24-44]().

### Model Status Enumeration

| Status value | Description |
|---|---|
| `SERVER_MODEL_STATUS_DOWNLOADING` | Model files or sidecars are actively downloading. [tools/server/server-models.h:37]() |
| `SERVER_MODEL_STATUS_INCOMPLETE` | An unfinished download remaining on disk without an active instance. [tools/server/server-models.h:38]() |
| `SERVER_MODEL_STATUS_DOWNLOADED` | Model assets are fully present in the local cache/directory. [tools/server/server-models.h:39]() |
| `SERVER_MODEL_STATUS_UNLOADED` | Model is known but its child subprocess is not running. [tools/server/server-models.h:40]() |
| `SERVER_MODEL_STATUS_LOADING` | Child subprocess is spawning and loading weights into memory. [tools/server/server-models.h:41]() |
| `SERVER_MODEL_STATUS_LOADED` | Model is active, ready, and serving requests. [tools/server/server-models.h:42]() |
| `SERVER_MODEL_STATUS_SLEEPING` | Model instance is idled or suspended to conserve resources. [tools/server/server-models.h:43]() |

Sources: `tools/server/server-models.h:24-44`

### Model State Transition Flow

```mermaid
stateDiagram-v2
    [*] --> UNLOADED
    UNLOADED --> DOWNLOADING: "Download requested"
    DOWNLOADING --> DOWNLOADED: "Download complete"
    DOWNLOADED --> LOADING: "Load requested"
    UNLOADED --> LOADING: "Autoload / Load requested"
    LOADING --> LOADED: "Initialization success"
    LOADING --> UNLOADED: "Load failure"
    LOADED --> SLEEPING: "Idle timeout / suspend"
    SLEEPING --> LOADED: "Request resumes model"
    LOADED --> UNLOADED: "Unload / Eviction"
    DOWNLOADING --> INCOMPLETE: "Download interrupted"
    INCOMPLETE --> DOWNLOADING: "Resume download"
```

Sources: `tools/server/server-models.h:24-44`

---

## 3. Dynamic Load/Unload and LRU Eviction Scheduler

The router manages concurrent model instances up to `models_max` (configured via `--models-max`). When a client requests a model that is not loaded, and the maximum instance limit is reached, the router triggers Least Recently Used (LRU) eviction on idle models [tools/server/tests/utils.py:122-149]().

As verified in unit tests, loading a new model beyond `models_max` will evict the least recently used loaded model (transitioning it back to `unloaded`), provided no active requests are blocking its slots [tools/server/tests/utils.py:122-149]().

### Subprocess Supervision Architecture

Child models run as isolated subprocesses managed by `server_monitor` and `server_subproc`. The monitor thread continuously polls standard output and standard error pipes, parsing router state markers such as `CMD_CHILD_TO_ROUTER_STATE` [tools/server/server-models.cpp:51-84](), [tools/server/server-models.cpp:187-196]().

```mermaid
flowchart LR
    Router["server_models"] -->|"watch()"| Monitor["server_monitor"]
    Monitor -->|"Spawns / Manages"| Subproc["server_subproc"]
    Subproc -->|"Stdout / Stderr"| Monitor
    Monitor -->|"CMD_CHILD_TO_ROUTER_STATE"| Router
    Router -->|"POST /models/load"| LoadAPI["Load Model"]
    Router -->|"POST /models/unload"| UnloadAPI["Unload Model"]
```

Sources: `tools/server/server-models.cpp:51-84`, `tools/server/server-models.cpp:187-196`, `tools/server/tests/utils.py:100-121`

---

## 4. Model Acquisition and Unfinished Downloads Management

Models and sidecar assets (such as multimodal projections `--mmproj`, draft models for speculative decoding) are acquired through `common_download_file_single` and managed via `server_unfinished_downloads` [tools/server/server-models.h:115-158](), [common/download.h:102-108]().

Unfinished or interrupted downloads write to partial files ending in `.downloadInProgress`. The `server_unfinished_downloads` structure records active download tasks and sidecars next to the model cache, enabling restarted routers to resume, list, or prune partial files [tools/server/server-models.h:115-158]().

### Download Management Components

| Class / Structure | Role and Implementation Details |
|---|---|
| `server_unfinished_download` | Tracks a model repo, sidecars, and partial file records. [tools/server/server-models.h:117-121]() |
| `server_unfinished_downloads` | Thread-safe manager that persists, loads, adds, and removes unfinished download records. [tools/server/server-models.h:128-158]() |
| `common_download_task` | Represents an individual download task with options, URLs, local paths, and locks. [common/download.h:68-83]() |
| `common_download_hf_plan` | Resolves primary GGUF files, mmproj, MTP, Eagle3, and DFlash sidecars from Hugging Face repositories. [common/download.h:127-136]() |

Sources: `tools/server/server-models.h:115-158`, `common/download.h:68-136`

---

## 5. CORS Proxy and Security Isolation Layers

The router and server include built-in security guards and a CORS proxy layer (`server_cors_proxy.h`) to handle cross-origin requests, authentication, and external resource retrieval securely [tools/server/server-http.cpp:109-168](), [tools/server/server-cors-proxy.h:23-87]().

### Security and Proxy Implementation Features

- **DNS Rebinding Protection**: `request_host_is_allowed` inspects `Host` headers against loopback and allowed origins to prevent DNS rebinding attacks [tools/server/server-http.cpp:109-130]().
- **CORS Origin Validation**: `request_origin_is_allowed` verifies `Origin` headers and restricts cross-site requests unless explicitly permitted by `--cors-origins` [tools/server/server-http.cpp:132-168]().
- **CORS Proxy (`proxy_request`)**: Proxies incoming HTTP GET and POST requests bearing `x-llama-server-proxy-header-` prefixes to target URLs, validating schemas and preventing private address leakage unless `LLAMA_SERVER_DEBUG_PROXY_ALLOW_PRIVATE` is set [tools/server/server-cors-proxy.h:23-87]().

Sources: `tools/server/server-http.cpp:109-168`, `tools/server/server-cors-proxy.h:23-87`

---

# Page: Web UI

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ui-build.yml](.github/workflows/ui-build.yml)
- [tools/ui/README.md](tools/ui/README.md)
- [tools/ui/demo/helpers.ts](tools/ui/demo/helpers.ts)
- [tools/ui/package-lock.json](tools/ui/package-lock.json)
- [tools/ui/package.json](tools/ui/package.json)
- [tools/ui/pwa-assets-dark.config.ts](tools/ui/pwa-assets-dark.config.ts)
- [tools/ui/pwa-assets.config.ts](tools/ui/pwa-assets.config.ts)
- [tools/ui/scripts/brand-favicons.ts](tools/ui/scripts/brand-favicons.ts)
- [tools/ui/src/app.css](tools/ui/src/app.css)
- [tools/ui/src/lib/components/app/actions/GlassKey.svelte](tools/ui/src/lib/components/app/actions/GlassKey.svelte)
- [tools/ui/src/lib/components/app/actions/index.ts](tools/ui/src/lib/components/app/actions/index.ts)
- [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormInput/ChatFormInput.svelte](tools/ui/src/lib/components/app/chat/ChatForm/ChatFormInput/ChatFormInput.svelte)
- [tools/ui/src/lib/components/app/chat/ChatScreen/ChatScreen.svelte](tools/ui/src/lib/components/app/chat/ChatScreen/ChatScreen.svelte)
- [tools/ui/src/lib/components/app/chat/ChatScreen/ChatScreenGreeting.svelte](tools/ui/src/lib/components/app/chat/ChatScreen/ChatScreenGreeting.svelte)
- [tools/ui/src/lib/components/app/content/MarkdownEditor/MarkdownEditor.svelte](tools/ui/src/lib/components/app/content/MarkdownEditor/MarkdownEditor.svelte)
- [tools/ui/src/lib/components/app/dialogs/DialogSearch.svelte](tools/ui/src/lib/components/app/dialogs/DialogSearch.svelte)
- [tools/ui/src/lib/components/app/misc/Logo.svelte](tools/ui/src/lib/components/app/misc/Logo.svelte)
- [tools/ui/src/lib/components/app/models/discover/ModelsDiscover.svelte](tools/ui/src/lib/components/app/models/discover/ModelsDiscover.svelte)
- [tools/ui/src/lib/components/app/models/discover/ModelsDiscoverDetails/ModelsDiscoverDetails.svelte](tools/ui/src/lib/components/app/models/discover/ModelsDiscoverDetails/ModelsDiscoverDetails.svelte)
- [tools/ui/src/lib/components/app/models/discover/ModelsDiscoverDetails/ModelsDiscoverDetailsHeader.svelte](tools/ui/src/lib/components/app/models/discover/ModelsDiscoverDetails/ModelsDiscoverDetailsHeader.svelte)
- [tools/ui/src/lib/components/app/models/discover/ModelsDiscoverList/ModelsDiscoverListItem.svelte](tools/ui/src/lib/components/app/models/discover/ModelsDiscoverList/ModelsDiscoverListItem.svelte)
- [tools/ui/src/lib/components/app/navigation/SidebarNavigation/SidebarNavigation.svelte](tools/ui/src/lib/components/app/navigation/SidebarNavigation/SidebarNavigation.svelte)
- [tools/ui/src/lib/components/app/navigation/SidebarNavigation/SidebarNavigationActions.svelte](tools/ui/src/lib/components/app/navigation/SidebarNavigation/SidebarNavigationActions.svelte)
- [tools/ui/src/lib/components/app/navigation/SidebarNavigation/SidebarNavigationConversationItem.svelte](tools/ui/src/lib/components/app/navigation/SidebarNavigation/SidebarNavigationConversationItem.svelte)
- [tools/ui/src/lib/components/app/navigation/SidebarNavigation/SidebarNavigationConversationList.svelte](tools/ui/src/lib/components/app/navigation/SidebarNavigation/SidebarNavigationConversationList.svelte)
- [tools/ui/src/lib/components/app/navigation/SidebarNavigation/SidebarNavigationGroupSection.svelte](tools/ui/src/lib/components/app/navigation/SidebarNavigation/SidebarNavigationGroupSection.svelte)
- [tools/ui/src/lib/constants/huggingface.constants.ts](tools/ui/src/lib/constants/huggingface.constants.ts)
- [tools/ui/src/lib/constants/index.ts](tools/ui/src/lib/constants/index.ts)
- [tools/ui/src/lib/constants/pwa.constants.ts](tools/ui/src/lib/constants/pwa.constants.ts)
- [tools/ui/src/lib/constants/search-chats.ts](tools/ui/src/lib/constants/search-chats.ts)
- [tools/ui/src/lib/constants/settings-keys.constants.ts](tools/ui/src/lib/constants/settings-keys.constants.ts)
- [tools/ui/src/lib/constants/settings.constants.ts](tools/ui/src/lib/constants/settings.constants.ts)
- [tools/ui/src/lib/constants/tool-ui.constants.ts](tools/ui/src/lib/constants/tool-ui.constants.ts)
- [tools/ui/src/lib/constants/ui.constants.ts](tools/ui/src/lib/constants/ui.constants.ts)
- [tools/ui/src/lib/enums/index.ts](tools/ui/src/lib/enums/index.ts)
- [tools/ui/src/lib/enums/mcp.enums.ts](tools/ui/src/lib/enums/mcp.enums.ts)
- [tools/ui/src/lib/enums/tools.enums.ts](tools/ui/src/lib/enums/tools.enums.ts)
- [tools/ui/src/lib/services/database.service.ts](tools/ui/src/lib/services/database.service.ts)
- [tools/ui/src/lib/services/huggingface.service.ts](tools/ui/src/lib/services/huggingface.service.ts)
- [tools/ui/src/lib/services/index.ts](tools/ui/src/lib/services/index.ts)
- [tools/ui/src/lib/services/migration.service.ts](tools/ui/src/lib/services/migration.service.ts)
- [tools/ui/src/lib/services/search-chats.service.ts](tools/ui/src/lib/services/search-chats.service.ts)
- [tools/ui/src/lib/stores/agentic/index.svelte.ts](tools/ui/src/lib/stores/agentic/index.svelte.ts)
- [tools/ui/src/lib/stores/conversations/index.svelte.ts](tools/ui/src/lib/stores/conversations/index.svelte.ts)
- [tools/ui/src/lib/stores/models-discover/index.svelte.ts](tools/ui/src/lib/stores/models-discover/index.svelte.ts)
- [tools/ui/src/lib/stores/models/status.svelte.ts](tools/ui/src/lib/stores/models/status.svelte.ts)
- [tools/ui/src/lib/stores/tools.svelte.ts](tools/ui/src/lib/stores/tools.svelte.ts)
- [tools/ui/src/lib/types/api.d.ts](tools/ui/src/lib/types/api.d.ts)
- [tools/ui/src/lib/types/huggingface.d.ts](tools/ui/src/lib/types/huggingface.d.ts)
- [tools/ui/src/lib/types/index.ts](tools/ui/src/lib/types/index.ts)
- [tools/ui/src/lib/utils/gguf-metadata.ts](tools/ui/src/lib/utils/gguf-metadata.ts)
- [tools/ui/src/lib/utils/index.ts](tools/ui/src/lib/utils/index.ts)
- [tools/ui/tests/client/components/SidebarNavigationHarness.svelte](tools/ui/tests/client/components/SidebarNavigationHarness.svelte)
- [tools/ui/tests/client/sidebar-hidden-clicks.svelte.test.ts](tools/ui/tests/client/sidebar-hidden-clicks.svelte.test.ts)
- [tools/ui/tests/unit/brand-favicons.test.ts](tools/ui/tests/unit/brand-favicons.test.ts)
- [tools/ui/tests/unit/gguf-metadata.test.ts](tools/ui/tests/unit/gguf-metadata.test.ts)
- [tools/ui/tests/unit/hf-mmproj-modalities.test.ts](tools/ui/tests/unit/hf-mmproj-modalities.test.ts)

</details>



## Purpose and scope

This page describes the SvelteKit Web UI located in `tools/ui/`: its application shell, markdown and chat input editors, tool and MCP registries, conversation navigation, settings infrastructure, and CI/CD build pipeline [tools/ui/package.json:1-129](), [.github/workflows/ui-build.yml:1-62](). The interface is built using Svelte 5 and SvelteKit, structured around reactive stores [tools/ui/src/lib/stores/tools.svelte:41-718](), CodeMirror-based content editors [tools/ui/src/lib/components/app/content/MarkdownEditor/MarkdownEditor.svelte:1-194](), and modular services.

Sources: [tools/ui/package.json:1-129](), [.github/workflows/ui-build.yml:1-62](), [tools/ui/src/lib/stores/tools.svelte:41-718](), [tools/ui/src/lib/components/app/content/MarkdownEditor/MarkdownEditor.svelte:1-194]()

---

## Build pipeline and CI integration

The Web UI package (`llama-ui`) relies on Vite, SvelteKit, and Progressive Web App (PWA) asset generation steps defined in `tools/ui/package.json` [tools/ui/package.json:1-34](). The build workflow compiles static assets for embedding or deployment via GitHub Actions [.github/workflows/ui-build.yml:1-62]().

### Build and validation commands

| Script | Function |
|---|---|
| `build` | Generates PWA assets via `pwa-assets-generator` and runs `vite build` [tools/ui/package.json:6-8](). |
| `dev` | Executes the development environment script `scripts/dev.sh` [tools/ui/package.json:6-9](). |
| `check` | Synchronizes SvelteKit types and runs `svelte-check` [tools/ui/package.json:11-13](). |
| `test` | Runs full suite across UI, client, unit, and end-to-end Vitest/Playwright tests [tools/ui/package.json:18-30](). |

### Build pipeline: user-facing scripts to package entities

```mermaid
flowchart LR
    subgraph "Natural language space"
        BuildIntent["Build the Web UI Package"]
        ValidateIntent["Run Unit and PWA Tests"]
    end
    subgraph "Code entity space"
        PackageJson["tools/ui/package.json"]
        Workflow["workflows/ui-build.yml"]
        BuildScript["npm run build"]
        PwaScript["pwa-assets-generator"]
        ViteBuild["vite build"]
        VitestRun["npx vitest --project=unit"]
        UploadArtifact["actions/upload-artifact@v7"]
    end
    BuildIntent --> PackageJson
    PackageJson --> BuildScript
    BuildScript --> PwaScript
    BuildScript --> ViteBuild
    Workflow --> BuildScript
    ValidateIntent --> VitestRun
    VitestRun --> UploadArtifact
```

Sources: [tools/ui/package.json:1-34](), [.github/workflows/ui-build.yml:1-62]()

---

## Application shell, stores, and state management

State management in the Web UI is centered on Svelte 5 reactive stores. Cross-cutting concerns, server properties, and routing states are synchronized through core stores such as `settingsStore`, `toolsStore`, and `deviceStore` [tools/ui/src/lib/stores/tools.svelte:41-718]().

Settings are structured across slugs and configuration keys defined in `SETTINGS_KEYS` and `SETTINGS_REGISTRY` [tools/ui/src/lib/constants/settings-keys.constants.ts:1-89](), [tools/ui/src/lib/constants/settings.constants.ts:30-174](). These cover agentic behaviors, developer flags, display settings, sampling penalties, and tool integrations [tools/ui/src/lib/constants/settings.constants.ts:30-49]().

Sources: [tools/ui/src/lib/constants/settings-keys.constants.ts:1-89](), [tools/ui/src/lib/constants/settings.constants.ts:30-174](), [tools/ui/src/lib/stores/tools.svelte:41-718]()

---

## Chat interface, markdown editor, and input components

The chat entry components rely on advanced text editing wrappers built on CodeMirror 6. `MarkdownEditor.svelte` provides live preview rendering, syntax highlighting via Lezer tags [tools/ui/src/lib/components/app/content/MarkdownEditor/MarkdownEditor.svelte:81-93](), custom compartments for extensions [tools/ui/src/lib/components/app/content/MarkdownEditor/MarkdownEditor.svelte:99-103](), and contenteditable configuration that ensures compatibility across mobile and desktop browsers [tools/ui/src/lib/components/app/content/MarkdownEditor/MarkdownEditor.svelte:1-11]().

`ChatFormInput.svelte` wraps `MarkdownEditor` to handle chat submission, mention badges (`fileMentionWidgets`), and dynamic height observations through `ResizeObserver` [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormInput/ChatFormInput.svelte:1-64]().

### Markdown editor and input architecture

```mermaid
flowchart TD
    subgraph "Natural language space"
        UserInput["User types chat message or markdown"]
        LivePreview["Render live markdown formatting"]
    end
    subgraph "Code entity space"
        ChatFormInput["ChatFormInput.svelte"]
        MarkdownEditor["MarkdownEditor.svelte"]
        ContentEditableView["ContentEditableView"]
        MarkdownLivePreview["markdownLivePreview()"]
        ResizeObserver["ResizeObserver"]
        EditorView["EditorView"]
    end
    UserInput --> ChatFormInput
    ChatFormInput --> MarkdownEditor
    MarkdownEditor --> ContentEditableView
    MarkdownEditor --> MarkdownLivePreview
    MarkdownEditor --> ResizeObserver
    ContentEditableView --> EditorView
```

Sources: [tools/ui/src/lib/components/app/content/MarkdownEditor/MarkdownEditor.svelte:1-11](), [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormInput/ChatFormInput.svelte:1-64]()

---

## Conversations, sidebar navigation, and testing

`SidebarNavigation.svelte` manages conversation lists, searching, bulk selection, and tool/settings dialog triggers [tools/ui/src/lib/components/app/navigation/SidebarNavigation/SidebarNavigation.svelte:1-215](). It adapts to desktop and mobile viewports, handling sidebar docking, floating peek states, and collapse behaviors [tools/ui/src/lib/components/app/navigation/SidebarNavigation/SidebarNavigation.svelte:52-138]().

The client test suite validates layout and sidebar interaction invariants. For example, `sidebar-hidden-clicks.svelte.test.ts` ensures that when the desktop sidebar is collapsed into a strip, its underlying container correctly lets pointer events pass through to the main page content rather than trapping clicks [tools/ui/tests/client/sidebar-hidden-clicks.svelte.test.ts:1-66]().

### Conversation selection and sidebar navigation flow

```mermaid
flowchart TD
    subgraph "Natural language space"
        ToggleSidebar["Expand or collapse sidebar navigation"]
        SelectConvo["Select and manage conversation lists"]
    end
    subgraph "Code entity space"
        Sidebar["SidebarNavigation.svelte"]
        ToggleMode["toggleExpandedMode()"]
        SnapDocked["snapDocked()"]
        ConversationStore["conversationsStore"]
        Harness["SidebarNavigationHarness.svelte"]
        TestClick["sidebar-hidden-clicks.svelte.test.ts"]
    end
    ToggleSidebar --> Sidebar
    Sidebar --> ToggleMode
    ToggleMode --> SnapDocked
    SelectConvo --> ConversationStore
    Harness --> Sidebar
    TestClick --> Harness
```

Sources: [tools/ui/src/lib/components/app/navigation/SidebarNavigation/SidebarNavigation.svelte:52-138](), [tools/ui/tests/client/sidebar-hidden-clicks.svelte.test.ts:1-66](), [tools/ui/tests/client/components/SidebarNavigationHarness.svelte:1-9]()

---

## Tools registry and MCP integration

`ToolsStore` (`tools/ui/src/lib/stores/tools.svelte.ts`) acts as the centralized registry for server tools, built-in browser tools, Model Context Protocol (MCP) tools, and custom JSON-defined tools [tools/ui/src/lib/stores/tools.svelte:1-40](). It maintains states for disabled tool categories, reachable endpoints, and working-directory aware paths (`cwdAwareTools`) [tools/ui/src/lib/stores/tools.svelte:41-54]().

`allTools` constructs a canonical, deduped flat list of tool entries [tools/ui/src/lib/stores/tools.svelte:59-113](), while `toolGroups` categorizes them for hierarchical tree display [tools/ui/src/lib/stores/tools.svelte:191-217]().

Sources: [tools/ui/src/lib/stores/tools.svelte:1-230]()

---

## Model discovery and settings architecture

The settings system defines customizable application parameters across several configuration groupings [tools/ui/src/lib/constants/settings.constants.ts:30-60](). `SETTINGS_REGISTRY` registers UI fields with input validators, default values, and visibility conditions (e.g., Hugging Face hub integration, title generation prompts, and sampling penalties) [tools/ui/src/lib/constants/settings.constants.ts:61-174]().

Unified type exports under `tools/ui/src/lib/types/index.ts` tie together API schemas, conversation databases, model metadata, MCP client configurations, and agentic parameters [tools/ui/src/lib/types/index.ts:1-257]().

Sources: [tools/ui/src/lib/constants/settings.constants.ts:30-174](), [tools/ui/src/lib/types/index.ts:1-257]()

---

# Page: Multimodal Support (libmtmd)

# Multilingual Support (libmtmd)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/mtmd/models/granite-speech.cpp](tools/mtmd/models/granite-speech.cpp)
- [tools/mtmd/models/llava.cpp](tools/mtmd/models/llava.cpp)
- [tools/mtmd/models/mimovl.cpp](tools/mtmd/models/mimovl.cpp)
- [tools/mtmd/mtmd-impl.h](tools/mtmd/mtmd-impl.h)
- [tools/mtmd/mtmd-model.cpp](tools/mtmd/mtmd-model.cpp)
- [tools/mtmd/mtmd-subcontext.cpp](tools/mtmd/mtmd-subcontext.cpp)
- [tools/mtmd/mtmd.cpp](tools/mtmd/mtmd.cpp)

</details>



## Purpose and Scope

`libmtmd` is the multimodal library in `llama.cpp`. Its public API connects a text model to media inputs represented as images or audio, while the internal implementation loads projector models from `.mmproj` files, preprocesses media, and produces embeddings for use with llama inference. This page covers the library architecture, image and audio data paths, projector implementations, and the `llama-mtmd-cli` tool. The public API is experimental and subject to breaking changes [tools/mtmd/mtmd.h:19-34]().

Sources: [tools/mtmd/mtmd.h:19-34]()

## Overview and Architecture

`libmtmd` bridges media inputs and a text model. The public API exposes opaque types such as `mtmd_context`, `mtmd_bitmap`, `mtmd_input_chunk`, and `mtmd_input_chunks`, distinguishing text, image, and audio chunks. An `mtmd_context` is initialized with an `.mmproj` path and a `llama_model`; its parameters include backend selection, threading, image-token limits, batching, warmup, and progress callbacks [tools/mtmd/mtmd.h:54-68](), [tools/mtmd/mtmd.h:100-138]().

The implementation is split across public API code, media preprocessing, and projector loading/execution. The `mtmd` target includes `mtmd.cpp`, `mtmd-model.cpp`, `mtmd-subcontext.cpp`, image and audio processors, and model-specific graph implementations [tools/mtmd/mtmd-model.cpp:1-115](), [tools/mtmd/mtmd-subcontext.cpp:55-106](), [tools/mtmd/mtmd.cpp:31-65]().

### Core Data Flow

The diagram below bridges natural language concepts of raw media to code entities used in the implementation [tools/mtmd/mtmd.h:162-184](), [tools/mtmd/mtmd-model.cpp:117-163](), [tools/mtmd/mtmd-subcontext.cpp:125-146]().

**Diagram: Media input to llama decoding bridging natural language to code entities**

```mermaid
graph TD
    RawMedia["Image RGB or audio PCM F32"] --> mtmdBitmap["mtmd_bitmap"]
    mtmdBitmap --> mtmdTokenize["mtmd_tokenize and input chunks"]
    mtmdTokenize --> mtmdImagePreprocOut["mtmd_image_preproc_out"]
    mtmdImagePreprocOut --> clipImageBatch["mtmd_image_f32_batch"]
    clipImageBatch --> clipEncode["mtmd_graph execution / clip_encode"]
    clipEncode --> projectedEmbeddings["Projected embeddings"]
    projectedEmbeddings --> mtmdHelperDecodeImageChunk["mtmd_helper_decode_image_chunk"]
    mtmdHelperDecodeImageChunk --> llamaProcess["llama_process decode"]

    subgraph libmtmd["libmtmd"]
        mtmdBitmap
        mtmdTokenize
        mtmdImagePreprocOut
        clipImageBatch
        clipEncode
    end

    subgraph llamaRuntime["llama and GGML runtime"]
        projectedEmbeddings
        mtmdHelperDecodeImageChunk
        llamaProcess
    end
```

Sources: [tools/mtmd/mtmd.h:162-184](), [tools/mtmd/mtmd-model.cpp:117-163](), [tools/mtmd/mtmd-subcontext.cpp:125-146]()

## Supported Models and Modalities

The build includes model-specific implementations for vision, audio, and audio-generation paths. Implementations include `llava.cpp`, `granite-speech.cpp`, and `mimovl.cpp`. These implementations construct GGML computation graphs for modality encoders [tools/mtmd/models/llava.cpp:5-12](), [tools/mtmd/models/granite-speech.cpp:5-15](), [tools/mtmd/models/mimovl.cpp:22-30]().

Internally, `mtmd_modality` distinguishes vision, audio, and generated audio. Hyperparameters (`mtmd_hparams`) carry modality-specific settings, including image resize/patch settings, audio mel bins, and projector types [tools/mtmd/mtmd-model.cpp:117-180]().

| Area | Code entities | Role |
|---|---|---|
| Vision graphs | `mtmd_graph_llava`, `mtmd_graph_mimovl` | Model-specific graph classes building vision towers [tools/mtmd/models/llava.cpp:5-12](), [tools/mtmd/models/mimovl.cpp:22-30](). |
| Audio graphs | `mtmd_graph_granite_speech` | Audio graph implementation supporting sequence encoding and convolutions [tools/mtmd/models/granite-speech.cpp:5-15](). |
| Projector configuration | `mtmd_hparams`, `mtmd_proj_type` | Stores projection dimensions, layer norms, and projector variants [tools/mtmd/mtmd-model.cpp:133-180](). |

Sources: [tools/mtmd/mtmd-model.cpp:117-180](), [tools/mtmd/models/llava.cpp:5-12](), [tools/mtmd/models/granite-speech.cpp:5-15](), [tools/mtmd/models/mimovl.cpp:22-30]()

## Implementation Details

### Public API and Initialization

The public API in `mtmd.h` is C-compatible and uses opaque context, bitmap, chunk, and batch types. `mtmd_context_params` controls options including GPU use, device, thread count, flash attention, warmup, image token bounds, batch token limits, and progress reporting [tools/mtmd/mtmd.h:11-17](), [tools/mtmd/mtmd.h:61-68](), [tools/mtmd/mtmd.h:100-128]().

`mtmd_init_from_file()` accepts the `.mmproj` filename, the associated `llama_model`, and context parameters, returning an `mtmd_context` or `nullptr` on failure [tools/mtmd/mtmd-model.cpp:47-65]().

The internal `mtmd_model_loader` parses GGUF metadata such as `KEY_PROJ_TYPE`, `KEY_HAS_VISION_ENC`, and `KEY_HAS_AUDIO_ENC`, validating tensor sizes and dimensions before building execution backends in `mtmd_subcontext` [tools/mtmd/mtmd-model.cpp:32-115](), [tools/mtmd/mtmd-subcontext.cpp:66-106]().

Sources: [tools/mtmd/mtmd-model.cpp:32-115](), [tools/mtmd/mtmd-subcontext.cpp:66-106]()

### Projector Execution and GGML Graphs

Projectors map encoder hidden states into the text model's embedding space. For instance, `mtmd_graph_llava` builds a vision transformer graph with patch embeddings, position embeddings, self-attention layers, and MLP projection layers [tools/mtmd/models/llava.cpp:5-172]().

Specialized models like `mtmd_graph_mimovl` implement multi-query attention, window attention mode per layer, 2D RoPE, and custom transpose/reorder operations [tools/mtmd/models/mimovl.cpp:9-48](), [tools/mtmd/models/mimovl.cpp:94-142](). `mtmd_graph_granite_speech` implements audio encoding with Shaw relative positional embeddings and gated convolutions [tools/mtmd/models/granite-speech.cpp:5-121]().

Sources: [tools/mtmd/models/llava.cpp:5-172](), [tools/mtmd/models/granite-speech.cpp:5-121](), [tools/mtmd/models/mimovl.cpp:9-142]()

### Media Bitmaps and Serialization

An image `mtmd_bitmap` stores RGB bytes with dimensions `nx` and `ny`. An audio bitmap stores PCM F32 samples, with `nx` representing sample count and `ny` set to one [tools/mtmd/mtmd.cpp:185-204]().

The `mtmd_serialization` helper writes version numbers and typed values into byte vectors with bounds checking. Versioning rules enforce compatibility across schema updates [tools/mtmd/mtmd.cpp:56-99](). Image serialization stores metadata but intentionally leaves pixel buffers as placeholders [tools/mtmd/mtmd.cpp:127-160]().

Sources: [tools/mtmd/mtmd.cpp:56-160](), [tools/mtmd/mtmd.cpp:185-204]()

### Subcontext Execution and Backends

`mtmd_backends` initializes CPU and GPU backends using `ggml_backend_init_by_type()` and creates a `ggml_backend_sched` to schedule tensor evaluation across devices [tools/mtmd/mtmd-subcontext.cpp:55-106](). `mtmd_subcontext` handles dummy batch warmup, memory compute sizing, and dispatching graph evaluation [tools/mtmd/mtmd-subcontext.cpp:125-169]().

Sources: [tools/mtmd/mtmd-subcontext.cpp:55-169]()

## Image Preprocessing and Utilities

Image preprocessing transforms raw image bitmaps into floating-point tensors normalized according to `clip_hparams` means and standard deviations [tools/mtmd/mtmd-impl.h:63-64](). Preprocessors handle fixed-size, dynamic-size, and tiled inputs.

| Preprocessing concern | Relevant entities | Notes |
|---|---|---|
| Image dimensions | `KEY_IMAGE_SIZE`, `KEY_PATCH_SIZE` | GGUF metadata keys governing input resolution and patch size [tools/mtmd/mtmd-impl.h:54-62](). |
| Normalization | `KEY_IMAGE_MEAN`, `KEY_IMAGE_STD` | Pixel normalization parameters [tools/mtmd/mtmd-impl.h:63-64](). |

Sources: [tools/mtmd/mtmd-impl.h:54-64]()

## Audio Paths

Audio processing handles raw PCM waveforms or mel filterbank bins. Hyperparameters such as `KEY_A_NUM_MEL_BINS`, `KEY_A_CHUNK_SIZE`, and `KEY_A_CONV_KERNEL_SIZE` configure audio encoder graphs [tools/mtmd/mtmd-impl.h:87-104]().

Sources: [tools/mtmd/mtmd-impl.h:87-104]()

## Summary Diagram: User Scenario to Code Entities

**Diagram: User scenario mapping to implementation classes and functions**

```mermaid
graph TD
    cliInput["llama-mtmd-cli"] --> initFile["mtmd_init_from_file"]
    initFile --> modelLoader["mtmd_model_loader"]
    modelLoader --> subCtx["mtmd_subcontext"]
    subCtx --> backends["mtmd_backends and ggml_backend_sched"]
    subCtx --> graphBuild["mtmd_graph_llava::build or mimovl"]
    graphBuild --> tensorEval["ggml_backend_sched_eval"]
    tensorEval --> helperDecode["mtmd_helper_decode_image_chunk"]
    helperDecode --> llamaProcess["llama_process"]

    subgraph CodeSpace["Code Entity Space"]
        initFile
        modelLoader
        subCtx
        backends
        graphBuild
        tensorEval
        helperDecode
    end
```

Sources: [tools/mtmd/mtmd-model.cpp:32-115](), [tools/mtmd/mtmd-subcontext.cpp:55-169](), [tools/mtmd/models/llava.cpp:5-12]()

## References

Sources for the implementation overview and code entities described on this page: [tools/mtmd/mtmd.h:11-184](), [tools/mtmd/mtmd.cpp:31-204](), [tools/mtmd/mtmd-model.cpp:1-180](), [tools/mtmd/mtmd-subcontext.cpp:24-169](), [tools/mtmd/mtmd-impl.h:1-120](), [tools/mtmd/models/llava.cpp:1-189](), [tools/mtmd/models/granite-speech.cpp:1-168](), [tools/mtmd/models/mimovl.cpp:1-142]()

---

# Page: Text-to-Speech (TTS)

# Text-to-Speech (TTS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/CMakeLists.txt](common/CMakeLists.txt)
- [common/chat-tts-norm.cpp](common/chat-tts-norm.cpp)
- [common/chat-tts-norm.h](common/chat-tts-norm.h)
- [docs/tts-norm-patterns.md](docs/tts-norm-patterns.md)
- [scripts/chat_tts_norm.py](scripts/chat_tts_norm.py)
- [tools/mtmd/models/qwen3tts-spkenc.cpp](tools/mtmd/models/qwen3tts-spkenc.cpp)

</details>



## Purpose and Scope

This page describes the Text-to-Speech (TTS) and audio generation infrastructure in `llama.cpp`, centered around the `llama-tts` playground binary (`tools/tts/tts.cpp`), the `libmtmd` multimedia library helpers (`tools/mtmd/mtmd-helper-gen.cpp`), the Qwen3-TTS speaker encoder (`tools/mtmd/models/qwen3tts-spkenc.cpp`), WavTokenizer audio decoding, and the domain-specific text normalization pattern matching pipeline (`common/chat-tts-norm.cpp`, `common/chat-tts-norm.h`) [tools/tts/tts.cpp:14-18](), [common/chat-tts-norm.h:1-62](), [tools/mtmd/models/qwen3tts-spkenc.cpp:1-154]().

Sources: [tools/tts/tts.cpp:14-18](), [common/chat-tts-norm.h:1-62](), [tools/mtmd/models/qwen3tts-spkenc.cpp:1-154]()

---

## The `llama-tts` CLI Tool (`tools/tts/tts.cpp`)

The `llama-tts` executable serves as a playground binary for testing speech synthesis capabilities across multi-modal LLM backbones [tools/tts/tts.cpp:14-18](). 

### Execution Flow and Initialization

1. **Parameter Parsing**: `common_params_parse` handles command-line arguments using `LLAMA_EXAMPLE_TTS` [tools/tts/tts.cpp:46-53]().
2. **Embedding Activation**: Forces `params.embedding = true` to pass hidden states directly to audio generation helpers [tools/tts/tts.cpp:69-70]().
3. **Model & Context Loading**: Initializes the backbone LLM via `common_init_from_params` and loads the projector/multimodal context (`mctx`) using `mtmd_init_from_file` [tools/tts/tts.cpp:79-95]().
4. **Speaker & Voice Handling**: Resolves speaker reference files (`--tts-speaker-file`) or predefined model voices (`--tts-voice`) into speaker bitmaps [tools/tts/tts.cpp:105-134]().
5. **Prompt Formatting**: Integrates with chat templates (`common_chat_get_tts_prompt`) to format language- and voice-aware prompts [tools/tts/tts.cpp:136-141]().

Sources: [tools/tts/tts.cpp:46-175]()

---

## Audio Generation Pipeline (`libmtmd` Helpers)

The core audio generation pipeline is structured around the abstract `mtmd_gen_audio_pipeline` base class implemented in `tools/mtmd/mtmd-helper-gen.cpp` [tools/mtmd/mtmd-helper-gen.cpp:90-110]().

### Key Pipeline Interface

```cpp
class mtmd_gen_audio_pipeline {
public:
    mtmd_gen_audio_pipeline(llama_context * lctx, mtmd_context * mctx);
    virtual ~mtmd_gen_audio_pipeline() = default;

    virtual void reset() = 0;
    virtual int32_t set_input(const mtmd_helper_gen_audio_inp * inp) = 0;
    virtual int32_t step_prompt(int32_t n_batch) = 0;
    virtual int32_t step_gen(llama_token sampled, const float * h_state_in, const float ** h_state_out, bool * out_stop) = 0;
    virtual int32_t get_output(int32_t * out_sample_rate, const char ** out_data, size_t * out_data_len, int64_t * out_n_samples) = 0;
    virtual int32_t flush() = 0;
    virtual bool supports_continue() const { return false; }
    virtual bool next_is_text() const { return false; }

    std::vector<llama_logit_bias> logit_bias;
};
``` [tools/mtmd/mtmd-helper-gen.cpp:90-113]()

`mtmd_gen_audio_pipeline` manages generation states using seeded pseudo-random number generators and encodes reference speaker bitmaps into embeddings via `encode_speaker()` [tools/mtmd/mtmd-helper-gen.cpp:116-158](). Audio PCM data is written to standard 16-bit WAV files via helper functions like `write_wav16()` and `write_wav16_header()` [tools/mtmd/mtmd-helper-gen.cpp:60-88]().

Sources: [tools/mtmd/mtmd-helper-gen.cpp:60-158]()

---

## Qwen3-TTS Speaker Encoder (`mtmd_graph_qwen3tts_spkenc`)

The Qwen3-TTS architecture utilizes a dedicated speaker encoder subgraph (`mtmd_graph_qwen3tts_spkenc`) implemented in `tools/mtmd/models/qwen3tts-spkenc.cpp` to extract speaker embeddings from reference audio [tools/mtmd/models/qwen3tts-spkenc.cpp:1-154]().

### Key Operations and Modules

- **`conv1d_same`**: Computes 1D convolutions with reflection padding ("same" configuration) using `ggml_pad_reflect_1d` and `ggml_im2col` [tools/mtmd/models/qwen3tts-spkenc.cpp:8-35]().
- **`res2net`**: Splits the channel axis into scale chunks (`SPK_RES2NET_SCALE = 8`) and chains dilated convolutional branches (`SPK_DILATIONS = {2, 3, 4}`) [tools/mtmd/models/qwen3tts-spkenc.cpp:3-70]().
- **`se_block`**: Implements a squeeze-and-excitation gate via temporal mean reduction, 1D convolutions, and sigmoid scaling [tools/mtmd/models/qwen3tts-spkenc.cpp:72-85]().
- **`se_res2net_block`**: Combines TDNN layers, Res2Net branches, Squeeze-and-Excitation, and residual connections (`tdnn1 -> res2net -> tdnn2 -> se + residual`) [tools/mtmd/models/qwen3tts-spkenc.cpp:87-97]().
- **`attentive_stats_pool`**: Aggregates temporal features using attentive statistics pooling, calculating weighted means and standard deviations over time [tools/mtmd/models/qwen3tts-spkenc.cpp:99-152]().

Sources: [tools/mtmd/models/qwen3tts-spkenc.cpp:1-154]()

---

## Text Normalization Pipeline (`chat-tts-norm`)

Text-to-speech models require text normalization before tokenization (spelling out numbers, currencies, dates, punctuation mapping, and spacing fixes). Because Jinja engines lack standard regex engines and platform `std::regex` or Python `re` implementations diverge, `llama.cpp` implements a fully specified, lightweight pattern matching and replacement language (`common_tts_norm_pattern`) in `common/chat-tts-norm.cpp` and `common/chat-tts-norm.h`, mirrored by the Python reference implementation `scripts/chat_tts_norm.py` [common/chat-tts-norm.h:9-62](), [docs/tts-norm-patterns.md:1-14]().

### Core Classes and Functions

- **`common_tts_norm_pattern`**: Compiled representation of a normalization pattern rule [common/chat-tts-norm.h:24-42]().
- **`common_tts_norm_segment`**: Struct representing matched or unmatched text segments with capture group byte offsets [common/chat-tts-norm.h:44-50]().
- **`common_tts_norm_scan()`**: Scans input text and splits it into matched and unmatched segments using ordered alternation and non-empty matching semantics [common/chat-tts-norm.h:52-54](), [docs/tts-norm-patterns.md:39-55]().
- **`common_tts_norm_sub()`**: Replaces non-overlapping pattern matches using reference groups (`%0`, `%1`..`%9`) [common/chat-tts-norm.h:56-58](), [docs/tts-norm-patterns.md:60-70]().
- **`common_chat_tts_norm_add_builtins()`**: Injects `tts_norm_scan` and `tts_norm_sub` into task template contexts [common/chat-tts-norm.h:60-62]().

Character classes (`%d`, `%s`, `%p`, `%a`, `%w`, `%u`, `%l`, `%h`, `%c`) are defined using explicit Unicode codepoint ranges independent of platform libraries [common/chat-tts-norm.cpp:23-50](), [docs/tts-norm-patterns.md:106-118]().

Sources: [common/chat-tts-norm.cpp:23-207](), [common/chat-tts-norm.h:1-62](), [docs/tts-norm-patterns.md:1-118]()

---

## Natural Language Space to Code Entity Space

### 1. TTS Execution and Pipeline Mapping

Title: "TTS Concept to Code Entities"

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        UserPrompt["Text prompt (-p)"]
        SpeakerFile["Speaker Audio File (--tts-speaker-file)"]
        VoiceName["Voice Name (--tts-voice)"]
        LangCode["Language Code (--tts-lang)"]
    end

    subgraph "Code Entity Space"
        Params["common_params struct"]
        ChatTpl["common_chat_get_tts_prompt()"]
        Mmproj["mtmd_context (mctx)"]
        GenAudio["mtmd_helper::gen_audio"]
        Pipeline["mtmd_gen_audio_pipeline"]
        SpkEnc["mtmd_graph_qwen3tts_spkenc"]
    end

    UserPrompt --> Params
    SpeakerFile --> Mmproj
    VoiceName --> Mmproj
    LangCode --> ChatTpl
    Params --> ChatTpl
    ChatTpl --> GenAudio
    Mmproj --> GenAudio
    GenAudio --> Pipeline
    Pipeline --> SpkEnc
```

Sources: [tools/tts/tts.cpp:46-150](), [tools/mtmd/mtmd-helper-gen.cpp:27-167](), [tools/mtmd/models/qwen3tts-spkenc.cpp:1-154]()

### 2. Text Normalization Flow Mapping

Title: "Text Normalization Pipeline to Code Entities"

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        RawText["Raw Text Input"]
        NormRules["Normalization Rules (Money, Dates, Numbers)"]
        ReplTemplate["Replacement Template (%0, %1)"]
    end

    subgraph "Code Entity Space"
        ScanFunc["common_tts_norm_scan()"]
        SubFunc["common_tts_norm_sub()"]
        PatternObj["common_tts_norm_pattern"]
        JinjaContext["common_chat_tts_norm_add_builtins()"]
    end

    RawText --> ScanFunc
    NormRules --> PatternObj
    PatternObj --> ScanFunc
    PatternObj --> SubFunc
    ReplTemplate --> SubFunc
    ScanFunc --> JinjaContext
    SubFunc --> JinjaContext
```

Sources: [common/chat-tts-norm.cpp:1-207](), [common/chat-tts-norm.h:1-62](), [docs/tts-norm-patterns.md:1-70]()

---

## Supported Model Architectures and Usage

`llama-tts` supports several distinct speech synthesis architectures through `mmproj` GGUF files and backbone weights [tools/tts/README.md:1-159]().

| Model Architecture | Key Parameters | Conversion / Usage Notes |
|---|---|---|
| **Qwen3-TTS** | `--tts-lang`, `--tts-speaker-file` | Uses speaker encoder subgraph `mtmd_graph_qwen3tts_spkenc` for reference audio cloning [tools/tts/README.md:22-36](), [tools/mtmd/models/qwen3tts-spkenc.cpp:1-154](). |
| **Pocket TTS** | `--tts-speaker-file`, `--tts-voice` | Supports voice cloning or predefined voices from `embeddings/*.safetensors` [tools/tts/README.md:38-63](). |
| **Soprano** | `--temp 0` | Fixed voice; requires normalized English text; `lang` parameter unused [tools/tts/README.md:74-88](). |
| **LFM3-Audio** | `--tts-voice` (`male`/`female`), `--tts-lang` | Uses depthformer and codec decoder embedded in `mmproj` [tools/tts/README.md:99-123](). |
| **Chatterbox** | `--tts-lang`, `--tts-speaker-file`, `--tts-voice` | Supports Turbo (English) and Multilingual V3 variants with classifier-free guidance [tools/tts/README.md:125-156](). |

Sources: [tools/tts/README.md:1-159](), [tools/mtmd/models/qwen3tts-spkenc.cpp:1-154]()

---

# Page: Built-in Tools and MCP Integration

# Built-in Tools and MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/server/README-dev.md](tools/server/README-dev.md)
- [tools/server/server-mcp.cpp](tools/server/server-mcp.cpp)
- [tools/server/server-mcp.h](tools/server/server-mcp.h)
- [tools/server/server-tools.cpp](tools/server/server-tools.cpp)
- [tools/server/server-tools.h](tools/server/server-tools.h)
- [tools/server/tests/fixtures/mcp_slow_server.py](tools/server/tests/fixtures/mcp_slow_server.py)
- [tools/server/tests/unit/test_mcp_servers.py](tools/server/tests/unit/test_mcp_servers.py)
- [tools/server/tests/unit/test_tools_builtin.py](tools/server/tests/unit/test_tools_builtin.py)
- [tools/ui/src/lib/constants/settings-keys.constants.ts](tools/ui/src/lib/constants/settings-keys.constants.ts)
- [tools/ui/src/lib/constants/settings.constants.ts](tools/ui/src/lib/constants/settings.constants.ts)
- [tools/ui/src/lib/stores/tools.svelte.ts](tools/ui/src/lib/stores/tools.svelte.ts)

</details>



## Purpose and Scope
This document details the architecture and implementation of built-in tools, execution isolation layers (`tools_io`), and Model Context Protocol (MCP) server integration within `llama-server` (`tools/server/`) [tools/server/README-dev.md:1-111](). For security reasons, features that execute external shell commands or perform file I/O must be explicitly enabled [tools/server/README-dev.md:24]().

---

## 1. The `/tools` HTTP API Architecture

The HTTP interface exposes a unified tool registry via `server_tools` [tools/server/server-tools.h:37-56](). The API provides two primary endpoints handled by `server_tools::handle_get` and `server_tools::handle_post`:
- `GET /tools`: Returns JSON definitions of all available built-in and MCP-discovered tools.
- `POST /tools`: Executes a specific tool invocation, accepting tool name, arguments, and optional context headers like working directory (`x-tool-cwd`) [tools/server/server-tools.cpp:136-147]() or container runtime isolation (`x-tool-runtime`) [tools/server/server-tools.cpp:188-193]().

```mermaid
graph TD
    Client["HTTP Client"] -->|"GET/POST /tools"| HttpContext["server_http_context"]
    HttpContext -->|"route request"| ServerTools["server_tools"]
    ServerTools -->|"handle_get"| ListResp["Expose OpenAIToolDefinition[]"]
    ServerTools -->|"handle_post"| ToolInvoke["server_tool::invoke()"]
    ToolInvoke -->|"delegates file/shell ops"| ToolsIO["tools_io"]
    ToolInvoke -->|"delegates MCP RPC"| ServerMCP["server_mcp"]
```
*Sources: [tools/server/server-tools.h:37-56](), [tools/server/server-tools.cpp:133-193]()*

---

## 2. Built-in Filesystem and Shell Tools

Built-in server tools derive from the `server_tool` abstract base class [tools/server/server-tools.h:12-33](). Each tool defines metadata such as its name, display name, write permission requirements (`permission_write`), streaming support (`support_stream`), and working-directory awareness (`uses_cwd`).

Key operations include:
- **Filesystem Tools**: `read_file`, `write_file`, `edit_file` (with strict unique-match checks for old text blocks) [tools/server/tests/unit/test_tools_builtin.py:56-112](), and `grep_search` [tools/server/tests/unit/test_tools_builtin.py:41-54]().
- **Shell Tool**: `exec_shell_command` executes command-line processes and supports streaming output chunks via Server-Sent Events (SSE) [tools/server/tests/unit/test_tools_builtin.py:114-130]().

```mermaid
graph TD
    Base["server_tool"] --> ReadFile["read_file"]
    Base --> WriteFile["write_file"]
    Base --> EditFile["edit_file"]
    Base --> GrepSearch["grep_search"]
    Base --> ShellExec["exec_shell_command"]
    ShellExec -->|"stream=true"| SSEStream["Server-Sent Events Stream"]
```
*Sources: [tools/server/server-tools.h:12-33](), [tools/server/tests/unit/test_tools_builtin.py:41-130]()*

---

## 3. Execution Isolation via `tools_io`

To securely sandbox filesystem and shell operations, `llama-server` implements the `tools_io` virtual interface [tools/server/server-tools.cpp:148-184](). 

The `tools_io` interface abstracts path resolution, directory walking (`list_entries`), file querying, and subprocess execution (`run`) [tools/server/server-tools.cpp:158-183](). Depending on server configuration and incoming request headers (`x-tool-cwd` and `x-tool-runtime`), the engine binds to different execution runtimes:
- **Local Runtime**: Direct system calls bounded by process permissions and target directories.
- **Container Runtime**: Executes commands and resolves paths inside ephemeral or persistent container engines (e.g., Docker or Podman) specified via headers [tools/server/tests/unit/test_tools_builtin.py:163-192]().

```mermaid
graph TD
    Req["HTTP Request"] -->|"x-tool-cwd / x-tool-runtime headers"| ToolsIO["tools_io virtual interface"]
    ToolsIO -->|"Local implementation"| LocalExec["Host OS Filesystem & Subprocesses"]
    ToolsIO -->|"Container implementation"| ContainerExec["Docker / Podman Container Engine"]
    ToolsIO -->|"SSH implementation"| SSHExec["Remote SSH Target"]
```
*Sources: [tools/server/server-tools.cpp:148-184](), [tools/server/tests/unit/test_tools_builtin.py:132-193]()*

---

## 4. Model Context Protocol (MCP) Integration

The MCP integration enables `llama-server` to connect to external Model Context Protocol servers (using Cursor-compatible `mcpServers` JSON configurations) [tools/server/server-mcp.h:16-30]().

### Core Components
- `server_mcp_server_config`: Parses JSON configurations containing command paths, arguments, environment variables, working directories, and timeout parameters [tools/server/server-mcp.h:19-30]().
- `server_mcp_transport`: Abstract base class managing JSON-RPC 2.0 session handshakes, request ID correlation, and error recovery [tools/server/server-mcp.h:50-89]().
- `server_mcp_stdio`: Concrete transport implementation spawning child processes over standard input/output using newline-delimited JSON (NDJSON) framing [tools/server/server-mcp.h:95-127]().
- `server_mcp`: Manager class responsible for lazy server (re)spawning, dead-server cooldown tracking, and unified tool registry maintenance [tools/server/server-mcp.h:133-177]().

### Transport Pumping and Framing
Child process stdout is asynchronously read and parsed into NDJSON lines using non-blocking polling (`poll()` on POSIX or `PeekNamedPipe()` on Windows) to prevent deadlocks during server shutdown or stream stalls [tools/server/server-mcp.cpp:27-130](). Tools exposed by MCP servers are registered under a compound naming scheme (`<server>_<tool>`) [tools/server/tests/unit/test_mcp_servers.py:48-76]().

```mermaid
graph TD
    ServerMcp["server_mcp manager"] -->|"spawns"| StdioTransport["server_mcp_stdio"]
    StdioTransport -->|"writer thread"| StdinPipe["Child Process STDIN (JSON-RPC)"]
    ChildProc["External MCP Server"] -->|"stdout (NDJSON)"| ReaderThread["mcp_pump_ndjson loop"]
    ReaderThread -->|"from_server queue"| TransportBase["server_mcp_transport"]
    TransportBase -->|"correlate id & result"| ToolHandler["POST /tools Handler"]
```
*Sources: [tools/server/server-mcp.h:19-177](), [tools/server/server-mcp.cpp:27-130]()*

---

## 5. Frontend and Store Integration

The Svelte-based Web UI aggregates server-provided tools, browser-side utilities, and external MCP tool definitions into a unified runtime store (`ToolsStore`) [tools/ui/src/lib/stores/tools.svelte.ts:41-113](). 

`ToolsStore` maintains per-tool enablement toggles, handles category filtering, and normalizes tool definitions into OpenAI-compatible formats (`OpenAIToolDefinition`) consumed by agentic chat loops [tools/ui/src/lib/stores/tools.svelte.ts:55-113]().

```mermaid
graph TD
    ServerToolsList["Server /tools endpoint"] --> ToolsStore["ToolsStore (tools.svelte.ts)"]
    BrowserToolsList["Browser built-in tools"] --> ToolsStore
    MCPStore["mcpStore (Active MCP Servers)"] --> ToolsStore
    ToolsStore -->|"allTools / allToolDefinitions"| AgentLoop["Agentic Chat Loop / LLM Context"]
```
*Sources: [tools/ui/src/lib/stores/tools.svelte.ts:41-113]()*

---

# Page: Model Pipeline

# Model Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-openvino.yml](.github/workflows/build-openvino.yml)
- [ci/run.sh](ci/run.sh)
- [conversion/base.py](conversion/base.py)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-model.h](src/llama-model.h)

</details>



## Purpose and Scope

This page outlines the model lifecycle in `llama.cpp`: obtaining model files, converting supported HuggingFace models to GGUF via `conversion/base.py`, optionally preparing lower-precision output, and loading the resulting model in the runtime (`src/llama-model.h`). It is a parent-page overview; for complete implementation details, see [GGUF File Format](#7.1), [Model Conversion from HuggingFace](#7.2), [Quantization Techniques](#7.3), and [Model Acquisition and Management](#7.4).

Sources: [conversion/base.py:83-142](), [src/llama-model.h:1-24]()

---

## Pipeline Overview

A typical path starts with a local model directory or a HuggingFace repository identifier. The conversion pipeline utilizes `ModelBase` subclasses in `conversion/base.py` to parse hyperparameters and map tensors before writing out standardized GGUF structures. GGUF output is then available for runtime loading [src/llama-model.h:18-21](), with quantization as an optional preparation step. For details, see [Model Acquisition and Management](#7.4), [Model Conversion from HuggingFace](#7.2), and [Quantization Techniques](#7.3).

### Model lifecycle: concepts mapped to code

Title: "ModelLifecycleDataflow"
```mermaid
flowchart LR
    A["ModelSource: local directory or HuggingFace repository"] --> B["convert_hf_to_gguf.py: parse_args"]
    B --> C["conversion/base.py: ModelBase and architecture selection"]
    C --> D["TensorNameMap: source tensor names to model tensor types"]
    D --> E["GGUFWriter: metadata and tensor output"]
    E --> F["Optional quantization stage"]
    E --> G["GGUF runtime loading"]
    F --> G
    G --> H["llama_model: architecture-specific model implementation"]
```

Sources: [conversion/base.py:83-142](), [src/llama-model.h:18-21]()

### Conversion and runtime: code entities

Title: "ConversionAndRuntimeCodeDispatch"
```mermaid
flowchart TB
    HF["HuggingFace model configuration and tensors"] --> DETECT["get_model_architecture"]
    DETECT --> CLASS["get_model_class"]
    CLASS --> BASE["ModelBase"]
    BASE --> MAP["TensorNameMap"]
    MAP --> WRITER["GGUFWriter"]
    WRITER --> META["Metadata and Tensors"]
    META --> ARCH["general.architecture"]
    ARCH --> ENUM["llm_type"]
    ENUM --> DISPATCH["llama_model"]
    DISPATCH --> IMPL["Model implementation subclass in src/models/"]
```

Sources: [conversion/base.py:83-181](), [src/llama-model.h:22-164]()

---

## Acquisition and Conversion

The conversion scripts accept a model directory or a remote HuggingFace repository name. Options include output type, split limits, and specialized exports. The conversion module hierarchy [conversion/base.py:83-142]() provides architecture selection and model classes (`ModelBase`), while tensor-name mappings connect source framework names to standardized model tensor categories. For details, see [Model Acquisition and Management](#7.4) and [Model Conversion from HuggingFace](#7.2).

| Pipeline concern | Code entity | Role |
|---|---|---|
| Input model | `dir_model` parameter [conversion/base.py:90]() | Accepts a local directory or repository path. |
| Remote input | `remote_hf_model_id` [conversion/base.py:105]() | Enables remote safetensors/config loading. |
| Architecture conversion | `ModelBase` [conversion/base.py:83]() | Base class for model conversion logic. |
| Tensor mapping | `tensor_map` [conversion/base.py:113]() | Holds source-name mappings for model tensors. |
| Output | `GGUFWriter` [conversion/base.py:100]() | Manages GGUF metadata, tensors, and shards. |

Sources: [conversion/base.py:83-142]()

---

## GGUF Output and Runtime Loading

GGUF provides a shared handoff between conversion and runtime loading [src/llama-model.h:18-21](). The format encodes binary structures, metadata key-values, and tensor storage with strict alignment rules. In the runtime, model definitions (`llm_type` [src/llama-model.h:23-163](), `llama_layer_posnet` [src/llama-model.h:172-205](), etc.) deserialize these structures into execution-ready memory layouts. For details, see [GGUF File Format](#7.1).

Sources: [src/llama-model.h:23-205]()

---

## Quantization

Conversion supports various output tensor types and precisions, which can be further optimized via quantization tools. Quantization reduces memory bandwidth requirements and model footprint, balancing performance and accuracy tradeoffs. Quantization workflows, imatrix generation, and quality metrics are covered in [Quantization Techniques](#7.3).

Sources: [conversion/base.py:127-138]()

---

## Architecture and Tokenizer Compatibility

The runtime associates GGUF architecture headers with internal model structures [src/llama-model.h:23-163](). Tokenization, vocabulary handling, and attention configurations (such as SWA and MLA in `llama_kv_cache` [src/llama-kv-cache.h:20]()) ensure proper context orchestration during inference. For details on architecture conversion, see [Model Conversion from HuggingFace](#7.2); for GGUF metadata and vocabulary details, see [GGUF File Format](#7.1).

Sources: [src/llama-kv-cache.h:20-120](), [src/llama-model.h:23-163]()

---

## Child Pages

- [GGUF File Format](#7.1) — Binary structure, metadata key-values, tensor storage, alignment, endianness, and `gguf-py` scripts.
- [Model Conversion from HuggingFace](#7.2) — Converter architecture (`ModelBase`), tensor mapping modules, and conversion pipelines.
- [Quantization Techniques](#7.3) — Quantization methods, `llama-quantize`, imatrix generation, and quality/performance tradeoffs.
- [Model Acquisition and Management](#7.4) — HuggingFace downloads, ModelScope integration, GGUF split files, and caching.

Sources: [conversion/base.py:83-115](), [src/llama-model.h:1-21]()

---

# Page: GGUF File Format

# GGUF File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-openvino.yml](.github/workflows/build-openvino.yml)
- [ci/run.sh](ci/run.sh)
- [conversion/base.py](conversion/base.py)
- [conversion/qwen.py](conversion/qwen.py)
- [conversion/qwen4exp.py](conversion/qwen4exp.py)
- [gguf-py/gguf/constants.py](gguf-py/gguf/constants.py)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-model.cpp](src/llama-model.cpp)
- [src/llama-model.h](src/llama-model.h)
- [src/models/qwen35.cpp](src/models/qwen35.cpp)

</details>



## Purpose and Scope

This page describes the GGUF binary layout and the code entities exposed by the cited implementation: the header, metadata key-value pairs (KVs), tensor descriptors and data, alignment, endianness handling, the Python reader, and utility scripts. It also connects model conversion and model loading to GGUF’s metadata and tensor conventions. [ggml/include/gguf.h:1-30](), [ggml/src/gguf.cpp:94-109](), [gguf-py/gguf/gguf_reader.py:1-41](), [conversion/base.py:127-158](), [src/models/qwen35.cpp:33-52]()

Sources: [ggml/include/gguf.h:1-30](), [ggml/src/gguf.cpp:94-109](), [gguf-py/gguf/gguf_reader.py:1-41](), [conversion/base.py:127-158](), [src/models/qwen35.cpp:33-52]()

---

## File Structure Overview

GGUF files store a header, metadata KVs, tensor descriptors, and an optional aligned tensor-data blob. Strings are encoded as a `uint64_t` length followed by string bytes without a terminating NUL. The format header defines version 3 and a default alignment of 32 bytes. [ggml/include/gguf.h:1-46](), [gguf-py/gguf/constants.py:10-14]()

| Region | Contents |
|---|---|
| Header | Magic, version, tensor count, and KV count |
| Metadata | Key, value type, and scalar or array value |
| Tensor descriptors | Tensor name, dimension count and sizes, type, and data offset |
| Tensor data | Optional binary tensor-data blob, aligned according to the file alignment |

Sources: [ggml/include/gguf.h:1-30]()

### GGUF File Binary Layout

```mermaid
graph TD
    File["GGUF file"]
    Header["Header: magic, version, tensor count, KV count"]
    Metadata["Typed metadata KVs"]
    TensorInfo["Tensor descriptors"]
    Padding["Alignment padding"]
    Blob["Optional tensor data blob"]
    File --> Header
    Header --> Metadata
    Metadata --> TensorInfo
    TensorInfo --> Padding
    Padding --> Blob
```

Sources: [ggml/include/gguf.h:1-30]()

### Mapping Format Concepts to C++ Entities

```mermaid
graph LR
    HeaderConcept["Header and counts"]
    MetadataConcept["Metadata KV values"]
    DescriptorConcept["Tensor descriptors"]
    DataConcept["Tensor data offsets"]
    Context["gguf_context"]
    KV["gguf_kv"]
    TensorInfo["gguf_tensor_info"]
    HeaderConcept --> Context
    MetadataConcept --> KV
    DescriptorConcept --> TensorInfo
    DataConcept --> TensorInfo
    DataConcept --> Context
```

Sources: [ggml/src/gguf.cpp:133-140](), [ggml/src/gguf.cpp:214-226]()

### Conversion and Loading: Natural Language to Code Entities

Conversion maps a source checkpoint and its parameters into a `GGUFWriter` output; model loading then interprets metadata and resolves tensor names into model tensors. The shown `ModelBase` stores endianness settings and a `gguf_writer`, while the Qwen 3.5 loader requests architecture parameters and constructs named tensors through `llama_model_loader`. [conversion/base.py:83-113](), [conversion/base.py:127-180](), [src/models/qwen35.cpp:4-23](), [src/models/qwen35.cpp:33-52]()

```mermaid
graph LR
    Source["HuggingFace checkpoint"]
    ModelBase["conversion/base.py:ModelBase"]
    Parameters["set_gguf_parameters"]
    Writer["gguf_writer:GGUFWriter"]
    File["GGUF file"]
    Loader["llama_model_loader"]
    HParams["load_arch_hparams"]
    TensorLoad["load_arch_tensors"]
    Model["llama_model"]
    Source --> ModelBase
    ModelBase --> Parameters
    Parameters --> Writer
    Writer --> File
    File --> Loader
    Loader --> HParams
    Loader --> TensorLoad
    HParams --> Model
    TensorLoad --> Model
```

Sources: [conversion/base.py:83-113](), [conversion/base.py:127-180](), [src/models/qwen35.cpp:4-23](), [src/models/qwen35.cpp:33-52]()

---

## Header Section

The header starts with the four-byte magic string `"GGUF"`, followed by the version and two counts: the number of tensors and the number of metadata KVs. The format documentation gives the counts as `int64_t`; the Python reader reads the pair as two `uint64_t` values. [ggml/include/gguf.h:1-8](), [gguf-py/gguf/gguf_reader.py:169-177]()

| Field | Representation | Notes |
|---|---|---|
| Magic | 4 bytes | `"GGUF"`; `GGUF_MAGIC` is defined in the public header |
| Version | `uint32_t` | Version 3 |
| Tensor count | 64-bit count | Number of tensor descriptors |
| KV count | 64-bit count | Number of metadata entries |

The Python reader validates the magic and accepts only versions listed in `READER_SUPPORTED_VERSIONS`, shown as `[2, GGUF_VERSION]`. It also rejects tensor and KV counts greater than `GGUF_MAX_ARRAY_ELEMENTS`. [ggml/include/gguf.h:41-46](), [gguf-py/gguf/gguf_reader.py:35-42](), [gguf-py/gguf/gguf_reader.py:137-177]()

Sources: [ggml/include/gguf.h:1-8](), [ggml/include/gguf.h:41-46](), [gguf-py/gguf/gguf_reader.py:35-42](), [gguf-py/gguf/gguf_reader.py:137-177]()

---

## KV Metadata Section

Each metadata entry consists of a string key, a value-type tag, and a value. For arrays, the encoding includes the array element type, element count, and binary representation of each element. The public format header documents strings as a `uint64_t` byte length followed by string bytes, without a NUL terminator; booleans are stored as `int8_t`. [ggml/include/gguf.h:8-16](), [ggml/include/gguf.h:26-30]()

The C++ implementation represents each entry as `gguf_kv`. Its fields include a key, an `is_array` flag, a `gguf_type`, binary `data` for non-string values, and `data_string` for string values. Constructors shown in the source handle scalar and vector values, including strings. [ggml/src/gguf.cpp:133-171]()

### Metadata Key Conventions

The Python constants define general-purpose keys for architecture, quantization version, alignment, file type, authorship and provenance, and recommended sampling parameters. Architecture-dependent parameter keys use an `{arch}` prefix, including vocabulary size, context length, embedding length, block count, and feed-forward dimensions. [gguf-py/gguf/constants.py:21-45](), [gguf-py/gguf/constants.py:47-102](), [gguf-py/gguf/constants.py:108-135]()

Examples include `general.architecture`, `general.alignment`, `general.quantization_version`, `{arch}.context_length`, and `{arch}.block_count`. The constants define names and conventions; they do not imply that every file contains every key. [gguf-py/gguf/constants.py:21-28](), [gguf-py/gguf/constants.py:108-116]()

Sources: [gguf-py/gguf/constants.py:21-45](), [gguf-py/gguf/constants.py:47-102](), [gguf-py/gguf/constants.py:108-135]()

### Supported Metadata Value Types

`gguf_type` defines 13 values. Fixed-width scalar sizes are provided by `GGUF_TYPE_SIZE`; strings and arrays have no single fixed size in that map. [ggml/include/gguf.h:52-68](), [ggml/src/gguf.cpp:94-109]()

| Enum | C++ value type shown | Size |
|---|---|---:|
| `GGUF_TYPE_UINT8` | `uint8_t` | 1 byte |
| `GGUF_TYPE_INT8` | `int8_t` | 1 byte |
| `GGUF_TYPE_UINT16` | `uint16_t` | 2 bytes |
| `GGUF_TYPE_INT16` | `int16_t` | 2 bytes |
| `GGUF_TYPE_UINT32` | `uint32_t` | 4 bytes |
| `GGUF_TYPE_INT32` | `int32_t` | 4 bytes |
| `GGUF_TYPE_FLOAT32` | `float` | 4 bytes |
| `GGUF_TYPE_BOOL` | `bool` | Stored as `int8_t` |
| `GGUF_TYPE_STRING` | `std::string` | Variable |
| `GGUF_TYPE_ARRAY` | — | Variable |
| `GGUF_TYPE_UINT64` | `uint64_t` | 8 bytes |
| `GGUF_TYPE_INT64` | `int64_t` | 8 bytes |
| `GGUF_TYPE_FLOAT64` | `double` | 8 bytes |

The C++ `gguf_kv::get_ne()` reports the number of values and asserts that a scalar contains exactly one value. `get_val<T>()` checks that the requested C++ type corresponds to the stored GGUF type and that the requested index is present. `cast()` changes the type tag after checking the data size against the new type size. [ggml/src/gguf.cpp:181-211]()

Sources: [ggml/include/gguf.h:26-28](), [ggml/include/gguf.h:52-68](), [ggml/src/gguf.cpp:94-109](), [ggml/src/gguf.cpp:133-211]()

### Metadata APIs and Code Entities

The C API exposes functions to find keys, inspect scalar and array types, retrieve typed scalar values, access array data, and retrieve string values. `gguf_context` holds the version, KV vector, tensor-info vector, alignment, and data offset in the shown implementation. [ggml/include/gguf.h:94-126](), [ggml/src/gguf.cpp:219-226]()

```mermaid
graph LR
    Key["Metadata key"]
    Type["gguf_type"]
    Value["Scalar or array value"]
    Context["gguf_context"]
    KV["gguf_kv"]
    Find["gguf_find_key"]
    GetType["gguf_get_kv_type"]
    GetValue["gguf_get_val_*"]
    GetArray["gguf_get_arr_data"]
    Key --> KV
    Type --> KV
    Value --> KV
    KV --> Context
    Context --> Find
    Context --> GetType
    Context --> GetValue
    Context --> GetArray
```

Sources: [ggml/include/gguf.h:94-126](), [ggml/src/gguf.cpp:133-211](), [ggml/src/gguf.cpp:219-226]()

### Metadata Handling in `gguf-py`

`GGUFReader` uses a NumPy memory map for the input file, tracks fields in an ordered mapping, and exposes field contents through `ReaderField.contents()`. `ReaderField` records an offset, name, parts, data indices, and types; its `contents()` method handles scalar values, strings, and arrays. [gguf-py/gguf/gguf_reader.py:44-102](), [gguf-py/gguf/gguf_reader.py:116-139]()

The package README lists tools for dumping metadata, setting metadata, copying files with metadata changes, converting endianness, and editing through a GUI. [gguf-py/README.md:19-33]()

#### Reader and metadata-copy flow

```mermaid
graph LR
    File["GGUF file"]
    Reader["GGUFReader"]
    Fields["ReaderField entries"]
    Contents["ReaderField.contents"]
    Dump["gguf_dump.py"]
    Copy["gguf_new_metadata.py"]
    Writer["GGUFWriter"]
    Output["Output GGUF"]
    File --> Reader
    Reader --> Fields
    Fields --> Contents
    Contents --> Dump
    Reader --> Copy
    Copy --> Writer
    Writer --> Output
```

Sources: [gguf-py/gguf/gguf_reader.py:44-102](), [gguf-py/gguf/gguf_reader.py:116-139](), [gguf-py/gguf/scripts/gguf_dump.py:30-66](), [gguf-py/gguf/scripts/gguf_new_metadata.py:45-100]()

The shown metadata-copy script copies existing fields except for virtual fields and fields it suppresses, applies requested removals or replacements, adds new values, then writes the header, KV data, tensor-info data, and tensor data through `GGUFWriter`. [gguf-py/gguf/scripts/gguf_new_metadata.py:45-83](), [gguf-py/gguf/scripts/gguf_new_metadata.py:84-100]()

Sources: [gguf-py/gguf/gguf_reader.py:44-102](), [gguf-py/gguf/gguf_reader.py:116-139](), [gguf-py/gguf/scripts/gguf_dump.py:30-66](), [gguf-py/gguf/scripts/gguf_new_metadata.py:45-100](), [gguf-py/README.md:19-33]()

---

## Tensor Info Section

Each tensor descriptor contains a tensor name, dimension count, dimension sizes, tensor data type, and a 64-bit offset into the tensor-data blob. The C++ `gguf_tensor_info` contains an embedded `ggml_tensor` for equivalent tensor information and an `offset` documented as relative to the start of `data`. [ggml/include/gguf.h:17-24](), [ggml/src/gguf.cpp:214-217]()

The public API includes functions to find tensors by name and retrieve tensor offsets, names, dimensions, types, and sizes. [ggml/include/gguf.h:128-135]()

| Descriptor field | Meaning |
|---|---|
| Name | Tensor identifier |
| Dimension count | Number of dimensions |
| Dimensions | Size of each dimension |
| Type | `ggml_type` describing tensor elements |
| Offset | Byte offset relative to the tensor-data blob |

Sources: [ggml/include/gguf.h:17-24](), [ggml/include/gguf.h:128-135](), [ggml/src/gguf.cpp:214-217]()

### Tensor Names, Dimensions, and Model Loading

The model-specific loader requests tensors using names produced by `tn(...)` and shapes derived from model hyperparameters. For example, `llama_model_qwen35::load_arch_tensors` requests the token embedding with shape `{n_embd, n_vocab}` and output tensors with architecture-specific names. This connects GGUF tensor descriptors to the names and shapes expected by model-loading code. [src/models/qwen35.cpp:33-52]()

Conversion may transform source tensor names, shapes, or groupings before writing GGUF. The Qwen 2 MoE converter documents the reversed dimension convention between PyTorch and GGML and splits a combined `gate_up_proj` tensor into separate gate and up tensors. [conversion/qwen.py:106-131]()

Sources: [src/models/qwen35.cpp:33-52](), [conversion/qwen.py:106-131]()

---

## Tensor Data Section and Alignment

The tensor data blob is optional and follows the tensor descriptors. Tensor offsets are relative to the beginning of that blob and must be multiples of the file alignment. The `gguf_context` stores an `alignment` value initialized to `GGUF_DEFAULT_ALIGNMENT` and an `offset` for the data’s location in the file. [ggml/include/gguf.h:17-24](), [ggml/include/gguf.h:29-30](), [ggml/include/gguf.h:44-46](), [ggml/src/gguf.cpp:214-226]()

The special metadata key `general.alignment` can specify alignment; otherwise the format default is 32 bytes. The public API provides `gguf_get_alignment()` and `gguf_get_data_offset()`. The header documents that the data offset is padded to the alignment if and only if the context contains at least one tensor. [ggml/include/gguf.h:29-30](), [ggml/include/gguf.h:44-46](), [ggml/include/gguf.h:94-97](), [gguf-py/gguf/constants.py:10-14](), [gguf-py/gguf/constants.py:21-28]()

Sources: [ggml/include/gguf.h:17-30](), [ggml/include/gguf.h:44-46](), [ggml/include/gguf.h:94-97](), [gguf-py/gguf/constants.py:10-14](), [gguf-py/gguf/constants.py:21-28]()

---

## Endianness and Cross-Platform Compatibility

The Python reader checks the magic, reads the version, and uses a version-field heuristic to detect a file whose byte order is opposite to the host. It records `byte_order` as either `'I'` (same as host) or `'S'` (swapped), and sets `endianess` accordingly. The shown reader supports versions 2 and `GGUF_VERSION`. [gguf-py/gguf/gguf_reader.py:35-42](), [gguf-py/gguf/gguf_reader.py:116-118](), [gguf-py/gguf/gguf_reader.py:137-165]()

`gguf_convert_endian.py` checks whether tensor types are supported before conversion. It byte-swaps metadata field parts, then handles tensor data according to type: quantized tensor formats use `byteswap_tensors` entries describing byte offsets and widths within quantization blocks; `BF16` is viewed as `uint16`; other handled tensor data is byteswapped directly. The script can perform a dry run; otherwise it requests explicit confirmation before modifying the file and flushes the mapped data afterward. [gguf-py/gguf/scripts/gguf_convert_endian.py:22-43](), [gguf-py/gguf/scripts/gguf_convert_endian.py:46-117]()

The endian utility supports `big`, `little`, and `native` as requested output orders. Its CLI opens the model read-only for dry runs and read/write otherwise. [gguf-py/gguf/scripts/gguf_convert_endian.py:120-142]()

The converter’s `ModelBase` accepts `is_big_endian`, stores it, and selects `gguf.GGUFEndian.BIG` or `gguf.GGUFEndian.LITTLE` for the writer configuration. [conversion/base.py:127-158]()

Sources: [gguf-py/gguf/gguf_reader.py:35-42](), [gguf-py/gguf/gguf_reader.py:116-118](), [gguf-py/gguf/gguf_reader.py:137-165](), [gguf-py/gguf/scripts/gguf_convert_endian.py:22-43](), [gguf-py/gguf/scripts/gguf_convert_endian.py:46-117](), [gguf-py/gguf/scripts/gguf_convert_endian.py:120-142](), [conversion/base.py:127-158]()

---

## The `gguf-py` Python Library and Scripts

`gguf-py` is a Python package for writing GGUF binary files. Its README identifies `convert_hf_to_gguf.py` as an example of usage and documents installation using `pip install gguf`; the optional `gui` extra enables the visual editor. [gguf-py/README.md:1-16]()

| Tool or API | Role shown in the supplied files |
|---|---|
| `GGUFReader` | Memory-maps and reads a GGUF file, exposing fields and tensors |
| `ReaderField` | Represents a field with offset, parts, data indices, and types |
| `ReaderTensor` | Represents tensor name, type, shape, element count, byte count, offset, data, and associated field |
| `gguf_dump.py` | Prints metadata and tensor information, with JSON output support |
| `gguf_new_metadata.py` | Copies a GGUF file while adding, modifying, or removing metadata |
| `gguf_convert_endian.py` | Converts file byte order, subject to supported tensor types |
| `gguf_editor_gui.py` | GUI code imports `GGUFReader`, `GGUFWriter`, and metadata types; the README describes the GUI as an editor/viewer |
| `examples/reader.py` | Example that prints KV entries and tensor details |

Sources: [gguf-py/gguf/gguf_reader.py:44-113](), [gguf-py/gguf/gguf_reader.py:116-139](), [gguf-py/gguf/scripts/gguf_dump.py:30-66](), [gguf-py/gguf/scripts/gguf_new_metadata.py:45-100](), [gguf-py/gguf/scripts/gguf_convert_endian.py:22-43](), [gguf-py/gguf/scripts/gguf_editor_gui.py:24-47](), [gguf-py/examples/reader.py:11-41](), [gguf-py/README.md:19-33]()

### Inspection and modification flow

```mermaid
graph LR
    User["Inspection or metadata update"]
    Dump["gguf_dump.py"]
    Example["examples/reader.py"]
    Editor["gguf_editor_gui.py"]
    NewMetadata["gguf_new_metadata.py"]
    Endian["gguf_convert_endian.py"]
    Reader["GGUFReader"]
    Writer["GGUFWriter"]
    File["GGUF file"]
    User --> Dump
    User --> Example
    User --> Editor
    User --> NewMetadata
    User --> Endian
    Dump --> Reader
    Example --> Reader
    Editor --> Reader
    NewMetadata --> Reader
    NewMetadata --> Writer
    Endian --> Reader
    Reader --> File
    Writer --> File
```

Sources: [gguf-py/gguf/gguf_reader.py:116-139](), [gguf-py/gguf/scripts/gguf_dump.py:16-18](), [gguf-py/gguf/scripts/gguf_new_metadata.py:18-20](), [gguf-py/gguf/scripts/gguf_new_metadata.py:45-100](), [gguf-py/gguf/scripts/gguf_convert_endian.py:17-18](), [gguf-py/gguf/scripts/gguf_editor_gui.py:24-30](), [gguf-py/examples/reader.py:8-22]()

Sources: [gguf-py/README.md:1-33](), [gguf-py/gguf/gguf_reader.py:44-139](), [gguf-py/gguf/scripts/gguf_dump.py:30-66](), [gguf-py/gguf/scripts/gguf_new_metadata.py:45-100](), [gguf-py/gguf/scripts/gguf_convert_endian.py:22-43](), [gguf-py/gguf/scripts/gguf_editor_gui.py:24-47](), [gguf-py/examples/reader.py:11-41]()

---

## Testing and Validation

`tests/test-gguf.cpp` defines handcrafted malformed-file cases covering header magic and version, tensor and KV counts, KV key and type conditions, duplicate keys, tensor names and shapes, tensor types and offsets, alignment, and insufficient or overflowing tensor data. The test file also defines successful cases and custom-alignment cases. [tests/test-gguf.cpp:15-58]()

The shown test declarations establish validation coverage categories; they do not, by themselves, specify the precise validation implementation or all expected error behavior. [tests/test-gguf.cpp:15-58]()

Sources: [tests/test-gguf.cpp:15-58]()

---

## Summary

GGUF lays out a header, typed metadata KVs, tensor descriptors, and an optional aligned tensor-data blob. The C header defines format constants, type tags, and a public API for accessing metadata and tensors. The C++ implementation uses `gguf_kv`, `gguf_tensor_info`, and `gguf_context` as internal representations. `gguf-py` supplies a memory-mapped reader and utilities for inspection, metadata updates, and byte-order conversion. Conversion code configures writer endianness and emits architecture-specific metadata and tensors that model-loading code consumes. [ggml/include/gguf.h:1-30](), [ggml/include/gguf.h:41-68](), [ggml/include/gguf.h:94-135](), [ggml/src/gguf.cpp:133-226](), [gguf-py/gguf/gguf_reader.py:44-139](), [gguf-py/README.md:19-33](), [conversion/base.py:127-180](), [src/models/qwen35.cpp:4-52]()

Sources: [ggml/include/gguf.h:1-30](), [ggml/include/gguf.h:41-68](), [ggml/include/gguf.h:94-135](), [ggml/src/gguf.cpp:133-226](), [gguf-py/gguf/gguf_reader.py:44-139](), [gguf-py/README.md:19-33](), [conversion/base.py:127-180](), [src/models/qwen35.cpp:4-52]()

---

# Page: Model Conversion from HuggingFace

# Model Conversion from HuggingFace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devops/nix/python-scripts.nix](.devops/nix/python-scripts.nix)
- [.github/workflows/build-openvino.yml](.github/workflows/build-openvino.yml)
- [.github/workflows/python-type-check.yml](.github/workflows/python-type-check.yml)
- [ci/run.sh](ci/run.sh)
- [conversion/base.py](conversion/base.py)
- [conversion/beam.py](conversion/beam.py)
- [conversion/bert.py](conversion/bert.py)
- [conversion/chatglm.py](conversion/chatglm.py)
- [conversion/deepseek.py](conversion/deepseek.py)
- [conversion/deepseek41.py](conversion/deepseek41.py)
- [conversion/dots3.py](conversion/dots3.py)
- [conversion/dream.py](conversion/dream.py)
- [conversion/glm.py](conversion/glm.py)
- [conversion/hunyuan.py](conversion/hunyuan.py)
- [docs/speculative.md](docs/speculative.md)
- [requirements/requirements-all.txt](requirements/requirements-all.txt)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-model.h](src/llama-model.h)

</details>



## Purpose and Scope

This page describes the HuggingFace-to-GGUF conversion architecture implemented in `convert_hf_to_gguf.py`, the `ModelBase` class hierarchy within the `conversion/` package, tensor mapping, modular architecture handlers (such as `conversion/beam.py`, `conversion/dream.py`, and `conversion/deepseek.py`), output splitting, and Python environment dependency configurations (`requirements/requirements-all.txt`, `.devops/nix/python-scripts.nix`) [conversion/base.py:83-181] [conversion/beam.py:13-16] [conversion/dream.py:11-14] [conversion/deepseek.py:20-22] [requirements/requirements-all.txt:1-18] [.devops/nix/python-scripts.nix:1-26].

For GGUF format binary details, see section [7.1](). For downstream quantization techniques applied after conversion, see section [7.3]().

Sources: [conversion/base.py:83-181](), [conversion/beam.py:13-16](), [conversion/dream.py:11-14](), [conversion/deepseek.py:20-22](), [requirements/requirements-all.txt:1-17](), [.devops/nix/python-scripts.nix:1-26]()

---

## System Overview and Entry Point

The conversion pipeline begins with `convert_hf_to_gguf.py`, which loads HuggingFace model directories or remote repositories, parses configuration metadata (`config.json`), resolves the model architecture via `conversion` package hooks, and instantiates the appropriate subclass of `ModelBase` [conversion/base.py:83-181].

### Conversion Dispatch Architecture

```mermaid
flowchart TD
    CLI["convert_hf_to_gguf.py"] --> ParseArgs["parse_args()"]
    ParseArgs --> LoadConfig["AutoConfig.from_pretrained()"]
    LoadConfig --> GetArch["get_model_architecture()"]
    GetArch --> GetClass["get_model_class()"]
    GetClass --> ModelInst["ModelBase.__init__()"]
    ModelInst --> IdxTensors["index_tensors()"]
    IdxTensors --> WriteGGUF["GGUFWriter"]
```

Sources: [conversion/base.py:83-181]()

---

## ModelBase Hierarchy and Conversion Modules

The base class `ModelBase` defined in `conversion/base.py` enforces initialization guards, manages hyperparameter dictionaries (`self.hparams`), and handles lazy tensor loading via PyTorch/Safetensors [conversion/base.py:83-181]. Specialized model architectures inherit from `ModelBase` or `TextModel` / `MmprojModel` and register themselves using decorators [conversion/base.py:83-87].

### Concrete Architecture Implementations

- **BeamModel (`conversion/beam.py`)**: Implements `BeamForCausalLM` architectures (`gguf.MODEL_ARCH.BEAM`), handling sliding attention configurations and MoE expert tensor stacking [conversion/beam.py:13-16] [conversion/beam.py:108-127].
- **DreamModel (`conversion/dream.py`)**: Implements `DreamModel` (`gguf.MODEL_ARCH.DREAM`), configuring non-causal attention for diffusion language models and mask token IDs [conversion/dream.py:11-14] [conversion/dream.py:64-70].
- **DeepseekOCRVisionModel (`conversion/deepseek.py`)**: Implements multimodal projection (`MmprojModel`) for `DeepseekOCRForCausalLM` with custom vision encoder configurations and projector scale factor computations [conversion/deepseek.py:20-22] [conversion/deepseek.py:30-58].

### Model Conversion Class Hierarchy

```mermaid
classDiagram
    class ModelBase {
        +dict hparams
        +dict model_tensors
        +gguf.GGUFWriter gguf_writer
        +__init__()
        +index_tensors()
        +set_gguf_parameters()
        +modify_tensors()
    }
    class TextModel {
        +set_vocab()
    }
    class MmprojModel {
        +clip_projector_type
    }
    class BeamModel {
        +MODEL_ARCH model_arch
        +prepare_tensors()
    }
    class DreamModel {
        +MODEL_ARCH model_arch
    }
    class DeepseekModel {
        +MODEL_ARCH model_arch
    }
    ModelBase <|-- TextModel
    ModelBase <|-- MmprojModel
    TextModel <|-- BeamModel
    TextModel <|-- DreamModel
    TextModel <|-- DeepseekModel
```

Sources: [conversion/base.py:83-181](), [conversion/beam.py:13-16](), [conversion/dream.py:11-14](), [conversion/deepseek.py:20-22]()

---

## Tensor Mapping and Transformations

During conversion, tensors undergo renaming, transposition, and optional fusions. `ModelBase` provides hooks like `modify_tensors()` and `filter_tensors()` to manipulate weights before they are written to disk [conversion/beam.py:92-130] [conversion/dream.py:72-74].

For example, `BeamModel` collects distributed expert tensors (`gate_proj`, `up_proj`, `down_proj`) across expert IDs and stacks them into unified tensors per layer before passing them to the superclass [conversion/beam.py:110-127]. Fusions such as `--fuse-gate-up-exps` and `--fuse-qkv` combine individual projection weight buffers into single contiguous tensors to match runtime expectations [conversion/base.py:135-137] [conversion/base.py:163-174].

Sources: [conversion/base.py:135-181](), [conversion/beam.py:92-130]()

---

## Vocabulary and Tokenizer Handling

Tokenization properties (such as vocabulary tokens, token types, pre-tokenizer rules, and special token IDs) are parsed from HuggingFace tokenizer configuration artifacts (`tokenizer.json`, `tokenizer_config.json`, or sentencepiece models). 

Model classes override `set_vocab()` to populate the `gguf_writer` with vocabulary definitions [conversion/beam.py:58-66] [conversion/dream.py:54-59]. For instance, `BeamModel` extracts special tokens like `<|return|>` and registers them as end-of-text tokens using `self.gguf_writer.add_eot_token_id()` [conversion/beam.py:64-66].

Sources: [conversion/beam.py:58-66](), [conversion/dream.py:54-59]()

---

## Requirements and Environment Configuration

Model conversion depends on external Python packages including `torch`, `transformers`, `numpy`, `sentencepiece`, `protobuf`, and `gguf-py` [requirements/requirements-all.txt:1-18] [.devops/nix/python-scripts.nix:12-25].

- **Requirement Files**: `requirements/requirements-all.txt` aggregates sub-requirements including `./requirements-convert_hf_to_gguf.txt` and model-conversion examples [requirements/requirements-all.txt:1-18].
- **Nix Integration**: `.devops/nix/python-scripts.nix` defines the `llama-scripts` Python package derivation for Nix builds, bundling dependencies like `numpy`, `sentencepiece`, `transformers`, `protobuf`, `torchWithoutCuda`, and `gguf-py` [.devops/nix/python-scripts.nix:1-26].

Sources: [requirements/requirements-all.txt:1-17](), [.devops/nix/python-scripts.nix:1-26]()

---

# Page: Quantization Techniques

# Quantization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/imatrix/imatrix.cpp](tools/imatrix/imatrix.cpp)
- [tools/quantize/quantize.cpp](tools/quantize/quantize.cpp)

</details>



## Purpose and Scope

This page describes how `llama.cpp` represents quantized weights, how the `llama-quantize` and `llama-imatrix` tools fit into the model pipeline, and the size, quality, and runtime tradeoffs exposed by the available formats. The implementation details below are limited to the supplied source excerpts. [tools/quantize/quantize.cpp:21-138](), [tools/imatrix/imatrix.cpp:26-93](), [ggml/src/ggml-quants.c:1-229]()

Sources: [tools/quantize/quantize.cpp:21-138](), [tools/imatrix/imatrix.cpp:26-93](), [ggml/src/ggml-quants.c:1-229]()

---

## Quantization Architecture Overview

GGML quantized types represent groups of values using packed quant data and associated scale information. For example, `block_q4_0` holds a half-precision scale and packed 4-bit values; `block_q4_1` adds a half-precision minimum offset. The corresponding reference functions in `ggml-quants.c` convert float rows into those block representations. [ggml/src/ggml-quants.c:110-185]()

The `llama-quantize` tool exposes format selection, optional importance-matrix input, and controls for tensor types and model handling. The supplied excerpts establish the tool’s options and the quantization library’s tensor-category machinery; they do not show the complete tool-to-library call path. [tools/quantize/quantize.cpp:21-32](), [tools/quantize/quantize.cpp:121-138](), [src/llama-quant.cpp:17-41]()

### Data Flow: User Intent to Code Entities

The diagram associates user-facing tasks with the implementation entities visible in the supplied excerpts. It shows the established roles, not an inferred sequence of function calls. [tools/quantize/quantize.cpp:21-32](), [tools/quantize/quantize.cpp:121-138](), [src/llama-quant.cpp:17-41](), [ggml/src/ggml-quants.c:39-72]()

**Diagram: Quantization tool and GGML format entities**

```mermaid
graph TD
    UserTask["Choose a quantization type"]
    QuantCLI["tools/quantize/quantize.cpp"]
    QuantOptions["QUANT_OPTIONS"]
    QuantParams["llama_model_quantize_params"]
    TensorCategories["tensor_category"]
    QuantFunctions["quantize_row_*_ref"]
    GGUFModel["Quantized GGUF model"]

    UserTask --> QuantCLI
    QuantCLI --> QuantOptions
    QuantCLI --> QuantParams
    QuantParams --> TensorCategories
    TensorCategories --> QuantFunctions
    QuantFunctions --> GGUFModel
```

Sources: [tools/quantize/quantize.cpp:21-32](), [tools/quantize/quantize.cpp:34-75](), [tools/quantize/quantize.cpp:121-138](), [src/llama-quant.cpp:17-41](), [src/llama-quant.cpp:182-203](), [ggml/src/ggml-quants.c:39-72]()

---

## Quantization Types and Formats

`tools/quantize/quantize.cpp` defines `QUANT_OPTIONS`, mapping command-line names to `llama_ftype` values and short descriptions. The list includes low-bit integer formats, K-quants, importance formats, ternary formats, floating-point formats, and `COPY`. Aliases such as `Q3_K` and `Q4_K` resolve to their medium variants. [tools/quantize/quantize.cpp:28-75]()

| Format family | Examples in `QUANT_OPTIONS` | Notes visible in the implementation |
|---|---|---|
| Integer and block quantization | `Q1_0`, `Q2_0`, `Q4_0`, `Q4_1`, `Q5_0`, `Q5_1`, `Q8_0` | The list gives nominal bits-per-weight descriptions for some formats. [tools/quantize/quantize.cpp:34-41](), [tools/quantize/quantize.cpp:68-69]() |
| K-quants | `Q2_K`, `Q3_K_S`, `Q3_K_M`, `Q3_K_L`, `Q4_K_S`, `Q4_K_M`, `Q5_K_S`, `Q5_K_M`, `Q6_K` | The tool distinguishes size variants; `Q3_K` and `Q4_K` are aliases for medium variants. [tools/quantize/quantize.cpp:50-68]() |
| Importance formats | `IQ1_S`, `IQ1_M`, `IQ2_XXS`, `IQ2_XS`, `IQ2_S`, `IQ2_M`, `IQ3_XXS`, `IQ3_XS`, `IQ3_S`, `IQ3_M`, `IQ4_NL`, `IQ4_XS` | The descriptions include nominal bits per weight for these formats. [tools/quantize/quantize.cpp:42-47](), [tools/quantize/quantize.cpp:52-61]() |
| Ternary and FP4 formats | `TQ1_0`, `TQ2_0`, `MXFP4_MOE`, `NVFP4` | The option list labels ternary formats and includes MXFP4 MoE; the model loader also recognizes NVFP4. [tools/quantize/quantize.cpp:39-49](), [src/llama-model-loader.cpp:47-50]() |
| Higher-precision and copy modes | `F16`, `BF16`, `F32`, `COPY` | `COPY` is described as copying tensors without quantizing them. [tools/quantize/quantize.cpp:70-75]() |

### Block Layout and Reference Quantization

GGML defines block layouts with a fixed number of values and packed quant fields. The reference implementations illustrate differences between formats:

- `quantize_row_q1_0_ref()` stores a half-precision scale derived from average absolute magnitude and packs each value’s sign into a bit. [ggml/src/ggml-quants.c:39-72]()
- `quantize_row_q2_0_ref()` uses a block maximum as its scale, rounds normalized values into four clamped levels, and packs two bits per value. [ggml/src/ggml-quants.c:74-110]()
- `quantize_row_q4_0_ref()` computes a block scale from the signed maximum-magnitude value and packs 4-bit values. [ggml/src/ggml-quants.c:112-148]()
- `quantize_row_q4_1_ref()` records both a scale and the block minimum, then packs 4-bit values relative to that minimum. [ggml/src/ggml-quants.c:150-185]()
- `quantize_row_q5_0_ref()` stores the high bit separately from the packed nibbles. [ggml/src/ggml-quants.c:187-229]()

Sources: [tools/quantize/quantize.cpp:34-75](), [src/llama-model-loader.cpp:47-50](), [ggml/src/ggml-quants.c:39-229]()

---

## The `llama-quantize` Tool

`tools/quantize/quantize.cpp` documents the command-line usage as an input model path, an optional output model path, a quantization type, and an optional thread count. The tool defines parsing support for names in `QUANT_OPTIONS`, including case-insensitive matching and integer `llama_ftype` values. [tools/quantize/quantize.cpp:34-75](), [tools/quantize/quantize.cpp:82-119](), [tools/quantize/quantize.cpp:121-126]()

### Key Features and Parameters

| Option | Purpose documented by the tool |
|---|---|
| `--imatrix file_name` | Supply an importance matrix for quantization optimizations. [tools/quantize/quantize.cpp:134-138]() |
| `--allow-requantize` | Permit requantizing tensors that are already quantized; the usage text warns this can severely reduce quality compared with quantizing from 16-bit or 32-bit weights. [tools/quantize/quantize.cpp:127-130]() |
| `--leave-output-tensor` | Leave `output.weight` unquantized; the usage text notes the model may be larger and quality may improve, especially when requantizing. [tools/quantize/quantize.cpp:131-134]() |
| `--pure` | Disable K-quant mixtures and quantize all tensors to the same type. [tools/quantize/quantize.cpp:134-135]() |
| `--tensor-type` and related options | The usage text lists tensor-type controls, including output tensor, token embedding, and tensor-type-file options. [tools/quantize/quantize.cpp:121-125]() |

The tool’s format names map to `llama_ftype` values in `QUANT_OPTIONS`. The matching helper accepts a textual name or a numeric value matching an entry’s `ftype`. [tools/quantize/quantize.cpp:28-32](), [tools/quantize/quantize.cpp:34-75](), [tools/quantize/quantize.cpp:92-119]()

### Tensor Categorization

`src/llama-quant.cpp` defines broad `tensor_category` values to avoid repeated tensor-name matching in quantization logic. `tensor_get_category()` recognizes names for embeddings, attention projections, FFN projections, output weights, and other tensors. The helper `category_is_attn_v()` groups `ATTENTION_V`, `ATTENTION_QKV`, and `ATTENTION_KV_B` as attention-value-like categories. [src/llama-quant.cpp:24-41](), [src/llama-quant.cpp:106-163](), [src/llama-quant.cpp:171-176]()

| Category | Name matching or role shown in the source |
|---|---|
| `TOKEN_EMBD` | `token_embd.weight` or `per_layer_token_embd.weight`. [src/llama-quant.cpp:106-109](), [src/llama-quant.cpp:121-127]() |
| `OUTPUT` | `output.weight`. [src/llama-quant.cpp:111-113](), [src/llama-quant.cpp:121-124]() |
| Attention categories | Names matching `attn_qkv`, `attn_qkv_gate`, `attn_kv_b`, `attn_v`, `attn_k`, `attn_q`, and `attn_output`. [src/llama-quant.cpp:128-146]() |
| FFN categories | Names containing `ffn_up`, `ffn_gate`, `ffn_latent`, or `ffn_down`. [src/llama-quant.cpp:147-162]() |
| `OTHER` | The fallback category when no listed name pattern matches. [src/llama-quant.cpp:159-163]() |

The quantization state stores model and parameter references, counters for selected tensor groups, an `has_imatrix` flag, an initial assumption that embeddings are tied, and compiled tensor-type override patterns. [src/llama-quant.cpp:182-204]()

Sources: [tools/quantize/quantize.cpp:28-75](), [tools/quantize/quantize.cpp:82-138](), [src/llama-quant.cpp:17-41](), [src/llama-quant.cpp:106-176](), [src/llama-quant.cpp:182-204]()

---

## Importance Matrix (`imatrix`)

The `llama-imatrix` tool collects per-tensor statistics through `IMatrixCollector`. Its state includes activation and value arrays, counts, dataset information, and synchronization support. The supplied excerpt shows the collector interface for collecting, saving, and loading an importance matrix, as well as helper functions for normalizing tensor names and computing averages and statistics. [tools/imatrix/imatrix.cpp:36-93](), [tools/imatrix/imatrix.cpp:95-112](), [tools/imatrix/imatrix.cpp:150-198]()

### Generation and Use

The tool’s usage text shows calibration input via `-m model.gguf` and `-f some-text.txt`, with an optional output path and output format. It also lists options for chunking, saving frequency, previous matrix inputs, and statistics display. [tools/imatrix/imatrix.cpp:26-34]()

`IMatrixCollector::collect_imatrix()` is the collection interface; `save_imatrix()` and `save_imatrix_legacy()` expose persistence methods, and `load_imatrix()` provides a loading method. [tools/imatrix/imatrix.cpp:69-79]()

For quantization, `--imatrix` is the CLI option for supplying the matrix file. The quantization state includes an `has_imatrix` flag, while the tool defines GGUF metadata keys for the matrix file, dataset, entry count, and chunk count. [tools/quantize/quantize.cpp:77-80](), [tools/quantize/quantize.cpp:134-138](), [src/llama-quant.cpp:182-203]()

### Data Flow: Calibration to Quantization

**Diagram: `tools/imatrix/imatrix.cpp` and `tools/quantize/quantize.cpp` entities**

```mermaid
graph LR
    CalibrationInput["-m model.gguf and -f some-text.txt"]
    ImatrixTool["tools/imatrix/imatrix.cpp"]
    Collector["IMatrixCollector"]
    CollectMethod["IMatrixCollector::collect_imatrix"]
    SaveMethod["IMatrixCollector::save_imatrix"]
    ImatrixFile["Importance matrix file"]
    QuantizeCLI["tools/quantize/quantize.cpp"]
    ImatrixOption["--imatrix file_name"]
    QuantState["quantize_state_impl::has_imatrix"]

    CalibrationInput --> ImatrixTool
    ImatrixTool --> Collector
    Collector --> CollectMethod
    Collector --> SaveMethod
    SaveMethod --> ImatrixFile
    ImatrixFile --> QuantizeCLI
    QuantizeCLI --> ImatrixOption
    ImatrixOption --> QuantState
```

Sources: [tools/imatrix/imatrix.cpp:26-34](), [tools/imatrix/imatrix.cpp:69-93](), [tools/quantize/quantize.cpp:77-80](), [tools/quantize/quantize.cpp:134-138](), [src/llama-quant.cpp:182-203]()

---

## Implementation Details: GGML Quantization Functions

The reference quantizers in `ggml/src/ggml-quants.c` operate on blocks of float input and write packed quantized block structures. They are explicitly described as reference implementations for deterministic model-file creation in the shown Q1 and Q4_0 implementations. [ggml/src/ggml-quants.c:39-40](), [ggml/src/ggml-quants.c:112-114]()

| Function | Shown implementation detail |
|---|---|
| `quantize_row_q1_0_ref()` | Computes average absolute magnitude per block, stores it as a half scale, and encodes signs as bits. [ggml/src/ggml-quants.c:39-72]() |
| `quantize_row_q2_0_ref()` | Uses maximum absolute magnitude as scale and packs clamped, rounded 2-bit codes. [ggml/src/ggml-quants.c:74-110]() |
| `quantize_row_q4_0_ref()` | Selects the signed maximum-magnitude value to derive scale, then packs two 4-bit codes per byte. [ggml/src/ggml-quants.c:112-148]() |
| `quantize_row_q4_1_ref()` | Computes block minimum and maximum, stores scale and minimum, and quantizes relative to the minimum. [ggml/src/ggml-quants.c:150-185]() |
| `quantize_row_q5_0_ref()` | Packs lower bits in nibbles and records the fifth bits in a separate field. [ggml/src/ggml-quants.c:187-229]() |

Sources: [ggml/src/ggml-quants.c:39-229]()

---

## Quality and Performance Tradeoffs

Quantization format selection trades model storage requirements against representational precision. The tool’s option descriptions provide example file sizes and perplexity changes for selected formats, but these figures are tied to the named model examples and are not universal guarantees. [tools/quantize/quantize.cpp:34-75]()

### Example Format Metrics in the Tool

| Format | Tool description example |
|---|---|
| `Q4_0` | `4.34G`, `+0.4685 ppl @ Llama-3-8B`. [tools/quantize/quantize.cpp:37-37]() |
| `Q4_1` | `4.78G`, `+0.4511 ppl @ Llama-3-8B`. [tools/quantize/quantize.cpp:38-38]() |
| `Q4_K_M` | `4.58G`, `+0.1754 ppl @ Llama-3-8B`. [tools/quantize/quantize.cpp:63-64]() |
| `Q5_K_M` | `5.33G`, `+0.0569 ppl @ Llama-3-8B`. [tools/quantize/quantize.cpp:65-67]() |
| `Q8_0` | `7.96G`, `+0.0026 ppl @ Llama-3-8B`. [tools/quantize/quantize.cpp:68-69]() |
| `F16` | `14.00G`, `+0.0020 ppl @ Mistral-7B`. [tools/quantize/quantize.cpp:70-70]() |
| `F32` | `26.00G @ 7B`. [tools/quantize/quantize.cpp:72-72]() |

The `--allow-requantize` warning specifically cautions that requantizing already quantized weights can reduce quality severely compared with quantizing from 16-bit or 32-bit input. `--leave-output-tensor` is documented as a way to retain `output.weight` at the cost of a larger model, potentially improving quality in particular when requantizing. [tools/quantize/quantize.cpp:127-134]()

GGML’s quantization unit tests define error thresholds for multiple classes of quantizers and dot products, including low-bit, binary, ternary, and FP4 cases. These thresholds are test criteria, not model-level quality predictions. [tests/test-quantize-fns.cpp:19-33]()

Sources: [tools/quantize/quantize.cpp:34-75](), [tools/quantize/quantize.cpp:127-138](), [tests/test-quantize-fns.cpp:19-33]()

---

## Additional Diagrams

### Bridging Quantization Format Names to GGML Entities

The format names presented by the tool correspond to `llama_ftype` entries, while the shown GGML reference implementations cover selected formats. The diagram deliberately connects only those names for which both tool entries and implementation declarations are present in the supplied excerpts. [tools/quantize/quantize.cpp:34-41](), [tools/quantize/quantize.cpp:68-69](), [ggml/src/ggml-quants.c:39-185]()

**Diagram: Format names and implementation symbols**

```mermaid
graph TD
    QuantOptions["QUANT_OPTIONS"]
    Q1Name["Q1_0"]
    Q2Name["Q2_0"]
    Q4Name["Q4_0"]
    Q41Name["Q4_1"]
    Q1Fn["quantize_row_q1_0_ref"]
    Q2Fn["quantize_row_q2_0_ref"]
    Q4Fn["quantize_row_q4_0_ref"]
    Q41Fn["quantize_row_q4_1_ref"]

    QuantOptions --> Q1Name --> Q1Fn
    QuantOptions --> Q2Name --> Q2Fn
    QuantOptions --> Q4Name --> Q4Fn
    QuantOptions --> Q41Name --> Q41Fn
```

Sources: [tools/quantize/quantize.cpp:34-41](), [ggml/src/ggml-quants.c:39-185]()

### Bridging User Commands to Importance-Matrix Code Entities

The command-line usage and declarations identify the calibration inputs, collector interface, persistence methods, and quantizer option. The diagram maps these names to their owning source entities without assuming details of implementations that are not present in the supplied excerpts. [tools/imatrix/imatrix.cpp:26-34](), [tools/imatrix/imatrix.cpp:69-93](), [tools/quantize/quantize.cpp:134-138]()

**Diagram: Importance-matrix workflow symbols**

```mermaid
graph LR
    UserInput["-m model.gguf -f some-text.txt"]
    ImatrixSource["tools/imatrix/imatrix.cpp"]
    Collector["IMatrixCollector"]
    Collect["collect_imatrix"]
    Save["save_imatrix"]
    MatrixArtifact["imatrix output file"]
    QuantizeSource["tools/quantize/quantize.cpp"]
    ImatrixFlag["--imatrix file_name"]

    UserInput --> ImatrixSource
    ImatrixSource --> Collector
    Collector --> Collect
    Collector --> Save
    Save --> MatrixArtifact
    MatrixArtifact --> ImatrixFlag
    ImatrixFlag --> QuantizeSource
```

Sources: [tools/imatrix/imatrix.cpp:26-34](), [tools/imatrix/imatrix.cpp:69-93](), [tools/quantize/quantize.cpp:121-138]()

---

# Page: Model Acquisition and Management

# Model Acquisition and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/download.cpp](common/download.cpp)
- [common/download.h](common/download.h)
- [common/http.h](common/http.h)
- [tools/server/server-common.cpp](tools/server/server-common.cpp)
- [tools/server/server-common.h](tools/server/server-common.h)
- [tools/server/server-cors-proxy.h](tools/server/server-cors-proxy.h)
- [tools/server/server-models.cpp](tools/server/server-models.cpp)
- [tools/server/server-models.h](tools/server/server-models.h)

</details>



## Purpose and Scope

This page describes the code paths visible in the supplied sources for model acquisition and management: Hugging Face (HF) cache paths and download primitives, download-plan types, GGUF split-file interfaces, and INI presets, along with server-side model status management and unfinished download tracking. [common/download.h:53-105](), [common/download.h:125-164](), [common/hf-cache.cpp:30-67](), [common/preset.h:19-47](), [tools/server/server-models.h:35-148]()

Sources: [common/download.h:53-105](), [common/download.h:125-164](), [common/hf-cache.cpp:30-67](), [common/preset.h:19-47](), [tools/server/server-models.h:35-148]()

---

## Model Acquisition Parameters and Interfaces

The supplied headers define the acquisition interfaces used by the common download layer. `common_download_opts` carries a bearer token, extra headers, an offline flag, options for downloading selected sidecars, and an optional progress callback. A `common_download_hf_plan` represents a primary HF file, model files, and optional sidecars including `mmproj`, `mtp`, `eagle3`, `dflash`, `dspark`, and `preset`. [common/download.h:53-64](), [common/download.h:125-149]()

`common_download_split_repo_tag` is declared to split a repository string such as `user/repo:tag` into a repository and optional tag; its implementation validates the repository shape and returns the two parts. [common/download.h:39-42](), [common/download.cpp:71-79]()

| Interface | Role |
|---|---|
| `common_download_opts` | Download credentials, headers, offline selection, sidecar selection, callback. [common/download.h:53-64]() |
| `common_download_hf_plan` | Primary file, model files, sidecars, and optional preset file. [common/download.h:125-135]() |
| `common_download_task` | A URL, local path, options, completion callback, and optional HF-cache metadata. [common/download.h:66-81]() |
| `common_download_get_hf_plan` | Declared planner taking a model description and download options. [common/download.h:135]() |
| `common_download_run_tasks` | Declared task runner. [common/download.h:83]() |
| `common_download_get_all_parts` | Declared helper that returns parts for a multi-part GGUF URL, or the single URL otherwise. [common/download.h:85-86]() |

Sources: [common/download.cpp:71-79](), [common/download.h:39-42](), [common/download.h:53-86](), [common/download.h:125-149]()

### Diagram: Acquisition Request to Download Interfaces

```mermaid
flowchart LR
    request["AcquisitionRequest"] --> repo["common_download_split_repo_tag"]
    repo --> plan["common_download_hf_plan"]
    options["common_download_opts"] --> plan
    plan --> tasks["common_download_task"]
    tasks --> runner["common_download_run_tasks"]
    plan --> parts["common_download_get_all_parts"]
    parts --> tasks
```

Sources: [common/download.cpp:71-79](), [common/download.h:53-86](), [common/download.h:125-149]()

---

## Hugging Face Download and Cache

### Cache location and repository paths

`hf_cache::get_cache_path()` returns the UTF-8 representation of the cache directory selected by `get_cache_directory()`. The directory selection checks these environment variables in order: `LLAMA_CACHE`, `HF_HUB_CACHE`, `HUGGINGFACE_HUB_CACHE`, `HF_HOME`, `XDG_CACHE_HOME`, and the platform home-directory variable. For `HF_HOME`, `XDG_CACHE_HOME`, and the home directory, the implementation appends the corresponding Hub subdirectory. If no path can be determined, it throws a runtime error. [common/hf-cache.cpp:34-67]()

HF repository identifiers are translated to cache folder names by replacing `/` with `--` and adding the `models--` prefix. The inverse helper recognizes that prefix and changes `--` back to `/`. [common/hf-cache.cpp:69-88]()

| Cache input | Resulting base path |
|---|---|
| `LLAMA_CACHE` | The environment-provided path. [common/hf-cache.cpp:34-50]() |
| `HF_HUB_CACHE` or `HUGGINGFACE_HUB_CACHE` | The environment-provided path. [common/hf-cache.cpp:39-50]() |
| `HF_HOME` | The environment path plus `hub`. [common/hf-cache.cpp:39-50]() |
| `XDG_CACHE_HOME` | The environment path plus `huggingface/hub`. [common/hf-cache.cpp:39-50]() |
| Home-directory fallback | `.cache/huggingface/hub` below the home directory. [common/hf-cache.cpp:39-59]() |

Sources: [common/hf-cache.cpp:34-88]()

### Repository, token, commit, and lock validation

The HF cache code validates repository identifiers before using them in cache and lock paths. A repository ID must be non-empty, no longer than 256 characters, contain exactly one slash, and use the permitted alphanumeric, underscore, slash, dot, and hyphen structure. HF tokens are accepted for authorization only when they match the expected `hf_` prefix and length/character constraints. Commit identifiers must be 40 hexadecimal characters; object IDs may be 40 or 64 hexadecimal characters. [common/hf-cache.cpp:90-163]()

`hf_cache::get_lock_path()` returns an empty path for invalid repository IDs or object IDs. For valid inputs it constructs a lock path under `.locks/<repo-folder>/<oid>.lock` within the cache. The function is documented as a pure path computation that creates nothing. [common/hf-cache.cpp:165-171](), [common/hf-cache.h:30-32]()

### HF API requests and authentication

The internal `api_get()` constructs an HTTP client and sends a `User-Agent` and JSON `Accept` header. It adds a bearer `Authorization` header only for a token accepted by `is_valid_hf_token`; an invalid non-empty token produces a warning and authentication is disabled. A successful HTTP 200 response is parsed as JSON; other responses raise a runtime error. [common/hf-cache.cpp:184-213]()

`get_repo_commit()` begins resolving a repository reference through the model endpoint’s `api/models/<repo>/refs` route. The available excerpt shows that it uses `api_get()` and begins checking the returned `branches` field, but does not include the remainder of the resolution logic. [common/hf-cache.cpp:215-222]()

### Download progress and partial-file handling

The download layer uses `common_download_progress` to carry the URL, downloaded byte count, total byte count, and cached status. Callbacks receive start, update, and completion events; they can also report cancellation. [common/download.h:14-28]()

`ProgressBar` implements the callback interface. It extracts a filename from the URL, truncates long names for display, and updates progress output only when the total size is known and standard output is a TTY. Its state for multiple simultaneous progress lines is protected by a mutex. [common/download.cpp:81-173]()

The shown portion of `common_pull_file()` opens the temporary path in binary append mode. When resuming a ranged download with existing bytes, it sends a `Range` header. A resume response other than HTTP 206 is rejected; for HTTP 416 or HTTP 200, the temporary file is removed so a later attempt can start over. A fresh request expects HTTP 200. [common/download.cpp:175-211]()

`write_etag()` writes an ETag to `<path>.etag` using `fs_write_atomic()`. `read_etag()` reads the first line of that sidecar file when it exists, returning an empty string when it does not. [common/download.cpp:43-65]()

Sources: [common/download.cpp:43-65](), [common/download.cpp:81-173](), [common/download.cpp:175-211](), [common/download.h:14-28](), [common/hf-cache.cpp:90-171](), [common/hf-cache.cpp:184-222](), [common/hf-cache.h:30-37]()

### Diagram: HF Cache and Download Code Mapping

```mermaid
flowchart TD
    user["HfRepositoryRequest"] --> repo["is_valid_repo_id"]
    repo --> cache["get_cache_directory"]
    cache --> path["get_repo_path"]
    user --> api["api_get"]
    api --> files["get_repo_files"]
    files --> hfFile["hf_cache::hf_file"]
    hfFile --> task["common_download_task"]
    task --> pull["common_pull_file"]
    pull --> partial[".downloadInProgress"]
    pull --> etag["write_etag"]
    hfFile --> lock["get_lock_path"]
```

Sources: [common/download.cpp:43-65](), [common/download.cpp:175-211](), [common/download.h:66-81](), [common/hf-cache.cpp:34-88](), [common/hf-cache.cpp:121-171](), [common/hf-cache.cpp:184-213](), [common/hf-cache.h:11-37]()

---

## Server-Side Model Management and Unfinished Downloads

The server model management subsystem (`tools/server/server-models.h`) tracks model lifecycle states and handles interrupted or incomplete background downloads.

### Model States and Sources
The server defines `server_model_status` to track models through download, load, execution, and sleep states:
- `SERVER_MODEL_STATUS_DOWNLOADING`: Model assets are actively being fetched. [tools/server/server-models.h:37]()
- `SERVER_MODEL_STATUS_INCOMPLETE`: An unfinished download left partial files on disk. [tools/server/server-models.h:38]()
- `SERVER_MODEL_STATUS_DOWNLOADED`: Assets are fully present in cache. [tools/server/server-models.h:39]()
- `SERVER_MODEL_STATUS_UNLOADED`: Model is available but not active in memory. [tools/server/server-models.h:40]()
- `SERVER_MODEL_STATUS_LOADING`: Model subprocess is spawning and parsing weights. [tools/server/server-models.h:41]()
- `SERVER_MODEL_STATUS_LOADED`: Model is ready for inference. [tools/server/server-models.h:42]()
- `SERVER_MODEL_STATUS_SLEEPING`: Model instance is suspended or offloaded. [tools/server/server-models.h:43]()

Sources: [tools/server/server-models.h:35-44]()

### Unfinished Downloads Tracking
`server_unfinished_downloads` records metadata for downloads that did not complete, allowing the router to resume or clean up partial files (`server_unfinished_download`). Because partial files are named after content hashes, this record serves as the sole link between incomplete files and their target models. [tools/server/server-models.h:115-158]()

Sources: [tools/server/server-models.h:115-158]()

---

## Split GGUF and Multi-Part Asset Management

`common_download_get_all_parts()` is declared to return all parts when a URL identifies a multi-part GGUF file, and otherwise return the single file. [common/download.h:85-86]()

For GGUF file operations, `tools/gguf-split/gguf-split.cpp` defines split and merge operations and supports splitting by tensor count or maximum size. The CLI parser defaults to splitting and tensor-count mode when neither is specified, and rejects conflicting split modes or simultaneous split and merge selections. [tools/gguf-split/gguf-split.cpp:29-50](), [tools/gguf-split/gguf-split.cpp:92-169]()

The downloader’s `common_download_task` can associate an HF file with its cache lock path and alternate snapshot path. Its `alt_path` is documented as an HF snapshot path that is also treated as cached. [common/download.h:66-81]()

Sources: [common/download.h:66-86](), [tools/gguf-split/gguf-split.cpp:29-50](), [tools/gguf-split/gguf-split.cpp:92-169]()

### Diagram: GGUF Parts and Split-Tool Code Mapping

```mermaid
flowchart LR
    url["GgufUrl"] --> enumerate["common_download_get_all_parts"]
    enumerate --> files["GgufPartFiles"]
    input["GGUF_IN"] --> parser["split_params_parse_ex"]
    parser --> operation["split_operation"]
    parser --> mode["split_mode"]
    operation --> split["OP_SPLIT"]
    operation --> merge["OP_MERGE"]
    mode --> tensor["MODE_TENSOR"]
    mode --> size["MODE_SIZE"]
    files --> input
```

Sources: [common/download.h:85-86](), [tools/gguf-split/gguf-split.cpp:29-50](), [tools/gguf-split/gguf-split.cpp:92-180]()

---

## The Preset System (`preset.ini`)

### Data model and supported operations

A `common_preset` stores a name and a map from `common_arg` to string values. It provides methods to convert the preset to CLI arguments or INI text, set/get/unset options by environment-variable key, merge another preset, and apply options to `common_params`. [common/preset.h:19-47]()

`common_preset_context` provides interfaces to load presets from an INI file, the cache, a models directory, or CLI arguments, and to cascade presets. [common/preset.h:50-88]()

### INI serialization and parameter application

`common_preset::to_args()` skips preset-only options. For flag options, a false value selects a negated argument if available, otherwise the flag is omitted. A single-value option appends its value; two-value options raise an exception. [common/preset.cpp:37-79]()

`common_preset::to_ini()` writes a section header using the preset name, then serializes each option using the option’s long-form argument with leading dashes removed. Newlines in values are escaped as a backslash followed by a newline. [common/preset.cpp:81-94]()

`common_preset::apply_to_params()` can apply all options or filter by handled environment-variable keys. It dispatches values through the option’s string, integer, boolean, or void handler. [common/preset.cpp:142-168]()

Sources: [common/preset.cpp:37-94](), [common/preset.cpp:142-201](), [common/preset.h:19-88]()

### Diagram: Preset Configuration to Runtime Parameters

```mermaid
flowchart TD
    ini["PresetIniFile"] --> load["common_preset_context::load_from_ini"]
    load --> preset["common_preset"]
    preset --> merge["common_preset::merge"]
    preset --> args["common_preset::to_args"]
    preset --> apply["common_preset::apply_to_params"]
    apply --> params["common_params"]
    options["common_arg"] --> preset
    options --> handlers["handler_string / handler_int / handler_bool / handler_void"]
    handlers --> apply
```

Sources: [common/preset.cpp:37-79](), [common/preset.cpp:96-168](), [common/preset.h:19-47](), [common/preset.h:50-88]()

---

## Summary

The supplied code defines a common download interface with HF-specific planning and cache types, progress callbacks, task metadata, and a cache path compatible with Hugging Face Hub directory conventions. The visible downloader code includes resumable HTTP behavior and ETag sidecars. [common/download.cpp:43-65](), [common/download.cpp:175-211](), [common/download.h:14-28](), [common/download.h:53-86](), [common/hf-cache.cpp:34-88]()

GGUF part enumeration is exposed through `common_download_get_all_parts()`, while the standalone `gguf-split` tool supports split and merge operations with tensor-count or size-based selection. Presets map `common_arg` options to values and can be serialized, converted to arguments, or applied through parameter handlers. Server-side model management (`server_models`) augments this pipeline with lifecycle state tracking (`server_model_status`) and unfinished download recovery (`server_unfinished_downloads`). [common/download.h:85-86](), [tools/gguf-split/gguf-split.cpp:29-50](), [tools/gguf-split/gguf-split.cpp:92-169](), [common/preset.cpp:37-79](), [common/preset.cpp:142-168](), [tools/server/server-models.h:35-158]()

Sources: [common/download.cpp:43-65](), [common/download.cpp:175-211](), [common/download.h:14-28](), [common/download.h:53-86](), [common/hf-cache.cpp:34-88](), [common/preset.cpp:37-79](), [common/preset.cpp:142-168](), [tools/gguf-split/gguf-split.cpp:29-50](), [tools/gguf-split/gguf-split.cpp:92-169](), [tools/server/server-models.h:35-158]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/speculative.cpp](common/speculative.cpp)
- [docs/build.md](docs/build.md)
- [examples/eval-callback/README.md](examples/eval-callback/README.md)
- [examples/llama.android/lib/src/main/cpp/ai_chat.cpp](examples/llama.android/lib/src/main/cpp/ai_chat.cpp)
- [include/llama.h](include/llama.h)
- [src/llama-ext.h](src/llama-ext.h)

</details>



## Purpose and Scope

This page introduces advanced capabilities and optimization areas in `llama.cpp` and points to the child pages that cover them in detail. It provides a high-level architectural overview rather than a substitute for implementation and usage guidance.

The topics fit into two broad groups: generation controls and acceleration techniques, such as structured output and speculative decoding; and execution strategies, such as attention optimizations and multi-GPU or distributed inference. For details, see the relevant child page:

| Topic | What the child page covers |
|---|---|
| [Grammar and Structured Output](#8.1) | GBNF grammars, JSON schema conversion, LLGuidance, function calling and tool use |
| [Flash Attention and Optimizations](#8.2) | Flash Attention across backends, continuous batching, context shifting and performance tuning |
| [Speculative Decoding](#8.3) | Draft models, n-gram methods and MTP, EAGLE-3 and DFlash variants |
| [Multi-GPU and Distributed Inference](#8.4) | Tensor and pipeline parallelism, and distributed execution using the RPC backend |

Sources: [common/speculative.cpp:1-12](), [common/speculative.cpp:98-105]()

---

## Grammar and Structured Output

Structured-output constraints are an advanced generation feature for applications that need output to follow a defined format. The child page covers grammar and schema options, including GBNF, JSON schema conversion, LLGuidance (`llama_sampler_init_llg`), and function calling or tool use. See [Grammar and Structured Output](#8.1) for details.

Sources: [include/llama.h:60-65]()

---

## Flash Attention and Optimizations

Attention and inference optimizations address the cost of processing sequences and serving concurrent work. The child page brings together Flash Attention across backends, continuous batching, context shifting, and performance tuning. 

The codebase also implements specialized memory paths for hybrid attention and recurrent models. For example, hybrid memory structures support efficient caching and batch initialization across layers [include/llama.h:60-70]().

### Diagram: Hybrid Memory Names in the Codebase

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        HybridConcept["Hybrid attention and recurrent memory"]
        IndexConcept["Attention indexer cache"]
        BatchConcept["Batch memory preparation"]
    end
    subgraph "Code_Entity_Space"
        HybridClass["llama_memory_i"]
        IndexMember["llama_vocab"]
        BatchMethod["llama_batch"]
        RecurrentPrepare["llama_context"]
        AttentionPrepare["llama_model"]
    end
    HybridConcept --> HybridClass
    IndexConcept --> IndexMember
    BatchConcept --> BatchMethod
    BatchMethod --> RecurrentPrepare
    BatchMethod --> AttentionPrepare
```
Sources: [include/llama.h:60-70]()

For backend support, continuous batching behavior, context shifting, and tuning guidance, see [Flash Attention and Optimizations](#8.2).

Sources: [include/llama.h:60-70]()

---

## Speculative Decoding

Speculative decoding accelerates generation by producing candidate tokens and having the target model verify them. The code exposes multiple implementation types, including draft-model (`draft-eagle3`, `draft-mtp`, `draft-dflash`, `draft-dspark`) and n-gram variants (`ngram-simple`, `ngram-cache`, `ngram-map-*`), and provides lifecycle operations for initialization, drafting, processing, and accepting tokens [common/speculative.cpp:72-84](), [common/speculative.cpp:98-105]().

### Diagram: Speculative Decoding from User Concept to Code Entities

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        DraftConcept["Draft model or n-gram candidate"]
        VerifyConcept["Target verification and accepted tokens"]
    end
    subgraph "Code_Entity_Space"
        TypeMap["common_speculative_type_from_name_map"]
        DraftParams["common_params_speculative"]
        DraftConfig["common_speculative_config"]
        CompatCheck["common_speculative_are_compatible"]
        RetuneFunc["spec_retune"]
    end
    DraftConcept --> TypeMap
    DraftConcept --> DraftParams
    DraftParams --> DraftConfig
    DraftConfig --> CompatCheck
    VerifyConcept --> RetuneFunc
```
Sources: [common/speculative.cpp:72-105](), [common/speculative.cpp:106-122]()

For details on draft-model compatibility, supported variants, configuration, and the generation loop, see [Speculative Decoding](#8.3). Public helper declarations include draft parameter access, drafting, processing, and acceptance operations [common/speculative.cpp:72-84]().

Sources: [common/speculative.cpp:72-84](), [common/speculative.cpp:106-122]()

---

## Multi-GPU and Distributed Inference

Multi-GPU and distributed inference covers approaches for executing models across devices or nodes, including tensor parallelism, pipeline parallelism, and the remote procedure call (`rpc`) backend managed via `ggml_backend_dev_t` device wrappers [common/speculative.cpp:86-96](). 

This page provides the entry point; the child page covers the execution model, device mapping, and setup. See [Multi-GPU and Distributed Inference](#8.4) for details.

Sources: [common/speculative.cpp:86-96]()

---

## Summary

Advanced features complement the core inference path in distinct ways: structured output constrains generation formats, speculative decoding proposes tokens for target-model verification, and attention or distributed-execution techniques address performance scaling. Use the child pages for complete configuration details.

Sources: [common/speculative.cpp:72-84]()

---

# Page: Grammar and Structured Output

# Grammar and Structured Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/chat-peg-parser.cpp](common/chat-peg-parser.cpp)
- [common/chat-peg-parser.h](common/chat-peg-parser.h)
- [common/chat.cpp](common/chat.cpp)
- [common/json-schema.h](common/json-schema.h)
- [common/parsers/gemma4.cpp](common/parsers/gemma4.cpp)
- [common/parsers/parsers.h](common/parsers/parsers.h)
- [src/llama-grammar.cpp](src/llama-grammar.cpp)
- [src/llama-grammar.h](src/llama-grammar.h)
- [tests/test-grammar-integration.cpp](tests/test-grammar-integration.cpp)

</details>



## Purpose and Scope

This page describes how `llama.cpp` constrains generated output with GBNF grammars, how JSON Schema can be converted into GBNF, and how chat templates, function calling, and structured tool outputs integrate with parsing and grammar infrastructure. It covers the grammar representation and parser interface, the runtime state exposed by the grammar implementation (`src/llama-grammar.h` [src/llama-grammar.h:12-154]()), JSON schema-to-grammar translation (`common/json-schema.h` [common/json-schema.h:14-223]()), PEG-based chat parsers (`common/chat-peg-parser.h` [common/chat-peg-parser.h:1-120]()), and integration tests (`tests/test-grammar-integration.cpp` [tests/test-grammar-integration.cpp:1-114]()).

Sources: [src/llama-grammar.h:12-154](), [common/json-schema.h:14-223](), [common/chat-peg-parser.h:1-120](), [tests/test-grammar-integration.cpp:1-114]()

---

## GBNF Grammar Specification

GBNF (GGML BNF) is a formal grammar format used to constrain model output. A grammar consists of named production rules; `root` is the starting rule that describes the full output. The format supports Unicode code points, alternatives, character ranges, repetition operators, comments, and token-specific terminals.

### Syntax Components

| Component | Meaning |
|---|---|
| Rule | A production such as `move ::= ...`; rule names are non-terminals. |
| Literal | A quoted sequence of characters, such as `"O-O"`. |
| Character range | A set or range such as `[NBKQR]` or `[1-9]`; ranges can be negated, as in `[^\n]`. |
| Alternative | `|` separates acceptable sequences. Parentheses group sequences and alternatives. |
| Repetition | `*`, `+`, and `?` mean zero or more, one or more, and optional; `{m}`, `{m,}`, and `{m,n}` express bounded repetition. |
| Token terminal | `<[token-id]>` matches a token ID; `<token-text>` matches token text when it resolves to exactly one vocabulary token [src/llama-grammar.cpp:188-206](). |
| Negated token terminal | Prefixing a token terminal with `!` excludes that token [src/llama-grammar.h:41-45](). |
| Comment | `#` begins a comment [src/llama-grammar.cpp:127-140](). |
| Root rule | `root` defines the grammar’s starting point and therefore the complete output language. |

Sources: [src/llama-grammar.h:41-45](), [src/llama-grammar.cpp:127-140](), [src/llama-grammar.cpp:188-206]()

---

## GBNF Implementation in `llama.cpp`

The grammar implementation declares grammar element types (`llama_gretype` [src/llama-grammar.h:14-46](), `llama_grammar_element` [src/llama-grammar.h:48-51]()), rule and stack containers, the `llama_grammar_parser` interface [src/llama-grammar.h:87-120](), and runtime grammar state in `llama_grammar` [src/llama-grammar.h:129-154](). The implementation file (`src/llama-grammar.cpp` [src/llama-grammar.cpp:1-206]()) handles UTF-8 decoding, character escaping, parsing integers, names, and grammar rules.

### Core Types and Parser Interface

- **`llama_gretype`**: Enumerates grammar elements such as rule endings, alternatives, rule references, character terminals/ranges, and token matches [src/llama-grammar.h:14-46]().
- **`llama_grammar_element`**: Stores an element type and a `value` (Unicode code point, rule ID, or token ID) [src/llama-grammar.h:48-51]().
- **`llama_grammar_parser`**: Manages symbol-ID allocations, rule insertion, and parsing of sequences and alternatives via methods like `parse_alternates`, `parse_sequence`, and `parse` [src/llama-grammar.h:87-120]().
- **`llama_grammar`**: Stores the vocabulary, grammar rules, active parse stacks, and partial UTF-8 state, alongside lazy trigger configuration (`trigger_buffer`, `trigger_tokens`, `trigger_patterns`) [src/llama-grammar.h:129-154]().

Sources: [src/llama-grammar.h:14-154](), [src/llama-grammar.cpp:1-206]()

### Diagram: Grammar Text to Runtime Entities

```mermaid
flowchart "GrammarTextToRuntimeFlow" {
    subgraph "NaturalLanguageSpace"
        GBNFText["GBNF production rules"]
        RootRule["root starting rule"]
        TokenNotation["token notation: <[id]>"]
    end

    subgraph "CodeEntitySpace"
        Parser["llama_grammar_parser"]
        Parse["llama_grammar_parser::parse"]
        Elements["llama_grammar_element"]
        Rules["llama_grammar_rules"]
        Runtime["llama_grammar"]
        Apply["llama_grammar_apply_impl"]
        Accept["llama_grammar_accept"]
    end

    GBNFText --> Parser
    RootRule --> Parse
    TokenNotation --> Parse
    Parser --> Parse
    Parse --> Elements
    Elements --> Rules
    Rules --> Runtime
    Runtime --> Apply
    Runtime --> Accept
}
```

Sources: [src/llama-grammar.h:87-120](), [src/llama-grammar.h:129-154](), [src/llama-grammar.cpp:1-206]()

---

## JSON Schema to GBNF Conversion

JSON schemas are represented via structured schema node definitions in `common/json-schema.h` [common/json-schema.h:14-223](). Node kinds include `KIND_ANY`, `KIND_REF`, `KIND_ANY_OF`, `KIND_ALL_OF`, `KIND_CONST`, `KIND_ENUM`, `KIND_NULL`, `KIND_BOOLEAN`, `KIND_NUMBER`, `KIND_INTEGER`, `KIND_STRING`, `KIND_ARRAY`, `KIND_TUPLE`, and `KIND_OBJECT`.

### Conversion Details

- **`common_chat_schema`**: Base class providing `value_types()` and node casting helpers (`as<T>()`) [common/json-schema.h:14-94]().
- **Object and Array Constraints**: `common_chat_schema_object` maintains properties and `additional_properties` [common/json-schema.h:214-221](); `common_chat_schema_array` enforces bounds and item types [common/json-schema.h:190-198]().
- **Integer and String Bounds**: `common_chat_schema_integer` establishes inclusive minimum and maximum constraints [common/json-schema.h:170-177](); `common_chat_schema_string` tracks patterns, formats, and string length boundaries [common/json-schema.h:179-188]().

Sources: [common/json-schema.h:14-223]()

### Diagram: Schema Conversion and Validation

```mermaid
flowchart "SchemaConversionFlow" {
    subgraph "NaturalLanguageSpace"
        Schema["JSON Schema Document"]
        IntegerBounds["minimum and maximum constraints"]
        ItemBounds["item-count and property requirements"]
    end

    subgraph "CodeEntitySpace"
        Doc["common_chat_schema_document"]
        Obj["common_chat_schema_object"]
        Arr["common_chat_schema_array"]
        IntNode["common_chat_schema_integer"]
        StrNode["common_chat_schema_string"]
        Parser["llama_grammar_parser::parse"]
    end

    Schema --> Doc
    Doc --> Obj
    Doc --> Arr
    Doc --> IntNode
    Doc --> StrNode
    IntNode --> Parser
    Obj --> Parser
    Arr --> Parser
    StrNode --> Parser
}
```

Sources: [common/json-schema.h:14-223]()

---

## Chat Parsers, PEG Mappers, and Tool Use

Chat prompt parsing, tool calls, and structured generation make extensive use of PEG (Parsing Expression Grammar) parsers and specialized mappers defined in `common/chat-peg-parser.h` [common/chat-peg-parser.h:1-120]() and implemented alongside model-specific parsers (`common/parsers/gemma4.cpp` [common/parsers/gemma4.cpp:1-161]()).

### Key PEG Parser Classes

- **`common_chat_peg_mapper`**: Base mapper class that processes AST nodes from PEG parses and populates `common_chat_msg` targets, managing tool calls, arguments buffering, and quote normalization [common/chat-peg-parser.h:10-33]().
- **`common_chat_peg_gemma4_mapper`**: Specialized subclass handling Gemma 4 specific syntax tags (`gemma4-string`, `gemma4-dict`, `gemma4-array`, etc.) [common/chat-peg-parser.h:35-53]().
- **`common_chat_peg_builder`**: Fluent builder inheriting from `common_peg_parser_builder` that constructs rules for reasoning blocks, tools, arguments, and custom tag enclosures [common/chat-peg-parser.h:72-120]().

Sources: [common/chat-peg-parser.h:1-120](), [common/parsers/gemma4.cpp:1-161]()

---

## Grammar Integration Testing

Integration tests in `tests/test-grammar-integration.cpp` [tests/test-grammar-integration.cpp:1-187]() validate that grammars properly accept valid token sequences and reject invalid ones.

### Key Testing Functions

- **`build_grammar()`**: Initializes a grammar instance from a GBNF string using `llama_grammar_init_impl()` with the `root` rule [tests/test-grammar-integration.cpp:18-24]().
- **`parse_tokens()`**: Decodes explicit token markers (`<[id]>`) and UTF-8 code points into structured `token_and_piece` inputs [tests/test-grammar-integration.cpp:39-85]().
- **`match_string()`**: Feeds tokens sequentially into `llama_grammar_accept_token()` and verifies that active parse stacks (`llama_grammar_get_stacks()`) reach a completed state (empty stack) without terminating prematurely [tests/test-grammar-integration.cpp:87-114]().

Sources: [tests/test-grammar-integration.cpp:1-187]()

---

## Summary and Key Code Entities

| Purpose | Code entity or file |
|---|---|
| GBNF element types and stacks | `llama_gretype`, `llama_grammar_element`, `llama_grammar_stack` [src/llama-grammar.h:14-67]() |
| Grammar parser interface | `llama_grammar_parser` [src/llama-grammar.h:87-120]() |
| Runtime grammar state & triggers | `llama_grammar`, `llama_grammar_trigger_pattern` [src/llama-grammar.h:122-154]() |
| JSON Schema representation | `common_chat_schema`, `common_chat_schema_object` [common/json-schema.h:14-221]() |
| PEG chat mapping & parsing | `common_chat_peg_mapper`, `common_chat_peg_builder` [common/chat-peg-parser.h:10-120]() |
| Gemma 4 parser & schema handling | `common_chat_peg_gemma4_mapper`, `gemma4_schema_parser` [common/parsers/gemma4.cpp:12-83]() |
| Grammar integration test runner | `match_string()`, `tests/test-grammar-integration.cpp` [tests/test-grammar-integration.cpp:87-114]() |

Sources: [src/llama-grammar.h:14-154](), [common/json-schema.h:14-221](), [common/chat-peg-parser.h:10-120](), [common/parsers/gemma4.cpp:12-83](), [tests/test-grammar-integration.cpp:87-114]()

---

# Page: Flash Attention and Optimizations

# Flash Attention and Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cuda/fattn-mma-f16.cuh](ggml/src/ggml-cuda/fattn-mma-f16.cuh)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_1-ncols2_8.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_1-ncols2_8.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_16-ncols2_1.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_16-ncols2_1.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_16-ncols2_2.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_16-ncols2_2.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_16-ncols2_4.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_16-ncols2_4.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_4.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_4.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_8.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_8.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_32-ncols2_1.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_32-ncols2_1.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_32-ncols2_2.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_32-ncols2_2.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_4-ncols2_2.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_4-ncols2_2.cu)
- [ggml/src/ggml-sycl/common.hpp](ggml/src/ggml-sycl/common.hpp)
- [ggml/src/ggml-sycl/fattn-onednn.cpp](ggml/src/ggml-sycl/fattn-onednn.cpp)
- [ggml/src/ggml-sycl/fattn-onednn.hpp](ggml/src/ggml-sycl/fattn-onednn.hpp)
- [ggml/src/ggml-sycl/fattn.cpp](ggml/src/ggml-sycl/fattn.cpp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_1.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_1.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_2.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_2.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_prefill.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_prefill.comp)

</details>



## Purpose and Scope

This page describes Flash Attention kernels, fused operations, and related performance optimizations in `llama.cpp`. It covers CUDA, Vulkan, and SYCL backend implementations, mask compaction, tiled computation, quantized K/V handling, continuous batching, and context shifting. 

Sources: [ggml/src/ggml-cuda/fattn.cu:8-152](), [ggml/src/ggml-cuda/fattn-common.cuh:9-85](), [ggml/src/ggml-sycl/fattn.cpp:97-112](), [ggml/src/ggml-sycl/fattn-onednn.cpp:43-122](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_prefill.comp:1-68]()

---

## Flash Attention Architecture Overview

Flash Attention is represented across backends via the GGML operation `GGML_OP_FLASH_ATTN_EXT`. Backend-specific helpers inspect Q/K/V tensors, manage scratch or auxiliary buffers, and dispatch specialized tiled or fused kernels depending on device architecture, quantization formats, and sequence lengths.

### Diagram: From attention inputs to backend-specific kernel entities
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        INPUTS["Attention inputs: Q, K, V, mask"]
        SPARSE["Masked-key compaction"]
        TUNING["Kernel tuning by dimensions and tile shape"]
        FA["Flash Attention multi-backend dispatch"]
    end

    subgraph "Code_Entity_Space"
        OP["GGML_OP_FLASH_ATTN_EXT"]
        EXTRA["ggml_cuda_flash_attn_ext_get_f16_extra_data"]
        COMPACT["ggml_cuda_flash_attn_ext_compact_mask"]
        SPARSEK["flash_attn_mask_to_sparse_indices"]
        CONFIG["fattn_mma_config"]
        SYCLDISPATCH["ggml_sycl_get_best_fattn_kernel"]
        ONEDNN["ggml_sycl_flash_attn_ext_onednn"]
        VKPREFILL["flash_attn_prefill.comp"]
        VKDEC1["flash_attn_decode_phase_1.comp"]
        VKDEC2["flash_attn_decode_phase_2.comp"]
    end

    INPUTS --> OP
    OP --> EXTRA
    SPARSE --> COMPACT
    COMPACT --> SPARSEK
    TUNING --> CONFIG
    FA --> SYCLDISPATCH
    SYCLDISPATCH --> ONEDNN
    FA --> VKPREFILL
    FA --> VKDEC1
    FA --> VKDEC2
```
Sources: [ggml/src/ggml-cuda/fattn-common.cuh:47-85](), [ggml/src/ggml-cuda/fattn.cu:106-152](), [ggml/src/ggml-sycl/fattn.cpp:97-140](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_prefill.comp:1-68](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_1.comp:1-57]()

---

## CUDA Flash Attention Implementation

The CUDA implementation (`fattn.cu`, `fattn-mma-f16.cuh`, `fattn-common.cuh`) provides hardware-accelerated attention paths using Tensor Cores (MMA), mask compaction for sparse attention, and quantized K/V dot-product helpers [ggml/src/ggml-cuda/fattn-mma-f16.cuh:8-38](), [ggml/src/ggml-cuda/fattn.cu:8-103]().

### Kernel configuration and selection

`fattn_mma_config` specifies thread counts, target occupancy, K/V batching sizes, pipeline stages, and whether Q is cached in registers [ggml/src/ggml-cuda/fattn-mma-f16.cuh:10-24](). Functions such as `ggml_cuda_fattn_mma_get_config_ampere` look up optimized parameters based on `DKQ`, `DV`, and query-column count (`ncols`) [ggml/src/ggml-cuda/fattn-mma-f16.cuh:38-93]().

### Diagram: Configuration and sparse-path decision points
```mermaid
flowchart TD
    SHAPE["DKQ, DV, ncols"] --> AMPERE["ggml_cuda_fattn_mma_get_config_ampere"]
    SHAPE --> TURING["ggml_cuda_fattn_mma_get_config_turing"]
    CONFIG["fattn_mma_config"] --> SWITCH["ggml_cuda_flash_attn_ext_mma_f16_switch_ncols1"]
    AMPERE --> CONFIG
    TURING --> CONFIG
    SWITCH --> SPARSETEST["ggml_cuda_flash_attn_ext_mma_f16_shall_use_sparse"]
    SPARSETEST -->|Eligible| COMPACT["ggml_cuda_flash_attn_ext_compact_mask"]
    SPARSETEST -->|Not eligible| DENSE["Dense MMA path"]
```
Sources: [ggml/src/ggml-cuda/fattn-mma-f16.cuh:8-38](), [ggml/src/ggml-cuda/fattn-mma-f16.cuh:38-90](), [ggml/src/ggml-cuda/fattn.cu:106-162]()

### Sparse Flash Attention mask compaction

`flash_attn_mask_to_sparse_indices` evaluates mask tensors to build a list of visible key positions per sequence and query group, packing indices and filtering out masked-out entries using warp ballots [ggml/src/ggml-cuda/fattn.cu:8-103]().

Sources: [ggml/src/ggml-cuda/fattn.cu:8-103]()

---

## Vulkan Flash Attention Implementation

Vulkan Flash Attention relies on compute shaders for prefill (`flash_attn_prefill.comp`) and split-phase decode (`flash_attn_decode_phase_1.comp`, `flash_attn_decode_phase_2.comp`) [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_prefill.comp:1-68](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_1.comp:1-57](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_2.comp:1-59](). These shaders make extensive use of GLSL extensions like `GL_KHR_cooperative_matrix` and `GL_EXT_shader_16bit_storage` to perform matrix multiplication and online softmax accumulation in shared memory (SLM) [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_1.comp:1-12](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_2.comp:1-12]().

Sources: [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_prefill.comp:1-68](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_1.comp:1-57](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_2.comp:1-59]()

---

## SYCL Flash Attention and Accelerator Support

The SYCL backend features dispatch logic via `ggml_sycl_get_best_fattn_kernel`, selecting from multiple kernel strategies depending on hardware capability, query length, and cache types [ggml/src/ggml-sycl/fattn.cpp:97-151]():

- `BEST_FATTN_KERNEL_ONEDNN`: Uses Intel oneDNN fused XMX scaled dot-product attention (SDPA) graphs for high-performance prefill and native F16 or supported quantized KV caches [ggml/src/ggml-sycl/fattn.cpp:102](), [ggml/src/ggml-sycl/fattn-onednn.cpp:43-122]().
- `BEST_FATTN_KERNEL_DPAS`: Specialized DPAS instruction paths for Xe2 XMX hardware decoding on quantized K/V formats [ggml/src/ggml-sycl/fattn.cpp:101]().
- `BEST_FATTN_KERNEL_MKL`: XMX-accelerated GEMM path for prompt processing across various KV cache types [ggml/src/ggml-sycl/fattn.cpp:142]().
- `BEST_FATTN_KERNEL_TILE` / `BEST_FATTN_KERNEL_VEC`: Fallback tile and vector-based attention kernels [ggml/src/ggml-sycl/fattn.cpp:100](), [ggml/src/ggml-sycl/fattn.cpp:103]().

Sources: [ggml/src/ggml-sycl/common.hpp:53-58](), [ggml/src/ggml-sycl/fattn.cpp:97-151](), [ggml/src/ggml-sycl/fattn-onednn.cpp:43-122]()

---

## Context Shifting and Continuous Batching

At the runtime orchestration level, advanced performance features include:
- **Continuous Batching**: Dynamically groups incoming and ongoing generation requests into shared inference steps, maximizing hardware utilization without stalling for completion of entire batch slots.
- **Context Shifting**: Manages active token histories and KV-cache allocations efficiently when sequence lengths approach context window limits, recycling or shifting cached attention states to avoid redundant re-computation.

Sources: [ggml/src/ggml-cuda/fattn-common.cuh:47-85](), [ggml/src/ggml-cuda/fattn.cu:8-126]()

---

## Performance Optimization Techniques

### Tile shape, occupancy, and pipeline tuning
Backends parameterize thread blocks, cooperative matrix dimensions, and pipeline stages based on head dimensions (`DKQ`, `DV`) and batch sizes to maximize Tensor Core / XMX occupancy [ggml/src/ggml-cuda/fattn-mma-f16.cuh:8-36]().

### Quantized K/V handling
Quantizing KV caches to types like `Q4_0`, `Q4_1`, `Q8_0`, or using F16 reduces memory bandwidth requirements. Specialized dot-product routines (`vec_dot_fattn_vec_KQ_q4_0`) and inline decoders compute attention scores directly against compressed weights [ggml/src/ggml-cuda/fattn-common.cuh:148-169]().

Sources: [ggml/src/ggml-cuda/fattn-mma-f16.cuh:8-36](), [ggml/src/ggml-cuda/fattn-common.cuh:148-169](), [ggml/src/ggml-sycl/fattn.cpp:97-151]()

---

## Appendix: Flash Attention Code Entity Map

### Diagram: Concepts mapped to searchable code symbols
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        OPERATION["Flash Attention operation"]
        ONEAPI["oneDNN SDPA graph execution"]
        SPARSE["Sparse masked-key path"]
        TUNING["Shape-specific kernel tuning"]
        VULKANFA["Vulkan cooperative matrix attention"]
    end

    subgraph "Code_Entity_Space"
        GGML_OP["GGML_OP_FLASH_ATTN_EXT"]
        ONEDNN_FN["ggml_sycl_flash_attn_ext_onednn"]
        ONEDNN_SUP["ggml_sycl_flash_attn_ext_onednn_supported"]
        COMPACT_FN["ggml_cuda_flash_attn_ext_compact_mask"]
        SPARSE_KERNEL["flash_attn_mask_to_sparse_indices"]
        CONFIG_STRUCT["fattn_mma_config"]
        CFG_AMPERE["ggml_cuda_fattn_mma_get_config_ampere"]
        VK_PREFILL["flash_attn_prefill.comp"]
        VK_DEC1["flash_attn_decode_phase_1.comp"]
        VK_DEC2["flash_attn_decode_phase_2.comp"]
    end

    OPERATION --> GGML_OP
    ONEAPI --> ONEDNN_SUP
    ONEAPI --> ONEDNN_FN
    SPARSE --> COMPACT_FN
    COMPACT_FN --> SPARSE_KERNEL
    TUNING --> CONFIG_STRUCT
    CONFIG_STRUCT --> CFG_AMPERE
    OPERATION --> VK_PREFILL
    OPERATION --> VK_DEC1
    OPERATION --> VK_DEC2
```
Sources: [ggml/src/ggml-cuda/fattn-common.cuh:9-42](), [ggml/src/ggml-cuda/fattn.cu:8-126](), [ggml/src/ggml-cuda/fattn-mma-f16.cuh:8-90](), [ggml/src/ggml-sycl/fattn-onednn.cpp:43-122](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_prefill.comp:1-68](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_1.comp:1-57]()

---

# Page: Speculative Decoding

# Speculative Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/speculative.cpp](common/speculative.cpp)
- [docs/build.md](docs/build.md)
- [examples/eval-callback/README.md](examples/eval-callback/README.md)
- [examples/llama.android/lib/src/main/cpp/ai_chat.cpp](examples/llama.android/lib/src/main/cpp/ai_chat.cpp)
- [include/llama.h](include/llama.h)
- [src/llama-ext.h](src/llama-ext.h)
- [tools/server/tests/unit/test_speculative.py](tools/server/tests/unit/test_speculative.py)

</details>



## Purpose and Scope

Speculative decoding accelerates text generation by proposing multiple tokens using a lightweight draft model or a fast heuristic (such as n-gram matching or Multi-Token Prediction), and then verifying these proposed tokens in parallel against a heavier target model. The shared C++ interface in `common/speculative.h` exposes initialization, per-sequence draft parameters, drafting operations, acceptance logic, optional state access, and execution statistics [common/speculative.h:6-103](). The implementation entry point in `common/speculative.cpp` maps user-facing string names to internal speculative types, manages draft sampler retuning, and enforces vocabulary compatibility checks [common/speculative.cpp:32-86]().

Sources: [common/speculative.h:6-103](), [common/speculative.cpp:1-86]()

---

## Core API and Data Flow

`common_speculative` is an opaque handle managed through public helper routines. Callers initialize the speculative runner context, register sequences, fetch `common_speculative_draft_params`, execute drafting passes, and report acceptances back to the speculator [common/speculative.h:52-103]().

| Interface or struct field | Role |
|---|---|
| `common_speculative_init()` / `common_speculative_free()` | Create and destroy the speculative context [common/speculative.h:52-54](). |
| `common_speculative_begin()` | Initialize per-sequence speculative state at the start of generation [common/speculative.h:86-87](). |
| `common_speculative_get_draft_params()` | Access draft configuration for a specific `llama_seq_id` [common/speculative.h:84-84](). |
| `common_speculative_process()` | Process a batch and update internal state within the speculative context [common/speculative.h:89-90](). |
| `common_speculative_draft()` | Generate candidate draft tokens using the active backend and model [common/speculative.h:92-93](). |
| `common_speculative_accept()` | Report the number of accepted draft tokens to the speculator [common/speculative.h:95-96](). |
| `common_speculative_draft_params::result_q` | Optional per-drafted-token candidate distributions (`draft-simple`, `draft-mtp`, DFlash) [common/speculative.h:73-81](). |

**Diagram: Speculative API Lifecycle**

```mermaid
sequenceDiagram
    participant Caller as "common_speculative_init_from_params"
    participant Spec as "common_speculative"
    participant Target as "llama_context (Target)"

    Caller->>Spec: "common_speculative_begin(spec, seq_id, prompt)"
    Caller->>Spec: "common_speculative_get_draft_params(spec, seq_id)"
    Caller->>Spec: "common_speculative_draft(spec)"
    Caller->>Target: "llama_process(ctx_tgt, LLAMA_PROCESS_TYPE_DECODE, batch)"
    Caller->>Spec: "common_speculative_process(spec, batch)"
    Caller->>Spec: "common_speculative_accept(spec, seq_id, n_accepted)"
```
Sources: [common/speculative.h:52-96](), [examples/speculative-simple/speculative-simple.cpp:115-200]()

### Natural Language to Code Entity Space: Speculative Control Flow

This diagram associates natural language concepts of speculative decoding control flow with their concrete C++ structures and functions defined in `common/speculative.h` and `common/speculative.cpp`.

**Diagram: Natural Language to Code Entity Space — Speculative Control**

```mermaid
flowchart TD
    NL_Init["Initialize Speculative Context"] --> Code_Init["common_speculative_init"]
    NL_Params["Configure Draft Parameters"] --> Code_Params["common_speculative_draft_params"]
    Code_Params --> Code_Max["n_max"]
    Code_Params --> Code_Result["result: llama_tokens"]
    Code_Params --> Code_Dist["result_q: vector<vector<llama_token_data>>"]
    
    NL_Draft["Generate Token Drafts"] --> Code_Draft["common_speculative_draft"]
    NL_Verify["Verify and Accept Tokens"] --> Code_Accept["common_speculative_accept"]
    NL_Stats["Print Performance Metrics"] --> Code_Stats["common_speculative_print_stats"]
```
Sources: [common/speculative.h:27-103](), [common/speculative.cpp:1-13]()

---

## Supported Speculative Decoding Variants

`common_speculative_type_from_name_map` associates user-supplied string identifiers with enum values representing different speculative strategies [common/speculative.cpp:74-86]().

| Strategy Name | Enum Identifier | Implementation / Notes |
|---|---|---|
| `none` | `COMMON_SPECULATIVE_TYPE_NONE` | Disabled speculation [common/speculative.cpp:74-76]() |
| `draft-simple` | `COMMON_SPECULATIVE_TYPE_DRAFT_SIMPLE` | Standalone small auxiliary draft model [common/speculative.cpp:76-77]() |
| `draft-eagle3` | `COMMON_SPECULATIVE_TYPE_DRAFT_EAGLE3` | EAGLE-3 feature-extrapolation draft model [common/speculative.cpp:77-78]() |
| `draft-mtp` | `COMMON_SPECULATIVE_TYPE_DRAFT_MTP` | Multi-Token Prediction next-n layer variant [common/speculative.cpp:78-79]() |
| `draft-dflash` | `COMMON_SPECULATIVE_TYPE_DRAFT_DFLASH` | DFlash / DSpark block-parallel draft architecture [common/speculative.cpp:79-80]() |
| `ngram-simple` / `ngram-cache` | N-gram variants | Local substring recurrence caching [common/speculative.cpp:81-86]() |

Sources: [common/speculative.cpp:74-86]()

---

## Vocabulary Compatibility Checks

Before pairing an external draft model with a target model, `common_speculative_are_compatible()` verifies that their tokenizers align [common/speculative.cpp:108-162](). The validation checks:
1. Matching vocabulary types (`llama_vocab_type`) [common/speculative.cpp:114-124]().
2. Matching BOS/EOS token additions and token IDs [common/speculative.cpp:126-140]().
3. Vocabulary size differences within `SPEC_VOCAB_MAX_SIZE_DIFFERENCE` (128) [common/speculative.cpp:142-154]().
4. Exact string content matching for shared token IDs starting from `SPEC_VOCAB_CHECK_START_TOKEN_ID` (5) [common/speculative.cpp:156-162]().

Sources: [common/speculative.cpp:32-34](), [common/speculative.cpp:108-162]()

---

## Draft Sampler Retuning and Verification

`spec_retune()` synchronizes the draft sampler's temperature and seed parameters with the target model's sampling configuration [common/speculative.cpp:37-72](). Because speculative rejection sampling weighs the target distribution $q$ against the draft distribution $p$, both must sample using identical temperature settings [common/speculative.cpp:35-36]().

`common_sampler_sample_and_accept_n_rejection()` handles probabilistic verification using candidate probability arrays (`draft_q`) generated by the draft model [common/sampling.h:88-89]().

### Natural Language to Code Entity Space: Verification and Sampling

This diagram maps natural language verification concepts to their specific sampling functions and structures.

**Diagram: Natural Language to Code Entity Space — Verification and Sampling**

```mermaid
flowchart LR
    NL_Rejection["Probabilistic Rejection Sampling"] --> Code_RejFn["common_sampler_sample_and_accept_n_rejection"]
    NL_Retune["Synchronize Draft Temperature"] --> Code_Retune["spec_retune"]
    NL_SamplerInit["Initialize Sampler Chain"] --> Code_SmplInit["common_sampler_init"]
    NL_SamplerAccept["Record Accepted Token"] --> Code_SmplAccept["common_sampler_accept"]
```
Sources: [common/speculative.cpp:37-72](), [common/sampling.h:47-89](), [common/sampling.cpp:191-211]()

Sources: [common/speculative.cpp:37-72](), [common/sampling.h:47-89](), [common/sampling.cpp:191-211]()

---

## MTP, EAGLE3, DFLASH, and DSPARK

Advanced architectures incorporate speculative mechanisms directly into the model graph or leverage staging APIs:
* **MTP (Multi-Token Prediction):** Uses staging APIs `llama_set_embeddings_nextn()` and `llama_get_embeddings_nextn_ith()` defined in `src/llama-ext.h` [common/speculative.cpp:13-14]() to inject next-n hidden states.
* **DFLASH / DSpark:** Configured via model loaders such as `llama_model_dflash::load_arch_hparams()` [src/models/dflash.cpp:7-113]() and `llama_model_deepseek4::load_arch_hparams()` [src/models/deepseek4.cpp:11-72](), which parse block sizes, conv kernels, and hyper-connection multipliers from GGUF metadata.

Sources: [common/speculative.cpp:13-14](), [src/models/dflash.cpp:7-113](), [src/models/deepseek4.cpp:11-72]()

---

## N-gram Cache and Map Variants

N-gram-based speculation relies on local substring recurrence without requiring a neural draft model. The speculator includes specialized modules for cache tracking and trie-based mapping:
* `ngram-cache.h` / `ngram-cache.cpp`
* `ngram-map.h` / `ngram-map.cpp`
* `ngram-mod.h`

These components record recent token windows to predict succeeding tokens based on historical prefix frequencies [common/speculative.cpp:8-10]().

Sources: [common/speculative.cpp:8-10]()

---

## Checkpointing and Per-Sequence State

To support backtracking when draft tokens are rejected by the target model, speculative implementations use context checkpoints (`common_prompt_checkpoint`) [examples/speculative-simple/speculative-simple.cpp:156-178](). The target context state can be rolled back to the position prior to draft evaluation, and per-sequence state can be queried or restored using `common_speculative_get_state()` and `common_speculative_set_state()` [common/speculative.h:98-100]().

Sources: [common/speculative.h:98-100](), [examples/speculative-simple/speculative-simple.cpp:156-200]()

---

# Page: Multi-GPU and Distributed Inference

# Multi-GPU and Distributed Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-rpc.h](ggml/include/ggml-rpc.h)
- [ggml/src/ggml-backend.cpp](ggml/src/ggml-backend.cpp)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-moe-cache.cpp](src/llama-moe-cache.cpp)
- [src/llama-moe-cache.h](src/llama-moe-cache.h)

</details>



## Purpose and Scope

This page describes multi-device and distributed inference mechanisms in llama.cpp and GGML: device aggregation via the GGML meta backend, remote-device execution through the RPC backend, multi-buffer allocation across multiple devices, and **Mixture-of-Experts (MoE) expert caching** for managing host-resident experts on device memory during distributed or multi-GPU execution. [ggml/src/ggml-backend-meta.cpp:54-83](), [ggml/include/ggml-rpc.h:19-31](), [src/llama-moe-cache.h:33-40]()

Sources: [ggml/src/ggml-backend-meta.cpp:54-83](), [ggml/include/ggml-rpc.h:19-31](), [src/llama-moe-cache.h:33-40]()

---

## Overview of Multi-Device Strategies

The runtime can distribute model weights, KV caches, and computations across local accelerators and remote nodes. The GGML meta backend aggregates multiple simple backend devices into a composite device. Its context stores member devices and a split-state callback, reporting the sum of member memory and verifying that every member supports scheduled operations. [ggml/src/ggml-backend-meta.cpp:54-83](), [ggml/src/ggml-backend-meta.cpp:99-110](), [ggml/src/ggml-backend-meta.cpp:154-159]()

For distributed execution across network boundaries, the RPC backend (`ggml-rpc`) offloads operations to remote `ggml-rpc-server` instances.

### Multi-Device Inference Architecture (Code Entity Space)

```mermaid
flowchart LR
    llama_cli["llama-cli"]
    rpc_backend["ggml_backend_rpc_init()"]
    endpoint["RPC endpoint"]
    rpc_server["ggml-rpc-server"]
    rpc_devices["ggml_backend_dev_t devices"]
    meta_context["ggml_backend_meta_device_context"]
    members["simple_devs"]
    split_state["get_split_state"]

    llama_cli -->|"--rpc endpoint"| rpc_backend
    rpc_backend -->|"network requests"| endpoint
    endpoint --> rpc_server
    rpc_server -->|"exposes"| rpc_devices
    meta_context --> members
    meta_context --> split_state
```

The diagram connects user-facing RPC configuration to the RPC backend API and server, then shows the meta-device context's device collection and split-state callback. [tools/rpc/README.md:74-84](), [ggml/include/ggml-rpc.h:20-31](), [tools/rpc/rpc-server.cpp:170-182](), [ggml/src/ggml-backend-meta.cpp:54-64]()

Sources: [tools/rpc/README.md:74-84](), [ggml/include/ggml-rpc.h:20-31](), [tools/rpc/rpc-server.cpp:170-182](), [ggml/src/ggml-backend-meta.cpp:54-64]()

---

## MoE Expert Caching (`llama_moe_cache`)

For Mixture-of-Experts (MoE) models where expert weights exceed device VRAM capacity or reside on host memory, llama.cpp utilizes `llama_moe_cache` to keep recently and repeatedly used experts cached in device buffers. Each layer maintains a slot map in host memory, uploaded via copy callbacks when scheduled. [src/llama-moe-cache.h:33-40]()

`llama_moe_cache` uses a combined recency and frequency (CRF) LRU eviction policy per frequency class across expert groups, tracking token clocks and dynamic misses. [src/llama-moe-cache.cpp:21-48]()

### MoE Cache Architecture (Code Entity Space)

```mermaid
flowchart TD
    model["llama_model"]
    moe_cache["llama_moe_cache"]
    impl["llama_moe_cache::impl"]
    lru["moe_cache_lru"]
    build_lookup["build_lookup()"]
    build_experts["build_experts()"]
    copy["copy()"]

    model --> moe_cache
    moe_cache --> impl
    impl --> lru
    moe_cache --> build_lookup
    moe_cache --> build_experts
    moe_cache --> copy
```

The diagram maps the model-level initialization to `llama_moe_cache`, its internal implementation struct `impl`, the CRF LRU cache tracker `moe_cache_lru`, and key cache operations including `build_lookup`, `build_experts`, and `copy`. [src/llama-moe-cache.h:35-64](), [src/llama-moe-cache.cpp:21-57]()

Sources: [src/llama-moe-cache.h:35-64](), [src/llama-moe-cache.cpp:21-57]()

### Key MoE Cache Structures

| Component / Function | Role in MoE Caching |
|---|---|
| `llama_moe_cache_layer` | Defines the expert tensors (`up_exps`, `gate_exps`, `down_exps`, `gate_up_exps`) for an MoE layer. [src/llama-moe-cache.h:13-20]() |
| `llama_moe_cache_lookup` | Holds selected expert slot mappings (`slots`) and CPU miss identifiers (`cpu_ids`). [src/llama-moe-cache.h:23-27]() |
| `llama_moe_cache::build_lookup` | Builds expert lookups in the cache for a given ubatch before matrix multiplications. [src/llama-moe-cache.h:45-49]() |
| `llama_moe_cache::build_experts` | Constructs selected expert activations from the cache and host-resident fallback. [src/llama-moe-cache.h:51-54]() |
| `llama_moe_cache::copy` | Backend schedule copy callback that uploads missing cached experts during buffer transfers. [src/llama-moe-cache.h:56-57]() |

Sources: [src/llama-moe-cache.h:13-57]()

---

## RPC Backend for Distributed Inference

The RPC backend exposes GGML devices on remote hosts and lets a client communicate with one or more `ggml-rpc-server` instances to offload computation. Its public interface includes backend initialization, RPC buffer-type lookup, remote-device memory lookup, server startup, registry access, and server registration. [tools/rpc/README.md:7-9](), [ggml/include/ggml-rpc.h:19-31]()

The RPC implementation defines a packed `rpc_tensor` representation containing tensor identity, type, buffer reference, dimensions, strides, operation metadata, source references, view information, data reference, name, and use count. The protocol command enumeration includes buffer allocation and management, tensor transfer and copy, graph compute and recompute, device memory lookup, and communication initialization, all-reduce, and teardown commands. [ggml/src/ggml-rpc/ggml-rpc.cpp:33-83]()

### RPC Client-Server Architecture (Code Entity Space)

```mermaid
flowchart LR
    inference["llama-cli or llama-server"]
    rpc_option["--rpc host:port"]
    rpc_api["ggml_backend_rpc_init()"]
    socket["socket_t"]
    hello["RPC_CMD_HELLO"]
    command["RPC_CMD_GRAPH_COMPUTE"]
    rpc_server["ggml-rpc-server"]
    server_api["ggml_backend_rpc_start_server()"]
    device["ggml_backend_dev_t"]

    inference --> rpc_option
    rpc_option --> rpc_api
    rpc_api --> socket
    socket --> hello
    socket --> command
    socket -->|"TCP or negotiated RDMA"| rpc_server
    rpc_server --> server_api
    server_api --> device
```

The public API names the client initialization and server-start interfaces. The transport abstraction provides socket creation, data transfer, capability exchange, and transport identification. [ggml/include/ggml-rpc.h:19-31](), [ggml/src/ggml-rpc/transport.h:13-39](), [ggml/src/ggml-rpc/ggml-rpc.cpp:56-83](), [tools/rpc/README.md:98-107]()

Sources: [ggml/include/ggml-rpc.h:19-31](), [ggml/src/ggml-rpc/transport.h:13-39](), [ggml/src/ggml-rpc/ggml-rpc.cpp:56-83](), [tools/rpc/README.md:98-107]()

---

## Multi-Device Allocation and Buffer Planning

GGML handles multi-device buffer allocation via `ggml_backend_buft_alloc_buffer_n()` and planner routines [ggml/src/ggml-backend.cpp:48-89](). Tensors are evaluated against buffer alignment and maximum size limits, splitting across multiple buffers if required (`ggml_backend_buft_alloc_buffer_n_default`) [ggml/src/ggml-backend.cpp:91-158]().

Sources: [ggml/src/ggml-backend.cpp:48-158]()

---

## Summary

Multi-GPU and distributed inference in llama.cpp is achieved through device aggregation (meta backend), remote execution (RPC backend with TCP/RDMA transports), tensor splitting options (`--tensor-split`), and memory-efficient MoE expert caching (`llama_moe_cache`) for host-resident experts. [ggml/src/ggml-backend-meta.cpp:54-83](), [ggml/include/ggml-rpc.h:19-31](), [src/llama-moe-cache.h:33-40](), [tools/rpc/README.md:74-84]()

Sources: [ggml/src/ggml-backend-meta.cpp:54-83](), [ggml/include/ggml-rpc.h:19-31](), [src/llama-moe-cache.h:33-40](), [tools/rpc/README.md:74-84]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [examples/test-cmake/CMakeLists.txt](examples/test-cmake/CMakeLists.txt)

</details>



## Purpose and scope

This page is a high-level guide to developing and contributing to `llama.cpp`. It connects the build, test, CI/CD, and upstream GGML synchronization topics; use the child pages for implementation details. For user-facing build instructions, see [Installation and Building](#2.1).

Sources: [README.md:107-119]()

---

## Overview

Contributions span the core library, GGML and its backends, tools, tests, and conversion code. `CODEOWNERS` maps many of these areas to reviewers and collaborators, while `CONTRIBUTING.md` and `README.md` set expectations for proposing, testing, and maintaining changes. Changes should be focused and supportable across the project’s platforms and backends [README.md:120-126]().

### Contribution areas mapped to code entities

```mermaid
graph LR
    contributor["Contributor"]
    core["Core inference"]
    ggml["GGML tensor library"]
    tests["Tests"]
    tools["Tools and server"]
    conversion["Model conversion"]
    coreFiles["src/"]
    ggmlFiles["ggml/src/"]
    testFiles["tests/"]
    toolFiles["tools/server/"]
    conversionFiles["conversion/"]
    contributor --> core
    contributor --> ggml
    contributor --> tests
    contributor --> tools
    contributor --> conversion
    core --> coreFiles
    ggml --> ggmlFiles
    tests --> testFiles
    tools --> toolFiles
    conversion --> conversionFiles
```

Sources: [README.md:120-126]()

---

## Development Environment and Guidelines

### AI usage policy and agent guidelines

AI-assisted code is permitted under strict conditions, but contributors are responsible for understanding, reviewing, and defending every submitted change. Meaningful AI assistance must be disclosed according to the contribution guidance in `CONTRIBUTING.md` and related agent rules. The project emphasizes human understanding and long-term ownership of changes [README.md:120-126]().

### Coding standards and pull requests

Before starting, search for related issues and pull requests. Feature proposals should begin with discussion in an issue; bug-fix pull requests should include a reproducible issue and regression test. Keep changes focused, consider cross-platform compatibility, and avoid unnecessary dependencies [README.md:120-126]().

Sources: [README.md:120-126]()

---

## Build System and Configuration

The build and configuration guide covers the project’s CMake setup, platform configuration, cross-compilation, Swift package support, and the `app/` entry point. The root `CMakeLists.txt` manages options such as `LLAMA_BUILD_IS_DEV` [CMakeLists.txt:14-22]() and extra build artifacts [CMakeLists.txt:131-140](). For details, see [Build System and Configuration](#9.1).

### CMake component mapping

```mermaid
graph LR
    root["CMakeLists.txt"]
    cmake["cmake/"]
    testCmake["examples/test-cmake/CMakeLists.txt"]
    testTarget["test-cmake"]
    root --> testCmake
    cmake --> root
    testCmake --> testTarget
```

Sources: [CMakeLists.txt:1-50](), [examples/test-cmake/CMakeLists.txt:1-16]()

---

## Testing Infrastructure

Testing is part of the contribution workflow: bug fixes need regression tests, and GGML operator changes should include corresponding backend tests. Contributors are also asked to check perplexity and performance when relevant and to run the full CI locally where possible. For test organization and local execution guidance, see [Testing Infrastructure](#9.2). [README.md:107-119]()

### Test registration mapped to code entities

```mermaid
graph LR
    cmake["examples/test-cmake/CMakeLists.txt"]
    testTarget["test-cmake"]
    source["examples/test-cmake/test-cmake.cpp"]
    cmake --> testTarget
    testTarget --> source
```

Sources: [examples/test-cmake/CMakeLists.txt:1-16]()

---

## CI/CD Pipeline

CI/CD is a separate area of the developer workflow, with its detailed workflows, build matrix, release process, Docker images, Nix, and benchmarks covered by [CI/CD Pipeline](#9.3). The repository assigns workflows under `.github/workflows/` to handle continuous integration and release automation [README.md:12-14]().

Sources: [README.md:12-14]()

---

## GGML Synchronization and Contributing

GGML is an important contribution area, and the repository tracks ownership across its core and backend directories. Changes to GGML should follow the project’s testing guidance, including backend consistency checks for operator changes. Scripts under `scripts/` include sync-related paths, and the child page explains the synchronization workflow in detail. For details, see [GGML Synchronization and Contributing](#9.4). [README.md:74-75]()

### Contribution workflow mapped to code entities

```mermaid
graph LR
    proposal["Issue or discussion"]
    change["Focused code change"]
    test["Regression or backend test"]
    review["Pull request review"]
    readme["README.md"]
    testFiles["tests/"]
    ggmlFiles["ggml/src/"]
    proposal --> change
    change --> test
    test --> review
    readme --> proposal
    readme --> test
    test --> testFiles
    change --> ggmlFiles
```

Sources: [README.md:74-75, 120-126]()

### Pull request expectations

Separate unrelated changes into focused pull requests. Check for existing work first; include tests for bug fixes, and provide relevant quality or performance evidence when changes may affect inference. Maintainers wait for CI results before merging and may decline changes that do not fit the project’s architecture or maintenance capacity [README.md:120-126]().

Sources: [README.md:120-126]()

---

For detailed guidance, continue to the child pages:

- [Build System and Configuration](#9.1)
- [Testing Infrastructure](#9.2)
- [CI/CD Pipeline](#9.3)
- [GGML Synchronization and Contributing](#9.4)

---

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [common/CMakeLists.txt](common/CMakeLists.txt)
- [common/chat-tts-norm.cpp](common/chat-tts-norm.cpp)
- [common/chat-tts-norm.h](common/chat-tts-norm.h)
- [docs/tts-norm-patterns.md](docs/tts-norm-patterns.md)
- [examples/test-cmake/CMakeLists.txt](examples/test-cmake/CMakeLists.txt)
- [ggml/CMakeLists.txt](ggml/CMakeLists.txt)
- [ggml/cmake/common.cmake](ggml/cmake/common.cmake)
- [ggml/src/ggml-cuda/CMakeLists.txt](ggml/src/ggml-cuda/CMakeLists.txt)
- [ggml/src/ggml-cuda/convert.cu](ggml/src/ggml-cuda/convert.cu)
- [ggml/src/ggml-cuda/convert.cuh](ggml/src/ggml-cuda/convert.cuh)
- [ggml/src/ggml-cuda/cpy.cu](ggml/src/ggml-cuda/cpy.cu)
- [ggml/src/ggml-cuda/fattn-common.cuh](ggml/src/ggml-cuda/fattn-common.cuh)
- [ggml/src/ggml-cuda/fattn-vec.cuh](ggml/src/ggml-cuda/fattn-vec.cuh)
- [ggml/src/ggml-cuda/fp8.cu](ggml/src/ggml-cuda/fp8.cu)
- [ggml/src/ggml-hexagon/CMakeLists.txt](ggml/src/ggml-hexagon/CMakeLists.txt)
- [scripts/chat_tts_norm.py](scripts/chat_tts_norm.py)

</details>



## Purpose and Scope

This page describes the CMake configuration visible in the supplied build files: project setup, major options, GGML configuration, selected platform and backend behavior, and the relationships among configured targets. The repository’s build guide documents CMake as the build system; the root `Makefile` intentionally stops with an error directing users to that guide. [docs/build.md:33-40](), [Makefile:6-9]()

The requested scope also includes cross-compilation toolchains, Swift packaging, and the `app/` entry point. The supplied contents identify some related paths but do not include their file contents or line numbers, so this page does not infer their implementation details. [CMakeLists.txt:1-185]()

Sources: [docs/build.md:33-40](), [Makefile:6-9](), [CMakeLists.txt:1-185]()

---

## Build System Architecture

The root `CMakeLists.txt` establishes the `llama.cpp` project, version, module search path, output directories, and top-level options. It sets the runtime and library output directories to `${CMAKE_BINARY_DIR}/bin`; when configured as a standalone project, it also includes `git-vars`. [CMakeLists.txt:1-49]()

The root project configures GGML options before the GGML subproject is built, and the `ggml/src/CMakeLists.txt` applies compiler, warning, sanitizer, and platform settings used by GGML targets. The supplied root-file excerpt ends before the complete subdirectory and target wiring, so this description limits the hierarchy to directly visible configuration. [CMakeLists.txt:150-172](), [ggml/src/CMakeLists.txt:1-35]()

### Build System Structure and Code Entities

This diagram bridges natural language concepts to concrete code entities (CMake files and targets) shown in the supplied contents, using symbols and names that appear directly in the codebase. [CMakeLists.txt:1-49](), [CMakeLists.txt:150-172](), [ggml/CMakeLists.txt:1-12](), [ggml/src/CMakeLists.txt:1-3](), [common/CMakeLists.txt:41-59](), [tools/server/CMakeLists.txt:3-7]()

**Diagram: Root configuration and visible project targets**

```mermaid
graph TB
    ROOT["CMakeLists.txt"]
    GGML["ggml/CMakeLists.txt"]
    GGMLSRC["ggml/src/CMakeLists.txt"]
    COMMON["common/CMakeLists.txt"]
    COMMONBASE["llama-common-base"]
    COMMONLIB["llama-common"]
    SERVER["tools/server/CMakeLists.txt"]
    SERVERCTX["server-context"]
    SERVERIMPL["llama-server-impl"]
    SERVERTARGET["llama-server"]

    ROOT --> GGML
    ROOT --> GGMLSRC
    ROOT --> COMMON
    COMMON --> COMMONBASE
    COMMON --> COMMONLIB
    SERVER --> SERVERCTX
    SERVER --> SERVERIMPL
    SERVER --> SERVERTARGET
    SERVERCTX --> SERVERIMPL
    SERVERIMPL --> SERVERTARGET
```

Sources: [CMakeLists.txt:1-49](), [CMakeLists.txt:150-172](), [ggml/CMakeLists.txt:1-12](), [ggml/src/CMakeLists.txt:1-3](), [common/CMakeLists.txt:41-59](), [tools/server/CMakeLists.txt:3-7](), [tools/server/CMakeLists.txt:38-73]()

### Build Metadata and Data Flow

The root project includes `cmake/build-info.cmake` and `cmake/common.cmake`. Separately, `common/CMakeLists.txt` detects a Git directory when available, arranges for the Git index to trigger reconfiguration, configures `build-info.cpp` from `build-info.cpp.in`, and compiles the generated file into the `llama-common-base` static library. [CMakeLists.txt:150-159](), [common/CMakeLists.txt:9-43]()

GGML has its own version and commit metadata logic: its CMake file declares a base version, attempts to obtain the current commit and dirty state using Git, and falls back to the commit string `unknown` when no commit was obtained. [ggml/CMakeLists.txt:5-40]()

**Diagram: Build metadata generation**

```mermaid
sequenceDiagram
    participant ROOT as "CMakeLists.txt"
    participant COMMON as "common/CMakeLists.txt"
    participant GIT as "Git directory and index"
    participant TEMPLATE as "build-info.cpp.in"
    participant GENERATED as "build-info.cpp"
    participant TARGET as "llama-common-base"

    ROOT->>COMMON: "Configure common subproject"
    COMMON->>GIT: "Check .git and index"
    COMMON->>TEMPLATE: "configure_file"
    TEMPLATE->>GENERATED: "Generate source file"
    GENERATED->>TARGET: "Compile into static library"
```

Sources: [CMakeLists.txt:150-159](), [common/CMakeLists.txt:9-43]()

---

## Build Configuration Options

### Core CMake Options in `llama.cpp`

The root CMake file declares project and feature options, selects defaults based on the build context, and configures outputs and platform behavior. `LLAMA_BUILD_IS_DEV` defaults to `ON`, producing the version string with a `-dev` suffix. The standalone state is determined by whether the root source directory is also the CMake source directory. [CMakeLists.txt:5-23](), [CMakeLists.txt:43-49]()

| Option | Default or selection rule | Purpose |
|---|---|---|
| `LLAMA_BUILD_IS_DEV` | `ON` | Selects a development version suffix. [CMakeLists.txt:11-23]() |
| `LLAMA_USE_SYSTEM_GGML` | `OFF` | Declares whether to use system `libggml`. [CMakeLists.txt:51]() |
| `LLAMA_WASM_MEM64` | `ON` | Enables the WASM memory64 compile and link options when building with Emscripten. [CMakeLists.txt:53-64]() |
| `BUILD_SHARED_LIBS` | `OFF` for Emscripten and MinGW; otherwise `ON` | Selects shared-library defaults, unless overridden. [CMakeLists.txt:55-79]() |
| `LLAMA_BUILD_COMMON` | `LLAMA_STANDALONE` | Controls building the common utilities library. [CMakeLists.txt:128-130]() |
| `LLAMA_BUILD_TESTS`, `LLAMA_BUILD_TOOLS`, `LLAMA_BUILD_EXAMPLES`, `LLAMA_BUILD_SERVER`, `LLAMA_BUILD_APP` | Each defaults to `LLAMA_STANDALONE` | Control whether the corresponding tests, tools, examples, server, or unified binary are built. [CMakeLists.txt:131-139]() |
| `LLAMA_BUILD_UI` | `OFF` | Controls building the embedded server Web UI. [CMakeLists.txt:136-139]() |
| `LLAMA_USE_PREBUILT_UI` | `ON` | Controls use of a prebuilt UI when available. [CMakeLists.txt:136-139]() |
| `LLAMA_TOOLS_INSTALL` | `OFF` on iOS; otherwise defaults to `LLAMA_STANDALONE` | Selects the default for tool installation. [CMakeLists.txt:98-102](), [CMakeLists.txt:141-142]() |
| `LLAMA_SUBPROCESS` | `OFF` on iOS, Android, Emscripten, and WASI; otherwise `ON` | Controls subprocess support. [CMakeLists.txt:104-110](), [CMakeLists.txt:145-147]() |
| `LLAMA_OPENSSL` | `ON` | Declares the OpenSSL feature option for HTTPS support. [CMakeLists.txt:144-147]() |
| `LLAMA_LLGUIDANCE` | `OFF` | Declares the LLGuidance integration option. [CMakeLists.txt:144-147]() |

The root project sets compile database export on and defaults `CMAKE_BUILD_TYPE` to `Release` for non-Xcode, non-MSVC single-configuration cases where no build type was supplied. The documented local build uses `cmake -B build` followed by `cmake --build build --config Release`. [CMakeLists.txt:28-35](), [docs/build.md:33-40]()

Sources: [CMakeLists.txt:5-23](), [CMakeLists.txt:28-49](), [CMakeLists.txt:51-110](), [CMakeLists.txt:116-147](), [docs/build.md:33-40]()

### GGML-Specific Build Options

`ggml/CMakeLists.txt` declares GGML’s shared-library and dynamic-backend options, platform-dependent defaults, general build controls, sanitizer switches, and CPU instruction-set options. When cross-compiling or when `SOURCE_DATE_EPOCH` is defined, `GGML_NATIVE_DEFAULT` is set to `OFF`; otherwise it defaults to `ON`. [ggml/CMakeLists.txt:85-110]()

| Option or group | Default or selection rule | Purpose |
|---|---|---|
| `BUILD_SHARED_LIBS` | `OFF` for Emscripten and MinGW; otherwise `ON` | Selects GGML shared-library default. [ggml/CMakeLists.txt:66-85]() |
| `GGML_BACKEND_DL` | `OFF` | Requests dynamic backend libraries; requires shared libraries according to the option description. [ggml/CMakeLists.txt:85-87]() |
| `GGML_NATIVE` | Defaults according to cross-compilation and reproducible-build conditions | Controls optimization for the current system. [ggml/CMakeLists.txt:105-110](), [ggml/CMakeLists.txt:121-125]() |
| `GGML_LTO` | `OFF` | Controls link-time optimization. [ggml/CMakeLists.txt:121-125]() |
| `GGML_CCACHE` | `ON` | Enables the CMake logic that looks for `ccache` or `sccache`. [ggml/CMakeLists.txt:121-125](), [ggml/src/CMakeLists.txt:68-89]() |
| `GGML_SANITIZE_THREAD`, `GGML_SANITIZE_ADDRESS`, `GGML_SANITIZE_UNDEFINED` | `OFF` | Select thread, address, and undefined-behavior sanitizers. [ggml/CMakeLists.txt:135-138]() |
| CPU instruction options | A mixture of `INS_ENB`, explicit `ON`, and explicit `OFF` defaults | Configure x86, LoongArch, RISC-V, and VXE-related instruction support. [ggml/CMakeLists.txt:140-181]() |
| `GGML_METAL`, `GGML_BLAS`, `GGML_BLAS_VENDOR` | Metal and BLAS default `ON` on Apple; both `OFF` elsewhere; vendor defaults to `Apple` or `Generic` | Set platform-specific Metal and BLAS defaults. [ggml/CMakeLists.txt:95-103]() |
| `GGML_CPU_REPACK`, `GGML_CPU_KLEIDIAI`, `GGML_CPU_HBM` | Repack defaults `ON`; KleidiAI and HBM default `OFF` | Select optional CPU memory and optimization features. [ggml/CMakeLists.txt:151-153]() |

The root project overrides GGML warning options with the corresponding `LLAMA_*` settings. It also establishes default values for `GGML_LLAMAFILE` and `GGML_CUDA_GRAPHS` when those options have not already been defined. [CMakeLists.txt:161-172]()

GGML’s source CMake configuration applies sanitizer flags for non-MSVC compilers, warning flags when `GGML_ALL_WARNINGS` is enabled, optional `-Werror` behavior, and interprocedural optimization when supported. [ggml/src/CMakeLists.txt:11-66]()

Sources: [ggml/CMakeLists.txt:66-110](), [ggml/CMakeLists.txt:121-181](), [CMakeLists.txt:161-172](), [ggml/src/CMakeLists.txt:11-66]()

---

## Platform and Architecture Support

### CPU Backend Variants and SIMD Instruction Flags

The visible GGML options include x86 controls such as `GGML_SSE42`, `GGML_AVX`, `GGML_AVX2`, `GGML_AVX512`, FMA, F16C, and AMX flags; LoongArch controls `GGML_LASX` and `GGML_LSX`; and RISC-V controls including `GGML_RVV`, `GGML_RV_ZFH`, and `GGML_RV_ZVFH`. The defaults are not uniform: several x86 options use `INS_ENB`, while other options are explicitly enabled or disabled. [ggml/CMakeLists.txt:140-181]()

The `ggml/src/CMakeLists.txt` calls `ggml_get_system_arch()` after reporting `CMAKE_SYSTEM_PROCESSOR`, then reports the resulting `GGML_SYSTEM_ARCH`. For non-MSVC builds, it also applies optional static-link and `gprof` settings. [ggml/src/CMakeLists.txt:102-128]()

Sources: [ggml/CMakeLists.txt:140-181](), [ggml/src/CMakeLists.txt:102-128]()

### GPU and Accelerator Backends

The supplied backend CMake files show backend-specific configuration for CUDA, HIP, and Hexagon. CUDA configuration finds the toolkit, selects CUDA architectures when none are explicitly set, enables the CUDA language, gathers CUDA sources, and creates the `ggml-cuda` backend library. [ggml/src/ggml-cuda/CMakeLists.txt:16-72](), [ggml/src/ggml-cuda/CMakeLists.txt:114-137]()

The HIP configuration selects a ROCm path, configures the HIP compiler mode, finds HIP and its BLAS dependencies, and creates `ggml-hip` from shared CUDA-derived sources. It rejects static linking for HIP/ROCm. [ggml/src/ggml-hip/CMakeLists.txt:1-48](), [ggml/src/ggml-hip/CMakeLists.txt:60-79](), [ggml/src/ggml-hip/CMakeLists.txt:124-144]()

Hexagon backend configuration uses the Hexagon SDK and tools paths (`HEXAGON_SDK_ROOT`, `HEXAGON_TOOLS_ROOT`), builds IDL interfaces (`htp_iface`), and defines DSP skel targets across versions `v73` to `v85` [ggml/src/ggml-hexagon/CMakeLists.txt:1-105]().

At runtime, `ggml_backend_registry` registers compiled-in backends under their corresponding `GGML_USE_*` definitions. Its constructor includes registrations for backends such as CUDA, Metal, SYCL, Vulkan, WebGPU, OpenCL, CANN, RPC, and CPU; Vulkan registration is skipped when `GGML_DISABLE_VULKAN` is set. [ggml/src/ggml-backend-reg.cpp:28-90](), [ggml/src/ggml-backend-reg.cpp:115-174]()

For Emscripten builds, the root CMake file sets shared libraries off by default, adds memory-growth linking, and optionally adds memory64 compile and link options. The `LLAMA_BUILD_HTML` option controls whether the executable suffix is set to `.html`. [CMakeLists.txt:53-70]()

Sources: [ggml/src/ggml-cuda/CMakeLists.txt:16-72](), [ggml/src/ggml-cuda/CMakeLists.txt:114-137](), [ggml/src/ggml-hip/CMakeLists.txt:1-48](), [ggml/src/ggml-hip/CMakeLists.txt:60-79](), [ggml/src/ggml-hip/CMakeLists.txt:124-144](), [ggml/src/ggml-hexagon/CMakeLists.txt:1-105](), [ggml/src/ggml-backend-reg.cpp:28-90](), [ggml/src/ggml-backend-reg.cpp:115-174](), [CMakeLists.txt:53-70]()

---

## Dependency and Backend Registration

### External Libraries and Build-time Helpers

The root CMake file declares `LLAMA_OPENSSL` and `LLAMA_LLGUIDANCE` as options. The supplied excerpt does not show the OpenSSL discovery or linking logic, so it establishes the option but not the complete dependency behavior. [CMakeLists.txt:144-147]()

When `LLAMA_LLGUIDANCE` is enabled, `common/CMakeLists.txt` declares an external project that fetches LLGuidance, builds its Rust package in release mode, imports the resulting static library, and links it into `llama-common`. [common/CMakeLists.txt:156-185]()

The backend registry stores backend registrations and device handles. Its `register_backend()` method ignores null and duplicate registrations, appends the backend, and registers each device exposed by that backend. The constructor invokes it for compiled-in backends selected by preprocessor definitions. [ggml/src/ggml-backend-reg.cpp:115-174](), [ggml/src/ggml-backend-reg.cpp:186-218]()

**Diagram: CMake backend selection to runtime registration**

```mermaid
flowchart LR
    OPTION["GGML backend build configuration"]
    DEFINITION["GGML_USE_* compile definition"]
    REGISTRY["ggml_backend_registry constructor"]
    REGISTER["register_backend"]
    DEVICES["register_device"]
    RUNTIME["Registered backend and devices"]

    OPTION --> DEFINITION
    DEFINITION --> REGISTRY
    REGISTRY --> REGISTER
    REGISTER --> DEVICES
    DEVICES --> RUNTIME
```

Sources: [ggml/CMakeLists.txt:85-87](), [ggml/src/ggml-hip/CMakeLists.txt:81-86](), [ggml/src/ggml-backend-reg.cpp:115-174](), [ggml/src/ggml-backend-reg.cpp:186-218]()

---

## Build Presets, Cross-Compilation, and Packaging

### Cross-Compilation Toolchains and Platform Configuration

The supplied root CMake file disables the default `LLAMA_SUBPROCESS` setting for iOS, Android, Emscripten, and WASI, and disables default tool installation on iOS. [CMakeLists.txt:98-110]()

The GGML configuration similarly turns off the default `GGML_NATIVE` optimization selection when CMake reports cross-compilation or when `SOURCE_DATE_EPOCH` is defined. This avoids using the normal native-build default in those configurations. [ggml/CMakeLists.txt:105-110]()

The provided contents do not include the files under `cmake/` that implement platform toolchains, nor do they include a CMake preset file. Specific toolchain names, preset names, and cross-compilation command lines therefore cannot be established from the supplied file excerpts. The build guide does show a Windows ARM64 preset invocation, but the preset’s definition is not included here. [docs/build.md:69-80]()

Sources: [CMakeLists.txt:98-110](), [ggml/CMakeLists.txt:105-110](), [docs/build.md:69-80]()

### Swift Package and Unified Binary

The supplied file list names Swift-related build material only indirectly through the requested topic; it does not provide a Swift package manifest or its contents. As a result, this page cannot describe package targets, platform constraints, or how Swift links llama.cpp.

The root CMake file declares `LLAMA_BUILD_APP`, defaulting to `LLAMA_STANDALONE`, and describes it as controlling the unified binary. The supplied contents do not include `app/CMakeLists.txt` or `app/llama.cpp`, so the target composition and entry-point dispatch behavior are not detailed here. [CMakeLists.txt:131-139]()

Sources: [CMakeLists.txt:131-139]()

---

## Target Composition Examples

The common build defines `llama-common-base` as a static library containing generated build information, then defines `llama-common` with common utilities and links it to `llama-common-base`, `llama`, threads, and other declared dependencies. [common/CMakeLists.txt:36-48](), [common/CMakeLists.txt:54-70](), [common/CMakeLists.txt:132-153](), [common/CMakeLists.txt:188-193]()

The server CMake file defines `server-context`, then `llama-server-impl`, and finally the `llama-server` executable. The executable links to the implementation library; the implementation links to `server-context`, `llama-ui`, and `cpp-httplib`. [tools/server/CMakeLists.txt:3-36](), [tools/server/CMakeLists.txt:38-73]()

**Diagram: Server target dependency flow**

```mermaid
flowchart TB
    MAIN["llama-server main.cpp"]
    EXEC["llama-server executable"]
    IMPL["llama-server-impl"]
    CTX["server-context"]
    COMMON["llama-common"]
    MTMD["mtmd"]
    UI["llama-ui"]
    HTTP["cpp-httplib"]

    MAIN --> EXEC
    EXEC --> IMPL
    IMPL --> CTX
    IMPL --> UI
    IMPL --> HTTP
    CTX --> COMMON
    CTX --> MTMD
```

Sources: [tools/server/CMakeLists.txt:3-36](), [tools/server/CMakeLists.txt:38-73]()

---

## Build Workflow

The documented CPU build configures a build directory with CMake and builds it with the Release configuration. For single-configuration generators, `CMAKE_BUILD_TYPE` selects the build type at configure time; the root CMake file also defaults that setting to `Release` in the applicable non-Xcode, non-MSVC case. [docs/build.md:33-40](), [CMakeLists.txt:28-35]()

GGML can use `ccache` or `sccache` when `GGML_CCACHE` is enabled and neither compiler launcher is already set. The configuration searches for those programs and sets a global compile launch rule when one is found. [ggml/CMakeLists.txt:121-125](), [ggml/src/CMakeLists.txt:68-89]()

The documented static-library build sets `BUILD_SHARED_LIBS=OFF`; GGML’s dynamic-backend option, by contrast, requires shared libraries and the GGML source configuration reports a fatal error if `GGML_BACKEND_DL` is enabled while shared libraries are disabled. [docs/build.md:63-67](), [ggml/CMakeLists.txt:85-87](), [ggml/src/CMakeLists.txt:186-190]()

Sources: [docs/build.md:33-40](), [docs/build.md:63-67](), [CMakeLists.txt:28-35](), [ggml/CMakeLists.txt:121-125](), [ggml/src/CMakeLists.txt:68-89](), [ggml/src/CMakeLists.txt:186-190]()

---

## Summary Diagram: Configuration Concepts and Code Entities

The diagram bridges high-level configuration concepts to exact CMake files and runtime entities present in the codebase. [CMakeLists.txt:5-23](), [CMakeLists.txt:116-147](), [ggml/CMakeLists.txt:85-110](), [ggml/src/ggml-cuda/CMakeLists.txt:16-72](), [ggml/src/ggml-backend-reg.cpp:115-174](), [common/CMakeLists.txt:36-59](), [tools/server/CMakeLists.txt:3-7]()

```mermaid
graph LR
    OPTIONS["Build options"]
    ROOT["CMakeLists.txt"]
    GGML_OPTIONS["GGML options"]
    GGML_CMAKE["ggml/CMakeLists.txt"]
    CUDA_CONFIG["CUDA toolkit and architecture configuration"]
    CUDA_FILE["ggml/src/ggml-cuda/CMakeLists.txt"]
    REGISTRY["ggml_backend_registry"]
    REGISTRY_FILE["ggml/src/ggml-backend-reg.cpp"]
    BUILDINFO["Build metadata generation"]
    COMMON_FILE["common/CMakeLists.txt"]
    SERVER_TARGETS["Server target composition"]
    SERVER_FILE["tools/server/CMakeLists.txt"]

    OPTIONS --> ROOT
    ROOT --> GGML_OPTIONS
    GGML_OPTIONS --> GGML_CMAKE
    CUDA_CONFIG --> CUDA_FILE
    CUDA_FILE --> REGISTRY
    REGISTRY_FILE --> REGISTRY
    BUILDINFO --> COMMON_FILE
    SERVER_TARGETS --> SERVER_FILE
```

Sources: [CMakeLists.txt:5-23](), [CMakeLists.txt:116-147](), [ggml/CMakeLists.txt:85-110](), [ggml/src/ggml-cuda/CMakeLists.txt:16-72](), [ggml/src/ggml-backend-reg.cpp:115-174](), [common/CMakeLists.txt:36-59](), [tools/server/CMakeLists.txt:3-7]()

---

## References

- Root project configuration and options: [CMakeLists.txt:1-49](), [CMakeLists.txt:51-110](), [CMakeLists.txt:116-172]()
- GGML project defaults and options: [ggml/CMakeLists.txt:1-40](), [ggml/CMakeLists.txt:66-181]()
- GGML compiler and platform configuration: [ggml/src/CMakeLists.txt:1-35](), [ggml/src/CMakeLists.txt:58-128]()
- Common-library targets and build metadata: [common/CMakeLists.txt:9-48](), [common/CMakeLists.txt:54-70](), [common/CMakeLists.txt:132-193]()
- CUDA backend configuration: [ggml/src/ggml-cuda/CMakeLists.txt:16-72](), [ggml/src/ggml-cuda/CMakeLists.txt:114-143]()
- HIP backend configuration: [ggml/src/ggml-hip/CMakeLists.txt:1-48](), [ggml/src/ggml-hip/CMakeLists.txt:60-79](), [ggml/src/ggml-hip/CMakeLists.txt:124-144]()
- Hexagon backend configuration: [ggml/src/ggml-hexagon/CMakeLists.txt:1-105]()
- Backend registry: [ggml/src/ggml-backend-reg.cpp:28-90](), [ggml/src/ggml-backend-reg.cpp:115-174](), [ggml/src/ggml-backend-reg.cpp:186-218]()
- Server CMake targets: [tools/server/CMakeLists.txt:3-36](), [tools/server/CMakeLists.txt:38-73]()
- Build instructions and Makefile transition: [docs/build.md:33-40](), [Makefile:6-9]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-ibm.yml](.github/workflows/build-ibm.yml)
- [cmake/download-models.cmake](cmake/download-models.cmake)
- [common/jinja/lexer.h](common/jinja/lexer.h)
- [common/jinja/parser.cpp](common/jinja/parser.cpp)
- [common/jinja/runtime.cpp](common/jinja/runtime.cpp)
- [common/jinja/runtime.h](common/jinja/runtime.h)
- [examples/eval-callback/CMakeLists.txt](examples/eval-callback/CMakeLists.txt)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/test-jinja.cpp](tests/test-jinja.cpp)
- [tests/test-kv-cache.cpp](tests/test-kv-cache.cpp)
- [tests/test-quantize-be.sh](tests/test-quantize-be.sh)
- [tools/server/tests/README.md](tools/server/tests/README.md)
- [tools/server/tests/unit/test_basic.py](tools/server/tests/unit/test_basic.py)
- [tools/server/tests/unit/test_compat_anthropic.py](tools/server/tests/unit/test_compat_anthropic.py)
- [tools/server/tests/unit/test_lora.py](tools/server/tests/unit/test_lora.py)
- [tools/server/tests/unit/test_slot_save.py](tools/server/tests/unit/test_slot_save.py)
- [ty.toml](ty.toml)

</details>



## Purpose and Scope

This page describes the testing infrastructure across the `llama.cpp` codebase, including CMake/CTest build helpers, C++ component and sampler tests, KV cache configuration tests, Jinja template engine tests, pytest-based server integration tests, and platform-specific backend validation suites (such as big-endian quantization tests). [tests/CMakeLists.txt:1-163](), [tests/test-kv-cache.cpp:1-105](), [tests/test-jinja.cpp:1-90](), [tests/test-quantize-be.sh:1-61](), [tools/server/tests/README.md:1-137]()

Sources: [tests/CMakeLists.txt:1-163](), [tests/test-kv-cache.cpp:1-105](), [tests/test-jinja.cpp:1-90](), [tests/test-quantize-be.sh:1-61](), [tools/server/tests/README.md:1-137]()

---

## Test Organization and Architecture

The C++ testing framework is built around reusable CMake helper functions defined in `tests/CMakeLists.txt`. The function `llama_build` compiles test executables linking against `llama-common` by default; `llama_test` registers test executables with CTest; and `llama_build_and_test` combines both compilation and CTest registration. [tests/CMakeLists.txt:3-135]()

### CMake-Based Build and Test Framework

Test registrations support custom names, working directories, and CTest labels (defaulting to `main`). Specialized tests like tokenizer validation build `test-tokenizer-0` once and register it multiple times against various vocabulary GGUF files with the `behavior` label [tests/CMakeLists.txt:33-163]().

Sources: [tests/CMakeLists.txt:3-163]()

### Test Domains Mapped to Code Entities

The following diagram maps high-level testing domains to their concrete code entities and files within the codebase.

**Diagram: Test domains and code entity mapping**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        TokenizerValidation["Tokenizer vocabulary behavior"]
        KV siis["KV cache layer and type constraints"]
        TemplateValidation["Jinja runtime template rendering"]
        ServerAPIValidation["HTTP server endpoint behavior"]
        QuantizationBE["Big-endian quantization validation"]
    end

    subgraph "Code_Entity_Space"
        TokenizerTarget["tests/CMakeLists.txt: test-tokenizer-0"]
        KVTest["tests/test-kv-cache.cpp: main"]
        JinjaMain["tests/test-jinja.cpp: main"]
        ServerBasic["tools/server/tests/unit/test_basic.py"]
        ServerSlot["tools/server/tests/unit/test_slot_save.py"]
        QuantBE["tests/test-quantize-be.sh"]
    end

    TokenizerValidation --> TokenizerTarget
    KV siis --> KVTest
    TemplateValidation --> JinjaMain
    ServerAPIValidation --> ServerBasic
    ServerAPIValidation --> ServerSlot
    QuantizationBE --> QuantBE
```

Sources: [tests/CMakeLists.txt:137-163](), [tests/test-kv-cache.cpp:18-105](), [tests/test-jinja.cpp:47-90](), [tools/server/tests/unit/test_basic.py:15-74](), [tools/server/tests/unit/test_slot_save.py:20-80](), [tests/test-quantize-be.sh:1-174]()

---

## Core C++ Test Suites and Implementation Details

### KV Cache Validation (`test-kv-cache.cpp`)
`tests/test-kv-cache.cpp` verifies model-specific KV cache layout constraints, layer initializations, and type restrictions (such as FP8 `GGML_TYPE_F8_E4M3` support across architectures like `LLM_ARCH_DEEPSEEK2`, `LLM_ARCH_GEMMA4`, etc.). It initializes test models using `init_model` and asserts correct error messaging or shared tensor scaling parameters via `llama_kv_cache`. [tests/test-kv-cache.cpp:7-101]()

Sources: [tests/test-kv-cache.cpp:7-101]()

### Jinja Runtime Tests (`test-jinja.cpp`)
`tests/test-jinja.cpp` exercises the built-in Jinja template engine (`common/jinja/`) covering whitespace control, conditionals, loops, filters, macros, and string methods. It instantiates a `testing` runner in `main` to execute named test cases [tests/test-jinja.cpp:47-90]().

**Diagram: Jinja test execution flow**

```mermaid
flowchart TD
    Main["tests/test-jinja.cpp: main"]
    Filter["testing::set_filter"]
    TestDispatch["testing::test"]
    TemplateTest["test_template"]
    RuntimeExec["jinja/runtime.cpp execution"]
    Assertion["Assertion against expected output"]

    Main --> Filter
    Main --> TestDispatch
    TestDispatch --> TemplateTest
    TemplateTest --> RuntimeExec
    RuntimeExec --> Assertion
```

Sources: [tests/test-jinja.cpp:47-90](), [common/jinja/runtime.cpp:1-32]()

---

## Server Integration Testing

End-to-end integration tests for `llama-server` reside in `tools/server/tests/` and are written in Python using `pytest` [tools/server/tests/README.md:1-3]().

### Test Organization and Execution (`tools/server/tests/`)
The test suite utilizes server presets (`ServerPreset.tinyllama2()`, `ServerPreset.tinygemma3()`) to spawn test server instances. Key test modules include:
- `test_basic.py`: Verifies server startup, `/health`, `/props`, `/models`, multi-address bindings, and `/slots` endpoints [tools/server/tests/unit/test_basic.py:15-145]().
- `test_slot_save.py`: Tests KV cache save/restore functionality across slots, legacy token lists, and live draft state preservation [tools/server/tests/unit/test_slot_save.py:20-184]().
- `test_compat_anthropic.py`: Validates Anthropic-compatible `/v1/messages` endpoints and streaming events [tools/server/tests/unit/test_compat_anthropic.py:42-183]().

To run server integration tests locally:
```shell
cd tools/server/tests
pip install -r requirements.txt
./tests.sh
```
Optional environment variables such as `PORT`, `LLAMA_SERVER_BIN_PATH`, `DEBUG`, `N_GPU_LAYERS`, and `SLOW_TESTS=1` configure test behavior [tools/server/tests/README.md:26-40](). For debugging against an external server instance, `DEBUG_EXTERNAL=1` can be set alongside `gdb` [tools/server/tests/README.md:110-137]().

Sources: [tools/server/tests/README.md:1-137](), [tools/server/tests/unit/test_basic.py:1-145](), [tools/server/tests/unit/test_slot_save.py:1-184](), [tools/server/tests/unit/test_compat_anthropic.py:1-183]()

---

## Specialized Backend and Platform Tests

Platform-specific and hardware-accelerated test pipelines are integrated into CI workflows (such as `.github/workflows/build-ibm.yml`) and specialized scripts:
- **Big-Endian Quantization Tests (`test-quantize-be.sh`)**: Validates quantization correctness and perplexity ceilings across data types (`F32`, `F16`, `Q4_0`, `Q4_K`, `IQ4_NL`, etc.) on big-endian `s390x` hosts [tests/test-quantize-be.sh:1-174]().
- **Evaluation Callbacks (`eval-callback`)**: Example targets under `examples/eval-callback/CMakeLists.txt` test callback mechanisms during model evaluation [examples/eval-callback/CMakeLists.txt:1-27]().

Sources: [.github/workflows/build-ibm.yml:1-193](), [tests/test-quantize-be.sh:1-174](), [examples/eval-callback/CMakeLists.txt:1-27]()

---

## Running Tests Locally

Developers can run local tests via CMake/CTest and Python test runners:

1. **C++ Unit Tests via CMake & CTest**:
   ```shell
   cmake -B build -DLLAMA_BUILD_TESTS=ON
   cmake --build build -j
   cd build
   ctest --output-on-failure
   ```
2. **Filtering by Label**:
   ```shell
   ctest -L behavior --verbose
   ```
3. **Server Integration Tests**:
   ```shell
   cd tools/server/tests
   ./tests.sh unit/test_basic.py -v
   ```

Sources: [tests/CMakeLists.txt:33-87](), [tools/server/tests/README.md:14-105]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devops/cpu.Dockerfile](.devops/cpu.Dockerfile)
- [.devops/vulkan.Dockerfile](.devops/vulkan.Dockerfile)
- [.github/workflows/build-3rd-party.yml](.github/workflows/build-3rd-party.yml)
- [.github/workflows/build-and-test-snapdragon.yml](.github/workflows/build-and-test-snapdragon.yml)
- [.github/workflows/build-android.yml](.github/workflows/build-android.yml)
- [.github/workflows/build-cache.yml](.github/workflows/build-cache.yml)
- [.github/workflows/build-cpu.yml](.github/workflows/build-cpu.yml)
- [.github/workflows/build-cross.yml](.github/workflows/build-cross.yml)
- [.github/workflows/build-sycl.yml](.github/workflows/build-sycl.yml)
- [.github/workflows/build-virtgpu.yml](.github/workflows/build-virtgpu.yml)
- [.github/workflows/build-vulkan.yml](.github/workflows/build-vulkan.yml)
- [.github/workflows/ci-self-hosted-webgpu.yml](.github/workflows/ci-self-hosted-webgpu.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



## Purpose and Scope

This page documents the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for `llama.cpp`. This includes GitHub Actions workflows orchestrating cross-platform compilation, hardware-accelerated backend testing (CPU, Vulkan, SYCL, WebGPU, Snapdragon), caching strategies (`ccache` and Hugging Face buckets), containerized multi-stage Docker builds via `.devops/`, release automation, and Nix package derivations.

Sources: [.github/workflows/release.yml:1-44](), [.github/workflows/build-vulkan.yml:1-43](), [.github/workflows/build-sycl.yml:1-40](), [.devops/cpu.Dockerfile:1-50]()

## Overview

The CI/CD pipelines use event triggers (such as `push`, `pull_request`, `workflow_dispatch`, and scheduled cron jobs) along with path filters to optimize resource consumption. Workflows are partitioned by targeted hardware backends, ensuring modular and isolated test execution.

Sources: [.github/workflows/release.yml:3-28](), [.github/workflows/ci-self-hosted-webgpu.yml:1-35](), [.github/workflows/build-vulkan.yml:1-26](), [.github/workflows/build-sycl.yml:1-30]()

### Workflow Responsibilities

| Workflow File | Target Accelerator / Scope | Key Responsibility |
|---|---|---|
| `release.yml` | Multi-Platform (macOS, Ubuntu) | Validates release eligibility, manages tags, and builds official release binary archives. [[.github/workflows/release.yml:45-120]]() |
| `build-cpu.yml` | CPU / OpenBLAS / RPC | Validates core CPU execution paths across Ubuntu and Windows (`x64`, `arm64`, static, OpenBLAS). [[.github/workflows/build-cpu.yml:47-158]]() |
| `build-vulkan.yml` | Vulkan | Tests cross-platform Vulkan compilation and rendering logic using `glslc` and `spirv-headers`. [[.github/workflows/build-vulkan.yml:44-186]]() |
| `build-sycl.yml` | Intel SYCL / oneAPI | Compiles and verifies SYCL routines using Intel oneAPI toolchains on Ubuntu and Windows. [[.github/workflows/build-sycl.yml:41-199]]() |
| `ci-self-hosted-webgpu.yml` | WebGPU / Dawn | Runs WebGPU validation using Google Dawn binaries on self-hosted NVIDIA and Apple runners. [[.github/workflows/ci-self-hosted-webgpu.yml:50-135]]() |
| `build-and-test-snapdragon.yml` | Snapdragon / Hexagon | Builds Android and Linux IoT binaries and dispatches device tests to the Qualcomm Device Cloud (QDC). [[.github/workflows/build-and-test-snapdragon.yml:35-161]]() |

Sources: [.github/workflows/release.yml:45-120](), [.github/workflows/build-cpu.yml:47-158](), [.github/workflows/build-vulkan.yml:44-186](), [.github/workflows/build-sycl.yml:41-199](), [.github/workflows/ci-self-hosted-webgpu.yml:50-134](), [.github/workflows/build-and-test-snapdragon.yml:35-161]()

## Build Matrix and CI Configuration

Workflows use structured matrix strategies to handle architecture and compiler variations. Caching is integrated via `ggml-org/ccache-action` and remote Hugging Face cache buckets to reduce build latency.

```mermaid
flowchart TD
    "PushOrPR" --> "WorkflowTrigger"
    "WorkflowTrigger" --> "MatrixExpansion"
    "MatrixExpansion" --> "UbuntuJobs"
    "MatrixExpansion" --> "WindowsJobs"
    "MatrixExpansion" --> "MacJobs"
    "UbuntuJobs" --> "CcacheRestore"
    "CcacheRestore" --> "CMakeConfigure"
    "CMakeConfigure" --> "CMakeBuild"
    "CMakeBuild" --> "CTestValidation"
    "CTestValidation" --> "CcacheSave"
```
Sources: [.github/workflows/build-cpu.yml:47-121](), [.github/workflows/build-vulkan.yml:44-171](), [.github/workflows/build-sycl.yml:41-139]()

### Accelerator-Specific Configuration
- **Vulkan (`build-vulkan.yml`)**: Configures CMake with `-DGGML_VULKAN=ON`, leveraging `Ninja` and `glslc` compilers to generate SPIR-V shaders [[.github/workflows/build-vulkan.yml:74-81]]().
- **SYCL (`build-sycl.yml`)**: Sources Intel oneAPI variables (`setvars.sh`), uses `icx`/`icpx` compilers, and sets flags such as `-fsycl-unnamed-lambda` and `-DGGML_SYCL_DNN=ON` [[.github/workflows/build-sycl.yml:113-125]]().
- **CPU (`build-cpu.yml`)**: Compiles standard variants with `-DGGML_NATIVE=OFF` and `-DGGML_RPC=ON`, and builds OpenBLAS integrations on Windows targets [[.github/workflows/build-cpu.yml:98-101]](), [[.github/workflows/build-cpu.yml:152-154]]().

Sources: [.github/workflows/build-vulkan.yml:74-81](), [.github/workflows/build-sycl.yml:113-125](), [.github/workflows/build-cpu.yml:98-101]()

## Docker Image Pipeline (`.devops/`)

Container image building is handled through specialized Dockerfiles in `.devops/` using multi-stage builds.

```mermaid
flowchart LR
    "NodeWebStage" --> "NpmBuild"
    "NpmBuild" --> "DistArtifacts"
    "SourceCode" --> "CMakeBuildStage"
    "DistArtifacts" --> "CMakeBuildStage"
    "CMakeBuildStage" --> "RuntimeBase"
    "RuntimeBase" --> "FullStage"
    "RuntimeBase" --> "LightStage"
    "RuntimeBase" --> "ServerStage"
```
Sources: [.devops/cpu.Dockerfile:8-123](), [.devops/vulkan.Dockerfile:8-122]()

### Container Image Variants
- `web`: Uses Node.js to compile the SvelteKit UI located in `tools/ui/` [[.devops/cpu.Dockerfile:8-18]]().
- `build`: Compiles `llama.cpp` binaries and dynamic libraries with backend flags (`-DGGML_BACKEND_DL=ON`) [[.devops/cpu.Dockerfile:20-42]]().
- `full`: Contains all runtime tools, python conversion scripts, requirements, and `tools.sh` [[.devops/cpu.Dockerfile:80-100]]().
- `light`: Strips down to core binaries (`llama-cli`, `llama-completion`) [[.devops/cpu.Dockerfile:102-110]]().
- `server`: Exposes an optimized container running `llama-server` on port `8080` with a built-in health check [[.devops/cpu.Dockerfile:112-124]]().

Sources: [.devops/cpu.Dockerfile:8-123](), [.devops/vulkan.Dockerfile:8-122]()

## Natural-Language Concepts Mapped to Code Entities

The following diagrams bridge abstract CI/CD deployment concepts to concrete workflow files, script names, and configuration targets.

**Diagram: Release and Build Pipeline Mapping**
```mermaid
flowchart TD
    "ReleaseTrigger" -->|invokes| "release.yml"
    "ReleaseEligibilityCheck" -->|runs| "check-release"
    "VersionTagging" -->|executes| "get-tag-name"
    "PlatformBuilds" -->|targets| "macos-cpu"
    "PlatformBuilds" -->|targets| "ubuntu-cpu"
    "CloudDeviceTesting" -->|runs| "build-and-test-snapdragon.yml"
```
Sources: [.github/workflows/release.yml:45-120](), [.github/workflows/build-and-test-snapdragon.yml:35-112]()

**Diagram: Accelerator CI Pipeline Mapping**
```mermaid
flowchart TD
    "VulkanCI" -->|configures| "build-vulkan.yml"
    "SyclCI" -->|configures| "build-sycl.yml"
    "WebGPUCI" -->|configures| "ci-self-hosted-webgpu.yml"
    "ShaderCompiler" -->|invokes| "glslc"
    "IntelCompiler" -->|invokes| "icpx"
    "DawnRuntime" -->|fetches| "Dawn-release-asset"
```
Sources: [.github/workflows/build-vulkan.yml:44-86](), [.github/workflows/build-sycl.yml:110-126](), [.github/workflows/ci-self-hosted-webgpu.yml:76-88]()

Sources: [.github/workflows/release.yml:45-120](), [.github/workflows/build-and-test-snapdragon.yml:35-112](), [.github/workflows/build-vulkan.yml:44-86](), [.github/workflows/build-sycl.yml:110-126](), [.github/workflows/ci-self-hosted-webgpu.yml:76-88]()

---

# Page: GGML Synchronization and Contributing

# GGML Synchronization and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/hip/gcn-cdna-vgpr-check.py](scripts/hip/gcn-cdna-vgpr-check.py)
- [scripts/sync-ggml.last](scripts/sync-ggml.last)
- [scripts/sync_vendor.py](scripts/sync_vendor.py)
- [vendor/cpp-httplib/CMakeLists.txt](vendor/cpp-httplib/CMakeLists.txt)
- [vendor/cpp-httplib/httplib.cpp](vendor/cpp-httplib/httplib.cpp)
- [vendor/cpp-httplib/httplib.h](vendor/cpp-httplib/httplib.h)

</details>



## Purpose and Scope

This page documents the mechanisms used by `llama.cpp` to synchronize its vendored GGML tree and third-party dependencies, alongside the contribution guidelines, reviewer governance mappings, coding standards, and Python quality assurance setups defined across the repository [scripts/sync-ggml-am.sh:1-158](), [scripts/sync-ggml.sh:1-20](), [scripts/sync_vendor.py:1-147](), [CONTRIBUTING.md:1-90]().

Sources: [scripts/sync-ggml-am.sh:1-158](), [scripts/sync-ggml.sh:1-20](), [scripts/sync_vendor.py:1-147](), [CONTRIBUTING.md:1-90]()

---

## Overview

The repository maintains a vendored copy of GGML under `ggml/`. Upstream GGML changes are integrated via synchronization scripts: `scripts/sync-ggml.sh` performs direct file copying from a sibling checkout, while `scripts/sync-ggml-am.sh` ports upstream commits as Git patches, tracking synchronization progress through `scripts/sync-ggml.last` [scripts/sync-ggml.sh:3-20](), [scripts/sync-ggml-am.sh:13-25](), [scripts/sync-ggml-am.sh:69-87](), [scripts/sync-ggml-am.sh:147-154]().

Third-party dependencies (such as `nlohmann/json`, `stb`, `miniaudio`, `cpp-httplib`, and various hash utilities) are managed by `scripts/sync_vendor.py`, which downloads pinned versions or repository releases (e.g., `cpp-httplib` v0.66.0), applies local text replacements and patch files, and invokes `split.py` for header-only libraries [scripts/sync_vendor.py:8-46](), [scripts/sync_vendor.py:48-109](), [scripts/sync_vendor.py:111-147]().

Contribution policies are outlined in `CONTRIBUTING.md`, defining contributor tiers, pull request workflows, rigorous testing expectations, and strict policies regarding AI usage. Code ownership and review routing are managed via the root `CODEOWNERS` file [CONTRIBUTING.md:3-8](), [CONTRIBUTING.md:29-88](), [CODEOWNERS:20-116]().

Sources: [scripts/sync-ggml.sh:3-20](), [scripts/sync-ggml-am.sh:13-25](), [scripts/sync-ggml-am.sh:69-87](), [scripts/sync-ggml-am.sh:147-154](), [scripts/sync_vendor.py:8-46](), [scripts/sync_vendor.py:48-109](), [scripts/sync_vendor.py:111-147](), [CONTRIBUTING.md:3-8](), [CONTRIBUTING.md:29-88](), [CODEOWNERS:20-116]()

---

## GGML Repository Relationship and Synchronization Architecture

The synchronization pipeline between the standalone GGML repository and `llama.cpp` relies on two distinct scripts. `scripts/sync-ggml-am.sh` acts as the primary patch-based ingestion tool, reading the baseline hash from `scripts/sync-ggml.last`, discovering upstream commits, filtering out merge or PR references, formatting patches, rewriting paths to fit the `ggml/` subdirectory layout, applying them via `git am`, and updating the synchronization marker [scripts/sync-ggml.sh:3-20](), [scripts/sync-ggml-am.sh:24-25](), [scripts/sync-ggml-am.sh:46-54](), [scripts/sync-ggml-am.sh:69-87](), [scripts/sync-ggml-am.sh:130-154]().

### Components and Data Flow

Diagram: GGML Synchronization Pipeline
```mermaid
flowchart TD
    UpstreamGGML["../ggml checkout"]
    LastHashFile["scripts/sync-ggml.last"]
    SyncScript["scripts/sync-ggml-am.sh"]
    CommitList["ggml-commits"]
    PatchFile["ggml-src.patch"]
    Rewrites["sed path and PR rewrite rules"]
    GitAmCmd["git am -C${ctx}"]
    VendoredGGMLDir["ggml/ tree"]

    LastHashFile -->|"reads last commit hash lc"| SyncScript
    UpstreamGGML -->|"git log range $lc..HEAD"| SyncScript
    SyncScript -->|"writes filtered hashes"| CommitList
    CommitList -->|"git format-patch"| PatchFile
    PatchFile --> Rewrites
    Rewrites --> GitAmCmd
    GitAmCmd --> VendoredGGMLDir
    UpstreamGGML -->|"updates HEAD hash"| LastHashFile
```
Sources: [scripts/sync-ggml.last:1](), [scripts/sync-ggml-am.sh:13-25](), [scripts/sync-ggml-am.sh:46-54](), [scripts/sync-ggml-am.sh:61-87](), [scripts/sync-ggml-am.sh:96-154]()

- `scripts/sync-ggml.last` stores the 40-character commit hash representing the latest synchronized upstream GGML state [scripts/sync-ggml.last:1]().
- `scripts/sync-ggml-am.sh` queries the sibling `../ggml` repository, computes the commit delta, generates patches for bounded files (`src/ggml*`, `include/ggml*.h`, `include/gguf*.h`, build files, and test scripts), adjusts paths, and applies them [scripts/sync-ggml-am.sh:13-25](), [scripts/sync-ggml-am.sh:69-87]().

Sources: [scripts/sync-ggml.last:1](), [scripts/sync-ggml-am.sh:13-25](), [scripts/sync-ggml-am.sh:46-54](), [scripts/sync-ggml-am.sh:61-87](), [scripts/sync-ggml-am.sh:98-154]()

---

## Synchronization Scripts and Implementation Details

### 1. Filesystem-Copy Synchronization: `scripts/sync-ggml.sh`

The simpler script performs direct recursive file copying (`cp -rpv`) from an adjacent `../ggml` checkout into `llama.cpp`'s internal `ggml/` tree [scripts/sync-ggml.sh:3-20]().

| Source in `../ggml` | Destination in `llama.cpp` |
|---|---|
| `CMakeLists.txt`, `src/CMakeLists.txt` | `ggml/` |
| `cmake/*`, `src/ggml-cpu/cmake/*` | `ggml/cmake/`, `ggml/src/ggml-cpu/cmake/` |
| `src/ggml*` | `ggml/src/` |
| `include/ggml*.h`, `include/gguf*.h` | `ggml/include/` |
| `tests/test-opt.cpp`, `tests/test-quantize-fns.cpp`, etc. | `tests/` |

Sources: [scripts/sync-ggml.sh:3-20]()

### 2. Patch-Based Synchronization: `scripts/sync-ggml-am.sh`

This script automates porting commit histories. It supports command-line arguments `-skip <hashes>` and `-C <context_lines>` (defaulting to `8`) [scripts/sync-ggml-am.sh:32-44]().

- **Commit Discovery**: Extracts commits via `git log --oneline $lc..HEAD --reverse` [scripts/sync-ggml-am.sh:48-49]().
- **Filtering**: Excludes commits matching `llama/[0-9]*` and user-specified skip lists [scripts/sync-ggml-am.sh:49](), [scripts/sync-ggml-am.sh:61-67]().
- **Path Rewriting**: Uses `sed` to map upstream relative paths (e.g., `src/ggml-*` to `ggml/src/ggml-*`) and rewrite PR references (e.g., `(#1234)` to `(ggml/1234)`) [scripts/sync-ggml-am.sh:98-145]().
- **Application**: Executes `git am` and records the new head hash in `scripts/sync-ggml.last` [scripts/sync-ggml-am.sh:147-154]().

Sources: [scripts/sync-ggml-am.sh:32-44](), [scripts/sync-ggml-am.sh:48-67](), [scripts/sync-ggml-am.sh:98-154]()

### 3. Vendored Dependency Synchronization: `scripts/sync_vendor.py`

`scripts/sync_vendor.py` manages third-party software components [scripts/sync_vendor.py:8-46]().

| Dependency | Version / Commit Pin | Destination Path |
|---|---|---|
| `nlohmann/json` | Latest release download | `vendor/nlohmann/json.hpp`, `json_fwd.hpp` |
| `stb` | Master branch raw URL | `vendor/stb/stb_image.h` |
| `miniaudio` | Pinned commit `877ea4a` | `vendor/miniaudio/miniaudio.h` |
| `cpp-httplib` | Tag `v0.66.0` | `vendor/cpp-httplib/` (via `split.py`) [scripts/sync_vendor.py:8-28]() |
| `xxHash`, `sha1`, `sha256`, `rotate-bits` | Pinned commit hashes | `vendor/hash/` [scripts/sync_vendor.py:11-14]() |

The script executes exact string replacement `patches` (such as namespace wrapping for `sha1.h`/`sha1.c` and fixing C11 `stdalign` checks in xxHash) and applies git patch files like `vendor/nlohmann/json-deep-nesting.patch` [scripts/sync_vendor.py:48-109]().

Diagram: Vendor Sync and Patch Pipeline
```mermaid
flowchart LR
    VendorDict["vendor mapping in scripts/sync_vendor.py"]
    UrlRetrieve["urllib.request.urlretrieve"]
    PatchDict["patches string replacements"]
    GitApply["git apply patch_files"]
    SplitScript["split.py"]
    VendorDir["vendor/ directory"]

    VendorDict --> UrlRetrieve
    UrlRetrieve --> PatchDict
    PatchDict --> GitApply
    GitApply --> VendorDir
    UrlRetrieve --> SplitScript
    SplitScript -->|"splits httplib.h"| VendorDir
```
Sources: [scripts/sync_vendor.py:8-46](), [scripts/sync_vendor.py:48-109](), [scripts/sync_vendor.py:111-147]()

Sources: [scripts/sync_vendor.py:8-46](), [scripts/sync_vendor.py:48-109](), [scripts/sync_vendor.py:111-147]()

---

## Contribution Workflow and Governance

### Contributor Roles

- **Contributors**: Individuals who submit code contributions without administrative privileges [CONTRIBUTING.md:3-8]().
- **Collaborators (Triage)**: Trusted contributors responsible for maintaining and reviewing specific repository modules [CONTRIBUTING.md:3-8]().
- **Maintainers**: Core developers responsible for final PR reviews and merge operations [CONTRIBUTING.md:3-8]().

Sources: [CONTRIBUTING.md:3-8]()

### Code Ownership (`CODEOWNERS`)

The root `CODEOWNERS` file assigns review responsibilities across repository subdirectories [CODEOWNERS:1-3]().

| Path Pattern | Assigned Owner / Team |
|---|---|
| `/.github/workflows/` | `@ggml-org/ci` |
| `/cmake/`, `/ggml/cmake/` | `@ggerganov` |
| `/common/` | `@ggml-org/llama-common` |
| `/ggml/src/ggml-cuda/` | `@ggml-org/ggml-cuda` |
| `/ggml/src/ggml-metal/` | `@ggml-org/ggml-metal` |
| `/src/models/` | `@ggml-org/llama-models` |
| `/tools/server/*` | `@ggml-org/llama-server` |
| `/vendor/` | `@ggerganov` |

Sources: [CODEOWNERS:20-116]()

### Pull Request Guidelines & AI Policy

- **Preparation**: New features require an existing issue discussion first. Bug fixes must include a reproducible test case and regression test [CONTRIBUTING.md:29-35]().
- **Testing**: Contributors must execute local CI workflows, verify perplexity (`llama-perplexity`) and performance (`llama-bench`), and run `test-backend-ops` if modifying GGML operators [CONTRIBUTING.md:45-49]().
- **AI Policy**: AI-generated code is permitted, but the contributor assumes 100% responsibility for correctness. Undisclosed AI usage or using AI to generate human communication (PR descriptions, comments) is strictly prohibited [CONTRIBUTING.md:9-27]().

Sources: [CONTRIBUTING.md:9-27](), [CONTRIBUTING.md:29-57]()

---

## Coding Standards and Quality Assurance

Contributors must minimize third-party dependencies, avoid unnecessary header inclusions, and ensure cross-platform compatibility across operating systems and hardware architectures [CONTRIBUTING.md:85-88]().

### Python Linting and Type Checks

The Python package `gguf-py` defines its build system and dependencies in `gguf-py/pyproject.toml`, targeting Python `>=3.10` with numpy, tqdm, pyyaml, and requests, while including `pytest` for testing [gguf-py/pyproject.toml:1-10](), [gguf-py/pyproject.toml:40-42](). Linting and type checking rules are configured via repository files such as `.flake8` and `ty.toml` [.flake8](), [ty.toml]().

Sources: [CONTRIBUTING.md:85-88](), [gguf-py/pyproject.toml:1-45]()

---

## Summary Diagram: Synchronization and Contribution Architecture

Diagram: End-to-End Governance and Sync Architecture
```mermaid
flowchart TD
    UpstreamRepo["../ggml repository"]
    SyncScriptAM["scripts/sync-ggml-am.sh"]
    SyncScriptCopy["scripts/sync-ggml.sh"]
    SyncLast["scripts/sync-ggml.last"]
    VendorScript["scripts/sync_vendor.py"]
    CodeOwners["CODEOWNERS"]
    ContributingDoc["CONTRIBUTING.md"]
    PyProject["gguf-py/pyproject.toml"]

    UpstreamRepo -->|"patches commits"| SyncScriptAM
    SyncScriptAM -->|"advances marker"| SyncLast
    UpstreamRepo -->|"copies files"| SyncScriptCopy
    VendorScript -->|"downloads & patches deps"| VendorDir["vendor/"]
    ContributingDoc -->|"governs PRs"| PullRequests["Pull Request Lifecycle"]
    CodeOwners -->|"routes reviews"| PullRequests
    PyProject -->|"configures Python package"| GGUFPy["gguf-py/"]
```
Sources: [scripts/sync-ggml-am.sh:13-154](), [scripts/sync-ggml.sh:3-20](), [scripts/sync_vendor.py:8-147](), [CODEOWNERS:20-116](), [CONTRIBUTING.md:3-88](), [gguf-py/pyproject.toml:1-45]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml.h](ggml/include/ggml.h)
- [ggml/src/ggml-backend.cpp](ggml/src/ggml-backend.cpp)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-moe-cache.cpp](src/llama-moe-cache.cpp)
- [src/llama-moe-cache.h](src/llama-moe-cache.h)
- [tools/mtmd/models/granite-speech.cpp](tools/mtmd/models/granite-speech.cpp)
- [tools/mtmd/models/llava.cpp](tools/mtmd/models/llava.cpp)
- [tools/mtmd/mtmd-impl.h](tools/mtmd/mtmd-impl.h)
- [tools/mtmd/mtmd-model.cpp](tools/mtmd/mtmd-model.cpp)
- [tools/mtmd/mtmd-subcontext.cpp](tools/mtmd/mtmd-subcontext.cpp)
- [tools/mtmd/mtmd.cpp](tools/mtmd/mtmd.cpp)

</details>



## Purpose and scope

This page defines codebase terms and domain concepts that can be grounded in the provided source excerpts. It connects concepts such as GGUF, GGML, attention masks, KV caching, MoE caching, and multimodal projectors to named implementation entities. Topics for which the excerpts provide no relevant definitions or implementation details are called out explicitly rather than inferred. [ggml/include/ggml.h:43-53](), [src/llama-graph.h:26-57](), [tools/mtmd/mtmd-impl.h:32-53]()

Sources: [ggml/include/ggml.h:43-53](), [src/llama-graph.h:26-57](), [tools/mtmd/mtmd-impl.h:32-53]()

---

## Core Library Entities

### GGUF — model-file container and metadata source

The provided excerpts show GGUF being used to read model metadata and tensor descriptions. In `mtmd_model_loader`, `gguf_init_from_file` creates a GGUF context; the loader then reads the tensor count, names, offsets, types, and metadata such as the file’s name, description, version, and alignment. This excerpt establishes how the multimodal model loader consumes GGUF, but does not establish the full binary layout or a canonical format version. [tools/mtmd/mtmd-model.cpp:32-81](), [tools/mtmd/mtmd-model.cpp:102-115]()

For multimodal projector models, `mtmd_model_loader::load_hparams` reads projector-related keys and modality-specific model parameters. The key strings, including `clip.projector_type` and `clip.vision.projector_type`, are declared in `mtmd-impl.h`. [tools/mtmd/mtmd-model.cpp:117-163](), [tools/mtmd/mtmd-impl.h:32-53]()

| Term | Meaning in the provided implementation |
|---|---|
| `gguf_init_from_file` | Initializes a GGUF context from a filename. [tools/mtmd/mtmd-model.cpp:54-66]() |
| `gguf_get_n_tensors` | Returns the tensor count used by the loader’s metadata/tensor inspection. [tools/mtmd/mtmd-model.cpp:68-69]() |
| `gguf_get_tensor_name`, `gguf_get_tensor_offset`, `gguf_get_tensor_type` | Supply tensor name, offset, and type to the loader. [tools/mtmd/mtmd-model.cpp:102-112]() |
| `gguf_get_version`, `gguf_get_alignment` | Supply version and alignment values logged by the loader. [tools/mtmd/mtmd-model.cpp:70-81]() |
| `KEY_PROJ_TYPE` | GGUF metadata key string `clip.projector_type`. [tools/mtmd/mtmd-impl.h:32-40]() |
| `KEY_VISION_PROJ_TYPE` | Modality-specific key string `clip.vision.projector_type`. [tools/mtmd/mtmd-impl.h:52-53]() |

Sources: [tools/mtmd/mtmd-model.cpp:32-81](), [tools/mtmd/mtmd-model.cpp:102-115](), [tools/mtmd/mtmd-impl.h:32-53]()

### GGML

GGML is the tensor and computation substrate referenced throughout the provided implementation. Its public header defines limits and shared constants, including four maximum tensor dimensions, quantization-format version constants, RoPE type constants, and helper macros for inspecting tensor dimensions and strides. [ggml/include/ggml.h:43-53](), [ggml/include/ggml.h:76-94](), [ggml/include/ggml.h:117-153]()

A GGML tensor also appears as a unit of backend storage and graph computation. The backend allocation implementation plans buffer sizes for tensors, allocates them using a backend buffer type, and initializes tensor views where needed. [ggml/src/ggml-backend.cpp:32-46](), [ggml/src/ggml-backend.cpp:57-89](), [ggml/src/ggml-backend.cpp:91-158]()

| Term | Meaning in the provided implementation |
|---|---|
| `GGML_MAX_DIMS` | Maximum number of tensor dimensions; set to 4. [ggml/include/ggml.h:49-53]() |
| `GGML_QNT_VERSION` | Quantization-format version constant. [ggml/include/ggml.h:43-48]() |
| `ggml_tensor` | Tensor type used by the graph and backend APIs. [src/llama-graph.h:16-18](), [ggml/src/ggml-backend.cpp:57-71]() |
| `ggml_cgraph` | Computation-graph type referenced by graph inputs and the MoE cache callback interface. [src/llama-graph.h:16-18](), [src/llama-moe-cache.h:56-61]() |
| `ggml_backend_buffer_type_t` | Backend storage-type handle used to allocate buffers for tensors. [ggml/src/ggml-backend.cpp:32-46](), [ggml/src/ggml-backend.cpp:172-192]() |

Sources: [ggml/include/ggml.h:43-53](), [ggml/include/ggml.h:76-94](), [ggml/include/ggml.h:117-153](), [ggml/src/ggml-backend.cpp:32-46](), [ggml/src/ggml-backend.cpp:57-89]()

### Graph inputs, batches, and attention masks

A `llama_ubatch` is the unit of input used by graph-input and attention-mask code in the provided excerpts. `llm_graph_input_embd::set_input` transfers token IDs, embeddings, embedding-row indices, or mixed token/embedding inputs into GGML backend tensors. It also supports a mixed path that records token IDs and their batch slots separately from embedding rows. [src/llama-graph.h:134-153](), [src/llama-graph.cpp:134-184]()

The graph-input abstraction exposes `set_input` and `can_reuse`; its default reuse implementation returns false unless a subclass implements a compatibility check. [src/llama-graph.h:108-130]()

Attention masks are graph inputs. `build_attn_inp_kq_mask` sizes the mask from the KV context and microbatch, and uses F16 when Flash Attention is enabled and F32 otherwise. If fused KV rows are active, `build_attn_inp_attn_mask` additionally creates an I32 `attn_inp_kv_rows` tensor and an F16 KQ mask organized into slices. [src/llama-graph.cpp:32-48](), [src/llama-graph.cpp:70-129]()

| Term | Meaning in the provided implementation |
|---|---|
| `llama_ubatch` | Microbatch whose token count, sequence count, and input data shape graph inputs and masks. [src/llama-graph.cpp:32-48](), [src/llama-graph.cpp:70-80]() |
| `llm_graph_input_i` | Abstract graph-input interface with `set_input` and optional reuse checking. [src/llama-graph.h:108-130]() |
| `llm_graph_input_embd` | Graph input for tokens, embeddings, mixed inputs, and embedding rows. [src/llama-graph.h:134-153]() |
| `attn_inp_kq_mask` | Named attention-mask input tensor. [src/llama-graph.cpp:41-48]() |
| `attn_inp_kv_rows` | I32 input tensor identifying KV rows when fused KV-row handling is used. [src/llama-graph.cpp:112-127]() |

Sources: [src/llama-graph.h:108-153](), [src/llama-graph.cpp:32-48](), [src/llama-graph.cpp:70-129](), [src/llama-graph.cpp:134-184]()

---

## Quantization Formats and Sampling Terms

### Quantization formats

The provided excerpt establishes `GGML_QNT_VERSION` as the version constant associated with quantization-format changes, but does not enumerate the available quantization formats or define their layouts. The GGUF loader obtains a tensor’s `ggml_type` through `gguf_get_tensor_type`, and the GGML API declares the quantization version constants. [ggml/include/ggml.h:43-48](), [tools/mtmd/mtmd-model.cpp:102-112]()

| Term | Definition supported by the provided excerpts |
|---|---|
| `GGML_QNT_VERSION` | Quantization-format version constant; the header says to bump it when quantization formats change. [ggml/include/ggml.h:43-48]() |
| `GGML_QNT_VERSION_FACTOR` | Quantization-version factor constant, documented in the header as not to be changed. [ggml/include/ggml.h:43-48]() |
| `ggml_type` | Tensor type reported for each GGUF tensor by the multimodal loader. [tools/mtmd/mtmd-model.cpp:102-112]() |

Specific format names such as `Q4_0`, `Q8_0`, K-quants, and FP8/FP4 cannot be defined from the supplied excerpts. [ggml/include/ggml.h:43-48]()

Sources: [ggml/include/ggml.h:43-48](), [tools/mtmd/mtmd-model.cpp:102-112]()

### Sampling terms

The provided excerpts do not include the sampler implementation or GGUF sampling metadata keys. `src/llama-graph.cpp` includes a sampler header, but that include alone does not establish sampling algorithms, parameter semantics, or runtime behavior. [src/llama-graph.cpp:1-10]()

| Term | Scope of the available evidence |
|---|---|
| Sampling | A sampler-related header is included by graph implementation code; the supplied excerpt does not define its behavior. [src/llama-graph.cpp:1-10]() |
| Top-k, top-p, min-p, temperature, repeat penalty, Mirostat, XTC | Their implementation and metadata definitions are not present in the supplied excerpts. |

Sources: [src/llama-graph.cpp:1-10]()

---

## Tokenizer Types

The supplied excerpts do not include vocabulary or tokenizer implementation files. Consequently, SPM, BPE, WPM, and UGM can only be identified here as tokenizer abbreviations from the page scope; their expansion and implementation behavior are not established by the supplied source content.

Sources: [ggml/include/ggml.h:1-195]()

---

## Model Architecture Abbreviations (Architecture Codes)

The supplied excerpts do not include the architecture enum, architecture-name registry, or model-class mapping. The excerpts do show graph-level architecture-related concepts: `llm_graph_type` distinguishes default, encoder, decoder, and decoder-MTP graph types, while graph construction code handles modality-specific graph inputs. [src/llama-graph.h:41-47]()

| Code symbol | Meaning shown in the excerpt |
|---|---|
| `LLM_GRAPH_TYPE_DEFAULT` | Default graph type. [src/llama-graph.h:41-47]() |
| `LLM_GRAPH_TYPE_ENCODER` | Encoder graph type. [src/llama-graph.h:41-47]() |
| `LLM_GRAPH_TYPE_DECODER` | Decoder graph type. [src/llama-graph.h:41-47]() |
| `LLM_GRAPH_TYPE_DECODER_MTP` | Decoder graph type associated with MTP. [src/llama-graph.h:41-47]() |

Architecture abbreviations such as LLaMA, Qwen, Mamba, and RWKV are not mapped to model classes in the supplied excerpts. [src/llama-graph.h:41-47]()

Sources: [src/llama-graph.h:41-47]()

---

## Specialized Terms and Features

### KV cache and memory variants

The graph implementation uses KV-cache and memory-context types to construct inference inputs. Its included implementation families include regular KV cache, ISWA, DSA, DSV4, MSA, recurrent memory, and hybrid memory. The excerpt establishes these named types and their use as graph dependencies; it does not expand all acronyms or describe every cache’s storage algorithm. [src/llama-graph.cpp:10-18](), [src/llama-graph.h:28-40]()

The attention-mask builder obtains the KV extent from `llama_kv_cache_context::get_n_kv()`. When fused KV rows are enabled, it also uses `get_n_kv_rows()` and `llama_kv_cache::get_n_kv_slices()` to size row and mask inputs. [src/llama-graph.cpp:32-48](), [src/llama-graph.cpp:70-129]()

| Name in the source | Glossary note |
|---|---|
| `llama_kv_cache_context` | Context interface used to obtain KV counts for graph mask sizing. [src/llama-graph.cpp:32-48]() |
| `llama_kv_cache_iswa_context` | ISWA-named KV-cache context type. [src/llama-graph.h:30-40]() |
| `llama_kv_cache_dsa_context` | DSA-named KV-cache context type. [src/llama-graph.h:30-35]() |
| `llama_kv_cache_msa_context` | MSA-named KV-cache context type. [src/llama-graph.h:30-35]() |
| `llama_kv_cache_dsv4_context` | DSV4-named KV-cache context type. [src/llama-graph.h:30-35]() |
| `llama_memory_recurrent_context` | Recurrent-memory context type. [src/llama-graph.h:36-40]() |
| `llama_memory_hybrid_context` | Hybrid-memory context type. [src/llama-graph.h:36-40]() |

Sources: [src/llama-graph.cpp:10-18](), [src/llama-graph.cpp:32-48](), [src/llama-graph.cpp:70-129](), [src/llama-graph.h:28-40]()

### MoE cache

MoE means mixture of experts in the names and comments used by the provided cache implementation. `llama_moe_cache` keeps recently and repeatedly used experts from host-resident MoE layers in a device buffer. Its lookup identifies cached expert slots and CPU-computed misses; its build path combines cached and host-resident experts for a layer. [src/llama-moe-cache.h:22-35](), [src/llama-moe-cache.h:45-61]()

The cache’s LRU policy tracks expert use with CRF (combined recency and frequency), decayed with a half-life of 128 tokens. Experts are grouped into frequency classes; candidate victims are selected from LRU lists while excluding experts selected by the current plan. [src/llama-moe-cache.cpp:21-28](), [src/llama-moe-cache.cpp:111-175]()

| Term | Meaning in the cache implementation |
|---|---|
| `llama_moe_cache_layer` | Layer index and expert tensors passed to the cache. [src/llama-moe-cache.h:12-20]() |
| `llama_moe_cache_lookup` | Lookup result containing device cache slots and optional CPU-miss IDs. [src/llama-moe-cache.h:22-27]() |
| `build_lookup` | Finds selected experts in the cache for a layer. [src/llama-moe-cache.h:45-50]() |
| `build_experts` | Builds expert tensors from cached and host experts. [src/llama-moe-cache.h:51-54]() |
| CRF | Combined recency and frequency score, decayed over time. [src/llama-moe-cache.cpp:21-28](), [src/llama-moe-cache.cpp:121-130]() |
| `cpu_share` | Constructor parameter described as the share of misses computed on CPU instead of uploaded. [src/llama-moe-cache.h:37-40]() |

Sources: [src/llama-moe-cache.h:12-61](), [src/llama-moe-cache.cpp:21-28](), [src/llama-moe-cache.cpp:111-175]()

### Flash Attention

Flash Attention is represented in graph construction by `llm_fused_op::LLM_FUSED_OP_FLASH_ATTN` and `LLM_FUSED_OP_FLASH_ATTN_KV_ROWS`. The KQ attention mask uses F16 when the `flash_attn` graph parameter is enabled; otherwise, the ordinary mask path uses F32. The supplied excerpts establish these graph-level names and mask-type behavior, not the details of a backend kernel implementation. [src/llama-graph.h:49-57](), [src/llama-graph.cpp:32-48]()

Sources: [src/llama-graph.h:49-57](), [src/llama-graph.cpp:32-48]()

### Speculative decoding and MTP

The graph type `LLM_GRAPH_TYPE_DECODER_MTP` identifies a decoder graph variant associated with MTP. The provided excerpts do not show draft-model selection, token verification, acceptance logic, or a speculative decoding generation loop, so those behaviors are not specified here. [src/llama-graph.h:41-47]()

Sources: [src/llama-graph.h:41-47]()

### ISWA

`ISWA` appears in the names of KV-cache and hybrid-memory implementation types, including `llama_kv_cache_iswa_context` and `llama_memory_hybrid_iswa_context`. The supplied excerpts do not define the acronym’s expansion or specify its algorithm. [src/llama-graph.cpp:10-18](), [src/llama-graph.h:28-40]()

Sources: [src/llama-graph.cpp:10-18](), [src/llama-graph.h:28-40]()

### MCP

The supplied excerpts do not include MCP protocol definitions, server integration, or tool-routing code. MCP is therefore not assigned a code-specific meaning in this page.

Sources: [tools/mtmd/mtmd.cpp:1-11]()

### Multimodal projector types

A projector type identifies the multimodal projection path selected from GGUF metadata. `mtmd_model_loader::load_hparams` first tries the general projector key, then uses a modality-specific key when the general key is absent. It converts the resulting string with `projector_type_from_string`, rejects unknown values, and handles the legacy `PROJECTOR_TYPE_QWEN25O` value by mapping it to a vision or audio-specific type based on modality. [tools/mtmd/mtmd-model.cpp:117-163]()

The Llava graph demonstrates one concrete projector path. For a model with `has_llava_projector`, it gathers patch embeddings and, for `PROJECTOR_TYPE_MLP`, applies linear layers and GELU; the `PROJECTOR_TYPE_MLP_NORM` path adds normalization stages. The graph is also used by Granite and GLM according to its source comment. [tools/mtmd/models/llava.cpp:3-5](), [tools/mtmd/models/llava.cpp:150-187]()

| Projector term | Evidence in the provided excerpts |
|---|---|
| `PROJECTOR_TYPE_UNKNOWN` | Used to reject an unrecognized projector string. [tools/mtmd/mtmd-model.cpp:151-155]() |
| `PROJECTOR_TYPE_QWEN25O` | Legacy value remapped by modality to `PROJECTOR_TYPE_QWEN25VL` or `PROJECTOR_TYPE_QWEN2A`. [tools/mtmd/mtmd-model.cpp:157-162]() |
| `PROJECTOR_TYPE_MLP` | Llava projector path with linear layers and GELU. [tools/mtmd/models/llava.cpp:150-172]() |
| `PROJECTOR_TYPE_MLP_NORM` | Llava projector path with normalization and linear layers. [tools/mtmd/models/llava.cpp:173-187]() |

Sources: [tools/mtmd/mtmd-model.cpp:117-163](), [tools/mtmd/models/llava.cpp:3-5](), [tools/mtmd/models/llava.cpp:150-187]()

---

## Backend Acronyms and Hardware Terms

The backend API uses backend, device, registration, buffer-type, and scheduler abstractions. `ggml_backend_buft_alloc_buffer_n` calls a backend-provided allocation function when available, otherwise it uses the default allocator, which plans and allocates one or more buffers. [ggml/src/ggml-backend.cpp:57-89](), [ggml/src/ggml-backend.cpp:91-158](), [ggml/src/ggml-backend.cpp:172-178]()

The multimodal backend setup demonstrates device selection and scheduling: it initializes a CPU backend, optionally initializes a selected device backend, obtains default buffer types, and constructs a `ggml_backend_sched`. [tools/mtmd/mtmd-subcontext.cpp:55-64](), [tools/mtmd/mtmd-subcontext.cpp:66-105]()

| Term | Meaning supported by the excerpts |
|---|---|
| Backend | Execution/storage implementation represented by `ggml_backend_t`. [tools/mtmd/mtmd-subcontext.cpp:66-102]() |
| Device | Backend device selected by device type or passed explicitly. [tools/mtmd/mtmd-subcontext.cpp:55-64]() |
| Backend registration (`reg`) | Registration interface used to look up backend functions by name. [tools/mtmd/mtmd-subcontext.cpp:23-33](), [tools/mtmd/mtmd-subcontext.cpp:35-53]() |
| Buffer type (`buft`) | Backend buffer allocation/type interface. [ggml/src/ggml-backend.cpp:32-46](), [ggml/src/ggml-backend.cpp:172-192]() |
| Scheduler | `ggml_backend_sched` created with backend and buffer-type arrays. [tools/mtmd/mtmd-subcontext.cpp:90-105]() |
| CPU | A backend device type explicitly initialized by the multimodal backend setup. [tools/mtmd/mtmd-subcontext.cpp:66-80]() |
| GPU / IGPU | Device types considered when selecting a GPU device. [tools/mtmd/mtmd-subcontext.cpp:55-64]() |

The supplied excerpts do not establish implementation details for CUDA, Metal, Vulkan, SYCL, HIP, BLAS, or other backend acronyms. [tools/mtmd/mtmd-subcontext.cpp:55-105]()

Sources: [ggml/src/ggml-backend.cpp:32-46](), [ggml/src/ggml-backend.cpp:57-89](), [ggml/src/ggml-backend.cpp:91-158](), [tools/mtmd/mtmd-subcontext.cpp:55-105]()

---

## Diagrams Bridging Natural Language Concepts to Code Entities

### GGUF metadata to multimodal projector selection

Title: GGUF Metadata to `mtmd_model::proj_type`
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Multimodal model file"]
        B["Projector type metadata"]
        C["Vision or audio model parameters"]
        D["Selected projector graph"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        E["mtmd_model_loader"]
        F["gguf_init_from_file"]
        G["KEY_PROJ_TYPE"]
        H["KEY_VISION_PROJ_TYPE"]
        I["projector_type_from_string"]
        J["mtmd_model::proj_type"]
        K["mtmd_graph_llava::build"]
        L["PROJECTOR_TYPE_MLP"]
    end

    A --> E
    E --> F
    F --> G
    G --> I
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> D
    C --> H
```
Sources: [tools/mtmd/mtmd-model.cpp:32-66](), [tools/mtmd/mtmd-model.cpp:117-163](), [tools/mtmd/mtmd-impl.h:32-53](), [tools/mtmd/models/llava.cpp:150-187]()

### MoE expert reuse from host memory to device cache

Title: MoE Expert Cache Lookup and Construction
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Selected experts for a batch"]
        B["Cache hit"]
        C["Cache miss"]
        D["Expert tensors for the layer"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        E["llama_moe_cache::build_lookup"]
        F["llama_moe_cache_lookup::slots"]
        G["llama_moe_cache_lookup::cpu_ids"]
        H["llama_moe_cache::build_experts"]
        I["moe_cache_lru::plan"]
        J["moe_cache_lru::victim"]
        K["llama_moe_cache::copy"]
    end

    A --> E
    E --> F
    E --> G
    F --> H
    G --> H
    I --> J
    J --> K
    K --> F
    H --> D
```
Sources: [src/llama-moe-cache.h:22-61](), [src/llama-moe-cache.cpp:21-28](), [src/llama-moe-cache.cpp:143-175]()

### Inference inputs and attention mask construction

Title: `llama_ubatch` to GGML Graph Input Tensors
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Microbatch tokens and embeddings"]
        B["Attention over cached key/value rows"]
        C["Graph input tensors"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        D["llama_ubatch"]
        E["llm_graph_input_embd::set_input"]
        F["ggml_backend_tensor_set"]
        G["llama_kv_cache_context::get_n_kv"]
        H["build_attn_inp_kq_mask"]
        I["attn_inp_kq_mask"]
        J["build_attn_inp_attn_mask"]
        K["attn_inp_kv_rows"]
    end

    A --> D
    D --> E
    E --> F
    F --> C
    B --> G
    G --> H
    H --> I
    B --> J
    J --> K
    J --> I
```
Sources: [src/llama-graph.cpp:32-48](), [src/llama-graph.cpp:70-129](), [src/llama-graph.cpp:134-184]()

Sources: [src/llama-graph.cpp:32-48](), [src/llama-graph.cpp:70-129](), [src/llama-graph.cpp:134-184]()

---

## Summary Table for Relevant GGUF and GGML Constants

The provided GGML header defines file-related and quantization-version constants. The multimodal loader logs GGUF version and alignment values and reads tensor metadata, but the supplied excerpts do not provide a complete list of general GGUF metadata keys. [ggml/include/ggml.h:43-48](), [tools/mtmd/mtmd-model.cpp:68-81](), [tools/mtmd/mtmd-model.cpp:102-112]()

| Symbol or key | Purpose indicated by the provided source |
|---|---|
| `GGML_FILE_MAGIC` | GGML file magic constant. [ggml/include/ggml.h:43-44]() |
| `GGML_FILE_VERSION` | GGML file version constant. [ggml/include/ggml.h:43-44]() |
| `GGML_QNT_VERSION` | Quantization-format version constant. [ggml/include/ggml.h:46-47]() |
| `GGML_QNT_VERSION_FACTOR` | Quantization-version factor constant. [ggml/include/ggml.h:46-47]() |
| `KEY_NAME` | Multimodal GGUF metadata key `general.name`. [tools/mtmd/mtmd-impl.h:32-39]() |
| `KEY_DESCRIPTION` | Multimodal GGUF metadata key `general.description`. [tools/mtmd/mtmd-impl.h:32-39]() |
| `KEY_PROJ_TYPE` | Projector metadata key `clip.projector_type`. [tools/mtmd/mtmd-impl.h:32-40]() |
| `KEY_HAS_VISION_ENC` | Metadata key indicating a vision encoder. [tools/mtmd/mtmd-impl.h:32-40]() |
| `KEY_HAS_AUDIO_ENC` | Metadata key indicating an audio encoder. [tools/mtmd/mtmd-impl.h:32-40]() |
| `KEY_HAS_GEN_AUDIO_ENC` | Metadata key indicating an audio-generation encoder. [tools/mtmd/mtmd-impl.h:32-40]() |

Sources: [ggml/include/ggml.h:43-48](), [tools/mtmd/mtmd-model.cpp:68-81](), [tools/mtmd/mtmd-model.cpp:102-112](), [tools/mtmd/mtmd-impl.h:32-40]()

---

## References and Sources

- GGML constants and tensor dimension/stride helpers: [ggml/include/ggml.h:43-53](), [ggml/include/ggml.h:76-94](), [ggml/include/ggml.h:117-153]()
- Backend buffer allocation: [ggml/src/ggml-backend.cpp:32-46](), [ggml/src/ggml-backend.cpp:57-89](), [ggml/src/ggml-backend.cpp:91-158](), [ggml/src/ggml-backend.cpp:172-192]()
- Graph types, inputs, and fused operations: [src/llama-graph.h:41-57](), [src/llama-graph.h:108-153]()
- Batch data transfer and attention-mask construction: [src/llama-graph.cpp:32-48](), [src/llama-graph.cpp:70-129](), [src/llama-graph.cpp:134-184]()
- MoE cache types and LRU policy: [src/llama-moe-cache.h:12-61](), [src/llama-moe-cache.cpp:21-28](), [src/llama-moe-cache.cpp:111-175]()
- GGUF multimodal model loading and projector metadata: [tools/mtmd/mtmd-model.cpp:32-81](), [tools/mtmd/mtmd-model.cpp:102-163](), [tools/mtmd/mtmd-impl.h:32-53]()
- Llava projector graph: [tools/mtmd/models/llava.cpp:3-5](), [tools/mtmd/models/llava.cpp:150-187]()
- Multimodal backend selection and scheduler initialization: [tools/mtmd/mtmd-subcontext.cpp:55-105]()

Sources: [ggml/include/ggml.h:43-53](), [ggml/src/ggml-backend.cpp:32-46](), [src/llama-graph.h:41-57](), [src/llama-graph.cpp:32-48](), [src/llama-moe-cache.h:12-61](), [src/llama-moe-cache.cpp:21-28](), [tools/mtmd/mtmd-model.cpp:32-81](), [tools/mtmd/mtmd-impl.h:32-53](), [tools/mtmd/models/llava.cpp:150-187](), [tools/mtmd/mtmd-subcontext.cpp:55-105]()